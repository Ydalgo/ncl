# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para NCLMicroEngine y la cola de aprendizaje activo."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from ncl.core import NCLMicroEngine, enqueue_review
from ncl.models import PortableLinearModel

pytestmark = pytest.mark.unit


def _dummy_model() -> PortableLinearModel:
    return PortableLinearModel(
        classes=["ordenar", "prohibir", "preguntar"],
        feature_names=["envia", "no", "pregunta"],
        coef=np.array([[3.5, -2.5, -1.0], [-2.0, 3.8, -1.0], [-1.0, -0.5, 3.5]]),
        intercept=np.array([0.0, 0.0, 0.0]),
        temperature=1.0,
    )


def _dummy_featurizer(text: str) -> np.ndarray:
    low = text.lower()
    return np.array(
        [
            1.0 if "envía" in low or "envia" in low else 0.0,
            1.0 if "no " in low else 0.0,
            1.0 if "?" in low else 0.0,
        ]
    )


def test_micro_engine_accepts_explains_and_extracts_slots() -> None:
    engine = NCLMicroEngine(
        linear_model=_dummy_model(),
        featurizer=_dummy_featurizer,
        accept_threshold=0.70,
        ambiguity_margin=0.20,
        max_entropy_norm=0.60,
    )
    res = engine.analyze("Envía el informe a María mañana")
    assert res.intent == "ordenar"
    assert res.action == "accept"
    assert res.conflict_k == 0.0
    assert any(s["slot_type"] == "destinatario" and s["value"] == "María" for s in res.slots)
    assert res.top_features and res.top_features[0]["feature"] == "envia"


def test_micro_engine_conflict_triggers_escalation_and_review_queue(tmp_path: Path) -> None:
    # Un experto extra contradice al modelo lineal -> Dempster sube conflicto y escala
    def disagreeing_expert(_text: str) -> np.ndarray:
        return np.array([0.02, 0.96, 0.02])

    engine = NCLMicroEngine(
        linear_model=_dummy_model(),
        featurizer=_dummy_featurizer,
        extra_experts=[disagreeing_expert],
        accept_threshold=0.90,
        ambiguity_margin=0.40,
        max_entropy_norm=0.35,
    )
    res = engine.analyze("Envía el informe")
    assert res.conflict_k > 0.5
    assert res.action in ("ask_clarification", "escalate")

    queue = tmp_path / "cola_revision.jsonl"
    assert enqueue_review("Envía el informe", res, queue) is True
    assert queue.exists()
    assert len(queue.read_text(encoding="utf-8").splitlines()) == 1
