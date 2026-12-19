#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
E003 (piloto): Extracción sintáctica UD (ámbito de negación y acciones).

Lee en streaming ``es_ancora-ud-dev.conllu`` (AnCora UD Spanish, CC BY 4.0)
desde ``data/raw/`` y guarda únicamente métricas agregadas + SHA-256 (sin
textos de corpus) en ``experiments/E003_ud_syntax/``.
"""

from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

E003_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(E003_REPO_ROOT / "src"))

from ncl.evaluation import sha256_file  # noqa: E402
from ncl.linguistics import (  # noqa: E402
    extract_action_frames_ud,
    extract_negation_scopes_ud,
    parse_conllu_sentences,
)

DEFAULT_CONLLU = (
    E003_REPO_ROOT
    / "data"
    / "raw"
    / "AnCora_UD_Spanish"
    / "UD_Spanish-AnCora-master"
    / "es_ancora-ud-dev.conllu"
)
E003_OUTPUT_DIR = E003_REPO_ROOT / "experiments" / "E003_ud_syntax"


def run_pilot(conllu_path: Path = DEFAULT_CONLLU, max_sentences: int = 500) -> dict[str, Any]:
    start = time.perf_counter()
    sentences = 0
    tokens = 0
    neg_sentences = 0
    neg_scopes = 0
    neg_triggers: Counter[str] = Counter()
    actions_total = 0
    actions_with_actor = 0
    actions_with_obj = 0
    actions_with_iobj = 0
    actions_negated = 0

    for result in parse_conllu_sentences(conllu_path, max_sentences=max_sentences):
        sentences += 1
        tokens += len(result.tokens)
        scopes = extract_negation_scopes_ud(result)
        if scopes:
            neg_sentences += 1
            neg_scopes += len(scopes)
            for s in scopes:
                neg_triggers[s.trigger_lemma] += 1
        actions = extract_action_frames_ud(result)
        actions_total += len(actions)
        for act in actions:
            if act.actor:
                actions_with_actor += 1
            if act.object:
                actions_with_obj += 1
            if act.recipient:
                actions_with_iobj += 1
            if act.status.value == "rejected":
                actions_negated += 1

    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return {
        "experiment": "E003_ud_syntax",
        "source": "AnCora_UD_Spanish (es_ancora-ud-dev.conllu)",
        "license": "CC-BY-4.0",
        "source_sha256": sha256_file(conllu_path),
        "sentences_processed": sentences,
        "tokens_processed": tokens,
        "elapsed_ms": round(elapsed_ms, 2),
        "sentences_per_sec": round(sentences / (elapsed_ms / 1000.0), 1) if elapsed_ms > 0 else 0.0,
        "negation": {
            "sentences_with_negation": neg_sentences,
            "total_scopes": neg_scopes,
            "trigger_counts": dict(sorted(neg_triggers.items())),
        },
        "actions": {
            "total_frames": actions_total,
            "with_actor_nsubj": actions_with_actor,
            "with_object_obj": actions_with_obj,
            "with_recipient_iobj": actions_with_iobj,
            "negated_frames": actions_negated,
        },
    }


def render_markdown(summary: dict[str, Any]) -> str:
    neg = summary["negation"]
    act = summary["actions"]
    return "\n".join(
        [
            "# E003 (piloto) — Extracción sintáctica UD (AnCora ES)",
            "",
            "> Generado automáticamente por `scripts/eval_e003_ud_syntax.py` (solo agregados, sin textos).",
            "",
            f"- Fuente: `{summary['source']}` (`{summary['license']}`)",
            f"- SHA-256: `{summary['source_sha256'][:16]}...`",
            f"- Oraciones: **{summary['sentences_processed']}** | Tokens: **{summary['tokens_processed']}**",
            f"- Tiempo total: **{summary['elapsed_ms']:.1f} ms** (**{summary['sentences_per_sec']:.1f} orac/s**)",
            "",
            "## Resultados agregados",
            "",
            "| Métrica | Valor |",
            "|---------|-------|",
            f"| Oraciones con negación UD | {neg['sentences_with_negation']} |",
            f"| Ámbitos sintácticos extraídos | {neg['total_scopes']} |",
            f"| Marcos de acción (`SemanticAction`) | {act['total_frames']} |",
            f"| Acciones con actor (`nsubj`) | {act['with_actor_nsubj']} |",
            f"| Acciones con objeto (`obj`) | {act['with_object_obj']} |",
            f"| Acciones con destinatario (`iobj`) | {act['with_recipient_iobj']} |",
            f"| Acciones negadas (subárbol) | {act['negated_frames']} |",
            "",
        ]
    )


def main() -> int:
    if not DEFAULT_CONLLU.exists():
        print(f"[E003] omitido: no existe {DEFAULT_CONLLU}")
        return 0
    summary = run_pilot()
    E003_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (E003_OUTPUT_DIR / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    (E003_OUTPUT_DIR / "README.md").write_text(
        render_markdown(summary), encoding="utf-8", newline="\n"
    )
    print(
        f"E003 sentences={summary['sentences_processed']} "
        f"neg_scopes={summary['negation']['total_scopes']} "
        f"actions={summary['actions']['total_frames']} "
        f"elapsed={summary['elapsed_ms']:.1f}ms"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
