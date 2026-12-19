# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Arquitectura híbrida modular ("Frankenstein") para NCL.
"""

from .db import DEFAULT_DB_PATH, ResultsDB
from .fusion import fit_pool_weights, linear_prob_pool, log_opinion_pool
from .generator import (
    compute_hybrid_metrics,
    discover_negative_patterns,
    generate_all_recipes,
    generate_cascade_recipes,
    generate_fusion_recipes,
    generate_single_recipes,
    run_cascade,
)
from .registry import ComponentRegistry, HybridRecipe, canonical_hybrid_name, recipe_hash

__all__ = [
    "ComponentRegistry",
    "DEFAULT_DB_PATH",
    "HybridRecipe",
    "ResultsDB",
    "canonical_hybrid_name",
    "compute_hybrid_metrics",
    "discover_negative_patterns",
    "fit_pool_weights",
    "generate_all_recipes",
    "generate_cascade_recipes",
    "generate_fusion_recipes",
    "generate_single_recipes",
    "linear_prob_pool",
    "log_opinion_pool",
    "recipe_hash",
    "run_cascade",
]
