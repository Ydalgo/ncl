# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

# ruff: noqa: PLR2004

"""Tests del generador del dataset semántico v0.2."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

import build_semantic_v02 as builder

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMITTED_DIR = REPO_ROOT / "data" / "processed" / "semantic_v0.2"


def _load_rows(data_dir: Path, split: str) -> list[dict[str, Any]]:
    path = data_dir / split / "data.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _load_split_rows(data_dir: Path) -> dict[str, list[dict[str, Any]]]:
    return {split: _load_rows(data_dir, split) for split in builder.SPLIT_NAMES}


def test_taxonomy_is_coarse_and_non_empty() -> None:
    assert len(builder.INTENT_GROUPS) == 14
    assert all(group and description for group, description in builder.INTENT_GROUPS.items())
    assert {"autorizar", "prohibir", "preguntar", "informar"} <= set(builder.INTENT_GROUPS)


def test_make_example_rejects_unknown_group() -> None:
    with pytest.raises(builder.UnknownIntentGroupError):
        builder.make_example("Hazlo.", "grupo_inexistente", "x")


def test_normalize_text_collapses_accents_case_and_punctuation() -> None:
    assert builder.normalize_text("¿Cómo estás?") == "como estas?"
    assert builder.normalize_text("¿CÓMO ESTÁS?") == builder.normalize_text("como estas?")
    assert builder.normalize_text("  ¡HÁZLO!  ") == "hazlo"


def test_build_families_is_deterministic_and_unique() -> None:
    first = builder.build_families()
    second = builder.build_families()

    assert [f.family_id for f in first] == [f.family_id for f in second]
    assert len(first) == len(second) >= 100
    total_examples = sum(len(f.examples) for f in first)
    assert total_examples >= 500

    seen_texts: set[str] = set()
    for family in first:
        assert family.examples, f"familia vacía: {family.family_id}"
        for example in family.examples:
            assert example.intent_group in builder.INTENT_GROUPS
            normalized = builder.normalize_text(example.text)
            assert normalized not in seen_texts
            seen_texts.add(normalized)

    assert [e.text for f in first for e in f.examples] == [
        e.text for f in second for e in f.examples
    ]


def test_assign_splits_keeps_families_whole_and_covers_all_groups() -> None:
    families = builder.build_families()
    assigned = builder.assign_splits(families)

    family_by_split = {
        split: {family.family_id for family, _ in assigned[split]} for split in builder.SPLIT_NAMES
    }
    all_family_ids: set[str] = set()
    for split in builder.SPLIT_NAMES:
        assert assigned[split], f"partición vacía: {split}"
        assert all_family_ids.isdisjoint(family_by_split[split])
        all_family_ids |= family_by_split[split]
    assert all_family_ids == {family.family_id for family in families}

    counts = {
        split: Counter(
            example.intent_group for _, examples in assigned[split] for example in examples
        )
        for split in builder.SPLIT_NAMES
    }
    for group in builder.INTENT_GROUPS:
        assert counts["test"][group] >= builder.MIN_TEST_EXAMPLES_PER_GROUP, group
        assert counts["train"][group] >= 3, group
    assert sum(counts["train"].values()) >= 9 * len(builder.INTENT_GROUPS)


def test_build_dataset_is_deterministic_and_self_verifying(tmp_path: Path) -> None:
    dir_a = tmp_path / "a"
    dir_b = tmp_path / "b"

    manifest_a = builder.build_dataset(dir_a)
    manifest_b = builder.build_dataset(dir_b)

    assert manifest_a == manifest_b
    assert manifest_a["version"] == builder.DATASET_VERSION
    assert manifest_a["total_examples"] > 500
    assert all(value == 0 for value in manifest_a["leakage_checks"].values())
    assert builder.verify_dataset(dir_a) == 0

    for info in manifest_a["files"].values():
        assert len(info["sha256"]) == 64
    for split in builder.SPLIT_NAMES:
        assert (dir_a / split / "data.jsonl").read_bytes() == (
            dir_b / split / "data.jsonl"
        ).read_bytes()
        info = manifest_a["splits"][split]
        written = dir_a / "all.jsonl"
        assert written.is_file()
        assert (
            info["sha256"]
            == hashlib.sha256((dir_a / split / "data.jsonl").read_bytes()).hexdigest()
        )
        assert sum(info["intent_group_distribution"].values()) == info["count"]

    family_sets = [set(v) for v in manifest_a["family_partition"].values()]
    for index, left in enumerate(family_sets):
        for right in family_sets[index + 1 :]:
            assert left.isdisjoint(right)


def test_committed_dataset_matches_generator(tmp_path: Path) -> None:
    regenerated = builder.build_dataset(tmp_path / "fresh")
    committed = json.loads((COMMITTED_DIR / "manifest.json").read_text(encoding="utf-8"))

    assert committed == regenerated
    assert builder.verify_dataset(COMMITTED_DIR) == 0


def test_verify_detects_tampering_and_missing_manifest(tmp_path: Path, capsys: Any) -> None:
    builder.build_dataset(tmp_path)
    test_path = tmp_path / "test" / "data.jsonl"
    content = test_path.read_text(encoding="utf-8")
    test_path.write_text(content + "\n", encoding="utf-8")

    assert builder.verify_dataset(tmp_path) == 1
    captured = capsys.readouterr()
    assert "sha256 no coincide" in captured.out

    missing_dir = tmp_path / "missing"
    missing_dir.mkdir()
    assert builder.verify_dataset(missing_dir) == 1


def test_leakage_report_detects_text_and_family_collisions(tmp_path: Path) -> None:
    builder.build_dataset(tmp_path)
    rows_by_split = _load_split_rows(tmp_path)
    train_row = rows_by_split["train"][0]
    test_row = rows_by_split["test"][0]
    test_row["text"] = train_row["text"]
    test_row["adversarial_family"] = train_row["adversarial_family"]

    report = builder._leakage_report(rows_by_split)

    assert report["exact_text_collisions"] >= 1
    assert report["normalized_text_collisions"] >= 1
    assert report["family_cross_split"] >= 1
