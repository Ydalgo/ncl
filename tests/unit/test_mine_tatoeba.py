# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Tests unitarios para el minador reproducible de Tatoeba ES."""

from __future__ import annotations

from pathlib import Path

import mine_tatoeba_es as miner
import pytest

pytestmark = pytest.mark.unit


def test_mine_tatoeba_balances_phenomena_and_deduplicates(tmp_path: Path) -> None:
    tsv = tmp_path / "sample.tsv"
    tsv.write_text(
        "\n".join(
            [
                "1\tspa\tNo creo que debas ir mañana",
                "2\tspa\tNo creo que debas ir mañana",
                "3\tspa\tHazlo si está aprobado",
                "4\tspa\tpuedes hacerlo",
                "5\tspa\tCuando termine, avísame",
                "6\teng\tDo not include English rows",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    candidates, summary = miner.mine_tatoeba(tsv, per_phenomenon_limit=10, max_scan_lines=100)
    assert summary["mined_count"] == 4
    assert len(candidates) == 4
    assert summary["bucket_counts"]["negation"] >= 1
    assert summary["bucket_counts"]["condition_concessive"] >= 1
    assert summary["bucket_counts"]["modal_ambiguous"] >= 1
    assert summary["bucket_counts"]["temporal"] >= 1
    assert all(row["needs_human_review"] is True for row in candidates)
    assert len(summary["candidates_sha256"]) == 64
