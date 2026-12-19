# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Selección/ponderación por Teoría de la Información e incertidumbre predictiva.

Reutiliza ``sklearn.feature_selection.mutual_info_classif`` para medir
``I(f_i; Y)`` y provee entropía predictiva ``H(p)`` y margen ``top1 - top2``
para abstención y enrutamiento adaptativo.
"""

from __future__ import annotations

import numpy as np
from sklearn.feature_selection import mutual_info_classif


def mutual_information_weights(
    features: np.ndarray,
    labels: np.ndarray,
    *,
    random_state: int = 42,
    normalize: bool = True,
) -> np.ndarray:
    """Calcula pesos por Información Mutua ``I(f_i; Y)`` de cada rasgo."""
    x = np.asarray(features, dtype=float)
    y = np.asarray(labels)
    if x.shape[0] == 0 or x.shape[1] == 0:
        return np.zeros(x.shape[1] if x.ndim == 2 else 0, dtype=float)
    mi = mutual_info_classif(x, y, random_state=random_state)
    if not normalize:
        return np.asarray(mi, dtype=float)
    max_val = float(mi.max())
    if max_val <= 1e-12:
        return np.ones_like(mi, dtype=float)
    return np.asarray(mi / max_val, dtype=float)


def predictive_entropy(probs: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """Entropía predictiva de Shannon ``H(p(y|x))`` en bits por fila."""
    p = np.clip(np.asarray(probs, dtype=float), eps, 1.0)
    return -np.sum(p * np.log2(p), axis=1)


def top2_margin(probs: np.ndarray) -> np.ndarray:
    """Margen ``p_top1 - p_top2`` por fila (menor margen = mayor ambigüedad)."""
    p = np.asarray(probs, dtype=float)
    if p.shape[1] < 2:
        return np.ones(p.shape[0], dtype=float)
    sorted_p = np.sort(p, axis=1)
    return sorted_p[:, -1] - sorted_p[:, -2]
