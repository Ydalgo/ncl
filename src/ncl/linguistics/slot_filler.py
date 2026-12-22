# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Extractor ligero de slots en español basado en rasgos de ventana y patrones
(inspirado conceptualmente en ``snips-nlu/default_configs/config_es.py``,
sin dependencias de redes neuronales ni CRF externo).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_TOKEN_RE = re.compile(r"\w+|[^\w\s]", re.UNICODE)
_ACTION_RE = re.compile(
    r"\b(env[ií]a|enviar|manda|mandar|cancela|cancelar|borra|borrar|elimina|eliminar|"
    r"reserva|reservar|busca|buscar|abre|abrir|muestra|mostrar|ens[eé][nñ]a|guarda|guardar|"
    r"crea|crear|actualiza|actualizar|cambia|cambiar|posp[oó]n|posponer|ejecuta|ejecutar|"
    r"prepara|preparar|revisa|revisar|escribe|escribir|comparte|compartir|llama|llamar)\b",
    re.IGNORECASE,
)
_RECIPIENT_RE = re.compile(r"\b(?:a|para)\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)?)")
_DATE_RE = re.compile(
    r"\b(hoy|ahora|ma[ñn]ana|pasado ma[ñn]ana|ayer|lunes|martes|mi[eé]rcoles|jueves|viernes|"
    r"s[aá]bado|domingo|esta tarde|esta noche|la pr[oó]xima semana|"
    r"el pr[oó]ximo [a-z]+|en \d+\s+(?:minutos?|horas?|d[ií]as?|semanas?)|"
    r"a las \d{1,2}(?::\d{2})?)\b",
    re.IGNORECASE,
)
_OBJECT_RE = re.compile(
    r"\b(?:el|la|los|las|un|una)\s+([a-zA-ZáéíóúñÁÉÍÓÚÑ0-9_-]+(?:\s+(?:de|del)\s+[a-zA-ZáéíóúñÁÉÍÓÚÑ0-9_-]+)?)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ExtractedSlot:
    """Argumento estructurado con posición exacta sobre el texto original."""

    slot_type: str
    value: str
    start: int
    end: int


def _token_shape(token: str) -> str:
    if token.isdigit():
        return "D" * min(len(token), 4)
    if token.isupper():
        return "X" * min(len(token), 4)
    if token[:1].isupper():
        return "Xx"
    if token.isalpha():
        return "x" * min(len(token), 4)
    return token


def extract_window_features(text: str, window: int = 2) -> list[dict[str, object]]:
    """Extrae rasgos de ventana por token (``ngram``, ``is_digit``, ``is_first``, ``is_last``, ``shape``)."""
    matches = list(_TOKEN_RE.finditer(text))
    tokens = [m.group(0) for m in matches]
    n = len(tokens)
    features: list[dict[str, object]] = []
    for i, tok in enumerate(tokens):
        row: dict[str, object] = {
            "token": tok,
            "is_digit": tok.isdigit(),
            "is_first": i == 0,
            "is_last": i == n - 1,
            "shape": _token_shape(tok),
        }
        for offset in range(-window, window + 1):
            if offset == 0:
                continue
            j = i + offset
            row[f"tok_{offset:+d}"] = tokens[j].lower() if 0 <= j < n else "<PAD>"
        features.append(row)
    return features


def extract_slots(text: str) -> list[ExtractedSlot]:
    """Extrae slots básicos ``{accion, objeto, destinatario, fecha}`` con offsets exactos."""
    slots: list[ExtractedSlot] = []
    for slot_type, pattern, group_idx in (
        ("fecha", _DATE_RE, 1),
        ("destinatario", _RECIPIENT_RE, 1),
        ("objeto", _OBJECT_RE, 1),
        ("accion", _ACTION_RE, 1),
    ):
        for m in pattern.finditer(text):
            val = m.group(group_idx).strip()
            start, end = m.span(group_idx)
            # Evitar marcar una fecha como objeto ("el lunes")
            if slot_type == "objeto" and any(
                s.slot_type == "fecha" and s.start <= start and end <= s.end for s in slots
            ):
                continue
            # Evitar marcar un sustantivo ya capturado como objeto ("la reserva") como acción
            if slot_type == "accion" and any(
                s.slot_type == "objeto" and s.start <= start and end <= s.end for s in slots
            ):
                continue
            slots.append(ExtractedSlot(slot_type=slot_type, value=val, start=start, end=end))
    slots.sort(key=lambda s: (s.start, s.end))
    return slots
