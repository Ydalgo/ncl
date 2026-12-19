# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests de congelación y cumplimiento del protocolo NCL-EVAL-1.1."""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from ncl.evaluation import (
    PROTOCOL,
    PROTOCOL_VERSION,
    BlindSplitAccessError,
    append_to_ledger,
    area_under_risk_coverage,
    build_record,
    comparable,
    load_ledger,
    measure_batch_throughput,
    measure_latency,
    measure_training,
    protocol_fingerprint,
)

FROZEN_NCL_EVAL_1_1_SHA256 = (
    "72e0c2f5796a89a3f0bbede600c8100207e8d3a9730c700b2e2a0ed9ff4dfcdd"
)

pytestmark = pytest.mark.unit


def test_protocol_config_fingerprint_is_frozen() -> None:
    assert PROTOCOL_VERSION == "NCL-EVAL-1.1"
    assert protocol_fingerprint(PROTOCOL) == FROZEN_NCL_EVAL_1_1_SHA256


def test_blind_split_is_blocked_without_explicit_flag() -> None:
    with pytest.raises(BlindSplitAccessError):
        build_record(
            experiment_id="E999",
            task="demo",
            system_id="sys",
            dataset_id="ds",
            split="blind",
            dataset_sha256="abc",
            gold=["a"],
            pred=["a"],
        )


def test_v1_1_metrics_training_and_batch_helpers(tmp_path: Path) -> None:
    ledger = tmp_path / "ledger.jsonl"
    result, train_stats = measure_training(lambda: sum(range(1000)))
    assert result == 499500
    assert train_stats["train_wall_ms"] >= 0.0
    assert train_stats["train_cpu_ms"] >= 0.0
    assert train_stats["train_heap_peak_bytes"] >= 0

    batch_stats = measure_batch_throughput(lambda xs: [x for x in xs], ["a", "b", "c"])
    assert batch_stats["batch_size"] == 3
    assert batch_stats["throughput_utt_per_sec"] >= 0.0

    # Para [True, True, False]: riesgos acumulados = [0, 0, 1/3] -> AURC = 1/9
    assert math.isclose(area_under_risk_coverage([0.9, 0.8, 0.2], [True, True, False]), 1.0 / 9.0)

    rec1 = build_record(
        experiment_id="E999",
        task="demo",
        system_id="sys_a",
        dataset_id="ds",
        split="test",
        dataset_sha256="sha_ds_1",
        gold=["a", "b", "a", "b"],
        pred=["a", "b", "a", "a"],
        confidences=[0.9, 0.8, 0.7, 0.6],
        slices={"small_slice": [True, False, False, False]},
        efficiency={"training": train_stats, "latency": measure_latency(lambda x: x, ["a", "b"])},
    )
    assert "balanced_accuracy" in rec1["metrics"]
    assert "mcc" in rec1["metrics"]
    assert rec1["metrics"]["confusion_matrix"]["labels"] == ["a", "b"]
    assert "aurc" in rec1["calibration"]
    assert rec1["slices"]["small_slice"]["low_support"] is True

    assert append_to_ledger(rec1, ledger) is True
    assert append_to_ledger(rec1, ledger) is False
    assert len(load_ledger(ledger)) == 1

    rec2 = build_record(
        experiment_id="E999",
        task="demo",
        system_id="sys_b",
        dataset_id="ds",
        split="test",
        dataset_sha256="sha_ds_1",
        gold=["a", "b", "a", "b"],
        pred=["a", "b", "a", "b"],
    )
    assert comparable(rec1, rec2) is True

    rec_other_ds = build_record(
        experiment_id="E999",
        task="demo",
        system_id="sys_b",
        dataset_id="ds_v2",
        split="test",
        dataset_sha256="sha_ds_2",
        gold=["a", "b"],
        pred=["a", "b"],
    )
    assert comparable(rec1, rec_other_ds) is False
