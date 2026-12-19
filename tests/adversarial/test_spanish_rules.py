# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Suite adversarial de reglas lingüísticas en español."""

from __future__ import annotations

import pytest

from ncl.core.schema import CommunicativeAct, ModalityType, Polarity
from ncl.models.baseline import rule_based_analysis

pytestmark = pytest.mark.adversarial


@pytest.mark.parametrize(
    "text",
    [
        "Hola, gracias por venir",
        "Mañana te aviso",
        "La tienda cierra a las nueve",
        "Que tengas buen día",
    ],
)
def test_non_imperative_sentences_not_tagged_as_order(text: str) -> None:
    result = rule_based_analysis(text)
    assert CommunicativeAct.ORDER not in result["acts"]


@pytest.mark.parametrize(
    "text",
    [
        "Hazlo ahora",
        "Cancela la reserva",
        "Confirma eso",
        "Repite lo anterior",
    ],
)
def test_real_imperatives_tagged_as_order(text: str) -> None:
    result = rule_based_analysis(text)
    assert CommunicativeAct.ORDER in result["acts"]


@pytest.mark.parametrize(
    "text",
    [
        "Hazlo si está aprobado",
        "Hazlo aunque no esté aprobado",
        "A pesar de eso, sigue",
        "Siempre que haya tiempo, adelante",
    ],
)
def test_conditional_and_concessive_detection(text: str) -> None:
    result = rule_based_analysis(text)
    assert result["has_condition"] is True


def test_litotes_polarity_is_positive() -> None:
    result = rule_based_analysis("No está mal")
    assert result["has_negation"] is True
    assert result["polarity"] == Polarity.POSITIVE


def test_contrast_with_negation_is_mixed_polarity() -> None:
    result = rule_based_analysis("No me convence, pero adelante")
    assert result["has_negation"] is True
    assert result["polarity"] == Polarity.MIXED


def test_no_se_is_doubt_not_ability() -> None:
    result = rule_based_analysis("No sé si podré ir")
    assert ModalityType.DOUBT in result["modality"]
    assert ModalityType.ABILITY not in result["modality"]


def test_polite_negative_question_is_not_negative_polarity() -> None:
    result = rule_based_analysis("¿No podrías hacerlo?")
    assert result["is_question"] is True
    assert result["polarity"] == Polarity.NEUTRAL
