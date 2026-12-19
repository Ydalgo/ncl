#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Frankenstein v2: evaluación de bases puras + nuevas topologías de hibridación.

Cumple la regla obligatoria de ``AGENTS.md``:
1. Primero mide cada pieza **sola (base puro)** y con ``deontic_gate`` solo.
2. Después mide las 6 permutaciones de las 3 familias en:
   - Consenso 2+1 + árbitro (``agree(A,B)|C`` en modos ``replace`` y ``logpool``)
   - Cascada con fusión residual (``res_seq(A->B->C)@t0.85``)
   - Cascada por margen (``margin_seq(A->B->C)@d0.50``)
   - Cascada por entropía (``entropy_seq(A->B->C)@h0.70``)
   y sus equivalentes con ``+deontic_gate``.

Todo se registra en SQLite local (``datos/resultados_hibridos.db``) y en
``experiments/HISTORIAL_MEDICIONES.jsonl`` bajo ``NCL-EVAL-1.1`` (nunca ``blind``).
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.metrics import f1_score

TOP_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOP_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_cascades_v1 import STAGE_LATENCIES_MS, STAGE_NAMES  # noqa: E402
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
    apply_deontic_constraint_gate,
    compute_hybrid_metrics,
    run_consensus_arbiter,
    run_policy_cascade,
    run_residual_cascade,
)
from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_to_ledger,
    build_record,
    load_ledger,
    sha256_file,
)

TOPOLOGIES_DIR = TOP_REPO_ROOT / "experiments" / "FRK_TOPOLOGIES"


