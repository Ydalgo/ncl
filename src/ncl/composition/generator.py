# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Generador combinatorio parametrizable de recetas híbridas Frankenstein.

Permite enumerar automáticamente todas las combinaciones matemáticamente
válidas de:
- encoders / representaciones base;
- transformaciones geométricas o selección de rasgos;
- cabezas de clasificación;
- modos de fusión (``linpool``, ``logpool``) para combinaciones de tamaño ``2..max_k``.
"""

from __future__ import annotations

import itertools
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np

from .registry import HybridRecipe, canonical_hybrid_name

DEFAULT_PRUNED_TOKENS: tuple[str, ...] = (
    "|abtt1",
    "|whiten",
    "ling26_mi",
    "+deontic",
    "seq@t0.50",
    "seq@t0.70",
)
_PRUNED_PATTERNS_PATH = (
    Path(__file__).resolve().parents[3] / "experiments" / "PRUNED_PATTERNS.json"
)


def load_pruned_tokens(path: Path | None = None) -> tuple[str, ...]:
    """Carga los tokens descartados desde ``experiments/PRUNED_PATTERNS.json``."""
    target = path or _PRUNED_PATTERNS_PATH
    if not target.exists():
        return DEFAULT_PRUNED_TOKENS
    try:
        payload = json.loads(target.read_text(encoding="utf-8"))
        tokens = tuple(str(item["token"]) for item in payload.get("pruned_tokens", []))
        return tokens or DEFAULT_PRUNED_TOKENS
    except (OSError, ValueError, KeyError, TypeError):
        return DEFAULT_PRUNED_TOKENS


def _effective_pruned_tokens(
    pruned_tokens: Sequence[str],
    use_default_pruning: bool,
) -> tuple[str, ...]:
    if not use_default_pruning:
        return tuple(dict.fromkeys(pruned_tokens))
    return tuple(dict.fromkeys((*load_pruned_tokens(), *pruned_tokens)))


def generate_single_recipes(
    encoders: Sequence[str],
    *,
    features_options: Sequence[tuple[str, ...]] = ((),),
    geometry_options: Sequence[tuple[str, ...]] = ((),),
    heads: Sequence[str] = ("logreg",),
    calibration: tuple[str, ...] = (),
) -> list[HybridRecipe]:
    """Producto cartesiano de piezas individuales válidas."""
    recipes: list[HybridRecipe] = []
    for enc, feat, geom, head in itertools.product(
        encoders, features_options, geometry_options, heads
    ):
        recipes.append(
            HybridRecipe(
                encoders=(enc,),
                features=feat,
                geometry=geom,
                head=head,
                calibration=calibration,
            )
        )
    return recipes


def generate_fusion_recipes(
    base_names: Sequence[str],
    *,
    fusions: Sequence[str] = ("linpool", "logpool"),
    calibration: tuple[str, ...] = ("cp0.10",),
    min_k: int = 2,
    max_k: int = 4,
    require_diverse_families: bool = True,
    pruned_tokens: Sequence[str] = (),
    use_default_pruning: bool = True,
) -> list[HybridRecipe]:
    """Genera todas las fusiones ``k``-arias (``min_k..max_k``) de recetas base."""
    unique_names = list(dict.fromkeys(base_names))
    if not unique_names:
        return []
    upper = min(max_k, len(unique_names))
    recipes: list[HybridRecipe] = []
    banned = _effective_pruned_tokens(pruned_tokens, use_default_pruning)

    for k in range(max(2, min_k), upper + 1):
        for combo in itertools.combinations(unique_names, k):
            if require_diverse_families:
                families = {name.split("+")[0].split("|")[0].split("--")[0] for name in combo}
                if len(families) < 2:
                    continue
            if banned and any(tok in name for name in combo for tok in banned):
                continue
            for fusion_mode in fusions:
                recipes.append(
                    HybridRecipe(
                        encoders=combo,
                        fusion=fusion_mode,
                        calibration=calibration,
                    )
                )
    return recipes


def generate_topology_recipes(  # noqa: PLR0913
    base_names: Sequence[str],
    *,
    seq_thresholds: Sequence[float] = (0.85,),
    residual_thresholds: Sequence[float] = (0.85,),
    entropy_thresholds: Sequence[float] = (0.70,),
    margin_thresholds: Sequence[float] = (0.50,),
    arbiter_modes: Sequence[str] = ("replace", "logpool"),
    min_k: int = 2,
    max_k: int = 3,
    require_diverse_families: bool = False,
    pruned_tokens: Sequence[str] = (),
    use_default_pruning: bool = True,
) -> list[HybridRecipe]:
    """Genera todas las permutaciones ordenadas para cascadas y árbitros.

    Cubre de forma unificada las topologías sensibles al orden:
    - ``seq@tXX`` (cascada secuencial por ``max_prob``);
    - ``res_seq@tXX`` (cascada con fusión residual acumulada);
    - ``entropy_seq@hXX`` (salida por entropía predictiva);
    - ``margin_seq@dXX`` (salida por margen top-1 vs top-2);
    - ``agree_replace`` / ``agree_logpool`` (consenso 2+1 con árbitro, solo ``k == 3``).
    """
    unique_names = list(dict.fromkeys(base_names))
    if not unique_names:
        return []
    upper = min(max_k, len(unique_names))
    banned = _effective_pruned_tokens(pruned_tokens, use_default_pruning)
    recipes: list[HybridRecipe] = []

    for k in range(max(2, min_k), upper + 1):
        for perm in itertools.permutations(unique_names, k):
            if require_diverse_families:
                families = {name.split("+")[0].split("|")[0].split("--")[0] for name in perm}
                if len(families) < 2:
                    continue
            if banned and any(tok in name for name in perm for tok in banned):
                continue
            for thr in seq_thresholds:
                fusion_tag = f"seq@t{thr:.2f}"
                if fusion_tag in banned:
                    continue
                recipes.append(
                    HybridRecipe(
                        encoders=perm,
                        fusion=fusion_tag,
                        params={"topology": "seq", "threshold": float(thr)},
                    )
                )
            for thr in residual_thresholds:
                recipes.append(
                    HybridRecipe(
                        encoders=perm,
                        fusion=f"res_seq@t{thr:.2f}",
                        params={"topology": "res_seq", "threshold": float(thr)},
                    )
                )
            for thr in entropy_thresholds:
                recipes.append(
                    HybridRecipe(
                        encoders=perm,
                        fusion=f"entropy_seq@h{thr:.2f}",
                        params={"topology": "entropy_seq", "threshold": float(thr)},
                    )
                )
            for thr in margin_thresholds:
                recipes.append(
                    HybridRecipe(
                        encoders=perm,
                        fusion=f"margin_seq@d{thr:.2f}",
                        params={"topology": "margin_seq", "threshold": float(thr)},
                    )
                )
            if k == 3:
                for mode in arbiter_modes:
                    recipes.append(
                        HybridRecipe(
                            encoders=perm,
                            fusion=f"agree_{mode}",
                            params={"topology": f"agree_{mode}", "arbiter_mode": mode},
                        )
                    )
    return recipes


def generate_all_recipes(  # noqa: PLR0913
    encoders: Sequence[str],
    *,
    features_options: Sequence[tuple[str, ...]] = ((),),
    geometry_options: Sequence[tuple[str, ...]] = ((),),
    heads: Sequence[str] = ("logreg",),
    fusions: Sequence[str] = ("linpool", "logpool"),
    single_calibration: tuple[str, ...] = (),
    fusion_calibration: tuple[str, ...] = ("cp0.10",),
    max_k: int = 3,
    require_diverse_families: bool = True,
    include_topologies: bool = True,
    topology_max_k: int = 3,
    pruned_tokens: Sequence[str] = (),
    use_default_pruning: bool = True,
) -> list[HybridRecipe]:
    """Genera en una sola llamada: puras + fusiones sin orden + permutaciones con orden."""
    singles = generate_single_recipes(
        encoders,
        features_options=features_options,
        geometry_options=geometry_options,
        heads=heads,
        calibration=single_calibration,
    )
    single_names = [canonical_hybrid_name(r) for r in singles]
    fused = generate_fusion_recipes(
        single_names,
        fusions=fusions,
        calibration=fusion_calibration,
        min_k=2,
        max_k=max_k,
        require_diverse_families=require_diverse_families,
        pruned_tokens=pruned_tokens,
        use_default_pruning=use_default_pruning,
    )
    if not include_topologies:
        return singles + fused
    topologies = generate_topology_recipes(
        single_names,
        min_k=2,
        max_k=min(topology_max_k, max_k),
        require_diverse_families=require_diverse_families,
        pruned_tokens=pruned_tokens,
        use_default_pruning=use_default_pruning,
    )
    return singles + fused + topologies


def generate_cascade_recipes(
    base_names: Sequence[str],
    *,
    thresholds: Sequence[float] = (0.50, 0.70, 0.85),
    min_k: int = 2,
    max_k: int = 3,
    pruned_tokens: Sequence[str] = (),
    use_default_pruning: bool = True,
) -> list[HybridRecipe]:
    """Genera todas las permutaciones ordenadas de cascadas ``A -> B -> C``."""
    unique_names = list(dict.fromkeys(base_names))
    if not unique_names:
        return []
    upper = min(max_k, len(unique_names))
    banned = _effective_pruned_tokens(pruned_tokens, use_default_pruning)
    recipes: list[HybridRecipe] = []
    for k in range(max(2, min_k), upper + 1):
        for perm in itertools.permutations(unique_names, k):
            if banned and any(tok in name for name in perm for tok in banned):
                continue
            for thr in thresholds:
                fusion_tag = f"seq@t{thr:.2f}"
                if fusion_tag in banned:
                    continue
                recipes.append(
                    HybridRecipe(
                        encoders=perm,
                        fusion=fusion_tag,
                        params={"threshold": float(thr)},
                    )
                )
    return recipes


def run_cascade(
    prob_sequence: Sequence[np.ndarray],
    threshold: float,
    stage_latencies_ms: Sequence[float] | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Ejecuta una cascada secuencial vectorizada (``max(p) < threshold``)."""
    if not prob_sequence:
        raise ValueError("prob_sequence no puede estar vacía")
    k = len(prob_sequence)
    stack = np.stack([np.asarray(p, dtype=float) for p in prob_sequence], axis=0)
    n = stack.shape[1]
    if k == 1:
        exit_stage = np.zeros(n, dtype=int)
        out_probs = stack[0].copy()
    else:
        cond = stack[:-1].max(axis=2) >= threshold
        has_exit = cond.any(axis=0)
        first_exit = np.argmax(cond, axis=0)
        exit_stage = np.where(has_exit, first_exit, k - 1)
        out_probs = stack[exit_stage, np.arange(n)]

    exit_rates = [round(float(np.mean(exit_stage == s)), 4) for s in range(k)]
    stages_run = exit_stage + 1
    stats: dict[str, Any] = {
        "threshold": float(threshold),
        "stage_exit_rates": exit_rates,
        "mean_stages_executed": round(float(stages_run.mean()), 4),
    }
    if stage_latencies_ms is not None:
        cum_lats = np.cumsum(np.asarray(stage_latencies_ms, dtype=float))
        stats["expected_latency_ms"] = round(float(np.mean(cum_lats[exit_stage])), 4)
    return out_probs, stats


