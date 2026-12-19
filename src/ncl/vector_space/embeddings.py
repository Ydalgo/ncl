# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Álgebra Lineal y Espacios Vectoriales para NCL.
- Embeddings estáticos (Model2Vec, fastText)
- Similitud coseno, prototipos, k-NN
- Reducción dimensional (PCA)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Dict, Tuple, Optional, Union
import numpy as np
from pathlib import Path


class EmbeddingModel(ABC):
    """Interfaz común para modelos de embeddings."""

    @abstractmethod
    def encode(self, texts: List[str]) -> np.ndarray:
        """Retorna embeddings shape (n_texts, dim)."""
        pass

    @abstractmethod
    def encode_single(self, text: str) -> np.ndarray:
        """Retorna embedding shape (dim,)."""
        pass

    @property
    @abstractmethod
    def dimension(self) -> int:
        pass

    @property
    @abstractmethod
    def model_size_mb(self) -> float:
        """Tamaño en disco / RAM aproximado."""
        pass


class Model2VecWrapper(EmbeddingModel):
    """
    Wrapper para Model2Vec (embeddings estáticos destilados).
    Modelo recomendado: potion-multilingual-128M (256 dim, 101 idiomas, ~50MB)
    """

    def __init__(self, model_name: str = "minishlab/potion-multilingual-128M"):
        try:
            from model2vec import StaticModel
            self.model = StaticModel.from_pretrained(model_name)
        except ImportError:
            raise ImportError("Instala model2vec: pip install model2vec")

    def encode(self, texts: List[str]) -> np.ndarray:
        return self.model.encode(texts)

    def encode_single(self, text: str) -> np.ndarray:
        return self.model.encode([text])[0]

    @property
    def dimension(self) -> int:
        return self.model.embedding.shape[1]

    @property
    def model_size_mb(self) -> float:
        embedding = getattr(self.model, "embedding", None)
        if embedding is not None and hasattr(embedding, "nbytes"):
            return float(embedding.nbytes) / (1024 * 1024)
        return 0.0


class FastTextWrapper(EmbeddingModel):
    """Wrapper para fastText (subword n-grams, muy ligero)."""

    def __init__(self, model_path: str):
        self.model_path = model_path
        try:
            import fasttext
            self.model = fasttext.load_model(model_path)
        except ImportError:
            raise ImportError("Instala fasttext: pip install fasttext")

    def encode(self, texts: List[str]) -> np.ndarray:
        return np.array([self.model.get_sentence_vector(t) for t in texts])

    def encode_single(self, text: str) -> np.ndarray:
        return self.model.get_sentence_vector(text)

    @property
    def dimension(self) -> int:
        return self.model.get_dimension()

    @property
    def model_size_mb(self) -> float:
        path = Path(self.model_path)
        return path.stat().st_size / (1024 * 1024) if path.exists() else 0.0


class StaticEmbeddingIndex:
    """
    Índice de embeddings estáticos para búsqueda por prototipos / k-NN.
    Útil para clasificación few-shot sin reentrenar.
    """

    def __init__(self, embedder: EmbeddingModel):
        self.embedder = embedder
        self.prototypes: Dict[str, np.ndarray] = {}  # label -> centroid
        self.prototype_counts: Dict[str, int] = {}
        self.prototype_examples: Dict[str, List[str]] = {}

    def add_prototype(self, label: str, texts: List[str]):
        """Añade/actualiza prototipo para una etiqueta."""
        embs = self.embedder.encode(texts)
        centroid = embs.mean(axis=0)
        centroid = centroid / (np.linalg.norm(centroid) + 1e-8)

        if label in self.prototypes:
            # Actualización incremental y re-normalización a norma unitaria
            n = self.prototype_counts[label]
            updated = (self.prototypes[label] * n + centroid * len(texts)) / (n + len(texts))
            self.prototypes[label] = updated / (np.linalg.norm(updated) + 1e-8)
            self.prototype_counts[label] += len(texts)
        else:
            self.prototypes[label] = centroid
            self.prototype_counts[label] = len(texts)

        self.prototype_examples.setdefault(label, []).extend(texts)

    def predict(self, text: str, k: int = 1) -> List[Tuple[str, float]]:
        """Predice etiqueta por similitud coseno a prototipos."""
        query_emb = self.embedder.encode_single(text)
        query_emb = query_emb / (np.linalg.norm(query_emb) + 1e-8)

        scores = []
        for label, proto in self.prototypes.items():
            sim = float(np.dot(query_emb, proto))
            scores.append((label, sim))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:k]

    def predict_batch(self, texts: List[str], k: int = 1) -> List[List[Tuple[str, float]]]:
        return [self.predict(t, k) for t in texts]


