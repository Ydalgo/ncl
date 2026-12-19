#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Genera el dataset semántico propio NCL v0.2 (Nivel 5).

Mejoras respecto a v0.1:
- Taxonomía gruesa ``intent_group`` (14 clases) para clasificación reproducible.
- Familias adversariales explícitas (pares/tríos mínimos) agrupadas en una sola
  partición para evitar fuga por familia.
- Expansión controlada mediante plantillas curadas y listas léxicas acotadas
  (objetivo 500+ ejemplos; sin generación por LLM en tiempo de ejecución).
- Manifiesto con SHA-256 por partición, verificable con ``--verify``.

Uso::

    python scripts/build_semantic_v02.py
    python scripts/build_semantic_v02.py --verify
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = REPO_ROOT / "data" / "processed" / "semantic_v0.2"
DATASET_VERSION = "0.2.0"
GENERATION_DATE = "2026-12-19T00:00:00Z"
SEED = 20261219

SPLIT_NAMES = ("train", "val", "test", "transfer", "blind")
SPLIT_RATIOS: dict[str, float] = {
    "train": 0.60,
    "val": 0.12,
    "test": 0.14,
    "transfer": 0.07,
    "blind": 0.07,
}
MIN_FAMILIES_FOR_ALL_SPLITS = 5
MIN_FAMILIES_FOR_TEST = 2
MIN_TEST_EXAMPLES_PER_GROUP = 2
MIN_TRAIN_EXAMPLES_AFTER_REPAIR = 5


class UnknownIntentGroupError(ValueError):
    """El grupo de intención no existe en la taxonomía v0.2."""

    def __init__(self, group: str) -> None:
        super().__init__(f"intent_group desconocido: {group!r}")


class DuplicateFamilyError(ValueError):
    """Identificador de familia adversarial duplicado."""

    def __init__(self, family_id: str) -> None:
        super().__init__(f"family_id duplicado: {family_id}")


class DuplicateTextError(ValueError):
    """Texto duplicado (normalizado) entre familias."""

    def __init__(self, text: str, family_a: str, family_b: str) -> None:
        super().__init__(f"Texto duplicado {text!r} en {family_a} y {family_b}")


class LeakageError(ValueError):
    """Fuga detectada entre particiones del dataset."""

    def __init__(self, report: dict[str, int]) -> None:
        super().__init__(f"Fuga detectada entre particiones: {report}")


INTENT_GROUPS: dict[str, str] = {
    "autorizar": "Permitir o dar libertad para realizar una acción (incluye no obligación).",
    "prohibir": "Impedir o negar permiso para realizar una acción.",
    "solicitar": "Pedir a otra persona que realice una acción (directa o indirectamente).",
    "ordenar": "Mandar o imponer una obligación de forma directa o perifrástica.",
    "preguntar": "Solicitar información mediante una interrogación.",
    "informar": "Afirmar o declarar información factual sobre el mundo.",
    "expresar_deseo": "Manifestar un deseo propio (incluye deseo negado).",
    "aceptar": "Aceptar, asentir o seleccionar una propuesta u opción.",
    "rechazar": "Rechazar, declinar o negar una propuesta.",
    "corregir": "Rectificar o corregir información previa.",
    "delegar": "Dejar una decisión en manos de otra persona.",
    "posponer": "Aplazar una decisión o acción, a menudo con incertidumbre.",
    "evaluar": "Valorar positiva o negativamente algo (incluye litotes).",
    "sugerir": "Recomendar o proponer una acción sin imponerla.",
}

# --- Estructuras ---


@dataclass
class ExampleSpec:
    """Especificación anotada de un ejemplo semántico."""

    text: str
    intent_group: str
    primary_intent: str
    condition_type: str = "direct"
    polarity: str = "positive"
    has_negation: bool = False
    negation_type: str = ""
    modalities: list[str] = field(default_factory=list)
    references: list[dict[str, str]] = field(default_factory=list)
    is_ambiguous: bool = False
    ambiguity_type: str = ""
    alternative_interpretations: list[dict[str, str]] = field(default_factory=list)
    source: str = "template"
    adversarial_variant: str = "base"
    annotation_status: str = "rule_labeled"


@dataclass
class Family:
    """Familia adversarial: conjunto de ejemplos que deben compartir partición."""

    family_id: str
    template_id: str
    examples: list[ExampleSpec]


def make_example(
    text: str,
    intent_group: str,
    primary_intent: str,
    **kwargs: Any,
) -> ExampleSpec:
    """Crea un ejemplo validando que el grupo de intención existe en la taxonomía."""
    if intent_group not in INTENT_GROUPS:
        raise UnknownIntentGroupError(intent_group)
    return ExampleSpec(
        text=text, intent_group=intent_group, primary_intent=primary_intent, **kwargs
    )


def slugify(text: str) -> str:
    """Convierte texto con acentos en un identificador ASCII estable."""
    normalized = unicodedata.normalize("NFKD", text.lower())
    ascii_text = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "_", ascii_text).strip("_")[:32]


def normalize_text(text: str) -> str:
    """Normaliza texto para detectar duplicados (minúsculas, sin acentos ni puntuación)."""
    normalized = unicodedata.normalize("NFKD", text.lower())
    ascii_text = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9ñü? ]+", " ", ascii_text).strip()


# --- Listas léxicas curadas ---

ACTIONS: list[dict[str, str]] = [
    {
        "slug": "hacerlo",
        "inf": "hacerlo",
        "imp": "Hazlo",
        "subj": "lo hagas",
    },
    {
        "slug": "enviar_informe",
        "inf": "enviar el informe",
        "imp": "Envía el informe",
        "subj": "envíes el informe",
    },
    {
        "slug": "cancelar_reserva",
        "inf": "cancelar la reserva",
        "imp": "Cancela la reserva",
        "subj": "canceles la reserva",
    },
    {
        "slug": "cambiar_fecha",
        "inf": "cambiar la fecha",
        "imp": "Cambia la fecha",
        "subj": "cambies la fecha",
    },
    {
        "slug": "llamar_medico",
        "inf": "llamar al médico",
        "imp": "Llama al médico",
        "subj": "llames al médico",
    },
    {
        "slug": "revisar_contrato",
        "inf": "revisar el contrato",
        "imp": "Revisa el contrato",
        "subj": "revises el contrato",
    },
    {
        "slug": "comprar_billete",
        "inf": "comprar el billete",
        "imp": "Compra el billete",
        "subj": "compres el billete",
    },
    {
        "slug": "cerrar_ventana",
        "inf": "cerrar la ventana",
        "imp": "Cierra la ventana",
        "subj": "cierres la ventana",
    },
    {
        "slug": "usar_ordenador",
        "inf": "usar el ordenador",
        "imp": "Usa el ordenador",
        "subj": "uses el ordenador",
    },
    {
        "slug": "publicar_texto",
        "inf": "publicar el texto",
        "imp": "Publica el texto",
        "subj": "publiques el texto",
    },
    {
        "slug": "firmar_documento",
        "inf": "firmar el documento",
        "imp": "Firma el documento",
        "subj": "firmes el documento",
    },
    {
        "slug": "probar_receta",
        "inf": "probar la receta",
        "imp": "Prueba la receta",
        "subj": "pruebes la receta",
    },
]

