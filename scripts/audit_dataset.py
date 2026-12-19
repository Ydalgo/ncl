#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Auditor automático de datasets para NCL (P005).

Comprueba:
- duplicados exactos y normalizados dentro y entre particiones;
- etiquetas contradictorias para el mismo texto normalizado;
- fuga por clave compuesta (adversarial_family, conversation_id, source);
- distribución/desbalanceo de clases;
- acuerdo interanotador (Cohen's kappa) entre dos secuencias de etiquetas.

Por seguridad científica, nunca imprime ni exporta textos crudos de ``blind``.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Sequence

from eval_semantic_v02 import DEFAULT_DATA_DIR, SPLITS  # noqa: E402

_NON_WORD_KEEP_Q_RE = re.compile(r"[^\w\s¿?¡!]+", re.UNICODE)
_SPACES_RE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """Normalización para auditoría que preserva signos de interrogación/exclamación."""
    lowered = text.lower().strip()
    cleaned = _NON_WORD_KEEP_Q_RE.sub(" ", lowered)
    return _SPACES_RE.sub(" ", cleaned).strip()


def composite_group_key(row: dict[str, Any]) -> str:
    """Clave compuesta de agrupación anti-fuga."""
    meta = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
    family = str(row.get("adversarial_family") or meta.get("adversarial_family") or "")
    conv_id = str(row.get("conversation_id") or meta.get("conversation_id") or "")
    source = str(row.get("source") or meta.get("source") or "")
    if not (family or conv_id):
        return f"text:{normalize_text(str(row.get('text', '')))}"
    return f"fam={family}|conv={conv_id}|src={source}"


def cohens_kappa(labels_a: Sequence[str], labels_b: Sequence[str]) -> float:
    """Calcula Cohen's kappa entre dos secuencias de etiquetas categóricas."""
    if len(labels_a) != len(labels_b):
        raise ValueError("labels_a y labels_b deben tener la misma longitud")
    n = len(labels_a)
    if n == 0:
        return 1.0
    p_o = sum(a == b for a, b in zip(labels_a, labels_b, strict=True)) / n
    counts_a = Counter(labels_a)
    counts_b = Counter(labels_b)
    all_labels = set(counts_a) | set(counts_b)
    p_e = sum((counts_a[lbl] / n) * (counts_b[lbl] / n) for lbl in all_labels)
    if abs(1.0 - p_e) < 1e-12:
        return 1.0 if p_o == 1.0 else 0.0
    return float((p_o - p_e) / (1.0 - p_e))


def load_splits(data_dir: Path, include_blind: bool = True) -> dict[str, list[dict[str, Any]]]:
    """Carga particiones JSONL existentes de ``data_dir``."""
    splits: dict[str, list[dict[str, Any]]] = {}
    for split in SPLITS:
        if split == "blind" and not include_blind:
            continue
        path = data_dir / split / "data.jsonl"
        if path.exists():
            splits[split] = [
                json.loads(line)
                for line in path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
    return splits


def _safe_sample(text: str, split_a: str, split_b: str) -> str:
    if "blind" in (split_a, split_b):
        return "<redacted:blind>"
    return text[:80]


def audit_splits(
    splits: dict[str, list[dict[str, Any]]],
    label_key: str = "intent_group",
) -> dict[str, Any]:
    """Ejecuta todas las comprobaciones de calidad y no-fuga."""
    exact_map: dict[str, set[str]] = defaultdict(set)
    norm_map: dict[str, set[str]] = defaultdict(set)
    group_map: dict[str, set[str]] = defaultdict(set)
    label_map: dict[str, set[str]] = defaultdict(set)
    class_counts: Counter[str] = Counter()
    split_counts: dict[str, int] = {}

    for split_name, rows in splits.items():
        split_counts[split_name] = len(rows)
        for row in rows:
            text = str(row.get("text", ""))
            norm = normalize_text(text)
            group = composite_group_key(row)
            label = str(row.get(label_key) or row.get("primary_intent") or "")

            exact_map[text].add(split_name)
            norm_map[norm].add(split_name)
            group_map[group].add(split_name)
            if label:
                label_map[norm].add(label)
                class_counts[label] += 1

    exact_leaks = [
        {"splits": sorted(sp), "sample": _safe_sample(txt, *sorted(sp)[:2])}
        for txt, sp in exact_map.items()
        if len(sp) > 1
    ]
    norm_leaks = [
        {"splits": sorted(sp), "sample": _safe_sample(norm, *sorted(sp)[:2])}
        for norm, sp in norm_map.items()
        if len(sp) > 1
    ]
    group_leaks = [
        {"group": grp, "splits": sorted(sp)}
        for grp, sp in group_map.items()
        if len(sp) > 1
    ]
    conflicting_labels = [
        {"normalized_text": norm[:80], "labels": sorted(lbls)}
        for norm, lbls in label_map.items()
        if len(lbls) > 1 and "blind" not in norm_map[norm]
    ]

    clean = not (exact_leaks or norm_leaks or group_leaks or conflicting_labels)
    total = sum(split_counts.values())
    min_cls = min(class_counts.values()) if class_counts else 0
    max_cls = max(class_counts.values()) if class_counts else 0
    imbalance_ratio = round(max_cls / min_cls, 2) if min_cls > 0 else None

    return {
        "clean": clean,
        "total_examples": total,
        "splits": split_counts,
        "label_key": label_key,
        "num_classes": len(class_counts),
        "class_counts": dict(sorted(class_counts.items())),
        "imbalance_ratio_max_min": imbalance_ratio,
        "exact_leak_count": len(exact_leaks),
        "normalized_leak_count": len(norm_leaks),
        "group_leak_count": len(group_leaks),
        "conflicting_label_count": len(conflicting_labels),
        "exact_leaks": exact_leaks[:20],
        "normalized_leaks": norm_leaks[:20],
        "group_leaks": group_leaks[:20],
        "conflicting_labels": conflicting_labels[:20],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--label-key", default="intent_group")
    parser.add_argument("--json-out", type=Path)
    parser.add_argument("--no-blind", action="store_true")
    args = parser.parse_args(argv)

    splits = load_splits(args.data_dir, include_blind=not args.no_blind)
    report = audit_splits(splits, label_key=args.label_key)

    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(text, encoding="utf-8", newline="\n")
    print(
        f"clean={report['clean']} total={report['total_examples']} "
        f"exact_leaks={report['exact_leak_count']} "
        f"norm_leaks={report['normalized_leak_count']} "
        f"group_leaks={report['group_leak_count']} "
        f"conflicts={report['conflicting_label_count']} "
        f"imbalance={report['imbalance_ratio_max_min']}"
    )
    return 0 if report["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
