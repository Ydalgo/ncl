#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Permutaciones completas de orden para los tríos de Frankenstein v3.

Utiliza la función unificada ``generate_topology_recipes()`` para ejecutar
todas las permutaciones ``A -> B -> C`` de los 5 tríos de ``FRK_V3_MATH`` sobre
las 6 topologías sensibles al orden:
- ``seq@t0.85``
- ``res_seq@t0.85``
- ``entropy_seq@h0.70``
- ``margin_seq@d0.50``
- ``agree_replace``
- ``agree_logpool``

Guarda en SQLite (``datos/resultados_hibridos.db``) y en el ledger oficial
``experiments/HISTORIAL_MEDICIONES.jsonl`` sin duplicar registros existentes.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.naive_bayes import ComplementNB
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

PERMS_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PERMS_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_a2_model2vec import LocalModel2VecEncoder, find_cached_potion_dir  # noqa: E402
from eval_cached_onnx import ONNXMiniLMEncoder, _find_snapshot  # noqa: E402
from eval_frankenstein_v3 import _rec  # noqa: E402
from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402
from run_measurements import HISTORY_MARKDOWN, render_history  # noqa: E402

from ncl.bayesian import apply_temperature_scaling, fit_temperature_scaling  # noqa: E402
from ncl.composition import (  # noqa: E402
    DEFAULT_DB_PATH,
    CosinePrototypeClassifier,
    ResultsDB,
    generate_topology_recipes,
    run_cascade,
    run_consensus_arbiter,
    run_policy_cascade,
    run_residual_cascade,
)
from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_to_ledger,
    load_ledger,
)
from ncl.linguistics import extract_linguistic_matrix  # noqa: E402

PERMS_DIR = PERMS_REPO_ROOT / "experiments" / "FRK_V3_PERMS"


