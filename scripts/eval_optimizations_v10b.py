#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Fase B — Optimizaciones transparentes sobre ``semantic_v0.2``:
1. Cascada mínima de 2 etapas (``tfidf+ling26_sgl--logreg+ts -> model2vec--logreg``)
   sin ``MiniLM`` (0 MB extra, mínima latencia).
2. Cuantización de embeddings ``Model2Vec`` (``float32`` vs ``float16`` vs ``int8``
   simétrico por fila) midiendo ΔF1 exacto y reducción de tamaño (506 MB -> ~127/253 MB).
3. Tuning de ``onnxruntime`` (``ORT_ENABLE_ALL`` + ``intra_op_num_threads`` in 1,2,4,8)
   sobre ``all-MiniLM-L6-v2 INT8``.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import onnxruntime as ort
from scipy.sparse import csr_matrix, hstack
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, matthews_corrcoef
from sklearn.preprocessing import StandardScaler
from tokenizers import Tokenizer

B_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(B_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_cached_onnx import _find_snapshot  # noqa: E402
from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402

from ncl.bayesian import apply_temperature_scaling, expected_calibration_error, fit_temperature_scaling  # noqa: E402
from ncl.composition import run_cascade, run_policy_cascade  # noqa: E402
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402
from ncl.optimization import sparse_group_lasso_weights  # noqa: E402

OPT_DIR = B_REPO_ROOT / "experiments" / "OPT_V10B"
EMB_CACHE_NPZ = B_REPO_ROOT / "datos" / "embeddings_v02.npz"


def _quantize_int8_per_row(arr: np.ndarray) -> np.ndarray:
    """Cuantización simétrica por fila a int8 y de-cuantización fiel."""
    mat = np.asarray(arr, dtype=np.float32)
    max_abs = np.max(np.abs(mat), axis=1, keepdims=True)
    scale = np.clip(max_abs / 127.0, 1e-12, None)
    q = np.clip(np.round(mat / scale), -127, 127).astype(np.int8)
    return q.astype(np.float32) * scale


def _eval_probs(y_true: np.ndarray, probs: np.ndarray) -> dict[str, float]:
    pred = np.argmax(probs, axis=1)
    conf = probs[np.arange(len(pred)), pred]
    corr = (pred == y_true).astype(int)
    return {
        "acc": round(float(accuracy_score(y_true, pred)), 4),
        "macro_f1": round(float(f1_score(y_true, pred, average="macro", zero_division=0)), 4),
        "mcc": round(float(matthews_corrcoef(y_true, pred)), 4),
        "ece": round(float(expected_calibration_error(conf, corr)), 4),
    }


def main() -> int:
    data_dir = DEFAULT_DATA_DIR
    splits = {sp: load_split(data_dir, sp) for sp in ("train", "val", "test", "transfer")}
    texts = {sp: [r["text"] for r in rows] for sp, rows in splits.items()}
    classes = sorted({r["intent_group"] for r in splits["train"]})
    lbl2id = {lbl: i for i, lbl in enumerate(classes)}
    train_labels = [r["intent_group"] for r in splits["train"]]
    y_train = np.asarray([lbl2id[lbl] for lbl in train_labels], dtype=int)
    y_val = [lbl2id[r["intent_group"]] for r in splits["val"]]
    y_test = np.asarray([lbl2id[r["intent_group"]] for r in splits["test"]], dtype=int)
    y_tr = np.asarray([lbl2id[r["intent_group"]] for r in splits["transfer"]], dtype=int)

    cached = np.load(EMB_CACHE_NPZ)
    m2v = {sp: cached[f"m2v_{sp}"].astype(np.float32) for sp in ("train", "val", "test", "transfer")}

    # --- 1) Cascada mínima de 2 etapas (a0+_sgl -> model2vec, sin MiniLM) ---
    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in ("train", "val", "test", "transfer")}
    sgl_groups = (range(0, 7), range(7, 13), range(13, 20), range(20, ling["train"].shape[1]))
    sgl_w = sparse_group_lasso_weights(ling["train"], y_train, sgl_groups, lam_group=0.05, lam_l1=0.02)
    vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    x_tr_sgl = hstack([vec.fit_transform(texts["train"]), csr_matrix(ling["train"] * (sgl_w * 0.8))]).tocsr()
    clf_sgl = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(x_tr_sgl, y_train)
    sgl_raw = {sp: clf_sgl.predict_proba(hstack([vec.transform(texts[sp]), csr_matrix(ling[sp] * (sgl_w * 0.8))]).tocsr()) for sp in ("val", "test", "transfer")}
    t_sgl = fit_temperature_scaling(sgl_raw["val"], y_val)
    p_sgl = {sp: apply_temperature_scaling(sgl_raw[sp], t_sgl) for sp in ("test", "transfer")}

    sc_m2v = StandardScaler().fit(m2v["train"])
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(sc_m2v.transform(m2v["train"]), y_train)
    p_m2v = {sp: lr_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("test", "transfer")}

    cascade_2stage: list[dict[str, Any]] = []
    for name, fn, kwargs in (
        ("2stage:seq(a0+_sgl->m2v)@t0.85", run_cascade, {"threshold": 0.85}),
        ("2stage:entropy(a0+_sgl->m2v)@h0.70", run_policy_cascade, {"policy": "entropy", "threshold": 0.70}),
        ("2stage:entropy(a0+_sgl->m2v)@h0.90", run_policy_cascade, {"policy": "entropy", "threshold": 0.90}),
    ):
        out_te, st_te = fn([p_sgl["test"], p_m2v["test"]], stage_latencies_ms=[0.4, 0.4], **kwargs)
        out_tr, _ = fn([p_sgl["transfer"], p_m2v["transfer"]], **kwargs)
        cascade_2stage.append(
            {
                "id": name,
                "test": _eval_probs(y_test, out_te),
                "transfer": _eval_probs(y_tr, out_tr),
                "exit_rates_test": st_te["stage_exit_rates"],
                "expected_latency_ms": st_te["expected_latency_ms"],
            }
        )

    # --- 2) Cuantización de Model2Vec (float32 vs float16 vs int8) ---
    quant_rows: list[dict[str, Any]] = []
    for dtype_label, proj_mb, transform in (
        ("float32", 506.4, lambda a: a.astype(np.float32)),
        ("float16", 253.2, lambda a: a.astype(np.float16).astype(np.float32)),
        ("int8_sym_row", 126.6, _quantize_int8_per_row),
    ):
        qm = {sp: transform(m2v[sp]) for sp in ("train", "test", "transfer")}
        sc = StandardScaler().fit(qm["train"])
        clf = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(sc.transform(qm["train"]), y_train)
        te_m = _eval_probs(y_test, clf.predict_proba(sc.transform(qm["test"])))
        tr_m = _eval_probs(y_tr, clf.predict_proba(sc.transform(qm["transfer"])))
        quant_rows.append({"dtype": dtype_label, "projected_disk_mb": proj_mb, "test": te_m, "transfer": tr_m})

    # --- 3) Tuning de ONNX Runtime (ORT_ENABLE_ALL + intra_op_num_threads) ---
    snap = _find_snapshot("models--sentence-transformers--all-MiniLM-L6-v2", ("onnx/model_quint8_avx2.onnx", "tokenizer.json"))
    tok = Tokenizer.from_file(str(snap / "tokenizer.json"))
    sample_texts = texts["test"][:32]
    ort_rows: list[dict[str, Any]] = []
    for n_thr in (1, 2, 4, 8):
        opts = ort.SessionOptions()
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        opts.intra_op_num_threads = n_thr
        sess = ort.InferenceSession(str(snap / "onnx" / "model_quint8_avx2.onnx"), sess_options=opts, providers=["CPUExecutionProvider"])
        in_names = {i.name for i in sess.get_inputs()}

        def _run_one(txt: str) -> None:
            enc = tok.encode(txt)
            ids = np.asarray([enc.ids[:128]], dtype=np.int64)
            mask = np.asarray([enc.attention_mask[:128]], dtype=np.int64)
            feed: dict[str, Any] = {"input_ids": ids, "attention_mask": mask}
            if "token_type_ids" in in_names:
                feed["token_type_ids"] = np.zeros_like(ids)
            sess.run(None, feed)

        # Warmup
        _run_one(sample_texts[0])
        lats: list[float] = []
        for txt in sample_texts:
            t0 = time.perf_counter()
            _run_one(txt)
            lats.append((time.perf_counter() - t0) * 1000.0)
        p50, p95 = np.percentile(np.asarray(lats, dtype=float), [50, 95])
        ort_rows.append({"threads": n_thr, "p50_ms": round(float(p50), 3), "p95_ms": round(float(p95), 3)})

    payload = {"cascade_2stage": cascade_2stage, "model2vec_quantization": quant_rows, "onnx_thread_tuning": ort_rows}
    OPT_DIR.mkdir(parents=True, exist_ok=True)
    (OPT_DIR / "summary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# Fase B — Optimizaciones transparentes (`semantic_v0.2`)",
        "",
        "## 1. Cascada mínima de 2 etapas (`a0+_sgl -> model2vec`, sin `MiniLM`)",
        "",
        "| Cascada | Test Acc | Test F1 | Test MCC | Test ECE | Transfer F1 | Lat. esperada (ms) | Exit rates |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in cascade_2stage:
        te, tr = r["test"], r["transfer"]
        lines.append(f"| `{r['id']}` | {te['acc']:.4f} | **{te['macro_f1']:.4f}** | {te['mcc']:.4f} | {te['ece']:.4f} | {tr['macro_f1']:.4f} | **{r['expected_latency_ms']:.2f}** | `{r['exit_rates_test']}` |")
    lines.extend(["", "## 2. Cuantización de `Model2Vec` (`float32` → `float16` → `int8`)", "", "| Precisión | Tamaño proy. (MB) | Test Acc | Test F1 | Test MCC | Test ECE | Transfer F1 |", "|---|---:|---:|---:|---:|---:|---:|"])
    for q in quant_rows:
        te, tr = q["test"], q["transfer"]
        lines.append(f"| `{q['dtype']}` | **{q['projected_disk_mb']:.1f}** | {te['acc']:.4f} | **{te['macro_f1']:.4f}** | {te['mcc']:.4f} | {te['ece']:.4f} | {tr['macro_f1']:.4f} |")
    lines.extend(["", "## 3. Tuning de `onnxruntime` (`ORT_ENABLE_ALL`, `all-MiniLM-L6-v2 INT8`)", "", "| `intra_op_num_threads` | P50 (ms) | P95 (ms) |", "|---:|---:|---:|"])
    for o in ort_rows:
        lines.append(f"| {o['threads']} | **{o['p50_ms']:.3f}** | {o['p95_ms']:.3f} |")
    lines.append("")
    (OPT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
