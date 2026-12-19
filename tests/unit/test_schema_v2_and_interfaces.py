# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests para el esquema semántico tipado v0.2, interfaces e offsets."""

from __future__ import annotations

import json

import pytest

from ncl.core import (
    DialogueItemStatus,
    DialogueUpdate,
    ExecutionProfile,
    LinguisticAnalyzer,
    LinguisticResult,
    NCLOutput,
    Polarity,
    SemanticAction,
    SemanticCondition,
    TokenInfo,
    UncertaintyStatus,
    UtteranceAnalysis,
)
from ncl.models.baseline import detect_condition, detect_imperative, detect_temporal

pytestmark = pytest.mark.unit


def test_typed_actions_and_conditions_serialize_cleanly() -> None:
    cond = SemanticCondition(
        condition_id="c1",
        operator="if",
        subject="documento",
        predicate="esta_firmado",
        polarity=Polarity.POSITIVE,
    )
    action = SemanticAction(
        action_id="a1",
        action_type="enviar",
        recipient="María",
        object="documento",
        temporal_constraint="mañana",
        conditions=["c1"],
        status=DialogueItemStatus.CONDITIONAL,
    )
    output = NCLOutput(
        utterance=UtteranceAnalysis(
            text="Si el documento está firmado, envíalo a María mañana.",
            actions=[action],
            structured_conditions=[cond],
            temporal_constraints=["mañana"],
            uncertainty_status=UncertaintyStatus.DETECTED,
        ),
        dialogue_update=DialogueUpdate(
            supersedes=["a0"],
            item_status=DialogueItemStatus.CONDITIONAL,
        ),
    )

    payload = json.loads(output.to_json())
    assert payload["utterance"]["actions"][0]["action_type"] == "enviar"
    assert payload["utterance"]["actions"][0]["status"] == "conditional"
    assert payload["utterance"]["structured_conditions"][0]["operator"] == "if"
    assert payload["utterance"]["uncertainty_status"] == "detected"
    assert payload["dialogue_update"]["supersedes"] == ["a0"]
    assert payload["dialogue_update"]["item_status"] == "conditional"


def test_linguistic_analyzer_protocol_and_profiles() -> None:
    class SimpleAnalyzer:
        def analyze(self, text: str, language: str = "es") -> LinguisticResult:
            return LinguisticResult(
                text=text,
                language=language,
                tokens=[TokenInfo(text=w) for w in text.split()],
            )

    analyzer = SimpleAnalyzer()
    assert isinstance(analyzer, LinguisticAnalyzer)
    result = analyzer.analyze("Hola mundo")
    assert len(result.tokens) == 2
    assert ExecutionProfile.MICRO.value == "micro"
    assert ExecutionProfile.STANDARD.value == "standard"
    assert ExecutionProfile.RESEARCH.value == "research"


def test_detect_imperative_preserves_offsets_with_leading_spaces() -> None:
    text = "   Hazlo ahora"
    is_imp, evidence = detect_imperative(text)

    assert is_imp is True
    assert len(evidence) == 1
    span = evidence[0]
    assert text[span.start_char : span.end_char] == "Hazlo"
    assert span.start_char == 3
    assert span.end_char == 8


def test_temporal_markers_are_separated_from_conditions() -> None:
    has_cond, _, _ = detect_condition("Cuando termine, avísame")
    has_temp, _, markers = detect_temporal("Cuando termine, avísame")

    assert has_cond is False
    assert has_temp is True
    assert "Cuando" in markers
