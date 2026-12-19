# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios de las piezas matemáticas y registro Frankenstein."""

from __future__ import annotations

import math

import numpy as np
import pytest

from ncl.bayesian import (
    conformal_prediction_sets,
    evaluate_conformal,
    fit_conformal_threshold,
)
from ncl.composition import (
    ComponentRegistry,
    HybridRecipe,
    canonical_hybrid_name,
    fit_pool_weights,
    linear_prob_pool,
    log_opinion_pool,
    recipe_hash,
)
from ncl.information_theory import mutual_information_weights, predictive_entropy, top2_margin
from ncl.linguistics import DeonticOperator, evaluate_deontic
from ncl.vector_space import AllButTheTop, MahalanobisOOD, Whitener

pytestmark = pytest.mark.unit


def test_deontic_dualities_and_double_negation() -> None:
    # ¬(tienes que P) ≡ opcional
    assert evaluate_deontic(DeonticOperator.OBLIGATORY, external_negations=1).operator == DeonticOperator.OPTIONAL
    # ¬(puedes P) ≡ prohibido
    assert evaluate_deontic(DeonticOperator.PERMITTED, external_negations=1).operator == DeonticOperator.FORBIDDEN
    # ¬¬(puedes P) ≡ permitido
    assert evaluate_deontic(DeonticOperator.PERMITTED, external_negations=2).operator == DeonticOperator.PERMITTED


def test_conformal_prediction_sets_and_coverage() -> None:
    probs = np.array([[0.9, 0.05, 0.05], [0.1, 0.8, 0.1], [0.2, 0.2, 0.6], [0.45, 0.4, 0.15]])
    gold = [0, 1, 2, 0]
    q_hat = fit_conformal_threshold(probs, gold, alpha=0.25)
    sets = conformal_prediction_sets(probs, q_hat, labels=["a", "b", "c"])
    stats = evaluate_conformal(probs, gold, q_hat)

    assert len(sets) == 4
    assert stats["empirical_coverage"] >= 0.75


def test_information_theory_selection_and_uncertainty() -> None:
    x = np.array([[0.0, 1.0], [0.0, 0.9], [1.0, 0.0], [1.0, 0.1]])
    y = np.array([0, 0, 1, 1])
    weights = mutual_information_weights(x, y)
    assert weights.shape == (2,)
    assert np.all(weights >= 0.0)

    probs = np.array([[1.0, 0.0], [0.5, 0.5]])
    ent = predictive_entropy(probs)
    margins = top2_margin(probs)
    assert ent[0] < ent[1]
    assert math.isclose(margins[0], 1.0, abs_tol=1e-6)
    assert math.isclose(margins[1], 0.0, abs_tol=1e-6)


def test_geometry_transforms_and_mahalanobis_ood() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(size=(20, 4))
    y = np.array([0] * 10 + [1] * 10)

    w = Whitener().fit_transform(x)
    a = AllButTheTop(n_components=1).fit_transform(x)
    assert np.allclose(np.linalg.norm(w, axis=1), 1.0, atol=1e-4)
    assert np.allclose(np.linalg.norm(a, axis=1), 1.0, atol=1e-4)

    ood = MahalanobisOOD().fit(x, y)
    d_in = ood.min_distances(x[:2]).mean()
    d_out = ood.min_distances(np.array([[10.0, 10.0, 10.0, 10.0]])).mean()
    assert d_out > d_in


def test_frankenstein_registry_naming_and_fusion() -> None:
    r1 = HybridRecipe(encoders=("tfidf",), features=("ling26",), head="logreg", calibration=("ts",))
    assert canonical_hybrid_name(r1) == "tfidf+ling26--logreg+ts"
    assert len(recipe_hash(r1)) == 8

    r_fuse = HybridRecipe(
        encoders=("tfidf+ling26--logreg+ts", "minilm_int8--logreg"),
        fusion="logpool",
        calibration=("cp0.10",),
    )
    assert canonical_hybrid_name(r_fuse) == "fuse(tfidf+ling26--logreg+ts,minilm_int8--logreg)+logpool+cp0.10"

    reg = ComponentRegistry()
    reg.register("head", "logreg", lambda: "ok")
    assert reg.get("head", "logreg")() == "ok"

    p1 = np.array([[0.8, 0.2], [0.2, 0.8]])
    p2 = np.array([[0.6, 0.4], [0.4, 0.6]])
    w = fit_pool_weights([p1, p2], [0, 1], mode="log")
    assert math.isclose(sum(w), 1.0, abs_tol=1e-3)
    assert np.allclose(linear_prob_pool([p1, p2], w).sum(axis=1), 1.0)
    assert np.allclose(log_opinion_pool([p1, p2], w).sum(axis=1), 1.0)