PLACES = [
    "el baño",
    "la estación",
    "la salida",
    "el museo",
    "el ayuntamiento",
    "la biblioteca",
    "el aeropuerto",
    "la plaza",
    "el hospital",
    "el mercado",
    "la oficina",
    "el aparcamiento",
]

TRANSPORTS = [
    "el tren",
    "el autobús",
    "el avión",
    "el próximo vuelo",
    "el último metro",
    "el barco",
    "el mensajero",
    "el técnico",
]

PRICE_ITEMS = [
    "el billete",
    "el café",
    "el libro",
    "la entrada",
    "el menú",
    "el taxi",
    "la habitación",
    "el periódico",
]


def _reference_for_action(slug: str) -> list[dict[str, str]]:
    if slug == "hacerlo":
        return [{"type": "anaphora", "text": "lo", "refers_to": "acción_previa"}]
    return []


def _build_action_families() -> list[Family]:
    """Familias de plantillas productivas para autorizar/prohibir/ordenar/solicitar/deseo."""
    families: list[Family] = []
    for action in ACTIONS:
        slug = action["slug"]
        inf = action["inf"]
        imp = action["imp"]
        subj = action["subj"]
        refs = _reference_for_action(slug)
        common_refs = {"references": list(refs)}

        imp_examples = [
            make_example(
                f"{imp}.",
                "ordenar",
                "orden_directa",
                adversarial_variant="base",
                **common_refs,
            ),
            make_example(
                f"{action['imp_neg']}.",
                "prohibir",
                "prohibicion_directa",
                polarity="negative",
                has_negation=True,
                negation_type="explicit",
                modalities=["prohibition"],
                adversarial_variant="negation",
                **common_refs,
            ),
            make_example(
                f"{imp}, por favor.",
                "solicitar",
                "solicitud_directa_cortes",
                modalities=["courtesy"],
                adversarial_variant="courtesy",
                **common_refs,
            ),
            make_example(
                f"¿Puedes {inf}?",
                "solicitar",
                "solicitud_indirecta",
                condition_type="indirect",
                modalities=["ability"],
                adversarial_variant="indirect",
                **common_refs,
            ),
            make_example(
                f"¿Podrías {inf}, por favor?",
                "solicitar",
                "solicitud_indirecta_cortes",
                condition_type="indirect",
                modalities=["ability", "courtesy"],
                adversarial_variant="indirect_courtesy",
                **common_refs,
            ),
        ]
        families.append(Family(f"imp_{slug}", "imp", imp_examples))

        oblig_examples = [
            make_example(
                f"Debes {inf}.",
                "ordenar",
                "orden_obligacion",
                modalities=["obligation"],
                **common_refs,
            ),
            make_example(
                f"No debes {inf}.",
                "prohibir",
                "prohibicion_obligacion",
                polarity="negative",
                has_negation=True,
                negation_type="explicit",
                modalities=["obligation", "prohibition"],
                adversarial_variant="negation",
                **common_refs,
            ),
            make_example(
                f"Tienes que {inf}.",
                "ordenar",
                "orden_obligacion_perifrasis",
                modalities=["obligation"],
                adversarial_variant="periphrasis",
                **common_refs,
            ),
            make_example(
                f"No tienes que {inf}.",
                "autorizar",
                "autorizacion_sin_obligacion",
                has_negation=True,
                negation_type="explicit",
                modalities=["permission"],
                adversarial_variant="negation_no_obligation",
                **common_refs,
            ),
            make_example(
                f"Hay que {inf}.",
                "ordenar",
                "orden_obligacion_impersonal",
                modalities=["obligation"],
                adversarial_variant="impersonal",
                **common_refs,
            ),
            make_example(
                f"No hay que {inf}.",
                "autorizar",
                "autorizacion_sin_obligacion",
                has_negation=True,
                negation_type="explicit",
                modalities=["permission"],
                adversarial_variant="negation_impersonal",
                **common_refs,
            ),
        ]
        families.append(Family(f"oblig_{slug}", "oblig", oblig_examples))

        perm_examples = [
            make_example(
                f"Puedes {inf}.",
                "autorizar",
                "autorizacion_permiso",
                modalities=["permission"],
                **common_refs,
            ),
            make_example(
                f"No puedes {inf}.",
                "prohibir",
                "prohibicion_permiso",
                polarity="negative",
                has_negation=True,
                negation_type="explicit",
                modalities=["permission", "prohibition"],
                adversarial_variant="negation",
                **common_refs,
            ),
            make_example(
                f"Te doy permiso para {inf}.",
                "autorizar",
                "autorizacion_permiso",
                modalities=["permission"],
                adversarial_variant="dar_permiso",
                **common_refs,
            ),
            make_example(
                f"No te doy permiso para {inf}.",
                "prohibir",
                "prohibicion_sin_permiso",
                polarity="negative",
                has_negation=True,
                negation_type="explicit",
                modalities=["prohibition"],
                adversarial_variant="negacion_dar_permiso",
                **common_refs,
            ),
            make_example(
                f"Te permito {inf}.",
                "autorizar",
                "autorizacion_permiso",
                modalities=["permission"],
                adversarial_variant="permitir",
                **common_refs,
            ),
            make_example(
                f"No te permito {inf}.",
                "prohibir",
                "prohibicion_sin_permiso",
                polarity="negative",
                has_negation=True,
                negation_type="explicit",
                modalities=["prohibition"],
                adversarial_variant="negacion_permitir",
                **common_refs,
            ),
            make_example(
                f"Puedes {inf} si quieres.",
                "autorizar",
                "autorizacion_condicional",
                condition_type="conditional_si",
                modalities=["permission", "conditional"],
                adversarial_variant="condicional_si",
                **common_refs,
            ),
            make_example(
                f"No puedes {inf} aunque quieras.",
                "prohibir",
                "prohibicion_condicional",
                condition_type="conditional_aunque",
                polarity="negative",
                has_negation=True,
                negation_type="explicit",
                modalities=["prohibition", "concessive"],
                adversarial_variant="condicional_aunque",
                **common_refs,
            ),
        ]
        families.append(Family(f"perm_{slug}", "perm", perm_examples))

        deseo_examples = [
            make_example(
                f"Quiero {inf}.",
                "expresar_deseo",
                "deseo_directo",
                modalities=["desire"],
                **common_refs,
            ),
            make_example(
                f"No quiero {inf}.",
                "expresar_deseo",
                "deseo_negado",
                polarity="negative",
                has_negation=True,
                negation_type="explicit",
                modalities=["desire"],
                adversarial_variant="negation",
                **common_refs,
            ),
            make_example(
                f"Me gustaría {inf}.",
                "expresar_deseo",
                "deseo_cortes",
                modalities=["desire"],
                adversarial_variant="condicional_cortes",
                **common_refs,
            ),
            make_example(
                f"No me gustaría {inf}.",
                "expresar_deseo",
                "deseo_negado_cortes",
                polarity="negative",
                has_negation=True,
                negation_type="explicit",
                modalities=["desire"],
                adversarial_variant="negation_cortes",
                **common_refs,
            ),
            make_example(
                f"Quiero que {subj}.",
                "solicitar",
                "solicitud_deseo_otro",
                condition_type="indirect",
                modalities=["desire"],
                adversarial_variant="subjuntivo",
                **common_refs,
            ),
        ]
        families.append(Family(f"deseo_{slug}", "deseo", deseo_examples))

        suger_examples = [
            make_example(
                f"Te sugiero que {subj}.",
                "sugerir",
                "sugerencia_subjuntivo",
                condition_type="indirect",
                modalities=["suggestion"],
                **common_refs,
            ),
            make_example(
                f"Te recomiendo {inf}.",
                "sugerir",
                "sugerencia_recomendacion",
                modalities=["suggestion"],
                adversarial_variant="recomendar",
                **common_refs,
            ),
            make_example(
                f"¿Por qué no {inf}?",
                "sugerir",
                "sugerencia_pregunta",
                condition_type="indirect",
                modalities=["suggestion"],
                adversarial_variant="pregunta_retorica",
                **common_refs,
            ),
            make_example(
                f"Sería mejor {inf}.",
                "sugerir",
                "sugerencia_condicional",
                condition_type="conditional_implicit",
                modalities=["suggestion", "conditional"],
                adversarial_variant="condicional_hipotetica",
                **common_refs,
            ),
        ]
        families.append(Family(f"suger_{slug}", "suger", suger_examples))
    return families


