#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Primera gran evaluación en frío de ``semantic_v0.3`` (``NCL-EVAL-1.1``).

Separa explícitamente:
- ``test`` / ``transfer`` completos (``n=172`` / ``n=88``: base ``v0.2`` + plata ``Tatoeba ES``).
- Slice puro ``origin_dataset == "semantic_v0.2"`` (``n=83`` / ``n=49``) para
  medir la mejora real sin circularidad sobre la plata generada por consenso.

Guarda todos los registros en SQLite (``datos/resultados_hibridos.db``) y en
``experiments/HISTORIAL_MEDICIONES.jsonl`` sin exponer textos crudos.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix, hstack
from scipy.stats import binomtest
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, matthews_corrcoef
from sklearn.naive_bayes import ComplementNB
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

V03B_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V03B_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_a2_model2vec import LocalModel2VecEncoder, find_cached_potion_dir  # noqa: E402
from eval_cached_onnx import ONNXMiniLMEncoder, _find_snapshot  # noqa: E402
from eval_frankenstein_v11_safety import _eval_fallback_profile  # noqa: E402
from eval_semantic_v02 import load_split  # noqa: E402
from run_measurements import (  # noqa: E402
    HISTORY_MARKDOWN,
    render_history,
)

from ncl.bayesian import (  # noqa: E402
    apply_beta_calibration,
    apply_dirichlet_calibration,
    apply_isotonic_top1,
    apply_temperature_scaling,
    expected_calibration_error,
    fit_bayesian_model_averaging_weights,
    fit_beta_calibration,
    fit_dirichlet_calibration,
    fit_isotonic_top1,
    fit_temperature_scaling,
)
from ncl.composition import (  # noqa: E402
    DEFAULT_DB_PATH,
    CosinePrototypeClassifier,
    ResultsDB,
    compute_hybrid_metrics,
    dempster_shafer_pool,
    linear_prob_pool,
    run_consensus_arbiter,
    run_policy_cascade,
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
    sparse_group_lasso_weights,
)

V03_DATA_DIR = V03B_REPO_ROOT / "data" / "processed" / "semantic_v0.3"
V03_EMB_NPZ = V03B_REPO_ROOT / "datos" / "embeddings_v03.npz"
OUT_DIR = V03B_REPO_ROOT / "experiments" / "SEMANTIC_V03_BENCH"


def _load_or_cache_v03(texts: dict[str, list[str]]) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    if V03_EMB_NPZ.exists():
        data = np.load(V03_EMB_NPZ)
        return (
            {sp: data[f"mlm_{sp}"] for sp in ("train", "val", "test", "transfer")},
            {sp: data[f"m2v_{sp}"] for sp in ("train", "val", "test", "transfer")},
        )
    enc_mlm = ONNXMiniLMEncoder(
        _find_snapshot("models--sentence-transformers--all-MiniLM-L6-v2", ("onnx/model_quint8_avx2.onnx", "tokenizer.json"))
    )
    enc_m2v = LocalModel2VecEncoder(find_cached_potion_dir())
    mlm = {sp: enc_mlm.encode(texts[sp]) for sp in ("train", "val", "test", "transfer")}
    m2v = {sp: enc_m2v.encode(texts[sp]) for sp in ("train", "val", "test", "transfer")}
    V03_EMB_NPZ.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        V03_EMB_NPZ,
        **{f"mlm_{sp}": mlm[sp] for sp in mlm},
        **{f"m2v_{sp}": m2v[sp] for sp in m2v},
    )
    return mlm, m2v


def _cal_ts(pmap: dict[str, np.ndarray], y_val: list[int]) -> dict[str, np.ndarray]:
    t_val = fit_temperature_scaling(pmap["val"], y_val)
    return {sp: apply_temperature_scaling(pmap[sp], t_val) for sp in ("val", "test", "transfer")}


def _cal_beta(pmap: dict[str, np.ndarray], y_val: list[int]) -> dict[str, np.ndarray]:
    bp = fit_beta_calibration(pmap["val"], y_val)
    return {sp: apply_beta_calibration(pmap[sp], bp) for sp in ("val", "test", "transfer")}


