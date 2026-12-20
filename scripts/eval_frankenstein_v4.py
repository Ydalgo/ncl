#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Frankenstein v4: nuevas familias matemáticas (RKHS SVC-RBF, Procesos
Gaussianos, LDA de Fisher, k-NN coseno ponderado, ExtraTrees y fusión
Dempster-Shafer con ignorancia explícita).

1. Mide primero **cada pieza nueva sola** (baseline puro) en ``NCL-EVAL-1.1`` + SQLite.
2. Selecciona las mejores nuevas piezas por ``val`` Macro-F1 (sin tocar ``blind``)
   y las mezcla con los campeones previos mediante ``dempster_shafer_pool``,
   ``logpool`` y ``generate_topology_recipes()`` (con poda automática activa).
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
from sklearn.gaussian_process import GaussianProcessClassifier
from sklearn.gaussian_process.kernels import RBF
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

V4_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V4_REPO_ROOT / "src"))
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
    WeightedCosineKNNClassifier,
    compute_hybrid_metrics,
    dempster_shafer_pool,
    generate_topology_recipes,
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

V4_DIR = V4_REPO_ROOT / "experiments" / "FRK_V4_MATH"


def _rec_v4(  # noqa: PLR0913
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
    extra_ctx: dict[str, Any] | None = None,
) -> dict[str, Any]:
    pred_idx = np.argmax(probs, axis=1)
    gold = [r["intent_group"] for r in rows]
    preds = [classes[int(i)] for i in pred_idx]
    confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
    f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
    hyb = compute_hybrid_metrics(f1, constituent_f1s, constituent_probs, approx_size_mb=size_mb)
    ctx: dict[str, Any] = {
        "recipe": {"encoders": [sys_id], "fusion": fusion_name},
        "hybrid_metrics": hyb,
    }
    if extra_ctx:
        ctx.update(extra_ctx)
    return build_record(
        experiment_id="FRK4",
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
        context=ctx,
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

    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    enc_mlm = ONNXMiniLMEncoder(
        _find_snapshot(
            "models--sentence-transformers--all-MiniLM-L6-v2",
            ("onnx/model_quint8_avx2.onnx", "tokenizer.json"),
        )
    )
    enc_m2v = LocalModel2VecEncoder(find_cached_potion_dir())
    mlm = {sp: enc_mlm.encode(texts[sp]) for sp in splits}
    m2v = {sp: enc_m2v.encode(texts[sp]) for sp in splits}

    pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {}

    # Campeones de referencia
    a0p = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5)
    a0p.fit(texts["train"], train_labels)
    t_a0p = fit_temperature_scaling(
        a0p.clf.predict_proba(a0p._transform(texts["val"], fit=False)), y_val
    )
    pieces["tfidf+ling26--logreg+ts"] = (
        {
            sp: apply_temperature_scaling(
                a0p.clf.predict_proba(a0p._transform(texts[sp], fit=False)), t_a0p
            )
            for sp in ("val", "test", "transfer")
        },
        0.8,
    )
    proto_mlm = CosinePrototypeClassifier(temperature=10.0).fit(mlm["train"], y_train)
    pieces["minilm_int8--cos_proto"] = (
        {sp: proto_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")},
        22.4,
    )
    sc_m2v_ref = StandardScaler().fit(m2v["train"])
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42)
    lr_m2v.fit(sc_m2v_ref.transform(m2v["train"]), y_train)
    pieces["model2vec--logreg"] = (
        {sp: lr_m2v.predict_proba(sc_m2v_ref.transform(m2v[sp])) for sp in ("val", "test", "transfer")},
        506.4,
    )

    # --- 1) NUEVAS FAMILIAS MATEMÁTICAS (evaluadas primero SOLAS) ---
    new_pure_names: list[str] = []

    for tag, embs, sz in (("minilm_int8", mlm, 22.4), ("model2vec", m2v, 506.4)):
        sc = StandardScaler().fit(embs["train"])
        x_tr = sc.transform(embs["train"])

        # a) RKHS: SVM con kernel RBF
        svc = SVC(kernel="rbf", C=2.0, probability=True, class_weight="balanced", random_state=42)
        svc.fit(x_tr, y_train)
        nm = f"{tag}--svc_rbf"
        pieces[nm] = ({sp: svc.predict_proba(sc.transform(embs[sp])) for sp in ("val", "test", "transfer")}, sz)
        new_pure_names.append(nm)

        # b) Proceso Gaussiano (incertidumbre epistémica nativa)
        gpc = GaussianProcessClassifier(kernel=1.0 * RBF(1.0), random_state=42, n_restarts_optimizer=0)
        gpc.fit(x_tr, y_train)
        nm = f"{tag}--gpc"
        pieces[nm] = ({sp: gpc.predict_proba(sc.transform(embs[sp])) for sp in ("val", "test", "transfer")}, sz)
        new_pure_names.append(nm)

        # c) LDA de Fisher con shrinkage automático (óptimo para n pequeño / d alto)
        lda = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")
        lda.fit(x_tr, y_train)
        nm = f"{tag}--lda"
        pieces[nm] = ({sp: lda.predict_proba(sc.transform(embs[sp])) for sp in ("val", "test", "transfer")}, sz)
        new_pure_names.append(nm)

        # d) k-NN ponderado por coseno
        knn = WeightedCosineKNNClassifier(n_neighbors=11, temperature=12.0).fit(embs["train"], y_train)
        nm = f"{tag}--cos_knn"
        pieces[nm] = ({sp: knn.predict_proba(embs[sp]) for sp in ("val", "test", "transfer")}, sz)
        new_pure_names.append(nm)

    # e) Árboles no lineales: ExtraTrees sobre TF-IDF+ling26 y sobre Model2Vec
    et_vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    x_tr_et = hstack([et_vec.fit_transform(texts["train"]), csr_matrix(ling["train"] * 0.5)]).tocsr()
    et_tfidf = ExtraTreesClassifier(n_estimators=200, class_weight="balanced", random_state=42, n_jobs=1)
    et_tfidf.fit(x_tr_et, y_train)
    nm = "tfidf+ling26--extratrees"
    pieces[nm] = (
        {
            sp: et_tfidf.predict_proba(hstack([et_vec.transform(texts[sp]), csr_matrix(ling[sp] * 0.5)]).tocsr())
            for sp in ("val", "test", "transfer")
        },
        1.2,
    )
    new_pure_names.append(nm)

    et_m2v = ExtraTreesClassifier(n_estimators=200, class_weight="balanced", random_state=42, n_jobs=1)
    et_m2v.fit(m2v["train"], y_train)
    nm = "model2vec--extratrees"
    pieces[nm] = (
        {sp: et_m2v.predict_proba(m2v[sp]) for sp in ("val", "test", "transfer")},
        506.4,
    )
    new_pure_names.append(nm)

    single_f1: dict[str, dict[str, float]] = {}
    records: list[dict[str, Any]] = []
    for name, (pmap, sz) in pieces.items():
        single_f1[name] = {}
        for sp in ("val", "test", "transfer"):
            gold = [r["intent_group"] for r in splits[sp]]
            pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
            single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))
            if sp in ("test", "transfer") and name in new_pure_names:
                records.append(_rec_v4(name, sp, splits[sp], data_dir, classes, pmap[sp], sz, [], []))

    # --- 2) BATIDORA V4: mejores piezas nuevas (según val) + campeones previos ---
    # Selección por familia sin mirar test ni blind
    best_mlm_new = max(
        [n for n in new_pure_names if n.startswith("minilm_int8--")],
        key=lambda n: single_f1[n]["val"],
    )
    best_m2v_new = max(
        [n for n in new_pure_names if n.startswith("model2vec--")],
        key=lambda n: single_f1[n]["val"],
    )
    best_tfidf_new = "tfidf+ling26--extratrees"

    trios = (
        ("tfidf+ling26--logreg+ts", best_mlm_new, "model2vec--logreg"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--cos_proto", best_m2v_new),
        (best_tfidf_new, best_mlm_new, best_m2v_new),
        ("tfidf+ling26--logreg+ts", best_mlm_new, best_m2v_new),
    )

    for trio in trios:
        total_mb = sum(pieces[n][1] for n in trio)
        for sp in ("test", "transfer"):
            seq = [pieces[n][0][sp] for n in trio]
            f1s = [single_f1[n][sp] for n in trio]
            ds_probs, mean_k = dempster_shafer_pool(seq)
            records.append(
                _rec_v4(
                    f"dempster({','.join(trio)})",
                    sp,
                    splits[sp],
                    data_dir,
                    classes,
                    ds_probs,
                    total_mb,
                    f1s,
                    seq,
                    fusion_name="dempster_shafer",
                    extra_ctx={"dempster_mean_conflict_k": round(mean_k, 4)},
                )
            )
            lp_probs = log_opinion_pool(seq)
            records.append(
                _rec_v4(
                    f"logpool({','.join(trio)})",
                    sp,
                    splits[sp],
                    data_dir,
                    classes,
                    lp_probs,
                    total_mb,
                    f1s,
                    seq,
                    fusion_name="logpool",
                )
            )

        # Permutaciones completas de orden con poda automática activa
        topo_recipes = generate_topology_recipes(trio, min_k=3, max_k=3)
        for rec_spec in topo_recipes:
            names = rec_spec.encoders
            topology = str(rec_spec.params["topology"])
            for sp in ("test", "transfer"):
                seq = [pieces[n][0][sp] for n in names]
                f1s = [single_f1[n][sp] for n in names]
                sys_id, out_probs = _dispatch_topology(topology, rec_spec.params, seq, names)
                records.append(
                    _rec_v4(
                        sys_id,
                        sp,
                        splits[sp],
                        data_dir,
                        classes,
                        out_probs,
                        total_mb,
                        f1s,
                        seq,
                        fusion_name=topology,
                    )
                )

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in records)
        db_total = db.count()
    ledger_added = append_many_to_ledger(records, LEDGER_PATH)
    HISTORY_MARKDOWN.write_text(
        render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n"
    )
    elapsed_s = time.perf_counter() - t0

    pure_rows = sorted(
        [r for r in records if r["system_id"] in new_pure_names and r["dataset"]["split"] == "test"],
        key=lambda r: r["metrics"]["macro_f1"],
        reverse=True,
    )
    top_test = sorted(
        [r for r in records if r["dataset"]["split"] == "test"],
        key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]),
        reverse=True,
    )[:15]
    top_transfer = sorted(
        [r for r in records if r["dataset"]["split"] == "transfer"],
        key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]),
        reverse=True,
    )[:10]

    lines = [
        "# Frankenstein v4 — Kernels, GPC, LDA, k-NN coseno, ExtraTrees y Dempster-Shafer (`NCL-EVAL-1.1`)",
        "",
        f"> Tiempo total: **{elapsed_s:.1f} s** ({len(records)} registros). Mejores piezas nuevas en `val`: `{best_mlm_new}`, `{best_m2v_new}`. Total SQLite: **{db_total}**.",
        "",
        "## 1. Baselines puros nuevos (`test`)",
        "",
        "| Modelo puro | Acc | Macro-F1 | MCC | ECE | AURC |",
        "|---|---|---|---|---|---|",
    ]
    for r in pure_rows:
        m = r["metrics"]
        c = r["calibration"]
        lines.append(
            f"| `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | "
            f"{m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} |"
        )
    lines.extend(
        [
            "",
            "## 2. Top 15 en `test` (puras + Dempster-Shafer + permutaciones completas)",
            "",
            "| # | Receta / modelo | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |",
            "|---|---|---|---|---|---|---|---|",
        ]
    )
    for idx, r in enumerate(top_test, 1):
        m = r["metrics"]
        c = r["calibration"]
        h = r["context"]["hybrid_metrics"]
        lines.append(
            f"| {idx} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | "
            f"{m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |"
        )
    lines.extend(
        [
            "",
            "## 3. Top 10 en `transfer`",
            "",
            "| # | Receta / modelo | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |",
            "|---|---|---|---|---|---|---|---|",
        ]
    )
    for idx, r in enumerate(top_transfer, 1):
        m = r["metrics"]
        c = r["calibration"]
        h = r["context"]["hybrid_metrics"]
        lines.append(
            f"| {idx} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | "
            f"{m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |"
        )
    lines.append("")

    V4_DIR.mkdir(parents=True, exist_ok=True)
    (V4_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (V4_DIR / "summary.json").write_text(
        json.dumps(
            {
                "protocol": PROTOCOL.version,
                "elapsed_s": round(elapsed_s, 2),
                "measured": len(records),
                "db_added": db_added,
                "db_total": db_total,
                "ledger_added": ledger_added,
                "selected_by_val": {
                    "minilm": best_mlm_new,
                    "model2vec": best_m2v_new,
                    "tfidf": best_tfidf_new,
                },
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(
        f"FRK_V4 elapsed={elapsed_s:.1f}s measured={len(records)} db_added={db_added} db_total={db_total} ledger_new={ledger_added}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
