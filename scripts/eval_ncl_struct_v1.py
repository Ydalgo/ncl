#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Benchmark reproducible de comprensión estructurada ``NCL-STRUCT-V1`` (CPU-first).

Evalúa capacidades más allá de la clasificación de intención:
1. Extracción de argumentos/slots (``accion``, ``objeto``, ``destinatario``, ``fecha``).
2. Análisis de negación y alcance (``negates_main_action`` y ``negation_type``).
3. Desambiguación condicional vs temporal (``si``/``aunque`` vs ``cuando``/``mientras``).
4. Detección de ambigüedad modal sin signos de interrogación.
5. Latencia CPU (P50 / P95 / P99) del pipeline estructural completo.

No toca ningún dataset privado ni ``blind``.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from ncl.linguistics.negation import analyze_negation_scope  # noqa: E402
from ncl.linguistics.pragmatics import assess_modal_ambiguity  # noqa: E402
from ncl.linguistics.slot_filler import extract_slots  # noqa: E402
from ncl.models.baseline import detect_condition, detect_temporal  # noqa: E402

OUT_DIR = REPO_ROOT / "experiments" / "NCL_STRUCT_V1"

SLOT_CASES: list[tuple[str, dict[str, str]]] = [
    ("Envía el informe a María mañana", {"accion": "Envía", "objeto": "informe", "destinatario": "María", "fecha": "mañana"}),
    ("Cancela la reserva el viernes", {"accion": "Cancela", "objeto": "reserva", "fecha": "viernes"}),
    ("Prepara el documento para Juan hoy", {"accion": "Prepara", "objeto": "documento", "destinatario": "Juan", "fecha": "hoy"}),
    ("Revisa el contrato antes del lunes", {"accion": "Revisa", "objeto": "contrato", "fecha": "lunes"}),
    ("Manda la factura a Ana el martes", {"accion": "Manda", "objeto": "factura", "destinatario": "Ana", "fecha": "martes"}),
    ("No borres el archivo", {"objeto": "archivo"}),
    ("Abre la carpeta mañana", {"accion": "Abre", "objeto": "carpeta", "fecha": "mañana"}),
    ("Comparte el resumen con Pedro hoy", {"objeto": "resumen", "fecha": "hoy"}),
    ("Guarda la copia el jueves", {"accion": "Guarda", "objeto": "copia", "fecha": "jueves"}),
    ("Escribe el correo a Carlos ahora", {"objeto": "correo", "destinatario": "Carlos", "fecha": "ahora"}),
    ("Llama a Lucía mañana", {"destinatario": "Lucía", "fecha": "mañana"}),
    ("Envía la propuesta el miércoles", {"accion": "Envía", "objeto": "propuesta", "fecha": "miércoles"}),
]

NEGATION_CASES: list[tuple[str, bool, bool]] = [
    # (text, expected_has_neg, expected_negates_main)
    ("No quiero cancelar la reserva", True, True),
    ("No envíes el informe todavía", True, True),
    ("No solo quiero revisarlo, sino enviarlo", True, False),
    ("No tienes que venir hoy", True, False),
    ("No está nada mal el resultado", True, False),
    ("No, mejor el viernes", True, False),
    ("¿No podrías enviarlo mañana?", True, False),
    ("No creo que debas publicarlo", True, True),
    ("Sí, envíalo mañana", False, False),
    ("Abre el informe y revísalo", False, False),
    ("La reunión empieza a las cinco", False, False),
    ("Gracias por avisar", False, False),
]

COND_TEMP_CASES: list[tuple[str, bool, bool]] = [
    # (text, expected_condition, expected_temporal)
    ("Si está firmado, envíalo mañana", True, False),
    ("Aunque no esté listo, muéstramelo", True, False),
    ("A menos que avise, no canceles", True, False),
    ("Cuando termine, avísame", False, True),
    ("Mientras tanto, revisa el borrador", False, True),
    ("En cuanto llegue Juan, empezamos", False, True),
    ("Si llueve cuando salgas, coge paraguas", True, True),
    ("Envía el informe a María", False, False),
    ("No toques eso", False, False),
    ("¿A qué hora abren?", False, False),
]

