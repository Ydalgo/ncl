# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests de congelación y cumplimiento del protocolo NCL-EVAL-1.0."""

from __future__ import annotations

from pathlib import Path

import pytest

from ncl.evaluation import (
    PROTOCOL,
    PROTOCOL_VERSION,
    BlindSplitAccessError,
    append_to_ledger,
    build_record,
    comparable,
    load_ledger,
    measure_latency,
    protocol_fingerprint,
)

FROZEN_NCL_EVAL_1_0_SHA256 = (
    "1d68ddd990bb9e8ec614d2745e00a7eb71ce867bf67f6fec05ec7357ea7a48fc"
)

pytestmark = pytest.mark.unit


def test_protocol_config_fingerprint_is_frozen() -> None:
    assert PROTOCOL_VERSION == "NCL-EVAL-1.0"
    assert protocol_fingerprint(PROTOCOL) == FROZEN_NCL_EVAL_1_0_SHA256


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


def test_append_to_ledger_is_idempotent_and_tracks_comparability(tmp_path: Path) -> None:
    ledger = tmp_path / "ledger.jsonl"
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
        efficiency={"latency": measure_latency(lambda x: x, ["a", "b"])},
    )
    assert append_to_ledger(rec1, ledger) is True
    assert append_to_ledger(rec1, ledger) is False
    assert len(load_ledger(ledger)) == 1
    assert rec1["slices"]["small_slice"]["low_support"] is True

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