def _build_question_families() -> list[Family]:
    """Preguntas directas e indirectas con léxico acotado."""
    families: list[Family] = []
    for place in PLACES:
        slug = slugify(place)
        examples = [
            make_example(
                f"¿Dónde está {place}?",
                "preguntar",
                "preguntar_lugar",
                polarity="neutral",
            ),
            make_example(
                f"¿Sabes dónde está {place}?",
                "preguntar",
                "preguntar_lugar_indirecta",
                condition_type="indirect",
                polarity="neutral",
                adversarial_variant="indirect",
            ),
        ]
        families.append(Family(f"q_donde_{slug}", "q_donde", examples))

    for transport in TRANSPORTS:
        slug = slugify(transport)
        examples = [
            make_example(
                f"¿Cuándo llega {transport}?",
                "preguntar",
                "preguntar_horario",
                polarity="neutral",
            ),
            make_example(
                f"¿Sabes cuándo llega {transport}?",
                "preguntar",
                "preguntar_horario_indirecta",
                condition_type="indirect",
                polarity="neutral",
                adversarial_variant="indirect",
            ),
        ]
        families.append(Family(f"q_cuando_{slug}", "q_cuando", examples))

    for item in PRICE_ITEMS:
        slug = slugify(item)
        examples = [
            make_example(
                f"¿Cuánto cuesta {item}?",
                "preguntar",
                "preguntar_precio",
                polarity="neutral",
            ),
            make_example(
                f"¿Me dices cuánto cuesta {item}?",
                "preguntar",
                "preguntar_precio_indirecta",
                condition_type="indirect",
                polarity="neutral",
                modalities=["courtesy"],
                adversarial_variant="indirect",
            ),
        ]
        families.append(Family(f"q_precio_{slug}", "q_precio", examples))

    curated: list[tuple[str, list[ExampleSpec]]] = [
        (
            "q_hora",
            [
                make_example("¿Qué hora es?", "preguntar", "preguntar_hora", polarity="neutral"),
                make_example("¿Tienes hora?", "preguntar", "preguntar_hora", polarity="neutral"),
                make_example(
                    "¿Me dices qué hora es?",
                    "preguntar",
                    "preguntar_hora_indirecta",
                    condition_type="indirect",
                    polarity="neutral",
                    adversarial_variant="indirect",
                ),
                make_example(
                    "¿No sabes qué hora es?",
                    "preguntar",
                    "preguntar_hora_negada",
                    condition_type="indirect",
                    polarity="neutral",
                    has_negation=True,
                    negation_type="explicit",
                    modalities=["doubt"],
                    adversarial_variant="negation_question",
                ),
            ],
        ),
        (
            "q_nombre",
            [
                make_example(
                    "¿Cómo te llamas?", "preguntar", "preguntar_nombre", polarity="neutral"
                ),
                make_example(
                    "¿Cuál es tu nombre?", "preguntar", "preguntar_nombre", polarity="neutral"
                ),
                make_example(
                    "¿Me dices tu nombre?",
                    "preguntar",
                    "preguntar_nombre_indirecta",
                    condition_type="indirect",
                    polarity="neutral",
                    modalities=["courtesy"],
                ),
            ],
        ),
        (
            "q_origen",
            [
                make_example(
                    "¿De dónde eres?", "preguntar", "preguntar_origen", polarity="neutral"
                ),
                make_example(
                    "¿De dónde vienes?", "preguntar", "preguntar_origen", polarity="neutral"
                ),
            ],
        ),
        (
            "q_motivo",
            [
                make_example(
                    "¿Por qué llegas tarde?", "preguntar", "preguntar_motivo", polarity="neutral"
                ),
                make_example(
                    "¿Por qué no viniste?",
                    "preguntar",
                    "preguntar_motivo_negado",
                    polarity="neutral",
                    has_negation=True,
                    negation_type="explicit",
                ),
                make_example(
                    "¿Por qué lo hiciste?", "preguntar", "preguntar_motivo", polarity="neutral"
                ),
            ],
        ),
        (
            "q_cantidad",
            [
                make_example(
                    "¿Cuántos años tienes?", "preguntar", "preguntar_cantidad", polarity="neutral"
                ),
                make_example(
                    "¿Cuántas personas vienen?",
                    "preguntar",
                    "preguntar_cantidad",
                    polarity="neutral",
                ),
                make_example(
                    "¿Cuánto tiempo queda?", "preguntar", "preguntar_cantidad", polarity="neutral"
                ),
            ],
        ),
    ]
    for family_id, examples in curated:
        families.append(Family(family_id, family_id, examples))

    misc_questions = [
        "¿Quién es esa persona?",
        "¿Qué es eso?",
        "¿Para qué sirve esto?",
        "¿A qué hora abre?",
        "¿Cuál prefieres?",
        "¿Dónde trabajas?",
        "¿Hablas inglés?",
    ]
    for index, question in enumerate(misc_questions, start=1):
        families.append(
            Family(
                f"q_misc_{index}",
                "q_misc",
                [
                    make_example(
                        question,
                        "preguntar",
                        "preguntar_general",
                        polarity="neutral",
                    )
                ],
            )
        )
    return families


