#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Frankenstein v7: validación experimental de las mejoras de auditoría de código:
1. Baselines puros nuevos (medidos solos primero en ``NCL-EVAL-1.1`` + SQLite):
   - ``SphericalCosinePrototypeClassifier`` (normalización por vector antes del centroide)
   - ``RegularizedMahalanobisClassifier`` (``oas``, ``ledoit_wolf``, ``diag``)
2. ``run_entropy_cost_gate()`` (entropía + margen + coste de latencia) sobre
   las 6 permutaciones del trío campeón (``a0+``, ``cos_proto``, ``model2vec``).
3. Batidora con las mejores geometrías nuevas (``val``) + campeones previos.
"""

from __future__ import annotations

import itertools
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.preprocessing import StandardScaler

V7_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V7_REPO_ROOT / "src"))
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
    SphericalCosinePrototypeClassifier,
    compute_hybrid_metrics,
    generate_topology_recipes,
)
from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_many_to_ledger,
    build_record,
    load_ledger,
    sha256_file,
)
from ncl.optimization import RegularizedMahalanobisClassifier, run_entropy_cost_gate  # noqa: E402

V7_DIR = V7_REPO_ROOT / "experiments" / "FRK_V7_GEOM_GATE"
STAGE_LATENCIES_MS = {
    "tfidf+ling26--logreg+ts": 0.4,
    "minilm_int8--cos_proto": 3.2,
    "model2vec--logreg": 0.4,
}


def _rec_v7(  # noqa: PLR0913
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
    extra_eff: dict[str, Any] | None = None,
) -> dict[str, Any]:
    pred_idx = np.argmax(probs, axis=1)
    gold = [r["intent_group"] for r in rows]
    preds = [classes[int(i)] for i in pred_idx]
    confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
    f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
    hyb = compute_hybrid_metrics(f1, constituent_f1s, constituent_probs, approx_size_mb=size_mb)
    eff: dict[str, Any] = {"approx_total_size_mb": round(size_mb, 2)}
    if extra_eff:
        eff.update(extra_eff)
    return build_record(
        experiment_id="FRK7",
        task="intent_group",
        system_id=sys_id,
        dataset_id="semantic_v0.2",
        split=split,
        dataset_sha256=sha256_file(data_dir / split / "data.jsonl"),
        gold=gold,
        pred=preds,
        confidences=confs,
        slices=_semantic_v02_slices(rows),
        efficiency=eff,
        context={"recipe": {"encoders": [sys_id], "fusion": fusion_name}, "hybrid_metrics": hyb},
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

    # Campeones previos
    a0p = HybridTFIDFLinguisticModel(classifier="logreg", ling_weight=0.5)
    a0p.fit(texts["train"], train_labels)
    t_a0p = fit_temperature_scaling(a0p.clf.predict_proba(a0p._transform(texts["val"], fit=False)), y_val)
    pieces["tfidf+ling26--logreg+ts"] = (
        {sp: apply_temperature_scaling(a0p.clf.predict_proba(a0p._transform(texts[sp], fit=False)), t_a0p) for sp in ("val", "test", "transfer")},
        0.8,
    )
    proto_mlm = CosinePrototypeClassifier(temperature=10.0).fit(mlm["train"], y_train)
    pieces["minilm_int8--cos_proto"] = ({sp: proto_mlm.predict_proba(mlm[sp]) for sp in ("val", "test", "transfer")}, 22.4)
    sc_m2v = StandardScaler().fit(m2v["train"])
    lr_m2v = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42).fit(sc_m2v.transform(m2v["train"]), y_train)
    pieces["model2vec--logreg"] = ({sp: lr_m2v.predict_proba(sc_m2v.transform(m2v[sp])) for sp in ("val", "test", "transfer")}, 506.4)

    # --- 1) NUEVAS GEOMETRÍAS PURAS (evaluadas primero SOLAS) ---
    new_pure_names: list[str] = []
    for tag, embs, sz in (("minilm_int8", mlm, 22.4), ("model2vec", m2v, 506.4)):
        sph = SphericalCosinePrototypeClassifier(temperature=10.0, global_shrink=0.05).fit(embs["train"], y_train)
        nm = f"{tag}--spherical_proto"
        pieces[nm] = ({sp: sph.predict_proba(embs[sp]) for sp in ("val", "test", "transfer")}, sz)
        new_pure_names.append(nm)

        sc = StandardScaler().fit(embs["train"])
        x_tr = sc.transform(embs["train"])
        for mode in ("oas", "ledoit_wolf", "diag"):
            mhl = RegularizedMahalanobisClassifier(mode=mode, temperature=1.0).fit(x_tr, y_train)
            nm = f"{tag}--mahal_{mode}"
            pieces[nm] = ({sp: mhl.predict_proba(sc.transform(embs[sp])) for sp in ("val", "test", "transfer")}, sz)
            new_pure_names.append(nm)

    single_f1: dict[str, dict[str, float]] = {}
    records: list[dict[str, Any]] = []
    for name, (pmap, sz) in pieces.items():
        single_f1[name] = {}
        for sp in ("val", "test", "transfer"):
            gold = [r["intent_group"] for r in splits[sp]]
            pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
            single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))
            if sp in ("test", "transfer") and name in new_pure_names:
                records.append(_rec_v7(name, sp, splits[sp], data_dir, classes, pmap[sp], sz, [], []))

    # --- 2) ENTROPY + MARGIN + COST GATING sobre el trío campeón ---
    champ = ("tfidf+ling26--logreg+ts", "minilm_int8--cos_proto", "model2vec--logreg")
    champ_mb = sum(pieces[n][1] for n in champ)
    gate_rows: list[dict[str, Any]] = []
    for perm in itertools.permutations(champ, 3):
        lats = [STAGE_LATENCIES_MS[n] for n in perm]
        for ent_thr, min_m in ((0.55, 0.30), (0.75, 0.20), (0.95, 0.10)):
            sys_id = f"egate({'->'.join(perm)})@h{ent_thr:.2f}_m{min_m:.2f}"
            for sp in ("test", "transfer"):
                seq = [pieces[n][0][sp] for n in perm]
                f1s = [single_f1[n][sp] for n in perm]
                out_p, stats = run_entropy_cost_gate(seq, entropy_threshold=ent_thr, min_margin=min_m, stage_latencies_ms=lats)
                rec = _rec_v7(
                    sys_id,
                    sp,
                    splits[sp],
                    data_dir,
                    classes,
                    out_p,
                    champ_mb,
                    f1s,
                    seq,
                    fusion_name="entropy_cost_gate",
                    extra_eff={"expected_latency_ms": stats["expected_latency_ms"], "mean_stages": stats["mean_stages_executed"]},
                )
                records.append(rec)
                if sp == "test":
                    gate_rows.append(
                        {
                            "id": sys_id,
                            "acc": rec["metrics"]["accuracy"],
                            "f1": rec["metrics"]["macro_f1"],
                            "mcc": rec["metrics"]["mcc"],
                            "ece": rec["calibration"]["ece"],
                            "expected_ms": stats["expected_latency_ms"],
                        }
                    )

    # --- 3) MEJOR NUEVA GEOMETRÍA POR VAL EN LA BATIDORA CON CAMPEONES ---
    best_new_mlm = max([n for n in new_pure_names if n.startswith("minilm_int8--")], key=lambda n: single_f1[n]["val"])
    best_new_m2v = max([n for n in new_pure_names if n.startswith("model2vec--")], key=lambda n: single_f1[n]["val"])
    blend_trios = (
        ("tfidf+ling26--logreg+ts", best_new_mlm, "model2vec--logreg"),
        ("tfidf+ling26--logreg+ts", "minilm_int8--cos_proto", best_new_m2v),
    )
    for trio in blend_trios:
        total_mb = sum(pieces[n][1] for n in trio)
        for rec_spec in generate_topology_recipes(trio, min_k=3, max_k=3):
            names = rec_spec.encoders
            topology = str(rec_spec.params["topology"])
            for sp in ("test", "transfer"):
                seq = [pieces[n][0][sp] for n in names]
                f1s = [single_f1[n][sp] for n in names]
                sys_id, out_p = _dispatch_topology(topology, rec_spec.params, seq, names)
                records.append(_rec_v7(sys_id, sp, splits[sp], data_dir, classes, out_p, total_mb, f1s, seq, fusion_name=topology))

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in records)
        db_total = db.count()
    ledger_added = append_many_to_ledger(records, LEDGER_PATH)
    HISTORY_MARKDOWN.write_text(render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n")
    elapsed_s = time.perf_counter() - t0

    pure_rows = sorted([r for r in records if r["system_id"] in new_pure_names and r["dataset"]["split"] == "test"], key=lambda r: r["metrics"]["macro_f1"], reverse=True)
    top_gates = sorted(gate_rows, key=lambda x: (x["f1"], -x["expected_ms"]), reverse=True)[:10]
    top_test = sorted([r for r in records if r["dataset"]["split"] == "test"], key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]), reverse=True)[:12]

    lines = [
        "# Frankenstein v7 — Mahalanobis regularizada, Prototipos Esféricos y Entropy Gating (`NCL-EVAL-1.1`)",
        "",
        f"> Tiempo total: **{elapsed_s:.1f} s** ({len(records)} registros). Mejores geometrías en `val`: `{best_new_mlm}`, `{best_new_m2v}`. Total SQLite: **{db_total}**.",
        "",
        "## 1. Baselines puros nuevos (`test`)",
        "",
        "| Modelo puro | Acc | Macro-F1 | MCC | ECE | AURC |",
        "|---|---|---|---|---|---|",
    ]
    for r in pure_rows:
        m, c = r["metrics"], r["calibration"]
        lines.append(f"| `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} |")
    lines.extend(["", "## 2. Top 10 Entropy+Margin+Cost Gating (`test`)", "", "| Gate | Acc | Macro-F1 | MCC | ECE | Lat. esperada (ms) |", "|---|---|---|---|---|---:|"])
    for g in top_gates:
        lines.append(f"| `{g['id']}` | {g['acc']:.4f} | **{g['f1']:.4f}** | {g['mcc']:.4f} | {g['ece']:.4f} | {g['expected_ms']:.2f} |")
    lines.extend(["", "## 3. Top 12 global en `test`", "", "| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |", "|---|---|---|---|---|---|---|---|"])
    for i, r in enumerate(top_test, 1):
        m, c, h = r["metrics"], r["calibration"], r["context"]["hybrid_metrics"]
        lines.append(f"| {i} | `{r['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | {m['mcc']:.4f} | {c['ece']:.4f} | {c['aurc']:.4f} | {h['synergy_gain_f1']:+.4f} |")
    lines.append("")

    V7_DIR.mkdir(parents=True, exist_ok=True)
    (V7_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (V7_DIR / "summary.json").write_text(
        json.dumps({"protocol": PROTOCOL.version, "elapsed_s": round(elapsed_s, 2), "measured": len(records), "db_added": db_added, "db_total": db_total, "ledger_added": ledger_added}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"FRK_V7 elapsed={elapsed_s:.1f}s measured={len(records)} db_added={db_added} db_total={db_total} ledger_new={ledger_added}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
