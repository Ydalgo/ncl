# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Pruebas unitarias para el revisor interactivo en español."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

RAIZ_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(RAIZ_SCRIPTS))

import review_queue_cli as cli  # noqa: E402

pytestmark = pytest.mark.unit


def test_resolver_eleccion_y_exportacion_csv(tmp_path: Path) -> None:
    assert cli._resolver_eleccion("", "ordenar") == ("guardar", "ordenar")
    assert cli._resolver_eleccion("11", "ordenar") == ("guardar", "prohibir")
    assert cli._resolver_eleccion("preguntar", "ordenar") == ("guardar", "preguntar")
    assert cli._resolver_eleccion("a", "ordenar") == ("ambigua", "ambigua")
    assert cli._resolver_eleccion("s", "ordenar") == ("saltar", "")
    assert cli._resolver_eleccion("q", "ordenar") == ("salir", "")
    assert cli._resolver_eleccion("99", "ordenar")[0] == "invalida"

    cola = tmp_path / "cola.jsonl"
    cola.write_text(
        json.dumps({"text": "No lo hagas", "predicted_intent": "prohibir", "action": "escalate", "confidence": 0.5, "entropy_norm": 0.6, "conflict_k": 0.4}, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    csv_out = tmp_path / "cola.csv"
    assert cli.exportar_csv(cola, csv_out) == 1
    assert "No lo hagas" in csv_out.read_text(encoding="utf-8-sig")
