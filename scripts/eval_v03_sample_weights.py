#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Ablación controlada de ``sample_weight`` para etiquetas plata (``Tatoeba ES``)
en ``semantic_v0.3``: ``w ∈ {0.0, 0.10, 0.25, 0.50, 1.00}``.

Mide simultáneamente:
- ``v0.3`` test completo (``n=172``)
- Slice puro ``v0.2`` core test (``n=83``)
- Slice puro ``v0.2`` core transfer (``n=49``)
- ``silent_error_rate`` de ``Dempster-Shafer strict``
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
from sklearn.metrics import accuracy_score, f1_score
from sklearn.preprocessing import StandardScaler

SW_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SW_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_frankenstein_v11_safety import _eval_fallback_profile  # noqa: E402
from eval_semantic_v02 import load_split  # noqa: E402

from ncl.bayesian import apply_beta_calibration, apply_temperature_scaling, fit_beta_calibration, fit_temperature_scaling  # noqa: E402
from ncl.composition import dempster_shafer_pool  # noqa: E402
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402
from ncl.optimization import RegularizedMahalanobisClassifier, sparse_group_lasso_weights  # noqa: E402

V03_DATA_DIR = SW_REPO_ROOT / "data" / "processed" / "semantic_v0.3"
V03_EMB_NPZ = SW_REPO_ROOT / "datos" / "embeddings_v03.npz"
OUT_DIR = SW_REPO_ROOT / "experiments" / "V03_SAMPLE_WEIGHTS"


def _f1(y_true: np.ndarray, probs: np.ndarray) -> float:
    return round(float(f1_score(y_true, np.argmax(probs, axis=1), average="macro", zero_division=0)), 4)


def _acc(y_true: np.ndarray, probs: np.ndarray) -> float:
    return round(float(accuracy_score(y_true, np.argmax(probs, axis=1))), 4)


