# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Cargadores de datos para NCL.
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import Iterator, List, Dict, Any, Optional
from dataclasses import dataclass
import hashlib


@dataclass
class UtteranceExample:
    """Ejemplo de utterance anotado."""
    text: str
    language: str = "es"
    acts: List[str] = None
    intent: str = ""
    entities: List[Dict[str, Any]] = None
    polarity: str = "neutral"
    modality: List[str] = None
    conditions: List[str] = None
    references: List[str] = None
    phenomena: List[str] = None
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.acts is None:
            self.acts = []
        if self.entities is None:
            self.entities = []
        if self.modality is None:
            self.modality = []
        if self.conditions is None:
            self.conditions = []
        if self.references is None:
            self.references = []
        if self.phenomena is None:
            self.phenomena = []
        if self.metadata is None:
            self.metadata = {}


def load_jsonl(path: Path) -> Iterator[UtteranceExample]:
    """Carga ejemplos desde JSONL."""
    with path.open("r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                yield UtteranceExample(**data)
            except json.JSONDecodeError as e:
                raise ValueError(f"Error en línea {line_num} de {path}: {e}")


def load_dev_dataset(path: Optional[Path] = None) -> List[UtteranceExample]:
    """Carga el dataset de desarrollo curado."""
    if path is None:
        path = Path(__file__).parent.parent.parent.parent / "data" / "raw" / "dev_utterances.jsonl"
    return list(load_jsonl(path))


def compute_hash(obj: Any) -> str:
    """SHA-256 de un objeto serializable a JSON."""
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def split_by_phenomena(examples: List[UtteranceExample],
                       test_ratio: float = 0.2,
                       seed: int = 42) -> tuple[List[UtteranceExample], List[UtteranceExample]]:
    """
    Partición estratificada por fenómenos para evitar fuga.
    Usa cada fenómeno individual como etiqueta de estratificación (multilabel).
    Para datasets pequeños, usa estratificación simple por fenómeno dominante.
    """
    import random
    from collections import Counter
    random.seed(seed)

    # Contar frecuencia de cada fenómeno individual
    phenomenon_counts = Counter()
    for ex in examples:
        for p in ex.phenomena:
            phenomenon_counts[p] += 1

    # Fenómeno más frecuente como etiqueta principal para estratificación
    # (para datasets pequeños donde cada combinación es única)
    def get_primary_phenomenon(ex: UtteranceExample) -> str:
        if not ex.phenomena:
            return "none"
        # Usar el fenómeno más raro (más informativo para estratificación)
        return min(ex.phenomena, key=lambda p: phenomenon_counts.get(p, 999))

    # Estratificar por fenómeno principal
    groups: Dict[str, List[UtteranceExample]] = {}
    for ex in examples:
        key = get_primary_phenomenon(ex)
        groups.setdefault(key, []).append(ex)

    train, test = [], []
    for group_examples in groups.values():
        random.shuffle(group_examples)
        split_idx = max(1, int(len(group_examples) * (1 - test_ratio)))  # Al menos 1 en train
        train.extend(group_examples[:split_idx])
        test.extend(group_examples[split_idx:])

    return train, test


def split_by_conversation(examples: List[UtteranceExample],
                          test_ratio: float = 0.2,
                          seed: int = 42) -> tuple[List[UtteranceExample], List[UtteranceExample]]:
    """
    Partición por ID de conversación (si existe en metadata).
    Para dev dataset sin conversación real, usa hash del texto.
    """
    import random
    random.seed(seed)

    # Usar hash del texto como proxy de conversación
    conv_map: Dict[str, List[UtteranceExample]] = {}
    for ex in examples:
        conv_id = ex.metadata.get("conversation_id", compute_hash(ex.text)[:8])
        conv_map.setdefault(conv_id, []).append(ex)

    conv_ids = list(conv_map.keys())
    random.shuffle(conv_ids)
    split_idx = int(len(conv_ids) * (1 - test_ratio))
    train_ids = set(conv_ids[:split_idx])

    train, test = [], []
    for cid, group in conv_map.items():
        (train if cid in train_ids else test).extend(group)

    return train, test