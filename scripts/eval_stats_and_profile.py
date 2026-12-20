#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Análisis de significancia estadística (McNemar exacto) y perfilado de
optimización transparente de cascadas (bucle Python vs NumPy vectorizado)
para ``semantic_v0.2`` (sin tocar ``blind`` ni exponer textos crudos).
"""

from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import binomtest
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.preprocessing import StandardScaler

STATS_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(STATS_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_a2_model2vec import LocalModel2VecEncoder, find_cached_potion_dir  # noqa: E402
from eval_cached_onnx import ONNXMiniLMEncoder, _find_snapshot  # noqa: E402
from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402

from ncl.bayesian import apply_temperature_scaling, fit_temperature_scaling  # noqa: E402
from ncl.composition import (  # noqa: E402
    CosinePrototypeClassifier,
    run_cascade,
    run_consensus_arbiter,
)

OUT_DIR = STATS_REPO_ROOT / "experiments" / "STATS_AND_PROFILE"
LAYA_CACHE_NPZ = STATS_REPO_ROOT / "datos" / "laya_probs_v02.npz"


def run_cascade_vectorized(
    prob_sequence: list[np.ndarray],
    threshold: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Versión NumPy vectorizada de ``run_cascade`` (resultado bit-a-bit idéntico)."""
    k = len(prob_sequence)
    stack = np.stack(prob_sequence, axis=0)  # (k, n, C)
    n, _ = stack.shape[1], stack.shape[2]
    max_probs = stack.max(axis=2)  # (k, n)
    cond = max_probs[:-1] >= threshold  # (k-1, n)
    has_exit = cond.any(axis=0)
    first_exit = np.argmax(cond, axis=0)
    exit_stage = np.where(has_exit, first_exit, k - 1)
    out = stack[exit_stage, np.arange(n)]
    return out, exit_stage


def mcnemar_exact(
    y_true: np.ndarray,
    pred_a: np.ndarray,
    pred_b: np.ndarray,
) -> dict[str, Any]:
    """Test exacto binomial de McNemar sobre pares discordantes (b, c)."""
    ok_a = pred_a == y_true
    ok_b = pred_b == y_true
    b = int(np.sum(ok_a & ~ok_b))  # A acierta, B falla
    c = int(np.sum(~ok_a & ok_b))  # A falla, B acierta
    n_disc = b + c
    p_val = float(binomtest(b, n_disc, 0.5).pvalue) if n_disc > 0 else 1.0
    return {
        "a_only_correct": b,
        "b_only_correct": c,
        "discordant": n_disc,
        "p_value_exact": round(p_val, 4),
        "significant_005": p_val < 0.05,
        "acc_a": round(float(accuracy_score(y_true, pred_a)), 4),
        "acc_b": round(float(accuracy_score(y_true, pred_b)), 4),
    }


