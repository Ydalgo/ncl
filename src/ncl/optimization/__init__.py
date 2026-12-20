# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Motores de optimización matemática y decisión adaptativa para NCL.
"""

from .advanced_math import (
    PoincareBallPrototypeClassifier,
    SinkhornPrototypeClassifier,
    sinkhorn_distance,
    sparse_group_lasso_weights,
)
from .covariance import RegularizedMahalanobisClassifier
from .gating import run_entropy_cost_gate

__all__ = [
    "PoincareBallPrototypeClassifier",
    "RegularizedMahalanobisClassifier",
    "SinkhornPrototypeClassifier",
    "run_entropy_cost_gate",
    "sinkhorn_distance",
    "sparse_group_lasso_weights",
]
