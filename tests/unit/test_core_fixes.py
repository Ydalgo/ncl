# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para correcciones de auditoría en núcleo, vector_space y calibración."""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ncl.bayesian import (
    apply_temperature_scaling,
    brier_score_top1,
    expected_calibration_error,
    fit_temperature_scaling,
    risk_coverage_curve,
    selective_metrics,
    should_abstain,
)
from ncl.core.schema import NCLOutput
from ncl.data.loaders import UtteranceExample
from ncl.information_theory import bottleneck, conditional_entropy, shannon_entropy
from ncl.models.baseline import BaselineConfig, TFIDFBaseline
from ncl.vector_space import EmbeddingModel, StaticEmbeddingIndex, similarity

pytestmark = pytest.mark.unit


class _DummyEmbedder(EmbeddingModel):
    def encode(self, texts: list[str]) -> np.ndarray:
        vectors = []
        for text in texts:
            if "a" in text.lower():
                vectors.append(np.array([1.0, 0.2], dtype=float))
            else:
                vectors.append(np.array([0.2, 1.0], dtype=float))
        return np.vstack(vectors)

    def encode_single(self, text: str) -> np.ndarray:
        return self.encode([text])[0]

    @property
    def dimension(self) -> int:
        return 2

    @property
    def model_size_mb(self) -> float:
        return 0.01


def test_conditional_entropy_is_non_negative_and_satisfies_chain_rule() -> None:
    joint = {("x0", "y0"): 0.25, ("x0", "y1"): 0.25, ("x1", "y0"): 0.5}
    marginal_x = {"x0": 0.5, "x1": 0.5}

    h_y_given_x = conditional_entropy(joint, marginal_x)
    h_x = shannon_entropy(list(marginal_x.values()))
    h_xy = shannon_entropy(list(joint.values()))

    assert h_y_given_x >= 0.0
    assert math.isclose(h_y_given_x, 0.5, rel_tol=1e-9)
    assert math.isclose(h_xy, h_x + h_y_given_x, rel_tol=1e-9)


def test_reexport_modules_preserve_public_api() -> None:
    assert hasattr(bottleneck, "information_bottleneck_objective")
    assert hasattr(bottleneck, "semantic_distortion")
    assert hasattr(similarity, "cosine_similarity")
    assert hasattr(similarity, "whiten_embeddings")


def test_static_embedding_index_renormalizes_incremental_prototype() -> None:
    index = StaticEmbeddingIndex(_DummyEmbedder())
    index.add_prototype("clase_a", ["alfa"])
    index.add_prototype("clase_a", ["beta"])

    norm = float(np.linalg.norm(index.prototypes["clase_a"]))
    assert math.isclose(norm, 1.0, rel_tol=1e-6)


def test_ncl_output_default_instantiation_and_drop_empty_flag() -> None:
    output = NCLOutput()
    data_default = json.loads(output.to_json())
    data_full = json.loads(output.to_json(drop_empty=False))

    assert output.utterance.text == ""
    assert "timestamp" in data_default
    assert data_default["timestamp"].endswith("Z")
    assert "acts" not in data_default["utterance"]
    assert data_full["utterance"]["acts"] == []


def test_calibration_and_selective_metrics() -> None:
    confidences = [0.9, 0.8, 0.6, 0.4]
    correct = [True, True, False, False]

    ece = expected_calibration_error(confidences, correct, n_bins=5)
    brier = brier_score_top1(confidences, correct)
    sel = selective_metrics(confidences, correct, threshold=0.7)
    curve = risk_coverage_curve(confidences, correct, thresholds=[0.5, 0.7])

    assert 0.0 <= ece <= 1.0
    assert 0.0 <= brier <= 1.0
    assert math.isclose(sel["coverage"], 0.5, rel_tol=1e-9)
    assert math.isclose(sel["abstain_rate"], 0.5, rel_tol=1e-9)
    assert math.isclose(sel["selective_accuracy"], 1.0, rel_tol=1e-9)
    assert len(curve) == 2
    assert should_abstain(0.4, threshold=0.7) is True
    assert should_abstain(0.8, threshold=0.7) is False


def test_binary_uncalibrated_svm_predict_handles_1d_decision_function() -> None:
    examples = [
        UtteranceExample(text="hazlo ahora mismo", intent="orden"),
        UtteranceExample(text="ejecuta esto ya", intent="orden"),
        UtteranceExample(text="que hora es hoy", intent="pregunta"),
        UtteranceExample(text="donde esta eso hoy", intent="pregunta"),
    ]
    model = TFIDFBaseline(
        BaselineConfig(classifier="svm", calibrate=False, tfidf_min_df=1)
    )
    model.fit(examples, label_key="intent")
    preds = model.predict(["hazlo ya", "que hora es"])

    assert len(preds) == 2
    for pred in preds:
        assert 0.0 <= pred["confidence"] <= 1.0
        assert len(pred["alternatives"]) == 2


def test_cli_analyze_uses_real_rules_not_stub() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    proc = subprocess.run(
        [sys.executable, str(repo_root / "scripts" / "ncl_cli.py"), "analyze", "No está mal"],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(proc.stdout)
    assert "stub" not in payload["components_used"]
    assert "rules_es_v0.1" in payload["components_used"]
    assert payload["utterance"]["polarity"] == "positive"


def test_temperature_scaling_preserves_argmax_and_normalizes() -> None:
    probs = np.array([[0.7, 0.2, 0.1], [0.15, 0.6, 0.25], [0.8, 0.1, 0.1]])
    gold = [0, 1, 0]

    temp = fit_temperature_scaling(probs, gold)
    calibrated = apply_temperature_scaling(probs, temp)

    assert temp > 0.0
    assert np.allclose(calibrated.sum(axis=1), 1.0)
    assert np.array_equal(calibrated.argmax(axis=1), probs.argmax(axis=1))
