# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para persistencia JSON, explicabilidad, slots y matcher finito."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from ncl.linguistics import (
    PatternGraphMatcher,
    extract_slots,
    extract_window_features,
)
from ncl.models import PortableLinearModel, decide_with_fallback

pytestmark = pytest.mark.unit


def test_portable_linear_model_roundtrip_json_and_explain(tmp_path: Path) -> None:
    model = PortableLinearModel(
        classes=["preguntar", "ordenar"],
        feature_names=["tok:?", "tok:ahora", "has_neg"],
        coef=np.array([[2.0, -0.5, 0.2], [-1.0, 2.5, -0.1]]),
        intercept=np.array([0.0, 0.0]),
        vocabulary={"?": 0, "ahora": 1},
        temperature=1.0,
    )
    out_file = tmp_path / "model.json"
    model.save_json(out_file)
    loaded = PortableLinearModel.load_json(out_file)

    x_row = np.array([1.0, 0.0, 0.0])
    p_orig = model.predict_proba_matrix(x_row[None, :])
    p_load = loaded.predict_proba_matrix(x_row[None, :])
    assert np.allclose(p_orig, p_load)

    exp = loaded.explain_vector(x_row, top_k=2)
    assert exp["intent"] == "preguntar"
    assert exp["top_features"][0]["feature"] == "tok:?"


def test_decide_with_fallback_routes_correctly() -> None:
    classes = ["preguntar", "ordenar", "prohibir"]
    assert decide_with_fallback(np.array([0.92, 0.05, 0.03]), classes).action == "accept"
    assert decide_with_fallback(np.array([0.52, 0.45, 0.03]), classes).action == "ask_clarification"
    assert decide_with_fallback(np.array([0.34, 0.33, 0.33]), classes).action == "escalate"


def test_slot_filler_and_window_features() -> None:
    text = "Envía el informe a María mañana"
    slots = extract_slots(text)
    by_type = {s.slot_type: s.value for s in slots}
    assert by_type["accion"].lower().startswith("env")
    assert by_type["destinatario"] == "María"
    assert by_type["fecha"].lower() == "mañana"
    assert by_type["objeto"] == "informe"
    # Los offsets apuntan exactamente al texto original
    for s in slots:
        assert text[s.start : s.end] == s.value

    feats = extract_window_features("Borra 2 archivos")
    assert feats[0]["is_first"] is True
    assert feats[1]["is_digit"] is True
    assert feats[-1]["is_last"] is True


def test_pattern_graph_matcher_strict_and_fuzzy() -> None:
    matcher = PatternGraphMatcher()
    matcher.add_pattern("cancelar", "cancela [objeto]")
    matcher.add_pattern("corregir", "mejor [fecha]")

    m_strict = matcher.match("cancela reserva")
    assert m_strict is not None and m_strict.strict is True
    assert m_strict.intent == "cancelar"
    assert m_strict.slots == {"objeto": "reserva"}

    m_fuzzy = matcher.match("por favor cancela la reserva")
    assert m_fuzzy is not None and m_fuzzy.strict is False
    assert m_fuzzy.intent == "cancelar"
    assert m_fuzzy.slots == {"objeto": "reserva"}
