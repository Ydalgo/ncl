# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Teoría de la Información aplicada a comprensión lingüística.
"""

from .entropy import (
    shannon_entropy,
    conditional_entropy,
    mutual_information,
    kl_divergence,
    utterance_information_content,
    compression_ratio,
    mdl_score,
    information_bottleneck_objective,
    semantic_distortion,
)
from .selection import mutual_information_weights, predictive_entropy, top2_margin

__all__ = [
    "shannon_entropy",
    "conditional_entropy",
    "mutual_information",
    "kl_divergence",
    "utterance_information_content",
    "compression_ratio",
    "mdl_score",
    "information_bottleneck_objective",
    "semantic_distortion",
    "mutual_information_weights",
    "predictive_entropy",
    "top2_margin",
]