# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Calibración ligera de 2 y 3 parámetros (Beta Calibration y Platt top-1),
diseñada para conjuntos de validación pequeños (``n ≈ 50–100``).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from scipy.optimize import minimize


def _sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))


def fit_beta_calibration(
    val_probs: np.ndarray,
    gold_indices: Sequence[int],
    *,
    eps: float = 1e-6,
) -> tuple[float, float, float]:
    """Ajusta Beta Calibration global top-1: ``sigmoid(a*log(p) - b*log(1-p) + c)``."""
    p = np.clip(np.asarray(val_probs, dtype=np.float64), eps, 1.0 - eps)
    p = p / p.sum(axis=1, keepdims=True)
    pred = np.argmax(p, axis=1)
    top = np.clip(p[np.arange(len(pred)), pred], eps, 1.0 - eps)
    y_bin = (pred == np.asarray(gold_indices, dtype=int)).astype(np.float64)
    lp = np.log(top)
    lq = np.log(1.0 - top)

    def nll(params: np.ndarray) -> float:
        a, b, c = params
        prob = np.clip(_sigmoid(a * lp - b * lq + c), eps, 1.0 - eps)
        reg = 1e-3 * (a * a + b * b)
        return float(-np.mean(y_bin * np.log(prob) + (1.0 - y_bin) * np.log(1.0 - prob)) + reg)

    res = minimize(nll, np.array([1.0, 1.0, 0.0]), method="L-BFGS-B", bounds=[(0.0, 10.0), (0.0, 10.0), (-5.0, 5.0)])
    if not res.success or not np.all(np.isfinite(res.x)):
        return (1.0, 1.0, 0.0)
    return (float(res.x[0]), float(res.x[1]), float(res.x[2]))


def apply_beta_calibration(
    probs: np.ndarray,
    params: tuple[float, float, float],
    *,
    eps: float = 1e-6,
) -> np.ndarray:
    """Aplica Beta Calibration a la confianza top-1 y renormaliza el resto."""
    a, b, c = params
    p = np.clip(np.asarray(probs, dtype=np.float64), eps, 1.0 - eps)
    p = p / p.sum(axis=1, keepdims=True)
    out = p.copy()
    pred = np.argmax(p, axis=1)
    row_idx = np.arange(len(pred))
    top = np.clip(p[row_idx, pred], eps, 1.0 - eps)
    cal = np.clip(_sigmoid(a * np.log(top) - b * np.log(1.0 - top) + c), 1e-4, 1.0 - 1e-4)
    rest = np.clip(1.0 - top, 1e-12, None)
    out *= ((1.0 - cal) / rest)[:, None]
    out[row_idx, pred] = cal
    return out / np.clip(out.sum(axis=1, keepdims=True), 1e-12, None)


def fit_platt_top1(
    val_probs: np.ndarray,
    gold_indices: Sequence[int],
    *,
    eps: float = 1e-6,
) -> tuple[float, float]:
    """Ajusta Platt Scaling (2 parámetros) sobre el logit de la confianza top-1."""
    p = np.clip(np.asarray(val_probs, dtype=np.float64), eps, 1.0 - eps)
    p = p / p.sum(axis=1, keepdims=True)
    pred = np.argmax(p, axis=1)
    top = np.clip(p[np.arange(len(pred)), pred], eps, 1.0 - eps)
    logits = np.log(top / (1.0 - top))
    y_bin = (pred == np.asarray(gold_indices, dtype=int)).astype(np.float64)

    def nll(params: np.ndarray) -> float:
        a, b = params
        prob = np.clip(_sigmoid(a * logits + b), eps, 1.0 - eps)
        return float(-np.mean(y_bin * np.log(prob) + (1.0 - y_bin) * np.log(1.0 - prob)) + 1e-3 * a * a)

    res = minimize(nll, np.array([1.0, 0.0]), method="L-BFGS-B", bounds=[(0.0, 10.0), (-5.0, 5.0)])
    if not res.success or not np.all(np.isfinite(res.x)):
        return (1.0, 0.0)
    return (float(res.x[0]), float(res.x[1]))


def apply_platt_top1(
    probs: np.ndarray,
    params: tuple[float, float],
    *,
    eps: float = 1e-6,
) -> np.ndarray:
    """Aplica Platt Scaling top-1 y renormaliza el resto proporcionalmente."""
    a, b = params
    p = np.clip(np.asarray(probs, dtype=np.float64), eps, 1.0 - eps)
    p = p / p.sum(axis=1, keepdims=True)
    out = p.copy()
    pred = np.argmax(p, axis=1)
    row_idx = np.arange(len(pred))
    top = np.clip(p[row_idx, pred], eps, 1.0 - eps)
    logits = np.log(top / (1.0 - top))
    cal = np.clip(_sigmoid(a * logits + b), 1e-4, 1.0 - 1e-4)
    rest = np.clip(1.0 - top, 1e-12, None)
    out *= ((1.0 - cal) / rest)[:, None]
    out[row_idx, pred] = cal
    return out / np.clip(out.sum(axis=1, keepdims=True), 1e-12, None)
