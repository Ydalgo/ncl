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
        if mat.ndim != 2 or mat.shape[0] == 0:
            raise ValueError("x debe ser una matriz 2D no vacía")
        if mat.shape[0] != labels.shape[0]:
            raise ValueError("x e y deben tener el mismo número de ejemplos")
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


class SphericalCosinePrototypeClassifier(CosinePrototypeClassifier):
    """Prototipo esférico: normaliza cada vector antes de promediar el centroide."""

    def __init__(self, temperature: float = 10.0, global_shrink: float = 0.0) -> None:
        super().__init__(temperature=temperature)
        self.global_shrink = global_shrink

    def fit(self, x: np.ndarray, y: Sequence[int]) -> SphericalCosinePrototypeClassifier:
        mat = np.asarray(x, dtype=np.float64)
        labels = np.asarray(y, dtype=int)
        if mat.ndim != 2 or mat.shape[0] == 0:
            raise ValueError("x debe ser una matriz 2D no vacía")
        if mat.shape[0] != labels.shape[0]:
            raise ValueError("x e y deben tener el mismo número de ejemplos")
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        unit = mat / np.clip(norms, 1e-12, None)
        global_mean = unit.mean(axis=0)
        self.classes_ = sorted(set(labels.tolist()))
        centroids: list[np.ndarray] = []
        for cls in self.classes_:
            mean_vec = unit[labels == cls].mean(axis=0)
            if self.global_shrink > 0.0:
                mean_vec = (1.0 - self.global_shrink) * mean_vec + self.global_shrink * global_mean
            norm = float(np.linalg.norm(mean_vec))
            centroids.append(mean_vec / norm if norm > 1e-12 else mean_vec)
        self.centroids_ = np.vstack(centroids)
        return self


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


class WeightedCosineKNNClassifier:
    """Clasificador k-NN ponderado por similitud coseno con softmax de temperatura."""

    def __init__(self, n_neighbors: int = 11, temperature: float = 12.0) -> None:
        self.n_neighbors = n_neighbors
        self.temperature = temperature
        self.classes_: list[int] = []
        self._x_norm: np.ndarray | None = None
        self._y_idx: np.ndarray | None = None

    def fit(self, x: np.ndarray, y: Sequence[int]) -> WeightedCosineKNNClassifier:
        mat = np.asarray(x, dtype=np.float64)
        labels = np.asarray(y, dtype=int)
        if mat.ndim != 2 or mat.shape[0] == 0:
            raise ValueError("x debe ser una matriz 2D no vacía")
        if mat.shape[0] != labels.shape[0]:
            raise ValueError("x e y deben tener el mismo número de ejemplos")
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        self._x_norm = mat / np.clip(norms, 1e-12, None)
        self.classes_ = sorted(set(labels.tolist()))
        lbl2idx = {cls: i for i, cls in enumerate(self.classes_)}
        self._y_idx = np.asarray([lbl2idx[int(v)] for v in labels], dtype=int)
        return self

    def predict_proba(self, x: np.ndarray) -> np.ndarray:
        if self._x_norm is None or self._y_idx is None:
            raise RuntimeError("WeightedCosineKNNClassifier no ajustado")
        mat = np.asarray(x, dtype=np.float64)
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        normed = mat / np.clip(norms, 1e-12, None)
        sims = normed @ self._x_norm.T
        n, n_train = sims.shape
        k = min(self.n_neighbors, n_train)
        n_cls = len(self.classes_)
        out = np.zeros((n, n_cls), dtype=float)
        top_idx = np.argpartition(-sims, kth=k - 1, axis=1)[:, :k]
        for i in range(n):
            idx = top_idx[i]
            s = sims[i, idx] * self.temperature
            s = s - s.max()
            w = np.exp(s)
            w /= np.clip(w.sum(), 1e-12, None)
            np.add.at(out[i], self._y_idx[idx], w)
        return out / np.clip(out.sum(axis=1, keepdims=True), 1e-12, None)


def dempster_shafer_pool(
    prob_list: Sequence[np.ndarray],
    *,
    ignorance_power: float = 1.0,
) -> tuple[np.ndarray, float]:
    """Combina expertos con la regla de Dempster-Shafer e ignorancia explícita ``Ω``.

    Cada fuente ``s`` asigna masa de creencia ``m_s(c) = (1 - u_s) * p_s(c)`` y
    masa de ignorancia ``m_s(Ω) = u_s``, donde ``u_s = H_norm(p_s) ** ignorance_power``.
    Devuelve ``(probabilidad_pignística, conflicto_medio_K)``.
    """
    if not prob_list:
        raise ValueError("prob_list no puede estar vacía")
    eps = 1e-12
    n, n_cls = prob_list[0].shape
    log_c = float(np.log(max(n_cls, 2)))

    # Estado inicial vacio: masa total en Ω
    m_cls = np.zeros((n, n_cls), dtype=float)
    m_omega = np.ones(n, dtype=float)
    conflicts: list[float] = []

    for idx_src, raw in enumerate(prob_list):
        p = np.clip(np.asarray(raw, dtype=float), eps, 1.0)
        p = p / p.sum(axis=1, keepdims=True)
        h_norm = -np.sum(p * np.log(p), axis=1) / log_c
        u = np.clip(h_norm, 0.0, 0.99) ** ignorance_power
        b_cls = (1.0 - u)[:, None] * p
        b_omega = u

        if idx_src == 0:
            m_cls = b_cls
            m_omega = b_omega
            continue

        # Combinación de Dempster para masas focales singletons + Ω
        new_cls = m_cls * b_cls + m_cls * b_omega[:, None] + m_omega[:, None] * b_cls
        new_omega = m_omega * b_omega
        norm = new_cls.sum(axis=1) + new_omega
        k_conflict = np.clip(1.0 - norm, 0.0, 1.0)
        conflicts.append(float(k_conflict.mean()))

        safe_norm = np.clip(norm, eps, None)
        m_cls = new_cls / safe_norm[:, None]
        m_omega = new_omega / safe_norm

    # Transformación pignística: reparte la ignorancia remanente uniformemente
    pignistic = m_cls + (m_omega / float(n_cls))[:, None]
    pignistic = pignistic / np.clip(pignistic.sum(axis=1, keepdims=True), eps, None)
    mean_k = float(np.mean(conflicts)) if conflicts else 0.0
    return pignistic, mean_k

