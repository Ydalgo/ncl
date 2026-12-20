#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Frankenstein v8 — Gran barrido SIN poda (``use_default_pruning=False``).

Re-evalúa absolutamente **todo** en búsqueda del punto dulce:
1. Calibración con Temperature Scaling de ``mahal_oas`` y ``lda`` (que tenían
   buen F1 pero ``ECE`` alto en crudo).
2. Barrido de parámetros clave en los modelos base:
   - ``ComplementNB(alpha in [0.1, 0.5, 1.0])``
   - ``LDA(shrinkage in [0.05, 0.25, 0.5, 'auto'])``
   - ``Model2Vec LogisticRegression(C in [0.2, 1.0, 5.0])``
   - ``MiniLM / Model2Vec`` incluyendo ``|abtt1`` y ``|whiten`` (descartados)
3. Batidora completa SIN poda (``use_default_pruning=False``) sobre los
   mejores representantes de cada familia (incluida ``seq@t0.50`` / ``t0.70``,
   ``linpool``, ``logpool``, ``borda``, ``dempster`` y ``egate``).

Cumple ``NCL-EVAL-1.1``, no toca ``blind`` y guarda todo en SQLite + ledger.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.naive_bayes import ComplementNB
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

V8_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V8_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_a2_model2vec import LocalModel2VecEncoder, find_cached_potion_dir  # noqa: E402
from eval_cached_onnx import ONNXMiniLMEncoder, _find_snapshot  # noqa: E402
from eval_frk3_permutations import _dispatch_topology  # noqa: E402
from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402
from run_measurements import (  # noqa: E402
    HISTORY_MARKDOWN,
    _semantic_v02_slices,
    render_history,
)

from ncl.bayesian import apply_temperature_scaling, fit_temperature_scaling  # noqa: E402
from ncl.composition import (  # noqa: E402
    DEFAULT_DB_PATH,
    CosinePrototypeClassifier,
    ResultsDB,
    borda_rank_pool,
    compute_hybrid_metrics,
    dempster_shafer_pool,
    generate_topology_recipes,
    linear_prob_pool,
    log_opinion_pool,
)
from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_many_to_ledger,
    build_record,
    load_ledger,
    sha256_file,
)
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402
from ncl.optimization import RegularizedMahalanobisClassifier, run_entropy_cost_gate  # noqa: E402
from ncl.vector_space.geometry import AllButTheTop, Whitener  # noqa: E402

V8_DIR = V8_REPO_ROOT / "experiments" / "FRK_V8_GRAND_SWEEP"
LAYA_CACHE_NPZ = V8_REPO_ROOT / "datos" / "laya_probs_v02.npz"


def _rec_v8(  # noqa: PLR0913
    sys_id: str,
    split: str,
    rows: list[dict[str, Any]],
    data_dir: Path,
    classes: list[str],
    probs: np.ndarray,
    size_mb: float,
    constituent_f1s: list[float],
    constituent_probs: list[np.ndarray],
    fusion_name: str | None = None,
    group: str = "grand_sweep",
) -> dict[str, Any]:
    pred_idx = np.argmax(probs, axis=1)
    gold = [r["intent_group"] for r in rows]
    preds = [classes[int(i)] for i in pred_idx]
    confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
    f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
    hyb = compute_hybrid_metrics(f1, constituent_f1s, constituent_probs, approx_size_mb=size_mb)
    return build_record(
        experiment_id="FRK8",
        task="intent_group",
        system_id=sys_id,
        dataset_id="semantic_v0.2",
        split=split,
        dataset_sha256=sha256_file(data_dir / split / "data.jsonl"),
        gold=gold,
        pred=preds,
        confidences=confs,
        slices=_semantic_v02_slices(rows),
        efficiency={"approx_total_size_mb": round(size_mb, 2)},
        context={"group": group, "recipe": {"encoders": [sys_id], "fusion": fusion_name}, "hybrid_metrics": hyb},
    )


def _calibrate(pmap: dict[str, np.ndarray], y_val: list[int]) -> dict[str, np.ndarray]:
    t_val = fit_temperature_scaling(pmap["val"], y_val)
    return {sp: apply_temperature_scaling(pmap[sp], t_val) for sp in ("val", "test", "transfer")}


