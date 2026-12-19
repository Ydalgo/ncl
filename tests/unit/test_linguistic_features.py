# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para el extractor de rasgos lingüísticos estructurados (A0+/A2+)."""

from __future__ import annotations

import pytest

from ncl.linguistics import (
    LINGUISTIC_FEATURE_NAMES,
    extract_linguistic_features,
    extract_linguistic_matrix,
)

pytestmark = pytest.mark.unit


def test_feature_vector_shape_and_semantics() -> None:
    vec = extract_linguistic_features("No está mal")
    assert vec.shape == (len(LINGUISTIC_FEATURE_NAMES),)

    idx = {name: i for i, name in enumerate(LINGUISTIC_FEATURE_NAMES)}
    assert vec[idx["has_negation"]] == 1.0
    assert vec[idx["negates_main_action"]] == 0.0
    assert vec[idx["neg_type:litotes"]] == 1.0
    assert vec[idx["pol:positive"]] == 1.0


def test_feature_matrix_handles_empty_and_batch() -> None:
    empty = extract_linguistic_matrix([])
    assert empty.shape == (0, len(LINGUISTIC_FEATURE_NAMES))

    batch = extract_linguistic_matrix(["Hazlo si está aprobado", "puedes hacerlo"])
    assert batch.shape == (2, len(LINGUISTIC_FEATURE_NAMES))
    idx = {name: i for i, name in enumerate(LINGUISTIC_FEATURE_NAMES)}
    assert batch[0, idx["has_condition"]] == 1.0
    assert batch[1, idx["is_modal_ambiguous"]] == 1.0
