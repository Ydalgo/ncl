#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Minería reproducible de frases reales en español desde Tatoeba ES (CC BY 2.0 FR).

Lee en streaming ``data/raw/Tatoeba_ES/spa_sentences.tsv.bz2`` (memoria constante)
y selecciona una muestra equilibrada por fenómeno lingüístico para alimentar
la construcción de ``semantic_v0.3`` fuera de plantillas sintéticas.

Los textos minados se guardan en ``data/processed/tatoeba_mined_v0.1/`` (fuera de
Git por ``.gitignore``); el resumen agregado de conteos y licencia se escribe en
``experiments/E002_negation_modality/tatoeba_summary.json``.
"""

from __future__ import annotations

import argparse
import bz2
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from ncl.linguistics import analyze_negation_scope, assess_modal_ambiguity  # noqa: E402
from ncl.models.baseline import (  # noqa: E402
    detect_condition,
    detect_imperative,
    detect_question,
    detect_temporal,
)

DEFAULT_INPUT = REPO_ROOT / "data" / "raw" / "Tatoeba_ES" / "spa_sentences.tsv.bz2"
DEFAULT_OUT_DIR = REPO_ROOT / "data" / "processed" / "tatoeba_mined_v0.1"
DEFAULT_SUMMARY = REPO_ROOT / "experiments" / "E002_negation_modality" / "tatoeba_summary.json"
MIN_LEN = 8
MAX_LEN = 120
_SPACES_RE = re.compile(r"\s+")


def classify_sentence(text: str) -> dict[str, Any]:
    """Clasifica fenómenos lingüísticos presentes en una frase real."""
    neg_spans = analyze_negation_scope(text)
    modal = assess_modal_ambiguity(text)
    has_cond, _, cond_clauses = detect_condition(text)
    has_temp, _, temp_markers = detect_temporal(text)
    is_q, _ = detect_question(text)
    is_imp, _ = detect_imperative(text)

    phenomena: list[str] = []
    if neg_spans:
        phenomena.append("negation")
        first_neg_type = neg_spans[0].negation_type.value
        if first_neg_type != "direct":
            phenomena.append(f"negation:{first_neg_type}")
    if modal.is_ambiguous:
        phenomena.append("modal_ambiguous")
    if has_cond:
        phenomena.append("condition_concessive")
    if has_temp:
        phenomena.append("temporal")
    if is_q:
        phenomena.append("question")
    if is_imp:
        phenomena.append("imperative")

    return {
        "phenomena": phenomena,
        "negation_types": sorted({s.negation_type.value for s in neg_spans}),
        "conditions": cond_clauses[:3],
        "temporal": temp_markers[:3],
        "modal_ambiguous": modal.is_ambiguous,
    }


def _open_tsv(path: Path):
    if path.suffix == ".bz2":
        return bz2.open(path, "rt", encoding="utf-8", errors="replace")
    return path.open("rt", encoding="utf-8", errors="replace")


def mine_tatoeba(
    input_path: Path,
    per_phenomenon_limit: int = 100,
    max_scan_lines: int = 150000,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Extrae candidatos balanceados por fenómeno desde Tatoeba ES."""
    if not input_path.exists():
        raise FileNotFoundError(f"No se encontró Tatoeba ES en: {input_path}")

    seen_norm: set[str] = set()
    buckets: Counter[str] = Counter()
    neg_type_counts: Counter[str] = Counter()
    candidates: list[dict[str, Any]] = []
    scanned = 0
    skipped_length = 0

    with _open_tsv(input_path) as fh:
        for line in fh:
            if scanned >= max_scan_lines:
                break
            scanned += 1
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            sent_id, lang, raw_text = parts[0], parts[1], parts[2]
            if lang != "spa":
                continue
            text = _SPACES_RE.sub(" ", raw_text.strip())
            if not (MIN_LEN <= len(text) <= MAX_LEN):
                skipped_length += 1
                continue

            norm = text.lower()
            if norm in seen_norm:
                continue

            info = classify_sentence(text)
            if not info["phenomena"]:
                continue

            # Guardar si algún fenómeno de la frase aún tiene cupo
            selected_by = [p for p in info["phenomena"] if buckets[p] < per_phenomenon_limit]
            if not selected_by:
                continue

            seen_norm.add(norm)
            for p in selected_by:
                buckets[p] += 1
            for nt in info["negation_types"]:
                neg_type_counts[nt] += 1

            candidates.append(
                {
                    "id": f"tatoeba_{sent_id}",
                    "text": text,
                    "language": "es",
                    "source": "corpus:tatoeba_es",
                    "license": "CC-BY-2.0-FR",
                    "phenomena": info["phenomena"],
                    "negation_types": info["negation_types"],
                    "conditions": info["conditions"],
                    "temporal": info["temporal"],
                    "modal_ambiguous": info["modal_ambiguous"],
                    "needs_human_review": True,
                }
            )

    payload_bytes = "\n".join(
        json.dumps(row, ensure_ascii=False) for row in candidates
    ).encode("utf-8")
    summary: dict[str, Any] = {
        "source": "Tatoeba_ES (spa_sentences.tsv.bz2)",
        "license": "CC-BY-2.0-FR",
        "scanned_lines": scanned,
        "skipped_length": skipped_length,
        "mined_count": len(candidates),
        "per_phenomenon_limit": per_phenomenon_limit,
        "bucket_counts": dict(sorted(buckets.items())),
        "negation_type_counts": dict(sorted(neg_type_counts.items())),
        "candidates_sha256": hashlib.sha256(payload_bytes).hexdigest(),
    }
    return candidates, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--summary-out", type=Path, default=DEFAULT_SUMMARY)
    parser.add_argument("--limit-per-phenomenon", type=int, default=100)
    parser.add_argument("--max-scan-lines", type=int, default=150000)
    args = parser.parse_args(argv)

    candidates, summary = mine_tatoeba(
        input_path=args.input,
        per_phenomenon_limit=args.limit_per_phenomenon,
        max_scan_lines=args.max_scan_lines,
    )

    args.out_dir.mkdir(parents=True, exist_ok=True)
    candidates_path = args.out_dir / "candidates.jsonl"
    with candidates_path.open("w", encoding="utf-8", newline="\n") as fh:
        for row in candidates:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    args.summary_out.parent.mkdir(parents=True, exist_ok=True)
    args.summary_out.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(
        f"mined={summary['mined_count']} scanned={summary['scanned_lines']} "
        f"buckets={len(summary['bucket_counts'])} sha256={summary['candidates_sha256'][:16]}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