def _make_rec(  # noqa: PLR0913
    sys_id: str,
    split: str,
    rows: list[dict[str, Any]],
    data_dir: Path,
    classes: list[str],
    probs: np.ndarray,
    total_mb: float,
    *,
    constituent_f1s: list[float],
    constituent_probs: list[np.ndarray],
    extra_eff: dict[str, Any] | None = None,
    fusion_name: str | None = None,
) -> dict[str, Any]:
    pred_idx = np.argmax(probs, axis=1)
    gold = [r["intent_group"] for r in rows]
    preds = [classes[int(i)] for i in pred_idx]
    confs = [float(probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]
    f1 = float(f1_score(gold, preds, average="macro", zero_division=0))
    hyb = compute_hybrid_metrics(f1, constituent_f1s, constituent_probs, approx_size_mb=total_mb)
    return build_record(
        experiment_id="TOP",
        task="intent_group",
        system_id=sys_id,
        dataset_id="semantic_v0.2",
        split=split,
        dataset_sha256=sha256_file(data_dir / split / "data.jsonl"),
        gold=gold,
        pred=preds,
        confidences=confs,
        slices=_semantic_v02_slices(rows),
        efficiency={"approx_total_size_mb": round(total_mb, 2), **(extra_eff or {})},
        context={
            "recipe": {"encoders": [sys_id], "fusion": fusion_name},
            "hybrid_metrics": hyb,
            **(extra_eff or {}),
        },
    )


def main() -> int:
    data_dir = DEFAULT_DATA_DIR
    pieces, splits, classes, _lbl2id, _ood = _build_piece_pool(data_dir)
    texts = {sp: [r["text"] for r in rows] for sp, rows in splits.items()}

    # 1) BASES PUROS (regla obligatoria: cada pieza sola y +deontic_gate sola)
    single_f1: dict[str, dict[str, float]] = {}
    records: list[dict[str, Any]] = []
    for name in STAGE_NAMES:
        pmap, sz = pieces[name]
        single_f1[name] = {}
        for sp in ("test", "transfer"):
            gold = [r["intent_group"] for r in splits[sp]]
            pred = [classes[int(i)] for i in np.argmax(pmap[sp], axis=1)]
            single_f1[name][sp] = float(f1_score(gold, pred, average="macro", zero_division=0))
            records.append(
                _make_rec(
                    name,
                    sp,
                    splits[sp],
                    data_dir,
                    classes,
                    pmap[sp],
                    sz,
                    constituent_f1s=[],
                    constituent_probs=[],
                )
            )
            gated = apply_deontic_constraint_gate(pmap[sp], texts[sp], classes, penalty=0.25)
            records.append(
                _make_rec(
                    f"{name}+deontic",
                    sp,
                    splits[sp],
                    data_dir,
                    classes,
                    gated,
                    sz,
                    constituent_f1s=[single_f1[name][sp]],
                    constituent_probs=[pmap[sp]],
                    fusion_name="deontic",
                )
            )

    # 2) NUEVAS TOPOLOGÍAS SOBRE TODAS LAS PERMUTACIONES (3! = 6)
    total_mb = sum(pieces[n][1] for n in STAGE_NAMES)
    for perm in itertools.permutations(STAGE_NAMES, 3):
        lats = [STAGE_LATENCIES_MS[n] for n in perm]
        chain = "->".join(perm)
        for sp in ("test", "transfer"):
            seq = [pieces[n][0][sp] for n in perm]
            f1s = [single_f1[n][sp] for n in perm]

            # Consenso 2+1 + árbitro (replace y logpool)
            for amode in ("replace", "logpool"):
                out, st = run_consensus_arbiter(
                    seq[0], seq[1], seq[2], arbiter_mode=amode, stage_latencies_ms=lats
                )
                sys_id = f"agree({perm[0]},{perm[1]})|{perm[2]}+{amode}"
                records.append(
                    _make_rec(
                        sys_id, sp, splits[sp], data_dir, classes, out, total_mb,
                        constituent_f1s=f1s, constituent_probs=seq,
                        extra_eff={"topology": st}, fusion_name=f"agree_{amode}",
                    )
                )

            # Cascada con fusión residual (logpool @ 0.85)
            out_r, st_r = run_residual_cascade(seq, 0.85, mode="logpool", stage_latencies_ms=lats)
            records.append(
                _make_rec(
                    f"res_seq({chain})@t0.85", sp, splits[sp], data_dir, classes, out_r, total_mb,
                    constituent_f1s=f1s, constituent_probs=seq,
                    extra_eff={"topology": st_r}, fusion_name="res_seq",
                )
            )

            # Cascada por margen (@ 0.50) y por entropía (@ 0.70)
            for pol, thr, tag in (("margin", 0.50, "d0.50"), ("entropy", 0.70, "h0.70")):
                out_p, st_p = run_policy_cascade(seq, policy=pol, threshold=thr, stage_latencies_ms=lats)
                records.append(
                    _make_rec(
                        f"{pol}_seq({chain})@{tag}", sp, splits[sp], data_dir, classes, out_p, total_mb,
                        constituent_f1s=f1s, constituent_probs=seq,
                        extra_eff={"topology": st_p}, fusion_name=f"{pol}_seq",
                    )
                )
                # + deontic gate
                out_pd = apply_deontic_constraint_gate(out_p, texts[sp], classes, penalty=0.25)
                records.append(
                    _make_rec(
                        f"{pol}_seq({chain})@{tag}+deontic", sp, splits[sp], data_dir, classes, out_pd, total_mb,
                        constituent_f1s=f1s, constituent_probs=seq,
                        extra_eff={"topology": st_p}, fusion_name=f"{pol}_seq+deontic",
                    )
                )

    with ResultsDB(DEFAULT_DB_PATH) as db:
        db_added = sum(db.upsert_record(r) for r in records)
        total_db = db.count()
    ledger_added = sum(append_to_ledger(r, LEDGER_PATH) for r in records)
    HISTORY_MARKDOWN.write_text(
        render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n"
    )

    test_recs = sorted(
        [r for r in records if r["dataset"]["split"] == "test"],
        key=lambda r: (r["metrics"]["macro_f1"], -r["calibration"]["aurc"]),
        reverse=True,
    )
    lines = [
        "# Topologías avanzadas Frankenstein v2 (`NCL-EVAL-1.1`)",
        "",
        f"> Bases puras + 6 permutaciones en consenso 2+1, residual, margen, entropía y `+deontic`. Total SQLite: **{total_db}**.",
        "",
        "| # | Sistema / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 | Lat. esp. (ms) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for idx, rec in enumerate(test_recs[:25], 1):
        m = rec["metrics"]
        cal = rec["calibration"]
        hyb = rec["context"]["hybrid_metrics"]
        top = rec["efficiency"].get("topology") or {}
        lat_s = f"{top['expected_latency_ms']:.2f}" if "expected_latency_ms" in top else "-"
        lines.append(
            f"| {idx} | `{rec['system_id']}` | {m['accuracy']:.4f} | **{m['macro_f1']:.4f}** | "
            f"{m['mcc']:.4f} | {cal['ece']:.4f} | {cal['aurc']:.4f} | "
            f"{hyb['synergy_gain_f1']:+.4f} | {lat_s} |"
        )
    lines.append("")

    TOPOLOGIES_DIR.mkdir(parents=True, exist_ok=True)
    (TOPOLOGIES_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (TOPOLOGIES_DIR / "summary.json").write_text(
        json.dumps(
            {
                "protocol": PROTOCOL.version,
                "measured": len(records),
                "db_added": db_added,
                "db_total": total_db,
                "ledger_added": ledger_added,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"TOPOLOGIES measured={len(records)} db_added={db_added} db_total={total_db} ledger_new={ledger_added}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
