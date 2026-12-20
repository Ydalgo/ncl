# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Arquitectura híbrida modular ("Frankenstein") para NCL.
"""

from .db import DEFAULT_DB_PATH, ResultsDB
from .ensembles_extra import (
    condorcet_copeland_pool,
    median_prob_pool,
    shapley_coalition_weights,
    trimmed_mean_prob_pool,
)
from .fusion import fit_pool_weights, linear_prob_pool, log_opinion_pool
from .generator import (
    DEFAULT_PRUNED_TOKENS,
    compute_hybrid_metrics,
    discover_negative_patterns,
    generate_all_recipes,
    generate_cascade_recipes,
    generate_fusion_recipes,
    generate_single_recipes,
    generate_topology_recipes,
    load_pruned_tokens,
    run_cascade,
)
from .models_extra import (
    CosinePrototypeClassifier,
    SphericalCosinePrototypeClassifier,
    WeightedCosineKNNClassifier,
    borda_rank_pool,
    dempster_shafer_pool,
)
from .registry import ComponentRegistry, HybridRecipe, canonical_hybrid_name, recipe_hash
from .topologies import (
    apply_deontic_constraint_gate,
    run_consensus_arbiter,
    run_policy_cascade,
    run_residual_cascade,
)

__all__ = [
    "ComponentRegistry",
    "DEFAULT_DB_PATH",
    "DEFAULT_PRUNED_TOKENS",
    "HybridRecipe",
    "ResultsDB",
    "canonical_hybrid_name",
    "compute_hybrid_metrics",
    "condorcet_copeland_pool",
    "discover_negative_patterns",
    "fit_pool_weights",
    "generate_all_recipes",
    "generate_cascade_recipes",
    "generate_fusion_recipes",
    "generate_single_recipes",
    "generate_topology_recipes",
    "linear_prob_pool",
    "load_pruned_tokens",
    "log_opinion_pool",
    "median_prob_pool",
    "recipe_hash",
    "run_cascade",
    "run_consensus_arbiter",
    "run_policy_cascade",
    "run_residual_cascade",
    "shapley_coalition_weights",
    "trimmed_mean_prob_pool",
    "apply_deontic_constraint_gate",
    "borda_rank_pool",
    "dempster_shafer_pool",
    "CosinePrototypeClassifier",
    "SphericalCosinePrototypeClassifier",
    "WeightedCosineKNNClassifier",
]
