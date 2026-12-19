# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Extractor determinista de rasgos lingüísticos estructurados (NCL Micro / A0+ / A2+).

Convierte el análisis de reglas, alcance de negación y ambigüedad modal en un
vector numérico fijo que puede concatenarse con TF-IDF o embeddings estáticos
para probar la hipótesis H1 (lingüística + ML ligero > ML estadístico solo).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from ncl.core.schema import ModalityType, Polarity
from ncl.linguistics.negation import NegationType, analyze_negation_scope
from ncl.linguistics.pragmatics import assess_modal_ambiguity
from ncl.models.baseline import rule_based_analysis

_NEG_TYPES: tuple[NegationType, ...] = tuple(NegationType)
_MODALITIES: tuple[ModalityType, ...] = (
    ModalityType.OBLIGATION,
    ModalityType.PERMISSION,
    ModalityType.ABILITY,
    ModalityType.DESIRE,
    ModalityType.CERTAINTY,
    ModalityType.DOUBT,
)
_POLARITIES: tuple[Polarity, ...] = (
    Polarity.POSITIVE,
    Polarity.NEGATIVE,
    Polarity.MIXED,
    Polarity.NEUTRAL,
)

LINGUISTIC_FEATURE_NAMES: tuple[str, ...] = (
    "has_negation",
    "negates_main_action",
    *(f"neg_type:{t.value}" for t in _NEG_TYPES),
    "has_condition",
    "has_temporal",
    "is_question",
    "is_imperative",
    "has_courtesy",
    "has_qmark_open",
    "has_qmark_close",
    "has_exclam",
    "is_modal_ambiguous",
    *(f"mod:{m.value}" for m in _MODALITIES),
    *(f"pol:{p.value}" for p in _POLARITIES),
)


def extract_linguistic_features(text: str) -> np.ndarray:
    """Devuelve un vector float64 de longitud fija con rasgos lingüísticos."""
    rules = rule_based_analysis(text)
    neg_spans = analyze_negation_scope(text)
    modal_info = assess_modal_ambiguity(text)

    neg_types_present = {span.negation_type for span in neg_spans}
    negates_main = any(span.negates_main_action for span in neg_spans)
    modalities_present = set(rules["modality"])
    polarity = rules["polarity"]

    values: list[float] = [
        1.0 if neg_spans else 0.0,
        1.0 if negates_main else 0.0,
        *(1.0 if t in neg_types_present else 0.0 for t in _NEG_TYPES),
        1.0 if rules["has_condition"] else 0.0,
        1.0 if rules.get("has_temporal") else 0.0,
        1.0 if rules["is_question"] else 0.0,
        1.0 if rules["is_imperative"] else 0.0,
        1.0 if rules["has_courtesy"] else 0.0,
        1.0 if "¿" in text else 0.0,
        1.0 if "?" in text else 0.0,
        1.0 if ("!" in text or "¡" in text) else 0.0,
        1.0 if modal_info.is_ambiguous else 0.0,
        *(1.0 if m in modalities_present else 0.0 for m in _MODALITIES),
        *(1.0 if polarity == p else 0.0 for p in _POLARITIES),
    ]
    return np.asarray(values, dtype=np.float64)


def extract_linguistic_matrix(texts: Sequence[str]) -> np.ndarray:
    """Construye la matriz ``(n_texts, n_features)`` de rasgos lingüísticos."""
    if not texts:
        return np.zeros((0, len(LINGUISTIC_FEATURE_NAMES)), dtype=np.float64)
    return np.vstack([extract_linguistic_features(t) for t in texts])
