# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Predicción Conformal dividida (Split Conformal Prediction) para NCL.

Garantiza cobertura finita ``P(Y in C(X)) >= 1 - alpha`` usando únicamente
un conjunto de calibración independiente (``val``), sin suposiciones
paramétricas sobre la distribución de los datos.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np


def fit_conformal_threshold(
    probs: np.ndarray,
    gold_indices: Sequence[int],
    alpha: float = 0.10,
) -> float:
    """Ajusta el cuantil conformal ``q_hat`` de no-conformidad ``1 - p_y`` en ``val``."""
    if not (0.0 < alpha < 1.0):
        raise ValueError("alpha debe estar en (0, 1)")
    p = np.asarray(probs, dtype=float)
    y = np.asarray(gold_indices, dtype=int)
    n = len(y)
    if n == 0 or p.shape[0] != n:
        raise ValueError("probs y gold_indices deben tener igual longitud no vacía")

    scores = 1.0 - p[np.arange(n), y]
    level = min(1.0, math_ceil((n + 1) * (1.0 - alpha)) / n)
    return float(np.quantile(scores, level, method="higher"))


def math_ceil(value: float) -> int:
    import math  # noqa: PLC0415

    return int(math.ceil(value))


def conformal_prediction_sets(
    probs: np.ndarray,
    q_hat: float,
    labels: Sequence[str] | None = None,
) -> list[list[str] | list[int]]:
    """Devuelve el conjunto de etiquetas con no-conformidad ``1 - p <= q_hat``."""
    p = np.asarray(probs, dtype=float)
    threshold = 1.0 - float(q_hat)
    sets: list[list[str] | list[int]] = []
    for row in p:
        chosen = np.where(row >= threshold)[0].tolist()
        if not chosen:
            chosen = [int(np.argmax(row))]
        if labels is not None:
            sets.append([labels[i] for i in chosen])
        else:
            sets.append(chosen)
    return sets


def evaluate_conformal(
    probs: np.ndarray,
    gold_indices: Sequence[int],
    q_hat: float,
) -> dict[str, float]:
    """Mide cobertura empírica, tamaño medio del conjunto y tasa de ambigüedad."""
    y = np.asarray(gold_indices, dtype=int)
    pred_sets = conformal_prediction_sets(probs, q_hat)
    covered = [int(y[i]) in pred_sets[i] for i in range(len(y))]
    sizes = [len(s) for s in pred_sets]
    ambiguous = [sz > 1 for sz in sizes]
    return {
        "empirical_coverage": round(float(np.mean(covered)), 4) if len(y) else 0.0,
        "mean_set_size": round(float(np.mean(sizes)), 4) if len(y) else 0.0,
        "ambiguous_rate": round(float(np.mean(ambiguous)), 4) if len(y) else 0.0,
        "q_hat": round(float(q_hat), 4),
    }
