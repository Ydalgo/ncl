# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para lógica difusa, agregaciones robustas y calibración Beta/Platt."""

from __future__ import annotations

import numpy as np
import pytest

from ncl.bayesian import (
    apply_beta_calibration,
    apply_platt_top1,
    fit_beta_calibration,
    fit_platt_top1,
)
from ncl.composition import (
    condorcet_copeland_pool,
    median_prob_pool,
    shapley_coalition_weights,
    trimmed_mean_prob_pool,
)
from ncl.fuzzy_logic import fuzzy_tnorm_pool

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("mode", ["product", "lukasiewicz", "goedel"])
def test_fuzzy_tnorm_pool_normalizes(mode: str) -> None:
    p1 = np.array([[0.8, 0.15, 0.05], [0.1, 0.7, 0.2]])
    p2 = np.array([[0.7, 0.2, 0.1], [0.15, 0.65, 0.2]])
    out = fuzzy_tnorm_pool([p1, p2], mode=mode)
    assert out.shape == (2, 3)
    assert np.allclose(out.sum(axis=1), 1.0)
    assert out.argmax(axis=1).tolist() == [0, 1]


def test_robust_ensembles_and_shapley() -> None:
    p1 = np.array([[0.8, 0.1, 0.1], [0.1, 0.8, 0.1]])
    p2 = np.array([[0.75, 0.15, 0.1], [0.1, 0.75, 0.15]])
    p_outlier = np.array([[0.05, 0.9, 0.05], [0.9, 0.05, 0.05]])

    med = median_prob_pool([p1, p2, p_outlier])
    trm = trimmed_mean_prob_pool([p1, p2, p_outlier], trim_k=1)
    cop = condorcet_copeland_pool([p1, p2, p_outlier])
    for arr in (med, trm, cop):
        assert np.allclose(arr.sum(axis=1), 1.0)
        assert arr.argmax(axis=1).tolist() == [0, 1]

    w = shapley_coalition_weights([p1, p_outlier], [0, 1])
    assert np.isclose(sum(w), 1.0)
    assert w[0] > w[1]


def test_beta_and_platt_calibration() -> None:
    probs = np.array([[0.9, 0.1], [0.8, 0.2], [0.2, 0.8], [0.1, 0.9]])
    y = [0, 0, 1, 1]
    bp = fit_beta_calibration(probs, y)
    pp = fit_platt_top1(probs, y)
    assert np.allclose(apply_beta_calibration(probs, bp).sum(axis=1), 1.0)
    assert np.allclose(apply_platt_top1(probs, pp).sum(axis=1), 1.0)
