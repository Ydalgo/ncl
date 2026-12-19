# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Operaciones de similitud y geometría del espacio vectorial para NCL.

Reexporta las funciones canónicas definidas en ``embeddings.py`` para evitar
duplicación de código y preservar compatibilidad de importaciones.
"""

from .embeddings import (
    cosine_similarity,
    cosine_similarity_matrix,
    find_semantic_neighbors,
    apply_pca,
    explain_variance_ratio,
    isotropy_score,
    anisotropy_direction,
    whiten_embeddings,
)

__all__ = [
    "cosine_similarity",
    "cosine_similarity_matrix",
    "find_semantic_neighbors",
    "apply_pca",
    "explain_variance_ratio",
    "isotropy_score",
    "anisotropy_direction",
    "whiten_embeddings",
]