def _slice_metrics(probs: np.ndarray, y_true: np.ndarray, mask: np.ndarray) -> dict[str, float]:
    p_s = probs[mask]
    y_s = y_true[mask]
    pred = np.argmax(p_s, axis=1)
    conf = p_s[np.arange(len(pred)), pred]
    corr = (pred == y_s).astype(int)
    return {
        "n": int(mask.sum()),
        "acc": round(float(accuracy_score(y_s, pred)), 4),
        "macro_f1": round(float(f1_score(y_s, pred, average="macro", zero_division=0)), 4),
        "mcc": round(float(matthews_corrcoef(y_s, pred)), 4),
        "ece": round(float(expected_calibration_error(conf, corr)), 4),
    }


def _rec_v03(  # noqa: PLR0913
    sys_id: str,
    split: str,
    rows: list[dict[str, Any]],
    classes: list[str],
    probs: np.ndarray,
    size_mb: float,
    constituent_f1s: list[float],
    constituent_probs: list[np.ndarray],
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
        "has_negation": [bool(r.get("has_negation")) for r in rows],
    }
    return build_record(
        experiment_id="V03_BENCH",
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
        context={"recipe": {"encoders": [sys_id], "fusion": fusion_name}, "hybrid_metrics": hyb},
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
    y_tr = np.asarray([lbl2id[r["intent_group"]] for r in splits["transfer"]], dtype=int)

    v02_mask_test = np.asarray([r.get("origin_dataset") == "semantic_v0.2" for r in splits["test"]], dtype=bool)
    v02_mask_tr = np.asarray([r.get("origin_dataset") == "semantic_v0.2" for r in splits["transfer"]], dtype=bool)

    ling = {sp: extract_linguistic_matrix(texts[sp]) for sp in splits}
    mlm, m2v = _load_or_cache_v03(texts)

    pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {}

    # --- 1) Todas las familias puras sobre semantic_v0.3 ---
    word_vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    xw_tr = word_vec.fit_transform(texts["train"])
    xw = {sp: word_vec.transform(texts[sp]) for sp in ("val", "test", "transfer")}
    xw["train"] = xw_tr

    sgl_groups = (range(0, 7), range(7, 13), range(13, 20), range(20, ling["train"].shape[1]))
    sgl_w = sparse_group_lasso_weights(ling["train"], y_train, sgl_groups, lam_group=0.05, lam_l1=0.02)

    clf_a0 = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(hstack([xw["train"], csr_matrix(ling["train"] * 0.5)]).tocsr(), y_train)
    pieces["tfidf+ling26--logreg@C1+ts"] = (_cal_ts({sp: clf_a0.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * 0.5)]).tocsr()) for sp in ("val", "test", "transfer")}, y_val), 0.8)

    clf_sgl = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(hstack([xw["train"], csr_matrix(ling["train"] * (sgl_w * 0.8))]).tocsr(), y_train)
    pieces["tfidf+ling26_sgl--logreg@C2+ts"] = (_cal_ts({sp: clf_sgl.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * (sgl_w * 0.8))]).tocsr()) for sp in ("val", "test", "transfer")}, y_val), 0.8)

    cvec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True)
    xc_tr = cvec.fit_transform(texts["train"])
    clf_ch = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(xc_tr, y_train)
    pieces["char_wb(2..5)--logreg@C2+ts"] = (_cal_ts({sp: clf_ch.predict_proba(cvec.transform(texts[sp])) for sp in ("val", "test", "transfer")}, y_val), 1.0)

    clf_cnb = ComplementNB(alpha=0.5).fit(hstack([xw["train"], csr_matrix(ling["train"] * 0.5)]).tocsr(), y_train)
    pieces["tfidf+ling26--comp_nb"] = ({sp: clf_cnb.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * 0.5)]).tocsr()) for sp in ("val", "test", "transfer")}, 0.8)

    clf_et = ExtraTreesClassifier(n_estimators=200, class_weight="balanced", random_state=42, n_jobs=1).fit(hstack([xw["train"], csr_matrix(ling["train"] * 0.5)]).tocsr(), y_train)
    pieces["tfidf+ling26--extratrees"] = ({sp: clf_et.predict_proba(hstack([xw[sp], csr_matrix(ling[sp] * 0.5)]).tocsr()) for sp in ("val", "test", "transfer")}, 1.2)

    # MiniLM INT8
    sc_mlm = StandardScaler().fit(mlm["train"])
    x_mlm_tr = sc_mlm.transform(mlm["train"])
    lr_mlm = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(x_mlm_tr, y_train)
    pieces["minilm_int8--logreg"] = ({sp: lr_mlm.predict_proba(sc_mlm.transform(mlm[sp])) for sp in ("val", "test", "transfer")}, 22.4)
    lda_mlm = LinearDiscriminantAnalysis(solver="lsqr", shrinkage=0.5).fit(x_mlm_tr, y_train)
    pieces["minilm_int8--lda@sh0.5+ts"] = (_cal_ts({sp: lda_mlm.predict_proba(sc_mlm.transform(mlm[sp])) for sp in ("val", "test", "transfer")}, y_val), 22.4)
    mhl_mlm = RegularizedMahalanobisClassifier(mode="oas").fit(x_mlm_tr, y_train)
    pieces["minilm_int8--mahal_oas+beta"] = (_cal_beta({sp: mhl_mlm.predict_proba(sc_mlm.transform(mlm[sp])) for sp in ("val", "test", "transfer")}, y_val), 22.4)
    proto_mlm = CosinePrototypeClassifier(temperature=10.0).fit(mlm["train"], y_train)
    pieces["minilm_int8--cos_proto"] = ({sp: proto_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)
    pc_mlm = PoincareBallPrototypeClassifier(max_norm=0.85, temperature=3.0).fit(mlm["train"], y_train)
    pieces["minilm_int8--poincare"] = ({sp: pc_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)
    lap_mlm = GraphLaplacianClassifier(alpha=0.5, gamma=10.0).fit(mlm["train"], y_train)
    pieces["minilm_int8--laplacian"] = ({sp: lap_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)

    # Model2Vec
    sc_m2v = StandardScaler().fit(m2v["train"])
    x_m2v_tr = sc_m2v.transform(m2v["train"])
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(x_m2v_tr, y_train)
    m2v_raw = {sp: lr_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}
    pieces["model2vec--logreg"] = (m2v_raw, 126.6)
    iso = fit_isotonic_top1(m2v_raw["val"], y_val)
    pieces["model2vec--logreg+isotonic"] = ({sp: apply_isotonic_top1(m2v_raw[sp], iso) for sp in ("val", "test", "transfer")}, 126.6)
    dbun = fit_dirichlet_calibration(m2v_raw["val"], y_val, c_reg=0.5)
    pieces["model2vec--logreg+dirichlet"] = ({sp: apply_dirichlet_calibration(m2v_raw[sp], dbun) for sp in ("val", "test", "transfer")}, 126.6)
    en_m2v = LogisticRegression(l1_ratio=0.5, solver="saga", C=1.0, max_iter=600, class_weight="balanced", random_state=42).fit(x_m2v_tr, y_train)
    pieces["model2vec--elasticnet"] = ({sp: en_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}, 126.6)
    mhl_m2v = RegularizedMahalanobisClassifier(mode="oas").fit(x_m2v_tr, y_train)
    pieces["model2vec--mahal_oas+beta"] = (_cal_beta({sp: mhl_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}, y_val), 126.6)
    lda_m2v = LinearDiscriminantAnalysis(solver="lsqr", shrinkage=0.25).fit(x_m2v_tr, y_train)
    pieces["model2vec--lda@sh0.25+ts"] = (_cal_ts({sp: lda_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}, y_val), 126.6)
    mlp_m2v = MLPClassifier(hidden_layer_sizes=(64,), max_iter=300, alpha=1e-2, random_state=42).fit(x_m2v_tr, y_train)
    pieces["model2vec--mlp64"] = ({sp: mlp_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}, 126.6)

    single_f1: dict[str, dict[str, float]] = {}
    records: list[dict[str, Any]] = []
    v02_core_table: list[dict[str, Any]] = []
    for name, (pmap, sz) in pieces.items():
        single_f1[name] = {}
        for sp in ("test", "transfer"):
            gold = [r["intent_group"] for r in splits[sp]]
            pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
            single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))
            records.append(_rec_v03(name, sp, splits[sp], classes, pmap[sp], sz, [], []))
        v02_core_table.append(
            {
                "id": name,
                "v03_test_f1": round(single_f1[name]["test"], 4),
                "v02_core_test": _slice_metrics(pmap["test"], y_test, v02_mask_test),
                "v02_core_transfer": _slice_metrics(pmap["transfer"], y_tr, v02_mask_tr),
            }
        )

    # --- 2) Topologías campeonas sobre semantic_v0.3 ---
    def _hyb_entry(name: str, p_te: np.ndarray, p_tr: np.ndarray, mb: float, constituents: list[str], fusion: str) -> None:
        f1_te = [single_f1[c]["test"] for c in constituents]
        f1_tr = [single_f1[c]["transfer"] for c in constituents]
        s_te = [pieces[c][0]["test"] for c in constituents]
        s_tr = [pieces[c][0]["transfer"] for c in constituents]
        records.append(_rec_v03(name, "test", splits["test"], classes, p_te, mb, f1_te, s_te, fusion_name=fusion))
        records.append(_rec_v03(name, "transfer", splits["transfer"], classes, p_tr, mb, f1_tr, s_tr, fusion_name=fusion))
        v02_core_table.append(
            {
                "id": name,
                "v03_test_f1": round(float(f1_score(y_test, np.argmax(p_te, axis=1), average="macro", zero_division=0)), 4),
                "v02_core_test": _slice_metrics(p_te, y_test, v02_mask_test),
                "v02_core_transfer": _slice_metrics(p_tr, y_tr, v02_mask_tr),
            }
        )

    p2_te = run_policy_cascade([pieces["tfidf+ling26_sgl--logreg@C2+ts"][0]["test"], pieces["model2vec--logreg"][0]["test"]], policy="entropy", threshold=0.70)[0]
    p2_tr = run_policy_cascade([pieces["tfidf+ling26_sgl--logreg@C2+ts"][0]["transfer"], pieces["model2vec--logreg"][0]["transfer"]], policy="entropy", threshold=0.70)[0]
    _hyb_entry("2stage:entropy(a0+_sgl->m2v)@h0.70", p2_te, p2_tr, 127.4, ["tfidf+ling26_sgl--logreg@C2+ts", "model2vec--logreg"], "entropy_seq")

    d_c = ["tfidf+ling26_sgl--logreg@C2+ts", "minilm_int8--mahal_oas+beta", "model2vec--logreg"]
    pd_te, _ = dempster_shafer_pool([pieces[c][0]["test"] for c in d_c])
    pd_tr, _ = dempster_shafer_pool([pieces[c][0]["transfer"] for c in d_c])
    _hyb_entry("dempster(a0+_sgl,mlm_mahal+beta,m2v)", pd_te, pd_tr, 149.8, d_c, "dempster")

    m_c = ["minilm_int8--mahal_oas+beta", "model2vec--elasticnet", "tfidf+ling26_sgl--logreg@C2+ts"]
    pm_te = run_policy_cascade([pieces[c][0]["test"] for c in m_c], policy="margin", threshold=0.50)[0]
    pm_tr = run_policy_cascade([pieces[c][0]["transfer"] for c in m_c], policy="margin", threshold=0.50)[0]
    _hyb_entry("margin_seq(mlm_mahal+beta->m2v_en->a0+_sgl)@d0.50", pm_te, pm_tr, 149.8, m_c, "margin_seq")

    a_c = ["tfidf+ling26_sgl--logreg@C2+ts", "minilm_int8--lda@sh0.5+ts", "model2vec--logreg"]
    pa_te, _ = run_consensus_arbiter(pieces[a_c[0]][0]["test"], pieces[a_c[1]][0]["test"], pieces[a_c[2]][0]["test"], arbiter_mode="replace")
    pa_tr, _ = run_consensus_arbiter(pieces[a_c[0]][0]["transfer"], pieces[a_c[1]][0]["transfer"], pieces[a_c[2]][0]["transfer"], arbiter_mode="replace")
    _hyb_entry("agree(a0+_sgl,mlm_lda)|m2v+replace", pa_te, pa_tr, 149.8, a_c, "agree_replace")

    bma_w = fit_bayesian_model_averaging_weights([pieces[c][0]["val"] for c in d_c], y_val, beta=1.0)
    pb_te = linear_prob_pool([pieces[c][0]["test"] for c in d_c], weights=bma_w)
    pb_tr = linear_prob_pool([pieces[c][0]["transfer"] for c in d_c], weights=bma_w)
    _hyb_entry("bma(a0+_sgl,mlm_mahal+beta,m2v)", pb_te, pb_tr, 149.8, d_c, "bma")

    # --- 3) Seguridad operativa (silent_error_rate) en v0.3 y en slice puro v0.2 ---
    safety = [
        {"split": "v03_test", "model": "dempster_strict", **_eval_fallback_profile(pd_te, y_test, classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)},
        {"split": "v03_test_core_v02", "model": "dempster_strict", **_eval_fallback_profile(pd_te[v02_mask_test], y_test[v02_mask_test], classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)},
        {"split": "v03_transfer", "model": "dempster_strict", **_eval_fallback_profile(pd_tr, y_tr, classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)},
        {"split": "v03_test", "model": "2stage_strict", **_eval_fallback_profile(p2_te, y_test, classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)},
        {"split": "v03_test_core_v02", "model": "2stage_strict", **_eval_fallback_profile(p2_te[v02_mask_test], y_test[v02_mask_test], classes, accept_threshold=0.90, ambiguity_margin=0.40, max_entropy_norm=0.35)},
    ]

    # --- 4) McNemar exacto en v0.3 test (n=172): a0+ vs 2stage ---
    ok_a = np.argmax(pieces["tfidf+ling26--logreg@C1+ts"][0]["test"], axis=1) == y_test
    ok_b = np.argmax(p2_te, axis=1) == y_test
    b_only = int(np.sum(ok_a & ~ok_b))
    c_only = int(np.sum(~ok_a & ok_b))
    mc_p = float(binomtest(b_only, b_only + c_only, 0.5).pvalue) if (b_only + c_only) else 1.0

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in records)
        db_total = db.count()
    ledger_added = append_many_to_ledger(records, LEDGER_PATH)
    HISTORY_MARKDOWN.write_text(render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n")
    elapsed_s = time.perf_counter() - t0

    v02_core_table.sort(key=lambda x: x["v03_test_f1"], reverse=True)
    lines = [
        "# Benchmark `semantic_v0.3` (`NCL-EVAL-1.1`)",
        "",
        f"> `train=680`, `val=113`, `test=172` (core `v0.2`: `83`), `transfer=88` (core `v0.2`: `49`). Tiempo: **{elapsed_s:.1f} s**. Total SQLite: **{db_total}**.",
        f"> McNemar `a0+` vs `2stage` en `v0.3 test (n=172)`: solo `a0+`={b_only}, solo `2stage`={c_only}, **`p = {mc_p:.6f}`**.",
        "",
        "## 1. Ranking completo: `v0.3` total vs slice puro `v0.2`",
        "",
        "| Modelo / híbrido | `v0.3` test F1 | Core `v0.2` Acc | Core `v0.2` F1 | Core `v0.2` ECE | Core `transfer` F1 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in v02_core_table:
        ct = row["v02_core_test"]
        tr = row["v02_core_transfer"]
        lines.append(f"| `{row['id']}` | **{row['v03_test_f1']:.4f}** | {ct['acc']:.4f} | {ct['macro_f1']:.4f} | {ct['ece']:.4f} | {tr['macro_f1']:.4f} |")

    lines.extend(["", "## 2. Seguridad operativa (`silent_error_rate` en `semantic_v0.3`)", "", "| Split | Modelo | Acepta local | Pide aclarar | Escala LLM | **Errores silenciosos** | Acc. aceptada |", "|---|---|---:|---:|---:|---:|---:|"])
    for sr in safety:
        lines.append(f"| `{sr['split']}` | `{sr['model']}` | {sr['accept_rate']*100:.1f}% | {sr['ask_rate']*100:.1f}% | {sr['escalate_rate']*100:.1f}% | **{sr['silent_errors_n']} ({sr['silent_error_rate_total']*100:.1f}%)** | **{sr['accepted_accuracy']*100:.1f}%** |")
    lines.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (OUT_DIR / "summary.json").write_text(
        json.dumps({"protocol": PROTOCOL.version, "elapsed_s": round(elapsed_s, 2), "db_added": db_added, "db_total": db_total, "ledger_added": ledger_added, "mcnemar_a0_vs_2stage_p": round(mc_p, 6), "safety": safety, "ranking": v02_core_table}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"V03_BENCH elapsed={elapsed_s:.1f}s measured={len(records)} db_added={db_added} db_total={db_total} mcnemar_p={mc_p:.6f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
