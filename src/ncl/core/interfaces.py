# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Interfaces intercambiables y perfiles de ejecución para NCL 2.0.

Desacopla el núcleo semántico de implementaciones concretas (reglas, spaCy,
Stanza, UDPipe, TF-IDF, Model2Vec, encoders neuronales).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Protocol, runtime_checkable

from .schema import Decision, DialogueUpdate, NCLOutput, UtteranceAnalysis


class ExecutionProfile(str, Enum):
    """Perfil de ejecución según presupuesto de hardware y dependencias."""

    MICRO = "micro"
    STANDARD = "standard"
    RESEARCH = "research"


@dataclass
class TokenInfo:
    """Representación mínima independiente de librería para un token."""

    text: str
    lemma: str = ""
    pos: str = ""
    start_char: int = 0
    end_char: int = 0
    head: int | None = None
    dep: str = ""


@dataclass
class LinguisticResult:
    """Salida unificada de cualquier analizador lingüístico."""

    text: str
    language: str = "es"
    tokens: list[TokenInfo] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@runtime_checkable
class LinguisticAnalyzer(Protocol):
    """Frontend lingüístico intercambiable (reglas, spaCy, Stanza, UDPipe)."""

    def analyze(self, text: str, language: str = "es") -> LinguisticResult: ...


@runtime_checkable
class SemanticInterpreter(Protocol):
    """Motor semántico que transforma análisis lingüístico en significado."""

    def interpret(
        self,
        linguistic_result: LinguisticResult,
        context: dict[str, Any] | None = None,
    ) -> UtteranceAnalysis: ...


@runtime_checkable
class DialogueStateManager(Protocol):
    """Gestor de estado conversacional y ciclo de vida de compromisos."""

    def update(
        self,
        analysis: UtteranceAnalysis,
        state: dict[str, Any] | None = None,
    ) -> DialogueUpdate: ...


@runtime_checkable
class ConfidenceEstimator(Protocol):
    """Estimador de confianza calibrada y decisión de abstención."""

    def evaluate(self, output: NCLOutput) -> Decision: ...
