# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests multiturno para el gestor de estado conversacional simbólico."""

from __future__ import annotations

import pytest

from ncl.core import CommunicativeAct, DialogueItemStatus, DialogueStateManager, UtteranceAnalysis
from ncl.dialogue import SymbolicDialogueStateManager
from ncl.linguistics import PREF_AMBIGUOUS_MODAL_AS_CAPABILITY, assess_modal_ambiguity

pytestmark = pytest.mark.unit


def test_multiturn_booking_update_constraint_and_revert() -> None:
    manager = SymbolicDialogueStateManager()
    assert isinstance(manager, DialogueStateManager)

    # Turno 1
    manager.update(UtteranceAnalysis(text="Busca un hotel en Madrid para el viernes."))
    assert manager.state.active_action == "search"
    assert manager.state.active_slots == {
        "entity": "hotel",
        "location": "Madrid",
        "date": "viernes",
    }

    # Turno 2: sustitución
    upd2 = manager.update(UtteranceAnalysis(text="Mejor un apartamento."))
    assert upd2.item_status == DialogueItemStatus.SUPERSEDED
    assert upd2.supersedes
    assert manager.state.active_slots["entity"] == "apartamento"
    assert manager.state.active_slots["location"] == "Madrid"
    assert manager.state.active_slots["date"] == "viernes"

    # Turno 3: restricción de precio
    manager.update(UtteranceAnalysis(text="Pero que no cueste más de 100 euros."))
    assert manager.state.constraints["max_price"] == "100 EUR"
    assert manager.state.active_slots["entity"] == "apartamento"

    # Turno 4: reversión a hotel conservando restricciones y fecha
    upd4 = manager.update(UtteranceAnalysis(text="No, mantén el hotel."))
    assert upd4.item_status == DialogueItemStatus.SUPERSEDED
    assert manager.state.active_slots["entity"] == "hotel"
    assert manager.state.active_slots["location"] == "Madrid"
    assert manager.state.active_slots["date"] == "viernes"
    assert manager.state.constraints["max_price"] == "100 EUR"


def test_retrospective_correction_persists_preference_across_turns() -> None:
    manager = SymbolicDialogueStateManager()

    upd = manager.update(
        UtteranceAnalysis(text="No quería que lo hicieras, solo preguntaba si podías")
    )
    assert upd.item_status == DialogueItemStatus.CANCELLED
    assert PREF_AMBIGUOUS_MODAL_AS_CAPABILITY in manager.state.preferences

    assessment = assess_modal_ambiguity(
        "puedes hacerlo",
        preferences=manager.state.preferences,
    )
    assert assessment.is_ambiguous is False
    assert assessment.recommended_act == CommunicativeAct.QUESTION
