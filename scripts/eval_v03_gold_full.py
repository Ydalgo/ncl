#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Reevaluación completa ``V03_GOLD_FULL`` sobre ``semantic_v0.3_gold`` (``NCL-EVAL-1.1``).

Aplica las 73 etiquetas revisadas por el humano (``datos/gold_reviewed.jsonl``)
**exclusivamente** sobre los splits de evaluación (``test=172``, ``transfer=88``),
con cero fuga hacia ``train``/``val``.

Cumple la regla estricta de ``AGENTS.md``: reevalúa **todos los tipos de modelos,
capas e híbridos acumulados** durante la investigación (no solo la última variante).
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
from sklearn.naive_bayes import ComplementNB
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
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
    CosinePrototypeClassifier,
    ResultsDB,
    SphericalCosinePrototypeClassifier,
    WeightedCosineKNNClassifier,
    compute_hybrid_metrics,
    condorcet_copeland_pool,
    dempster_shafer_pool,
    generate_topology_recipes,
    linear_prob_pool,
    log_opinion_pool,
    median_prob_pool,
    shapley_coalition_weights,
    trimmed_mean_prob_pool,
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

V03_DATA_DIR = REPO_ROOT / "data" / "processed" / "semantic_v0.3"
V03_EMB_NPZ = REPO_ROOT / "datos" / "embeddings_v03.npz"
GOLD_PATH = REPO_ROOT / "datos" / "gold_reviewed.jsonl"
OUT_DIR = REPO_ROOT / "experiments" / "V03_GOLD_FULL"
SILVER_WEIGHTS = (0.0, 0.10)


def _cal_ts(pmap: dict[str, np.ndarray], y_val: list[int]) -> dict[str, np.ndarray]:
    t_val = fit_temperature_scaling(pmap["val"], y_val)
    return {sp: apply_temperature_scaling(pmap[sp], t_val) for sp in ("val", "test", "transfer")}


def _apply_gold_overlay(rows: list[dict[str, Any]], gmap: dict[str, str]) -> tuple[list[dict[str, Any]], int]:
    """Devuelve copia de filas con etiquetas gold aplicadas (sin modificar train/val)."""
    out: list[dict[str, Any]] = []
    changed = 0
    for r in rows:
        nr = dict(r)
        txt = str(r.get("text", "")).strip()
        if txt in gmap and gmap[txt] != "ambigua":
            if gmap[txt] != nr["intent_group"]:
                changed += 1
            nr["intent_group"] = gmap[txt]
            nr["human_gold_override"] = True
        else:
            nr["human_gold_override"] = False
        out.append(nr)
    return out, changed


