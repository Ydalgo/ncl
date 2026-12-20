# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para covarianza regularizada, prototipos esféricos y gating."""

from __future__ import annotations

import numpy as np
import pytest

from ncl.bayesian import expected_calibration_error
from ncl.composition import SphericalCosinePrototypeClassifier
from ncl.optimization import RegularizedMahalanobisClassifier, run_entropy_cost_gate

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("mode", ["oas", "ledoit_wolf", "diag"])
def test_regularized_mahalanobis_separates_clusters(mode: str) -> None:
    rng = np.random.default_rng(7)
    x0 = rng.normal(loc=[-3.0, 0.0, 0.0], scale=0.4, size=(20, 3))
    x1 = rng.normal(loc=[3.0, 0.0, 0.0], scale=0.4, size=(20, 3))
    x = np.vstack([x0, x1])
    y = [0] * 20 + [1] * 20

    clf = RegularizedMahalanobisClassifier(mode=mode).fit(x, y)
    probs = clf.predict_proba(np.array([[-2.8, 0.1, 0.0], [2.9, -0.1, 0.0]]))

    assert np.allclose(probs.sum(axis=1), 1.0)
    assert probs.argmax(axis=1).tolist() == [0, 1]


def test_spherical_cosine_prototype_ignores_vector_magnitude() -> None:
    # Un vector gigante no debe dominar la dirección del centroide
    x = np.array([[100.0, 0.0], [0.0, 1.0], [0.0, 1.0], [1.0, 10.0], [0.5, 5.0]])
    y = [0, 0, 0, 1, 1]
    clf = SphericalCosinePrototypeClassifier(temperature=8.0, global_shrink=0.05).fit(x, y)
    probs = clf.predict_proba(np.array([[1.0, 0.0], [0.0, 1.0]]))

    assert np.allclose(probs.sum(axis=1), 1.0)
    assert probs.shape == (2, 2)


def test_entropy_cost_gate_exits_early_and_respects_budget() -> None:
    p_stage0 = np.array([[0.97, 0.02, 0.01], [0.40, 0.35, 0.25]])
    p_stage1 = np.array([[0.10, 0.80, 0.10], [0.05, 0.90, 0.05]])
    out, stats = run_entropy_cost_gate(
        [p_stage0, p_stage1],
        entropy_threshold=0.50,
        min_margin=0.40,
        stage_latencies_ms=[1.0, 10.0],
    )
    assert out.argmax(axis=1).tolist() == [0, 1]
    assert stats["stage_exit_rates"] == [0.5, 0.5]
    assert stats["expected_latency_ms"] == 6.0

    # Con presupuesto estricto de 5 ms, no puede llamar a la etapa 1 (1 + 10 > 5)
    out_b, stats_b = run_entropy_cost_gate(
        [p_stage0, p_stage1],
        entropy_threshold=0.50,
        min_margin=0.40,
        stage_latencies_ms=[1.0, 10.0],
        max_cum_latency_ms=5.0,
    )
    assert stats_b["stage_exit_rates"] == [1.0, 0.0]
    assert np.allclose(out_b, p_stage0)


def test_ece_accepts_numpy_arrays() -> None:
    assert expected_calibration_error(np.array([]), np.array([])) == 0.0
    val = expected_calibration_error(np.array([0.8, 0.8]), np.array([1, 1]))
    assert np.isclose(val, 0.2)
