# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Guarda automática CI: prohíbe subir datasets (raw/processed/blind) a Git."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
FORBIDDEN_SUFFIXES = (".jsonl", ".tsv", ".conllu", ".bz2", ".zip", ".tar.gz", ".parquet")

pytestmark = pytest.mark.unit


def _tracked_files() -> list[str]:
    proc = subprocess.run(
        ["git", "ls-files", "data/"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def test_no_raw_or_processed_dataset_files_tracked_in_git() -> None:
    tracked = _tracked_files()
    violations: list[str] = []
    for path in tracked:
        if path.startswith("data/raw/"):
            violations.append(path)
        elif "/blind/" in path:
            violations.append(path)
        elif path.startswith("data/processed/") and path.endswith(FORBIDDEN_SUFFIXES):
            violations.append(path)
    assert not violations, (
        "Se detectaron archivos de dataset rastreados en Git "
        f"(prohibido por AGENTS.md): {violations}"
    )


def test_gitignore_blocks_processed_jsonl_and_blind() -> None:
    sample_paths = [
        "data/processed/semantic_v0.2/all.jsonl",
        "data/processed/semantic_v0.2/train/data.jsonl",
        "data/processed/semantic_v0.2/blind/data.jsonl",
        "data/processed/semantic_v0.3/blind/data.jsonl",
        "data/processed/tatoeba_mined_v0.1/candidates.jsonl",
    ]
    for sample in sample_paths:
        proc = subprocess.run(
            ["git", "check-ignore", "-q", sample],
            cwd=REPO_ROOT,
            check=False,
        )
        assert proc.returncode == 0, f"{sample} NO está bloqueado por .gitignore"
