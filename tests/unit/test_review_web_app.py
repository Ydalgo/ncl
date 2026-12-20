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
    assert len(st_a["reviewed_items"]) == 1
    assert st_a["reviewed_items"][0]["saved_intent"] == "ordenar"
    assert st_a["reviewed_items"][0]["saved_secondary"] == []


def test_actualizar_o_guardar_revision_en_sitio_sin_duplicar(tmp_path: Path) -> None:
    salida = tmp_path / "gold.jsonl"
    # Registro antiguo de perfil_a sin annotator_id + registro de perfil_b
    salida.write_text(
        "\n".join(
            [
                json.dumps({"text": "Frase 1", "intent_group": "ordenar"}),
                json.dumps({"text": "Frase 1", "annotator_id": "perfil_b", "intent_group": "preguntar"}),
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    # Actualiza Frase 1 de perfil_a añadiendo secundarias
    actualizado = web._actualizar_o_guardar_revision(
        {
            "text": "Frase 1",
            "annotator_id": "perfil_a",
            "intent_group": "solicitar",
            "secondary_intents": ["preguntar"],
        },
        salida,
    )
    assert actualizado is True

    # Añade Frase 2 nueva para perfil_a
    actualizado2 = web._actualizar_o_guardar_revision(
        {
            "text": "Frase 2",
            "annotator_id": "perfil_a",
            "intent_group": "informar",
            "secondary_intents": [],
        },
        salida,
    )
    assert actualizado2 is False

    filas = [json.loads(linea) for linea in salida.read_text(encoding="utf-8").splitlines() if linea.strip()]
    assert len(filas) == 3
    assert filas[0]["annotator_id"] == "perfil_a"
    assert filas[0]["intent_group"] == "solicitar"
    assert filas[0]["secondary_intents"] == ["preguntar"]
    assert filas[1]["annotator_id"] == "perfil_b"
    assert filas[1]["intent_group"] == "preguntar"
    assert filas[2]["text"] == "Frase 2"


def test_taxonomia_7_familias_y_14_iconos_unicos() -> None:
    tax = web.cargar_taxonomia()
    familias = tax["familias"]
    etiquetas = tax["etiquetas"]

    assert len(familias) == 7
    assert len(etiquetas) == 14
    ids_etiquetas = {e["id"] for e in etiquetas}
    assert ids_etiquetas == {nombre for nombre, _ in web.CLASES_INTENCION}

    iconos = [e["icono"] for e in etiquetas]
    assert len(iconos) == len(set(iconos)), "Los iconos deben ser unicos por etiqueta"

    cols = {f["id"]: f["columna"] for f in familias}
    izq = sum(1 for e in etiquetas if cols[e["familia"]] == "izquierda")
    der = sum(1 for e in etiquetas if cols[e["familia"]] == "derecha")
    assert izq == 7 and der == 7


def test_guardar_y_cargar_avatares_por_perfil(tmp_path: Path) -> None:
    ruta_perfiles = tmp_path / "perfiles_web.json"
    img = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="

    web._guardar_avatar("perfil_a", "user", img, ruta_perfiles)
    web._guardar_avatar("perfil_a", "self", img, ruta_perfiles)
    web._guardar_avatar("perfil_b", "user", img, ruta_perfiles)

    data = web._cargar_avatares(ruta_perfiles)
    assert data["perfil_a"]["avatar_user"] == img
    assert data["perfil_a"]["avatar_self"] == img
    assert data["perfil_b"]["avatar_user"] == img
    assert "avatar_self" not in data["perfil_b"]

    # Reset de un avatar con cadena vacía
    web._guardar_avatar("perfil_a", "self", "", ruta_perfiles)
    assert "avatar_self" not in web._cargar_avatares(ruta_perfiles)["perfil_a"]

    # Validación de formato no imagen
    with pytest.raises(ValueError):
        web._guardar_avatar("perfil_a", "user", "https://malicioso.example/x.png", ruta_perfiles)
