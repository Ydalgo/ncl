# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Lingüística y análisis de alcance para español (NCL Micro).
"""

from .negation import NegationSpan, NegationType, analyze_negation_scope

__all__ = [
    "NegationSpan",
    "NegationType",
    "analyze_negation_scope",
]