MODAL_CASES: list[tuple[str, bool]] = [
    # (text, expected_is_ambiguous)
    ("Puedes hacerlo", True),
    ("Podrias revisarlo", True),
    ("Puedes cerrar la puerta", True),
    ("¿Puedes hacerlo?", False),
    ("¿Me pasas el agua?", False),
    ("Cierra la puerta ahora", False),
    ("La reunión es a las cinco", False),
    ("No acepto la propuesta", False),
    ("Podrías enviarme el documento", True),
    ("Por favor, abre el archivo", False),
]


def _prf(tp: int, fp: int, fn: int) -> dict[str, float]:
    p = tp / (tp + fp) if (tp + fp) else 0.0
    r = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * p * r / (p + r) if (p + r) else 0.0
    return {"precision": round(p, 4), "recall": round(r, 4), "f1": round(f1, 4), "tp": tp, "fp": fp, "fn": fn}


def main() -> int:
    # 1. Slots
    s_tp = s_fp = s_fn = s_exact = 0
    slot_fails: list[str] = []
    for text, exp in SLOT_CASES:
        pred_list = extract_slots(text)
        pred = {s.slot_type: s.value for s in pred_list}
        for k, v in exp.items():
            if pred.get(k, "").lower() == v.lower():
                s_tp += 1
            else:
                s_fn += 1
        for k, v in pred.items():
            if exp.get(k, "").lower() != v.lower():
                s_fp += 1
        if all(pred.get(k, "").lower() == v.lower() for k, v in exp.items()) and set(pred) == set(exp):
            s_exact += 1
        else:
            slot_fails.append(f"`{text}` → pred `{pred}` vs exp `{exp}`")
    slot_metrics = _prf(s_tp, s_fp, s_fn)
    slot_metrics["exact_match"] = round(s_exact / len(SLOT_CASES), 4)

    # 2. Negación y alcance
    neg_det_ok = 0
    neg_scope_ok = 0
    neg_fails: list[str] = []
    for text, exp_has, exp_main in NEGATION_CASES:
        spans = analyze_negation_scope(text)
        got_has = len(spans) > 0
        got_main = any(sp.negates_main_action for sp in spans)
        if got_has == exp_has:
            neg_det_ok += 1
        if got_main == exp_main:
            neg_scope_ok += 1
        else:
            types = [sp.negation_type.value for sp in spans]
            neg_fails.append(f"`{text}` → main={got_main} ({types}) vs exp={exp_main}")

    # 3. Condicional vs temporal
    cond_tp = cond_fp = cond_fn = 0
    temp_tp = temp_fp = temp_fn = 0
    ct_fails: list[str] = []
    for text, exp_c, exp_t in COND_TEMP_CASES:
        got_c = bool(detect_condition(text)[0])
        got_t = bool(detect_temporal(text)[0])
        if got_c and exp_c:
            cond_tp += 1
        elif got_c and not exp_c:
            cond_fp += 1
        elif not got_c and exp_c:
            cond_fn += 1
        if got_t and exp_t:
            temp_tp += 1
        elif got_t and not exp_t:
            temp_fp += 1
        elif not got_t and exp_t:
            temp_fn += 1
        if got_c != exp_c or got_t != exp_t:
            ct_fails.append(f"`{text}` → cond={got_c} (exp {exp_c}), temp={got_t} (exp {exp_t})")

    # 4. Ambigüedad modal sin signos
    mod_ok = 0
    mod_fails: list[str] = []
    for text, exp_amb in MODAL_CASES:
        got_amb = bool(assess_modal_ambiguity(text).is_ambiguous)
        if got_amb == exp_amb:
            mod_ok += 1
        else:
            mod_fails.append(f"`{text}` → amb={got_amb} vs exp={exp_amb}")

    # 5. Latencia CPU del pipeline estructural completo
    all_texts = [t for t, _ in SLOT_CASES] + [t for t, _, _ in NEGATION_CASES] + [t for t, _, _ in COND_TEMP_CASES] + [t for t, _ in MODAL_CASES]
    # Warm-up
    for t in all_texts[:5]:
        extract_slots(t)
        analyze_negation_scope(t)
        detect_condition(t)
        detect_temporal(t)
        assess_modal_ambiguity(t)
    times_ms: list[float] = []
    for _ in range(5):
        for t in all_texts:
            t0 = time.perf_counter()
            extract_slots(t)
            analyze_negation_scope(t)
            detect_condition(t)
            detect_temporal(t)
            assess_modal_ambiguity(t)
            times_ms.append((time.perf_counter() - t0) * 1000.0)
    arr = np.asarray(times_ms, dtype=np.float64)
    latency = {
        "p50_ms": round(float(np.percentile(arr, 50)), 4),
        "p95_ms": round(float(np.percentile(arr, 95)), 4),
        "p99_ms": round(float(np.percentile(arr, 99)), 4),
        "runs": len(times_ms),
    }

    summary: dict[str, Any] = {
        "benchmark": "NCL-STRUCT-V1",
        "slots": slot_metrics,
        "negation": {
            "detection_acc": round(neg_det_ok / len(NEGATION_CASES), 4),
            "scope_main_action_acc": round(neg_scope_ok / len(NEGATION_CASES), 4),
            "cases": len(NEGATION_CASES),
        },
        "condition": _prf(cond_tp, cond_fp, cond_fn),
        "temporal": _prf(temp_tp, temp_fp, temp_fn),
        "modal_ambiguity": {
            "acc": round(mod_ok / len(MODAL_CASES), 4),
            "cases": len(MODAL_CASES),
        },
        "latency": latency,
    }

    lines = [
        "# Benchmark de comprensión estructurada `NCL-STRUCT-V1`",
        "",
        f"> **Latencia CPU del pipeline estructural completo:** P50 **{latency['p50_ms']:.3f} ms** · P95 **{latency['p95_ms']:.3f} ms** · P99 **{latency['p99_ms']:.3f} ms** ({latency['runs']} pasadas).",
        "",
        "## Resumen de métricas",
        "",
        "| Capacidad | Precision | Recall | F1 / Acc | Casos |",
        "|---|---:|---:|---:|---:|",
        f"| **Slots** (`accion`/`objeto`/`destinatario`/`fecha`) | {slot_metrics['precision']:.4f} | {slot_metrics['recall']:.4f} | **{slot_metrics['f1']:.4f}** F1 (EM {slot_metrics['exact_match']:.2%}) | {len(SLOT_CASES)} |",
        f"| **Negación (detección)** | — | — | **{summary['negation']['detection_acc']:.2%}** Acc | {len(NEGATION_CASES)} |",
        f"| **Negación (alcance acción principal)** | — | — | **{summary['negation']['scope_main_action_acc']:.2%}** Acc | {len(NEGATION_CASES)} |",
        f"| **Condición (`si`/`aunque`/`a menos que`)** | {summary['condition']['precision']:.4f} | {summary['condition']['recall']:.4f} | **{summary['condition']['f1']:.4f}** F1 | {len(COND_TEMP_CASES)} |",
        f"| **Temporal (`cuando`/`mientras`/`en cuanto`)** | {summary['temporal']['precision']:.4f} | {summary['temporal']['recall']:.4f} | **{summary['temporal']['f1']:.4f}** F1 | {len(COND_TEMP_CASES)} |",
        f"| **Ambigüedad modal sin signos** | — | — | **{summary['modal_ambiguity']['acc']:.2%}** Acc | {len(MODAL_CASES)} |",
        "",
        "## Fallos concretos detectados (para priorizar mejoras)",
        "",
    ]
    lines.append("### Slots")
    lines.extend([f"- {x}" for x in slot_fails] or ["- Ninguno."])
    lines.append("\n### Negación (alcance)")
    lines.extend([f"- {x}" for x in neg_fails] or ["- Ninguno."])
    lines.append("\n### Condicional vs Temporal")
    lines.extend([f"- {x}" for x in ct_fails] or ["- Ninguno."])
    lines.append("\n### Ambigüedad modal")
    lines.extend([f"- {x}" for x in mod_fails] or ["- Ninguno."])
    lines.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
