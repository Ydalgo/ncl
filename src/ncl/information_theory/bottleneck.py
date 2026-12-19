# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Information Bottleneck y Rate-Distortion para NCL.

Reexporta las utilidades canónicas definidas en ``entropy.py`` para evitar
duplicación de código y preservar compatibilidad de importaciones.
"""

from .entropy import (
    information_bottleneck_objective,
    estimate_ixz,
    estimate_izy,
    semantic_distortion,
    rate_distortion_curve,
)

__all__ = [
    "information_bottleneck_objective",
    "estimate_ixz",
    "estimate_izy",
    "semantic_distortion",
    "rate_distortion_curve",
]
