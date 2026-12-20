#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Frankenstein v9 — Las 6 familias matemáticas restantes en ``semantic_v0.2``:
1. ``GraphLaplacianClassifier`` (Label Spreading en forma cerrada).
2. ``SinkhornPrototypeClassifier`` (Transporte Óptimo entrópico).
3. ``PoincareBallPrototypeClassifier`` (Geometría hiperbólica en bola de Poincaré).
4. ``Sparse Group Lasso`` sobre grupos de rasgos ``ling26``.
5. ``Isotonic top-1``, ``Dirichlet L2`` y ``BMA`` (Bayesian Model Averaging).
6. ``Chow's Rule`` con matriz de costes asimétrica real (``prohibir ↔ autorizar``).

Se evalúa **cada pieza nueva sola primero**, luego se pasan las nuevas familias
a la batidora completa (``logpool``, ``dempster``, ``bma``, ``generate_topology_recipes``).
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.preprocessing import StandardScaler

V9_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V9_REPO_ROOT / "src"))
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

from ncl.bayesian import (  # noqa: E402
    apply_dirichlet_calibration,
    apply_isotonic_top1,
    apply_temperature_scaling,
    chow_cost_decision,
    fit_bayesian_model_averaging_weights,
    fit_dirichlet_calibration,
    fit_isotonic_top1,
    fit_temperature_scaling,
)
from ncl.composition import (  # noqa: E402
    DEFAULT_DB_PATH,
    ResultsDB,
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
from ncl.graph_theory import GraphLaplacianClassifier  # noqa: E402
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402
from ncl.optimization import (  # noqa: E402
    PoincareBallPrototypeClassifier,
    RegularizedMahalanobisClassifier,
    SinkhornPrototypeClassifier,
    sparse_group_lasso_weights,
)

V9_DIR = V9_REPO_ROOT / "experiments" / "FRK_V9_ALL_MATH"


def _rec_v9(  # noqa: PLR0913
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
    group: str = "frk9",
) -> dict[str, Any]:
    pred_idx = np.argmax(probs, axis=1)
    gold = [r["intent_group"] for r in rows]
    preds = [classes[int(i)] for i in pred_idx]
    confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
    f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
    hyb = compute_hybrid_metrics(f1, constituent_f1s, constituent_probs, approx_size_mb=size_mb)
    return build_record(
        experiment_id="FRK9",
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
    y_test = [lbl2id[r["intent_group"]] for r in splits["test"]]
    n_cls = len(classes)

    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    enc_mlm = ONNXMiniLMEncoder(
        _find_snapshot("models--sentence-transformers--all-MiniLM-L6-v2", ("onnx/model_quint8_avx2.onnx", "tokenizer.json"))
    )
    enc_m2v = LocalModel2VecEncoder(find_cached_potion_dir())
    mlm = {sp: enc_mlm.encode(texts[sp]) for sp in splits}
    m2v = {sp: enc_m2v.encode(texts[sp]) for sp in splits}

    pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {}

    # Campeones previos
    a0p = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5)
    a0p.fit(texts["train"], train_labels)
    a0p_raw = {sp: a0p.clf.predict_proba(a0p._transform(texts[sp], fit=False)) for sp in ("val", "test", "transfer")}
    t_a0p = fit_temperature_scaling(a0p_raw["val"], y_val)
    pieces["tfidf+ling26--logreg+ts"] = ({sp: apply_temperature_scaling(a0p_raw[sp], t_a0p) for sp in ("val", "test", "transfer")}, 0.8)

    sc_mlm = StandardScaler().fit(mlm["train"])
    mhl = RegularizedMahalanobisClassifier(mode="oas").fit(sc_mlm.transform(mlm["train"]), y_train)
    mhl_raw = {sp: mhl.predict_proba(sc_mlm.transform(mlm[sp])) for sp in ("val", "test", "transfer")}
    t_mhl = fit_temperature_scaling(mhl_raw["val"], y_val)
    pieces["minilm_int8--mahal_oas+ts"] = ({sp: apply_temperature_scaling(mhl_raw[sp], t_mhl) for sp in ("val", "test", "transfer")}, 22.4)

    sc_m2v = StandardScaler().fit(m2v["train"])
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(sc_m2v.transform(m2v["train"]), y_train)
    pieces["model2vec--logreg"] = ({sp: lr_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}, 506.4)

    # --- 1) NUEVAS FAMILIAS PURAS (medidas SOLAS primero) ---
    new_pure_names: list[str] = []

    # a) Sparse Group Lasso sobre ling26 (4 grupos naturales de rasgos)
    sgl_groups = (range(0, 7), range(7, 13), range(13, 20), range(20, ling["train"].shape[1]))
    sgl_w = sparse_group_lasso_weights(ling["train"], y_train, sgl_groups, lam_group=0.05, lam_l1=0.02)
    sgl_vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    x_tr_sgl = hstack([sgl_vec.fit_transform(texts["train"]), csr_matrix(ling["train"] * (sgl_w * 0.8))]).tocsr()
    clf_sgl = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(x_tr_sgl, y_train)
    sgl_raw = {sp: clf_sgl.predict_proba(hstack([sgl_vec.transform(texts[sp]), csr_matrix(ling[sp] * (sgl_w * 0.8))]).tocsr()) for sp in ("val", "test", "transfer")}
    t_sgl = fit_temperature_scaling(sgl_raw["val"], y_val)
    nm = "tfidf+ling26_sgl--logreg+ts"
    pieces[nm] = ({sp: apply_temperature_scaling(sgl_raw[sp], t_sgl) for sp in ("val", "test", "transfer")}, 0.8)
    new_pure_names.append(nm)

    # b) Graph Laplacian, Sinkhorn Optimal Transport, y Poincaré Ball
    for tag, embs, sz in (("minilm_int8", mlm, 22.4), ("model2vec", m2v, 506.4)):
        lap = GraphLaplacianClassifier(alpha=0.5, gamma=10.0).fit(embs["train"], y_train)
        nm_lap = f"{tag}--laplacian"
        pieces[nm_lap] = ({sp: lap.predict_proba(embs[sp]) for sp in ("val", "test", "transfer")}, sz)
        new_pure_names.append(nm_lap)

        sk = SinkhornPrototypeClassifier(n_bins=16, reg=0.15, temperature=8.0).fit(embs["train"], y_train)
        nm_sk = f"{tag}--sinkhorn_ot"
        pieces[nm_sk] = ({sp: sk.predict_proba(embs[sp]) for sp in ("val", "test", "transfer")}, sz)
        new_pure_names.append(nm_sk)

        pc = PoincareBallPrototypeClassifier(max_norm=0.85, temperature=3.0).fit(embs["train"], y_train)
        nm_pc = f"{tag}--poincare"
        pieces[nm_pc] = ({sp: pc.predict_proba(embs[sp]) for sp in ("val", "test", "transfer")}, sz)
        new_pure_names.append(nm_pc)

    # c) Calibración avanzada: Isotonic top-1 y Dirichlet L2 sobre model2vec--logreg
    iso = fit_isotonic_top1(pieces["model2vec--logreg"][0]["val"], y_val)
    pieces["model2vec--logreg+isotonic"] = ({sp: apply_isotonic_top1(pieces["model2vec--logreg"][0][sp], iso) for sp in ("val", "test", "transfer")}, 506.4)
    new_pure_names.append("model2vec--logreg+isotonic")

    d_bundle = fit_dirichlet_calibration(pieces["model2vec--logreg"][0]["val"], y_val, c_reg=0.5)
    pieces["model2vec--logreg+dirichlet"] = ({sp: apply_dirichlet_calibration(pieces["model2vec--logreg"][0][sp], d_bundle) for sp in ("val", "test", "transfer")}, 506.4)
    new_pure_names.append("model2vec--logreg+dirichlet")

    single_f1: dict[str, dict[str, float]] = {}
    records: list[dict[str, Any]] = []
    for name, (pmap, sz) in pieces.items():
        single_f1[name] = {}
        for sp in ("test", "transfer"):
            gold = [r["intent_group"] for r in splits[sp]]
            pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
            single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))
            if name in new_pure_names:
                records.append(_rec_v9(name, sp, splits[sp], data_dir, classes, pmap[sp], sz, [], [], group="pure_new"))

    # --- 2) BATIDORA V9: BMA + Dempster + Logpool + Permutaciones completas ---
    trios = (
        ("tfidf+ling26_sgl--logreg+ts", "minilm_int8--laplacian", "model2vec--logreg"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--laplacian", "model2vec--logreg"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--poincare", "model2vec--logreg"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--sinkhorn_ot", "model2vec--logreg"),
        ("tfidf+ling26_sgl--logreg+ts", "minilm_int8--mahal_oas+ts", "model2vec--logreg+isotonic"),
        ("tfidf+ling26_sgl--logreg+ts", "minilm_int8--mahal_oas+ts", "model2vec--logreg"),
    )
    bma_summary: list[dict[str, Any]] = []
    for trio in trios:
        total_mb = sum(pieces[n][1] for n in trio)
        val_seq = [pieces[n][0]["val"] for n in trio]
        bma_w = fit_bayesian_model_averaging_weights(val_seq, y_val, beta=1.0)
        for sp in ("test", "transfer"):
            seq = [pieces[n][0][sp] for n in trio]
            f1s = [single_f1[n][sp] for n in trio]
            bma_p = linear_prob_pool(seq, weights=bma_w)
            rec_bma = _rec_v9(f"bma({','.join(trio)})", sp, splits[sp], data_dir, classes, bma_p, total_mb, f1s, seq, fusion_name="bma")
            records.append(rec_bma)
            if sp == "test":
                bma_summary.append({"trio": list(trio), "weights": [round(w, 3) for w in bma_w], "test_f1": rec_bma["metrics"]["macro_f1"], "test_ece": rec_bma["calibration"]["ece"]})
            records.append(_rec_v9(f"logpool({','.join(trio)})", sp, splits[sp], data_dir, classes, log_opinion_pool(seq), total_mb, f1s, seq, fusion_name="logpool"))
            records.append(_rec_v9(f"dempster({','.join(trio)})", sp, splits[sp], data_dir, classes, dempster_shafer_pool(seq)[0], total_mb, f1s, seq, fusion_name="dempster"))

        for rec_spec in generate_topology_recipes(trio, min_k=3, max_k=3):
            names = rec_spec.encoders
            topology = str(rec_spec.params["topology"])
            for sp in ("test", "transfer"):
                seq = [pieces[n][0][sp] for n in names]
                f1s = [single_f1[n][sp] for n in names]
                sys_id, out_p = _dispatch_topology(topology, rec_spec.params, seq, names)
                records.append(_rec_v9(sys_id, sp, splits[sp], data_dir, classes, out_p, total_mb, f1s, seq, fusion_name=topology))

    # --- 3) CHOW'S RULE con matriz de costes asimétrica (prohibir <-> autorizar = 5.0) ---
    cm = np.ones((n_cls, n_cls), dtype=float) - np.eye(n_cls)
    if "prohibir" in lbl2id and "autorizar" in lbl2id:
        i_p, i_a = lbl2id["prohibir"], lbl2id["autorizar"]
        cm[i_p, i_a] = 5.0
        cm[i_a, i_p] = 5.0
    if "prohibir" in lbl2id and "ordenar" in lbl2id:
        i_p, i_o = lbl2id["prohibir"], lbl2id["ordenar"]
        cm[i_p, i_o] = 5.0
        cm[i_o, i_p] = 5.0
    chow_rows = [
        chow_cost_decision(pieces["model2vec--logreg"][0]["test"], y_test, cm, reject_cost=rc)
        for rc in (0.15, 0.30, 0.50, 0.80)
    ]

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in records)
        db_total = db.count()
    ledger_added = append_many_to_ledger(records, LEDGER_PATH)
    HISTORY_MARKDOWN.write_text(render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n")
    elapsed_s = time.perf_counter() - t0

    pure_rows = sorted([r for r in records if r["context"].get("group") == "pure_new" and r["dataset"]["split"] == "test"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["ece"]), reverse=True)
    top_test = sorted([r for r in records if r["dataset"]["split"] == "test"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:15]
    top_tr = sorted([r for r in records if r["dataset"]["split"] == "transfer"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:10]

    lines = [
        "# Frankenstein v9 — Las 6 familias matemáticas adicionales (`NCL-EVAL-1.1`)",
        "",
        f"> Tiempo total: **{elapsed_s:.1f} s** ({len(records)} registros). Total SQLite: **{db_total}**.",
        "",
        "## 1. Baselines puros nuevos (`test`)",
        "",
        "| Modelo puro | Acc | Macro-F1 | MCC | ECE | AURC |",
        "|---|---|---|---|---|---|",
    ]
    for r in pure_rows:
        m, c = r["metrics"], r["calibration"]
        lines.append(f"| `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} |")
    lines.extend(["", "## 2. Regla de Chow (costes asimétricos `prohibir ↔ autorizar/ordenar = 5.0`)", "", "| Coste rechazo `r` | Cobertura | Acc selectiva | Coste medio | Coste sin rechazo |", "|---:|---:|---:|---:|---:|"])
    for ch in chow_rows:
        lines.append(f"| {ch['reject_cost']:.2f} | {ch['coverage']:.4f} | {ch['selective_accuracy']:.4f} | **{ch['mean_cost']:.4f}** | {ch['always_predict_cost']:.4f} |")
    lines.extend(["", "## 3. Top 15 en `test`", "", "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_test, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.extend(["", "## 4. Top 10 en `transfer`", "", "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_tr, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.append("")

    V9_DIR.mkdir(parents=True, exist_ok=True)
    (V9_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (V9_DIR / "summary.json").write_text(
        json.dumps({"protocol": PROTOCOL.version, "elapsed_s": round(elapsed_s, 2), "measured": len(records), "db_added": db_added, "db_total": db_total, "ledger_added": ledger_added, "sgl_zero_features": int(np.sum(sgl_w == 0.0)), "chow": chow_rows, "bma": bma_summary}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"FRK_V9 elapsed={elapsed_s:.1f}s measured={len(records)} db_added={db_added} db_total={db_total} ledger_new={ledger_added} sgl_zeros={int(np.sum(sgl_w == 0.0))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
