# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para el generador combinatorio y la base de datos SQLite."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from ncl.composition import (
    ResultsDB,
    compute_hybrid_metrics,
    generate_all_recipes,
    generate_fusion_recipes,
)
from ncl.evaluation import build_record

pytestmark = pytest.mark.unit


def test_combinatorial_generator_filters_diverse_families() -> None:
    recipes = generate_fusion_recipes(
        ["tfidf+ling26--logreg", "tfidf+ling26--svm", "minilm_int8--logreg"],
        fusions=("linpool", "logpool"),
        min_k=2,
        max_k=3,
        require_diverse_families=True,
    )
    # Pares diversos: (tfidf_logreg, minilm), (tfidf_svm, minilm) + trio = 3 combos * 2 fusions = 6
    assert len(recipes) == 6

    all_rec = generate_all_recipes(
        ["tfidf", "minilm_int8"],
        features_options=((), ("ling26",)),
        heads=("logreg",),
        fusions=("linpool",),
        max_k=2,
    )
    assert len(all_rec) > 4


def test_hybrid_metrics_synergy_and_disagreement() -> None:
    p1 = np.array([[0.9, 0.1], [0.8, 0.2]])
    p2 = np.array([[0.9, 0.1], [0.2, 0.8]])
    metrics = compute_hybrid_metrics(0.85, [0.75, 0.80], [p1, p2], approx_size_mb=23.2)

    assert math.isclose(metrics["synergy_gain_f1"], 0.05, abs_tol=1e-4)
    assert math.isclose(metrics["mean_pairwise_disagreement"], 0.5, abs_tol=1e-4)
    assert metrics["f1_per_log_mb"] is not None and metrics["f1_per_log_mb"] > 0.0


def test_results_db_is_idempotent_and_ranks_correctly(tmp_path: Path) -> None:
    db_path = tmp_path / "test_runs.db"
    rec_a = build_record(
        experiment_id="FRK",
        task="intent_group",
        system_id="sys_a",
        dataset_id="ds",
        split="test",
        dataset_sha256="sha1",
        gold=["a", "b"],
        pred=["a", "a"],
    )
    rec_b = build_record(
        experiment_id="FRK",
        task="intent_group",
        system_id="sys_b",
        dataset_id="ds",
        split="test",
        dataset_sha256="sha1",
        gold=["a", "b"],
        pred=["a", "b"],
    )
    with ResultsDB(db_path) as db:
        assert db.upsert_record(rec_a) is True
        assert db.upsert_record(rec_a) is False
        assert db.upsert_record(rec_b) is True
        assert db.count() == 2
        board = db.leaderboard(split="test", limit=2)
        assert board[0]["system_id"] == "sys_b"
        assert board[1]["system_id"] == "sys_a"
