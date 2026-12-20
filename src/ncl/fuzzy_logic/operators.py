# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Operadores de lógica difusa (T-normas y fusión por consenso difuso) para NCL.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np


def tnorm(a: np.ndarray, b: np.ndarray, mode: str = "product") -> np.ndarray:
    """Aplica una T-norma elemento a elemento sobre grados de pertenencia en ``[0, 1]``."""
    x = np.clip(np.asarray(a, dtype=np.float64), 0.0, 1.0)
    y = np.clip(np.asarray(b, dtype=np.float64), 0.0, 1.0)
    if mode == "product":
        return x * y
    if mode == "lukasiewicz":
        return np.maximum(0.0, x + y - 1.0)
    if mode == "goedel":
        return np.minimum(x, y)
    raise ValueError(f"T-norma no soportada: {mode}")


def fuzzy_tnorm_pool(
    prob_list: Sequence[np.ndarray],
    *,
    mode: str = "product",
    eps: float = 1e-6,
) -> np.ndarray:
    """Agrega distribuciones mediante T-norma difusa y renormalización."""
    if not prob_list:
        raise ValueError("prob_list no puede estar vacía")
    acc = np.clip(np.asarray(prob_list[0], dtype=np.float64), eps, 1.0)
    for raw in prob_list[1:]:
        nxt = np.clip(np.asarray(raw, dtype=np.float64), eps, 1.0)
        acc = tnorm(acc, nxt, mode=mode)
    # Suavizado mínimo cuando Łukasiewicz satura a 0 en toda la fila
    acc = acc + eps
    return acc / np.clip(acc.sum(axis=1, keepdims=True), 1e-12, None)
