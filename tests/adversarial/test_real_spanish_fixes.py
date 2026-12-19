# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests de regresión para falsos positivos descubiertos en Tatoeba ES."""

from __future__ import annotations

import pytest

from ncl.linguistics import NegationType, analyze_negation_scope, assess_modal_ambiguity
from ncl.models.baseline import detect_condition, detect_imperative

pytestmark = pytest.mark.adversarial


@pytest.mark.parametrize(
    "text",
    [
        "Para hacer eso, tienes que arriesgarte.",
        "Para ser perfecta solo le faltaba un defecto.",
    ],
)
def test_preposition_para_is_not_imperative(text: str) -> None:
    is_imp, _ = detect_imperative(text)
    assert is_imp is False


@pytest.mark.parametrize(
    "text",
    [
        "Puede que hiele la próxima semana.",
        "Puede ser que tarde un poco.",
    ],
)
def test_epistemic_puede_que_or_puede_ser_is_not_ambiguous_modal(text: str) -> None:
    assessment = assess_modal_ambiguity(text)
    assert assessment.is_ambiguous is False


@pytest.mark.parametrize(
    "text",
    [
        "No sé si tengo tiempo.",
        "Me pregunto si vendrá mañana.",
        "Quiero saber si está abierto.",
    ],
)
def test_embedded_interrogative_si_is_not_logical_condition(text: str) -> None:
    has_cond, _, _ = detect_condition(text)
    assert has_cond is False


@pytest.mark.parametrize(
    "text",
    [
        "¿No sabes que el queso se fabrica de la leche?",
        "No sabes nadar, ¿verdad?",
        "¿No puedes o no quieres?",
    ],
)
def test_rhetorical_or_tag_questions_not_polite_requests(text: str) -> None:
    spans = analyze_negation_scope(text)
    assert spans
    assert spans[0].negation_type != NegationType.INTERROGATIVE_POLITE
