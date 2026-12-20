# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
NCL Core — Esquemas, interfaces, perfiles de ejecución y pipeline principal.
"""

from .engine import NCLMicroEngine, NCLMicroResult, enqueue_review
from .interfaces import (
    ConfidenceEstimator,
    DialogueStateManager,
    ExecutionProfile,
    LinguisticAnalyzer,
    LinguisticResult,
    SemanticInterpreter,
    TokenInfo,
)
from .schema import (
    CommunicativeAct,
    Decision,
    DialogueItemStatus,
    DialogueUpdate,
    Entity,
    EvidenceSpan,
    IntentCandidate,
    ModalityType,
    NCLInput,
    NCLOutput,
    Polarity,
    Reference,
    SemanticAction,
    SemanticCondition,
    UncertaintyStatus,
    UtteranceAnalysis,
)

__all__ = [
    "NCLMicroEngine",
    "NCLMicroResult",
    "enqueue_review",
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
    "UncertaintyStatus",
    "DialogueItemStatus",
    "SemanticCondition",
    "SemanticAction",
    "ExecutionProfile",
    "TokenInfo",
    "LinguisticResult",
    "LinguisticAnalyzer",
    "SemanticInterpreter",
    "DialogueStateManager",
    "ConfidenceEstimator",
]
