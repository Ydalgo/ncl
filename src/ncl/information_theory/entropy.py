# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Teoría de la Información (Shannon) aplicada a comprensión lingüística.
- Entropía de Shannon
- Información mutua
- Minimum Description Length (MDL)
- Information Bottleneck
"""

from __future__ import annotations
import math
from collections import Counter
from typing import List, Dict, Tuple, Optional
import numpy as np


def shannon_entropy(probs: List[float]) -> float:
    """Entropía de Shannon H(X) = -Σ p(x) log₂ p(x)."""
    return -sum(p * math.log2(p) for p in probs if p > 0)


def conditional_entropy(joint_probs: Dict[Tuple, float], marginal_probs: Dict[any, float]) -> float:
    """Entropía condicional H(Y|X) = -Σ p(x,y) log₂ p(y|x) = Σ p(x,y) log₂ (p(x)/p(x,y))."""
    h = 0.0
    for (x, _y), p_xy in joint_probs.items():
        p_x = marginal_probs.get(x, 0.0)
        if p_x > 0 and p_xy > 0:
            h += p_xy * math.log2(p_x / p_xy)
    return h


def mutual_information(joint_probs: Dict[Tuple, float],
                       marginal_x: Dict[any, float],
                       marginal_y: Dict[any, float]) -> float:
    """Información mutua I(X;Y) = Σ p(x,y) log(p(x,y)/(p(x)p(y)))."""
    mi = 0.0
    for (x, y), p_xy in joint_probs.items():
        p_x = marginal_x.get(x, 0)
        p_y = marginal_y.get(y, 0)
        if p_x > 0 and p_y > 0 and p_xy > 0:
            mi += p_xy * math.log2(p_xy / (p_x * p_y))
    return mi


def kl_divergence(p: Dict[any, float], q: Dict[any, float]) -> float:
    """Divergencia KL D_KL(P||Q) = Σ p(x) log(p(x)/q(x))."""
    return sum(p[x] * math.log2(p[x] / q.get(x, 1e-10)) for x in p if p[x] > 0)


# --- Aplicación a lenguaje ---

def utterance_information_content(text: str, vocab_probs: Dict[str, float]) -> float:
    """
    Información de una utterance = -log P(utterance).
    Aproximación: suma de -log P(word) asumiendo independencia.
    """
    words = text.lower().split()
    return -sum(math.log2(vocab_probs.get(w, 1e-10)) for w in words)


def compression_ratio(original_bits: float, compressed_bits: float) -> float:
    """Ratio de compresión: bits originales / bits comprimidos."""
    return original_bits / compressed_bits if compressed_bits > 0 else float('inf')


def mdl_score(model_bits: float, data_given_model_bits: float) -> float:
    """
    Minimum Description Length: L(model) + L(data|model).
    Menor = mejor modelo.
    """
    return model_bits + data_given_model_bits


# --- Information Bottleneck práctico ---

def information_bottleneck_objective(ixz: float, izy: float, beta: float = 1.0) -> float:
    """
    IB Lagrangiano: min I(X;Z) - β I(Z;Y)
    X = utterance, Z = representación comprimida, Y = intención/etiqueta
    """
    return ixz - beta * izy


def estimate_ixz(encoder, utterances: List[str], n_samples: int = 1000) -> float:
    """
    Estima I(X;Z) via muestreo.
    Requiere encoder que produce distribución sobre Z.
    """
    # Implementación simplificada: asume Z gaussiano
    # En práctica: usar MINE (Mutual Information Neural Estimation)
    pass


def estimate_izy(encoder, utterances: List[str], labels: List[int]) -> float:
    """
    Estima I(Z;Y) = H(Y) - H(Y|Z).
    """
    # H(Y)
    label_counts = Counter(labels)
    total = len(labels)
    hy = shannon_entropy([c/total for c in label_counts.values()])

    # H(Y|Z) - requiere distribución P(Y|Z)
    # Aproximación: accuracy del clasificador sobre Z
    pass


# --- Rate-Distortion para evaluación semántica ---

def semantic_distortion(original: Dict, reconstructed: Dict,
                        weights: Optional[Dict[str, float]] = None) -> float:
    """
    Distorsión semántica entre representación original y reconstruida.
    Pesos por componente: intención, polaridad, entidades, referencias, etc.
    """
    default_weights = {
        "intent": 1.0,
        "polarity": 0.8,
        "modality": 0.7,
        "entities": 0.9,
        "references": 0.6,
        "conditions": 0.8,
    }
    w = weights or default_weights

    distortion = 0.0
    for key, weight in w.items():
        if key in original and key in reconstructed:
            if isinstance(original[key], list) and isinstance(reconstructed[key], list):
                # Jaccard para listas
                set_o = set(original[key])
                set_r = set(reconstructed[key])
                if set_o or set_r:
                    distortion += weight * (1 - len(set_o & set_r) / len(set_o | set_r))
            elif original[key] != reconstructed[key]:
                distortion += weight

    return distortion


def rate_distortion_curve(encoder, utterances: List[str], labels: List[int],
                          betas: List[float]) -> List[Tuple[float, float]]:
    """
    Calcula puntos (R, D) para curva rate-distortion.
    R = I(X;Z) ≈ bits de representación
    D = distorsión semántica esperada
    """
    results = []
    for beta in betas:
        # Entrenar/ajustar encoder con este β
        # Medir R y D
        pass
    return results