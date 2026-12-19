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

    # TODO: Pipeline real - por ahora salida vacía de ejemplo
    from ncl.core.schema import UtteranceAnalysis, DialogueUpdate, Decision
    from ncl.core.schema import CommunicativeAct, Polarity

    utterance = UtteranceAnalysis(
        text=args.text,
        language=args.lang,
        acts=[CommunicativeAct.QUESTION] if "?" in args.text else [CommunicativeAct.INFORM],
        polarity=Polarity.UNKNOWN,
    )

    output = NCLOutput(
        utterance=utterance,
        dialogue_update=DialogueUpdate(),
        decision=Decision(recommended_next_step="responder"),
        components_used=["stub"],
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