#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Frankenstein v3: nuevas familias matemáticas (Bayes puro, Prototipos Coseno,
MLP compacta y fusión por rangos Borda Count).

Cumple ``AGENTS.md``: primero mide **cada pieza nueva sola** en ``NCL-EVAL-1.1``
y SQLite, y después las mezcla en la batidora con nuestros campeones previos
(``tfidf+ling26--logreg+ts``, ``minilm_int8--logreg``, ``model2vec--logreg``).
Nunca accede a ``blind``.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.metrics import f1_score
from sklearn.naive_bayes import ComplementNB
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

V3_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V3_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_a2_model2vec import LocalModel2VecEncoder, find_cached_potion_dir  # noqa: E402
from eval_cached_onnx import ONNXMiniLMEncoder, _find_snapshot  # noqa: E402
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
    borda_rank_pool,
    compute_hybrid_metrics,
    log_opinion_pool,
    run_consensus_arbiter,
    run_policy_cascade,
)
from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_to_ledger,
    build_record,
    load_ledger,
    sha256_file,
)
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402

V3_DIR = V3_REPO_ROOT / "experiments" / "FRK_V3_MATH"


def _rec(  # noqa: PLR0913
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
) -> dict[str, Any]:
    pred_idx = np.argmax(probs, axis=1)
    gold = [r["intent_group"] for r in rows]
    preds = [classes[int(i)] for i in pred_idx]
    confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
    f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
    hyb = compute_hybrid_metrics(f1, constituent_f1s, constituent_probs, approx_size_mb=size_mb)
    return build_record(
        experiment_id="FRK3",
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
        context={"recipe": {"encoders": [sys_id], "fusion": fusion_name}, "hybrid_metrics": hyb},
    )


