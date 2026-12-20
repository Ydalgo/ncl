# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Difusión armónica sobre Laplaciano de grafo (Label Spreading).

Construye un grafo de afinidad simétrico sobre embeddings normalizados y
propaga etiquetas de ``train`` usando la solución en forma cerrada del
sistema regularizado ``(I - alpha * S) F = (1 - alpha) Y``.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np


class GraphLaplacianClassifier:
    """Clasificador transductivo/inductivo por difusión en Laplaciano normalizado."""

    def __init__(self, alpha: float = 0.5, gamma: float = 10.0) -> None:
        self.alpha = float(alpha)
        self.gamma = float(gamma)
        self.classes_: list[int] = []
        self._x_norm: np.ndarray | None = None
        self._y_oh: np.ndarray | None = None
        self._smoothed_y: np.ndarray | None = None

    def fit(self, x: np.ndarray, y: Sequence[int]) -> GraphLaplacianClassifier:
        mat = np.asarray(x, dtype=np.float64)
        labels = np.asarray(y, dtype=int)
        if mat.ndim != 2 or mat.shape[0] == 0:
            raise ValueError("x debe ser una matriz 2D no vacía")
        if mat.shape[0] != labels.shape[0]:
            raise ValueError("x e y deben tener el mismo número de ejemplos")
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        x_norm = mat / np.clip(norms, 1e-12, None)
        self._x_norm = x_norm

        self.classes_ = sorted(set(labels.tolist()))
        lbl2idx = {c: i for i, c in enumerate(self.classes_)}
        n, n_cls = x_norm.shape[0], len(self.classes_)
        y_oh = np.zeros((n, n_cls), dtype=np.float64)
        for i, lbl in enumerate(labels):
            y_oh[i, lbl2idx[int(lbl)]] = 1.0
        self._y_oh = y_oh

        # Matriz de afinidad RBF sobre distancia coseno
        cos_sim = np.clip(x_norm @ x_norm.T, -1.0, 1.0)
        w = np.exp(-self.gamma * np.clip(1.0 - cos_sim, 0.0, 2.0))
        np.fill_diagonal(w, 0.0)
        deg = np.clip(w.sum(axis=1), 1e-12, None)
        d_inv_sqrt = 1.0 / np.sqrt(deg)
        s_norm = (d_inv_sqrt[:, None] * w) * d_inv_sqrt[None, :]

        # Solución exacta: (I - alpha S) F = (1 - alpha) Y
        eye = np.eye(n, dtype=np.float64)
        f_mat = np.linalg.solve(eye - self.alpha * s_norm, (1.0 - self.alpha) * y_oh)
        f_mat = np.clip(f_mat, 1e-12, None)
        self._smoothed_y = f_mat / f_mat.sum(axis=1, keepdims=True)
        return self

    def predict_proba(self, x: np.ndarray) -> np.ndarray:
        if self._x_norm is None or self._smoothed_y is None:
            raise RuntimeError("GraphLaplacianClassifier no ajustado")
        mat = np.asarray(x, dtype=np.float64)
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        x_norm = mat / np.clip(norms, 1e-12, None)
        cos_sim = np.clip(x_norm @ self._x_norm.T, -1.0, 1.0)
        w_test = np.exp(-self.gamma * np.clip(1.0 - cos_sim, 0.0, 2.0))
        raw = w_test @ self._smoothed_y
        raw = np.clip(raw, 1e-12, None)
        return raw / raw.sum(axis=1, keepdims=True)
