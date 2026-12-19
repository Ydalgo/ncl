#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
E002 (piloto): Alcance de negación, temporalidad vs. condición e IC bootstrap.

Compara el detector booleano simple (regex) frente al analizador de alcance
``ncl.linguistics.analyze_negation_scope`` sobre una batería curada de casos
contrastivos en español y reporta intervalos de confianza bootstrap (95%).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from ncl.linguistics import NegationType, analyze_negation_scope  # noqa: E402
from ncl.models.baseline import detect_negation, rule_based_analysis  # noqa: E402

OUTPUT_DIR = REPO_ROOT / "experiments" / "E002_negation_modality"

ADVERSARIAL_CASES: list[dict[str, Any]] = [
    {"text": "No quiero hacerlo", "negates_main": True, "type": "direct"},
    {"text": "No creo que debas hacerlo", "negates_main": True, "type": "propositional_raising"},
    {"text": "No solo quiero hacerlo", "negates_main": False, "type": "additive_only"},
    {"text": "No sólo es rápido, también barato", "negates_main": False, "type": "additive_only"},
    {"text": "No está mal", "negates_main": False, "type": "litotes"},
    {"text": "No es malo", "negates_main": False, "type": "litotes"},
    {"text": "No tienes que hacerlo", "negates_main": False, "type": "deontic_non_obligation"},
    {"text": "No es obligatorio venir", "negates_main": False, "type": "deontic_non_obligation"},
    {"text": "¿No podrías hacerlo?", "negates_main": False, "type": "interrogative_polite"},
    {"text": "¿No sabes qué hora es?", "negates_main": False, "type": "interrogative_polite"},
    {"text": "No me convence, pero adelante", "negates_main": True, "type": "contrastive"},
    {"text": "Mejor no", "negates_main": True, "type": "implicit"},
    {"text": "No lo hagas mañana", "negates_main": True, "type": "direct"},
    {"text": "Sí, quiero hacerlo", "negates_main": False, "type": "none"},
    {"text": "Puedes hacerlo", "negates_main": False, "type": "none"},
    {"text": "Cuando termine, avísame", "negates_main": False, "type": "none"},
]

TEMPORAL_VS_CONDITIONAL_CASES: list[dict[str, Any]] = [
    {"text": "Cuando termine, avísame", "is_condition": False, "is_temporal": True},
    {"text": "Mientras tanto espera aquí", "is_condition": False, "is_temporal": True},
    {"text": "Hazlo si está aprobado", "is_condition": True, "is_temporal": False},
    {"text": "Hazlo aunque no esté aprobado", "is_condition": True, "is_temporal": False},
    {"text": "Sí, quiero hacerlo", "is_condition": False, "is_temporal": False},
    {"text": "Si no está firmado, no lo envíes mañana", "is_condition": True, "is_temporal": True},
]


def bootstrap_ci(
    hits: list[int],
    n_resamples: int = 1000,
    seed: int = 42,
) -> tuple[float, float]:
    """Intervalo de confianza bootstrap al 95% para una exactitud binaria."""
    if not hits:
        return (0.0, 0.0)
    rng = np.random.default_rng(seed)
    arr = np.asarray(hits, dtype=float)
    n = len(arr)
    samples = rng.choice(arr, size=(n_resamples, n), replace=True).mean(axis=1)
    low, high = np.percentile(samples, [2.5, 97.5])
    return (round(float(low), 4), round(float(high), 4))


