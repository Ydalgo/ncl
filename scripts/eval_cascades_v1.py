#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Experimento de cascadas secuenciales permutadas ``seq(A -> B -> C)`` bajo ``NCL-EVAL-1.1``.

Evalúa las 6 permutaciones ordenadas de las 3 familias distintas:
- ``tfidf+ling26--logreg+ts`` (0.8 MB, ~10.0 ms P99)
- ``minilm_int8--logreg`` (22.4 MB, ~3.17 ms P99)
- ``model2vec--logreg`` (506.4 MB, ~0.40 ms P99)

con umbrales ``0.50``, ``0.70`` y ``0.85`` en ``test`` y ``transfer`` (nunca ``blind``).
Guarda resultados en SQLite + ledger y genera ``experiments/FRK_CASCADES/README.md``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.metrics import f1_score

CAS_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAS_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_semantic_v02 import DEFAULT_DATA_DIR  # noqa: E402
from run_frankenstein_db import _build_piece_pool  # noqa: E402
from run_measurements import (  # noqa: E402
    HISTORY_MARKDOWN,
    _semantic_v02_slices,
    render_history,
)

from ncl.composition import (  # noqa: E402
    DEFAULT_DB_PATH,
    ResultsDB,
    compute_hybrid_metrics,
    generate_cascade_recipes,
    recipe_hash,
    run_cascade,
)
from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_to_ledger,
    build_record,
    load_ledger,
    sha256_file,
)

CASCADES_DIR = CAS_REPO_ROOT / "experiments" / "FRK_CASCADES"
STAGE_NAMES = (
    "tfidf+ling26--logreg+ts",
    "minilm_int8--logreg",
    "model2vec--logreg",
)
# Latencias P99 medidas en NCL-EVAL-1.1 (ms por utterance lote 1)
STAGE_LATENCIES_MS: dict[str, float] = {
    "tfidf+ling26--logreg+ts": 11.96,
    "minilm_int8--logreg": 3.17,
    "model2vec--logreg": 0.40,
}


def main() -> int:
    data_dir = DEFAULT_DATA_DIR
    pieces, splits, classes, _lbl2id, _ood = _build_piece_pool(data_dir)

    single_f1: dict[str, dict[str, float]] = {}
    for name in STAGE_NAMES:
        pmap = pieces[name][0]
        single_f1[name] = {}
        for sp in ("test", "transfer"):
            gold = [r["intent_group"] for r in splits[sp]]
            pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
            single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))

    recipes = generate_cascade_recipes(
        STAGE_NAMES,
        thresholds=(0.50, 0.70, 0.85),
        min_k=3,
        max_k=3,
    )

    records: list[dict[str, Any]] = []
    with ResultsDB(DEFAULT_DB_PATH) as db:
        for recipe in recipes:
            perm = recipe.encoders
            thr = float(recipe.params["threshold"])
            lats = [STAGE_LATENCIES_MS[name] for name in perm]
            total_mb = sum(pieces[name][1] for name in perm)
            sys_id = f"seq({'->'.join(perm)})@t{thr:.2f}"

            for sp in ("test", "transfer"):
                seq_probs = [pieces[name][0][sp] for name in perm]
                out_probs, cas_stats = run_cascade(seq_probs, thr, stage_latencies_ms=lats)
                pred_idx = np.argmax(out_probs, axis=1)
                gold = [r["intent_group"] for r in splits[sp]]
                preds = [classes[int(i)] for i in pred_idx]
                confs = [float(out_probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
                cas_f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
                hyb = compute_hybrid_metrics(
                    cas_f1,
                    [single_f1[name][sp] for name in perm],
                    seq_probs,
                    approx_size_mb=total_mb,
                )
                rec = build_record(
                    experiment_id="CAS",
                    task="intent_group",
                    system_id=sys_id,
                    dataset_id="semantic_v0.2",
                    split=sp,
                    dataset_sha256=sha256_file(data_dir / sp / "data.jsonl"),
                    gold=gold,
                    pred=preds,
                    confidences=confs,
                    slices=_semantic_v02_slices(splits[sp]),
                    efficiency={
                        "approx_total_size_mb": round(total_mb, 2),
                        "cascade": cas_stats,
                    },
                    context={
                        "recipe": recipe.to_canonical_dict(),
                        "recipe_hash": recipe_hash(recipe),
                        "hybrid_metrics": hyb,
                        "cascade": cas_stats,
                    },
                )
                records.append(rec)

        db_added = sum(db.upsert_record(r) for r in records)
        ledger_added = sum(append_to_ledger(r, LEDGER_PATH) for r in records)
        HISTORY_MARKDOWN.write_text(
            render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n"
        )

    test_recs = sorted(
        [r for r in records if r["dataset"]["split"] == "test"],
        key=lambda r: (r["metrics"]["macro_f1"], -r["efficiency"]["cascade"]["expected_latency_ms"]),
        reverse=True,
    )
    lines = [
        "# Cascadas secuenciales permutadas (`NCL-EVAL-1.1`)",
        "",
        "> 6 permutaciones × 3 umbrales (`0.50`, `0.70`, `0.85`) sobre `semantic_v0.2` (sin tocar `blind`).",
        "",
        "| # | Orden de cascada | Acc | Macro-F1 | MCC | ECE | Sinergia F1 | Etapas medias | Lat. esp. (ms) | Salida [E1, E2, E3] |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for idx, rec in enumerate(test_recs, 1):
        m = rec["metrics"]
        cal = rec["calibration"]
        hyb = rec["context"]["hybrid_metrics"]
        cas = rec["efficiency"]["cascade"]
        rates = "/".join(f"{x:.0%}" for x in cas["stage_exit_rates"])
        lines.append(
            f"| {idx} | `{rec['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | "
            f"{m['mcc']:.4f} | {cal['ece']:.4f} | {hyb['synergy_gain_f1']:+.4f} | "
            f"{cas['mean_stages_executed']:.2f} | {cas['expected_latency_ms']:.2f} | {rates} |"
        )
    lines.append("")

    CASCADES_DIR.mkdir(parents=True, exist_ok=True)
    (CASCADES_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (CASCADES_DIR / "summary.json").write_text(
        json.dumps(
            {
                "protocol": PROTOCOL.version,
                "recipes": len(recipes),
                "measured": len(records),
                "db_added": db_added,
                "ledger_added": ledger_added,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"CASCADES recipes={len(recipes)} measured={len(records)} db_added={db_added} ledger_new={ledger_added}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
