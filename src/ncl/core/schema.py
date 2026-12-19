# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Esquema de salida versionado para NCL.
Separación estricta: observaciones | predicciones | inferencias contextuales.
"""

from __future__ import annotations
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Literal, Optional
from enum import Enum
import json
import uuid


class Polarity(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    MIXED = "mixed"
    NEUTRAL = "neutral"
    UNKNOWN = "unknown"


class UncertaintyStatus(str, Enum):
    """Distingue ausencia de evidencia frente a ausencia real o ambigüedad."""

    DETECTED = "detected"
    NOT_DETECTED = "not_detected"
    NOT_PRESENT = "not_present"
    NOT_APPLICABLE = "not_applicable"
    UNKNOWN = "unknown"
    UNDETERMINABLE = "undeterminable"


class DialogueItemStatus(str, Enum):
    """Ciclo de vida explícito de compromisos, acciones o preferencias."""

    PROPOSED = "proposed"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    CONDITIONAL = "conditional"
    PENDING = "pending"
    SUPERSEDED = "superseded"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    UNKNOWN = "unknown"


class ModalityType(str, Enum):
    CONDITIONAL = "conditional"
    OBLIGATION = "obligation"
    PERMISSION = "permission"
    POSSIBILITY = "possibility"
    ABILITY = "ability"
    DESIRE = "desire"
    CERTAINTY = "certainty"
    DOUBT = "doubt"


class CommunicativeAct(str, Enum):
    INFORM = "informar"
    QUESTION = "preguntar"
    REQUEST = "solicitar"
    ORDER = "ordenar"
    SUGGEST = "sugerir"
    PROPOSE = "proponer"
    ACCEPT = "aceptar"
    REJECT = "rechazar"
    CONFIRM = "confirmar"
    DENY = "negar"
    CORRECT = "corregir"
    CLARIFY = "aclarar"
    THANK = "agradecer"
    APOLOGIZE = "disculparse"
    EXPRESS_RESERVATION = "expresar_reserva"
    DELEGATE = "delegar"
    CLOSE = "cerrar"


@dataclass
class EvidenceSpan:
    """Fragmento textual que justifica una inferencia."""
    text: str
    role: str
    start_char: int
    end_char: int
    confidence: float = 1.0


@dataclass
class IntentCandidate:
    label: str
    confidence: float
    evidence: list[EvidenceSpan] = field(default_factory=list)


@dataclass
class Entity:
    text: str
    type: str
    start_char: int
    end_char: int
    normalized_value: Optional[str] = None
    confidence: float = 1.0
    metadata: dict = field(default_factory=dict)


@dataclass
class Reference:
    text: str
    type: str
    resolved_to: Optional[str] = None
    confidence: float = 0.0


@dataclass
class SemanticCondition:
    """Condición o concesión estructurada asociada a una acción o proposición."""

    condition_id: str
    operator: str  # "if", "unless", "although", "only_if", "in_case"
    subject: Optional[str] = None
    predicate: Optional[str] = None
    object: Optional[str] = None
    polarity: Polarity = Polarity.POSITIVE
    evidence: list[EvidenceSpan] = field(default_factory=list)


@dataclass
class SemanticAction:
    """Acción tipada con participantes, restricciones y dependencias."""

    action_id: str
    action_type: str
    actor: Optional[str] = None
    recipient: Optional[str] = None
    object: Optional[str] = None
    temporal_constraint: Optional[str] = None
    conditions: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    status: DialogueItemStatus = DialogueItemStatus.PROPOSED
    evidence: list[EvidenceSpan] = field(default_factory=list)


@dataclass
class UtteranceAnalysis:
    """Análisis de una intervención individual."""
    text: str = ""
    language: str = "es"
    acts: list[CommunicativeAct] = field(default_factory=list)
    intent_candidates: list[IntentCandidate] = field(default_factory=list)
    polarity: Polarity = Polarity.UNKNOWN
    modality: list[ModalityType] = field(default_factory=list)
    stance: list[str] = field(default_factory=list)
    conditions: list[str] = field(default_factory=list)
    structured_conditions: list[SemanticCondition] = field(default_factory=list)
    actions: list[SemanticAction] = field(default_factory=list)
    temporal_constraints: list[str] = field(default_factory=list)
    uncertainty_status: UncertaintyStatus = UncertaintyStatus.UNKNOWN
    entities: list[Entity] = field(default_factory=list)
    references: list[Reference] = field(default_factory=list)
    evidence: list[EvidenceSpan] = field(default_factory=list)
    raw_scores: dict = field(default_factory=dict)


@dataclass
class DialogueUpdate:
    """Cambios en el estado conversacional tras esta intervención."""
    pending_question: Optional[str] = None
    commitments_added: list[str] = field(default_factory=list)
    preferences_added: list[str] = field(default_factory=list)
    references_resolved: list[str] = field(default_factory=list)
    supersedes: list[str] = field(default_factory=list)
    item_status: DialogueItemStatus = DialogueItemStatus.UNKNOWN
    topic_shift: bool = False
    new_topic: Optional[str] = None


@dataclass
class Decision:
    """Recomendación de siguiente paso."""
    recommended_next_step: str
    needs_clarification: bool = False
    abstain: bool = False
    abstain_reason: Optional[str] = None
    confidence_threshold_met: bool = True


@dataclass
class NCLOutput:
    """Salida completa del NCL - serializable a JSON."""
    schema_version: str = "0.1"
    model_version: str = "0.0.1-dev"
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    )
    request_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    utterance: UtteranceAnalysis = field(default_factory=UtteranceAnalysis)
    dialogue_update: DialogueUpdate = field(default_factory=DialogueUpdate)
    decision: Decision = field(default_factory=lambda: Decision(recommended_next_step="responder"))
    components_used: list[str] = field(default_factory=list)
    processing_time_ms: float = 0.0
    linguistic_resources_version: str = "0.1"

    def to_json(self, indent: int = 2, drop_empty: bool = True) -> str:
        def clean(obj):
            if isinstance(obj, Enum):
                return obj.value
            elif isinstance(obj, dict):
                return {
                    k: clean(v)
                    for k, v in obj.items()
                    if not drop_empty or v not in (None, [], {})
                }
            elif isinstance(obj, list):
                return [
                    clean(v)
                    for v in obj
                    if not drop_empty or v not in (None, [], {})
                ]
            elif hasattr(obj, '__dict__'):
                return clean(obj.__dict__)
            return obj

        return json.dumps(clean(asdict(self)), indent=indent, ensure_ascii=False)


@dataclass
class NCLInput:
    """Entrada al NCL."""
    text: str
    dialogue_history: list[dict] = field(default_factory=list)
    language: str = "es"
    inference_budget_ms: Optional[float] = None
    context: dict = field(default_factory=dict)