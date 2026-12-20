#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Frankenstein v5:
1. Sondeo retroactivo de sensibilidad de parámetros ("test 3 en 1") sobre 10
   configuraciones/híbridos representativos (sin tocar ``blind``).
2. ``minilm_int8--lda`` en la batidora con nuestros campeones previos
   (``tfidf+ling26--logreg+ts``, ``minilm_int8--cos_proto``, ``model2vec--logreg``,
   ``tfidf+ling26--comp_nb``) usando permutaciones completas.
3. Meta-clasificador *stacking* sin fuga (OOF 5-fold sobre ``train``):
   - ``stack(probs_4)--logreg``
   - ``stack(probs_4+ling26)--logreg``
   - ``stack(probs_4+ling26)--extratrees``
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedKFold
from sklearn.naive_bayes import ComplementNB
from sklearn.preprocessing import StandardScaler

V5_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V5_REPO_ROOT / "src"))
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
    compute_hybrid_metrics,
    dempster_shafer_pool,
    generate_topology_recipes,
    log_opinion_pool,
    run_cascade,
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
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402

V5_DIR = V5_REPO_ROOT / "experiments" / "FRK_V5_PROBE_STACK"


def _rec_v5(  # noqa: PLR0913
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
    group: str = "elite",
) -> dict[str, Any]:
    pred_idx = np.argmax(probs, axis=1)
    gold = [r["intent_group"] for r in rows]
    preds = [classes[int(i)] for i in pred_idx]
    confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
    f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
    hyb = compute_hybrid_metrics(f1, constituent_f1s, constituent_probs, approx_size_mb=size_mb)
    return build_record(
        experiment_id="FRK5",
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
    n_cls = len(classes)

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

    # --- Base campeones + minilm_int8--lda ---
    pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {}

    a0p = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5)
    a0p.fit(texts["train"], train_labels)
    t_a0p = fit_temperature_scaling(a0p.clf.predict_proba(a0p._transform(texts["val"], fit=False)), y_val)
    pieces["tfidf+ling26--logreg+ts"] = (
        {sp: apply_temperature_scaling(a0p.clf.predict_proba(a0p._transform(texts[sp], fit=False)), t_a0p) for sp in ("val", "test", "transfer")},
        0.8,
    )

    from scipy.sparse import csr_matrix, hstack  # noqa: PLC0415

    cnb_vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    x_tr_nb = hstack([cnb_vec.fit_transform(texts["train"]), csr_matrix(ling["train"] * 0.5)]).tocsr()
    cnb = ComplementNB(alpha=0.5).fit(x_tr_nb, y_train)
    pieces["tfidf+ling26--comp_nb"] = (
        {sp: cnb.predict_proba(hstack([cnb_vec.transform(texts[sp]), csr_matrix(ling[sp] * 0.5)]).tocsr()) for sp in ("val", "test", "transfer")},
        0.8,
    )

    sc_mlm = StandardScaler().fit(mlm["train"])
    lda_mlm = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(sc_mlm.transform(mlm["train"]), y_train)
    pieces["minilm_int8--lda"] = (
        {sp: lda_mlm.predict_proba(sc_mlm.transform(mlm[sp])) for sp in ("val", "test", "transfer")},
        22.4,
    )
    proto_mlm = CosinePrototypeClassifier(temperature=10.0).fit(mlm["train"], y_train)
    pieces["minilm_int8--cos_proto"] = (
        {sp: proto_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")},
        22.4,
    )
    sc_m2v = StandardScaler().fit(m2v["train"])
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(sc_m2v.transform(m2v["train"]), y_train)
    pieces["model2vec--logreg"] = (
        {sp: lr_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")},
        506.4,
    )

    single_f1: dict[str, dict[str, float]] = {}
    for name, (pmap, _) in pieces.items():
        single_f1[name] = {}
        for sp in ("test", "transfer"):
            gold = [r["intent_group"] for r in splits[sp]]
            pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
            single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))

    records: list[dict[str, Any]] = []
    probe_summary: list[dict[str, Any]] = []

    # --- 1) SONDEO RETROACTIVO DE PARÁMETROS (10 configuraciones/híbridos) ---
    # Se mide el rango min/max F1 en test para saber dónde SÍ merece la pena hacer grid.
    def _record_probe(label: str, probs_test: np.ndarray, probs_tr: np.ndarray, size_mb: float, fusion_name: str | None = None) -> None:
        r_te = _rec_v5(label, "test", splits["test"], data_dir, classes, probs_test, size_mb, [], [], fusion_name=fusion_name, group="probe")
        r_tr = _rec_v5(label, "transfer", splits["transfer"], data_dir, classes, probs_tr, size_mb, [], [], fusion_name=fusion_name, group="probe")
        records.extend([r_te, r_tr])
        probe_summary.append(
            {
                "id": label,
                "test_acc": r_te["metrics"]["accuracy"],
                "test_f1": r_te["metrics"]["macro_f1"],
                "test_mcc": r_te["metrics"]["mcc"],
                "test_ece": r_te["calibration"]["ece"],
                "transfer_f1": r_tr["metrics"]["macro_f1"],
            }
        )

    # Sondeo A: temperatura en CosinePrototype (default=10.0)
    for temp in (5.0, 20.0):
        pr = CosinePrototypeClassifier(temperature=temp).fit(mlm["train"], y_train)
        seq_te = [pieces["tfidf+ling26--logreg+ts"][0]["test"], pr.predict_proba(mlm["test"]), pieces["model2vec--logreg"][0]["test"]]
        seq_tr = [pieces["tfidf+ling26--logreg+ts"][0]["transfer"], pr.predict_proba(mlm["transfer"]), pieces["model2vec--logreg"][0]["transfer"]]
        p_te, _ = run_cascade(seq_te, threshold=0.85)
        p_tr, _ = run_cascade(seq_tr, threshold=0.85)
        _record_probe(f"probe:seq(a0+,cos_proto@tau{temp:g},m2v)@t0.85", p_te, p_tr, 529.6, "probe_seq")

    # Sondeo B: umbral alto de cascada secuencial (default=0.85)
    base_seq_te = [pieces["tfidf+ling26--logreg+ts"][0]["test"], pieces["minilm_int8--cos_proto"][0]["test"], pieces["model2vec--logreg"][0]["test"]]
    base_seq_tr = [pieces["tfidf+ling26--logreg+ts"][0]["transfer"], pieces["minilm_int8--cos_proto"][0]["transfer"], pieces["model2vec--logreg"][0]["transfer"]]
    for thr in (0.90, 0.95):
        p_te, _ = run_cascade(base_seq_te, threshold=thr)
        p_tr, _ = run_cascade(base_seq_tr, threshold=thr)
        _record_probe(f"probe:seq(a0+,cos_proto,m2v)@t{thr:.2f}", p_te, p_tr, 529.6, "probe_seq")

    # Sondeo C: entropía (default=0.70)
    for h_thr in (0.45, 0.95):
        p_te, _ = run_policy_cascade(base_seq_te, policy="entropy", threshold=h_thr)
        p_tr, _ = run_policy_cascade(base_seq_tr, policy="entropy", threshold=h_thr)
        _record_probe(f"probe:entropy_seq(a0+,cos_proto,m2v)@h{h_thr:.2f}", p_te, p_tr, 529.6, "probe_entropy")

    # Sondeo D: shrinkage en LDA (default=auto)
    for sh in (0.1, 0.5):
        lda_p = LinearDiscriminantAnalysis(solver="lsqr", shrinkage=sh).fit(sc_mlm.transform(mlm["train"]), y_train)
        _record_probe(
            f"probe:minilm_int8--lda@sh{sh:.1f}",
            lda_p.predict_proba(sc_mlm.transform(mlm["test"])),
            lda_p.predict_proba(sc_mlm.transform(mlm["transfer"])),
            22.4,
            "probe_lda",
        )

    # Sondeo E: regularización C en Model2Vec--logreg (default=1.0)
    for c_val in (0.2, 5.0):
        lr_p = LogisticRegression(max_iter=1000, C=c_val, class_weight="balanced", random_state=42).fit(sc_m2v.transform(m2v["train"]), y_train)
        _record_probe(
            f"probe:model2vec--logreg@C{c_val:g}",
            lr_p.predict_proba(sc_m2v.transform(m2v["test"])),
            lr_p.predict_proba(sc_m2v.transform(m2v["transfer"])),
            506.4,
            "probe_logreg",
        )

    # Sondeo F: exponente de ignorancia en Dempster-Shafer (default=1.0)
    elite_te = [pieces["tfidf+ling26--logreg+ts"][0]["test"], pieces["minilm_int8--lda"][0]["test"], pieces["model2vec--logreg"][0]["test"]]
    elite_tr = [pieces["tfidf+ling26--logreg+ts"][0]["transfer"], pieces["minilm_int8--lda"][0]["transfer"], pieces["model2vec--logreg"][0]["transfer"]]
    for ipow in (0.5, 2.0):
        p_te, _ = dempster_shafer_pool(elite_te, ignorance_power=ipow)
        p_tr, _ = dempster_shafer_pool(elite_tr, ignorance_power=ipow)
        _record_probe(f"probe:dempster(a0+,mlm_lda,m2v)@ip{ipow:g}", p_te, p_tr, 529.6, "probe_dempster")

    # --- 2) MINILM_INT8--LDA EN LA BATIDORA CON CAMPEONES (permutaciones completas) ---
    elite_trios = (
        ("tfidf+ling26--logreg+ts", "minilm_int8--lda", "minilm_int8--cos_proto"),
        ("minilm_int8--lda", "minilm_int8--cos_proto", "model2vec--logreg"),
        ("tfidf+ling26--comp_nb", "minilm_int8--lda", "model2vec--logreg"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--lda", "model2vec--logreg"),
    )
    for trio in elite_trios:
        total_mb = sum(pieces[n][1] for n in trio)
        for sp in ("test", "transfer"):
            seq = [pieces[n][0][sp] for n in trio]
            f1s = [single_f1[n][sp] for n in trio]
            records.append(
                _rec_v5(f"logpool({','.join(trio)})", sp, splits[sp], data_dir, classes, log_opinion_pool(seq), total_mb, f1s, seq, fusion_name="logpool")
            )
        for rec_spec in generate_topology_recipes(trio, min_k=3, max_k=3):
            names = rec_spec.encoders
            topology = str(rec_spec.params["topology"])
            for sp in ("test", "transfer"):
                seq = [pieces[n][0][sp] for n in names]
                f1s = [single_f1[n][sp] for n in names]
                sys_id, out_probs = _dispatch_topology(topology, rec_spec.params, seq, names)
                records.append(_rec_v5(sys_id, sp, splits[sp], data_dir, classes, out_probs, total_mb, f1s, seq, fusion_name=topology))

    # --- 3) STACKING / META-CLASIFICADOR (OOF 5-fold sobre train, cero fuga) ---
    stack_bases = ("tfidf+ling26--logreg+ts", "minilm_int8--lda", "minilm_int8--cos_proto", "model2vec--logreg")
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof = {n: np.zeros((len(y_train), n_cls), dtype=float) for n in stack_bases}
    for tr_idx, va_idx in skf.split(np.zeros(len(y_train)), y_train):
        tr_texts = [texts["train"][i] for i in tr_idx]
        va_texts = [texts["train"][i] for i in va_idx]
        tr_lbls = [train_labels[i] for i in tr_idx]
        y_tr_f = y_train[tr_idx]

        m_a0 = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5)
        m_a0.fit(tr_texts, tr_lbls)
        oof["tfidf+ling26--logreg+ts"][va_idx] = m_a0.clf.predict_proba(m_a0._transform(va_texts, fit=False))

        s1 = StandardScaler().fit(mlm["train"][tr_idx])
        m_lda = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(s1.transform(mlm["train"][tr_idx]), y_tr_f)
        oof["minilm_int8--lda"][va_idx] = m_lda.predict_proba(s1.transform(mlm["train"][va_idx]))

        m_pr = CosinePrototypeClassifier(temperature=10.0).fit(mlm["train"][tr_idx], y_tr_f)
        oof["minilm_int8--cos_proto"][va_idx] = m_pr.predict_proba(mlm["train"][va_idx])

        s2 = StandardScaler().fit(m2v["train"][tr_idx])
        m_lr = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(s2.transform(m2v["train"][tr_idx]), y_tr_f)
        oof["model2vec--logreg"][va_idx] = m_lr.predict_proba(s2.transform(m2v["train"][va_idx]))

    x_st_tr = np.hstack([oof[n] for n in stack_bases])
    x_st_te = np.hstack([pieces[n][0]["test"] for n in stack_bases])
    x_st_tf = np.hstack([pieces[n][0]["transfer"] for n in stack_bases])

    x_sl_tr = np.hstack([x_st_tr, ling["train"]])
    x_sl_te = np.hstack([x_st_te, ling["test"]])
    x_sl_tf = np.hstack([x_st_tf, ling["transfer"]])

    stack_mb = sum(pieces[n][1] for n in stack_bases)
    for st_name, xtr, xte, xtf, clf in (
        ("stack(4base)--logreg", x_st_tr, x_st_te, x_st_tf, LogisticRegression(max_iter=1000, C=0.5, class_weight="balanced", random_state=42)),
        ("stack(4base+ling26)--logreg", x_sl_tr, x_sl_te, x_sl_tf, LogisticRegression(max_iter=1000, C=0.5, class_weight="balanced", random_state=42)),
        ("stack(4base+ling26)--extratrees", x_sl_tr, x_sl_te, x_sl_tf, ExtraTreesClassifier(n_estimators=200, class_weight="balanced", random_state=42, n_jobs=1)),
    ):
        sc = StandardScaler().fit(xtr)
        clf.fit(sc.transform(xtr), y_train)
        for sp, x_sp in (("test", xte), ("transfer", xtf)):
            seq = [pieces[n][0][sp] for n in stack_bases]
            f1s = [single_f1[n][sp] for n in stack_bases]
            records.append(
                _rec_v5(st_name, sp, splits[sp], data_dir, classes, clf.predict_proba(sc.transform(x_sp)), stack_mb, f1s, seq, fusion_name="stacking", group="stacking")
            )

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in records)
        db_total = db.count()
    ledger_added = append_many_to_ledger(records, LEDGER_PATH)
    HISTORY_MARKDOWN.write_text(render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n")
    elapsed_s = time.perf_counter() - t0

    top_test = sorted([r for r in records if r["dataset"]["split"] == "test"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:15]
    top_transfer = sorted([r for r in records if r["dataset"]["split"] == "transfer"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:10]
    stack_rows = [r for r in records if r["context"].get("group") == "stacking" and r["dataset"]["split"] == "test"]

    lines = [
        "# Frankenstein v5 — Sondeo de parámetros, `minilm_int8--lda` y Stacking (`NCL-EVAL-1.1`)",
        "",
        f"> Tiempo total: **{elapsed_s:.1f} s** ({len(records)} registros). Total SQLite: **{db_total}**.",
        "",
        "## 1. Sondeo retroactivo de parámetros (12 variantes)",
        "",
        "| Variante | Test Acc | Test F1 | Test MCC | Test ECE | Transfer F1 |",
        "|---|---|---|---|---|---|",
    ]
    for p in sorted(probe_summary, key=lambda x: x["test_f1"], reverse=True):
        lines.append(
            f"| `{p['id']}` | {p['test_acc']:.4f} | **{p['test_f1']:.4f}** | {p['test_mcc']:.4f} | {p['test_ece']:.4f} | {p['transfer_f1']:.4f} |"
        )
    lines.extend(["", "## 2. Stacking / Meta-clasificadores OOF (`test`)", "", "| Meta-modelo | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|"])
    for r in stack_rows:
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.extend(["", "## 3. Top 15 global en `test`", "", "| # | Receta / modelo | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_test, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.extend(["", "## 4. Top 10 global en `transfer`", "", "| # | Receta / modelo | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_transfer, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.append("")

    V5_DIR.mkdir(parents=True, exist_ok=True)
    (V5_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (V5_DIR / "summary.json").write_text(
        json.dumps({"protocol": PROTOCOL.version, "elapsed_s": round(elapsed_s, 2), "measured": len(records), "db_added": db_added, "db_total": db_total, "ledger_added": ledger_added}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"FRK_V5 elapsed={elapsed_s:.1f}s measured={len(records)} db_added={db_added} db_total={db_total} ledger_new={ledger_added}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