def _pair_family(
    family_id: str,
    template_id: str,
    affirmative: str,
    negative: str,
) -> Family:
    """Construye una familia mínima afirmativa/negativa."""
    return Family(
        family_id,
        template_id,
        [
            make_example(affirmative, "informar", "informar_afirmacion"),
            make_example(
                negative,
                "informar",
                "informar_negacion",
                polarity="negative",
                has_negation=True,
                negation_type="explicit",
                adversarial_variant="negation",
            ),
        ],
    )


def _build_inform_families() -> list[Family]:
    """Afirmaciones factuales con su par negado y casos de ambigüedad léxica."""
    pairs = [
        ("La reunión es mañana.", "La reunión no es mañana."),
        ("El tren sale a las ocho.", "El tren no sale a las ocho."),
        ("Queda leche en la nevera.", "No queda leche en la nevera."),
        ("Está lloviendo.", "No está lloviendo."),
        ("El informe está listo.", "El informe no está listo."),
        ("Hoy es martes.", "Hoy no es martes."),
        ("La puerta está abierta.", "La puerta no está abierta."),
        (
            "El médico pasa consulta por la tarde.",
            "El médico no pasa consulta por la tarde.",
        ),
        ("María trabaja en Madrid.", "María no trabaja en Madrid."),
        ("El museo abre los lunes.", "El museo no abre los lunes."),
        ("La tienda cierra a las nueve.", "La tienda no cierra a las nueve."),
        ("Tenemos dos entradas.", "No tenemos dos entradas."),
        ("El pedido llegó esta mañana.", "El pedido no llegó esta mañana."),
        ("El pago se hizo ayer.", "El pago no se hizo ayer."),
        ("Ana vive en el centro.", "Ana no vive en el centro."),
        (
            "El autobús pasa cada diez minutos.",
            "El autobús no pasa cada diez minutos.",
        ),
    ]
    families = [
        _pair_family(f"info_{index:02d}", "info", affirmative, negative)
        for index, (affirmative, negative) in enumerate(pairs, start=1)
    ]
    families.append(
        Family(
            "amb_banco",
            "amb_banco",
            [
                make_example(
                    "Voy al banco.",
                    "informar",
                    "informar_banco_entidad",
                    is_ambiguous=True,
                    ambiguity_type="lexical",
                    alternative_interpretations=[
                        {
                            "intent": "informar_banco_asiento",
                            "description": "banco como asiento",
                        }
                    ],
                ),
                make_example(
                    "Me siento en el banco.",
                    "informar",
                    "informar_banco_asiento",
                    is_ambiguous=True,
                    ambiguity_type="lexical",
                    alternative_interpretations=[
                        {
                            "intent": "informar_banco_entidad",
                            "description": "banco como entidad financiera",
                        }
                    ],
                    adversarial_variant="lexical_ambiguity",
                ),
            ],
        )
    )
    return families


def _build_accept_reject_families() -> list[Family]:
    """Pares aceptar/rechazar (polaridad y actos de habla)."""
    simple_pairs = [
        ("Sí, adelante.", "No, mejor no."),
        ("Está bien, lo hago.", "Mejor no lo hago."),
        ("De acuerdo, acepto.", "Lo siento, no puedo."),
        ("Vale, cuenta conmigo.", "No cuentes conmigo."),
        ("Claro que sí.", "Claro que no."),
        ("Perfecto, me parece bien.", "No me parece bien."),
        ("Sí, quiero.", "No, no quiero."),
        ("Sí, estoy de acuerdo.", "No estoy de acuerdo."),
        ("Me apunto.", "No me apunto."),
        ("Cuenta con ello.", "Ni hablar."),
        ("Está bien, lo hacemos.", "No, gracias."),
        ("Por supuesto.", "De ninguna manera."),
    ]
    families: list[Family] = []
    for index, (accept_text, reject_text) in enumerate(simple_pairs, start=1):
        accept_example = make_example(
            accept_text,
            "aceptar",
            "aceptar_propuesta",
            polarity="positive",
            modalities=["acceptance"],
        )
        reject_example = make_example(
            reject_text,
            "rechazar",
            "rechazar_propuesta",
            polarity="negative",
            has_negation=True,
            negation_type="explicit",
            adversarial_variant="polarity_flip",
        )
        # Alternar el ancla de la familia (primer ejemplo) para estratificar
        # también el grupo rechazar en las particiones pequeñas.
        examples = (
            [reject_example, accept_example] if index % 2 == 0 else [accept_example, reject_example]
        )
        families.append(Family(f"acc_{index:02d}", "acc", examples))

    families.append(
        Family(
            "acc_propuesta",
            "acc",
            [
                make_example(
                    "Acepto la propuesta.",
                    "aceptar",
                    "aceptar_propuesta",
                    modalities=["acceptance"],
                ),
                make_example(
                    "Rechazo la propuesta.",
                    "rechazar",
                    "rechazar_propuesta",
                    polarity="negative",
                    adversarial_variant="polarity_flip",
                ),
            ],
        )
    )
    families.append(
        Family(
            "acc_condicional",
            "acc_condicional",
            [
                make_example(
                    "Si no queda otra, adelante.",
                    "aceptar",
                    "aceptar_condicionalmente",
                    condition_type="conditional_si",
                    polarity="mixed",
                    modalities=["resignation"],
                ),
                make_example(
                    "Aunque haya alternativa, adelante.",
                    "aceptar",
                    "aceptar_incondicionalmente",
                    condition_type="conditional_aunque",
                    modalities=["concessive"],
                    adversarial_variant="conditional_concessive",
                ),
            ],
        )
    )
    families.append(
        Family(
            "rech_condicional",
            "acc_condicional",
            [
                make_example(
                    "Aunque haya alternativa, prefiero no.",
                    "rechazar",
                    "rechazar_condicionalmente",
                    condition_type="conditional_aunque",
                    polarity="negative",
                    has_negation=True,
                    negation_type="explicit",
                    modalities=["concessive"],
                    adversarial_variant="conditional_concessive",
                ),
                make_example(
                    "Aunque sea fácil, no quiero.",
                    "rechazar",
                    "rechazar_condicionalmente",
                    condition_type="conditional_aunque",
                    polarity="negative",
                    has_negation=True,
                    negation_type="explicit",
                    modalities=["concessive"],
                    adversarial_variant="conditional_concessive_2",
                ),
            ],
        )
    )
    return families


