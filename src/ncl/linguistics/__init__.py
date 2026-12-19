# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Lingüística, alcance, pragmática y rasgos estructurados para español (NCL Micro).
"""

from .deontic import DeonticFormula, DeonticOperator, evaluate_deontic
from .features import (
    LINGUISTIC_FEATURE_NAMES,
    extract_linguistic_features,
    extract_linguistic_matrix,
)
from .negation import NegationSpan, NegationType, analyze_negation_scope
from .pragmatics import (
    PREF_AMBIGUOUS_MODAL_AS_CAPABILITY,
    ModalAmbiguityAssessment,
    assess_modal_ambiguity,
    detect_retrospective_correction,
)
from .ud_conllu import (
    UDSyntacticNegation,
    extract_action_frames_ud,
    extract_negation_scopes_ud,
    parse_conllu_sentences,
)

__all__ = [
    "DeonticFormula",
    "DeonticOperator",
    "evaluate_deontic",
    "LINGUISTIC_FEATURE_NAMES",
    "extract_linguistic_features",
    "extract_linguistic_matrix",
    "NegationSpan",
    "NegationType",
    "analyze_negation_scope",
    "PREF_AMBIGUOUS_MODAL_AS_CAPABILITY",
    "ModalAmbiguityAssessment",
    "assess_modal_ambiguity",
    "detect_retrospective_correction",
    "UDSyntacticNegation",
    "extract_action_frames_ud",
    "extract_negation_scopes_ud",
    "parse_conllu_sentences",
]
