# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests adversariales para ambigüedad modal sin signos y corrección retrospectiva."""

from __future__ import annotations

import pytest

from ncl.core.schema import CommunicativeAct, DialogueItemStatus, UncertaintyStatus
from ncl.linguistics import (
    PREF_AMBIGUOUS_MODAL_AS_CAPABILITY,
    assess_modal_ambiguity,
    detect_retrospective_correction,
)

pytestmark = pytest.mark.adversarial


def test_puedes_hacerlo_without_punctuation_requires_clarification() -> None:
    assessment = assess_modal_ambiguity("puedes hacerlo")

    assert assessment.is_ambiguous is True
    assert assessment.needs_clarification is True
    assert assessment.uncertainty_status == UncertaintyStatus.UNDETERMINABLE
    assert assessment.recommended_act is None
    assert CommunicativeAct.QUESTION in assessment.candidate_acts
    assert CommunicativeAct.REQUEST in assessment.candidate_acts
    assert CommunicativeAct.ACCEPT in assessment.candidate_acts


def test_single_question_mark_does_not_eliminate_modal_ambiguity() -> None:
    assessment = assess_modal_ambiguity("puedes hacerlo?")

    assert assessment.is_ambiguous is True
    assert assessment.needs_clarification is True
    assert CommunicativeAct.QUESTION in assessment.candidate_acts
    assert CommunicativeAct.REQUEST in assessment.candidate_acts


def test_retrospective_correction_cancels_assumption_and_records_preference() -> None:
    update = detect_retrospective_correction(
        "No quería que lo hicieras, solo preguntaba si podías"
    )

    assert update is not None
    assert update.item_status == DialogueItemStatus.CANCELLED
    assert "last_action_assumption" in update.supersedes
    assert PREF_AMBIGUOUS_MODAL_AS_CAPABILITY in update.preferences_added


def test_prior_correction_guides_future_puedes_hacerlo_to_capability_question() -> None:
    history = [
        {"text": "puedes hacerlo"},
        {"text": "No quería que lo hicieras, solo preguntaba si podías"},
    ]
    assessment = assess_modal_ambiguity("puedes hacerlo", dialogue_history=history)

    assert assessment.is_ambiguous is False
    assert assessment.needs_clarification is False
    assert assessment.recommended_act == CommunicativeAct.QUESTION
    assert assessment.applied_preference == PREF_AMBIGUOUS_MODAL_AS_CAPABILITY