def main() -> int:
    t0 = time.perf_counter()
    splits = {sp: load_split(V03_DATA_DIR, sp) for sp in ("train", "val", "test", "transfer")}
    texts = {sp: [r["text"] for r in rows] for sp, rows in splits.items()}
    classes = sorted({r["intent_group"] for r in splits["train"]})
    lbl2id = {lbl: i for i, lbl in enumerate(classes)}
    y_train = np.asarray([lbl2id[r["intent_group"]] for r in splits["train"]], dtype=int)
    y_val = [lbl2id[r["intent_group"]] for r in splits["val"]]
    y_test = np.asarray([lbl2id[r["intent_group"]] for r in splits["test"]], dtype=int)
    y_tr = np.asarray([lbl2id[r["intent_group"]] for r in splits["transfer"]], dtype=int)

    is_core_tr_rows = np.asarray([r.get("origin_dataset") == "semantic_v0.2" for r in splits["train"]], dtype=bool)
    core_mask_te = np.asarray([r.get("origin_dataset") == "semantic_v0.2" for r in splits["test"]], dtype=bool)
    core_mask_tf = np.asarray([r.get("origin_dataset") == "semantic_v0.2" for r in splits["transfer"]], dtype=bool)

    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    cached = np.load(V03_EMB_NPZ)
    mlm = {sp: cached[f"mlm_{sp}"] for sp in ("train", "val", "test", "transfer")}
    m2v = {sp: cached[f"m2v_{sp}"] for sp in ("train", "val", "test", "transfer")}

    # Base fija MiniLM Mahalanobis OAS (entrenado solo sobre core v0.2 para evitar sesgo)
    sc_mlm = StandardScaler().fit(mlm["train"][is_core_tr_rows])
    mhl = RegularizedMahalanobisClassifier(mode="oas").fit(sc_mlm.transform(mlm["train"][is_core_tr_rows]), y_train[is_core_tr_rows])
    bp_mhl = fit_beta_calibration(mhl.predict_proba(sc_mlm.transform(mlm["val"])), y_val)
    p_mhl = {sp: apply_beta_calibration(mhl.predict_proba(sc_mlm.transform(mlm[sp])), bp_mhl) for sp in ("val", "test", "transfer")}

    word_vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    xw_tr = word_vec.fit_transform(texts["train"])
    xw = {sp: word_vec.transform(texts[sp]) for sp in ("val", "test", "transfer")}
    sgl_groups = (range(0, 7), range(7, 13), range(13, 20), range(20, ling["train"].shape[1]))
    sgl_w = sparse_group_lasso_weights(ling["train"][is_core_tr_rows], y_train[is_core_tr_rows], sgl_groups, lam_group=0.05, lam_l1=0.02)
    x_sgl_tr = hstack([xw_tr, csr_matrix(ling["train"] * (sgl_w * 0.8))]).tocsr()

    sc_m2v = StandardScaler().fit(m2v["train"][is_core_tr_rows])
    xm_tr = sc_m2v.transform(m2v["train"])

    rows_out: list[dict[str, Any]] = []
    for sw in (0.0, 0.10, 0.25, 0.50, 1.00):
        weights = np.where(is_core_tr_rows, 1.0, sw).astype(np.float64)
        if sw == 0.0:
            keep = is_core_tr_rows
            clf_sgl = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(x_sgl_tr[keep], y_train[keep])
            lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(xm_tr[keep], y_train[keep])
        else:
            clf_sgl = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(x_sgl_tr, y_train, sample_weight=weights)
            lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(xm_tr, y_train, sample_weight=weights)

        sgl_raw = {sp: clf_sgl.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * (sgl_w * 0.8))]).tocsr()) for sp in ("val", "test", "transfer")}
        t_sgl = fit_temperature_scaling(sgl_raw["val"], y_val)
        p_sgl = {sp: apply_temperature_scaling(sgl_raw[sp], t_sgl) for sp in ("val", "test", "transfer")}
        p_m2v = {sp: lr_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}

        pd_te, _ = dempster_shafer_pool([p_sgl["test"], p_mhl["test"], p_m2v["test"]])
        pd_tf, _ = dempster_shafer_pool([p_sgl["transfer"], p_mhl["transfer"], p_m2v["transfer"]])
        saf_core = _eval_fallback_profile(pd_te[core_mask_te], y_test[core_mask_te], classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)
        saf_all = _eval_fallback_profile(pd_te, y_test, classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)

        rows_out.append(
            {
                "silver_weight": sw,
                "m2v_v03_test_f1": _f1(y_test, p_m2v["test"]),
                "m2v_core_test_f1": _f1(y_test[core_mask_te], p_m2v["test"][core_mask_te]),
                "m2v_core_transfer_f1": _f1(y_tr[core_mask_tf], p_m2v["transfer"][core_mask_tf]),
                "a0sgl_core_test_f1": _f1(y_test[core_mask_te], p_sgl["test"][core_mask_te]),
                "dempster_v03_test_f1": _f1(y_test, pd_te),
                "dempster_core_test_f1": _f1(y_test[core_mask_te], pd_te[core_mask_te]),
                "dempster_core_test_acc": _acc(y_test[core_mask_te], pd_te[core_mask_te]),
                "dempster_core_transfer_f1": _f1(y_tr[core_mask_tf], pd_tf[core_mask_tf]),
                "dempster_all_silent_err": saf_all["silent_errors_n"],
                "dempster_all_accept_pct": round(saf_all["accept_rate"] * 100.0, 1),
                "dempster_core_silent_err": saf_core["silent_errors_n"],
                "dempster_core_accept_pct": round(saf_core["accept_rate"] * 100.0, 1),
            }
        )

    elapsed_s = time.perf_counter() - t0
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "summary.json").write_text(json.dumps({"elapsed_s": round(elapsed_s, 2), "results": rows_out}, indent=2) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# Ablación de `sample_weight` para plata (`Tatoeba ES`) en `semantic_v0.3`",
        "",
        f"> Tiempo total: **{elapsed_s:.1f} s**. `MiniLM--mahal_oas+beta` y `SGL` se ajustan siempre sobre el núcleo limpio `v0.2`.",
        "",
        "| `w` plata | `m2v` v0.3 F1 | `m2v` core F1 | `a0+_sgl` core F1 | `dempster` v0.3 F1 | `dempster` core Acc / F1 | `dempster` transfer F1 | Err. sil. (all / core) |",
        "|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in rows_out:
        lines.append(
            f"| **{r['silver_weight']:.2f}** | {r['m2v_v03_test_f1']:.4f} | **{r['m2v_core_test_f1']:.4f}** | "
            f"{r['a0sgl_core_test_f1']:.4f} | {r['dempster_v03_test_f1']:.4f} | "
            f"{r['dempster_core_test_acc']:.4f} / **{r['dempster_core_test_f1']:.4f}** | "
            f"{r['dempster_core_transfer_f1']:.4f} | "
            f"{r['dempster_all_silent_err']} ({r['dempster_all_accept_pct']:.1f}%) / "
            f"{r['dempster_core_silent_err']} ({r['dempster_core_accept_pct']:.1f}%) |"
        )
    lines.append("")
    (OUT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps(rows_out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
