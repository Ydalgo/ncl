# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Puerta adaptativa de entropía, margen y coste computacional (Entropy Gating).

Decide para cada frase si basta con la etapa actual o si compensa pagar el
coste del siguiente modelo en la cascada.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np

from ncl.information_theory import predictive_entropy, top2_margin


def run_entropy_cost_gate(
    prob_seq: Sequence[np.ndarray],
    *,
    entropy_threshold: float = 0.65,
    min_margin: float = 0.25,
    stage_latencies_ms: Sequence[float] | None = None,
    max_cum_latency_ms: float | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Cascada adaptativa vectorizada: sale si ``H_norm <= thr`` Y ``margen >= min_margin``."""
    if not prob_seq:
        raise ValueError("prob_seq no puede estar vacía")
    k = len(prob_seq)
    stack = np.stack([np.asarray(p, dtype=float) for p in prob_seq], axis=0)
    n, n_cls = stack.shape[1], stack.shape[2]
    norm_factor = float(np.log(max(n_cls, 2)))

    if k == 1:
        exit_stage = np.zeros(n, dtype=int)
    else:
        stop_flags = np.zeros((k - 1, n), dtype=bool)
        cum_lat = (
            np.cumsum(np.asarray(stage_latencies_ms, dtype=float))
            if stage_latencies_ms is not None
            else None
        )
        for s in range(k - 1):
            ent_norm = predictive_entropy(stack[s]) / norm_factor
            margin = top2_margin(stack[s])
            confident = (ent_norm <= entropy_threshold) & (margin >= min_margin)
            if cum_lat is not None and max_cum_latency_ms is not None:
                budget_hit = cum_lat[s + 1] > max_cum_latency_ms
                if budget_hit:
                    confident = np.ones(n, dtype=bool)
            stop_flags[s] = confident
        has_exit = stop_flags.any(axis=0)
        first_exit = np.argmax(stop_flags, axis=0)
        exit_stage = np.where(has_exit, first_exit, k - 1)

    out = stack[exit_stage, np.arange(n)]
    exit_rates = [round(float(np.mean(exit_stage == s)), 4) for s in range(k)]
    stats: dict[str, Any] = {
        "entropy_threshold": float(entropy_threshold),
        "min_margin": float(min_margin),
        "stage_exit_rates": exit_rates,
        "mean_stages_executed": round(float((exit_stage + 1).mean()), 4),
    }
    if stage_latencies_ms is not None:
        cum_lats = np.cumsum(np.asarray(stage_latencies_ms, dtype=float))
        stats["expected_latency_ms"] = round(float(np.mean(cum_lats[exit_stage])), 4)
    return out, stats
