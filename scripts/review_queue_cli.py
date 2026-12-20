#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Revisor interactivo en terminal para la cola de revisión humana de NCL.

Lee ``datos/cola_revision_gold.jsonl`` (local, fuera de Git) y guarda cada
decisión revisada en ``datos/gold_reviewed.jsonl`` de forma reanudable:
- ``Enter``: confirmar la intención sugerida como correcta (``gold``).
- ``1..14`` (o nombre de clase): asignar otra intención.
- ``a``: marcar como ambigua (no forzar una etiqueta dudosa).
- ``s``: saltar por ahora.
- ``q``: guardar y salir (la próxima vez continúa donde lo dejaste).

También incluye ``--export-csv`` por si prefieres revisar en Excel/LibreOffice.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RAIZ_REPOSITORIO = Path(__file__).resolve().parent.parent
RUTA_COLA_DEFECTO = RAIZ_REPOSITORIO / "datos" / "cola_revision_gold.jsonl"
RUTA_REVISADOS_DEFECTO = RAIZ_REPOSITORIO / "datos" / "gold_reviewed.jsonl"

CLASES_INTENCION: tuple[tuple[str, str], ...] = (
    ("aceptar", "dar el visto bueno o estar de acuerdo"),
    ("autorizar", "conceder permiso para hacer algo"),
    ("corregir", "rectificar una instrucción anterior"),
    ("delegar", "encargar la tarea a otra persona"),
    ("evaluar", "opinar o valorar un resultado"),
    ("expresar_deseo", "expresar un deseo o preferencia personal"),
    ("informar", "comunicar un hecho o dato"),
    ("ordenar", "dar una orden directa o imperativa"),
    ("posponer", "aplazar algo para más tarde"),
    ("preguntar", "pedir información o hacer una pregunta"),
    ("prohibir", "impedir o prohibir una acción"),
    ("rechazar", "negarse a una propuesta"),
    ("solicitar", "pedir algo con cortesía o como petición"),
    ("sugerir", "proponer una alternativa o idea"),
)


def cargar_jsonl(ruta: Path) -> list[dict[str, Any]]:
    """Carga líneas JSONL válidas desde un fichero local."""
    if not ruta.exists():
        return []
    return [
        json.loads(linea)
        for linea in ruta.read_text(encoding="utf-8").splitlines()
        if linea.strip()
    ]


def guardar_revision(registro: dict[str, Any], ruta_salida: Path) -> None:
    """Añade una revisión humana confirmada al JSONL local."""
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    with ruta_salida.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(registro, ensure_ascii=False) + "\n")


def exportar_csv(ruta_cola: Path, ruta_csv: Path) -> int:
    """Exporta la cola pendiente a CSV UTF-8 con BOM (compatible con Excel)."""
    pendientes = cargar_jsonl(ruta_cola)
    ruta_csv.parent.mkdir(parents=True, exist_ok=True)
    campos = [
        "text",
        "predicted_intent",
        "gold_intent_group",
        "action",
        "confidence",
        "entropy_norm",
        "conflict_k",
        "ambigua",
    ]
    with ruta_csv.open("w", encoding="utf-8-sig", newline="") as fh:
        escritor = csv.DictWriter(fh, fieldnames=campos)
        escritor.writeheader()
        for fila in pendientes:
            escritor.writerow(
                {
                    "text": fila.get("text", ""),
                    "predicted_intent": fila.get("predicted_intent", ""),
                    "gold_intent_group": "",
                    "action": fila.get("action", ""),
                    "confidence": fila.get("confidence", ""),
                    "entropy_norm": fila.get("entropy_norm", ""),
                    "conflict_k": fila.get("conflict_k", ""),
                    "ambigua": "",
                }
            )
    return len(pendientes)