def main() -> int:
    t0 = time.perf_counter()
    data_dir = DEFAULT_DATA_DIR
    splits = {sp: load_split(data_dir, sp) for sp in ("train", "val", "test", "transfer")}
    texts = {sp: [r["text"] for r in rows] for sp, rows in splits.items()}
    classes = sorted({r["intent_group"] for r in splits["train"]})
    lbl2id = {lbl: i for i, lbl in enumerate(classes)}
    train_labels = [r["intent_group"] for r in splits["train"]]
    y_train = np.asarray([lbl2id[lbl] for lbl in train_labels], dtype=int)
    y_val = [lbl2id[r["intent_group"]] for r in splits["val"]]

    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    enc_mlm = ONNXMiniLMEncoder(
        _find_snapshot("models--sentence-transformers--all-MiniLM-L6-v2", ("onnx/model_quint8_avx2.onnx", "tokenizer.json"))
    )
    enc_m2v = LocalModel2VecEncoder(find_cached_potion_dir())
    mlm = {sp: enc_mlm.encode(texts[sp]) for sp in splits}
    m2v = {sp: enc_m2v.encode(texts[sp]) for sp in splits}

    pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {}

    # --- 1) Barrido paramétrico de piezas individuales (incluyendo descartadas) ---
    a0p = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5)
    a0p.fit(texts["train"], train_labels)
    a0p_raw = {sp: a0p.clf.predict_proba(a0p._transform(texts[sp], fit=False)) for sp in ("val", "test", "transfer")}
    pieces["tfidf+ling26--logreg+ts"] = (_calibrate(a0p_raw, y_val), 0.8)

    cnb_vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    x_tr_nb = hstack([cnb_vec.fit_transform(texts["train"]), csr_matrix(ling["train"] * 0.5)]).tocsr()
    for alpha in (0.1, 0.5, 1.0):
        cnb = ComplementNB(alpha=alpha).fit(x_tr_nb, y_train)
        raw = {sp: cnb.predict_proba(hstack([cnb_vec.transform(texts[sp]), csr_matrix(ling[sp] * 0.5)]).tocsr()) for sp in ("val", "test", "transfer")}
        pieces[f"tfidf+ling26--comp_nb@a{alpha:g}"] = (raw, 0.8)

    et = ExtraTreesClassifier(n_estimators=200, class_weight="balanced", random_state=42, n_jobs=1).fit(x_tr_nb, y_train)
    pieces["tfidf+ling26--extratrees"] = (
        {sp: et.predict_proba(hstack([cnb_vec.transform(texts[sp]), csr_matrix(ling[sp] * 0.5)]).tocsr()) for sp in ("val", "test", "transfer")},
        1.2,
    )

    for tag, embs, sz in (("minilm_int8", mlm, 22.4), ("model2vec", m2v, 506.4)):
        sc = StandardScaler().fit(embs["train"])
        x_tr = sc.transform(embs["train"])

        # LDA shrinkage sweep + calibrado TS
        for sh in (0.05, 0.25, 0.5, "auto"):
            lda = LinearDiscriminantAnalysis(solver="lsqr", shrinkage=sh).fit(x_tr, y_train)
            raw = {sp: lda.predict_proba(sc.transform(embs[sp])) for sp in ("val", "test", "transfer")}
            pieces[f"{tag}--lda@sh{sh}+ts"] = (_calibrate(raw, y_val), sz)

        # Mahalanobis OAS calibrado TS (antes tenia ECE 0.68-0.71 sin TS!)
        mhl = RegularizedMahalanobisClassifier(mode="oas", temperature=1.0).fit(x_tr, y_train)
        mhl_raw = {sp: mhl.predict_proba(sc.transform(embs[sp])) for sp in ("val", "test", "transfer")}
        pieces[f"{tag}--mahal_oas+ts"] = (_calibrate(mhl_raw, y_val), sz)

        # LogReg C sweep
        for c_val in (0.2, 1.0, 5.0):
            lr = LogisticRegression(max_iter=1000, C=c_val, class_weight="balanced", random_state=42).fit(x_tr, y_train)
            raw = {sp: lr.predict_proba(sc.transform(embs[sp])) for sp in ("val", "test", "transfer")}
            pieces[f"{tag}--logreg@C{c_val:g}"] = (raw, sz)

        # CosinePrototype + MLP64
        proto = CosinePrototypeClassifier(temperature=10.0).fit(embs["train"], y_train)
        pieces[f"{tag}--cos_proto"] = ({sp: proto.predict_proba(embs[sp]) for sp in ("val", "test", "transfer")}, sz)

        mlp = MLPClassifier(hidden_layer_sizes=(64,), max_iter=300, alpha=1e-2, random_state=42).fit(x_tr, y_train)
        pieces[f"{tag}--mlp64"] = ({sp: mlp.predict_proba(sc.transform(embs[sp])) for sp in ("val", "test", "transfer")}, sz)

        # Re-evaluación explícita de geometrías descartadas (|abtt1 y |whiten)
        abtt = AllButTheTop(n_components=1).fit(embs["train"])
        lr_ab = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(abtt.transform(embs["train"]), y_train)
        pieces[f"{tag}|abtt1--logreg"] = ({sp: lr_ab.predict_proba(abtt.transform(embs[sp])) for sp in ("val", "test", "transfer")}, sz)

        wh = Whitener().fit(embs["train"])
        lr_wh = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(wh.transform(embs["train"]), y_train)
        pieces[f"{tag}|whiten--logreg"] = ({sp: lr_wh.predict_proba(wh.transform(embs[sp])) for sp in ("val", "test", "transfer")}, sz)

    if LAYA_CACHE_NPZ.exists():
        lc = np.load(LAYA_CACHE_NPZ)
        laya_raw = {sp: lc[sp] for sp in ("val", "test", "transfer")}
        pieces["laya_int4--zeroshot+ts"] = (_calibrate(laya_raw, y_val), 240.6)

    # Registrar todas las piezas puras del barrido paramétrico
    single_f1: dict[str, dict[str, float]] = {}
    records: list[dict[str, Any]] = []
    for name, (pmap, sz) in pieces.items():
        single_f1[name] = {}
        for sp in ("test", "transfer"):
            gold = [r["intent_group"] for r in splits[sp]]
            pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
            single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))
            records.append(_rec_v8(name, sp, splits[sp], data_dir, classes, pmap[sp], sz, [], [], group="pure_sweep"))

    # --- 2) Gran batidora SIN PODA sobre los mejores de cada familia + descartados ---
    trios = (
        # Élite calibrada (Mahalanobis+TS + LDA+TS + A0+ + M2V)
        ("tfidf+ling26--logreg+ts", "minilm_int8--mahal_oas+ts", "model2vec--logreg@C1"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--lda@sh0.5+ts", "model2vec--logreg@C1"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--mahal_oas+ts", "model2vec--mahal_oas+ts"),
        ("tfidf+ling26--comp_nb@a0.1", "minilm_int8--lda@sh0.5+ts", "model2vec--logreg@C1"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--cos_proto", "model2vec--logreg@C0.2"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--mahal_oas+ts", "model2vec--mlp64"),
        # Re-prueba explícita de geometrías descartadas (|abtt1 y |whiten) en tríos
        ("tfidf+ling26--logreg+ts", "minilm_int8|abtt1--logreg", "model2vec--logreg@C1"),
        ("tfidf+ling26--logreg+ts", "minilm_int8|whiten--logreg", "model2vec--logreg@C1"),
    )

    for trio in trios:
        total_mb = sum(pieces[n][1] for n in trio)
        for sp in ("test", "transfer"):
            seq = [pieces[n][0][sp] for n in trio]
            f1s = [single_f1[n][sp] for n in trio]
            for fn_name, fn_p in (
                ("linpool", linear_prob_pool(seq)),
                ("logpool", log_opinion_pool(seq)),
                ("borda", borda_rank_pool(seq)),
                ("dempster", dempster_shafer_pool(seq)[0]),
            ):
                records.append(_rec_v8(f"{fn_name}({','.join(trio)})", sp, splits[sp], data_dir, classes, fn_p, total_mb, f1s, seq, fusion_name=fn_name))

        # SIN PODA (incluye seq@t0.50, seq@t0.70, seq@t0.80, seq@t0.85, entropy, margin, res_seq, agree)
        topo_recipes = generate_topology_recipes(
            trio,
            seq_thresholds=(0.50, 0.70, 0.85),
            min_k=3,
            max_k=3,
            use_default_pruning=False,
        )
        for rec_spec in topo_recipes:
            names = rec_spec.encoders
            topology = str(rec_spec.params["topology"])
            for sp in ("test", "transfer"):
                seq = [pieces[n][0][sp] for n in names]
                f1s = [single_f1[n][sp] for n in names]
                sys_id, out_p = _dispatch_topology(topology, rec_spec.params, seq, names)
                records.append(_rec_v8(sys_id, sp, splits[sp], data_dir, classes, out_p, total_mb, f1s, seq, fusion_name=topology))

    # Punto dulce de Entropy Gating sobre el nuevo trío calibrado Mahalanobis+TS
    gate_trio = ("tfidf+ling26--logreg+ts", "minilm_int8--mahal_oas+ts", "model2vec--logreg@C1")
    gt_mb = sum(pieces[n][1] for n in gate_trio)
    for ent_thr, min_m in ((0.45, 0.25), (0.65, 0.20), (0.85, 0.15), (0.95, 0.10)):
        for sp in ("test", "transfer"):
            seq = [pieces[n][0][sp] for n in gate_trio]
            f1s = [single_f1[n][sp] for n in gate_trio]
            out_g, _ = run_entropy_cost_gate(seq, entropy_threshold=ent_thr, min_margin=min_m)
            records.append(
                _rec_v8(f"egate({'->'.join(gate_trio)})@h{ent_thr:.2f}_m{min_m:.2f}", sp, splits[sp], data_dir, classes, out_g, gt_mb, f1s, seq, fusion_name="entropy_cost_gate")
            )

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in records)
        db_total = db.count()
    ledger_added = append_many_to_ledger(records, LEDGER_PATH)
    HISTORY_MARKDOWN.write_text(render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n")
    elapsed_s = time.perf_counter() - t0

    pure_test = sorted([r for r in records if r["context"].get("group") == "pure_sweep" and r["dataset"]["split"] == "test"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["ece"]), reverse=True)
    top_test = sorted([r for r in records if r["dataset"]["split"] == "test"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:20]
    top_tr = sorted([r for r in records if r["dataset"]["split"] == "transfer"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:12]

    lines = [
        "# Frankenstein v8 — Gran barrido SIN poda y búsqueda de punto dulce (`NCL-EVAL-1.1`)",
        "",
        f"> Ejecutado con **`use_default_pruning=False`**. Tiempo total: **{elapsed_s:.1f} s** ({len(records)} registros). Total SQLite: **{db_total}**.",
        "",
        "## 1. Ranking completo de piezas puras y parámetros (`test`)",
        "",
        "| Modelo puro / parámetro | Acc | Macro-F1 | MCC | ECE | AURC |",
        "|---|---|---|---|---|---|",
    ]
    for r in pure_test:
        m, c = r["metrics"], r["calibration"]
        lines.append(f"| `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} |")
    lines.extend(["", "## 2. Top 20 global en `test` (sin poda)", "", "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_test, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.extend(["", "## 3. Top 12 global en `transfer` (sin poda)", "", "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_tr, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.append("")

    V8_DIR.mkdir(parents=True, exist_ok=True)
    (V8_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (V8_DIR / "summary.json").write_text(
        json.dumps({"protocol": PROTOCOL.version, "elapsed_s": round(elapsed_s, 2), "measured": len(records), "db_added": db_added, "db_total": db_total, "ledger_added": ledger_added}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"FRK_V8 elapsed={elapsed_s:.1f}s measured={len(records)} db_added={db_added} db_total={db_total} ledger_new={ledger_added}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
