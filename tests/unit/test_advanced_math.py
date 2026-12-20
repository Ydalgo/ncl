# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para las 6 familias matemáticas de FRK_V9."""

from __future__ import annotations

import numpy as np
import pytest

from ncl.bayesian import (
    apply_dirichlet_calibration,
    apply_isotonic_top1,
    chow_cost_decision,
    fit_bayesian_model_averaging_weights,
    fit_dirichlet_calibration,
    fit_isotonic_top1,
)
from ncl.graph_theory import GraphLaplacianClassifier
from ncl.optimization import (
    PoincareBallPrototypeClassifier,
    SinkhornPrototypeClassifier,
    sinkhorn_distance,
    sparse_group_lasso_weights,
)

pytestmark = pytest.mark.unit


def test_graph_laplacian_classifier_separates_clusters() -> None:
    x = np.array([[1.0, 0.0], [0.95, 0.05], [0.0, 1.0], [0.05, 0.95]])
    y = [0, 0, 1, 1]
    clf = GraphLaplacianClassifier(alpha=0.5, gamma=8.0).fit(x, y)
    probs = clf.predict_proba(np.array([[0.99, 0.01], [0.02, 0.98]]))

    assert np.allclose(probs.sum(axis=1), 1.0)
    assert probs.argmax(axis=1).tolist() == [0, 1]


def test_bma_isotonic_dirichlet_and_chow() -> None:
    p_good = np.array([[0.9, 0.1], [0.85, 0.15], [0.1, 0.9], [0.2, 0.8]])
    p_bad = np.array([[0.4, 0.6], [0.3, 0.7], [0.6, 0.4], [0.7, 0.3]])
    y = [0, 0, 1, 1]

    weights = fit_bayesian_model_averaging_weights([p_good, p_bad], y, beta=1.0)
    assert np.isclose(sum(weights), 1.0)
    assert weights[0] > weights[1]

    iso = fit_isotonic_top1(p_good, y)
    p_iso = apply_isotonic_top1(p_good, iso)
    assert np.allclose(p_iso.sum(axis=1), 1.0)

    bundle = fit_dirichlet_calibration(p_good, y, c_reg=0.5)
    p_dir = apply_dirichlet_calibration(p_good, bundle)
    assert np.allclose(p_dir.sum(axis=1), 1.0)

    cm = np.array([[0.0, 5.0], [1.0, 0.0]])
    chow = chow_cost_decision(p_good, y, cm, reject_cost=0.6)
    assert 0.0 <= chow["coverage"] <= 1.0
    assert chow["mean_cost"] >= 0.0


def test_sgl_sinkhorn_and_poincare() -> None:
    rng = np.random.default_rng(1)
    x = np.vstack([rng.normal(0.0, 0.2, (10, 4)), rng.normal(2.0, 0.2, (10, 4))])
    y = [0] * 10 + [1] * 10

    w = sparse_group_lasso_weights(x, y, [[0, 1], [2, 3]], lam_group=0.05, lam_l1=0.02)
    assert w.shape == (4,)
    assert np.all(w >= 0.0)

    c = np.array([[0.0, 1.0], [1.0, 0.0]])
    d_same = sinkhorn_distance(c, np.array([1.0, 0.0]), np.array([1.0, 0.0]), reg=0.1)
    d_diff = sinkhorn_distance(c, np.array([1.0, 0.0]), np.array([0.0, 1.0]), reg=0.1)
    assert d_diff > d_same

    sk = SinkhornPrototypeClassifier(n_bins=4, reg=0.15).fit(x, y)
    assert np.allclose(sk.predict_proba(x[:2]).sum(axis=1), 1.0)

    pc = PoincareBallPrototypeClassifier(max_norm=0.85, temperature=3.0).fit(x, y)
    probs = pc.predict_proba(np.array([[0.0, 0.0, 0.0, 0.0], [2.0, 2.0, 2.0, 2.0]]))
    assert np.allclose(probs.sum(axis=1), 1.0)
    assert probs.argmax(axis=1).tolist() == [0, 1]
