# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Motores de optimización matemática y decisión adaptativa para NCL.
"""

from .covariance import RegularizedMahalanobisClassifier
from .gating import run_entropy_cost_gate

__all__ = [
    "RegularizedMahalanobisClassifier",
    "run_entropy_cost_gate",
]
