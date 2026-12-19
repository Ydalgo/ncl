# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Arquitectura híbrida modular ("Frankenstein") para NCL.
"""

from .fusion import fit_pool_weights, linear_prob_pool, log_opinion_pool
from .registry import ComponentRegistry, HybridRecipe, canonical_hybrid_name, recipe_hash

__all__ = [
    "ComponentRegistry",
    "HybridRecipe",
    "canonical_hybrid_name",
    "recipe_hash",
    "fit_pool_weights",
    "linear_prob_pool",
    "log_opinion_pool",
]