def _build_correction_families() -> list[Family]:
    """Correcciones y desacuerdos."""

    def ex(  # noqa: PLR0913 - helper local con opciones explícitas por caso
        text: str,
        primary: str,
        *,
        condition: str = "correction",
        polarity: str = "mixed",
        negation: bool = False,
        variant: str = "base",
    ) -> ExampleSpec:
        return make_example(
            text,
            "corregir",
            primary,
            condition_type=condition,
            polarity=polarity,
            has_negation=negation,
            negation_type="explicit" if negation else "",
            modalities=["correction"],
            adversarial_variant=variant,
        )

    groups: list[tuple[str, list[ExampleSpec]]] = [
        (
            "corr_era",
            [
                ex("Eso no era lo que quería.", "corregir_declaracion", negation=True),
                ex(
                    "Eso no es lo que quería.",
                    "corregir_declaracion",
                    negation=True,
                    variant="tense_shift",
                ),
            ],
        ),
        (
            "corr_manana",
            [
                ex("No es mañana, es pasado mañana.", "corregir_fecha", negation=True),
                ex(
                    "Corrección: no es mañana, es pasado mañana.",
                    "corregir_fecha",
                    negation=True,
                    variant="explicit_correction",
                ),
            ],
        ),
        (
            "corr_hora",
            [
                ex("No son las tres, son las dos.", "corregir_hora", negation=True),
                ex(
                    "Corrección: son las dos, no las tres.",
                    "corregir_hora",
                    negation=True,
                    variant="explicit_correction",
                ),
            ],
        ),
        (
            "corr_martes",
            [
                ex(
                    "Te equivocas, es el martes.",
                    "corregir_dia",
                    condition="disagreement",
                    polarity="negative",
                )
            ],
        ),
        (
            "corr_color",
            [
                ex("Más bien es azul, no verde.", "corregir_color", negation=True),
            ],
        ),
        (
            "corr_izquierda",
            [
                ex(
                    "No, dije izquierda.",
                    "corregir_direccion",
                    condition="disagreement",
                    polarity="negative",
                    negation=True,
                )
            ],
        ),
        (
            "corr_otra",
            [
                ex("Perdón, era la otra.", "corregir_opcion", polarity="neutral"),
            ],
        ),
        (
            "corr_contrario",
            [
                ex("Es decir, lo contrario.", "corregir_sentido", polarity="neutral"),
                ex(
                    "No, dije lo contrario.",
                    "corregir_sentido",
                    condition="disagreement",
                    polarity="negative",
                    negation=True,
                    variant="negation",
                ),
            ],
        ),
        (
            "corr_referia",
            [
                ex(
                    "No me refería a eso.",
                    "corregir_referencia",
                    condition="disagreement",
                    polarity="negative",
                    negation=True,
                )
            ],
        ),
        (
            "corr_jueves",
            [
                ex("No, el pedido es el del jueves.", "corregir_fecha", negation=True),
            ],
        ),
        (
            "corr_equivoque",
            [
                ex("Perdón, me equivoqué: son las cinco.", "corregir_hora", polarity="neutral"),
            ],
        ),
        (
            "corr_al_reves",
            [
                ex("Más bien al contrario.", "corregir_sentido", polarity="neutral"),
                ex(
                    "No, más bien al contrario.",
                    "corregir_sentido",
                    condition="disagreement",
                    polarity="negative",
                    negation=True,
                    variant="negation",
                ),
            ],
        ),
    ]
    return [Family(family_id, "corr", examples) for family_id, examples in groups]


def _build_delegation_families() -> list[Family]:
    """Delegación de decisiones."""

    def ex(text: str, *, condition: str = "direct", variant: str = "base") -> ExampleSpec:
        return make_example(
            text,
            "delegar",
            "delegar_decision",
            condition_type=condition,
            polarity="neutral",
            modalities=["delegation"],
            adversarial_variant=variant,
        )

    groups: list[tuple[str, list[ExampleSpec]]] = [
        (
            "del_como_quieras",
            [
                ex("Como quieras.", condition="context_dependent"),
                ex("Como tú quieras.", condition="context_dependent", variant="emphasis"),
            ],
        ),
        (
            "del_decide_tu",
            [
                ex("Decide tú."),
                ex("Tú decides.", variant="syntactic_reorder"),
                make_example(
                    "No decidas por mí.",
                    "prohibir",
                    "prohibir_decision",
                    polarity="negative",
                    has_negation=True,
                    negation_type="explicit",
                    modalities=["prohibition"],
                    adversarial_variant="negation",
                ),
            ],
        ),
        (
            "del_lo_que_digas",
            [ex("Lo que tú digas."), ex("Lo que digas tú.", variant="syntactic_reorder")],
        ),
        ("del_prefieras", [ex("Haz lo que prefieras.")]),
        ("del_tu_eliges", [ex("Tú eliges.")]),
        ("del_me_da_igual", [ex("Me da igual, elige tú.", condition="context_dependent")]),
        ("del_confio", [ex("Confío en tu criterio.")]),
        ("del_pregunta", [ex("Pregúntale a quien sepa.")]),
        ("del_opcion", [ex("Elige la opción que quieras.")]),
        ("del_mejor_tu", [ex("Mejor lo decides tú.")]),
        ("del_manos", [ex("Queda en tus manos.")]),
        ("del_dejo", [ex("Lo dejo en tus manos.")]),
    ]
    return [Family(family_id, "del", examples) for family_id, examples in groups]


def _build_postpone_families() -> list[Family]:
    """Aplazamiento e incertidumbre."""

    def ex(  # noqa: PLR0913 - helper local con opciones explícitas por caso
        text: str,
        primary: str,
        *,
        condition: str = "uncertainty",
        polarity: str = "neutral",
        negation: bool = False,
        modalities: list[str] | None = None,
        variant: str = "base",
    ) -> ExampleSpec:
        return make_example(
            text,
            "posponer",
            primary,
            condition_type=condition,
            polarity=polarity,
            has_negation=negation,
            negation_type="explicit" if negation else "",
            modalities=modalities if modalities is not None else ["postponement"],
            adversarial_variant=variant,
        )

    groups: list[tuple[str, list[ExampleSpec]]] = [
        (
            "posp_ya_veremos",
            [
                ex("Ya veremos.", "posponer_decision"),
                ex(
                    "Ya veremos si lo hacemos.",
                    "posponer_condicional",
                    condition="conditional_si",
                    modalities=["postponement", "conditional"],
                    variant="conditional_si",
                ),
            ],
        ),
        (
            "posp_manana",
            [ex("Lo dejamos para mañana.", "posponer_futuro", condition="temporal_future")],
        ),
        (
            "posp_vemos_manana",
            [ex("Lo vemos mañana.", "posponer_futuro", condition="temporal_future")],
        ),
        (
            "posp_mas_tarde",
            [
                ex("Más tarde lo vemos.", "posponer_futuro", condition="temporal_future"),
                ex(
                    "Lo vemos más tarde.",
                    "posponer_futuro",
                    condition="temporal_future",
                    variant="syntactic_reorder",
                ),
            ],
        ),
        (
            "posp_de_momento",
            [
                ex(
                    "De momento no.",
                    "posponer_negado",
                    polarity="negative",
                    negation=True,
                    variant="negation",
                )
            ],
        ),
        (
            "posp_todavia_no",
            [
                ex(
                    "Todavía no.",
                    "posponer_negado",
                    polarity="negative",
                    negation=True,
                    variant="negation",
                )
            ],
        ),
        (
            "posp_pospongamos",
            [ex("Pospongamos la decisión.", "posponer_decision", condition="direct")],
        ),
        (
            "posp_semana",
            [
                ex(
                    "La semana que viene hablamos.",
                    "posponer_futuro",
                    condition="temporal_future",
                )
            ],
        ),
        ("posp_hablaremos", [ex("Ya hablaremos de eso.", "posponer_futuro")]),
        (
            "posp_ahora_no",
            [
                ex(
                    "Ahora no, después.",
                    "posponer_negado",
                    condition="direct",
                    polarity="negative",
                    negation=True,
                    variant="negation",
                )
            ],
        ),
        ("posp_pensaremos", [ex("Lo pensaremos con calma.", "posponer_reflexion")]),
        (
            "posp_otro_dia",
            [ex("Eso queda para otro día.", "posponer_futuro", condition="temporal_future")],
        ),
        (
            "posp_no_sabemos",
            [
                ex(
                    "Todavía no lo sabemos.",
                    "posponer_incertidumbre",
                    polarity="negative",
                    negation=True,
                    modalities=["postponement", "uncertainty"],
                    variant="negation",
                )
            ],
        ),
        ("posp_asi", [ex("De momento lo dejamos así.", "posponer_decision")]),
        (
            "posp_adelante",
            [
                ex(
                    "Volvamos a esto más adelante.",
                    "posponer_futuro",
                    condition="temporal_future",
                )
            ],
        ),
    ]
    return [Family(family_id, "posp", examples) for family_id, examples in groups]


