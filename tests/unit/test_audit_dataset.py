# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para auditoría de datasets (P005) y no-fuga compuesta."""

from __future__ import annotations

import math

import audit_dataset as auditor
import pytest

from ncl.data.loaders import UtteranceExample
from ncl.data.splits import DataSplit, composite_group_key, verify_no_group_leakage

pytestmark = pytest.mark.unit


def test_audit_splits_detects_clean_dataset() -> None:
    splits = {
        "train": [
            {
                "text": "Hazlo ahora",
                "intent_group": "ordenar",
                "adversarial_family": "f1",
                "source": "human",
            }
        ],
        "test": [
            {
                "text": "¿Qué hora es?",
                "intent_group": "preguntar",
                "adversarial_family": "f2",
                "source": "human",
            }
        ],
    }
    report = auditor.audit_splits(splits)
    assert report["clean"] is True
    assert report["exact_leak_count"] == 0
    assert report["group_leak_count"] == 0
    assert report["conflicting_label_count"] == 0


def test_audit_splits_detects_leakage_conflicts_and_redacts_blind() -> None:
    splits = {
        "train": [
            {
                "text": "Hazlo ahora.",
                "intent_group": "ordenar",
                "adversarial_family": "fam_a",
                "source": "human",
            },
            {
                "text": "hazlo ahora",
                "intent_group": "autorizar",
                "adversarial_family": "fam_a",
                "source": "human",
            },
        ],
        "blind": [
            {
                "text": "SECRETO BLIND",
                "intent_group": "informar",
                "adversarial_family": "fam_a",
                "source": "human",
            }
        ],
    }
    report = auditor.audit_splits(splits)
    assert report["clean"] is False
    assert report["group_leak_count"] == 1
    assert report["conflicting_label_count"] == 1
    assert "SECRETO BLIND" not in str(report)


def test_cohens_kappa_analytical_values() -> None:
    assert math.isclose(auditor.cohens_kappa(["a", "b", "a"], ["a", "b", "a"]), 1.0)
    assert math.isclose(auditor.cohens_kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"]), 0.0)


def test_verify_no_group_leakage_in_splits_module() -> None:
    ex1 = UtteranceExample(
        text="uno",
        metadata={"adversarial_family": "f1", "conversation_id": "c1", "source": "s1"},
    )
    ex2 = UtteranceExample(
        text="dos",
        metadata={"adversarial_family": "f1", "conversation_id": "c1", "source": "s1"},
    )
    assert composite_group_key(ex1) == composite_group_key(ex2)
    result = verify_no_group_leakage({"train": DataSplit("train", [ex1]), "test": DataSplit("test", [ex2])})
    assert result["clean"] is False
    assert len(result["collisions"]) == 1
