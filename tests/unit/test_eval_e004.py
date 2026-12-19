# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Test unitario de regresión para el benchmark multiturno E004."""

from __future__ import annotations

import eval_e004_dialogue_state as e004
import pytest

pytestmark = pytest.mark.unit


def test_e004_all_multiturn_scenarios_pass() -> None:
    summary = e004.run_benchmark(repeats=5)
    assert summary["scenarios_passed"] == summary["scenarios_total"]
    assert summary["scenario_pass_rate"] == 1.0
    assert summary["turn_latency_ms"]["p99"] >= 0.0
    markdown = e004.render_markdown(summary)
    assert "E004 (piloto)" in markdown
