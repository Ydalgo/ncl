#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Barrido completo sobre ``semantic_v0.3`` para los 5 pesos plata
``w ∈ {0.0, 0.10, 0.25, 0.50, 1.00}`` (``NCL-EVAL-1.1``).

Por cada peso ``w``:
1. Evalúa las piezas puras (``a0+``, ``a0+_sgl``, ``char_wb``, ``mlm_lda``,
   ``mlm_mahal+beta``, ``m2v_lr``, ``m2v_en``).
2. Ejecuta la batidora completa (``linpool``, ``logpool``, ``dempster``, ``median``,
   ``bma`` + todas las permutaciones ordenadas de ``generate_topology_recipes``).
3. Mide ``silent_error_rate`` de ``Dempster strict`` en ``test`` y slice puro ``v0.2``.

Guarda todo en SQLite (``datos/resultados_hibridos.db``) y en
``experiments/HISTORIAL_MEDICIONES.jsonl`` sin textos crudos ni acceso a ``blind``.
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
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.preprocessing import StandardScaler

WS_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WS_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_frankenstein_v11_safety import _eval_fallback_profile  # noqa: E402
from eval_frk3_permutations import _dispatch_topology  # noqa: E402
from eval_semantic_v02 import load_split  # noqa: E402
from run_measurements import HISTORY_MARKDOWN, render_history  # noqa: E402