def _build_evaluation_families() -> list[Family]:
    """Evaluaciones positivas/negativas, incluyendo litotes."""

    def pos(text: str, *, variant: str = "base") -> ExampleSpec:
        return make_example(
            text,
            "evaluar",
            "evaluar_positivo",
            polarity="positive",
            modalities=[],
            adversarial_variant=variant,
        )

    def neg(text: str, *, negation: bool = False, variant: str = "base") -> ExampleSpec:
        return make_example(
            text,
            "evaluar",
            "evaluar_negativo",
            polarity="negative",
            has_negation=negation,
            negation_type="explicit" if negation else "",
            modalities=[],
            adversarial_variant=variant,
        )

    def litotes(text: str) -> ExampleSpec:
        return make_example(
            text,
            "evaluar",
            "evaluar_positivo_litotes",
            polarity="positive",
            has_negation=True,
            negation_type="litotes",
            modalities=[],
            adversarial_variant="litotes",
        )

    groups: list[tuple[str, list[ExampleSpec]]] = [
        ("eval_bien", [pos("Está bien."), neg("Está mal."), litotes("No está mal.")]),
        (
            "eval_bueno",
            [
                pos("Es bueno."),
                neg("No es bueno.", negation=True),
                neg("Es malo.", variant="antonym"),
            ],
        ),
        ("eval_gusta", [pos("Me gusta."), neg("No me gusta.", negation=True)]),
        (
            "eval_encanta",
            [
                pos("Me encanta."),
                neg("No me gusta nada.", negation=True, variant="reinforced_negation"),
            ],
        ),
        ("eval_mejor", [pos("Es mejor."), neg("Es peor.", variant="antonym")]),
        (
            "eval_nada_mal",
            [litotes("No está nada mal."), neg("Está fatal.", variant="antonym")],
        ),
        ("eval_convence", [pos("Me convence."), neg("No me convence.", negation=True)]),
        ("eval_excelente", [pos("Es excelente."), neg("Es un desastre.", variant="antonym")]),
        ("eval_util", [pos("Es útil."), neg("Es inútil.", variant="antonym")]),
        (
            "eval_interesante",
            [pos("Parece interesante."), neg("Parece aburrido.", variant="antonym")],
        ),
        ("eval_muy_bien", [pos("Está muy bien."), neg("Está muy mal.", variant="antonym")]),
        ("eval_lo_mejor", [pos("Es lo mejor."), neg("Es lo peor.", variant="antonym")]),
    ]
    return [Family(family_id, "eval", examples) for family_id, examples in groups]


def _build_extra_families() -> list[Family]:
    """Familias de temporalidad, referencias y selección."""
    return [
        Family(
            "temp_hazlo",
            "temp",
            [
                make_example(
                    "Hazlo mañana.",
                    "ordenar",
                    "orden_temporal",
                    condition_type="temporal_future",
                    references=[{"type": "temporal", "text": "mañana", "refers_to": "fecha"}],
                    adversarial_variant="future",
                ),
                make_example(
                    "No lo hagas mañana.",
                    "prohibir",
                    "prohibicion_temporal",
                    condition_type="temporal_future",
                    polarity="negative",
                    has_negation=True,
                    negation_type="explicit",
                    modalities=["prohibition"],
                    references=[{"type": "temporal", "text": "mañana", "refers_to": "fecha"}],
                    adversarial_variant="future_negation",
                ),
                make_example(
                    "Hazlo ahora.",
                    "ordenar",
                    "orden_temporal",
                    references=[{"type": "temporal", "text": "ahora", "refers_to": "momento"}],
                    adversarial_variant="now",
                ),
                make_example(
                    "No lo hagas ahora.",
                    "prohibir",
                    "prohibicion_temporal",
                    polarity="negative",
                    has_negation=True,
                    negation_type="explicit",
                    modalities=["prohibition"],
                    references=[{"type": "temporal", "text": "ahora", "refers_to": "momento"}],
                    adversarial_variant="now_negation",
                ),
            ],
        ),
        Family(
            "sel_opciones",
            "sel",
            [
                make_example(
                    "El primero.",
                    "aceptar",
                    "seleccionar_primera_opcion",
                    polarity="neutral",
                    references=[
                        {"type": "anaphora", "text": "El primero", "refers_to": "opciones_previas"}
                    ],
                ),
                make_example(
                    "La segunda opción.",
                    "aceptar",
                    "seleccionar_segunda_opcion",
                    polarity="neutral",
                    references=[
                        {
                            "type": "anaphora",
                            "text": "La segunda opción",
                            "refers_to": "opciones_previas",
                        }
                    ],
                    adversarial_variant="ordinal_shift",
                ),
            ],
        ),
    ]


def _complete_action_negation(actions: list[dict[str, str]]) -> None:
    """Añade la forma negativa explícita del imperativo si falta."""
    for action in actions:
        action.setdefault("imp_neg", f"No {action['subj']}")


