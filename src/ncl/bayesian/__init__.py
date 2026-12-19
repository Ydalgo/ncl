# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Probabilidad, calibración e incertidumbre Bayesiana para NCL.
"""

from .calibration import (
    brier_score_top1,
    expected_calibration_error,
    risk_coverage_curve,
    selective_metrics,
    should_abstain,
)

__all__ = [
    "brier_score_top1",
    "expected_calibration_error",
    "risk_coverage_curve",
    "selective_metrics",
    "should_abstain",
]
