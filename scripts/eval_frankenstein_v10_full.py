#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Frankenstein v10 (Fase A completa — A1, A2, A3, A4) SIN poda ni límites:
- A1: Nuevos baselines puros + aislamiento controlado ``SGL`` vs ``C``.
  - ``tfidf+ling26`` vs ``tfidf+ling26_sgl`` a ``C=1.0`` y ``C=2.0``
  - ``char_wb(2..4)`` y ``char_wb(2..5)`` (n-gramas de caracteres)
  - ``char_wb+word+ling26_sgl``
  - ``tfidf_lsa64`` (TruncatedSVD) y ``tfidf_nmf32`` (NMF)
  - ``model2vec--elasticnet`` y ``model2vec--ridge``
  - ``Beta Calibration`` y ``Platt top-1`` sobre ``minilm_int8--mahal_oas`` y ``model2vec``
- A2: Zombis nuevos sin poda (``use_default_pruning=False``):
  - ``median``, ``trimmed_mean``, ``copeland``, ``fuzzy(product|lukasiewicz|goedel)``,
    ``shapley`` y permutaciones completas (`seq`, `res_seq`, `entropy_seq`, `margin_seq`, `agree`).
- A3: Afinamiento paramétrico de ``char_wb``, ``C``, ``fuzzy T-norm`` y ``entropy_seq``.
- A4: Registro en SQLite + ``HISTORIAL_MEDICIONES.jsonl`` + caché local `.npz`.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.decomposition import NMF, TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, RidgeClassifier
from sklearn.metrics import f1_score
from sklearn.preprocessing import StandardScaler