def compute_hybrid_metrics(
    fused_macro_f1: float,
    constituent_macro_f1s: Sequence[float],
    constituent_probs: Sequence[np.ndarray],
    approx_size_mb: float | None = None,
) -> dict[str, float | None]:
    """Métricas específicas para evaluar si una hibridación aporta valor real.

    - ``synergy_gain_f1``: ``F1_hibrido - max(F1_piezas)`` (> 0 = sinergia real).
    - ``mean_pairwise_disagreement``: fracción media de ejemplos donde cada par
      de piezas discrepa en su predicción top-1 (diversidad útil).
    - ``f1_per_log_mb``: ``F1_hibrido / log10(1 + size_mb)`` (eficiencia tamaño/calidad).
    """
    best_single = max(constituent_macro_f1s) if constituent_macro_f1s else 0.0
    synergy = float(fused_macro_f1 - best_single) if constituent_macro_f1s else 0.0

    disagreement = 0.0
    k = len(constituent_probs)
    if k >= 2:
        preds = [np.argmax(p, axis=1) for p in constituent_probs]
        pairs = 0
        total_diff = 0.0
        for i, j in itertools.combinations(range(k), 2):
            total_diff += float(np.mean(preds[i] != preds[j]))
            pairs += 1
        disagreement = total_diff / pairs if pairs else 0.0

    eff_score: float | None = None
    if approx_size_mb is not None and approx_size_mb >= 0.0:
        denom = float(np.log10(1.0 + max(approx_size_mb, 0.1)))
        eff_score = round(fused_macro_f1 / denom, 4) if denom > 0 else None

    return {
        "best_constituent_macro_f1": round(float(best_single), 4),
        "synergy_gain_f1": round(synergy, 4),
        "mean_pairwise_disagreement": round(disagreement, 4),
        "f1_per_log_mb": eff_score,
    }


