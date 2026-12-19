# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Transformaciones geométricas independientes y detección OOD (Mahalanobis).

Diseñadas como piezas intercambiables para hibridaciones Frankenstein sobre
cualquier espacio de embeddings (TF-IDF SVD, Model2Vec, MiniLM, fastText).
"""

from __future__ import annotations

import numpy as np


def _l2_normalize(mat: np.ndarray, eps: float = 1e-8) -> np.ndarray:
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    return mat / np.clip(norms, eps, None)


class Whitener:
    """Blanqueo ZCA regularizado ajustado solo en ``train``."""

    def __init__(self, eps: float = 1e-4) -> None:
        self.eps = eps
        self.mean_: np.ndarray | None = None
        self.matrix_: np.ndarray | None = None

    def fit(self, embeddings: np.ndarray) -> Whitener:
        x = np.asarray(embeddings, dtype=np.float64)
        self.mean_ = x.mean(axis=0)
        centered = x - self.mean_
        cov = (centered.T @ centered) / max(len(x), 1)
        eigvals, eigvecs = np.linalg.eigh(cov)
        eigvals = np.maximum(eigvals, self.eps)
        self.matrix_ = eigvecs @ np.diag(1.0 / np.sqrt(eigvals)) @ eigvecs.T
        return self

    def transform(self, embeddings: np.ndarray) -> np.ndarray:
        if self.mean_ is None or self.matrix_ is None:
            raise RuntimeError("Whitener no ajustado; llama a fit() primero")
        x = np.asarray(embeddings, dtype=np.float64)
        return _l2_normalize((x - self.mean_) @ self.matrix_).astype(np.float32)

    def fit_transform(self, embeddings: np.ndarray) -> np.ndarray:
        return self.fit(embeddings).transform(embeddings)


class AllButTheTop:
    """Centra y proyecta fuera las ``n_components`` direcciones dominantes."""

    def __init__(self, n_components: int = 1) -> None:
        self.n_components = n_components
        self.mean_: np.ndarray | None = None
        self.top_dirs_: np.ndarray | None = None

    def fit(self, embeddings: np.ndarray) -> AllButTheTop:
        x = np.asarray(embeddings, dtype=np.float64)
        self.mean_ = x.mean(axis=0)
        centered = x - self.mean_
        cov = (centered.T @ centered) / max(len(x), 1)
        _eigvals, eigvecs = np.linalg.eigh(cov)
        k = min(self.n_components, eigvecs.shape[1])
        self.top_dirs_ = eigvecs[:, -k:]
        return self

    def transform(self, embeddings: np.ndarray) -> np.ndarray:
        if self.mean_ is None or self.top_dirs_ is None:
            raise RuntimeError("AllButTheTop no ajustado; llama a fit() primero")
        x = np.asarray(embeddings, dtype=np.float64) - self.mean_
        proj = (x @ self.top_dirs_) @ self.top_dirs_.T
        return _l2_normalize(x - proj).astype(np.float32)

    def fit_transform(self, embeddings: np.ndarray) -> np.ndarray:
        return self.fit(embeddings).transform(embeddings)


class MahalanobisOOD:
    """Detector OOD ligero mediante distancia de Mahalanobis al centroide más cercano."""

    def __init__(self, reg: float = 1e-2) -> None:
        self.reg = reg
        self.centroids_: list[np.ndarray] = []
        self.precision_: np.ndarray | None = None

    def fit(self, embeddings: np.ndarray, labels: np.ndarray) -> MahalanobisOOD:
        x = np.asarray(embeddings, dtype=np.float64)
        y = np.asarray(labels)
        classes = sorted(set(y.tolist()))
        self.centroids_ = [x[y == c].mean(axis=0) for c in classes]

        residuals = np.vstack([x[y == c] - self.centroids_[i] for i, c in enumerate(classes)])
        cov = (residuals.T @ residuals) / max(len(residuals), 1)
        cov += np.eye(cov.shape[0]) * self.reg
        self.precision_ = np.linalg.pinv(cov)
        return self

    def min_distances(self, embeddings: np.ndarray) -> np.ndarray:
        if self.precision_ is None or not self.centroids_:
            raise RuntimeError("MahalanobisOOD no ajustado; llama a fit() primero")
        x = np.asarray(embeddings, dtype=np.float64)
        dists = np.empty((x.shape[0], len(self.centroids_)), dtype=np.float64)
        for i, centroid in enumerate(self.centroids_):
            diff = x - centroid
            dists[:, i] = np.sqrt(np.maximum(np.sum((diff @ self.precision_) * diff, axis=1), 0.0))
        return dists.min(axis=1)
