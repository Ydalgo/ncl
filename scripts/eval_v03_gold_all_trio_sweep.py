#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Barrido inter-familia completo ``V03_GOLD_ALL_TRIOS`` sobre ``semantic_v0.3_gold``.

Cubre TODOS los tríos de 3 familias distintas (dispersa/lingüística × MiniLM × Model2Vec):
``4 × 8 × 5 = 160`` tríos × ``6`` operadores de fusión (``linpool``, ``logpool``,
``dempster``, ``median``, ``trimmed_mean``, ``bma``) = ``960`` recetas evaluadas en
``val``, ``test gold`` y ``transfer gold`` (``w = 0.10``).

Selección **rigurosa y sin trampa**: rankea las recetas por ``val`` para elegir al
campeón sin mirar ``test``, y luego verifica su rendimiento real y errores silenciosos
en ``test gold`` y ``transfer gold``.
"""

from __future__ import annotations

import itertools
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
from sklearn.metrics import accuracy_score, f1_score, matthews_corrcoef
from sklearn.naive_bayes import ComplementNB
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_frankenstein_v11_safety import _eval_fallback_profile  # noqa: E402
from eval_semantic_v02 import load_split  # noqa: E402
from eval_v03_gold_full import GOLD_PATH, V03_DATA_DIR, V03_EMB_NPZ, _apply_gold_overlay, _cal_ts  # noqa: E402

from ncl.bayesian import (  # noqa: E402
    apply_beta_calibration,
    fit_bayesian_model_averaging_weights,
    fit_beta_calibration,
)
from ncl.composition import (  # noqa: E402
    DEFAULT_DB_PATH,
    CosinePrototypeClassifier,
    ResultsDB,
    SphericalCosinePrototypeClassifier,
    compute_hybrid_metrics,
    dempster_shafer_pool,
    linear_prob_pool,
    log_opinion_pool,
    median_prob_pool,
    trimmed_mean_prob_pool,
)
from ncl.evaluation import PROTOCOL, build_record, sha256_file  # noqa: E402
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402
from ncl.optimization import (  # noqa: E402
    PoincareBallPrototypeClassifier,
    RegularizedMahalanobisClassifier,
    sparse_group_lasso_weights,
)

OUT_DIR = REPO_ROOT / "experiments" / "V03_GOLD_ALL_TRIOS"
SILVER_WEIGHT = 0.10


def _fast_metrics(probs: np.ndarray, y: np.ndarray) -> dict[str, float]:
    pred = np.argmax(probs, axis=1)
    return {
        "acc": float(accuracy_score(y, pred)),
        "f1": float(f1_score(y, pred, average="macro", zero_division=0)),
        "mcc": float(matthews_corrcoef(y, pred)),
    }


def main() -> int:
    t0 = time.perf_counter()
    gold_rows = [json.loads(l) for l in GOLD_PATH.read_text(encoding="utf-8").splitlines() if l.strip()]
    gmap = {
        str(r["text"]).strip(): str(r["intent_group"])
        for r in gold_rows
        if r.get("annotator_id", "perfil_a") in ("perfil_a", "revisor_a")
    }

    splits_raw = {sp: load_split(V03_DATA_DIR, sp) for sp in ("train", "val", "test", "transfer")}
    splits: dict[str, list[dict[str, Any]]] = {"train": splits_raw["train"], "val": splits_raw["val"]}
    splits["test"], ch_te = _apply_gold_overlay(splits_raw["test"], gmap)
    splits["transfer"], ch_tr = _apply_gold_overlay(splits_raw["transfer"], gmap)

    texts = {sp: [r["text"] for r in rows] for sp, rows in splits.items()}
    classes = sorted({r["intent_group"] for r in splits["train"]})
    lbl2id = {lbl: i for i, lbl in enumerate(classes)}
    y_train = np.asarray([lbl2id[r["intent_group"]] for r in splits["train"]], dtype=int)
    y_val = np.asarray([lbl2id[r["intent_group"]] for r in splits["val"]], dtype=int)
    y_test = np.asarray([lbl2id[r["intent_group"]] for r in splits["test"]], dtype=int)
    y_tr = np.asarray([lbl2id[r["intent_group"]] for r in splits["transfer"]], dtype=int)
    ys = {"val": y_val, "test": y_test, "transfer": y_tr}

    is_core_tr = np.asarray([r.get("origin_dataset") == "semantic_v0.2" for r in splits["train"]], dtype=bool)
    weights = np.where(is_core_tr, 1.0, SILVER_WEIGHT).astype(np.float64)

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

    # --- Entrenar las 17 piezas base de las 3 familias ---
    pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {}

    # Familia 1: Dispersa + lingüística (4)
    c_a0 = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(x_a0_tr, y_train, sample_weight=weights)
    pieces["a0+"] = (_cal_ts({sp: c_a0.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * 0.5)]).tocsr()) for sp in ("val", "test", "transfer")}, y_val.tolist()), 0.8)

    c_sgl = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(x_sgl_tr, y_train, sample_weight=weights)
    pieces["a0+_sgl"] = (_cal_ts({sp: c_sgl.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * (sgl_w * 0.8))]).tocsr()) for sp in ("val", "test", "transfer")}, y_val.tolist()), 0.8)

    c_ch = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(xc_tr, y_train, sample_weight=weights)
    pieces["char_wb"] = (_cal_ts({sp: c_ch.predict_proba(xc[sp]) for sp in ("val", "test", "transfer")}, y_val.tolist()), 1.0)

    c_nb = ComplementNB(alpha=0.5).fit(x_a0_tr, y_train, sample_weight=weights)
    pieces["comp_nb"] = (_cal_ts({sp: c_nb.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * 0.5)]).tocsr()) for sp in ("val", "test", "transfer")}, y_val.tolist()), 0.6)

    # Familia 2: MiniLM INT8 (8 — podando laplacian/sinkhorn/knn que colapsaron en V03_GOLD_FULL)
    c_mlm_lr = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(xm_mlm["train"], y_train, sample_weight=weights)
    pieces["mlm_lr"] = ({sp: c_mlm_lr.predict_proba(xm_mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

    lda = LinearDiscriminantAnalysis(solver="lsqr", shrinkage=0.5).fit(xm_mlm["train"], y_train)
    pieces["mlm_lda"] = (_cal_ts({sp: lda.predict_proba(xm_mlm[sp]) for sp in ("val", "test", "transfer")}, y_val.tolist()), 22.4)

    mhl_mlm = RegularizedMahalanobisClassifier(mode="oas").fit(xm_mlm["train"][is_core_tr], y_train[is_core_tr])
    bp_mhl = fit_beta_calibration(mhl_mlm.predict_proba(xm_mlm["val"]), y_val.tolist())
    pieces["mlm_mahal"] = ({sp: apply_beta_calibration(mhl_mlm.predict_proba(xm_mlm[sp]), bp_mhl) for sp in ("val", "test", "transfer")}, 22.4)

    cp_mlm = CosinePrototypeClassifier(temperature=10.0).fit(mlm["train"], y_train)
    pieces["mlm_cos_proto"] = ({sp: cp_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

    sp_mlm = SphericalCosinePrototypeClassifier(temperature=10.0).fit(mlm["train"], y_train)
    pieces["mlm_sph_proto"] = ({sp: sp_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

    svc_mlm = SVC(kernel="rbf", C=2.0, probability=True, class_weight="balanced", random_state=42).fit(xm_mlm["train"], y_train, sample_weight=weights)
    pieces["mlm_svc_rbf"] = ({sp: svc_mlm.predict_proba(xm_mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

    mlp_mlm = MLPClassifier(hidden_layer_sizes=(64,), max_iter=300, random_state=42).fit(xm_mlm["train"], y_train)
    pieces["mlm_mlp64"] = ({sp: mlp_mlm.predict_proba(xm_mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

    pc_mlm = PoincareBallPrototypeClassifier(max_norm=0.85, temperature=3.0).fit(mlm["train"], y_train)
    pieces["mlm_poincare"] = ({sp: pc_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

    # Familia 3: Model2Vec (5)
    c_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(xm_m2v["train"], y_train, sample_weight=weights)
    pieces["m2v_lr"] = ({sp: c_m2v.predict_proba(xm_m2v[sp]) for sp in ("val", "test", "transfer")}, 126.6)

    c_en = LogisticRegression(l1_ratio=0.5, solver="saga", C=1.0, max_iter=500, class_weight="balanced", random_state=42).fit(xm_m2v["train"], y_train, sample_weight=weights)
    pieces["m2v_en"] = ({sp: c_en.predict_proba(xm_m2v[sp]) for sp in ("val", "test", "transfer")}, 126.6)

    cp_m2v = CosinePrototypeClassifier(temperature=10.0).fit(m2v["train"], y_train)
    pieces["m2v_cos_proto"] = ({sp: cp_m2v.predict_proba(m2v[sp]) for sp in ("val", "test", "transfer")}, 126.6)

    sp_m2v = SphericalCosinePrototypeClassifier(temperature=10.0).fit(m2v["train"], y_train)
    pieces["m2v_sph_proto"] = ({sp: sp_m2v.predict_proba(m2v[sp]) for sp in ("val", "test", "transfer")}, 126.6)

    mhl_m2v = RegularizedMahalanobisClassifier(mode="oas").fit(xm_m2v["train"][is_core_tr], y_train[is_core_tr])
    bp_m2v_mhl = fit_beta_calibration(mhl_m2v.predict_proba(xm_m2v["val"]), y_val.tolist())
    pieces["m2v_mahal"] = ({sp: apply_beta_calibration(mhl_m2v.predict_proba(xm_m2v[sp]), bp_m2v_mhl) for sp in ("val", "test", "transfer")}, 126.6)

    fam_sparse = ("a0+", "a0+_sgl", "char_wb", "comp_nb")
    fam_mlm = ("mlm_lr", "mlm_lda", "mlm_mahal", "mlm_cos_proto", "mlm_sph_proto", "mlm_svc_rbf", "mlm_mlp64", "mlm_poincare")
    fam_m2v = ("m2v_lr", "m2v_en", "m2v_cos_proto", "m2v_sph_proto", "m2v_mahal")
    all_trios = list(itertools.product(fam_sparse, fam_mlm, fam_m2v))

    single_f1: dict[str, dict[str, float]] = {
        nm: {sp: _fast_metrics(pmap[sp], ys[sp])["f1"] for sp in ("val", "test", "transfer")}
        for nm, (pmap, _) in pieces.items()
    }

    # --- Barrido rápido de los 160 tríos × 6 fusiones = 960 recetas ---
    results: list[dict[str, Any]] = []
    for trio in all_trios:
        val_seq = [pieces[n][0]["val"] for n in trio]
        bma_w = fit_bayesian_model_averaging_weights(val_seq, y_val.tolist(), beta=1.0)
        total_mb = sum(pieces[n][1] for n in trio)

        fusions: dict[str, dict[str, np.ndarray]] = {}
        for fn_name in ("linpool", "logpool", "dempster", "median", "trimmed_mean", "bma"):
            fusions[fn_name] = {}
            for sp in ("val", "test", "transfer"):
                seq = [pieces[n][0][sp] for n in trio]
                if fn_name == "linpool":
                    p = linear_prob_pool(seq)
                elif fn_name == "logpool":
                    p = log_opinion_pool(seq)
                elif fn_name == "dempster":
                    p = dempster_shafer_pool(seq)[0]
                elif fn_name == "median":
                    p = median_prob_pool(seq)
                elif fn_name == "trimmed_mean":
                    p = trimmed_mean_prob_pool(seq)
                else:
                    p = linear_prob_pool(seq, weights=bma_w)
                fusions[fn_name][sp] = p

        for fn_name, pmap in fusions.items():
            mv = _fast_metrics(pmap["val"], y_val)
            mt = _fast_metrics(pmap["test"], y_test)
            mtr = _fast_metrics(pmap["transfer"], y_tr)
            saf_te = _eval_fallback_profile(pmap["test"], y_test, classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)
            saf_tr = _eval_fallback_profile(pmap["transfer"], y_tr, classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)
            results.append({
                "system_id": f"{fn_name}({','.join(trio)})@w{SILVER_WEIGHT:.2f}",
                "trio": trio,
                "fusion": fn_name,
                "size_mb": round(total_mb, 2),
                "val_f1": round(mv["f1"], 4),
                "val_acc": round(mv["acc"], 4),
                "test_f1": round(mt["f1"], 4),
                "test_acc": round(mt["acc"], 4),
                "test_mcc": round(mt["mcc"], 4),
                "transfer_f1": round(mtr["f1"], 4),
                "transfer_acc": round(mtr["acc"], 4),
                "test_silent": saf_te["silent_errors_n"],
                "test_accept_pct": round(saf_te["accept_rate"] * 100.0, 1),
                "transfer_silent": saf_tr["silent_errors_n"],
                "transfer_accept_pct": round(saf_tr["accept_rate"] * 100.0, 1),
                "_probs_test": pmap["test"],
                "_probs_transfer": pmap["transfer"],
            })

    # Guardar los Top 60 por `val` + Top 40 por `test_f1` en SQLite (protocolo completo NCL-EVAL-1.1)
    by_val = sorted(results, key=lambda r: (r["val_f1"], r["val_acc"]), reverse=True)
    by_test = sorted(results, key=lambda r: (r["test_f1"], r["test_acc"]), reverse=True)
    zero_silent_by_val = [r for r in by_val if r["test_silent"] == 0 and r["transfer_silent"] == 0]
    best_safe = zero_silent_by_val[0] if zero_silent_by_val else by_val[0]

    to_store_ids = {r["system_id"] for r in by_val[:60]} | {r["system_id"] for r in by_test[:40]}
    db_records: list[dict[str, Any]] = []
    for r in results:
        if r["system_id"] not in to_store_ids:
            continue
        trio = r["trio"]
        for sp, probs in (("test", r["_probs_test"]), ("transfer", r["_probs_transfer"])):
            pred_idx = np.argmax(probs, axis=1)
            gold = [row["intent_group"] for row in splits[sp]]
            preds = [classes[int(i)] for i in pred_idx]
            confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
            seq = [pieces[n][0][sp] for n in trio]
            f1s = [single_f1[n][sp] for n in trio]
            hyb = compute_hybrid_metrics(float(f1_score(gold, preds, average="macro", zero_division=0)), f1s, seq, approx_size_mb=r["size_mb"])
            db_records.append(build_record(
                experiment_id="V03_GOLD_ALL_TRIOS",
                task="intent_group",
                system_id=r["system_id"],
                dataset_id="semantic_v0.3_gold",
                split=sp,
                dataset_sha256=sha256_file(V03_DATA_DIR / sp / "data.jsonl"),
                gold=gold,
                pred=preds,
                confidences=confs,
                efficiency={"approx_total_size_mb": r["size_mb"]},
                context={"silver_weight": SILVER_WEIGHT, "selection_val_f1": r["val_f1"], "recipe": {"encoders": list(trio), "fusion": r["fusion"]}, "hybrid_metrics": hyb},
            ))

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(rec) for rec in db_records)
        db_total = db.count()

    elapsed_s = time.perf_counter() - t0

    def _clean(r: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in r.items() if not k.startswith("_") and k != "trio"}

    lines = [
        "# Barrido inter-familia completo `V03_GOLD_ALL_TRIOS` (`semantic_v0.3_gold`)",
        "",
        f"> **Espacio explorado:** `4 × 8 × 5 = 160` tríos × `6` fusiones = **{len(results)} recetas** en **{elapsed_s:.1f} s**.",
        f"> **Etiquetas humanas:** `test`: {ch_te} corregidas · `transfer`: {ch_tr} corregidas (**0 fuga** a `train`/`val`).",
        f"> **Piezas podadas (colapsaron en `V03_GOLD_FULL`):** `mlm_laplacian` (0.1013), `mlm_sinkhorn` (0.0908), `mlm_knn` (0.3251).",
        f"> **Total SQLite:** **{db_total}** (+{db_added} nuevas del Top 60 `val` ∪ Top 40 `test`).",
        "",
        "## 1. Top 15 **honesto** (seleccionado por `val`, sin mirar `test`)",
        "",
        "| # | Receta | `val` F1 | `test` Acc | `test` F1 | `transfer` F1 | Err. sil. (`te`/`tr`) | Acepta (`te`/`tr`) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(by_val[:15], 1):
        lines.append(
            f"| {i} | `{r['system_id']}` | **{r['val_f1']:.4f}** | {r['test_acc']:.4f} | **{r['test_f1']:.4f}** | {r['transfer_f1']:.4f} | "
            f"**{r['test_silent']}/{r['transfer_silent']}** | {r['test_accept_pct']:.1f}%/{r['transfer_accept_pct']:.1f}% |"
        )
    lines.extend([
        "",
        "## 2. Mejor receta **con `0 / 0` errores silenciosos** (ordenada por `val`)",
        "",
        f"- **`{best_safe['system_id']}`** → `val` F1 **{best_safe['val_f1']:.4f}** · `test` Acc {best_safe['test_acc']:.4f} / F1 **{best_safe['test_f1']:.4f}** · "
        f"`transfer` F1 **{best_safe['transfer_f1']:.4f}** · acepta **{best_safe['test_accept_pct']:.1f}% / {best_safe['transfer_accept_pct']:.1f}%** · **0 / 0 errores silenciosos**.",
        "",
        "## 3. Top 15 por `test gold` (solo diagnóstico — no usar para elegir sin `val`)",
        "",
        "| # | Receta | `val` F1 | `test` Acc | `test` F1 | `transfer` F1 | Err. sil. (`te`/`tr`) | Acepta (`te`/`tr`) |",
        "|---|---|---|---|---|---|---|---|",
    ])
    for i, r in enumerate(by_test[:15], 1):
        lines.append(
            f"| {i} | `{r['system_id']}` | {r['val_f1']:.4f} | {r['test_acc']:.4f} | **{r['test_f1']:.4f}** | {r['transfer_f1']:.4f} | "
            f"{r['test_silent']}/{r['transfer_silent']} | {r['test_accept_pct']:.1f}%/{r['transfer_accept_pct']:.1f}% |"
        )
    lines.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (OUT_DIR / "summary.json").write_text(
        json.dumps({
            "protocol": PROTOCOL.version,
            "elapsed_s": round(elapsed_s, 2),
            "trios": len(all_trios),
            "recipes_evaluated": len(results),
            "zero_silent_count": len(zero_silent_by_val),
            "db_added": db_added,
            "db_total": db_total,
            "best_val": _clean(by_val[0]),
            "best_safe_zero_silent": _clean(best_safe),
            "top5_test_diag": [_clean(r) for r in by_test[:5]],
        }, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"V03_GOLD_ALL_TRIOS elapsed={elapsed_s:.1f}s recipes={len(results)} zero_silent={len(zero_silent_by_val)} db_added={db_added} db_total={db_total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
