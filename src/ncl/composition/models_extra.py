# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Nuevas familias matemáticas ligeras para la batidora Frankenstein:
- ``CosinePrototypeClassifier``: geometría pura de centroides unitarios + softmax coseno.
- ``borda_rank_pool``: fusión por rangos (Teoría de Elección Social / Borda Count),
  inmune a escalas de probabilidad mal calibradas.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np


class CosinePrototypeClassifier:
    """Clasificador geométrico por prototipos de clase con similitud coseno."""

    def __init__(self, temperature: float = 10.0) -> None:
        self.temperature = temperature
        self.classes_: list[int] = []
        self.centroids_: np.ndarray | None = None

    def fit(self, x: np.ndarray, y: Sequence[int]) -> CosinePrototypeClassifier:
        mat = np.asarray(x, dtype=np.float64)
        labels = np.asarray(y, dtype=int)
        self.classes_ = sorted(set(labels.tolist()))
        centroids: list[np.ndarray] = []
        for cls in self.classes_:
            mean_vec = mat[labels == cls].mean(axis=0)
            norm = float(np.linalg.norm(mean_vec))
            centroids.append(mean_vec / norm if norm > 1e-12 else mean_vec)
        self.centroids_ = np.vstack(centroids)
        return self

    def predict_proba(self, x: np.ndarray) -> np.ndarray:
        if self.centroids_ is None:
            raise RuntimeError("CosinePrototypeClassifier no ajustado")
        mat = np.asarray(x, dtype=np.float64)
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        normed = mat / np.clip(norms, 1e-12, None)
        sims = normed @ self.centroids_.T
        logits = sims * self.temperature
        shifted = logits - logits.max(axis=1, keepdims=True)
        exp_scores = np.exp(shifted)
        return exp_scores / np.clip(exp_scores.sum(axis=1, keepdims=True), 1e-12, None)


def borda_rank_pool(
    prob_list: Sequence[np.ndarray],
    weights: Sequence[float] | None = None,
) -> np.ndarray:
    """Combina matrices de probabilidad mediante votación ponderada por Borda Count."""
    if not prob_list:
        raise ValueError("prob_list no puede estar vacía")
    k = len(prob_list)
    n, n_cls = prob_list[0].shape
    w = (
        np.full(k, 1.0 / k, dtype=float)
        if weights is None
        else np.asarray(weights, dtype=float)
    )
    w = w / np.clip(w.sum(), 1e-12, None)

    scores = np.zeros((n, n_cls), dtype=float)
    for weight, probs in zip(w, prob_list, strict=True):
        order = np.argsort(np.asarray(probs, dtype=float), axis=1)
        ranks = np.empty_like(order, dtype=float)
        row_idx = np.arange(n)[:, None]
        ranks[row_idx, order] = np.arange(n_cls, dtype=float)[None, :]
        scores += weight * ranks

    totals = np.clip(scores.sum(axis=1, keepdims=True), 1e-12, None)
    return scores / totals
