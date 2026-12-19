# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
NCL — Núcleo de Comprensión Lingüística
=======================================

Comprensión de lenguaje español en hardware modesto (CPU-first).
Arquitectura neuro-simbólica basada en 6 pilares matemáticos:
1. Teoría de la Información (Shannon)
2. Álgebra Lineal y Espacios Vectoriales
3. Probabilidad y Estadística Bayesiana
4. Lógica Difusa (Fuzzy Logic)
5. Teoría de Grafos
6. Optimización Matemática
"""

__version__ = "0.1.0.dev0"
__author__ = "Ydalgo"
__contact__ = "https://github.com/Ydalgo"
__license__ = "EUPL-1.2 OR AGPL-3.0-only"
__url__ = "https://github.com/Ydalgo/ncl"

# Exportaciones principales
from .core import (
    NCLInput,
    NCLOutput,
    UtteranceAnalysis,
    DialogueUpdate,
    Decision,
    EvidenceSpan,
    IntentCandidate,
    Entity,
    Reference,
    CommunicativeAct,
    Polarity,
    ModalityType,
)

__all__ = [
    "NCLInput",
    "NCLOutput",
    "UtteranceAnalysis",
    "DialogueUpdate",
    "Decision",
    "EvidenceSpan",
    "IntentCandidate",
    "Entity",
    "Reference",
    "CommunicativeAct",
    "Polarity",
    "ModalityType",
]