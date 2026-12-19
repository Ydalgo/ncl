# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Gestor ligero de estado conversacional simbólico (NCL Micro).

Mantiene el ciclo de vida explícito de acciones, slots, restricciones y
preferencias entre turnos sin requerir re-procesar todo el historial en un
encoder neuronal.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from ncl.core.schema import DialogueItemStatus, DialogueUpdate, UtteranceAnalysis
from ncl.linguistics.pragmatics import (
    detect_retrospective_correction,
)

_SEARCH_RE = re.compile(r"\b(?:busca|buscar|encuentra|necesito)\b", re.IGNORECASE)
_RESERVE_RE = re.compile(r"\b(?:reserva|reservar)\b", re.IGNORECASE)
_ENTITY_RE = re.compile(r"\b(hotel|apartamento|hostal|vuelo|tren|mesa|restaurante)\b", re.IGNORECASE)
_LOCATION_RE = re.compile(r"\ben\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)?)\b")
_DATE_RE = re.compile(
    r"\b(?:para\s+el\s+|el\s+)?(lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo|ma[nñ]ana|hoy)\b",
    re.IGNORECASE,
)
_MAX_PRICE_RE = re.compile(
    r"\bno\s+(?:cueste|pase\s+de|supere)\s+(?:m[aá]s\s+de\s+)?(\d+(?:[.,]\d+)?)\s*(euros?|eur|€)\b",
    re.IGNORECASE,
)
_REPLACE_ENTITY_RE = re.compile(r"\b(?:mejor|prefiero|cambia\s+a)\b", re.IGNORECASE)
_KEEP_ENTITY_RE = re.compile(r"\b(?:mant[eé]n|vuelve\s+a(?:l)?|qu[eé]date\s+con)\b", re.IGNORECASE)


@dataclass
class DialogueSlotRecord:
    """Registro versionado de un valor/estado dentro de la conversación."""

    item_id: str
    slot: str
    value: str
    turn_id: int
    status: DialogueItemStatus = DialogueItemStatus.PROPOSED
    supersedes: str | None = None
    evidence: str = ""


@dataclass
class DialogueState:
    """Estado conversacional simbólico y auditable."""

    turn_count: int = 0
    active_action: str | None = None
    active_slots: dict[str, str] = field(default_factory=dict)
    constraints: dict[str, str] = field(default_factory=dict)
    preferences: list[str] = field(default_factory=list)
    history: list[DialogueSlotRecord] = field(default_factory=list)

    def snapshot(self) -> dict[str, Any]:
        """Devuelve una copia serializable del estado activo."""
        return {
            "turn_count": self.turn_count,
            "active_action": self.active_action,
            "active_slots": dict(self.active_slots),
            "constraints": dict(self.constraints),
            "preferences": list(self.preferences),
        }


class SymbolicDialogueStateManager:
    """Implementación ligera y explicable de ``DialogueStateManager``."""

    def __init__(self) -> None:
        self.state = DialogueState()
        self._item_seq = 0

    def _next_id(self) -> str:
        self._item_seq += 1
        return f"item_{self._item_seq:03d}"

    def _set_slot(self, slot: str, value: str, evidence: str) -> tuple[str | None, DialogueSlotRecord]:
        previous_id: str | None = None
        for rec in reversed(self.state.history):
            if rec.slot == slot and rec.status in (
                DialogueItemStatus.PROPOSED,
                DialogueItemStatus.ACCEPTED,
                DialogueItemStatus.CONDITIONAL,
                DialogueItemStatus.PENDING,
            ):
                rec.status = DialogueItemStatus.SUPERSEDED
                previous_id = rec.item_id
                break

        record = DialogueSlotRecord(
            item_id=self._next_id(),
            slot=slot,
            value=value,
            turn_id=self.state.turn_count,
            status=DialogueItemStatus.PROPOSED,
            supersedes=previous_id,
            evidence=evidence,
        )
        self.state.history.append(record)
        self.state.active_slots[slot] = value
        return previous_id, record

    def update(
        self,
        analysis: UtteranceAnalysis,
        state: dict[str, Any] | None = None,
    ) -> DialogueUpdate:
        """Actualiza el estado conversacional a partir de un ``UtteranceAnalysis``."""
        _ = state  # compatibilidad con el protocolo DialogueStateManager
        self.state.turn_count += 1
        text = analysis.text
        superseded: list[str] = []
        commitments_added: list[str] = []
        preferences_added: list[str] = []
        status = DialogueItemStatus.PROPOSED

        # 1. Corrección retrospectiva (ej. "no quería que lo hicieras, solo preguntaba")
        correction = detect_retrospective_correction(text)
        if correction is not None:
            for pref in correction.preferences_added:
                if pref not in self.state.preferences:
                    self.state.preferences.append(pref)
                preferences_added.append(pref)
            superseded.extend(correction.supersedes)
            status = correction.item_status

        # 2. Acción principal
        if _SEARCH_RE.search(text):
            self.state.active_action = "search"
            commitments_added.append("action:search")
        elif _RESERVE_RE.search(text):
            self.state.active_action = "reserve"
            commitments_added.append("action:reserve")

        # 3. Entidad / sustitución / reversión explícita
        entity_match = _ENTITY_RE.search(text)
        if entity_match:
            new_entity = entity_match.group(1).lower()
            prev_entity = self.state.active_slots.get("entity")
            if prev_entity != new_entity or _REPLACE_ENTITY_RE.search(text) or _KEEP_ENTITY_RE.search(text):
                prev_id, _ = self._set_slot("entity", new_entity, evidence=text)
                if prev_id is not None:
                    superseded.append(prev_id)
                    if status != DialogueItemStatus.CANCELLED:
                        status = DialogueItemStatus.SUPERSEDED
                commitments_added.append(f"entity:{new_entity}")

        # 4. Ubicación
        loc_match = _LOCATION_RE.search(text)
        if loc_match:
            location = loc_match.group(1)
            prev_id, _ = self._set_slot("location", location, evidence=text)
            if prev_id is not None:
                superseded.append(prev_id)
            commitments_added.append(f"location:{location}")

        # 5. Fecha / temporalidad
        date_match = _DATE_RE.search(text)
        if date_match:
            date_val = date_match.group(1).lower()
            prev_id, _ = self._set_slot("date", date_val, evidence=text)
            if prev_id is not None:
                superseded.append(prev_id)
            commitments_added.append(f"date:{date_val}")

        # 6. Restricción de precio máximo
        price_match = _MAX_PRICE_RE.search(text)
        if price_match:
            amount = price_match.group(1).replace(",", ".")
            currency = "EUR"
            constraint_val = f"{amount} {currency}"
            self.state.constraints["max_price"] = constraint_val
            commitments_added.append(f"constraint:max_price={constraint_val}")

        return DialogueUpdate(
            commitments_added=commitments_added,
            preferences_added=preferences_added,
            supersedes=superseded,
            item_status=status,
        )
