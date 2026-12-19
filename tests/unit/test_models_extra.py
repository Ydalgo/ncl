# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para CosinePrototypeClassifier y borda_rank_pool."""

from __future__ import annotations

import numpy as np
import pytest

from ncl.composition import CosinePrototypeClassifier, borda_rank_pool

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
