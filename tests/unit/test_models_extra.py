# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para CosinePrototypeClassifier y borda_rank_pool."""

from __future__ import annotations

import numpy as np
import pytest

from ncl.composition import (
    CosinePrototypeClassifier,
    WeightedCosineKNNClassifier,
    borda_rank_pool,
    dempster_shafer_pool,
)

pytestmark = pytest.mark.unit


def test_cosine_prototype_classifier_separates_orthogonal_clusters() -> None:
    x = np.array([[1.0, 0.0], [0.9, 0.1], [0.0, 1.0], [0.1, 0.9]])
    y = [0, 0, 1, 1]
    clf = CosinePrototypeClassifier(temperature=10.0).fit(x, y)
    probs = clf.predict_proba(np.array([[1.0, 0.0], [0.0, 1.0]]))

    assert np.allclose(probs.sum(axis=1), 1.0)
    assert probs.argmax(axis=1).tolist() == [0, 1]


def test_borda_rank_pool_returns_normalized_scores() -> None:
    p1 = np.array([[0.9, 0.08, 0.02], [0.1, 0.7, 0.2]])
    p2 = np.array([[0.6, 0.35, 0.05], [0.2, 0.5, 0.3]])
    pooled = borda_rank_pool([p1, p2])

    assert pooled.shape == (2, 3)
    assert np.allclose(pooled.sum(axis=1), 1.0)
    assert pooled.argmax(axis=1).tolist() == [0, 1]


def test_weighted_cosine_knn_separates_clusters() -> None:
    x = np.array([[1.0, 0.0], [0.95, 0.05], [0.0, 1.0], [0.05, 0.95]])
    y = [0, 0, 1, 1]
    clf = WeightedCosineKNNClassifier(n_neighbors=2, temperature=10.0).fit(x, y)
    probs = clf.predict_proba(np.array([[0.99, 0.01], [0.02, 0.98]]))

    assert np.allclose(probs.sum(axis=1), 1.0)
    assert probs.argmax(axis=1).tolist() == [0, 1]


def test_dempster_shafer_pool_tracks_conflict_and_normalizes() -> None:
    p_agree_a = np.array([[0.9, 0.05, 0.05]])
    p_agree_b = np.array([[0.85, 0.1, 0.05]])
    p_conflict = np.array([[0.05, 0.9, 0.05]])

    out_agree, k_agree = dempster_shafer_pool([p_agree_a, p_agree_b])
    out_conf, k_conf = dempster_shafer_pool([p_agree_a, p_conflict])

    assert np.allclose(out_agree.sum(axis=1), 1.0)
    assert np.allclose(out_conf.sum(axis=1), 1.0)
    assert out_agree.argmax(axis=1).tolist() == [0]
    assert k_conf > k_agree

