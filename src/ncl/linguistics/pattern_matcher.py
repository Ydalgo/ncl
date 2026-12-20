# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Grafo finito ligero para plantillas de órdenes con coincidencia estricta y difusa
(inspirado conceptualmente en ``rhasspy-nlu/fsticuffs.py``, sin dependencias
externas como ``networkx``).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_WORD_RE = re.compile(r"\w+", re.UNICODE)


def _normalize_tokens(text: str) -> list[str]:
    return [t.lower() for t in _WORD_RE.findall(text)]


@dataclass(frozen=True)
class PatternMatch:
    """Resultado de coincidencia de una plantilla de intención."""

    intent: str
    slots: dict[str, str] = field(default_factory=dict)
    cost: float = 0.0
    strict: bool = True


class PatternGraphMatcher:
    """Matcher de plantillas con huecos ``[slot]`` (estricto + fallback difuso)."""

    def __init__(self, stop_words: set[str] | None = None) -> None:
        self._templates: list[tuple[str, list[str]]] = []
        self.stop_words = stop_words or {"el", "la", "los", "las", "un", "una", "por", "favor"}

    def add_pattern(self, intent: str, template: str) -> None:
        """Registra una plantilla como ``"cancela [objeto]"`` o ``"mejor [fecha]"``."""
        parts = re.findall(r"\[[^\]]+\]|\w+", template)
        norm_parts = [p if p.startswith("[") and p.endswith("]") else p.lower() for p in parts]
        if norm_parts:
            self._templates.append((intent, norm_parts))

    def _match_strict(self, tokens: list[str], parts: list[str]) -> dict[str, str] | None:
        if len(tokens) != len(parts):
            return None
        slots: dict[str, str] = {}
        for tok, part in zip(tokens, parts, strict=True):
            if part.startswith("[") and part.endswith("]"):
                slots[part[1:-1]] = tok
            elif tok != part:
                return None
        return slots

    def _match_fuzzy(self, tokens: list[str], parts: list[str]) -> tuple[dict[str, str], float] | None:
        # Ignora stop words y permite hasta 1 token extra entre literales
        filt = [t for t in tokens if t not in self.stop_words]
        t_idx = 0
        cost = 0.0
        slots: dict[str, str] = {}
        for part in parts:
            if part.startswith("[") and part.endswith("]"):
                if t_idx >= len(filt):
                    return None
                slots[part[1:-1]] = filt[t_idx]
                t_idx += 1
            else:
                if t_idx < len(filt) and filt[t_idx] == part:
                    t_idx += 1
                elif t_idx + 1 < len(filt) and filt[t_idx + 1] == part:
                    cost += 1.0
                    t_idx += 2
                else:
                    return None
        cost += float(len(filt) - t_idx)
        return (slots, cost) if cost <= 1.0 else None

    def match(self, text: str, *, allow_fuzzy: bool = True) -> PatternMatch | None:
        """Devuelve la mejor coincidencia (estricta primero; difusa si se permite)."""
        tokens = _normalize_tokens(text)
        if not tokens:
            return None
        for intent, parts in self._templates:
            strict_slots = self._match_strict(tokens, parts)
            if strict_slots is not None:
                return PatternMatch(intent=intent, slots=strict_slots, cost=0.0, strict=True)
        if not allow_fuzzy:
            return None
        best: PatternMatch | None = None
        for intent, parts in self._templates:
            res = self._match_fuzzy(tokens, parts)
            if res is None:
                continue
            slots, cost = res
            if best is None or cost < best.cost:
                best = PatternMatch(intent=intent, slots=slots, cost=cost, strict=False)
        return best