def build_families() -> list[Family]:
    """Construye todas las familias y valida unicidad de textos y de familias."""
    _complete_action_negation(ACTIONS)
    families: list[Family] = []
    families.extend(_build_action_families())
    families.extend(_build_question_families())
    families.extend(_build_inform_families())
    families.extend(_build_accept_reject_families())
    families.extend(_build_correction_families())
    families.extend(_build_delegation_families())
    families.extend(_build_postpone_families())
    families.extend(_build_evaluation_families())
    families.extend(_build_extra_families())

    seen_families: set[str] = set()
    seen_texts: dict[str, str] = {}
    for family in families:
        if family.family_id in seen_families:
            raise DuplicateFamilyError(family.family_id)
        seen_families.add(family.family_id)
        for example in family.examples:
            normalized = normalize_text(example.text)
            if normalized in seen_texts:
                raise DuplicateTextError(example.text, family.family_id, seen_texts[normalized])
            seen_texts[normalized] = family.family_id
    return families


# --- Particiones y verificación ---


def _allocate_counts(n_families: int) -> dict[str, int]:
    """Reparte familias de un grupo entre particiones con mínimos por partición."""
    counts = dict.fromkeys(SPLIT_NAMES, 0)
    if n_families <= 0:
        return counts
    if n_families >= MIN_FAMILIES_FOR_ALL_SPLITS:
        for split in SPLIT_NAMES[1:]:
            counts[split] = 1
    elif n_families >= MIN_FAMILIES_FOR_TEST:
        counts["test"] = 1
    remaining = n_families - sum(counts.values())
    ideal = {split: n_families * SPLIT_RATIOS[split] for split in SPLIT_NAMES}
    while remaining > 0:
        best = max(
            SPLIT_NAMES,
            key=lambda split: (ideal[split] - counts[split], -SPLIT_NAMES.index(split)),
        )
        counts[best] += 1
        remaining -= 1
    return counts


def _group_counts(
    assign: dict[str, list[tuple[Family, list[ExampleSpec]]]],
) -> dict[str, Counter[str]]:
    return {
        split: Counter(
            example.intent_group for _, examples in assign[split] for example in examples
        )
        for split in SPLIT_NAMES
    }


def assign_splits(families: list[Family]) -> dict[str, list[tuple[Family, list[ExampleSpec]]]]:
    """Asigna familias completas a particiones estratificando por grupo ancla."""
    rng = random.Random(SEED)
    by_anchor: dict[str, list[Family]] = defaultdict(list)
    for family in families:
        by_anchor[family.examples[0].intent_group].append(family)

    result: dict[str, list[tuple[Family, list[ExampleSpec]]]] = {split: [] for split in SPLIT_NAMES}
    for group in sorted(by_anchor):
        group_families = sorted(by_anchor[group], key=lambda fam: fam.family_id)
        rng.shuffle(group_families)
        counts = _allocate_counts(len(group_families))
        cursor = 0
        for split in SPLIT_NAMES:
            for family in group_families[cursor : cursor + counts[split]]:
                result[split].append((family, family.examples))
            cursor += counts[split]

    # Reparación determinista: garantizar >=2 ejemplos de cada grupo en test
    # moviendo familias completas desde train (sin romper la integridad de familia).
    counts_by_split = _group_counts(result)
    for group in sorted(INTENT_GROUPS):
        while counts_by_split["test"][group] < MIN_TEST_EXAMPLES_PER_GROUP:
            candidates = sorted(
                (
                    family
                    for family, _ in result["train"]
                    if any(example.intent_group == group for example in family.examples)
                ),
                key=lambda family: (len(family.examples), family.family_id),
            )
            moved = False
            for candidate in candidates:
                affected = Counter(example.intent_group for example in candidate.examples)
                if any(
                    counts_by_split["train"][g] - n < MIN_TRAIN_EXAMPLES_AFTER_REPAIR
                    for g, n in affected.items()
                ):
                    continue
                result["train"] = [
                    item for item in result["train"] if item[0].family_id != candidate.family_id
                ]
                result["test"].append((candidate, candidate.examples))
                for g, n in affected.items():
                    counts_by_split["train"][g] -= n
                    counts_by_split["test"][g] += n
                moved = True
                break
            if not moved:
                break
    return result


def _compute_hash(example: ExampleSpec) -> str:
    content = "|".join(
        [
            example.text,
            example.intent_group,
            example.primary_intent,
            example.condition_type,
            example.polarity,
        ]
    )
    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]


def example_to_dict(
    example: ExampleSpec,
    *,
    example_id: str,
    split: str,
    family: Family,
) -> dict[str, Any]:
    """Serializa un ejemplo con el esquema acordado."""
    payload = asdict(example)
    payload.update(
        {
            "id": example_id,
            "dataset_version": DATASET_VERSION,
            "split": split,
            "language": "es",
            "secondary_intents": [],
            "negation_scope": "",
            "emotional_state": "",
            "annotators": [],
            "agreement_score": 1.0,
            "created_at": GENERATION_DATE,
            "template_id": family.template_id,
            "adversarial_family": family.family_id,
            "hash_sha256": _compute_hash(example),
        }
    )
    if example.annotation_status == "rule_labeled":
        payload["annotators"] = ["ncl-template-generator-v0.2"]
    return payload


def _leakage_report(rows_by_split: dict[str, list[dict[str, Any]]]) -> dict[str, int]:
    """Detecta colisiones entre particiones: texto, texto normalizado y familia."""
    checks = {
        "exact_text_collisions": 0,
        "normalized_text_collisions": 0,
        "family_cross_split": 0,
        "duplicate_ids": 0,
    }
    seen_ids: set[str] = set()
    for split in SPLIT_NAMES:
        for row in rows_by_split[split]:
            if row["id"] in seen_ids:
                checks["duplicate_ids"] += 1
            seen_ids.add(row["id"])

    for split_a_index, split_a in enumerate(SPLIT_NAMES):
        rows_a = rows_by_split[split_a]
        texts_a = {row["text"] for row in rows_a}
        norm_a = {normalize_text(row["text"]) for row in rows_a}
        fam_a = {row["adversarial_family"] for row in rows_a}
        for split_b in SPLIT_NAMES[split_a_index + 1 :]:
            rows_b = rows_by_split[split_b]
            checks["exact_text_collisions"] += len(texts_a & {row["text"] for row in rows_b})
            checks["normalized_text_collisions"] += len(
                norm_a & {normalize_text(row["text"]) for row in rows_b}
            )
            checks["family_cross_split"] += len(
                fam_a & {row["adversarial_family"] for row in rows_b}
            )
    return checks