V10_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V10_REPO_ROOT / "src"))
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
    apply_beta_calibration,
    apply_platt_top1,
    apply_temperature_scaling,
    fit_beta_calibration,
    fit_platt_top1,
    fit_temperature_scaling,
)
from ncl.composition import (  # noqa: E402
    DEFAULT_DB_PATH,
    ResultsDB,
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
from ncl.fuzzy_logic import fuzzy_tnorm_pool  # noqa: E402
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402
from ncl.optimization import RegularizedMahalanobisClassifier, sparse_group_lasso_weights  # noqa: E402

V10_DIR = V10_REPO_ROOT / "experiments" / "FRK_V10_FULL"
EMB_CACHE_NPZ = V10_REPO_ROOT / "datos" / "embeddings_v02.npz"


def _softmax(logits: np.ndarray) -> np.ndarray:
    s = logits - logits.max(axis=1, keepdims=True)
    e = np.exp(s)
    return e / np.clip(e.sum(axis=1, keepdims=True), 1e-12, None)


def _calibrate_ts(pmap: dict[str, np.ndarray], y_val: list[int]) -> dict[str, np.ndarray]:
    t_val = fit_temperature_scaling(pmap["val"], y_val)
    return {sp: apply_temperature_scaling(pmap[sp], t_val) for sp in ("val", "test", "transfer")}


def _rec_v10(  # noqa: PLR0913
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
    group: str = "frk10",
) -> dict[str, Any]:
    pred_idx = np.argmax(probs, axis=1)
    gold = [r["intent_group"] for r in rows]
    preds = [classes[int(i)] for i in pred_idx]
    confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
    f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
    hyb = compute_hybrid_metrics(f1, constituent_f1s, constituent_probs, approx_size_mb=size_mb)
    return build_record(
        experiment_id="FRK10",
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


def _load_or_cache_embeddings(texts: dict[str, list[str]]) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    if EMB_CACHE_NPZ.exists():
        data = np.load(EMB_CACHE_NPZ)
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
    EMB_CACHE_NPZ.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        EMB_CACHE_NPZ,
        **{f"mlm_{sp}": mlm[sp] for sp in mlm},
        **{f"m2v_{sp}": m2v[sp] for sp in m2v},
    )
    return mlm, m2v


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
    mlm, m2v = _load_or_cache_embeddings(texts)

    pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {}

    # --- A1: Aislamiento controlado SGL vs C + nuevos baselines puros ---
    sgl_groups = (range(0, 7), range(7, 13), range(13, 20), range(20, ling["train"].shape[1]))
    sgl_w = sparse_group_lasso_weights(ling["train"], y_train, sgl_groups, lam_group=0.05, lam_l1=0.02)
    word_vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    xw_tr = word_vec.fit_transform(texts["train"])
    xw = {sp: word_vec.transform(texts[sp]) for sp in ("val", "test", "transfer")}
    xw["train"] = xw_tr

    for tag, l_mat_fn in (
        ("tfidf+ling26", lambda sp: ling[sp] * 0.5),
        ("tfidf+ling26_sgl", lambda sp: ling[sp] * (sgl_w * 0.8)),
    ):
        x_tr = hstack([xw["train"], csr_matrix(l_mat_fn("train"))]).tocsr()
        for c_val in (0.5, 1.0, 2.0, 4.0):
            clf = LogisticRegression(max_iter=1000, C=c_val, class_weight="balanced", random_state=42).fit(x_tr, y_train)
            raw = {sp: clf.predict_proba(hstack([xw[sp], csr_matrix(l_mat_fn(sp))]).tocsr()) for sp in ("val", "test", "transfer")}
            pieces[f"{tag}--logreg@C{c_val:g}+ts"] = (_calibrate_ts(raw, y_val), 0.8)

    # char_wb n-gramas (robustez a erratas, tildes y conjugaciones)
    for hi in (4, 5):
        cvec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, hi), sublinear_tf=True)
        xc_tr = cvec.fit_transform(texts["train"])
        xc = {sp: cvec.transform(texts[sp]) for sp in ("val", "test", "transfer")}
        for c_val in (1.0, 2.0):
            clf = LogisticRegression(max_iter=1000, C=c_val, class_weight="balanced", random_state=42).fit(xc_tr, y_train)
            raw = {sp: clf.predict_proba(xc[sp]) for sp in ("val", "test", "transfer")}
            pieces[f"char_wb(2..{hi})--logreg@C{c_val:g}+ts"] = (_calibrate_ts(raw, y_val), 1.0)
        if hi == 5:
            xh_tr = hstack([xw["train"], xc_tr, csr_matrix(ling["train"] * (sgl_w * 0.8))]).tocsr()
            clf_h = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(xh_tr, y_train)
            raw_h = {
                sp: clf_h.predict_proba(hstack([xw[sp], xc[sp], csr_matrix(ling[sp] * (sgl_w * 0.8))]).tocsr())
                for sp in ("val", "test", "transfer")
            }
            pieces["char5+word+ling26_sgl--logreg@C2+ts"] = (_calibrate_ts(raw_h, y_val), 1.4)

    # Subespacios latentes: LSA (TruncatedSVD) y NMF
    svd = TruncatedSVD(n_components=64, random_state=42).fit(xw["train"])
    lr_lsa = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(svd.transform(xw["train"]), y_train)
    pieces["tfidf_lsa64--logreg"] = ({sp: lr_lsa.predict_proba(svd.transform(xw[sp])) for sp in ("val", "test", "transfer")}, 0.9)

    nmf = NMF(n_components=32, random_state=42, max_iter=400).fit(xw["train"])
    lr_nmf = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced", random_state=42).fit(nmf.transform(xw["train"]), y_train)
    pieces["tfidf_nmf32--logreg"] = ({sp: lr_nmf.predict_proba(nmf.transform(xw[sp])) for sp in ("val", "test", "transfer")}, 0.9)

    # MiniLM Mahalanobis OAS + TS / Beta / Platt
    sc_mlm = StandardScaler().fit(mlm["train"])
    mhl = RegularizedMahalanobisClassifier(mode="oas").fit(sc_mlm.transform(mlm["train"]), y_train)
    mhl_raw = {sp: mhl.predict_proba(sc_mlm.transform(mlm[sp])) for sp in ("val", "test", "transfer")}
    pieces["minilm_int8--mahal_oas+ts"] = (_calibrate_ts(mhl_raw, y_val), 22.4)
    bp_mlm = fit_beta_calibration(mhl_raw["val"], y_val)
    pieces["minilm_int8--mahal_oas+beta"] = ({sp: apply_beta_calibration(mhl_raw[sp], bp_mlm) for sp in ("val", "test", "transfer")}, 22.4)
    pp_mlm = fit_platt_top1(mhl_raw["val"], y_val)
    pieces["minilm_int8--mahal_oas+platt"] = ({sp: apply_platt_top1(mhl_raw[sp], pp_mlm) for sp in ("val", "test", "transfer")}, 22.4)

    # Model2Vec: LogReg, ElasticNet, Ridge, Beta, Platt
    sc_m2v = StandardScaler().fit(m2v["train"])
    x_m2v_tr = sc_m2v.transform(m2v["train"])
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(x_m2v_tr, y_train)
    m2v_raw = {sp: lr_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}
    pieces["model2vec--logreg"] = (m2v_raw, 506.4)
    bp_m2v = fit_beta_calibration(m2v_raw["val"], y_val)
    pieces["model2vec--logreg+beta"] = ({sp: apply_beta_calibration(m2v_raw[sp], bp_m2v) for sp in ("val", "test", "transfer")}, 506.4)
    pp_m2v = fit_platt_top1(m2v_raw["val"], y_val)
    pieces["model2vec--logreg+platt"] = ({sp: apply_platt_top1(m2v_raw[sp], pp_m2v) for sp in ("val", "test", "transfer")}, 506.4)

    en = LogisticRegression(penalty="elasticnet", solver="saga", l1_ratio=0.5, C=1.0, max_iter=600, class_weight="balanced", random_state=42).fit(x_m2v_tr, y_train)
    pieces["model2vec--elasticnet"] = ({sp: en.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}, 506.4)

    rg = RidgeClassifier(alpha=1.0, class_weight="balanced").fit(x_m2v_tr, y_train)
    pieces["model2vec--ridge"] = ({sp: _softmax(rg.decision_function(sc_m2v.transform(m2v[sp]))) for sp in ("val", "test", "transfer")}, 506.4)

    # Registrar todas las piezas puras A1
    single_f1: dict[str, dict[str, float]] = {}
    records: list[dict[str, Any]] = []
    for name, (pmap, sz) in pieces.items():
        single_f1[name] = {}
        for sp in ("test", "transfer"):
            gold = [r["intent_group"] for r in splits[sp]]
            pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
            single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))
            records.append(_rec_v10(name, sp, splits[sp], data_dir, classes, pmap[sp], sz, [], [], group="pure_a1"))

    # --- A2 & A3: Zombis nuevos SIN PODA + afinamiento paramétrico ---
    trios = (
        ("char5+word+ling26_sgl--logreg@C2+ts", "minilm_int8--mahal_oas+ts", "model2vec--logreg"),
        ("tfidf+ling26_sgl--logreg@C2+ts", "minilm_int8--mahal_oas+beta", "model2vec--logreg+beta"),
        ("char_wb(2..5)--logreg@C2+ts", "minilm_int8--mahal_oas+ts", "model2vec--logreg"),
        ("tfidf+ling26_sgl--logreg@C1+ts", "minilm_int8--mahal_oas+ts", "model2vec--elasticnet"),
        ("tfidf+ling26_sgl--logreg@C2+ts", "tfidf_lsa64--logreg", "model2vec--ridge"),
        ("char5+word+ling26_sgl--logreg@C2+ts", "tfidf_nmf32--logreg", "model2vec--logreg"),
    )
    shapley_logs: list[dict[str, Any]] = []
    for trio in trios:
        total_mb = sum(pieces[n][1] for n in trio)
        val_seq = [pieces[n][0]["val"] for n in trio]
        sh_w = shapley_coalition_weights(val_seq, y_val)
        shapley_logs.append({"trio": list(trio), "weights": [round(w, 3) for w in sh_w]})

        for sp in ("test", "transfer"):
            seq = [pieces[n][0][sp] for n in trio]
            f1s = [single_f1[n][sp] for n in trio]
            for fn_name, fn_p in (
                ("median", median_prob_pool(seq)),
                ("trimmed_mean", trimmed_mean_prob_pool(seq, trim_k=1)),
                ("copeland", condorcet_copeland_pool(seq)),
                ("fuzzy_product", fuzzy_tnorm_pool(seq, mode="product")),
                ("fuzzy_lukasiewicz", fuzzy_tnorm_pool(seq, mode="lukasiewicz")),
                ("fuzzy_goedel", fuzzy_tnorm_pool(seq, mode="goedel")),
                ("shapley", linear_prob_pool(seq, weights=sh_w)),
                ("logpool", log_opinion_pool(seq)),
                ("dempster", dempster_shafer_pool(seq)[0]),
            ):
                records.append(_rec_v10(f"{fn_name}({','.join(trio)})", sp, splits[sp], data_dir, classes, fn_p, total_mb, f1s, seq, fusion_name=fn_name))

        topo_recipes = generate_topology_recipes(
            trio,
            seq_thresholds=(0.85,),
            entropy_thresholds=(0.50, 0.70, 0.90),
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
                records.append(_rec_v10(sys_id, sp, splits[sp], data_dir, classes, out_p, total_mb, f1s, seq, fusion_name=topology))

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in records)
        db_total = db.count()
    ledger_added = append_many_to_ledger(records, LEDGER_PATH)
    HISTORY_MARKDOWN.write_text(render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n")
    elapsed_s = time.perf_counter() - t0

    pure_rows = sorted([r for r in records if r["context"].get("group") == "pure_a1" and r["dataset"]["split"] == "test"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["ece"]), reverse=True)
    top_test = sorted([r for r in records if r["dataset"]["split"] == "test"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:20]
    top_tr = sorted([r for r in records if r["dataset"]["split"] == "transfer"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:12]

    lines = [
        "# Frankenstein v10 — Fase A completa SIN poda (`NCL-EVAL-1.1`)",
        "",
        f"> Ejecutado con **`use_default_pruning=False`**. Tiempo total: **{elapsed_s:.1f} s** ({len(records)} registros). Total SQLite: **{db_total}**.",
        "",
        "## 1. A1 — Nuevos baselines puros y aislamiento `SGL` vs `C` (`test`)",
        "",
        "| Modelo puro / parámetro | Acc | Macro-F1 | MCC | ECE | AURC |",
        "|---|---|---|---|---|---|",
    ]
    for r in pure_rows:
        m, c = r["metrics"], r["calibration"]
        lines.append(f"| `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} |")
    lines.extend(["", "## 2. Top 20 global en `test`", "", "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_test, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.extend(["", "## 3. Top 12 global en `transfer`", "", "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_tr, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.append("")

    V10_DIR.mkdir(parents=True, exist_ok=True)
    (V10_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (V10_DIR / "summary.json").write_text(
        json.dumps({"protocol": PROTOCOL.version, "elapsed_s": round(elapsed_s, 2), "measured": len(records), "db_added": db_added, "db_total": db_total, "ledger_added": ledger_added, "shapley": shapley_logs}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"FRK_V10 elapsed={elapsed_s:.1f}s measured={len(records)} db_added={db_added} db_total={db_total} ledger_new={ledger_added}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
