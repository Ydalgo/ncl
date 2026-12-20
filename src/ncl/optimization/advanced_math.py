# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Familias matemáticas experimentales adicionales:
1. ``sparse_group_lasso_weights``: regularización L1/L2 por grupos sobre ``ling26``.
2. ``sinkhorn_distance`` y ``SinkhornPrototypeClassifier``: Transporte Óptimo entrópico.
3. ``PoincareBallPrototypeClassifier``: geometría hiperbólica en la bola de Poincaré.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np


def sparse_group_lasso_weights(
    x: np.ndarray,
    y: Sequence[int],
    groups: Sequence[Sequence[int]],
    *,
    lam_group: float = 0.05,
    lam_l1: float = 0.02,
) -> np.ndarray:
    """Calcula pesos por rasgo aplicando encogimiento L1 y por grupo L2 (SGL ligero)."""
    mat = np.asarray(x, dtype=np.float64)
    labels = np.asarray(y, dtype=int)
    n_features = mat.shape[1]
    classes = sorted(set(labels.tolist()))

    # Puntuación discriminante ANOVA-F / correlación media entre clases
    global_mean = mat.mean(axis=0)
    between = np.zeros(n_features, dtype=np.float64)
    for cls in classes:
        mask = labels == cls
        diff = mat[mask].mean(axis=0) - global_mean
        between += float(mask.sum()) * (diff * diff)
    raw = np.sqrt(np.clip(between / max(mat.shape[0], 1), 0.0, None))
    if raw.max() > 1e-12:
        raw = raw / raw.max()

    # Soft-thresholding individual (L1)
    l1 = np.sign(raw) * np.maximum(np.abs(raw) - lam_l1, 0.0)
    # Soft-thresholding por grupo (L2)
    weights = l1.copy()
    for grp in groups:
        idx = np.asarray(list(grp), dtype=int)
        if idx.size == 0:
            continue
        g_norm = float(np.linalg.norm(l1[idx]))
        if g_norm <= lam_group or g_norm <= 1e-12:
            weights[idx] = 0.0
        else:
            weights[idx] = l1[idx] * (1.0 - lam_group / g_norm)
    return np.clip(weights, 0.0, None)


def sinkhorn_distance(
    cost_matrix: np.ndarray,
    a: np.ndarray | None = None,
    b: np.ndarray | None = None,
    *,
    reg: float = 0.2,
    n_iters: int = 30,
) -> float:
    """Distancia de Transporte Óptimo entrópico (algoritmo de Sinkhorn-Knopp)."""
    c = np.asarray(cost_matrix, dtype=np.float64)
    m, n = c.shape
    mu = np.full(m, 1.0 / m, dtype=np.float64) if a is None else np.asarray(a, dtype=np.float64)
    nu = np.full(n, 1.0 / n, dtype=np.float64) if b is None else np.asarray(b, dtype=np.float64)
    k_mat = np.exp(-c / max(reg, 1e-6))
    u = np.ones(m, dtype=np.float64)
    v = np.ones(n, dtype=np.float64)
    for _ in range(n_iters):
        u = mu / np.clip(k_mat @ v, 1e-12, None)
        v = nu / np.clip(k_mat.T @ u, 1e-12, None)
    plan = (u[:, None] * k_mat) * v[None, :]
    return float(np.sum(plan * c))


class SinkhornPrototypeClassifier:
    """Clasificador por Transporte Óptimo entrópico sobre bloques espectrales del embedding."""

    def __init__(self, n_bins: int = 16, reg: float = 0.15, temperature: float = 8.0) -> None:
        self.n_bins = int(n_bins)
        self.reg = float(reg)
        self.temperature = float(temperature)
        self.classes_: list[int] = []
        self.proto_hist_: np.ndarray | None = None
        self.cost_: np.ndarray | None = None

    def _to_dist(self, x: np.ndarray) -> np.ndarray:
        mat = np.asarray(x, dtype=np.float64)
        n, d = mat.shape
        bins = min(self.n_bins, d)
        chunks = np.array_split(np.abs(mat), bins, axis=1)
        hist = np.column_stack([ch.mean(axis=1) for ch in chunks])
        hist = np.clip(hist, 1e-9, None)
        return hist / hist.sum(axis=1, keepdims=True)

    def fit(self, x: np.ndarray, y: Sequence[int]) -> SinkhornPrototypeClassifier:
        dists = self._to_dist(x)
        labels = np.asarray(y, dtype=int)
        self.classes_ = sorted(set(labels.tolist()))
        self.proto_hist_ = np.vstack([dists[labels == c].mean(axis=0) for c in self.classes_])
        b = dists.shape[1]
        grid = np.linspace(0.0, 1.0, b)
        self.cost_ = np.abs(grid[:, None] - grid[None, :])
        return self

    def predict_proba(self, x: np.ndarray) -> np.ndarray:
        if self.proto_hist_ is None or self.cost_ is None:
            raise RuntimeError("SinkhornPrototypeClassifier no ajustado")
        dists = self._to_dist(x)
        n = dists.shape[0]
        n_cls = len(self.classes_)
        scores = np.empty((n, n_cls), dtype=np.float64)
        for i in range(n):
            for c_idx in range(n_cls):
                scores[i, c_idx] = -sinkhorn_distance(
                    self.cost_, dists[i], self.proto_hist_[c_idx], reg=self.reg, n_iters=15
                )
        logits = scores * self.temperature
        shifted = logits - logits.max(axis=1, keepdims=True)
        exp_s = np.exp(shifted)
        return exp_s / np.clip(exp_s.sum(axis=1, keepdims=True), 1e-12, None)


class PoincareBallPrototypeClassifier:
    """Clasificador por distancia hiperbólica en la bola de Poincaré (radio < 1)."""

    def __init__(self, max_norm: float = 0.85, temperature: float = 3.0) -> None:
        self.max_norm = float(max_norm)
        self.temperature = float(temperature)
        self.classes_: list[int] = []
        self.centroids_: np.ndarray | None = None

    def _project(self, x: np.ndarray) -> np.ndarray:
        mat = np.asarray(x, dtype=np.float64)
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        scale = np.where(norms > self.max_norm, self.max_norm / np.clip(norms, 1e-12, None), 1.0)
        return mat * scale

    def fit(self, x: np.ndarray, y: Sequence[int]) -> PoincareBallPrototypeClassifier:
        proj = self._project(x)
        labels = np.asarray(y, dtype=int)
        self.classes_ = sorted(set(labels.tolist()))
        self.centroids_ = self._project(np.vstack([proj[labels == c].mean(axis=0) for c in self.classes_]))
        return self

    def predict_proba(self, x: np.ndarray) -> np.ndarray:
        if self.centroids_ is None:
            raise RuntimeError("PoincareBallPrototypeClassifier no ajustado")
        u = self._project(x)
        v = self.centroids_
        u_sq = np.sum(u * u, axis=1, keepdims=True)
        v_sq = np.sum(v * v, axis=1, keepdims=True).T
        diff_sq = np.clip(u_sq + v_sq - 2.0 * (u @ v.T), 0.0, None)
        denom = np.clip((1.0 - u_sq) * (1.0 - v_sq), 1e-9, None)
        arg = np.clip(1.0 + 2.0 * diff_sq / denom, 1.0 + 1e-12, 1e8)
        dist = np.arccosh(arg)
        logits = -dist * self.temperature
        shifted = logits - logits.max(axis=1, keepdims=True)
        exp_s = np.exp(shifted)
        return exp_s / np.clip(exp_s.sum(axis=1, keepdims=True), 1e-12, None)
