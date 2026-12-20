# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Persistencia segura en JSON puro y explicabilidad por activaciones
(inspirado conceptualmente en ``snips-nlu`` y ``fallback_classifier`` de Rasa,
reimplementado en sala limpia sin ``pickle`` ni dependencias pesadas).
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np


@dataclass(frozen=True)
class FallbackDecision:
    """Decisión de enrutamiento tipo ``fallback_classifier``."""

    action: str  # "accept" | "ask_clarification" | "escalate"
    intent: str
    confidence: float
    entropy: float
    reason: str


class PortableLinearModel:
    """Modelo lineal + rasgos lingüísticos serializable en JSON puro (sin ``pickle``)."""

    SCHEMA_VERSION = 1

    def __init__(  # noqa: PLR0913
        self,
        *,
        classes: Sequence[str],
        feature_names: Sequence[str],
        coef: np.ndarray,
        intercept: np.ndarray,
        idf: np.ndarray | None = None,
        vocabulary: dict[str, int] | None = None,
        temperature: float = 1.0,
    ) -> None:
        self.classes = list(classes)
        self.feature_names = list(feature_names)
        self.coef = np.asarray(coef, dtype=np.float64)
        self.intercept = np.asarray(intercept, dtype=np.float64)
        self.idf = None if idf is None else np.asarray(idf, dtype=np.float64)
        self.vocabulary = dict(vocabulary or {})
        self.temperature = float(temperature)

        if self.coef.ndim != 2:
            raise ValueError("coef debe ser una matriz 2D (n_clases, n_features)")
        if self.coef.shape[0] != len(self.classes):
            raise ValueError("El número de filas de coef debe coincidir con len(classes)")
        if self.intercept.shape[0] != len(self.classes):
            raise ValueError("intercept debe coincidir con len(classes)")
        if self.coef.shape[1] != len(self.feature_names):
            raise ValueError("coef.shape[1] debe coincidir con len(feature_names)")

    def predict_proba_matrix(self, x: np.ndarray) -> np.ndarray:
        """Calcula probabilidades calibradas por temperatura sobre una matriz densa."""
        mat = np.asarray(x, dtype=np.float64)
        logits = (mat @ self.coef.T) + self.intercept[None, :]
        logits = logits / max(self.temperature, 1e-6)
        shifted = logits - logits.max(axis=1, keepdims=True)
        exp_s = np.exp(shifted)
        return exp_s / np.clip(exp_s.sum(axis=1, keepdims=True), 1e-12, None)

    def explain_vector(self, x_row: np.ndarray, *, top_k: int = 5) -> dict[str, Any]:
        """Explica una predicción devolviendo los rasgos con mayor activación ``coef_i * x_i``."""
        vec = np.asarray(x_row, dtype=np.float64).reshape(-1)
        if vec.shape[0] != self.coef.shape[1]:
            raise ValueError("x_row no coincide con la dimensión de features")
        probs = self.predict_proba_matrix(vec[None, :])[0]
        pred_idx = int(np.argmax(probs))
        activations = self.coef[pred_idx] * vec
        order = np.argsort(-np.abs(activations))[: max(1, top_k)]
        top_features = [
            {
                "feature": self.feature_names[int(i)],
                "contribution": round(float(activations[int(i)]), 4),
                "value": round(float(vec[int(i)]), 4),
            }
            for i in order
            if abs(float(activations[int(i)])) > 1e-9
        ]
        return {
            "intent": self.classes[pred_idx],
            "confidence": round(float(probs[pred_idx]), 4),
            "top_features": top_features,
        }

    def save_json(self, path: Path) -> None:
        """Persiste el modelo en JSON UTF-8 legible e inspeccionable."""
        payload = {
            "schema_version": self.SCHEMA_VERSION,
            "classes": self.classes,
            "feature_names": self.feature_names,
            "coef": self.coef.tolist(),
            "intercept": self.intercept.tolist(),
            "idf": None if self.idf is None else self.idf.tolist(),
            "vocabulary": self.vocabulary,
            "temperature": self.temperature,
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8", newline="\n")

    @classmethod
    def load_json(cls, path: Path) -> PortableLinearModel:
        """Carga el modelo desde JSON puro sin ejecutar código arbitrario."""
        payload = json.loads(path.read_text(encoding="utf-8"))
        if int(payload.get("schema_version", 0)) != cls.SCHEMA_VERSION:
            raise ValueError(f"schema_version no soportada: {payload.get('schema_version')}")
        return cls(
            classes=payload["classes"],
            feature_names=payload["feature_names"],
            coef=np.asarray(payload["coef"], dtype=np.float64),
            intercept=np.asarray(payload["intercept"], dtype=np.float64),
            idf=None if payload.get("idf") is None else np.asarray(payload["idf"], dtype=np.float64),
            vocabulary=payload.get("vocabulary", {}),
            temperature=float(payload.get("temperature", 1.0)),
        )


def decide_with_fallback(
    probs: np.ndarray,
    classes: Sequence[str],
    *,
    accept_threshold: float = 0.70,
    ambiguity_margin: float = 0.15,
    max_entropy_norm: float = 0.75,
) -> FallbackDecision:
    """Enruta una predicción a ``accept``, ``ask_clarification`` o ``escalate``."""
    p = np.clip(np.asarray(probs, dtype=np.float64).reshape(-1), 1e-12, 1.0)
    p = p / p.sum()
    order = np.argsort(-p)
    top1_idx = int(order[0])
    top1 = float(p[top1_idx])
    top2 = float(p[int(order[1])]) if len(p) > 1 else 0.0
    margin = top1 - top2
    ent = float(-np.sum(p * np.log(p)))
    ent_norm = ent / float(np.log(max(len(p), 2)))
    intent = classes[top1_idx]

    if ent_norm > max_entropy_norm or top1 < 0.40:
        return FallbackDecision("escalate", intent, round(top1, 4), round(ent_norm, 4), "low_confidence_or_high_entropy")
    if top1 < accept_threshold or margin < ambiguity_margin:
        return FallbackDecision("ask_clarification", intent, round(top1, 4), round(ent_norm, 4), "ambiguous_top2")
    return FallbackDecision("accept", intent, round(top1, 4), round(ent_norm, 4), "confident")