def _dispatch_topology(
    topology: str,
    params: dict[str, Any],
    seq: list[np.ndarray],
    names: tuple[str, ...],
) -> tuple[str, np.ndarray]:
    if topology == "seq":
        thr = float(params["threshold"])
        out, _ = run_cascade(seq, threshold=thr)
        return f"seq({'->'.join(names)})@t{thr:.2f}", out
    if topology == "res_seq":
        thr = float(params["threshold"])
        out, _ = run_residual_cascade(seq, threshold=thr, mode="logpool")
        return f"res_seq({'->'.join(names)})@t{thr:.2f}", out
    if topology == "entropy_seq":
        thr = float(params["threshold"])
        out, _ = run_policy_cascade(seq, policy="entropy", threshold=thr)
        return f"entropy_seq({'->'.join(names)})@h{thr:.2f}", out
    if topology == "margin_seq":
        thr = float(params["threshold"])
        out, _ = run_policy_cascade(seq, policy="margin", threshold=thr)
        return f"margin_seq({'->'.join(names)})@d{thr:.2f}", out
    if topology in ("agree_replace", "agree_logpool"):
        mode = str(params["arbiter_mode"])
        out, _ = run_consensus_arbiter(seq[0], seq[1], seq[2], arbiter_mode=mode)
        return f"agree({names[0]},{names[1]})|{names[2]}+{mode}", out
    raise ValueError(f"Topología no soportada: {topology}")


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
        _find_snapshot(
            "models--sentence-transformers--all-MiniLM-L6-v2",
            ("onnx/model_quint8_avx2.onnx", "tokenizer.json"),
        )
    )
    enc_m2v = LocalModel2VecEncoder(find_cached_potion_dir())
    mlm = {sp: enc_mlm.encode(texts[sp]) for sp in splits}
    m2v = {sp: enc_m2v.encode(texts[sp]) for sp in splits}

    pieces: dict[str, tuple[dict[str, np.ndarray], float]] = {}

    a0p = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5)
    a0p.fit(texts["train"], train_labels)
    t_a0p = fit_temperature_scaling(
        a0p.clf.predict_proba(a0p._transform(texts["val"], fit=False)), y_val
    )
    pieces["tfidf+ling26--logreg+ts"] = (
        {
            sp: apply_temperature_scaling(
                a0p.clf.predict_proba(a0p._transform(texts[sp], fit=False)), t_a0p
            )
            for sp in ("val", "test", "transfer")
        },
        0.8,
    )

    cnb_vec = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5).vectorizer
    x_tr_nb = hstack([cnb_vec.fit_transform(texts["train"]), csr_matrix(ling["train"] * 0.5)]).tocsr()
    cnb = ComplementNB(alpha=0.5).fit(x_tr_nb, y_train)
    pieces["tfidf+ling26--comp_nb"] = (
        {
            sp: cnb.predict_proba(
                hstack([cnb_vec.transform(texts[sp]), csr_matrix(ling[sp] * 0.5)]).tocsr()
            )
            for sp in ("val", "test", "transfer")
        },
        0.8,
    )

    for tag, embs, sz in (("minilm_int8", mlm, 22.4), ("model2vec", m2v, 506.4)):
        sc = StandardScaler().fit(embs["train"])
        lr = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42)
        lr.fit(sc.transform(embs["train"]), y_train)
        pieces[f"{tag}--logreg"] = (
            {sp: lr.predict_proba(sc.transform(embs[sp])) for sp in ("val", "test", "transfer")},
            sz,
        )

        proto = CosinePrototypeClassifier(temperature=10.0).fit(embs["train"], y_train)
        pieces[f"{tag}--cos_proto"] = (
            {sp: proto.predict_proba(embs[sp]) for sp in ("val", "test", "transfer")},
            sz,
        )

        mlp = MLPClassifier(hidden_layer_sizes=(64,), max_iter=300, alpha=1e-2, random_state=42)
        mlp.fit(sc.transform(embs["train"]), y_train)
        pieces[f"{tag}--mlp64"] = (
            {sp: mlp.predict_proba(sc.transform(embs[sp])) for sp in ("val", "test", "transfer")},
            sz,
        )

    single_f1: dict[str, dict[str, float]] = {}
    for name, (pmap, _) in pieces.items():
        single_f1[name] = {}
        for sp in ("test", "transfer"):
            gold = [r["intent_group"] for r in splits[sp]]
            pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
            single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))

    trios = (
        ("tfidf+ling26--comp_nb", "minilm_int8--cos_proto", "model2vec--mlp64"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--mlp64", "model2vec--mlp64"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--logreg", "model2vec--mlp64"),
        ("tfidf+ling26--comp_nb", "minilm_int8--logreg", "model2vec--logreg"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--cos_proto", "model2vec--logreg"),
    )

    records: list[dict[str, Any]] = []
    for trio in trios:
        recipes = generate_topology_recipes(trio, min_k=3, max_k=3)
        total_mb = sum(pieces[n][1] for n in trio)
        for rec_spec in recipes:
            names = rec_spec.encoders
            topology = str(rec_spec.params["topology"])
            for sp in ("test", "transfer"):
                seq = [pieces[n][0][sp] for n in names]
                f1s = [single_f1[n][sp] for n in names]
                sys_id, out_probs = _dispatch_topology(topology, rec_spec.params, seq, names)
                records.append(
                    _rec(
                        sys_id,
                        sp,
                        splits[sp],
                        data_dir,
                        classes,
                        out_probs,
                        total_mb,
                        f1s,
                        seq,
                        fusion_name=topology,
                    )
                )

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in records)
        db_total = db.count()
    ledger_added = sum(append_to_ledger(r, LEDGER_PATH) for r in records)
    HISTORY_MARKDOWN.write_text(
        render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n"
    )

    for sp_name in ("test", "transfer"):
        ranked = sorted(
            [r for r in records if r["dataset"]["split"] == sp_name],
            key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]),
            reverse=True,
        )
        if sp_name == "test":
            top_test = ranked[:15]
        else:
            top_transfer = ranked[:10]

    lines = [
        "# Frankenstein v3 — Permutaciones completas de orden (`NCL-EVAL-1.1`)",
        "",
        f"> 5 tríos × 6 permutaciones × 6 topologías (`seq`, `res_seq`, `entropy_seq`, `margin_seq`, `agree_replace`, `agree_logpool`) usando `generate_topology_recipes()`. Total SQLite: **{db_total}**.",
        "",
        "## Top 15 en `test`",
        "",
        "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for idx, rec in enumerate(top_test, 1):
        m = rec["metrics"]
        cal = rec["calibration"]
        hyb = rec["context"]["hybrid_metrics"]
        lines.append(
            f"| {idx} | `{rec['system_id']}` | {m['accuracy']:.4f} | "
            f"**{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {cal['ece']:.4f} | "
            f"{cal['aurc']:.4f} | {hyb['synergy_gain_f1']:+.4f} |"
        )
    lines.extend(
        [
            "",
            "## Top 10 en `transfer`",
            "",
            "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |",
            "|---|---|---|---|---|---|---|---|",
        ]
    )
    for idx, rec in enumerate(top_transfer, 1):
        m = rec["metrics"]
        cal = rec["calibration"]
        hyb = rec["context"]["hybrid_metrics"]
        lines.append(
            f"| {idx} | `{rec['system_id']}` | {m['accuracy']:.4f} | "
            f"**{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {cal['ece']:.4f} | "
            f"{cal['aurc']:.4f} | {hyb['synergy_gain_f1']:+.4f} |"
        )
    lines.append("")

    PERMS_DIR.mkdir(parents=True, exist_ok=True)
    (PERMS_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (PERMS_DIR / "summary.json").write_text(
        json.dumps(
            {
                "protocol": PROTOCOL.version,
                "measured": len(records),
                "db_added": db_added,
                "db_total": db_total,
                "ledger_added": ledger_added,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(
        f"FRK_V3_PERMS measured={len(records)} db_added={db_added} db_total={db_total} ledger_new={ledger_added}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
