# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Clasificador de Mahalanobis regularizado con covarianza compartida estable.

Soporta tres estimadores intercambiables pensados para ``n`` pequeño y ``d`` alto:
- ``oas``: Oracle Approximating Shrinkage (analítico, sin hiperparámetros).
- ``ledoit_wolf``: Ledoit-Wolf shrinkage covariance.
- ``diag``: Mahalanobis diagonal (O(d), máxima estabilidad numérica).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from sklearn.covariance import OAS, LedoitWolf


class RegularizedMahalanobisClassifier:
    """Clasificador generativo por distancia de Mahalanobis regularizada."""

    def __init__(self, mode: str = "oas", temperature: float = 1.0, eps: float = 1e-6) -> None:
        if mode not in ("oas", "ledoit_wolf", "diag"):
            raise ValueError(f"mode no soportado: {mode}")
        self.mode = mode
        self.temperature = temperature
        self.eps = eps
        self.classes_: list[int] = []
        self.means_: np.ndarray | None = None
        self.precision_: np.ndarray | None = None
        self.diag_inv_var_: np.ndarray | None = None

    def fit(self, x: np.ndarray, y: Sequence[int]) -> RegularizedMahalanobisClassifier:
        mat = np.asarray(x, dtype=np.float64)
        labels = np.asarray(y, dtype=int)
        if mat.ndim != 2 or mat.shape[0] == 0:
            raise ValueError("x debe ser una matriz 2D no vacía")
        if mat.shape[0] != labels.shape[0]:
            raise ValueError("x e y deben tener el mismo número de ejemplos")
        self.classes_ = sorted(set(labels.tolist()))
        means = np.vstack([mat[labels == c].mean(axis=0) for c in self.classes_])
        self.means_ = means

        lbl2idx = {c: i for i, c in enumerate(self.classes_)}
        residuals = mat - means[[lbl2idx[int(c)] for c in labels]]

        if self.mode == "diag":
            var = residuals.var(axis=0) + self.eps
            self.diag_inv_var_ = 1.0 / var
            self.precision_ = None
        elif self.mode == "oas":
            est = OAS(assume_centered=True).fit(residuals)
            self.precision_ = np.asarray(est.precision_, dtype=np.float64)
            self.diag_inv_var_ = None
        else:
            est = LedoitWolf(assume_centered=True).fit(residuals)
            self.precision_ = np.asarray(est.precision_, dtype=np.float64)
            self.diag_inv_var_ = None
        return self

    def squared_distances(self, x: np.ndarray) -> np.ndarray:
        if self.means_ is None:
            raise RuntimeError("RegularizedMahalanobisClassifier no ajustado")
        mat = np.asarray(x, dtype=np.float64)
        n = mat.shape[0]
        k = self.means_.shape[0]
        dists = np.empty((n, k), dtype=np.float64)
        if self.mode == "diag" and self.diag_inv_var_ is not None:
            for c_idx in range(k):
                diff = mat - self.means_[c_idx]
                dists[:, c_idx] = np.sum((diff * diff) * self.diag_inv_var_, axis=1)
        elif self.precision_ is not None:
            for c_idx in range(k):
                diff = mat - self.means_[c_idx]
                dists[:, c_idx] = np.sum((diff @ self.precision_) * diff, axis=1)
        else:
            raise RuntimeError("Estado interno inválido")
        return np.clip(dists, 0.0, None)

    def predict_proba(self, x: np.ndarray) -> np.ndarray:
        d2 = self.squared_distances(x)
        # Escala por dimensión para evitar saturación en embeddings altos
        scale = float(max(self.means_.shape[1], 1)) if self.means_ is not None else 1.0
        logits = -0.5 * (d2 / scale) * self.temperature
        shifted = logits - logits.max(axis=1, keepdims=True)
        exp_s = np.exp(shifted)
        return exp_s / np.clip(exp_s.sum(axis=1, keepdims=True), 1e-12, None)
