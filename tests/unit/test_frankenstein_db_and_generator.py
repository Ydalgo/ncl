# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para el generador combinatorio y la base de datos SQLite."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from ncl.composition import (
    DEFAULT_PRUNED_TOKENS,
    ResultsDB,
    compute_hybrid_metrics,
    discover_negative_patterns,
    generate_all_recipes,
    generate_cascade_recipes,
    generate_fusion_recipes,
    generate_topology_recipes,
    load_pruned_tokens,
    run_cascade,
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


def test_discover_negative_patterns_and_pruning() -> None:
    rows = [
        {"system_id": "fuse(a|whiten,b)+linpool", "fusion_mode": "linpool", "synergy_gain_f1": -0.05}
        for _ in range(4)
    ]
    findings = discover_negative_patterns(rows, min_observations=4, max_mean_synergy=-0.015)
    patterns = {f["pattern"] for f in findings}
    assert "token:|whiten" in patterns

    unpruned = generate_fusion_recipes(
        ["a|whiten", "b"], fusions=("linpool",), max_k=2, use_default_pruning=False
    )
    pruned = generate_fusion_recipes(
        ["a|whiten", "b"], fusions=("linpool",), max_k=2, pruned_tokens=("|whiten",)
    )
    assert len(unpruned) == 1
    assert pruned == []


def test_cascade_permutations_and_routing() -> None:
    perms = generate_cascade_recipes(["a", "b", "c"], thresholds=(0.85,), min_k=3, max_k=3)
    assert len(perms) == 6
    # Los umbrales descartados (0.50, 0.70) se omiten automaticamente por defecto
    pruned_perms = generate_cascade_recipes(["a", "b", "c"], thresholds=(0.50, 0.70, 0.85), min_k=3, max_k=3)
    assert len(pruned_perms) == 6
    unpruned_perms = generate_cascade_recipes(
        ["a", "b", "c"], thresholds=(0.50, 0.70, 0.85), min_k=3, max_k=3, use_default_pruning=False
    )
    assert len(unpruned_perms) == 18

    p1 = np.array([[0.9, 0.1], [0.55, 0.45]])
    p2 = np.array([[0.2, 0.8], [0.1, 0.9]])
    out, stats = run_cascade([p1, p2], threshold=0.7, stage_latencies_ms=[1.0, 5.0])
    # Fila 0 sale en etapa 0 (0.9 >= 0.7); fila 1 avanza a etapa 1 (0.55 < 0.7)
    assert np.allclose(out[0], [0.9, 0.1])
    assert np.allclose(out[1], [0.1, 0.9])
    assert stats["stage_exit_rates"] == [0.5, 0.5]
    assert math.isclose(stats["expected_latency_ms"], 3.5)


def test_unified_generator_includes_ordered_topologies() -> None:
    topo = generate_topology_recipes(["a", "b", "c"], min_k=3, max_k=3)
    # 6 permutaciones * (seq + res_seq + entropy_seq + margin_seq + agree_replace + agree_logpool)
    assert len(topo) == 36
    topologies = {r.params["topology"] for r in topo}
    assert topologies == {"seq", "res_seq", "entropy_seq", "margin_seq", "agree_replace", "agree_logpool"}

    with_topo = generate_all_recipes(
        ["a", "b", "c"], heads=("logreg",), fusions=("logpool",), max_k=3, include_topologies=True
    )
    without_topo = generate_all_recipes(
        ["a", "b", "c"], heads=("logreg",), fusions=("logpool",), max_k=3, include_topologies=False
    )
    assert len(with_topo) > len(without_topo)
    # Incluye tanto k=2 (6 perms * 4 cascadas = 24) como k=3 (6 perms * 6 topologías = 36)
    assert len(with_topo) - len(without_topo) == 60


def test_default_pruning_registry_blocks_negative_layers() -> None:
    loaded = load_pruned_tokens()
    for token in DEFAULT_PRUNED_TOKENS:
        assert token in loaded

    candidates = [
        "tfidf+ling26--logreg+ts",
        "tfidf+ling26_mi--logreg+ts",
        "minilm_int8|abtt1--logreg",
        "model2vec|whiten--logreg",
        "model2vec--logreg+deontic",
        "model2vec--logreg",
    ]
    fused_default = generate_fusion_recipes(candidates, fusions=("logpool",), max_k=2)
    assert fused_default
    for rec in fused_default:
        joined = " ".join(rec.encoders)
        assert "|abtt1" not in joined
        assert "|whiten" not in joined
        assert "ling26_mi" not in joined
        assert "+deontic" not in joined

    fused_all = generate_fusion_recipes(
        candidates, fusions=("logpool",), max_k=2, use_default_pruning=False
    )
    assert len(fused_all) > len(fused_default)


