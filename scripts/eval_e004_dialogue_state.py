#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
E004 (piloto): Benchmark multiturno reproducible de estado conversacional.

Evalúa ``SymbolicDialogueStateManager`` sobre escenarios de varios turnos:
- sustitución y reversión de entidades sin perder slots previos;
- preservación de restricciones (precio máximo);
- corrección retrospectiva de ambigüedad modal («puedes hacerlo»);
- latencia CPU por turno (P50/P95/P99).
"""

from __future__ import annotations

import json
import statistics
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from ncl.core import CommunicativeAct, UtteranceAnalysis  # noqa: E402
from ncl.dialogue import SymbolicDialogueStateManager  # noqa: E402
from ncl.linguistics import (  # noqa: E402
    PREF_AMBIGUOUS_MODAL_AS_CAPABILITY,
    assess_modal_ambiguity,
)

E004_OUTPUT_DIR = REPO_ROOT / "experiments" / "E004_dialogue_state"

SCENARIOS: list[dict[str, Any]] = [
    {
        "id": "booking_replace_and_revert",
        "turns": [
            "Busca un hotel en Madrid para el viernes.",
            "Mejor un apartamento.",
            "Pero que no cueste más de 100 euros.",
            "No, mantén el hotel.",
        ],
        "expected_action": "search",
        "expected_slots": {"entity": "hotel", "location": "Madrid", "date": "viernes"},
        "expected_constraints": {"max_price": "100 EUR"},
        "expected_min_superseded": 2,
    },
    {
        "id": "reserve_change_date_and_city",
        "turns": [
            "Reserva un hostal en Sevilla para el lunes.",
            "Mejor un hotel en Valencia.",
            "Para el martes.",
        ],
        "expected_action": "reserve",
        "expected_slots": {"entity": "hotel", "location": "Valencia", "date": "martes"},
        "expected_constraints": {},
        "expected_min_superseded": 3,
    },
    {
        "id": "flight_price_constraint",
        "turns": [
            "Busca un vuelo en Barcelona para mañana.",
            "Que no pase de 80 euros.",
        ],
        "expected_action": "search",
        "expected_slots": {"entity": "vuelo", "location": "Barcelona", "date": "mañana"},
        "expected_constraints": {"max_price": "80 EUR"},
        "expected_min_superseded": 0,
    },
    {
        "id": "modal_correction_persistence",
        "turns": [
            "puedes hacerlo",
            "No quería que lo hicieras, solo preguntaba si podías",
            "puedes hacerlo",
        ],
        "expected_preference": PREF_AMBIGUOUS_MODAL_AS_CAPABILITY,
        "expected_final_modal_act": CommunicativeAct.QUESTION.value,
    },
]


def run_benchmark(repeats: int = 50) -> dict[str, Any]:
    scenario_results: list[dict[str, Any]] = []
    turn_latencies_ms: list[float] = []
    passed = 0

    for scenario in SCENARIOS:
        manager = SymbolicDialogueStateManager()
        superseded_count = 0
        for turn_text in scenario["turns"]:
            start = time.perf_counter()
            upd = manager.update(UtteranceAnalysis(text=turn_text))
            turn_latencies_ms.append((time.perf_counter() - start) * 1000.0)
            if upd.supersedes:
                superseded_count += len(upd.supersedes)

        checks: dict[str, bool] = {}
        if "expected_action" in scenario:
            checks["action"] = manager.state.active_action == scenario["expected_action"]
        if "expected_slots" in scenario:
            checks["slots"] = manager.state.active_slots == scenario["expected_slots"]
        if "expected_constraints" in scenario:
            checks["constraints"] = manager.state.constraints == scenario["expected_constraints"]
        if "expected_min_superseded" in scenario:
            checks["superseded"] = superseded_count >= int(scenario["expected_min_superseded"])
        if "expected_preference" in scenario:
            checks["preference"] = scenario["expected_preference"] in manager.state.preferences
        if "expected_final_modal_act" in scenario:
            assessment = assess_modal_ambiguity(
                scenario["turns"][-1],
                preferences=manager.state.preferences,
            )
            checks["final_modal_act"] = (
                assessment.recommended_act is not None
                and assessment.recommended_act.value == scenario["expected_final_modal_act"]
            )

        ok = all(checks.values())
        if ok:
            passed += 1
        scenario_results.append(
            {
                "id": scenario["id"],
                "passed": ok,
                "checks": checks,
                "snapshot": manager.state.snapshot(),
                "superseded_events": superseded_count,
            }
        )

    # Calentar y medir latencia estable por turno
    lat_samples: list[float] = []
    sample_turns = SCENARIOS[0]["turns"]
    for _ in range(repeats):
        manager = SymbolicDialogueStateManager()
        for text in sample_turns:
            start = time.perf_counter()
            manager.update(UtteranceAnalysis(text=text))
            lat_samples.append((time.perf_counter() - start) * 1000.0)

    arr = np.asarray(lat_samples, dtype=float)
    return {
        "experiment": "E004_dialogue_state",
        "scenarios_total": len(SCENARIOS),
        "scenarios_passed": passed,
        "scenario_pass_rate": round(passed / len(SCENARIOS), 4),
        "turn_latency_ms": {
            "mean": round(statistics.mean(lat_samples), 4),
            "p50": round(float(np.percentile(arr, 50)), 4),
            "p95": round(float(np.percentile(arr, 95)), 4),
            "p99": round(float(np.percentile(arr, 99)), 4),
        },
        "scenarios": scenario_results,
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lat = summary["turn_latency_ms"]
    lines = [
        "# E004 (piloto) — Estado conversacional simbólico multiturno",
        "",
        "> Generado automáticamente por `scripts/eval_e004_dialogue_state.py`.",
        "",
        "## Resumen",
        "",
        f"- Escenarios superados: **{summary['scenarios_passed']}/{summary['scenarios_total']}** "
        f"({summary['scenario_pass_rate']:.2%})",
        f"- Latencia por turno (CPU): P50={lat['p50']:.4f} ms | "
        f"P95={lat['p95']:.4f} ms | P99={lat['p99']:.4f} ms",
        "",
        "## Detalle por escenario",
        "",
        "| Escenario | Resultado | Eventos superseded | Checks |",
        "|-----------|-----------|--------------------|--------|",
    ]
    for item in summary["scenarios"]:
        status = "OK" if item["passed"] else "FAIL"
        checks_str = ", ".join(f"{k}={'OK' if v else 'FAIL'}" for k, v in item["checks"].items())
        lines.append(
            f"| `{item['id']}` | {status} | {item['superseded_events']} | {checks_str} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    E004_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = run_benchmark()
    (E004_OUTPUT_DIR / "results_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    (E004_OUTPUT_DIR / "README.md").write_text(
        render_markdown(summary),
        encoding="utf-8",
        newline="\n",
    )
    lat = summary["turn_latency_ms"]
    print(
        f"E004 passed={summary['scenarios_passed']}/{summary['scenarios_total']} "
        f"P50={lat['p50']:.4f}ms P99={lat['p99']:.4f}ms"
    )
    return 0 if summary["scenarios_passed"] == summary["scenarios_total"] else 1


if __name__ == "__main__":
    sys.exit(main())