def _split_context(rows: list[dict[str, Any]]) -> dict[str, Any]:
    counts = Counter(r["intent_group"] for r in rows)
    n = len(rows)
    lengths = [len(r["text"]) for r in rows]
    words = [len(r["text"].split()) for r in rows]
    return {
        "n": n,
        "n_classes": len(counts),
        "min_support": min(counts.values()) if counts else 0,
        "max_support": max(counts.values()) if counts else 0,
        "classes_lt_5": sum(1 for v in counts.values() if v < 5),
        "one_example_acc_step_pct": round(100.0 / n, 2) if n else 0.0,
        "chars_median": round(float(np.median(lengths)), 1) if lengths else 0.0,
        "words_median": round(float(np.median(words)), 1) if words else 0.0,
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

    context = {sp: _split_context(rows) for sp, rows in splits.items()}

    # Modelos clave
    a0p = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5)
    a0p.fit(texts["train"], train_labels)
    t_a0p = fit_temperature_scaling(a0p.clf.predict_proba(a0p._transform(texts["val"], fit=False)), y_val)
    p_a0p = {sp: apply_temperature_scaling(a0p.clf.predict_proba(a0p._transform(texts[sp], fit=False)), t_a0p) for sp in ("test", "transfer")}

    enc_mlm = ONNXMiniLMEncoder(
        _find_snapshot("models--sentence-transformers--all-MiniLM-L6-v2", ("onnx/model_quint8_avx2.onnx", "tokenizer.json"))
    )
    enc_m2v = LocalModel2VecEncoder(find_cached_potion_dir())
    mlm = {sp: enc_mlm.encode(texts[sp]) for sp in ("train", "test", "transfer")}
    m2v = {sp: enc_m2v.encode(texts[sp]) for sp in ("train", "test", "transfer")}

    sc_mlm = StandardScaler().fit(mlm["train"])
    lr_mlm = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(sc_mlm.transform(mlm["train"]), y_train)
    p_mlm_lr = {sp: lr_mlm.predict_proba(sc_mlm.transform(mlm[sp])) for sp in ("test", "transfer")}

    lda_mlm = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(sc_mlm.transform(mlm["train"]), y_train)
    p_mlm_lda = {sp: lda_mlm.predict_proba(sc_mlm.transform(mlm[sp])) for sp in ("test", "transfer")}

    proto_mlm = CosinePrototypeClassifier(temperature=10.0).fit(mlm["train"], y_train)
    p_cos = {sp: proto_mlm.predict_proba(mlm[sp]) for sp in ("test", "transfer")}

    sc_m2v = StandardScaler().fit(m2v["train"])
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(sc_m2v.transform(m2v["train"]), y_train)
    p_m2v = {sp: lr_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("test", "transfer")}

    # Topologías campeonas en test
    p_seq_best, _ = run_cascade([p_a0p["test"], p_cos["test"], p_m2v["test"]], threshold=0.85)
    p_agree_prev, _ = run_consensus_arbiter(p_a0p["test"], p_mlm_lr["test"], p_m2v["test"], arbiter_mode="replace")

    comparisons: list[dict[str, Any]] = []
    for label, pa, pb, y_gold, sp in (
        ("a0+_vs_model2vec", p_a0p["test"], p_m2v["test"], y_test, "test"),
        ("a0+_vs_seq_best", p_a0p["test"], p_seq_best, y_test, "test"),
        ("model2vec_vs_seq_best", p_m2v["test"], p_seq_best, y_test, "test"),
        ("agree_prev_vs_seq_best", p_agree_prev, p_seq_best, y_test, "test"),
        ("minilm_logreg_vs_minilm_lda", p_mlm_lr["test"], p_mlm_lda["test"], y_test, "test"),
    ):
        res = mcnemar_exact(y_gold, np.argmax(pa, axis=1), np.argmax(pb, axis=1))
        res["pair"] = label
        res["split"] = sp
        res["f1_a"] = round(float(f1_score(y_gold, np.argmax(pa, axis=1), average="macro", zero_division=0)), 4)
        res["f1_b"] = round(float(f1_score(y_gold, np.argmax(pb, axis=1), average="macro", zero_division=0)), 4)
        comparisons.append(res)

    if LAYA_CACHE_NPZ.exists():
        laya_tf = np.load(LAYA_CACHE_NPZ)["transfer"]
        p_agree_tf, _ = run_consensus_arbiter(p_cos["transfer"], laya_tf, p_a0p["transfer"], arbiter_mode="replace")
        res_tf = mcnemar_exact(y_tr, np.argmax(p_a0p["transfer"], axis=1), np.argmax(p_agree_tf, axis=1))
        res_tf["pair"] = "a0+_vs_agree_cos_laya_a0+"
        res_tf["split"] = "transfer"
        res_tf["f1_a"] = round(float(f1_score(y_tr, np.argmax(p_a0p["transfer"], axis=1), average="macro", zero_division=0)), 4)
        res_tf["f1_b"] = round(float(f1_score(y_tr, np.argmax(p_agree_tf, axis=1), average="macro", zero_division=0)), 4)
        comparisons.append(res_tf)

    # Perfilado transparente: bucle Python vs NumPy vectorizado
    rng = np.random.default_rng(42)
    profile_rows: list[dict[str, Any]] = []
    for n_rows in (83, 10_000, 100_000):
        seq_bench = [rng.dirichlet(np.ones(14), size=n_rows) for _ in range(3)]
        t0 = time.perf_counter()
        out_py, _ = run_cascade(seq_bench, threshold=0.25)
        ms_py = (time.perf_counter() - t0) * 1000.0

        t1 = time.perf_counter()
        out_np, _ = run_cascade_vectorized(seq_bench, threshold=0.25)
        ms_np = (time.perf_counter() - t1) * 1000.0

        assert np.allclose(out_py, out_np), "Divergencia entre Python y NumPy vectorizado"
        profile_rows.append(
            {
                "n_rows": n_rows,
                "python_loop_ms": round(ms_py, 3),
                "numpy_vectorized_ms": round(ms_np, 3),
                "speedup_x": round(ms_py / max(ms_np, 1e-6), 2),
                "identical_output": True,
            }
        )

    payload = {"dataset_context": context, "mcnemar_comparisons": comparisons, "cascade_profile": profile_rows}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "summary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# Significancia estadística (McNemar) y perfilado de cascadas",
        "",
        "## 1. Contexto de `semantic_v0.2` (sin textos crudos)",
        "",
        "| Split | n | Clases | Soporte min/max | Clases <5 | Paso 1 frase | Mediana chars | Mediana palabras |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for sp, ctx in context.items():
        lines.append(
            f"| `{sp}` | {ctx['n']} | {ctx['n_classes']} | {ctx['min_support']}/{ctx['max_support']} | "
            f"{ctx['classes_lt_5']} | {ctx['one_example_acc_step_pct']:.2f}% | {ctx['chars_median']:.1f} | {ctx['words_median']:.1f} |"
        )
    lines.extend(
        [
            "",
            "## 2. Test exacto de McNemar entre modelos clave",
            "",
            "| Split | Comparación (A vs B) | F1 A → B | Acc A → B | Solo A | Solo B | p-valor | ¿Signif. p<0,05? |",
            "|---|---|---|---|---:|---:|---:|---|",
        ]
    )
    for c in comparisons:
        sig = "Sí" if c["significant_005"] else "No (ruido plausible)"
        lines.append(
            f"| `{c['split']}` | `{c['pair']}` | {c['f1_a']:.4f} → **{c['f1_b']:.4f}** | "
            f"{c['acc_a']:.4f} → {c['acc_b']:.4f} | {c['a_only_correct']} | {c['b_only_correct']} | "
            f"{c['p_value_exact']:.4f} | {sig} |"
        )
    lines.extend(
        [
            "",
            "## 3. Perfilado transparente: bucle Python vs NumPy vectorizado (`run_cascade`)",
            "",
            "| n frases | Bucle Python (ms) | NumPy vectorizado (ms) | Aceleración | Salida idéntica |",
            "|---:|---:|---:|---:|---|",
        ]
    )
    for pr in profile_rows:
        lines.append(
            f"| {pr['n_rows']:,} | {pr['python_loop_ms']:.3f} | **{pr['numpy_vectorized_ms']:.3f}** | "
            f"**{pr['speedup_x']:.1f}×** | Sí |"
        )
    lines.append("")
    (OUT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
