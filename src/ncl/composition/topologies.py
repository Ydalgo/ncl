# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Topologías avanzadas de hibridación para NCL (Frankenstein v2).

Todas son funciones puras, independientes e intercambiables sobre matrices de
probabilidad ``(n, C)``:
1. ``run_consensus_arbiter``: consenso 2+1 (``agree(A, B) else C``).
2. ``run_residual_cascade``: cascada con fusión residual acumulada.
3. ``run_policy_cascade``: cascada con salida por ``max_prob``, ``margin`` o ``entropy``.
4. ``apply_deontic_constraint_gate``: atenuación blanda por coherencia deóntica.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np

from ncl.composition.fusion import linear_prob_pool, log_opinion_pool
from ncl.information_theory import predictive_entropy, top2_margin
from ncl.linguistics import NegationType, analyze_negation_scope


def run_consensus_arbiter(
    prob_a: np.ndarray,
    prob_b: np.ndarray,
    prob_c: np.ndarray,
    *,
    arbiter_mode: str = "replace",
    stage_latencies_ms: Sequence[float] | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Ejecuta A y B; si coinciden en top-1, termina; si discrepan, invoca C."""
    pa = np.asarray(prob_a, dtype=float)
    pb = np.asarray(prob_b, dtype=float)
    pc = np.asarray(prob_c, dtype=float)
    n = pa.shape[0]
    top_a = np.argmax(pa, axis=1)
    top_b = np.argmax(pb, axis=1)
    agree = top_a == top_b

    out = np.empty_like(pa)
    ab_fused = log_opinion_pool([pa, pb])
    if arbiter_mode == "logpool":
        abc_fused = log_opinion_pool([pa, pb, pc])
    else:
        abc_fused = pc

    out = np.where(agree[:, None], ab_fused, abc_fused)

    agree_rate = float(np.mean(agree))
    stats: dict[str, Any] = {
        "arbiter_mode": arbiter_mode,
        "agree_rate": round(agree_rate, 4),
        "arbiter_call_rate": round(1.0 - agree_rate, 4),
    }
    if stage_latencies_ms is not None and len(stage_latencies_ms) == 3:
        la, lb, lc = stage_latencies_ms
        # A y B siempre se ejecutan; C solo cuando discrepan
        stats["expected_latency_ms"] = round(float(la + lb + (1.0 - agree_rate) * lc), 4)
    return out, stats


def run_residual_cascade(
    prob_seq: Sequence[np.ndarray],
    threshold: float,
    *,
    mode: str = "logpool",
    stage_latencies_ms: Sequence[float] | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Cascada que acumula evidencia (``A -> fuse(A,B) -> fuse(A,B,C)``)."""
    if not prob_seq:
        raise ValueError("prob_seq no puede estar vacía")
    pool_fn = log_opinion_pool if mode == "logpool" else linear_prob_pool
    k = len(prob_seq)
    n, n_cls = prob_seq[0].shape
    out = np.empty((n, n_cls), dtype=float)
    exit_stage = np.full(n, k - 1, dtype=int)

    # Precalcular las salidas acumuladas por etapa
    cumulative: list[np.ndarray] = [np.asarray(prob_seq[0], dtype=float)]
    for stage_idx in range(1, k):
        cumulative.append(pool_fn(prob_seq[: stage_idx + 1]))

    cum_stack = np.stack(cumulative, axis=0)
    if k == 1:
        exit_stage = np.zeros(n, dtype=int)
    else:
        cond = cum_stack[:-1].max(axis=2) >= threshold
        has_exit = cond.any(axis=0)
        exit_stage = np.where(has_exit, np.argmax(cond, axis=0), k - 1)
    out = cum_stack[exit_stage, np.arange(n)]

    exit_rates = [round(float(np.mean(exit_stage == s)), 4) for s in range(k)]
    stats: dict[str, Any] = {
        "threshold": float(threshold),
        "mode": mode,
        "stage_exit_rates": exit_rates,
        "mean_stages_executed": round(float((exit_stage + 1).mean()), 4),
    }
    if stage_latencies_ms is not None:
        cum_lats = np.cumsum(np.asarray(stage_latencies_ms, dtype=float))
        stats["expected_latency_ms"] = round(float(np.mean(cum_lats[exit_stage])), 4)
    return out, stats


def run_policy_cascade(
    prob_seq: Sequence[np.ndarray],
    *,
    policy: str = "margin",
    threshold: float = 0.40,
    stage_latencies_ms: Sequence[float] | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Cascada con criterio de salida configurable: ``max_prob``, ``margin`` o ``entropy``."""
    if not prob_seq:
        raise ValueError("prob_seq no puede estar vacía")
    k = len(prob_seq)
    n, n_cls = prob_seq[0].shape
    out = np.empty((n, n_cls), dtype=float)
    exit_stage = np.full(n, k - 1, dtype=int)

    stage_scores: list[np.ndarray] = []
    for p in prob_seq:
        if policy == "max_prob":
            stage_scores.append(np.max(p, axis=1))
        elif policy == "margin":
            stage_scores.append(top2_margin(p))
        elif policy == "entropy":
            stage_scores.append(predictive_entropy(p))
        else:
            raise ValueError(f"Política desconocida: {policy!r}")

    prob_stack = np.stack([np.asarray(p, dtype=float) for p in prob_seq], axis=0)
    if k == 1:
        exit_stage = np.zeros(n, dtype=int)
    else:
        score_mat = np.stack(stage_scores[:-1], axis=0)
        cond = score_mat <= threshold if policy == "entropy" else score_mat >= threshold
        has_exit = cond.any(axis=0)
        exit_stage = np.where(has_exit, np.argmax(cond, axis=0), k - 1)
    out = prob_stack[exit_stage, np.arange(n)]

    exit_rates = [round(float(np.mean(exit_stage == s)), 4) for s in range(k)]
    stats: dict[str, Any] = {
        "policy": policy,
        "threshold": float(threshold),
        "stage_exit_rates": exit_rates,
        "mean_stages_executed": round(float((exit_stage + 1).mean()), 4),
    }
    if stage_latencies_ms is not None:
        cum_lats = np.cumsum(np.asarray(stage_latencies_ms, dtype=float))
        stats["expected_latency_ms"] = round(float(np.mean(cum_lats[exit_stage])), 4)
    return out, stats


def apply_deontic_constraint_gate(
    probs: np.ndarray,
    texts: Sequence[str],
    classes: Sequence[str],
    *,
    penalty: float = 0.25,
) -> np.ndarray:
    """Atenúa ``prohibir`` cuando la negación es deóntica no-obligación (``no tienes que``)."""
    out = np.asarray(probs, dtype=float).copy()
    if "prohibir" not in classes:
        return out
    prohibir_idx = list(classes).index("prohibir")
    for i, text in enumerate(texts):
        spans = analyze_negation_scope(text)
        if any(s.negation_type == NegationType.DEONTIC_NON_OBLIGATION for s in spans):
            out[i, prohibir_idx] *= penalty
            s = float(out[i].sum())
            if s > 1e-12:
                out[i] /= s
    return out