# --- Similitud y operaciones vectoriales ---

def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Similitud coseno entre dos vectores."""
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8))


def cosine_similarity_matrix(embeddings: np.ndarray) -> np.ndarray:
    """Matriz de similitud coseno (n, n)."""
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-8
    normalized = embeddings / norms
    return normalized @ normalized.T


def find_semantic_neighbors(query_emb: np.ndarray,
                            corpus_embs: np.ndarray,
                            corpus_texts: List[str],
                            top_k: int = 5,
                            threshold: float = 0.0) -> List[Tuple[str, float]]:
    """Vecinos semánticos más cercanos."""
    sims = cosine_similarity_matrix(np.vstack([query_emb.reshape(1, -1), corpus_embs]))[0, 1:]
    indices = np.argsort(sims)[::-1]
    return [(corpus_texts[i], float(sims[i])) for i in indices[:top_k] if sims[i] >= threshold]


# --- Reducción dimensional ---

def apply_pca(embeddings: np.ndarray, n_components: int) -> Tuple[np.ndarray, np.ndarray]:
    """
    PCA para reducir dimensionalidad.
    Retorna (embeddings_reducidos, componentes_principales).
    """
    from sklearn.decomposition import PCA
    pca = PCA(n_components=n_components)
    reduced = pca.fit_transform(embeddings)
    return reduced, pca.components_


def explain_variance_ratio(embeddings: np.ndarray, n_components: int = 10) -> np.ndarray:
    """Ratio de varianza explicada por componentes."""
    from sklearn.decomposition import PCA
    pca = PCA(n_components=min(n_components, embeddings.shape[1]))
    pca.fit(embeddings)
    return pca.explained_variance_ratio_


# --- Métricas de calidad de espacio vectorial ---

def isotropy_score(embeddings: np.ndarray) -> float:
    """
    Mide isotropía del espacio (ideal = 1).
    Embeddings anisotrópicos degradan similitud coseno.
    """
    # Covarianza
    centered = embeddings - embeddings.mean(axis=0)
    cov = centered.T @ centered / len(embeddings)
    eigvals = np.linalg.eigvalsh(cov)
    return float(eigvals.min() / (eigvals.max() + 1e-8))


def anisotropy_direction(embeddings: np.ndarray) -> np.ndarray:
    """Dirección principal de anisotropía (para corregir)."""
    centered = embeddings - embeddings.mean(axis=0)
    cov = centered.T @ centered / len(embeddings)
    eigvals, eigvecs = np.linalg.eigh(cov)
    return eigvecs[:, -1]  # Eigenvector con mayor eigenvalue


def whiten_embeddings(embeddings: np.ndarray) -> np.ndarray:
    """Blanqueo (whitening) para mejorar isotropía."""
    centered = embeddings - embeddings.mean(axis=0)
    cov = centered.T @ centered / len(embeddings)
    eigvals, eigvecs = np.linalg.eigh(cov)
    # Regularización
    eigvals = np.maximum(eigvals, 1e-6)
    whitening_matrix = eigvecs @ np.diag(1.0 / np.sqrt(eigvals)) @ eigvecs.T
    return centered @ whitening_matrix