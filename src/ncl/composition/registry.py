# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Recetas Frankenstein, nomenclatura canónica y registro de piezas intercambiables.

Convención oficial de nombres de híbridos (ASCII determinista)::

    <encoder>[+<feat>...][|<geom>...][--<head>][+<cal>...]
    fuse(<receta_1>,<receta_2>,...)[+<fusion>]

Ejemplos:
- ``tfidf+ling26--logreg+ts``
- ``minilm_int8|whiten--logreg+cp``
- ``fuse(tfidf+ling26--logreg+ts,minilm_int8--logreg)+logpool``

Cada receta produce además un ``recipe_hash`` (SHA-256 de 8 caracteres)
invariable para trazabilidad en ``HISTORIAL_MEDICIONES.jsonl``.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class HybridRecipe:
    """Especificación declarativa e inmutable de un pipeline híbrido."""

    encoders: tuple[str, ...]
    features: tuple[str, ...] = ()
    geometry: tuple[str, ...] = ()
    head: str = "logreg"
    calibration: tuple[str, ...] = ()
    fusion: str | None = None
    params: dict[str, Any] = field(default_factory=dict)

    def to_canonical_dict(self) -> dict[str, Any]:
        return {
            "encoders": list(self.encoders),
            "features": list(self.features),
            "geometry": list(self.geometry),
            "head": self.head,
            "calibration": list(self.calibration),
            "fusion": self.fusion,
            "params": self.params,
        }


def canonical_hybrid_name(recipe: HybridRecipe) -> str:
    """Genera el nombre legible, determinista y ASCII de cualquier híbrido."""
    if len(recipe.encoders) > 1 or recipe.fusion:
        base = f"fuse({','.join(recipe.encoders)})"
        if recipe.fusion:
            base = f"{base}+{recipe.fusion}"
        if recipe.calibration:
            base = f"{base}+{'+'.join(recipe.calibration)}"
        return base

    enc = recipe.encoders[0] if recipe.encoders else "none"
    parts = [enc]
    if recipe.features:
        parts.append("+" + "+".join(recipe.features))
    if recipe.geometry:
        parts.append("|" + "|".join(recipe.geometry))
    parts.append(f"--{recipe.head}")
    if recipe.calibration:
        parts.append("+" + "+".join(recipe.calibration))
    return "".join(parts)


def recipe_hash(recipe: HybridRecipe) -> str:
    """Hash corto SHA-256 (8 hex) del diccionario canónico de la receta."""
    payload = json.dumps(recipe.to_canonical_dict(), sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:8]


class ComponentRegistry:
    """Registro sencillo de piezas intercambiables por categoría."""

    def __init__(self) -> None:
        self._components: dict[str, dict[str, Callable[..., Any]]] = {}

    def register(self, kind: str, name: str, factory: Callable[..., Any]) -> None:
        self._components.setdefault(kind, {})[name] = factory

    def get(self, kind: str, name: str) -> Callable[..., Any]:
        bucket = self._components.get(kind, {})
        if name not in bucket:
            available = sorted(bucket.keys())
            raise KeyError(
                f"Pieza no registrada: {kind}:{name!r} (disponibles: {available})"
            )
        return bucket[name]

    def list_kind(self, kind: str) -> list[str]:
        return sorted(self._components.get(kind, {}).keys())

    def snapshot(self) -> dict[str, list[str]]:
        return {k: sorted(v.keys()) for k, v in sorted(self._components.items())}


__all__ = [
    "HybridRecipe",
    "canonical_hybrid_name",
    "recipe_hash",
    "ComponentRegistry",
    "asdict",
]
