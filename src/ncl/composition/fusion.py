# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Fusión de probabilidades / logits para híbridos Frankenstein en NCL.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from scipy.optimize import minimize


def linear_prob_pool(
    prob_list: Sequence[np.ndarray],
    weights: Sequence[float] | None = None,
) -> np.ndarray:
    """Mezcla lineal convexa ``Σ w_k p_k`` de matrices de probabilidad ``(n, C)``."""
    if not prob_list:
        raise ValueError("prob_list no puede estar vacía")
    w = (
        np.full(len(prob_list), 1.0 / len(prob_list), dtype=float)
        if weights is None
        else np.asarray(weights, dtype=float)
    )
    w = w / np.clip(w.sum(), 1e-12, None)
    combined = np.zeros_like(prob_list[0], dtype=float)
    for weight, probs in zip(w, prob_list, strict=True):
        combined += weight * np.asarray(probs, dtype=float)
    return combined / np.clip(combined.sum(axis=1, keepdims=True), 1e-12, None)


def log_opinion_pool(
    prob_list: Sequence[np.ndarray],
    weights: Sequence[float] | None = None,
    eps: float = 1e-12,
) -> np.ndarray:
    """Fusión en espacio de log-probabilidades (Product of Experts ponderado)."""
    if not prob_list:
        raise ValueError("prob_list no puede estar vacía")
    w = (
        np.full(len(prob_list), 1.0 / len(prob_list), dtype=float)
        if weights is None
        else np.asarray(weights, dtype=float)
    )
    w = w / np.clip(w.sum(), 1e-12, None)
    log_sum = np.zeros_like(prob_list[0], dtype=float)
    for weight, probs in zip(w, prob_list, strict=True):
        log_sum += weight * np.log(np.clip(np.asarray(probs, dtype=float), eps, 1.0))
    shifted = log_sum - log_sum.max(axis=1, keepdims=True)
    exp_scores = np.exp(shifted)
    return exp_scores / np.clip(exp_scores.sum(axis=1, keepdims=True), 1e-12, None)


def fit_pool_weights(
    val_prob_list: Sequence[np.ndarray],
    gold_indices: Sequence[int],
    *,
    mode: str = "log",
    eps: float = 1e-12,
) -> list[float]:
    """Ajusta pesos convexos ``w >= 0, Σ w_k = 1`` minimizando NLL en ``val``."""
    k = len(val_prob_list)
    if k == 0:
        raise ValueError("val_prob_list no puede estar vacía")
    if k == 1:
        return [1.0]
    y = np.asarray(gold_indices, dtype=int)
    pool_fn = log_opinion_pool if mode == "log" else linear_prob_pool

    def nll(raw_w: np.ndarray) -> float:
        w = np.clip(raw_w, 0.0, 1.0)
        if w.sum() <= 1e-12:
            w = np.full(k, 1.0 / k)
        probs = pool_fn(val_prob_list, w)
        chosen = np.clip(probs[np.arange(len(y)), y], eps, 1.0)
        return float(-np.mean(np.log(chosen)))

    init = np.full(k, 1.0 / k, dtype=float)
    res = minimize(
        nll,
        init,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * k,
        constraints=[{"type": "eq", "fun": lambda w: float(np.sum(w) - 1.0)}],
    )
    if not res.success or not np.all(np.isfinite(res.x)):
        return [round(1.0 / k, 6)] * k
    w_opt = np.clip(res.x, 0.0, 1.0)
    w_opt = w_opt / np.clip(w_opt.sum(), 1e-12, None)
    return [round(float(x), 4) for x in w_opt]