def _resolver_eleccion(entrada: str, sugerida: str) -> tuple[str | None, str]:
    """Interpreta la respuesta del revisor y devuelve ``(accion, etiqueta)``."""
    limpia = entrada.strip().lower()
    if limpia == "":
        return ("guardar", sugerida)
    if limpia == "q":
        return ("salir", "")
    if limpia == "s":
        return ("saltar", "")
    if limpia == "a":
        return ("ambigua", "ambigua")
    if limpia.isdigit():
        idx = int(limpia) - 1
        if 0 <= idx < len(CLASES_INTENCION):
            return ("guardar", CLASES_INTENCION[idx][0])
        return ("invalida", "")
    nombres = {nombre for nombre, _ in CLASES_INTENCION}
    if limpia in nombres:
        return ("guardar", limpia)
    return ("invalida", "")


CONTEXTO_ESCENARIO = (
    "Escenario (juego de roles): Tú eres quien RECIBE este mensaje "
    "(un asistente o persona que escucha/lee) y alguien te lo dice a ti "
    "en una conversación cotidiana o de trabajo. "
    "Pregúntate: «¿Qué pretende que haga o que entienda yo con esta frase?»"
)

PERFILES_REVISOR: tuple[tuple[str, str, str], ...] = (
    ("revisor_a", "Perfil A", "lectura directa / literal"),
    ("revisor_b", "Perfil B", "lectura social / pragmática"),
    ("revisor_c", "Perfil C", "lectura joven / en aprendizaje"),
)


def _seleccionar_perfil() -> dict[str, str]:
    """Pregunta al inicio qué perfil ejecuta la revisión (sin datos personales en Git)."""
    print("=== Selección de perfil de revisor ===")
    for idx, (_pid, nombre, estilo) in enumerate(PERFILES_REVISOR, 1):
        print(f"  {idx}. {nombre} ({estilo})")
    print("  [Enter] Perfil A | o escribe un alias corto propio")
    try:
        resp = input("¿Quién revisa ahora? [1/2/3/alias]: ").strip()
    except (EOFError, KeyboardInterrupt):
        resp = "1"
    if resp == "" or resp == "1":
        pid, nombre, estilo = PERFILES_REVISOR[0]
        return {"id": pid, "nombre": nombre, "estilo": estilo}
    if resp == "2":
        pid, nombre, estilo = PERFILES_REVISOR[1]
        return {"id": pid, "nombre": nombre, "estilo": estilo}
    if resp == "3":
        pid, nombre, estilo = PERFILES_REVISOR[2]
        return {"id": pid, "nombre": nombre, "estilo": estilo}
    alias = resp.lower().replace(" ", "_")
    return {"id": alias, "nombre": resp, "estilo": "personalizado"}


def _limpiar_pantalla() -> None:
    """Limpia la terminal para mantener siempre visible la ayuda."""
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def _mostrar_menu_clases() -> None:
    print(f"\n{CONTEXTO_ESCENARIO}\n")
    print("Clases disponibles:")
    for idx, (nombre, descripcion) in enumerate(CLASES_INTENCION, 1):
        print(f"  {idx:2d}. {nombre:<15} — {descripcion}")
    print("\nAtajos:")
    print("  [Enter] Confirmar la intención sugerida por NCL como correcta (gold)")
    print("  [1-14]  Corregir asignando el número o nombre de otra clase")
    print("  [a]     Marcar como ambigua (si admite dos interpretaciones razonables)")
    print("  [s]     Saltar esta frase por ahora (no se guarda, sigue pendiente)")
    print("  [q]     Guardar progreso y salir (se reanuda donde lo dejaste)\n")