def _build_rec(  # noqa: PLR0913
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
        "human_gold_override": [bool(r.get("human_gold_override")) for r in rows],
    }
    return build_record(
        experiment_id="V03_GOLD_FULL",
        task="intent_group",
        system_id=sys_id,
        dataset_id="semantic_v0.3_gold",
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
    gold_rows = [json.loads(l) for l in GOLD_PATH.read_text(encoding="utf-8").splitlines() if l.strip()]
    gmap = {str(r["text"]).strip(): str(r["intent_group"]) for r in gold_rows if r.get("annotator_id", "perfil_a") in ("perfil_a", "revisor_a")}

    splits_raw = {sp: load_split(V03_DATA_DIR, sp) for sp in ("train", "val", "test", "transfer")}
    splits: dict[str, list[dict[str, Any]]] = {"train": splits_raw["train"], "val": splits_raw["val"]}
    splits["test"], ch_te = _apply_gold_overlay(splits_raw["test"], gmap)
    splits["transfer"], ch_tr = _apply_gold_overlay(splits_raw["transfer"], gmap)

    texts = {sp: [r["text"] for r in rows] for sp, rows in splits.items()}
    classes = sorted({r["intent_group"] for r in splits["train"]})
    lbl2id = {lbl: i for i, lbl in enumerate(classes)}
    y_train = np.asarray([lbl2id[r["intent_group"]] for r in splits["train"]], dtype=int)
    y_val = [lbl2id[r["intent_group"]] for r in splits["val"]]
    y_test = np.asarray([lbl2id[r["intent_group"]] for r in splits["test"]], dtype=int)
    y_tr = np.asarray([lbl2id[r["intent_group"]] for r in splits["transfer"]], dtype=int)

    is_core_tr = np.asarray([r.get("origin_dataset") == "semantic_v0.2" for r in splits["train"]], dtype=bool)
    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    cached = np.load(V03_EMB_NPZ)
    mlm = {sp: cached[f"mlm_{sp}"] for sp in ("train", "val", "test", "transfer")}
    m2v = {sp: cached[f"m2v_{sp}"] for sp in ("train", "val", "test", "transfer")}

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
    xm_mlm = {sp: sc_mlm.transform(mlm[sp]) for sp in ("train", "val", "test", "transfer")}
    sc_m2v = StandardScaler().fit(m2v["train"][is_core_tr])
    xm_m2v = {sp: sc_m2v.transform(m2v[sp]) for sp in ("train", "val", "test", "transfer")}

    # Modelos geométricos/grafos fijos sobre núcleo limpio v0.2
    mhl_mlm = RegularizedMahalanobisClassifier(mode="oas").fit(xm_mlm["train"][is_core_tr], y_train[is_core_tr])
    bp_mhl = fit_beta_calibration(mhl_mlm.predict_proba(xm_mlm["val"]), y_val)
    p_mhl_mlm = {sp: apply_beta_calibration(mhl_mlm.predict_proba(xm_mlm[sp]), bp_mhl) for sp in ("val", "test", "transfer")}

    mhl_m2v = RegularizedMahalanobisClassifier(mode="oas").fit(xm_m2v["train"][is_core_tr], y_train[is_core_tr])
    bp_m2v_mhl = fit_beta_calibration(mhl_m2v.predict_proba(xm_m2v["val"]), y_val)
    p_mhl_m2v = {sp: apply_beta_calibration(mhl_m2v.predict_proba(xm_m2v[sp]), bp_m2v_mhl) for sp in ("val", "test", "transfer")}

    all_records: list[dict[str, Any]] = []
    per_w_summary: list[dict[str, Any]] = []

    for sw in SILVER_WEIGHTS:
        weights = np.where(is_core_tr, 1.0, sw).astype(np.float64)
        keep = is_core_tr if sw == 0.0 else slice(None)
        sw_kw: dict[str, Any] = {} if sw == 0.0 else {"sample_weight": weights}

        pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {}

        # --- Familia dispersa + lingüística ---
        c_a0 = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(x_a0_tr[keep], y_train[keep], **sw_kw)
        pieces["a0+"] = (_cal_ts({sp: c_a0.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * 0.5)]).tocsr()) for sp in ("val", "test", "transfer")}, y_val), 0.8)

        c_sgl = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(x_sgl_tr[keep], y_train[keep], **sw_kw)
        pieces["a0+_sgl"] = (_cal_ts({sp: c_sgl.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * (sgl_w * 0.8))]).tocsr()) for sp in ("val", "test", "transfer")}, y_val), 0.8)

        c_ch = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(xc_tr[keep], y_train[keep], **sw_kw)
        pieces["char_wb"] = (_cal_ts({sp: c_ch.predict_proba(xc[sp]) for sp in ("val", "test", "transfer")}, y_val), 1.0)

        c_nb = ComplementNB(alpha=0.5).fit(x_a0_tr[keep], y_train[keep], **sw_kw)
        pieces["comp_nb"] = (_cal_ts({sp: c_nb.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * 0.5)]).tocsr()) for sp in ("val", "test", "transfer")}, y_val), 0.6)

        # --- Familia MiniLM INT8 (todos los tipos históricos) ---
        c_mlm_lr = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(xm_mlm["train"][keep], y_train[keep], **sw_kw)
        pieces["mlm_lr"] = ({sp: c_mlm_lr.predict_proba(xm_mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

        lda = LinearDiscriminantAnalysis(solver="lsqr", shrinkage=0.5).fit(xm_mlm["train"][keep], y_train[keep])
        pieces["mlm_lda"] = (_cal_ts({sp: lda.predict_proba(xm_mlm[sp]) for sp in ("val", "test", "transfer")}, y_val), 22.4)
        pieces["mlm_mahal"] = (p_mhl_mlm, 22.4)

        cp_mlm = CosinePrototypeClassifier(temperature=10.0).fit(mlm["train"][keep], y_train[keep])
        pieces["mlm_cos_proto"] = ({sp: cp_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

        sp_mlm = SphericalCosinePrototypeClassifier(temperature=10.0).fit(mlm["train"][keep], y_train[keep])
        pieces["mlm_sph_proto"] = ({sp: sp_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

        knn_mlm = WeightedCosineKNNClassifier(n_neighbors=7, temperature=12.0).fit(mlm["train"][keep], y_train[keep])
        pieces["mlm_knn"] = ({sp: knn_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

        svc_mlm = SVC(kernel="rbf", C=2.0, probability=True, class_weight="balanced", random_state=42).fit(xm_mlm["train"][keep], y_train[keep], **sw_kw)
        pieces["mlm_svc_rbf"] = ({sp: svc_mlm.predict_proba(xm_mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

        mlp_mlm = MLPClassifier(hidden_layer_sizes=(64,), max_iter=300, random_state=42).fit(xm_mlm["train"][keep], y_train[keep])
        pieces["mlm_mlp64"] = ({sp: mlp_mlm.predict_proba(xm_mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

        lap_mlm = GraphLaplacianClassifier(alpha=0.5, gamma=10.0).fit(mlm["train"][keep], y_train[keep])
        pieces["mlm_laplacian"] = ({sp: lap_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

        sk_mlm = SinkhornPrototypeClassifier(n_bins=16, reg=0.15, temperature=8.0).fit(mlm["train"][keep], y_train[keep])
        pieces["mlm_sinkhorn"] = ({sp: sk_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

        pc_mlm = PoincareBallPrototypeClassifier(max_norm=0.85, temperature=3.0).fit(mlm["train"][keep], y_train[keep])
        pieces["mlm_poincare"] = ({sp: pc_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

        # --- Familia Model2Vec ---
        c_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(xm_m2v["train"][keep], y_train[keep], **sw_kw)
        pieces["m2v_lr"] = ({sp: c_m2v.predict_proba(xm_m2v[sp]) for sp in ("val", "test", "transfer")}, 126.6)

        c_en = LogisticRegression(l1_ratio=0.5, solver="saga", C=1.0, max_iter=500, class_weight="balanced", random_state=42).fit(xm_m2v["train"][keep], y_train[keep], **sw_kw)
        pieces["m2v_en"] = ({sp: c_en.predict_proba(xm_m2v[sp]) for sp in ("val", "test", "transfer")}, 126.6)

        cp_m2v = CosinePrototypeClassifier(temperature=10.0).fit(m2v["train"][keep], y_train[keep])
        pieces["m2v_cos_proto"] = ({sp: cp_m2v.predict_proba(m2v[sp]) for sp in ("val", "test", "transfer")}, 126.6)

        sp_m2v = SphericalCosinePrototypeClassifier(temperature=10.0).fit(m2v["train"][keep], y_train[keep])
        pieces["m2v_sph_proto"] = ({sp: sp_m2v.predict_proba(m2v[sp]) for sp in ("val", "test", "transfer")}, 126.6)
        pieces["m2v_mahal"] = (p_mhl_m2v, 126.6)

        single_f1: dict[str, dict[str, float]] = {}
        w_records: list[dict[str, Any]] = []
        for nm, (pmap, sz) in pieces.items():
            single_f1[nm] = {}
            for sp in ("test", "transfer"):
                gold = [r["intent_group"] for r in splits[sp]]
                pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
                single_f1[nm][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))
                w_records.append(_build_rec(f"{nm}@w{sw:.2f}", sp, splits[sp], classes, pmap[sp], sz, [], [], sw))

        # --- Batidora completa de fusiones y topologías ---
        trios = (
            ("a0+_sgl", "mlm_mahal", "m2v_lr"),
            ("a0+_sgl", "mlm_lda", "m2v_lr"),
            ("char_wb", "mlm_mahal", "m2v_lr"),
            ("mlm_mahal", "m2v_en", "a0+_sgl"),
            ("a0+_sgl", "mlm_sph_proto", "m2v_lr"),
        )
        for trio in trios:
            total_mb = sum(pieces[n][1] for n in trio)
            val_seq = [pieces[n][0]["val"] for n in trio]
            bma_w = fit_bayesian_model_averaging_weights(val_seq, y_val, beta=1.0)
            shp_w = shapley_coalition_weights(val_seq, y_val)
            for sp in ("test", "transfer"):
                seq = [pieces[n][0][sp] for n in trio]
                f1s = [single_f1[n][sp] for n in trio]
                for fn_name, fn_p in (
                    ("linpool", linear_prob_pool(seq)),
                    ("logpool", log_opinion_pool(seq)),
                    ("dempster", dempster_shafer_pool(seq)[0]),
                    ("median", median_prob_pool(seq)),
                    ("trimmed_mean", trimmed_mean_prob_pool(seq)),
                    ("copeland", condorcet_copeland_pool(seq)),
                    ("shapley", linear_prob_pool(seq, weights=shp_w)),
                    ("bma", linear_prob_pool(seq, weights=bma_w)),
                ):
                    w_records.append(_build_rec(f"{fn_name}({','.join(trio)})@w{sw:.2f}", sp, splits[sp], classes, fn_p, total_mb, f1s, seq, sw, fusion_name=fn_name))

            for rec_spec in generate_topology_recipes(trio, seq_thresholds=(0.85,), min_k=3, max_k=3, use_default_pruning=False):
                names = rec_spec.encoders
                topology = str(rec_spec.params["topology"])
                for sp in ("test", "transfer"):
                    seq = [pieces[n][0][sp] for n in names]
                    f1s = [single_f1[n][sp] for n in names]
                    sys_id, out_p = _dispatch_topology(topology, rec_spec.params, seq, names)
                    w_records.append(_build_rec(f"{sys_id}@w{sw:.2f}", sp, splits[sp], classes, out_p, total_mb, f1s, seq, sw, fusion_name=topology))

        best_te = max([r for r in w_records if r["dataset"]["split"] == "test"], key=lambda r: r["metrics"]["macro_f1"])
        best_tr = max([r for r in w_records if r["dataset"]["split"] == "transfer"], key=lambda r: r["metrics"]["macro_f1"])
        pd_te, _ = dempster_shafer_pool([pieces[n][0]["test"] for n in ("a0+_sgl", "mlm_mahal", "m2v_lr")])
        pd_tr, _ = dempster_shafer_pool([pieces[n][0]["transfer"] for n in ("a0+_sgl", "mlm_mahal", "m2v_lr")])
        saf_te = _eval_fallback_profile(pd_te, y_test, classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)
        saf_tr = _eval_fallback_profile(pd_tr, y_tr, classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)

        per_w_summary.append({
            "w": sw,
            "best_test_id": best_te["system_id"],
            "test_acc": best_te["metrics"]["accuracy"],
            "test_f1": best_te["metrics"]["macro_f1"],
            "test_mcc": best_te["metrics"]["mcc"],
            "best_transfer_id": best_tr["system_id"],
            "transfer_f1": best_tr["metrics"]["macro_f1"],
            "dempster_test_silent": saf_te["silent_errors_n"],
            "dempster_test_accept_pct": round(saf_te["accept_rate"] * 100.0, 1),
            "dempster_transfer_silent": saf_tr["silent_errors_n"],
            "dempster_transfer_accept_pct": round(saf_tr["accept_rate"] * 100.0, 1),
        })
        all_records.extend(w_records)

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in all_records)
        db_total = db.count()
    ledger_added = append_many_to_ledger(all_records, LEDGER_PATH)
    HISTORY_MARKDOWN.write_text(render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n")
    elapsed_s = time.perf_counter() - t0

    top_test = sorted([r for r in all_records if r["dataset"]["split"] == "test"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:15]
    top_tr = sorted([r for r in all_records if r["dataset"]["split"] == "transfer"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:10]
    pures = sorted([r for r in all_records if r["dataset"]["split"] == "test" and not r["context"]["recipe"]["fusion"] and r["context"]["silver_weight"] == 0.10], key=lambda r: r["metrics"]["macro_f1"], reverse=True)

    lines = [
        "# Reevaluación completa `V03_GOLD_FULL` (`semantic_v0.3_gold`)",
        "",
        f"> **Etiquetas humanas aplicadas (sin fuga a `train`/`val`):** `test`: {ch_te} corregidas · `transfer`: {ch_tr} corregidas.",
        f"> **Ejecuciones medidas:** {len(all_records)} en **{elapsed_s:.1f} s**. Total SQLite: **{db_total}**.",
        "",
        "## 1. Comparativa `w=0.00` vs `w=0.10` en examen humano",
        "",
        "| `w` | Mejor `test` | Acc | Macro-F1 | MCC | `dempster` err. sil. (`test` / `transfer`) | Acepta local (`test` / `transfer`) |",
        "|---:|---|---:|---:|---:|---|---|",
    ]
    for s in per_w_summary:
        lines.append(
            f"| **{s['w']:.2f}** | `{s['best_test_id']}` | {s['test_acc']:.4f} | **{s['test_f1']:.4f}** | {s['test_mcc']:.4f} | "
            f"**{s['dempster_test_silent']} / {s['dempster_transfer_silent']}** | {s['dempster_test_accept_pct']:.1f}% / {s['dempster_transfer_accept_pct']:.1f}% |"
        )
    lines.extend(["", "## 2. Ranking de TODOS los modelos puros (`test gold`, `w=0.10`)", "", "| # | Modelo puro | Acc | Macro-F1 | MCC | ECE | AURC |", "|---|---|---|---|---|---|---|"])
    for i, r in enumerate(pures, 1):
        m, c = r["metrics"], r["calibration"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} |")
    lines.extend(["", "## 3. Top 15 híbridos/topologías en `test gold`", "", "| # | Receta | Acc | Macro-F1 | MCC | ECE | AURC |", "|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_test, 1):
        m, c = r["metrics"], r["calibration"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} |")
    lines.extend(["", "## 4. Top 10 en `transfer gold`", "", "| # | Receta | Acc | Macro-F1 | MCC | ECE | AURC |", "|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_tr, 1):
        m, c = r["metrics"], r["calibration"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} |")
    lines.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (OUT_DIR / "summary.json").write_text(
        json.dumps({
            "protocol": PROTOCOL.version,
            "elapsed_s": round(elapsed_s, 2),
            "measured": len(all_records),
            "db_added": db_added,
            "db_total": db_total,
            "ledger_added": ledger_added,
            "gold_changed_test": ch_te,
            "gold_changed_transfer": ch_tr,
            "per_w_summary": per_w_summary,
        }, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"V03_GOLD_FULL elapsed={elapsed_s:.1f}s measured={len(all_records)} db_added={db_added} db_total={db_total} ledger_new={ledger_added}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
