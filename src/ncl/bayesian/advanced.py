# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Calibración avanzada, Bayesian Model Averaging (BMA) y regla de rechazo de Chow.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression


def fit_bayesian_model_averaging_weights(
    val_prob_list: Sequence[np.ndarray],
    gold_indices: Sequence[int],
    *,
    beta: float = 1.0,
    eps: float = 1e-12,
) -> list[float]:
    """Pesos BMA ``w_m ∝ exp(-beta * NLL_m)`` calculados sobre ``val``."""
    if not val_prob_list:
        raise ValueError("val_prob_list no puede estar vacía")
    y = np.asarray(gold_indices, dtype=int)
    nlls = np.empty(len(val_prob_list), dtype=np.float64)
    row_idx = np.arange(len(y))
    for i, probs in enumerate(val_prob_list):
        p = np.clip(np.asarray(probs, dtype=np.float64), eps, 1.0)
        p = p / p.sum(axis=1, keepdims=True)
        nlls[i] = float(-np.mean(np.log(p[row_idx, y])))
    scaled = -beta * (nlls - nlls.min())
    w = np.exp(scaled)
    w /= np.clip(w.sum(), eps, None)
    return [float(v) for v in w]


def fit_isotonic_top1(
    val_probs: np.ndarray,
    gold_indices: Sequence[int],
) -> IsotonicRegression:
    """Ajusta calibración isotónica global sobre la confianza top-1 en ``val``."""
    p = np.asarray(val_probs, dtype=np.float64)
    pred = np.argmax(p, axis=1)
    conf = p[np.arange(len(pred)), pred]
    correct = (pred == np.asarray(gold_indices, dtype=int)).astype(np.float64)
    return IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip").fit(conf, correct)


def apply_isotonic_top1(probs: np.ndarray, iso: IsotonicRegression) -> np.ndarray:
    """Recalibra la masa top-1 con isotónica y renormaliza el resto proporcionalmente."""
    p = np.clip(np.asarray(probs, dtype=np.float64), 1e-12, 1.0)
    p = p / p.sum(axis=1, keepdims=True)
    out = p.copy()
    pred = np.argmax(p, axis=1)
    row_idx = np.arange(len(pred))
    top_conf = p[row_idx, pred]
    cal_conf = np.clip(iso.predict(top_conf), 1e-4, 1.0 - 1e-4)
    rest_sum = np.clip(1.0 - top_conf, 1e-12, None)
    scale = (1.0 - cal_conf) / rest_sum
    out *= scale[:, None]
    out[row_idx, pred] = cal_conf
    return out / np.clip(out.sum(axis=1, keepdims=True), 1e-12, None)


def fit_dirichlet_calibration(
    val_probs: np.ndarray,
    gold_indices: Sequence[int],
    *,
    c_reg: float = 0.5,
    eps: float = 1e-12,
) -> tuple[LogisticRegression, np.ndarray]:
    """Calibración Dirichlet (regresión logística L2 sobre log-probabilidades)."""
    p = np.clip(np.asarray(val_probs, dtype=np.float64), eps, 1.0)
    p = p / p.sum(axis=1, keepdims=True)
    log_p = np.log(p)
    y = np.asarray(gold_indices, dtype=int)
    present_classes = np.unique(y)
    clf = LogisticRegression(C=c_reg, max_iter=1000, random_state=42)
    clf.fit(log_p, y)
    return clf, present_classes


def apply_dirichlet_calibration(
    probs: np.ndarray,
    model_bundle: tuple[LogisticRegression, np.ndarray],
    eps: float = 1e-12,
) -> np.ndarray:
    """Proyecta la salida de Dirichlet de vuelta al espacio completo de ``C`` clases."""
    clf, present_classes = model_bundle
    p = np.clip(np.asarray(probs, dtype=np.float64), eps, 1.0)
    p = p / p.sum(axis=1, keepdims=True)
    pred_sub = clf.predict_proba(np.log(p))
    out = np.full_like(p, eps, dtype=np.float64)
    for col_idx, cls_id in enumerate(present_classes):
        out[:, int(cls_id)] = pred_sub[:, col_idx]
    return out / np.clip(out.sum(axis=1, keepdims=True), eps, None)


def chow_cost_decision(
    probs: np.ndarray,
    gold_indices: Sequence[int],
    cost_matrix: np.ndarray,
    *,
    reject_cost: float = 0.5,
) -> dict[str, Any]:
    """Regla de Chow óptima: predice ``argmin_a E[C(a, Y)]`` o rechaza si supera ``r``."""
    p = np.asarray(probs, dtype=np.float64)
    y = np.asarray(gold_indices, dtype=int)
    cm = np.asarray(cost_matrix, dtype=np.float64)
    # Riesgo esperado por acción: (n, C) @ (C, C).T -> (n, C)
    expected_risks = p @ cm.T
    best_action = np.argmin(expected_risks, axis=1)
    min_risk = expected_risks[np.arange(len(y)), best_action]
    accepted = min_risk <= reject_cost

    total_cost = 0.0
    for i in range(len(y)):
        total_cost += float(cm[best_action[i], y[i]]) if accepted[i] else float(reject_cost)

    n = len(y)
    acc_n = int(accepted.sum())
    sel_acc = float(np.mean(best_action[accepted] == y[accepted])) if acc_n > 0 else 0.0
    return {
        "reject_cost": float(reject_cost),
        "coverage": round(acc_n / max(n, 1), 4),
        "selective_accuracy": round(sel_acc, 4),
        "mean_cost": round(total_cost / max(n, 1), 4),
        "always_predict_cost": round(float(np.mean(cm[best_action, y])), 4),
    }
