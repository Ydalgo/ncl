# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Pragmática mínima de ambigüedad modal y corrección retrospectiva (NCL Micro).

En español real muchos mensajes omiten uno o ambos signos de interrogación
(«puedes hacerlo», «puedes hacerlo?»). Por tanto:
1. La ausencia o presencia de signos no basta por sí sola para decidir si
   «puedes + infinitivo» es pregunta de capacidad, petición indirecta o permiso.
2. Si el contexto previo registra una corrección del usuario (p. ej. «no quería
   que lo hicieras, solo preguntaba si podías»), esa preferencia debe guiar la
   desambiguación futura.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from ncl.core.schema import (
    CommunicativeAct,
    DialogueItemStatus,
    DialogueUpdate,
    UncertaintyStatus,
)

PREF_AMBIGUOUS_MODAL_AS_CAPABILITY = "interpret_ambiguous_modal_as_capability_question"

_AMBIGUOUS_MODAL_RE = re.compile(
    r"^\s*¿?\s*(?:puedes|podr[ií]as|puede)\s+(?!que\b|ser\b)\w+",
    re.IGNORECASE,
)
_RETROSPECTIVE_CORRECTION_RE = re.compile(
    r"\b(?:"
    r"no\s+quer[ií]a\s+que\s+(?:lo|la|los|las)?\s*\w+|"
    r"no\s+te\s+ped[ií]\s+que|"
    r"solo\s+preguntaba|"
    r"me\s+refer[ií]a\s+a\s+si\s+pued"
    r")\b",
    re.IGNORECASE,
)
_EXPLICIT_ALLOW_RE = re.compile(
    r"\b(?:te\s+autorizo|te\s+doy\s+permiso|tienes\s+permiso|adelante,?\s+puedes)\b",
    re.IGNORECASE,
)
_EXPLICIT_REQUEST_RE = re.compile(
    r"\b(?:por\s+favor|hazlo\s+ya|en\s+cuanto\s+puedas)\b",
    re.IGNORECASE,
)


@dataclass
class ModalAmbiguityAssessment:
    """Evaluación pragmática de una expresión modal potencialmente ambigua."""

    is_ambiguous: bool
    candidate_acts: list[CommunicativeAct] = field(default_factory=list)
    recommended_act: CommunicativeAct | None = None
    needs_clarification: bool = False
    uncertainty_status: UncertaintyStatus = UncertaintyStatus.UNKNOWN
    applied_preference: str | None = None
    reason: str = ""


def detect_retrospective_correction(text: str) -> DialogueUpdate | None:
    """Detecta una corrección sobre una interpretación modal previa.

    Si el usuario aclara «no quería que lo hicieras, solo preguntaba»,
    marca la suposición anterior como cancelada y registra la preferencia
    para interpretaciones futuras.
    """
    if not _RETROSPECTIVE_CORRECTION_RE.search(text):
        return None
    return DialogueUpdate(
        commitments_added=[],
        preferences_added=[PREF_AMBIGUOUS_MODAL_AS_CAPABILITY],
        supersedes=["last_action_assumption"],
        item_status=DialogueItemStatus.CANCELLED,
    )


def _has_capability_preference(
    dialogue_history: list[dict[str, Any]] | None,
    preferences: list[str] | None,
) -> bool:
    if preferences and PREF_AMBIGUOUS_MODAL_AS_CAPABILITY in preferences:
        return True
    if not dialogue_history:
        return False
    for turn in dialogue_history:
        turn_prefs = turn.get("preferences_added") or turn.get("preferences") or []
        if PREF_AMBIGUOUS_MODAL_AS_CAPABILITY in turn_prefs:
            return True
        turn_text = str(turn.get("text", ""))
        if turn_text and _RETROSPECTIVE_CORRECTION_RE.search(turn_text):
            return True
    return False


def assess_modal_ambiguity(
    text: str,
    dialogue_history: list[dict[str, Any]] | None = None,
    preferences: list[str] | None = None,
) -> ModalAmbiguityAssessment:
    """Evalúa si un enunciado modal requiere aclaración o usa contexto previo.

    Nunca decide únicamente por la presencia o ausencia de signos ``¿?``.
    """
    if not _AMBIGUOUS_MODAL_RE.search(text):
        return ModalAmbiguityAssessment(
            is_ambiguous=False,
            uncertainty_status=UncertaintyStatus.NOT_APPLICABLE,
            reason="sin patrón modal ambiguo",
        )

    if _EXPLICIT_ALLOW_RE.search(text):
        return ModalAmbiguityAssessment(
            is_ambiguous=False,
            candidate_acts=[CommunicativeAct.ACCEPT],
            recommended_act=CommunicativeAct.ACCEPT,
            needs_clarification=False,
            uncertainty_status=UncertaintyStatus.DETECTED,
            reason="permiso explícito en el enunciado",
        )

    if _EXPLICIT_REQUEST_RE.search(text):
        return ModalAmbiguityAssessment(
            is_ambiguous=False,
            candidate_acts=[CommunicativeAct.REQUEST],
            recommended_act=CommunicativeAct.REQUEST,
            needs_clarification=False,
            uncertainty_status=UncertaintyStatus.DETECTED,
            reason="petición explícita reforzada por marcador de solicitud",
        )

    if _has_capability_preference(dialogue_history, preferences):
        return ModalAmbiguityAssessment(
            is_ambiguous=False,
            candidate_acts=[CommunicativeAct.QUESTION],
            recommended_act=CommunicativeAct.QUESTION,
            needs_clarification=False,
            uncertainty_status=UncertaintyStatus.DETECTED,
            applied_preference=PREF_AMBIGUOUS_MODAL_AS_CAPABILITY,
            reason="desambiguado por corrección/preferencia previa del usuario",
        )

    has_qmark = "?" in text or "¿" in text
    if has_qmark:
        candidates = [CommunicativeAct.QUESTION, CommunicativeAct.REQUEST]
        reason = "signos de interrogación no distinguen capacidad vs. petición indirecta"
    else:
        candidates = [
            CommunicativeAct.QUESTION,
            CommunicativeAct.REQUEST,
            CommunicativeAct.ACCEPT,
        ]
        reason = (
            "ausencia de signos no descarta pregunta de capacidad ni petición indirecta; "
            "no asumir autorización ni ejecutar directamente"
        )

    return ModalAmbiguityAssessment(
        is_ambiguous=True,
        candidate_acts=candidates,
        recommended_act=None,
        needs_clarification=True,
        uncertainty_status=UncertaintyStatus.UNDETERMINABLE,
        reason=reason,
    )
