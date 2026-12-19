# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Lingüística y análisis de alcance para español (NCL Micro).
"""

from .negation import NegationSpan, NegationType, analyze_negation_scope
from .pragmatics import (
    PREF_AMBIGUOUS_MODAL_AS_CAPABILITY,
    ModalAmbiguityAssessment,
    assess_modal_ambiguity,
    detect_retrospective_correction,
)

__all__ = [
    "NegationSpan",
    "NegationType",
    "analyze_negation_scope",
    "PREF_AMBIGUOUS_MODAL_AS_CAPABILITY",
    "ModalAmbiguityAssessment",
    "assess_modal_ambiguity",
    "detect_retrospective_correction",
]