def main() -> int:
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
        _find_snapshot("models--sentence-transformers--all-MiniLM-L6-v2", ("onnx/model_quint8_avx2.onnx", "tokenizer.json"))
    )
    enc_m2v = LocalModel2VecEncoder(find_cached_potion_dir())
    mlm = {sp: enc_mlm.encode(texts[sp]) for sp in splits}
    m2v = {sp: enc_m2v.encode(texts[sp]) for sp in splits}

    pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {}

    # Piezas campeonas previas (referencia)
    a0p = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5)
    a0p.fit(texts["train"], train_labels)
    t_a0p = fit_temperature_scaling(a0p.clf.predict_proba(a0p._transform(texts["val"], fit=False)), y_val)
    pieces["tfidf+ling26--logreg+ts"] = (
        {sp: apply_temperature_scaling(a0p.clf.predict_proba(a0p._transform(texts[sp], fit=False)), t_a0p) for sp in ("val", "test", "transfer")},
        0.8,
    )

    for tag, embs, sz in (("minilm_int8", mlm, 22.4), ("model2vec", m2v, 506.4)):
        sc = StandardScaler().fit(embs["train"])
        from sklearn.linear_model import LogisticRegression  # noqa: PLC0415

        lr = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42)
        lr.fit(sc.transform(embs["train"]), y_train)
        pieces[f"{tag}--logreg"] = ({sp: lr.predict_proba(sc.transform(embs[sp])) for sp in ("val", "test", "transfer")}, sz)

    # --- 1) NUEVAS FAMILIAS MATEMÁTICAS (evaluadas primero SOLAS) ---
    # a) ComplementNB (Bayes generativo puro sobre TF-IDF + ling26)
    cnb_vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    x_tr_nb = hstack([cnb_vec.fit_transform(texts["train"]), csr_matrix(ling["train"] * 0.5)]).tocsr()
    cnb = ComplementNB(alpha=0.5).fit(x_tr_nb, y_train)
    pieces["tfidf+ling26--comp_nb"] = (
        {
            sp: cnb.predict_proba(hstack([cnb_vec.transform(texts[sp]), csr_matrix(ling[sp] * 0.5)]).tocsr())
            for sp in ("val", "test", "transfer")
        },
        0.8,
    )

    # b) CosinePrototypeClassifier (geometría pura de centroides)
    for tag, embs, sz in (("minilm_int8", mlm, 22.4), ("model2vec", m2v, 506.4)):
        proto = CosinePrototypeClassifier(temperature=10.0).fit(embs["train"], y_train)
        pieces[f"{tag}--cos_proto"] = (
            {sp: proto.predict_proba(embs[sp]) for sp in ("val", "test", "transfer")},
            sz,
        )

    # c) MLP compacta no lineal (64-d hidden)
    for tag, embs, sz in (("minilm_int8", mlm, 22.4), ("model2vec", m2v, 506.4)):
        sc = StandardScaler().fit(embs["train"])
        mlp = MLPClassifier(hidden_layer_sizes=(64,), max_iter=300, alpha=1e-2, random_state=42)
        mlp.fit(sc.transform(embs["train"]), y_train)
        pieces[f"{tag}--mlp64"] = (
            {sp: mlp.predict_proba(sc.transform(embs[sp])) for sp in ("val", "test", "transfer")},
            sz,
        )

    new_pure_names = [
        "tfidf+ling26--comp_nb",
        "minilm_int8--cos_proto",
        "model2vec--cos_proto",
        "minilm_int8--mlp64",
        "model2vec--mlp64",
    ]
    single_f1: dict[str, dict[str, float]] = {}
    records: list[dict[str, Any]] = []
    for name, (pmap, sz) in pieces.items():
        single_f1[name] = {}
        for sp in ("test", "transfer"):
            gold = [r["intent_group"] for r in splits[sp]]
            pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
            single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))
            if name in new_pure_names:
                records.append(_rec(name, sp, splits[sp], data_dir, classes, pmap[sp], sz, [], []))

    # --- 2) BATIDORA V3: nuevas familias + campeones previos ---
    # Borda Count (Teoría de Elección Social) sobre tríos diversos
    trios = [
        ("tfidf+ling26--comp_nb", "minilm_int8--cos_proto", "model2vec--mlp64"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--mlp64", "model2vec--mlp64"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--logreg", "model2vec--mlp64"),
        ("tfidf+ling26--comp_nb", "minilm_int8--logreg", "model2vec--logreg"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--cos_proto", "model2vec--logreg"),
    ]
    for trio in trios:
        total_mb = sum(pieces[n][1] for n in trio)
        for sp in ("test", "transfer"):
            seq = [pieces[n][0][sp] for n in trio]
            f1s = [single_f1[n][sp] for n in trio]
            # Borda rank fusion
            b_probs = borda_rank_pool(seq)
            records.append(_rec(f"borda({','.join(trio)})", sp, splits[sp], data_dir, classes, b_probs, total_mb, f1s, seq, fusion_name="borda"))
            # Logpool
            l_probs = log_opinion_pool(seq)
            records.append(_rec(f"logpool({','.join(trio)})", sp, splits[sp], data_dir, classes, l_probs, total_mb, f1s, seq, fusion_name="logpool"))

    # Consenso 2+1 y cascada de entropía con las mejores piezas nuevas (MLP64 + campeones)
    elite_4 = ("tfidf+ling26--logreg+ts", "minilm_int8--logreg", "model2vec--logreg", "model2vec--mlp64")
    for perm in itertools.permutations(elite_4[:3], 3):
        # Árbitro reemplazando model2vec--logreg por model2vec--mlp64 en las 6 permutaciones
        trio_mlp = tuple("model2vec--mlp64" if n == "model2vec--logreg" else n for n in perm)
        total_mb = sum(pieces[n][1] for n in trio_mlp)
        for sp in ("test", "transfer"):
            seq = [pieces[n][0][sp] for n in trio_mlp]
            f1s = [single_f1[n][sp] for n in trio_mlp]
            out_a, _ = run_consensus_arbiter(seq[0], seq[1], seq[2], arbiter_mode="replace")
            records.append(_rec(f"agree({trio_mlp[0]},{trio_mlp[1]})|{trio_mlp[2]}+replace", sp, splits[sp], data_dir, classes, out_a, total_mb, f1s, seq, fusion_name="agree_replace"))
            out_e, _ = run_policy_cascade(seq, policy="entropy", threshold=0.70)
            records.append(_rec(f"entropy_seq({'->'.join(trio_mlp)})@h0.70", sp, splits[sp], data_dir, classes, out_e, total_mb, f1s, seq, fusion_name="entropy_seq"))

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in records)
        db_total = db.count()
    ledger_added = sum(append_to_ledger(r, LEDGER_PATH) for r in records)
    HISTORY_MARKDOWN.write_text(render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n")

    test_recs = sorted(
        [r for r in records if r["dataset"]["split"] == "test"],
        key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]),
        reverse=True,
    )
    lines = [
        "# Frankenstein v3 — Nuevas familias matemáticas (`NCL-EVAL-1.1`)",
        "",
        f"> Bayes (`ComplementNB`), Prototipos Coseno, `MLP64` y `Borda Count`. Total SQLite: **{db_total}**.",
        "",
        "| # | Receta / modelo | ~MB | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for idx, rec in enumerate(test_recs[:20], 1):
        m = rec["metrics"]
        cal = rec["calibration"]
        hyb = rec["context"]["hybrid_metrics"]
        mb = rec["efficiency"]["approx_total_size_mb"]
        lines.append(
            f"| {idx} | `{rec['system_id']}` | {mb:.1f} | {m['accuracy']:.4f} | "
            f"**{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {cal['ece']:.4f} | "
            f"{cal['aurc']:.4f} | {hyb['synergy_gain_f1']:+.4f} |"
        )
    lines.append("")

    V3_DIR.mkdir(parents=True, exist_ok=True)
    (V3_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (V3_DIR / "summary.json").write_text(
        json.dumps({"protocol": PROTOCOL.version, "measured": len(records), "db_added": db_added, "db_total": db_total, "ledger_added": ledger_added}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"FRK_V3 measured={len(records)} db_added={db_added} db_total={db_total} ledger_new={ledger_added}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
