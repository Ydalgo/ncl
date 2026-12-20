#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Auditoría de acuerdo humano (Cohen's kappa) sobre las 73 frases difíciles
revisadas manualmente en ``datos/gold_reviewed.jsonl`` (local, fuera de Git).

Compara las etiquetas humanas ``gold_human_reviewed`` contra:
1. Las etiquetas previas de ``semantic_v0.3`` (desglosado por origen:
   ``semantic_v0.2`` core vs ``tatoeba_es_silver``).
2. La predicción de la Mesa de 3 Expertos (``predicted_intent``).

Solo publica métricas agregadas (cero textos crudos en Git).
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from sklearn.metrics import accuracy_score, cohen_kappa_score, f1_score

HA_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HA_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_semantic_v02 import load_split  # noqa: E402

V03_DATA_DIR = HA_REPO_ROOT / "data" / "processed" / "semantic_v0.3"
GOLD_PATH = HA_REPO_ROOT / "datos" / "gold_reviewed.jsonl"
OUT_DIR = HA_REPO_ROOT / "experiments" / "HUMAN_AGREEMENT_V03"


def main() -> int:
    if not GOLD_PATH.exists():
        raise FileNotFoundError(f"No existe {GOLD_PATH}")

    reviewed = [
        json.loads(line)
        for line in GOLD_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip() and not json.loads(line).get("ambiguous")
    ]
    # Índice por texto normalizado (solo en memoria local)
    lookup: dict[str, dict[str, Any]] = {}
    for sp in ("test", "transfer"):
        for r in load_split(V03_DATA_DIR, sp):
            lookup[" ".join(r["text"].strip().lower().split())] = {**r, "_split": sp}

    matched: list[tuple[str, str, str, str, str]] = []  # (human, v03, pred, origin, split)
    for r in reviewed:
        key = " ".join(str(r["text"]).strip().lower().split())
        src = lookup.get(key)
        if src is None:
            continue
        matched.append(
            (
                str(r["intent_group"]),
                str(src["intent_group"]),
                str(r["predicted_intent"]),
                str(src.get("origin_dataset", "unknown")),
                str(src["_split"]),
            )
        )

    def _stats(subset: list[tuple[str, str, str, str, str]]) -> dict[str, Any]:
        if not subset:
            return {"n": 0}
        h = [x[0] for x in subset]
        v = [x[1] for x in subset]
        p = [x[2] for x in subset]
        return {
            "n": len(subset),
            "human_vs_v03_acc": round(float(accuracy_score(h, v)), 4),
            "human_vs_v03_kappa": round(float(cohen_kappa_score(h, v)), 4),
            "human_vs_board_acc": round(float(accuracy_score(h, p)), 4),
            "human_vs_board_kappa": round(float(cohen_kappa_score(h, p)), 4),
            "human_vs_board_macro_f1": round(float(f1_score(h, p, average="macro", zero_division=0)), 4),
        }

    overall = _stats(matched)
    by_origin = {
        orig: _stats([x for x in matched if x[3] == orig])
        for orig in sorted({x[3] for x in matched})
    }
    disagreements = Counter((h, v) for h, v, _, _, _ in matched if h != v)
    top_disag = [
        {"human": h, "v03_prev": v, "count": cnt}
        for (h, v), cnt in disagreements.most_common(10)
    ]

    summary = {
        "total_matched": len(matched),
        "overall": overall,
        "by_origin": by_origin,
        "top_human_vs_v03_disagreements": top_disag,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# Auditoría de acuerdo humano (`gold_human_reviewed` vs `semantic_v0.3`)",
        "",
        f"> Subconjunto revisado manualmente: **n = {len(matched)}** frases más difíciles/escaladas por `Dempster strict` (cero fuga, cero textos en Git).",
        "",
        "## 1. Acuerdo global y por origen (Cohen's kappa)",
        "",
        "| Subconjunto | n | Humano vs `v0.3` Acc | **Kappa `v0.3`** | Humano vs Mesa Acc | **Kappa Mesa** | Macro-F1 Mesa |",
        "|---|---:|---:|---:|---:|---:|---:|",
        f"| **Total escaladas** | {overall['n']} | {overall['human_vs_v03_acc']*100:.1f}% | **{overall['human_vs_v03_kappa']:.3f}** | {overall['human_vs_board_acc']*100:.1f}% | **{overall['human_vs_board_kappa']:.3f}** | {overall['human_vs_board_macro_f1']:.3f} |",
    ]
    for orig, st in by_origin.items():
        lines.append(
            f"| `{orig}` | {st['n']} | {st['human_vs_v03_acc']*100:.1f}% | **{st['human_vs_v03_kappa']:.3f}** | "
            f"{st['human_vs_board_acc']*100:.1f}% | **{st['human_vs_board_kappa']:.3f}** | {st['human_vs_board_macro_f1']:.3f} |"
        )
    lines.extend(["", "## 2. Principales desacuerdos (`humano` vs etiqueta previa `v0.3`)", "", "| Humano (`gold`) | Previa `v0.3` | Frases |", "|---|---|---:|"])
    for d in top_disag:
        lines.append(f"| `{d['human']}` | `{d['v03_prev']}` | {d['count']} |")
    lines.append("")
    (OUT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
