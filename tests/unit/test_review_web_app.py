# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Pruebas unitarias para la aplicación web local de revisión humana."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

RAIZ_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(RAIZ_SCRIPTS))

import review_web_app as web  # noqa: E402

pytestmark = pytest.mark.unit


def test_crear_estado_separa_perfiles_y_compatibilidad(tmp_path: Path) -> None:
    cola = tmp_path / "cola.jsonl"
    salida = tmp_path / "gold.jsonl"
    cola.write_text(
        "\n".join(
            [
                json.dumps({"text": "Frase 1", "predicted_intent": "ordenar"}),
                json.dumps({"text": "Frase 2", "predicted_intent": "preguntar"}),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    # Una revisión antigua sin annotator_id cuenta para perfil_a pero no para perfil_b
    salida.write_text(
        json.dumps({"text": "Frase 1", "intent_group": "ordenar"}) + "\n",
        encoding="utf-8",
    )

    st_a = web._crear_estado(cola, salida, "perfil_a")
    st_b = web._crear_estado(cola, salida, "perfil_b")

    assert st_a["reviewed_count"] == 1
    assert len(st_a["pending"]) == 1
    assert st_b["reviewed_count"] == 0
    assert len(st_b["pending"]) == 2
    assert [p["nombre"] for p in st_a["profiles"]] == ["Hombre (A)", "Mujer (B)", "Niño (C)"]
