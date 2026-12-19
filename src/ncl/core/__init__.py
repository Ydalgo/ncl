# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
NCL Core — Esquemas, ontología y pipeline principal.
"""

from .schema import (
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