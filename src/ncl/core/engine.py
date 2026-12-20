# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Motor ejecutable unificado ``NCLMicroEngine``.

Conecta en una sola API local y explicable las piezas validadas en NCL:
- Análisis lingüístico (negación con alcance, ambigüedad modal, slots).
- Modelo lineal portable JSON (cero ``pickle``) con explicaciones ``coef * x``.
- Mesa de expertos opcional combinada con ``Dempster-Shafer`` (conflicto ``K``).
- Puerta de seguridad ``decide_with_fallback`` (``accept`` / ``ask_clarification`` / ``escalate``).
- Gancho opcional de aprendizaje activo (``enqueue_review`` -> JSONL local).
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from ncl.composition.models_extra import dempster_shafer_pool
from ncl.linguistics.negation import analyze_negation_scope
from ncl.linguistics.pragmatics import assess_modal_ambiguity
from ncl.linguistics.slot_filler import extract_slots
from ncl.models.portable_linear import PortableLinearModel, decide_with_fallback


@dataclass(frozen=True)
class NCLMicroResult:
    """Salida estructurada, explicable y auditable de ``NCLMicroEngine``."""

    intent: str
    confidence: float
    action: str  # "accept" | "ask_clarification" | "escalate"
    reason: str
    entropy_norm: float
    conflict_k: float
    slots: list[dict[str, Any]]
    negations: list[dict[str, Any]]
    modal_ambiguous: bool
    top_features: list[dict[str, Any]]
    latency_ms: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class NCLMicroEngine:
    """Pipeline unificado local de comprensión sin LLM."""

    def __init__(  # noqa: PLR0913
        self,
        *,
        linear_model: PortableLinearModel,
        featurizer: Callable[[str], np.ndarray],
        extra_experts: Sequence[Callable[[str], np.ndarray]] = (),
        accept_threshold: float = 0.90,
        ambiguity_margin: float = 0.40,
        max_entropy_norm: float = 0.35,
    ) -> None:
        self.linear_model = linear_model
        self.featurizer = featurizer
        self.extra_experts = tuple(extra_experts)
        self.accept_threshold = float(accept_threshold)
        self.ambiguity_margin = float(ambiguity_margin)
        self.max_entropy_norm = float(max_entropy_norm)

    def analyze(self, text: str) -> NCLMicroResult:
        """Interpreta una frase devolviendo intención, slots, explicación y decisión."""
        t0 = time.perf_counter()
        x_row = np.asarray(self.featurizer(text), dtype=np.float64).reshape(-1)
        p_linear = self.linear_model.predict_proba_matrix(x_row[None, :])
        explanation = self.linear_model.explain_vector(x_row, top_k=5)

        prob_sources = [p_linear]
        for expert_fn in self.extra_experts:
            p_ext = np.asarray(expert_fn(text), dtype=np.float64).reshape(1, -1)
            prob_sources.append(p_ext)

        if len(prob_sources) > 1:
            fused, conflict_k = dempster_shafer_pool(prob_sources)
        else:
            fused, conflict_k = p_linear, 0.0

        dec = decide_with_fallback(
            fused[0],
            self.linear_model.classes,
            accept_threshold=self.accept_threshold,
            ambiguity_margin=self.ambiguity_margin,
            max_entropy_norm=self.max_entropy_norm,
        )

        slots = [
            {"slot_type": s.slot_type, "value": s.value, "start": s.start, "end": s.end}
            for s in extract_slots(text)
        ]
        neg_spans = [
            {
                "type": sp.negation_type.value,
                "cue": sp.trigger,
                "scope": sp.scope_text,
            }
            for sp in analyze_negation_scope(text)
        ]
        modal = assess_modal_ambiguity(text)
        latency_ms = (time.perf_counter() - t0) * 1000.0

        return NCLMicroResult(
            intent=dec.intent,
            confidence=dec.confidence,
            action=dec.action,
            reason=dec.reason,
            entropy_norm=dec.entropy,
            conflict_k=round(float(conflict_k), 4),
            slots=slots,
            negations=neg_spans,
            modal_ambiguous=bool(modal.is_ambiguous),
            top_features=explanation["top_features"],
            latency_ms=round(latency_ms, 3),
        )


def enqueue_review(text: str, result: NCLMicroResult, queue_path: Path) -> bool:
    """Guarda casos escalados o ambiguos en una cola local de aprendizaje activo."""
    if result.action == "accept":
        return False
    entry = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "text": text,
        "predicted_intent": result.intent,
        "action": result.action,
        "confidence": result.confidence,
        "entropy_norm": result.entropy_norm,
        "conflict_k": result.conflict_k,
        "needs_human_review": True,
    }
    queue_path.parent.mkdir(parents=True, exist_ok=True)
    with queue_path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return True