def ejecutar_revision(
    ruta_cola: Path,
    ruta_salida: Path,
    perfil: dict[str, str] | None = None,
) -> int:
    """Inicia la sesión interactiva de revisión humana en terminal."""
    cola = cargar_jsonl(ruta_cola)
    if not cola:
        print(f"No hay frases en {ruta_cola}.")
        return 0
    if perfil is None:
        perfil = _seleccionar_perfil()
    revisor_id = perfil["id"]

    # Cada perfil revisa la cola completa sin pisar las respuestas de otros revisores
    ya_revisadas = {
        str(r.get("text", "")).strip()
        for r in cargar_jsonl(ruta_salida)
        if r.get("annotator_id", "revisor_a") == revisor_id
    }
    pendientes = [f for f in cola if str(f.get("text", "")).strip() not in ya_revisadas]
    if not pendientes:
        print(f"Todas las frases de la cola ya están revisadas por '{perfil['nombre']}'.")
        return 0

    guardadas = 0
    ultimo_mensaje = ""
    for numero, fila in enumerate(pendientes, 1):
        texto = str(fila.get("text", "")).strip()
        sugerida = str(fila.get("predicted_intent", ""))
        conf = fila.get("confidence", "")
        conflicto = fila.get("conflict_k", "")
        accion_ncl = fila.get("action", "")

        _limpiar_pantalla()
        print("=== Revisor humano NCL (progreso guardado en cada frase) ===")
        print(f"Perfil activo: {perfil['nombre']} ({perfil['estilo']}) | id={revisor_id}")
        print(f"Pendientes: {len(pendientes) - numero + 1} | Revisadas en sesión: {guardadas} | Total previo: {len(ya_revisadas)}")
        if ultimo_mensaje:
            print(f"Última acción: {ultimo_mensaje}")
        print("-" * 72)
        _mostrar_menu_clases()
        print("-" * 72)
        print(f"[{numero}/{len(pendientes)}]  Mensaje que recibes: \"{texto}\"")
        print(f"  Sugerida por NCL: {sugerida}  |  decisión={accion_ncl}  confianza={conf}  conflicto={conflicto}")

        while True:
            try:
                respuesta = input("Tu elección ([Enter]/1-14/a/s/q): ")
            except (EOFError, KeyboardInterrupt):
                respuesta = "q"
            accion, etiqueta = _resolver_eleccion(respuesta, sugerida)
            if accion == "invalida":
                print("  Opción no válida. Usa Enter, un número de 1 a 14, a, s o q.")
                continue
            if accion == "salir":
                print(f"\nGuardado. Revisadas en esta sesión: {guardadas}.")
                return 0
            if accion == "saltar":
                ultimo_mensaje = "frase saltada (queda pendiente)"
                break
            registro = {
                "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                "annotator_id": revisor_id,
                "annotator_style": perfil["estilo"],
                "text": texto,
                "intent_group": etiqueta,
                "predicted_intent": sugerida,
                "was_corrected": etiqueta != sugerida if accion == "guardar" else None,
                "ambiguous": accion == "ambigua",
                "annotation_status": "gold_human_reviewed",
                "needs_human_review": False,
                "source_action": accion_ncl,
                "source_confidence": conf,
                "source_conflict_k": conflicto,
            }
            guardar_revision(registro, ruta_salida)
            guardadas += 1
            ultimo_mensaje = f"guardada como '{etiqueta}'"
            break

    print(f"\nSesión completada. Revisadas en esta sesión: {guardadas}.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Revisor interactivo en español para la cola de aprendizaje activo de NCL."
    )
    parser.add_argument("--cola", type=Path, default=RUTA_COLA_DEFECTO, help="Ruta del JSONL de cola")
    parser.add_argument("--salida", type=Path, default=RUTA_REVISADOS_DEFECTO, help="Ruta del JSONL revisado")
    parser.add_argument("--exportar-csv", type=Path, default=None, help="Exportar cola a CSV en esta ruta")
    args = parser.parse_args()

    if args.exportar_csv is not None:
        total = exportar_csv(args.cola, args.exportar_csv)
        print(f"Exportadas {total} frases a {args.exportar_csv}")
        return 0
    return ejecutar_revision(args.cola, args.salida)


if __name__ == "__main__":
    sys.exit(main())
