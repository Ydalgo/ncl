# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Métodos adicionales de agregación robusta y Teoría de Juegos / Elección Social:
- ``median_prob_pool``: mediana por clase (robusta a predicciones extremas).
- ``trimmed_mean_prob_pool``: media recortada descartando extremos.
- ``condorcet_copeland_pool``: votación por pares Condorcet/Copeland.
- ``shapley_coalition_weights``: valores de Shapley exactos para ``k <= 6``.
"""

from __future__ import annotations

import itertools
import math
from collections.abc import Sequence

import numpy as np
from sklearn.metrics import f1_score


def median_prob_pool(prob_list: Sequence[np.ndarray]) -> np.ndarray:
    """Fusión por mediana elemento a elemento (inmune a un experto extremo)."""
    if not prob_list:
        raise ValueError("prob_list no puede estar vacía")
    stack = np.stack([np.asarray(p, dtype=np.float64) for p in prob_list], axis=0)
    med = np.median(stack, axis=0)
    return med / np.clip(med.sum(axis=1, keepdims=True), 1e-12, None)


def trimmed_mean_prob_pool(prob_list: Sequence[np.ndarray], trim_k: int = 1) -> np.ndarray:
    """Media recortada descartando ``trim_k`` extremos por cada lado si ``k > 2*trim_k``."""
    if not prob_list:
        raise ValueError("prob_list no puede estar vacía")
    stack = np.stack([np.asarray(p, dtype=np.float64) for p in prob_list], axis=0)
    k = stack.shape[0]
    if k <= 2 * trim_k:
        mean = stack.mean(axis=0)
    else:
        sorted_s = np.sort(stack, axis=0)
        mean = sorted_s[trim_k : k - trim_k].mean(axis=0)
    return mean / np.clip(mean.sum(axis=1, keepdims=True), 1e-12, None)


def condorcet_copeland_pool(prob_list: Sequence[np.ndarray]) -> np.ndarray:
    """Puntuación Copeland por duelos de mayoría simple entre pares de clases."""
    if not prob_list:
        raise ValueError("prob_list no puede estar vacía")
    stack = np.stack([np.asarray(p, dtype=np.float64) for p in prob_list], axis=0)  # (m, n, C)
    _, n, n_cls = stack.shape
    scores = np.zeros((n, n_cls), dtype=np.float64)
    for i in range(n_cls):
        for j in range(i + 1, n_cls):
            votes_i = np.sum(stack[:, :, i] > stack[:, :, j], axis=0)
            votes_j = np.sum(stack[:, :, j] > stack[:, :, i], axis=0)
            scores[:, i] += (votes_i > votes_j).astype(np.float64) + 0.5 * (votes_i == votes_j)
            scores[:, j] += (votes_j > votes_i).astype(np.float64) + 0.5 * (votes_i == votes_j)
    scores = np.clip(scores, 1e-6, None)
    return scores / scores.sum(axis=1, keepdims=True)


def shapley_coalition_weights(
    val_prob_list: Sequence[np.ndarray],
    gold_indices: Sequence[int],
) -> list[float]:
    """Calcula valores de Shapley exactos en ``val`` usando Macro-F1 como utilidad."""
    m = len(val_prob_list)
    if m == 0:
        raise ValueError("val_prob_list no puede estar vacía")
    if m == 1:
        return [1.0]
    y = np.asarray(gold_indices, dtype=int)
    stack = np.stack([np.asarray(p, dtype=np.float64) for p in val_prob_list], axis=0)

    def utility(subset: tuple[int, ...]) -> float:
        if not subset:
            return 0.0
        avg = stack[list(subset)].mean(axis=0)
        return float(f1_score(y, np.argmax(avg, axis=1), average="macro", zero_division=0))

    cache: dict[tuple[int, ...], float] = {(): 0.0}
    for r in range(1, m + 1):
        for comb in itertools.combinations(range(m), r):
            cache[comb] = utility(comb)

    phi = np.zeros(m, dtype=np.float64)
    fact_m = float(math.factorial(m))
    for i in range(m):
        others = [j for j in range(m) if j != i]
        for r in range(m):
            weight = (math.factorial(r) * math.factorial(m - r - 1)) / fact_m
            for comb in itertools.combinations(others, r):
                with_i = tuple(sorted((*comb, i)))
                phi[i] += weight * (cache[with_i] - cache[comb])

    phi_pos = np.clip(phi, 1e-4, None)
    return [float(v) for v in (phi_pos / phi_pos.sum())]
