#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
CLI principal de NCL.
"""

from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

# Añadir src al path para desarrollo sin instalar
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ncl import NCLInput, NCLOutput, __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ncl",
        description="NCL — Núcleo de Comprensión Lingüística",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  ncl analyze "¿Qué hora es?"
  ncl analyze "No me convence, pero si tú crees que sí, adelante" --history '[{"text": "¿Lo hacemos?"}]'
  ncl version
  ncl schema
        """,
    )
    parser.add_argument(
        "-v", "--version", action="version", version=f"NCL {__version__}"
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # analyze
    analyze = subparsers.add_parser("analyze", help="Analizar una utterance")
    analyze.add_argument("text", help="Texto a analizar")
    analyze.add_argument(
        "--history", default="[]", help="Historial de diálogo como JSON array"
    )
    analyze.add_argument("--lang", default="es", help="Idioma (default: es)")
    analyze.add_argument("--budget", type=float, help="Presupuesto inferencia (ms)")
    analyze.add_argument(
        "--model",
        type=Path,
        help="Ruta opcional a modelo TFIDFBaseline (.pkl) para intención",
    )
    analyze.add_argument(
        "--abstain-threshold",
        type=float,
        default=0.7,
        help="Umbral de confianza para abstención (default: 0.7)",
    )
    analyze.add_argument("--json", action="store_true", help="Salida JSON compacta")

    # version
    subparsers.add_parser("version", help="Mostrar versión")

    # schema
    subparsers.add_parser("schema", help="Mostrar esquema JSON de salida")

    return parser


def cmd_analyze(args: argparse.Namespace) -> int:
    try:
        history = json.loads(args.history)
    except json.JSONDecodeError as e:
        print(f"Error en --history: {e}", file=sys.stderr)
        return 1

    inp = NCLInput(
        text=args.text,
        dialogue_history=history,
        language=args.lang,
        inference_budget_ms=args.budget,
    )

    import time

    from ncl.bayesian import should_abstain
    from ncl.core.schema import (
        Decision,
        DialogueUpdate,
        IntentCandidate,
        UncertaintyStatus,
        UtteranceAnalysis,
    )
    from ncl.linguistics import assess_modal_ambiguity, detect_retrospective_correction
    from ncl.models.baseline import TFIDFBaseline, rule_based_analysis

    start = time.perf_counter()
    rules = rule_based_analysis(inp.text)
    components_used = ["rules_es_v0.1"]
    intent_candidates: list[IntentCandidate] = []
    abstain = False
    abstain_reason: str | None = None
    recommended_next_step = "responder"
    needs_clarification = False
    uncertainty_status = UncertaintyStatus.DETECTED
    acts = list(rules["acts"])

    # Corrección retrospectiva y ambigüedad modal dependiente del contexto
    correction = detect_retrospective_correction(inp.text)
    dialogue_update = correction if correction is not None else DialogueUpdate()
    if correction is not None:
        components_used.append("pragmatics_correction_v0.1")

    modal_assessment = assess_modal_ambiguity(inp.text, dialogue_history=inp.dialogue_history)
    if modal_assessment.is_ambiguous:
        components_used.append("pragmatics_modal_v0.1")
        acts = list(modal_assessment.candidate_acts)
        needs_clarification = True
        abstain = True
        abstain_reason = modal_assessment.reason
        recommended_next_step = "pedir_aclaracion"
        uncertainty_status = modal_assessment.uncertainty_status
    elif modal_assessment.applied_preference is not None:
        components_used.append("pragmatics_modal_v0.1")
        acts = [modal_assessment.recommended_act] if modal_assessment.recommended_act else acts
        uncertainty_status = modal_assessment.uncertainty_status

    if args.model is not None:
        if not args.model.exists():
            print(f"Modelo no encontrado: {args.model}", file=sys.stderr)
            return 1
        model = TFIDFBaseline.load(args.model)
        ml_result = model.predict_single(inp.text)
        components_used.append("tfidf_baseline")
        intent_candidates = [
            IntentCandidate(label=alt["label"], confidence=round(float(alt["confidence"]), 4))
            for alt in ml_result["alternatives"]
        ]
        top_conf = float(ml_result["confidence"])
        if should_abstain(top_conf, threshold=args.abstain_threshold):
            abstain = True
            needs_clarification = True
            abstain_reason = (
                f"confianza {top_conf:.3f} inferior al umbral {args.abstain_threshold:.3f}"
            )
            recommended_next_step = "pedir_aclaracion"

    elapsed_ms = (time.perf_counter() - start) * 1000.0
    utterance = UtteranceAnalysis(
        text=inp.text,
        language=inp.language,
        acts=acts,
        intent_candidates=intent_candidates,
        polarity=rules["polarity"],
        modality=rules["modality"],
        conditions=rules["conditions"],
        temporal_constraints=rules.get("temporal", []),
        uncertainty_status=uncertainty_status,
        evidence=rules["evidence"],
    )

    output = NCLOutput(
        utterance=utterance,
        dialogue_update=dialogue_update,
        decision=Decision(
            recommended_next_step=recommended_next_step,
            needs_clarification=needs_clarification,
            abstain=abstain,
            abstain_reason=abstain_reason,
            confidence_threshold_met=not abstain,
        ),
        components_used=components_used,
        processing_time_ms=round(elapsed_ms, 3),
    )

    if args.json:
        print(output.to_json(indent=None))
    else:
        print(output.to_json(indent=2))
    return 0


def cmd_version(_: argparse.Namespace) -> int:
    print(f"NCL {__version__}")
    return 0


def cmd_schema(_: argparse.Namespace) -> int:
    # Esquema JSON Schema simplificado
    schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "NCLOutput",
        "type": "object",
        "properties": {
            "schema_version": {"type": "string"},
            "model_version": {"type": "string"},
            "timestamp": {"type": "string", "format": "date-time"},
            "request_id": {"type": "string"},
            "utterance": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "language": {"type": "string"},
                    "acts": {"type": "array", "items": {"type": "string"}},
                    "intent_candidates": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "label": {"type": "string"},
                                "confidence": {"type": "number"},
                            },
                        },
                    },
                    "polarity": {"type": "string"},
                    "modality": {"type": "array", "items": {"type": "string"}},
                    "entities": {"type": "array"},
                    "references": {"type": "array"},
                },
            },
            "dialogue_update": {"type": "object"},
            "decision": {"type": "object"},
        },
    }
    print(json.dumps(schema, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "analyze":
        return cmd_analyze(args)
    elif args.command == "version":
        return cmd_version(args)
    elif args.command == "schema":
        return cmd_schema(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())