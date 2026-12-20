# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Modelos y Arquitecturas (A0-A5).
"""

from .baseline import (
    BaselineConfig,
    TFIDFBaseline,
    HybridBaseline,
    rule_based_analysis,
    detect_negation,
    detect_condition,
    detect_modality,
    detect_question,
    detect_imperative,
    detect_courtesy,
    train_baseline_experiment,
    NEGATION_REGEX,
    CONDITION_REGEX,
    OBLIGATION_REGEX,
    PERMISSION_REGEX,
    ABILITY_REGEX,
    DESIRE_REGEX,
    CERTAINTY_REGEX,
    DOUBT_REGEX,
    QUESTION_REGEX,
    IMPERATIVE_REGEX,
    COURTESY_REGEX,
)

from .portable_linear import FallbackDecision, PortableLinearModel, decide_with_fallback

__all__ = [
    "BaselineConfig",
    "FallbackDecision",
    "PortableLinearModel",
    "decide_with_fallback",
    "TFIDFBaseline",
    "HybridBaseline",
    "rule_based_analysis",
    "detect_negation",
    "detect_condition",
    "detect_modality",
    "detect_question",
    "detect_imperative",
    "detect_courtesy",
    "train_baseline_experiment",
    "NEGATION_REGEX",
    "CONDITION_REGEX",
    "OBLIGATION_REGEX",
    "PERMISSION_REGEX",
    "ABILITY_REGEX",
    "DESIRE_REGEX",
    "CERTAINTY_REGEX",
    "DOUBT_REGEX",
    "QUESTION_REGEX",
    "IMPERATIVE_REGEX",
    "COURTESY_REGEX",
]