def _split_signature(rows: list[dict[str, Any]]) -> str:
    texts = sorted(row["text"] for row in rows)
    return hashlib.sha256("|".join(texts).encode("utf-8")).hexdigest()[:16]


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_dataset(output_dir: Path) -> dict[str, Any]:
    """Genera todas las particiones, escribe archivos y devuelve el manifiesto."""
    families = build_families()
    assigned = assign_splits(families)

    rows_by_split: dict[str, list[dict[str, Any]]] = {split: [] for split in SPLIT_NAMES}
    example_counter = 0
    for split in SPLIT_NAMES:
        for family, examples in assigned[split]:
            for example in examples:
                example_counter += 1
                rows_by_split[split].append(
                    example_to_dict(
                        example,
                        example_id=f"v02_{example_counter:05d}",
                        split=split,
                        family=family,
                    )
                )

    leakage = _leakage_report(rows_by_split)
    if any(leakage.values()):
        raise LeakageError(leakage)

    output_dir.mkdir(parents=True, exist_ok=True)
    files_info: dict[str, dict[str, Any]] = {}
    manifest_splits: dict[str, dict[str, Any]] = {}
    for split in SPLIT_NAMES:
        split_dir = output_dir / split
        split_dir.mkdir(parents=True, exist_ok=True)
        split_path = split_dir / "data.jsonl"
        with split_path.open("w", encoding="utf-8", newline="\n") as handle:
            for row in rows_by_split[split]:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        rows = rows_by_split[split]
        manifest_splits[split] = {
            "count": len(rows),
            "family_count": len({row["adversarial_family"] for row in rows}),
            "hash": _split_signature(rows),
            "file": f"{split}/data.jsonl",
            "sha256": _file_sha256(split_path),
            "bytes": split_path.stat().st_size,
            "intent_group_distribution": dict(
                sorted(Counter(row["intent_group"] for row in rows).items())
            ),
        }
        files_info[f"{split}/data.jsonl"] = {
            "sha256": manifest_splits[split]["sha256"],
            "bytes": manifest_splits[split]["bytes"],
        }

    all_path = output_dir / "all.jsonl"
    all_rows = [row for split in SPLIT_NAMES for row in rows_by_split[split]]
    with all_path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in all_rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    files_info["all.jsonl"] = {
        "sha256": _file_sha256(all_path),
        "bytes": all_path.stat().st_size,
    }

    group_coverage = {
        group: {
            split: sum(1 for row in rows_by_split[split] if row["intent_group"] == group)
            for split in SPLIT_NAMES
        }
        for group in sorted(INTENT_GROUPS)
    }
    manifest: dict[str, Any] = {
        "dataset": "ncl-semantic",
        "version": DATASET_VERSION,
        "generated_on": GENERATION_DATE,
        "seed": SEED,
        "total_examples": len(all_rows),
        "total_families": len(families),
        "split_ratios": SPLIT_RATIOS,
        "taxonomy": INTENT_GROUPS,
        "splits": manifest_splits,
        "family_partition": {
            split: sorted({row["adversarial_family"] for row in rows_by_split[split]})
            for split in SPLIT_NAMES
        },
        "intent_group_distribution": dict(
            sorted(Counter(row["intent_group"] for row in all_rows).items())
        ),
        "group_coverage": group_coverage,
        "source_distribution": dict(sorted(Counter(row["source"] for row in all_rows).items())),
        "phenomena_distribution": {
            "has_negation": sum(1 for row in all_rows if row["has_negation"]),
            "condition_non_direct": sum(1 for row in all_rows if row["condition_type"] != "direct"),
            "has_modality": sum(1 for row in all_rows if row["modalities"]),
            "has_references": sum(1 for row in all_rows if row["references"]),
            "ambiguous": sum(1 for row in all_rows if row["is_ambiguous"]),
            "litotes": sum(1 for row in all_rows if row["negation_type"] == "litotes"),
        },
        "leakage_checks": leakage,
        "files": files_info,
        "notes": (
            "Dataset propio NCL (EUPL-1.2 OR AGPL-3.0-only). Ejemplos generados por "
            "plantillas curadas y listas léxicas acotadas; anotación por reglas "
            "deterministas. Pendiente: revisión por 2 anotadores humanos independientes "
            "para medir acuerdo (kappa) antes de usar como test ciego definitivo."
        ),
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return manifest


def _verify_split(
    output_dir: Path,
    split: str,
    info: dict[str, Any],
) -> tuple[list[dict[str, Any]] | None, int]:
    """Verifica un archivo de partición; devuelve sus filas y el número de errores."""
    split_path = output_dir / split / "data.jsonl"
    if not split_path.is_file():
        print(f"[FAIL] falta {split_path}")
        return None, 1
    errors = 0
    if _file_sha256(split_path) != info["sha256"]:
        print(f"[FAIL] sha256 no coincide para {split}/data.jsonl")
        errors += 1
    lines = split_path.read_text(encoding="utf-8").splitlines()
    rows = [json.loads(line) for line in lines if line.strip()]
    if len(rows) != info["count"]:
        print(f"[FAIL] conteo inesperado en {split}: {len(rows)} != {info['count']}")
        errors += 1
    return rows, errors


def _verify_leakage(rows_by_split: dict[str, list[dict[str, Any]]]) -> int:
    """Comprueba colisiones entre particiones y reporta fallos."""
    leakage = _leakage_report(rows_by_split)
    errors = 0
    for key, value in leakage.items():
        if value:
            print(f"[FAIL] fuga detectada: {key}={value}")
            errors += 1
    if not any(leakage.values()):
        print("[OK] sin colisiones exactas, normalizadas ni de familia entre particiones")
    return errors


def verify_dataset(output_dir: Path) -> int:
    """Verifica hashes del manifiesto y ausencia de fuga entre particiones."""
    manifest_path = output_dir / "manifest.json"
    if not manifest_path.is_file():
        print(f"[FAIL] manifiesto ausente: {manifest_path}")
        return 1
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors = 0
    rows_by_split: dict[str, list[dict[str, Any]]] = {}
    for split in SPLIT_NAMES:
        rows, split_errors = _verify_split(output_dir, split, manifest["splits"][split])
        errors += split_errors
        if rows is not None:
            rows_by_split[split] = rows

    all_path = output_dir / "all.jsonl"
    if not all_path.is_file():
        print("[FAIL] falta all.jsonl")
        errors += 1
    elif _file_sha256(all_path) != manifest["files"]["all.jsonl"]["sha256"]:
        print("[FAIL] sha256 no coincide para all.jsonl")
        errors += 1

    if len(rows_by_split) == len(SPLIT_NAMES):
        errors += _verify_leakage(rows_by_split)
    if errors == 0:
        print(
            f"[OK] {manifest['version']}: {manifest['total_examples']} ejemplos, "
            f"{manifest['total_families']} familias, hashes SHA-256 válidos"
        )
    return 1 if errors else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Directorio de salida del dataset v0.2",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Verifica un dataset ya generado en lugar de regenerarlo",
    )
    args = parser.parse_args(argv)
    if args.verify:
        return verify_dataset(args.output)
    manifest = build_dataset(args.output)
    print(f"Dataset semántico v{manifest['version']} creado en {args.output}")
    print(f"  Total: {manifest['total_examples']} ejemplos | {manifest['total_families']} familias")
    for split in SPLIT_NAMES:
        info = manifest["splits"][split]
        print(f"  {split}: {info['count']} ejemplos ({info['family_count']} familias)")
    print(f"  Fenómenos: {manifest['phenomena_distribution']}")
    print(f"  Fuga: {manifest['leakage_checks']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