def discover_negative_patterns(
    rows: Sequence[dict[str, Any]],
    *,
    min_observations: int = 4,
    max_mean_synergy: float = -0.015,
) -> list[dict[str, Any]]:
    """Detecta piezas/modos con sinergia media sistemáticamente negativa.

    Solo propone descartar un patrón cuando existe evidencia suficiente
    (``n >= min_observations``) y pérdida media clara
    (``mean(synergy_gain_f1) <= max_mean_synergy``).
    """
    buckets: dict[str, list[float]] = {}
    for row in rows:
        syn = row.get("synergy_gain_f1")
        if syn is None:
            continue
        sys_id = str(row.get("system_id", ""))
        fusion_mode = row.get("fusion_mode")
        if fusion_mode:
            buckets.setdefault(f"fusion:{fusion_mode}", []).append(float(syn))
        for token in ("|abtt1", "|whiten", "ling26_mi"):
            if token in sys_id:
                buckets.setdefault(f"token:{token}", []).append(float(syn))

    findings: list[dict[str, Any]] = []
    for pattern, vals in sorted(buckets.items()):
        if len(vals) < min_observations:
            continue
        mean_syn = float(np.mean(vals))
        if mean_syn <= max_mean_synergy:
            findings.append(
                {
                    "pattern": pattern,
                    "n": len(vals),
                    "mean_synergy_gain_f1": round(mean_syn, 4),
                }
            )
    return findings