from ncl.bayesian import (  # noqa: E402
    apply_beta_calibration,
    apply_temperature_scaling,
    fit_bayesian_model_averaging_weights,
    fit_beta_calibration,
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
    median_prob_pool,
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
from ncl.optimization import RegularizedMahalanobisClassifier, sparse_group_lasso_weights  # noqa: E402

V03_DATA_DIR = WS_REPO_ROOT / "data" / "processed" / "semantic_v0.3"
V03_EMB_NPZ = WS_REPO_ROOT / "datos" / "embeddings_v03.npz"
OUT_DIR = WS_REPO_ROOT / "experiments" / "V03_FULL_W_SWEEP"
SILVER_WEIGHTS = (0.0, 0.10, 0.25, 0.50, 1.00)


def _cal_ts(pmap: dict[str, np.ndarray], y_val: list[int]) -> dict[str, np.ndarray]:
    t_val = fit_temperature_scaling(pmap["val"], y_val)
    return {sp: apply_temperature_scaling(pmap[sp], t_val) for sp in ("val", "test", "transfer")}


def _rec_ws(  # noqa: PLR0913
    sys_id: str,
    split: str,
    rows: list[dict[str, Any]],
    classes: list[str],
    probs: np.ndarray,
    size_mb: float,
    constituent_f1s: list[float],
    constituent_probs: list[np.ndarray],
    sw: float,
    fusion_name: str | None = None,
) -> dict[str, Any]:
    pred_idx = np.argmax(probs, axis=1)
    gold = [r["intent_group"] for r in rows]
    preds = [classes[int(i)] for i in pred_idx]
    confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
    f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
    hyb = compute_hybrid_metrics(f1, constituent_f1s, constituent_probs, approx_size_mb=size_mb)
    slices = {
        "origin_v02_core": [r.get("origin_dataset") == "semantic_v0.2" for r in rows],
        "origin_tatoeba_silver": [r.get("origin_dataset") == "tatoeba_es_silver" for r in rows],
    }
    return build_record(
        experiment_id="V03_WS",
        task="intent_group",
        system_id=sys_id,
        dataset_id="semantic_v0.3",
        split=split,
        dataset_sha256=sha256_file(V03_DATA_DIR / split / "data.jsonl"),
        gold=gold,
        pred=preds,
        confidences=confs,
        slices=slices,
        efficiency={"approx_total_size_mb": round(size_mb, 2)},
        context={"silver_weight": sw, "recipe": {"encoders": [sys_id], "fusion": fusion_name}, "hybrid_metrics": hyb},
    )


def main() -> int:
    t0 = time.perf_counter()
    splits = {sp: load_split(V03_DATA_DIR, sp) for sp in ("train", "val", "test", "transfer")}
    texts = {sp: [r["text"] for r in rows] for sp, rows in splits.items()}
    classes = sorted({r["intent_group"] for r in splits["train"]})
    lbl2id = {lbl: i for i, lbl in enumerate(classes)}
    y_train = np.asarray([lbl2id[r["intent_group"]] for r in splits["train"]], dtype=int)
    y_val = [lbl2id[r["intent_group"]] for r in splits["val"]]
    y_test = np.asarray([lbl2id[r["intent_group"]] for r in splits["test"]], dtype=int)

    is_core_tr = np.asarray([r.get("origin_dataset") == "semantic_v0.2" for r in splits["train"]], dtype=bool)
    core_mask_te = np.asarray([r.get("origin_dataset") == "semantic_v0.2" for r in splits["test"]], dtype=bool)

    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    cached = np.load(V03_EMB_NPZ)
    mlm = {sp: cached[f"mlm_{sp}"] for sp in ("train", "val", "test", "transfer")}
    m2v = {sp: cached[f"m2v_{sp}"] for sp in ("train", "val", "test", "transfer")}

    # Precalcular matrices dispersas y scalers (fijos para todos los w)
    word_vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    xw_tr = word_vec.fit_transform(texts["train"])
    xw = {sp: word_vec.transform(texts[sp]) for sp in ("val", "test", "transfer")}
    cvec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True)
    xc_tr = cvec.fit_transform(texts["train"])
    xc = {sp: cvec.transform(texts[sp]) for sp in ("val", "test", "transfer")}

    sgl_groups = (range(0, 7), range(7, 13), range(13, 20), range(20, ling["train"].shape[1]))
    sgl_w = sparse_group_lasso_weights(ling["train"][is_core_tr], y_train[is_core_tr], sgl_groups, lam_group=0.05, lam_l1=0.02)
    x_a0_tr = hstack([xw_tr, csr_matrix(ling["train"] * 0.5)]).tocsr()
    x_sgl_tr = hstack([xw_tr, csr_matrix(ling["train"] * (sgl_w * 0.8))]).tocsr()

    sc_mlm = StandardScaler().fit(mlm["train"][is_core_tr])
    xm_mlm_tr = sc_mlm.transform(mlm["train"])
    mhl = RegularizedMahalanobisClassifier(mode="oas").fit(xm_mlm_tr[is_core_tr], y_train[is_core_tr])
    bp_mhl = fit_beta_calibration(mhl.predict_proba(sc_mlm.transform(mlm["val"])), y_val)
    p_mhl_fixed = {sp: apply_beta_calibration(mhl.predict_proba(sc_mlm.transform(mlm[sp])), bp_mhl) for sp in ("val", "test", "transfer")}

    sc_m2v = StandardScaler().fit(m2v["train"][is_core_tr])
    xm_m2v_tr = sc_m2v.transform(m2v["train"])

    all_records: list[dict[str, Any]] = []
    per_w_best: list[dict[str, Any]] = []

    for sw in SILVER_WEIGHTS:
        weights = np.where(is_core_tr, 1.0, sw).astype(np.float64)
        keep = is_core_tr if sw == 0.0 else slice(None)
        sw_kw: dict[str, Any] = {} if sw == 0.0 else {"sample_weight": weights}

        pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {}

        c_a0 = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(x_a0_tr[keep], y_train[keep], **sw_kw)
        pieces["a0+"] = (_cal_ts({sp: c_a0.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * 0.5)]).tocsr()) for sp in ("val", "test", "transfer")}, y_val), 0.8)

        c_sgl = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(x_sgl_tr[keep], y_train[keep], **sw_kw)
        pieces["a0+_sgl"] = (_cal_ts({sp: c_sgl.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * (sgl_w * 0.8))]).tocsr()) for sp in ("val", "test", "transfer")}, y_val), 0.8)

        c_ch = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(xc_tr[keep], y_train[keep], **sw_kw)
        pieces["char_wb"] = (_cal_ts({sp: c_ch.predict_proba(xc[sp]) for sp in ("val", "test", "transfer")}, y_val), 1.0)

        # LDA no acepta sample_weight en sklearn; repetimos únicamente si sw==0.0 (core) o sw==1.0 (todo)
        lda = LinearDiscriminantAnalysis(solver="lsqr", shrinkage=0.5).fit(xm_mlm_tr[is_core_tr if sw == 0.0 else slice(None)], y_train[is_core_tr if sw == 0.0 else slice(None)])
        pieces["mlm_lda"] = (_cal_ts({sp: lda.predict_proba(sc_mlm.transform(mlm[sp])) for sp in ("val", "test", "transfer")}, y_val), 22.4)
        pieces["mlm_mahal"] = (p_mhl_fixed, 22.4)

        c_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(xm_m2v_tr[keep], y_train[keep], **sw_kw)
        pieces["m2v_lr"] = ({sp: c_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}, 126.6)

        c_en = LogisticRegression(l1_ratio=0.5, solver="saga", C=1.0, max_iter=500, class_weight="balanced", random_state=42).fit(xm_m2v_tr[keep], y_train[keep], **sw_kw)
        pieces["m2v_en"] = ({sp: c_en.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}, 126.6)

        single_f1: dict[str, dict[str, float]] = {}
        w_records: list[dict[str, Any]] = []
        for nm, (pmap, sz) in pieces.items():
            single_f1[nm] = {}
            for sp in ("test", "transfer"):
                gold = [r["intent_group"] for r in splits[sp]]
                pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
                single_f1[nm][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))
                w_records.append(_rec_ws(f"{nm}@w{sw:.2f}", sp, splits[sp], classes, pmap[sp], sz, [], [], sw))

        trios = (
            ("a0+_sgl", "mlm_mahal", "m2v_lr"),
            ("a0+_sgl", "mlm_lda", "m2v_lr"),
            ("char_wb", "mlm_mahal", "m2v_lr"),
            ("mlm_mahal", "m2v_en", "a0+_sgl"),
        )
        for trio in trios:
            total_mb = sum(pieces[n][1] for n in trio)
            val_seq = [pieces[n][0]["val"] for n in trio]
            bma_w = fit_bayesian_model_averaging_weights(val_seq, y_val, beta=1.0)
            for sp in ("test", "transfer"):
                seq = [pieces[n][0][sp] for n in trio]
                f1s = [single_f1[n][sp] for n in trio]
                for fn_name, fn_p in (
                    ("linpool", linear_prob_pool(seq)),
                    ("logpool", log_opinion_pool(seq)),
                    ("dempster", dempster_shafer_pool(seq)[0]),
                    ("median", median_prob_pool(seq)),
                    ("bma", linear_prob_pool(seq, weights=bma_w)),
                ):
                    w_records.append(_rec_ws(f"{fn_name}({','.join(trio)})@w{sw:.2f}", sp, splits[sp], classes, fn_p, total_mb, f1s, seq, sw, fusion_name=fn_name))

            for rec_spec in generate_topology_recipes(trio, seq_thresholds=(0.85,), min_k=3, max_k=3, use_default_pruning=False):
                names = rec_spec.encoders
                topology = str(rec_spec.params["topology"])
                for sp in ("test", "transfer"):
                    seq = [pieces[n][0][sp] for n in names]
                    f1s = [single_f1[n][sp] for n in names]
                    sys_id, out_p = _dispatch_topology(topology, rec_spec.params, seq, names)
                    w_records.append(_rec_ws(f"{sys_id}@w{sw:.2f}", sp, splits[sp], classes, out_p, total_mb, f1s, seq, sw, fusion_name=topology))

        best_te = max([r for r in w_records if r["dataset"]["split"] == "test"], key=lambda r: r["metrics"]["macro_f1"])
        pd_te, _ = dempster_shafer_pool([pieces[n][0]["test"] for n in ("a0+_sgl", "mlm_mahal", "m2v_lr")])
        saf_all = _eval_fallback_profile(pd_te, y_test, classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)
        saf_core = _eval_fallback_profile(pd_te[core_mask_te], y_test[core_mask_te], classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)
        per_w_best.append(
            {
                "w": sw,
                "best_id": best_te["system_id"],
                "test_acc": best_te["metrics"]["accuracy"],
                "test_f1": best_te["metrics"]["macro_f1"],
                "test_mcc": best_te["metrics"]["mcc"],
                "dempster_silent_all": saf_all["silent_errors_n"],
                "dempster_accept_all_pct": round(saf_all["accept_rate"] * 100.0, 1),
                "dempster_silent_core": saf_core["silent_errors_n"],
            }
        )
        all_records.extend(w_records)

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in all_records)
        db_total = db.count()
    ledger_added = append_many_to_ledger(all_records, LEDGER_PATH)
    HISTORY_MARKDOWN.write_text(render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n")
    elapsed_s = time.perf_counter() - t0

    top_test = sorted([r for r in all_records if r["dataset"]["split"] == "test"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:15]
    top_tr = sorted([r for r in all_records if r["dataset"]["split"] == "transfer"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:10]

    lines = [
        "# Barrido completo `semantic_v0.3` × 5 pesos plata (`w ∈ {0, 0.10, 0.25, 0.50, 1.00}`)",
        "",
        f"> Tiempo total: **{elapsed_s:.1f} s** ({len(all_records)} registros). Total SQLite: **{db_total}**.",
        "",
        "## 1. Mejor receta por peso `w` (`test n=172`)",
        "",
        "| `w` | Mejor receta | Acc | Macro-F1 | MCC | `dempster` err. sil. (all / core) | Acepta local |",
        "|---:|---|---:|---:|---:|---|---:|",
    ]
    for pw in per_w_best:
        lines.append(
            f"| **{pw['w']:.2f}** | `{pw['best_id']}` | {pw['test_acc']:.4f} | **{pw['test_f1']:.4f}** | "
            f"{pw['test_mcc']:.4f} | **{pw['dempster_silent_all']} / {pw['dempster_silent_core']}** | {pw['dempster_accept_all_pct']:.1f}% |"
        )
    lines.extend(["", "## 2. Top 15 global en `test` (`n=172`)", "", "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_test, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.extend(["", "## 3. Top 10 global en `transfer` (`n=88`)", "", "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_tr, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (OUT_DIR / "summary.json").write_text(
        json.dumps({"protocol": PROTOCOL.version, "elapsed_s": round(elapsed_s, 2), "measured": len(all_records), "db_added": db_added, "db_total": db_total, "ledger_added": ledger_added, "per_w_best": per_w_best}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"V03_FULL_W_SWEEP elapsed={elapsed_s:.1f}s measured={len(all_records)} db_added={db_added} db_total={db_total} ledger_new={ledger_added}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
