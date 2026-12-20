# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Pruebas unitarias para el panel web unificado NCL Laboratory."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAIZ_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(RAIZ_SCRIPTS))

import ncl_web_hub as hub  # noqa: E402

pytestmark = pytest.mark.unit


def test_hub_payload_and_live_analyzer() -> None:
    payload = hub.build_hub_payload()
    assert "sqlite" in payload
    assert "pruned" in payload
    assert "manifest_v03" in payload

    res = hub.analyze_live_text("No envíes el informe a María mañana")
    assert any(n["trigger"].lower() == "no" for n in res["negations"])
    assert any(s["slot_type"] == "destinatario" and s["value"] == "María" for s in res["slots"])
