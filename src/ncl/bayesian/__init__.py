# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Probabilidad, calibración e incertidumbre Bayesiana para NCL.
"""

from .calibration import (
    apply_temperature_scaling,
    brier_score_top1,
    expected_calibration_error,
    fit_temperature_scaling,
    risk_coverage_curve,
    selective_metrics,
    should_abstain,
)
from .conformal import (
    conformal_prediction_sets,
    evaluate_conformal,
    fit_conformal_threshold,
)

__all__ = [
    "apply_temperature_scaling",
    "brier_score_top1",
    "expected_calibration_error",
    "fit_temperature_scaling",
    "risk_coverage_curve",
    "selective_metrics",
    "should_abstain",
    "conformal_prediction_sets",
    "evaluate_conformal",
    "fit_conformal_threshold",
]
