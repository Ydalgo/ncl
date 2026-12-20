# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Métricas de calibración de probabilidades y abstención selectiva para NCL.

Permite evaluar ECE (Expected Calibration Error), Brier score y cobertura
vs. riesgo desde los baselines A0 (TF-IDF + LogReg/SVM) hasta modelos neuronales.
"""

from __future__ import annotations

from typing import Sequence

import numpy as np


def expected_calibration_error(
    confidences: Sequence[float],
    correct: Sequence[bool] | Sequence[int],
    n_bins: int = 10,
) -> float:
    """Calcula el Expected Calibration Error (ECE) sobre predicciones top-1.

    Args:
        confidences: Probabilidad/confianza asignada a la clase predicha en [0, 1].
        correct: Indicador booleano/entero (1 si la predicción fue correcta, 0 si no).
        n_bins: Número de intervalos uniformes en [0, 1].

    Returns:
        ECE ponderado por el tamaño de cada bin (0.0 es calibración perfecta).
    """
    if len(confidences) != len(correct):
        raise ValueError("confidences y correct deben tener la misma longitud")
    if len(confidences) == 0:
        return 0.0
    if n_bins < 1:
        raise ValueError("n_bins debe ser >= 1")

    conf = np.asarray(confidences, dtype=float)
    corr = np.asarray(correct, dtype=float)
    bin_edges = np.linspace(0.0, 1.0, n_bins + 1)

    ece = 0.0
    n = len(conf)
    for idx in range(n_bins):
        low = bin_edges[idx]
        high = bin_edges[idx + 1]
        if idx == 0:
            mask = (conf >= low) & (conf <= high)
        else:
            mask = (conf > low) & (conf <= high)
        count = int(mask.sum())
        if count == 0:
            continue
        bin_acc = float(corr[mask].mean())
        bin_conf = float(conf[mask].mean())
        ece += (count / n) * abs(bin_acc - bin_conf)
    return float(ece)


def brier_score_top1(
    confidences: Sequence[float],
    correct: Sequence[bool] | Sequence[int],
) -> float:
    """Calcula el Brier score de la confianza top-1 frente a su acierto real."""
    if len(confidences) != len(correct):
        raise ValueError("confidences y correct deben tener la misma longitud")
    if len(confidences) == 0:
        return 0.0

    conf = np.asarray(confidences, dtype=float)
    corr = np.asarray(correct, dtype=float)
    return float(np.mean((conf - corr) ** 2))


def should_abstain(confidence: float, threshold: float = 0.7) -> bool:
    """Decide si el sistema debe abstenerse para un umbral de confianza dado."""
    return confidence < threshold


def selective_metrics(
    confidences: Sequence[float],
    correct: Sequence[bool] | Sequence[int],
    threshold: float = 0.7,
) -> dict[str, float]:
    """Evalúa cobertura, tasa de abstención y exactitud selectiva dado un umbral."""
    if len(confidences) != len(correct):
        raise ValueError("confidences y correct deben tener la misma longitud")
    n = len(confidences)
    if n == 0:
        return {
            "threshold": threshold,
            "coverage": 0.0,
            "abstain_rate": 0.0,
            "selective_accuracy": 0.0,
            "selective_risk": 0.0,
        }

    accepted = [bool(c) for p, c in zip(confidences, correct, strict=True) if p >= threshold]
    coverage = len(accepted) / n
    abstain_rate = 1.0 - coverage
    if accepted:
        sel_acc = sum(accepted) / len(accepted)
        sel_risk = 1.0 - sel_acc
    else:
        sel_acc = 0.0
        sel_risk = 0.0

    return {
        "threshold": float(threshold),
        "coverage": float(coverage),
        "abstain_rate": float(abstain_rate),
        "selective_accuracy": float(sel_acc),
        "selective_risk": float(sel_risk),
    }


def risk_coverage_curve(
    confidences: Sequence[float],
    correct: Sequence[bool] | Sequence[int],
    thresholds: Sequence[float] = (0.0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9),
) -> list[dict[str, float]]:
    """Calcula la curva riesgo-cobertura para una lista de umbrales."""
    return [selective_metrics(confidences, correct, threshold=t) for t in thresholds]


def apply_temperature_scaling(
    probs: np.ndarray,
    temperature: float,
    eps: float = 1e-12,
) -> np.ndarray:
    """Aplica temperature scaling a una matriz de probabilidades ``(n, C)``."""
    if temperature <= 0:
        raise ValueError("temperature debe ser > 0")
    clipped = np.clip(np.asarray(probs, dtype=float), eps, 1.0)
    scaled_logits = np.log(clipped) / float(temperature)
    shifted = scaled_logits - scaled_logits.max(axis=1, keepdims=True)
    exp_scores = np.exp(shifted)
    return exp_scores / exp_scores.sum(axis=1, keepdims=True)


def fit_temperature_scaling(
    probs: np.ndarray,
    gold_indices: Sequence[int],
    bounds: tuple[float, float] = (0.05, 10.0),
    eps: float = 1e-12,
) -> float:
    """Ajusta ``T > 0`` minimizando NLL sobre un conjunto de validación independiente."""
    from scipy.optimize import minimize_scalar  # noqa: PLC0415

    y = np.asarray(gold_indices, dtype=int)
    p = np.asarray(probs, dtype=float)
    if len(y) == 0 or p.shape[0] != len(y):
        raise ValueError("probs y gold_indices deben tener igual longitud no vacía")

    def nll(temp: float) -> float:
        scaled = apply_temperature_scaling(p, temp, eps=eps)
        chosen = np.clip(scaled[np.arange(len(y)), y], eps, 1.0)
        return float(-np.mean(np.log(chosen)))

    res = minimize_scalar(nll, bounds=bounds, method="bounded")
    return float(res.x)
