# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests adversariales para el analizador de alcance de negación (P002 / E002)."""

from __future__ import annotations

import pytest

from ncl.linguistics import NegationType, analyze_negation_scope

pytestmark = pytest.mark.adversarial


@pytest.mark.parametrize(
    ("text", "expected_type", "negates_main"),
    [
        ("No quiero hacerlo", NegationType.DIRECT, True),
        ("No creo que debas hacerlo", NegationType.PROPOSITIONAL_RAISING, True),
        ("No solo quiero hacerlo", NegationType.ADDITIVE_ONLY, False),
        ("No sólo es rápido, también barato", NegationType.ADDITIVE_ONLY, False),
        ("No está mal", NegationType.LITOTES, False),
        ("No tienes que hacerlo", NegationType.DEONTIC_NON_OBLIGATION, False),
        ("¿No podrías hacerlo?", NegationType.INTERROGATIVE_POLITE, False),
        ("No me convence, pero adelante", NegationType.CONTRASTIVE, True),
        ("Mejor no", NegationType.IMPLICIT, True),
    ],
)
def test_negation_scope_classification(
    text: str,
    expected_type: NegationType,
    negates_main: bool,
) -> None:
    spans = analyze_negation_scope(text)
    assert spans, f"Se esperaba al menos un span de negación en: {text!r}"
    first = spans[0]
    assert first.negation_type == expected_type
    assert first.negates_main_action is negates_main
    assert text[first.trigger_start : first.trigger_end] == first.trigger
    assert text[first.scope_start : first.scope_end] == first.scope_text


def test_affirmative_sentence_has_no_negation_spans() -> None:
    assert analyze_negation_scope("Sí, quiero hacerlo mañana") == []
