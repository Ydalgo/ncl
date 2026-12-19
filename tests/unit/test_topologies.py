# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios de topologías avanzadas de hibridación (Frankenstein v2)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from ncl.composition import (
    apply_deontic_constraint_gate,
    run_consensus_arbiter,
    run_policy_cascade,
    run_residual_cascade,
)

pytestmark = pytest.mark.unit


def test_consensus_arbiter_routes_only_disagreements() -> None:
    pa = np.array([[0.8, 0.2], [0.8, 0.2]])
    pb = np.array([[0.7, 0.3], [0.2, 0.8]])
    pc = np.array([[0.1, 0.9], [0.1, 0.9]])
    out, stats = run_consensus_arbiter(pa, pb, pc, stage_latencies_ms=[1.0, 2.0, 10.0])

    assert stats["agree_rate"] == 0.5
    assert stats["arbiter_call_rate"] == 0.5
    assert math.isclose(stats["expected_latency_ms"], 8.0)
    assert int(np.argmax(out[0])) == 0
    assert int(np.argmax(out[1])) == 1


def test_residual_cascade_accumulates_evidence() -> None:
    p1 = np.array([[0.9, 0.1], [0.55, 0.45]])
    p2 = np.array([[0.2, 0.8], [0.1, 0.9]])
    out, stats = run_residual_cascade([p1, p2], threshold=0.7, mode="logpool")

    assert stats["stage_exit_rates"] == [0.5, 0.5]
    assert np.allclose(out[0], p1[0])
    assert np.allclose(out.sum(axis=1), 1.0)


def test_policy_cascade_margin_and_entropy() -> None:
    p1 = np.array([[0.9, 0.1], [0.52, 0.48]])
    p2 = np.array([[0.2, 0.8], [0.1, 0.9]])

    out_m, stats_m = run_policy_cascade([p1, p2], policy="margin", threshold=0.5)
    assert stats_m["stage_exit_rates"] == [0.5, 0.5]
    assert np.allclose(out_m[1], p2[1])

    out_e, stats_e = run_policy_cascade([p1, p2], policy="entropy", threshold=0.6)
    assert stats_e["stage_exit_rates"] == [0.5, 0.5]
    assert np.allclose(out_e[1], p2[1])


def test_deontic_constraint_gate_penalizes_prohibir_on_non_obligation() -> None:
    probs = np.array([[0.6, 0.4], [0.6, 0.4]])
    classes = ["prohibir", "autorizar"]
    texts = ["No tienes que hacerlo", "No puedes hacerlo"]
    gated = apply_deontic_constraint_gate(probs, texts, classes, penalty=0.2)

    assert gated[0, 0] < probs[0, 0]
    assert np.allclose(gated[1], probs[1])
    assert np.allclose(gated.sum(axis=1), 1.0)
