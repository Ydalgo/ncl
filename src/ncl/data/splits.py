# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Particiones de datos sin fuga para NCL.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import json
import hashlib
from .loaders import UtteranceExample, split_by_phenomena, split_by_conversation


@dataclass
class DataSplit:
    """Una partición de datos con metadatos."""
    name: str  # "train", "val", "test", "transfer", "blind"
    examples: List[UtteranceExample]
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        self.metadata["count"] = len(self.examples)
        self.metadata["hash"] = self._compute_split_hash()

    def _compute_split_hash(self) -> str:
        """Hash determinístico de la partición."""
        texts = sorted(ex.text for ex in self.examples)
        return hashlib.sha256("|".join(texts).encode()).hexdigest()[:16]

    def save(self, path: Path):
        """Guarda partición como JSONL + metadatos."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            for ex in self.examples:
                f.write(json.dumps(ex.__dict__, ensure_ascii=False) + "\n")
        meta_path = path.with_suffix(".meta.json")
        with meta_path.open("w", encoding="utf-8") as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)

    @classmethod
    def load(cls, path: Path) -> "DataSplit":
        """Carga partición desde JSONL."""
        examples = []
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                data = json.loads(line)
                examples.append(UtteranceExample(**data))
        meta_path = path.with_suffix(".meta.json")
        metadata = {}
        if meta_path.exists():
            with meta_path.open("r", encoding="utf-8") as f:
                metadata = json.load(f)
        return cls(name=path.stem, examples=examples, metadata=metadata)


def create_splits(examples: List[UtteranceExample],
                  ratios: Dict[str, float] = None,
                  seed: int = 42,
                  stratify_by: str = "phenomena") -> Dict[str, DataSplit]:
    """
    Crea particiones train/val/test/transfer/blind sin fuga.

    Args:
        examples: Lista de ejemplos
        ratios: Dict con proporciones (ej. {"train": 0.6, "val": 0.15, "test": 0.15, "transfer": 0.05, "blind": 0.05})
        seed: Semilla para reproducibilidad
        stratify_by: "phenomena" o "conversation"

    Returns:
        Dict con splits nombrados
    """
    if ratios is None:
        ratios = {"train": 0.6, "val": 0.15, "test": 0.15, "transfer": 0.05, "blind": 0.05}

    total = sum(ratios.values())
    if abs(total - 1.0) > 1e-6:
        raise ValueError(f"Ratios deben sumar 1.0, suman {total}")

    # Estratificación
    if stratify_by == "phenomena":
        train_val, test = split_by_phenomena(examples, test_ratio=ratios["test"] + ratios["transfer"] + ratios["blind"], seed=seed)
        val_transfer_blind_ratio = (ratios["val"] + ratios["transfer"] + ratios["blind"]) / (1 - ratios["test"])
        train, rest = split_by_phenomena(train_val, test_ratio=val_transfer_blind_ratio, seed=seed+1)

        # Dividir rest en val/transfer/blind
        val_ratio = ratios["val"] / (ratios["val"] + ratios["transfer"] + ratios["blind"])
        transfer_ratio = ratios["transfer"] / (ratios["transfer"] + ratios["blind"])
        val, rest2 = split_by_phenomena(rest, test_ratio=1-val_ratio, seed=seed+2)
        transfer, blind = split_by_phenomena(rest2, test_ratio=transfer_ratio, seed=seed+3)

    elif stratify_by == "conversation":
        train_val, test = split_by_conversation(examples, test_ratio=ratios["test"] + ratios["transfer"] + ratios["blind"], seed=seed)
        val_transfer_blind_ratio = (ratios["val"] + ratios["transfer"] + ratios["blind"]) / (1 - ratios["test"])
        train, rest = split_by_conversation(train_val, test_ratio=val_transfer_blind_ratio, seed=seed+1)

        val_ratio = ratios["val"] / (ratios["val"] + ratios["transfer"] + ratios["blind"])
        transfer_ratio = ratios["transfer"] / (ratios["transfer"] + ratios["blind"])
        val, rest2 = split_by_conversation(rest, test_ratio=1-val_ratio, seed=seed+2)
        transfer, blind = split_by_conversation(rest2, test_ratio=transfer_ratio, seed=seed+3)

    else:
        raise ValueError(f"stratify_by debe ser 'phenomena' o 'conversation'")

    return {
        "train": DataSplit("train", train, {"stratify_by": stratify_by, "seed": seed}),
        "val": DataSplit("val", val, {"stratify_by": stratify_by, "seed": seed}),
        "test": DataSplit("test", test, {"stratify_by": stratify_by, "seed": seed}),
        "transfer": DataSplit("transfer", transfer, {"stratify_by": stratify_by, "seed": seed}),
        "blind": DataSplit("blind", blind, {"stratify_by": stratify_by, "seed": seed}),
    }


def verify_no_leakage(splits: Dict[str, DataSplit]) -> Dict[str, Any]:
    """
    Verifica que no hay fuga entre particiones.
    Comprueba solapamiento de textos exactos y hashes.
    """
    all_texts: Dict[str, str] = {}  # text -> split_name
    collisions = []

    for name, split in splits.items():
        for ex in split.examples:
            if ex.text in all_texts:
                collisions.append({
                    "text": ex.text[:100],
                    "split_a": all_texts[ex.text],
                    "split_b": name
                })
            else:
                all_texts[ex.text] = name

    return {
        "total_unique_texts": len(all_texts),
        "total_examples": sum(len(s.examples) for s in splits.values()),
        "collisions": collisions,
        "clean": len(collisions) == 0
    }


def composite_group_key(example: UtteranceExample) -> str:
    """Clave compuesta anti-fuga: (adversarial_family, conversation_id, source)."""
    meta = example.metadata if isinstance(example.metadata, dict) else {}
    family = str(meta.get("adversarial_family", ""))
    conv_id = str(meta.get("conversation_id", ""))
    source = str(meta.get("source", ""))
    if not (family or conv_id):
        norm = " ".join(example.text.lower().strip().split())
        return f"text:{norm}"
    return f"fam={family}|conv={conv_id}|src={source}"


def verify_no_group_leakage(splits: Dict[str, DataSplit]) -> Dict[str, Any]:
    """Verifica que ninguna clave compuesta (familia/conversación/fuente) cruce splits."""
    group_to_split: Dict[str, str] = {}
    collisions: List[Dict[str, str]] = []

    for name, split in splits.items():
        for ex in split.examples:
            key = composite_group_key(ex)
            if key in group_to_split and group_to_split[key] != name:
                collisions.append({
                    "group": key,
                    "split_a": group_to_split[key],
                    "split_b": name,
                })
            else:
                group_to_split[key] = name

    return {
        "total_groups": len(group_to_split),
        "collisions": collisions,
        "clean": len(collisions) == 0,
    }


def save_splits(splits: Dict[str, DataSplit], output_dir: Path):
    """Guarda todas las particiones en directorio."""
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, split in splits.items():
        split.save(output_dir / f"{name}.jsonl")

    # Manifiesto global
    manifest = {
        "splits": {name: split.metadata for name, split in splits.items()},
        "verification": verify_no_leakage(splits)
    }
    with (output_dir / "manifest.json").open("w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    return manifest