def evaluate() -> dict[str, Any]:
    regex_hits: list[int] = []
    scope_hits: list[int] = []
    type_hits: list[int] = []
    details: list[dict[str, Any]] = []

    for case in ADVERSARIAL_CASES:
        text = case["text"]
        gold_neg = bool(case["negates_main"])
        gold_type = case["type"]

        # Baseline regex: asume que cualquier marcador 'no' niega la acción principal
        has_neg, _ = detect_negation(text)
        regex_pred = bool(has_neg)
        regex_hits.append(int(regex_pred == gold_neg))

        # Analizador de alcance v0.1
        spans = analyze_negation_scope(text)
        scope_pred = any(s.negates_main_action for s in spans)
        pred_type = spans[0].negation_type.value if spans else "none"
        scope_hits.append(int(scope_pred == gold_neg))
        type_hits.append(int(pred_type == gold_type))

        details.append(
            {
                "text": text,
                "gold_negates_main": gold_neg,
                "regex_pred": regex_pred,
                "scope_pred": scope_pred,
                "gold_type": gold_type,
                "pred_type": pred_type,
            }
        )

    temp_cond_hits: list[int] = []
    for case in TEMPORAL_VS_CONDITIONAL_CASES:
        res = rule_based_analysis(case["text"])
        ok = (res["has_condition"] == case["is_condition"]) and (
            res["has_temporal"] == case["is_temporal"]
        )
        temp_cond_hits.append(int(ok))

    summary: dict[str, Any] = {
        "experiment": "E002_negation_modality",
        "n_adversarial_negation": len(ADVERSARIAL_CASES),
        "n_temporal_vs_conditional": len(TEMPORAL_VS_CONDITIONAL_CASES),
        "regex_negates_main_accuracy": round(float(np.mean(regex_hits)), 4),
        "regex_ci_95": list(bootstrap_ci(regex_hits)),
        "scope_negates_main_accuracy": round(float(np.mean(scope_hits)), 4),
        "scope_ci_95": list(bootstrap_ci(scope_hits)),
        "scope_type_accuracy": round(float(np.mean(type_hits)), 4),
        "scope_type_ci_95": list(bootstrap_ci(type_hits)),
        "temporal_vs_conditional_accuracy": round(float(np.mean(temp_cond_hits)), 4),
        "temporal_vs_conditional_ci_95": list(bootstrap_ci(temp_cond_hits)),
        "details": details,
        "supported_types": [t.value for t in NegationType],
    }
    return summary


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# E002 (piloto) — Alcance de negación y distinción temporal vs. condicional",
        "",
        "> Generado automáticamente por `scripts/eval_e002_negation.py`.",
        "",
        "## Resumen cuantitativo (con IC 95% bootstrap, 1.000 remuestreos)",
        "",
        "| Enfoque / tarea | n | Accuracy | IC 95% |",
        "|-----------------|---|----------|--------|",
        (
            f"| Regex booleano (`negates_main`) | {summary['n_adversarial_negation']} | "
            f"{summary['regex_negates_main_accuracy']:.4f} | {summary['regex_ci_95']} |"
        ),
        (
            f"| Alcance NCL Micro (`negates_main`) | {summary['n_adversarial_negation']} | "
            f"{summary['scope_negates_main_accuracy']:.4f} | {summary['scope_ci_95']} |"
        ),
        (
            f"| Alcance NCL Micro (tipo de negación) | {summary['n_adversarial_negation']} | "
            f"{summary['scope_type_accuracy']:.4f} | {summary['scope_type_ci_95']} |"
        ),
        (
            f"| Temporal vs. condicional | {summary['n_temporal_vs_conditional']} | "
            f"{summary['temporal_vs_conditional_accuracy']:.4f} | "
            f"{summary['temporal_vs_conditional_ci_95']} |"
        ),
        "",
        "## Nota metodológica",
        "",
        "- Batería diagnóstica pequeña: sirve para validar la corrección estructural "
        "(P002) antes de expandir con AnCora/GSD UD y anotación humana independiente.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = evaluate()
    (OUTPUT_DIR / "results_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    (OUTPUT_DIR / "README.md").write_text(
        render_markdown(summary),
        encoding="utf-8",
        newline="\n",
    )
    print(
        f"regex={summary['regex_negates_main_accuracy']:.4f} "
        f"scope={summary['scope_negates_main_accuracy']:.4f} "
        f"type={summary['scope_type_accuracy']:.4f} "
        f"temp_vs_cond={summary['temporal_vs_conditional_accuracy']:.4f}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
