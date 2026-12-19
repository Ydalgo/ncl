# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Álgebra Lineal y Espacios Vectoriales para NCL.
"""

from .embeddings import (
    EmbeddingModel,
    Model2VecWrapper,
    FastTextWrapper,
    StaticEmbeddingIndex,
    cosine_similarity,
    cosine_similarity_matrix,
    find_semantic_neighbors,
    apply_pca,
    explain_variance_ratio,
    isotropy_score,
    anisotropy_direction,
    whiten_embeddings,
)
from .geometry import AllButTheTop, MahalanobisOOD, Whitener

__all__ = [
    "EmbeddingModel",
    "Model2VecWrapper",
    "FastTextWrapper",
    "StaticEmbeddingIndex",
    "cosine_similarity",
    "cosine_similarity_matrix",
    "find_semantic_neighbors",
    "apply_pca",
    "explain_variance_ratio",
    "isotropy_score",
    "anisotropy_direction",
    "whiten_embeddings",
    "AllButTheTop",
    "MahalanobisOOD",
    "Whitener",
]