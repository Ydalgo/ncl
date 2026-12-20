# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Protocolo de medición congelado y versionado de NCL (NCL-EVAL).

Objetivo: que TODAS las mediciones sean comparables históricamente,
independientemente de la versión del sistema, del modelo o del experimento.

Reglas del protocolo (ver ``docs/DECISIONES/ADR-001-protocolo-medicion.md``):

1. Los parámetros de medición (semillas, remuestreos bootstrap, bins de ECE,
   umbrales de abstención, calentamiento y repeticiones de latencia, soporte
   mínimo) viven en ``ProtocolConfig`` y están CONGELADOS. Su huella SHA-256 se
   verifica en ``tests/unit/test_measurement_protocol.py``. Cambiar un solo
   parámetro exige nueva ``PROTOCOL_VERSION`` y un nuevo ADR.
2. Toda medición se registra en un historial append-only
   (``experiments/HISTORIAL_MEDICIONES.jsonl``) con: versión y huella del
   protocolo, hash SHA-256 del dataset/partición, hash SHA-256 del código
   ``src/ncl``, commit Git, entorno de hardware/software y métricas.
3. Solo son comparables directamente registros con la misma
   ``protocol_version`` y el mismo ``dataset.sha256``.
4. El historial nunca contiene textos de ejemplos: solo métricas y hashes.
5. La partición ``blind`` está bloqueada salvo autorización explícita
   (``allow_blind=True``), que queda marcada como ``blind_exposed``.
6. Los subconjuntos (fenómenos, grupos) con soporte inferior al mínimo se
   marcan ``low_support`` y no deben usarse para conclusiones.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import statistics
import subprocess
import time
import tracemalloc
import uuid
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from functools import lru_cache
from importlib import metadata
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    matthews_corrcoef,
    precision_recall_fscore_support,
)

from ncl.bayesian import brier_score_top1, expected_calibration_error, selective_metrics

PROTOCOL_VERSION = "NCL-EVAL-1.1"
RECORD_SCHEMA_VERSION = 2
PROJECT_ROOT = Path(__file__).resolve().parents[3]
LEDGER_PATH = PROJECT_ROOT / "experiments" / "HISTORIAL_MEDICIONES.jsonl"
_TRACKED_PACKAGES = ("numpy", "scipy", "scikit-learn")


class BlindSplitAccessError(PermissionError):
    """Se intentó medir sobre la partición ciega sin autorización explícita."""

    def __init__(self) -> None:
        super().__init__(
            "La partición 'blind' es el examen ciego: requiere allow_blind=True "
            "y queda registrada como expuesta."
        )


@dataclass(frozen=True)
class ProtocolConfig:
    """Parámetros congelados del protocolo de medición."""

    version: str = PROTOCOL_VERSION
    bootstrap_resamples: int = 1000
    bootstrap_seed: int = 20261219
    ci_level: float = 0.95
    ece_bins: int = 10
    selective_thresholds: tuple[float, ...] = (0.5, 0.7, 0.9)
    latency_warmup: int = 20
    latency_repeats: int = 200
    min_support_reportable: int = 10
    float_decimals: int = 4


PROTOCOL = ProtocolConfig()


def protocol_fingerprint(config: ProtocolConfig = PROTOCOL) -> str:
    """Huella SHA-256 canónica de la configuración del protocolo."""
    payload = json.dumps(asdict(config), sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _r(value: float) -> float:
    return round(float(value), PROTOCOL.float_decimals)


# --------------------------------------------------------------------------- #
# Hashes de trazabilidad
# --------------------------------------------------------------------------- #


def sha256_file(path: Path) -> str:
    """SHA-256 de un fichero normalizando finales de línea (CRLF -> LF)."""
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def sha256_json(obj: Any) -> str:
    """SHA-256 canónico de un objeto serializable a JSON."""
    payload = json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def code_fingerprint(src_dir: Path | None = None) -> str:
    """SHA-256 del código fuente ``src/ncl`` (independiente del estado de Git)."""
    root = src_dir or (PROJECT_ROOT / "src" / "ncl")
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        digest.update(path.relative_to(root).as_posix().encode("utf-8"))
        digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()


def git_info() -> dict[str, Any]:
    """Commit actual y si el árbol de trabajo tiene cambios sin confirmar."""
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return {"git_commit": None, "git_dirty": None}
    return {"git_commit": commit, "git_dirty": bool(status)}


def environment_fingerprint() -> dict[str, Any]:
    """Hardware y software sobre el que se mide."""
    packages: dict[str, str | None] = {}
    for name in _TRACKED_PACKAGES:
        try:
            packages[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            packages[name] = None
    return {
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
        "python": platform.python_version(),
        "packages": packages,
    }


# --------------------------------------------------------------------------- #
# Métricas
# --------------------------------------------------------------------------- #


def _macro_f1(gold: np.ndarray, pred: np.ndarray, labels: list[str]) -> float:
    return float(f1_score(gold, pred, labels=labels, average="macro", zero_division=0))


def _accuracy(gold: np.ndarray, pred: np.ndarray, _labels: list[str]) -> float:
    return float(np.mean(gold == pred))


@lru_cache(maxsize=1)
def _cached_code_fingerprint() -> str:
    return code_fingerprint()


@lru_cache(maxsize=1)
def _cached_git_info() -> dict[str, Any]:
    return git_info()


@lru_cache(maxsize=1)
def _cached_environment_fingerprint() -> dict[str, Any]:
    return environment_fingerprint()


def _fast_macro_f1_bootstrap(
    g_ids: np.ndarray,
    p_ids: np.ndarray,
    n_labels: int,
    config: ProtocolConfig,
) -> list[float]:
    """Bootstrap pareado vectorizado para Macro-F1 (exacto y ~100x más rápido)."""
    n = g_ids.shape[0]
    if n == 0:
        return [0.0, 0.0]
    rng = np.random.default_rng(config.bootstrap_seed)
    resamples = config.bootstrap_resamples
    pair_ids = g_ids * n_labels + p_ids
    scores = np.empty(resamples, dtype=float)
    n_sq = n_labels * n_labels
    for i in range(resamples):
        idx = rng.integers(0, n, size=n)
        cm = np.bincount(pair_ids[idx], minlength=n_sq).reshape(n_labels, n_labels)
        tp = np.diag(cm).astype(float)
        fp = cm.sum(axis=0).astype(float) - tp
        fn = cm.sum(axis=1).astype(float) - tp
        denom = 2.0 * tp + fp + fn
        # Clases presentes en la muestra bootstrap (misma convención que sklearn labels=)
        f1s = np.divide(2.0 * tp, denom, out=np.zeros(n_labels, dtype=float), where=denom > 0.0)
        scores[i] = float(f1s.mean())
    alpha = (1.0 - config.ci_level) / 2.0
    low, high = np.percentile(scores, [alpha * 100.0, (1.0 - alpha) * 100.0])
    return [_r(low), _r(high)]


def _fast_accuracy_bootstrap(
    g_ids: np.ndarray,
    p_ids: np.ndarray,
    config: ProtocolConfig,
) -> list[float]:
    """Bootstrap pareado vectorizado para Accuracy (exacto y ~50x más rápido)."""
    n = g_ids.shape[0]
    if n == 0:
        return [0.0, 0.0]
    rng = np.random.default_rng(config.bootstrap_seed)
    correct = (g_ids == p_ids).astype(float)
    resamples = config.bootstrap_resamples
    idx_mat = rng.integers(0, n, size=(resamples, n))
    scores = correct[idx_mat].mean(axis=1)
    alpha = (1.0 - config.ci_level) / 2.0
    low, high = np.percentile(scores, [alpha * 100.0, (1.0 - alpha) * 100.0])
    return [_r(low), _r(high)]


def bootstrap_ci(
    gold: Sequence[str],
    pred: Sequence[str],
    metric_fn: Callable[[np.ndarray, np.ndarray, list[str]], float],
    labels: list[str],
    config: ProtocolConfig = PROTOCOL,
) -> list[float]:
    """IC por percentiles con bootstrap pareado y semilla fija del protocolo."""
    n = len(gold)
    if n == 0:
        return [0.0, 0.0]
    if metric_fn is _macro_f1 or metric_fn is _accuracy:
        lbl2id = {lbl: i for i, lbl in enumerate(labels)}
        g_ids = np.asarray([lbl2id[str(x)] for x in gold], dtype=np.int64)
        p_ids = np.asarray([lbl2id[str(x)] for x in pred], dtype=np.int64)
        if metric_fn is _macro_f1:
            return _fast_macro_f1_bootstrap(g_ids, p_ids, len(labels), config)
        return _fast_accuracy_bootstrap(g_ids, p_ids, config)
    g = np.asarray(gold, dtype=object)
    p = np.asarray(pred, dtype=object)
    rng = np.random.default_rng(config.bootstrap_seed)
    scores = np.empty(config.bootstrap_resamples, dtype=float)
    for i in range(config.bootstrap_resamples):
        idx = rng.integers(0, n, size=n)
        scores[i] = metric_fn(g[idx], p[idx], labels)
    alpha = (1.0 - config.ci_level) / 2.0
    low, high = np.percentile(scores, [alpha * 100.0, (1.0 - alpha) * 100.0])
    return [_r(low), _r(high)]


def classification_metrics(
    gold: Sequence[str],
    pred: Sequence[str],
    config: ProtocolConfig = PROTOCOL,
) -> dict[str, Any]:
    """Conjunto estándar e invariable de métricas de clasificación."""
    if len(gold) != len(pred):
        raise ValueError("gold y pred deben tener la misma longitud")
    gold_s = [str(x) for x in gold]
    pred_s = [str(x) for x in pred]
    labels = sorted(set(gold_s) | set(pred_s))
    precision, recall, f1, support = precision_recall_fscore_support(
        gold_s, pred_s, labels=labels, zero_division=0
    )
    per_class = {
        label: {
            "precision": _r(precision[i]),
            "recall": _r(recall[i]),
            "f1": _r(f1[i]),
            "support": int(support[i]),
            "low_support": int(support[i]) < config.min_support_reportable,
        }
        for i, label in enumerate(labels)
    }
    return {
        "n": len(gold_s),
        "accuracy": _r(accuracy_score(gold_s, pred_s)) if gold_s else 0.0,
        "accuracy_ci95": bootstrap_ci(gold_s, pred_s, _accuracy, labels, config),
        "balanced_accuracy": _r(balanced_accuracy_score(gold_s, pred_s)) if gold_s else 0.0,
        "mcc": _r(matthews_corrcoef(gold_s, pred_s)) if len(set(gold_s)) > 1 else 0.0,
        "macro_f1": _r(f1_score(gold_s, pred_s, labels=labels, average="macro", zero_division=0))
        if gold_s
        else 0.0,
        "macro_f1_ci95": bootstrap_ci(gold_s, pred_s, _macro_f1, labels, config),
        "micro_f1": _r(f1_score(gold_s, pred_s, labels=labels, average="micro", zero_division=0))
        if gold_s
        else 0.0,
        "weighted_f1": _r(
            f1_score(gold_s, pred_s, labels=labels, average="weighted", zero_division=0)
        )
        if gold_s
        else 0.0,
        "confusion_matrix": {
            "labels": labels,
            "matrix": confusion_matrix(gold_s, pred_s, labels=labels).tolist() if gold_s else [],
        },
        "per_class": per_class,
    }


def area_under_risk_coverage(
    confidences: Sequence[float],
    correct: Sequence[bool],
) -> float:
    """Área bajo la curva riesgo-cobertura (AURC). Menor es mejor (0.0 ideal)."""
    n = len(confidences)
    if n == 0:
        return 0.0
    order = np.argsort(-np.asarray(confidences, dtype=float))
    corr_sorted = np.asarray(correct, dtype=float)[order]
    cum_errors = np.cumsum(1.0 - corr_sorted)
    counts = np.arange(1, n + 1, dtype=float)
    risks = cum_errors / counts
    return float(np.mean(risks))


def calibration_block(
    confidences: Sequence[float],
    correct: Sequence[bool],
    config: ProtocolConfig = PROTOCOL,
) -> dict[str, Any]:
    """ECE, Brier, AURC y métricas selectivas con umbrales congelados."""
    return {
        "ece": _r(expected_calibration_error(confidences, correct, n_bins=config.ece_bins)),
        "brier_top1": _r(brier_score_top1(confidences, correct)),
        "aurc": _r(area_under_risk_coverage(confidences, correct)),
        "selective": {
            f"{t:.2f}": {k: _r(v) for k, v in selective_metrics(confidences, correct, t).items()}
            for t in config.selective_thresholds
        },
    }


def slice_block(
    gold: Sequence[str],
    pred: Sequence[str],
    slices: dict[str, Sequence[bool]],
    config: ProtocolConfig = PROTOCOL,
) -> dict[str, Any]:
    """Métricas por subconjunto (fenómeno/grupo) con marca de soporte bajo."""
    result: dict[str, Any] = {}
    gold_arr = np.asarray([str(x) for x in gold], dtype=object)
    pred_arr = np.asarray([str(x) for x in pred], dtype=object)
    for name, mask_seq in slices.items():
        mask = np.asarray(mask_seq, dtype=bool)
        n = int(mask.sum())
        if n == 0:
            result[name] = {"n": 0, "low_support": True}
            continue
        g = gold_arr[mask].tolist()
        p = pred_arr[mask].tolist()
        labels = sorted(set(g) | set(p))
        result[name] = {
            "n": n,
            "accuracy": _r(np.mean(np.asarray(g, dtype=object) == np.asarray(p, dtype=object))),
            "accuracy_ci95": bootstrap_ci(g, p, _accuracy, labels, config),
            "macro_f1": _r(f1_score(g, p, labels=labels, average="macro", zero_division=0)),
            "low_support": n < config.min_support_reportable,
        }
    return result


def measure_latency(
    fn: Callable[[Any], Any],
    inputs: Sequence[Any],
    config: ProtocolConfig = PROTOCOL,
) -> dict[str, Any]:
    """Latencia por llamada individual (lote 1) con calentamiento previo."""
    if not inputs:
        return {"warmup": 0, "repeats": 0}
    cycle = list(inputs)
    for i in range(config.latency_warmup):
        fn(cycle[i % len(cycle)])
    samples: list[float] = []
    for i in range(config.latency_repeats):
        start = time.perf_counter()
        fn(cycle[i % len(cycle)])
        samples.append((time.perf_counter() - start) * 1000.0)
    arr = np.asarray(samples, dtype=float)
    return {
        "warmup": config.latency_warmup,
        "repeats": config.latency_repeats,
        "mean_ms": _r(statistics.mean(samples)),
        "p50_ms": _r(np.percentile(arr, 50)),
        "p95_ms": _r(np.percentile(arr, 95)),
        "p99_ms": _r(np.percentile(arr, 99)),
    }


def measure_python_heap_peak(fn: Callable[[], Any]) -> int:
    """Pico de memoria del heap de Python durante ``fn`` (tracemalloc)."""
    tracemalloc.start()
    try:
        fn()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return int(peak)


def _process_rss_bytes() -> int | None:
    try:
        import psutil  # noqa: PLC0415

        return int(psutil.Process().memory_info().rss)
    except Exception:
        return None


def measure_training(fn: Callable[[], Any]) -> tuple[Any, dict[str, Any]]:
    """Mide tiempo real, tiempo CPU, pico de heap Python y RSS de un entrenamiento."""
    rss_before = _process_rss_bytes()
    tracemalloc.start()
    wall_start = time.perf_counter()
    cpu_start = time.process_time()
    try:
        result = fn()
        wall_ms = (time.perf_counter() - wall_start) * 1000.0
        cpu_ms = (time.process_time() - cpu_start) * 1000.0
        _, heap_peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    rss_after = _process_rss_bytes()
    return result, {
        "train_wall_ms": _r(wall_ms),
        "train_cpu_ms": _r(cpu_ms),
        "train_heap_peak_bytes": int(heap_peak),
        "rss_before_bytes": rss_before,
        "rss_after_bytes": rss_after,
    }


def measure_batch_throughput(
    fn: Callable[[Sequence[Any]], Any],
    inputs: Sequence[Any],
) -> dict[str, Any]:
    """Mide throughput por lotes (ejemplos/segundo), separado de latencia lote 1."""
    if not inputs:
        return {"batch_size": 0, "batch_wall_ms": 0.0, "throughput_utt_per_sec": 0.0}
    wall_start = time.perf_counter()
    cpu_start = time.process_time()
    fn(inputs)
    wall_s = time.perf_counter() - wall_start
    cpu_ms = (time.process_time() - cpu_start) * 1000.0
    return {
        "batch_size": len(inputs),
        "batch_wall_ms": _r(wall_s * 1000.0),
        "batch_cpu_ms": _r(cpu_ms),
        "throughput_utt_per_sec": _r(len(inputs) / wall_s) if wall_s > 0 else 0.0,
    }


# --------------------------------------------------------------------------- #
# Registro histórico
# --------------------------------------------------------------------------- #


def build_record(  # noqa: PLR0913
    *,
    experiment_id: str,
    task: str,
    system_id: str,
    dataset_id: str,
    split: str,
    dataset_sha256: str,
    gold: Sequence[Any],
    pred: Sequence[Any],
    confidences: Sequence[float] | None = None,
    slices: dict[str, Sequence[bool]] | None = None,
    efficiency: dict[str, Any] | None = None,
    context: dict[str, Any] | None = None,
    notes: str = "",
    allow_blind: bool = False,
    config: ProtocolConfig = PROTOCOL,
) -> dict[str, Any]:
    """Construye un registro de medición conforme al protocolo (sin textos)."""
    if split == "blind" and not allow_blind:
        raise BlindSplitAccessError
    from ncl import __version__  # noqa: PLC0415

    gold_s = [str(x) for x in gold]
    pred_s = [str(x) for x in pred]
    calibration = None
    if confidences is not None:
        correct = [g == p for g, p in zip(gold_s, pred_s, strict=True)]
        calibration = calibration_block(confidences, correct, config)

    return {
        "record_schema_version": RECORD_SCHEMA_VERSION,
        "protocol_version": config.version,
        "protocol_fingerprint": protocol_fingerprint(config),
        "run_id": uuid.uuid4().hex[:12],
        "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "experiment_id": experiment_id,
        "task": task,
        "system_id": system_id,
        "system_version": __version__,
        "dataset": {
            "id": dataset_id,
            "split": split,
            "sha256": dataset_sha256,
            "n": len(gold_s),
            "blind_exposed": split == "blind",
        },
        "code": {"code_sha256": _cached_code_fingerprint(), **_cached_git_info()},
        "environment": _cached_environment_fingerprint(),
        "metrics": classification_metrics(gold_s, pred_s, config),
        "calibration": calibration,
        "slices": slice_block(gold_s, pred_s, slices, config) if slices else {},
        "efficiency": efficiency or {},
        "context": context or {},
        "notes": notes,
    }


def record_identity(record: dict[str, Any]) -> tuple[str, ...]:
    """Clave de idempotencia: mismo protocolo + datos + código + sistema."""
    return (
        record["protocol_version"],
        record["experiment_id"],
        record["task"],
        record["system_id"],
        record["dataset"]["id"],
        record["dataset"]["split"],
        record["dataset"]["sha256"],
        record["code"]["code_sha256"],
    )


def load_ledger(path: Path = LEDGER_PATH) -> list[dict[str, Any]]:
    """Carga el historial completo de mediciones."""
    if not path.exists():
        return []
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def append_many_to_ledger(
    records: Sequence[dict[str, Any]],
    path: Path = LEDGER_PATH,
    *,
    force: bool = False,
) -> int:
    """Añade en lote evitando releer el fichero JSONL por cada registro (O(N))."""
    if not records:
        return 0
    seen: set[tuple[str, ...]] = set()
    if not force:
        seen = {record_identity(r) for r in load_ledger(path)}
    lines: list[str] = []
    for record in records:
        identity = record_identity(record)
        if not force and identity in seen:
            continue
        seen.add(identity)
        lines.append(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    if not lines:
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.writelines(lines)
    return len(lines)


def append_to_ledger(
    record: dict[str, Any],
    path: Path = LEDGER_PATH,
    *,
    force: bool = False,
) -> bool:
    """Añade un registro al historial append-only.

    Devuelve ``False`` si ya existe una medición idéntica (mismo protocolo,
    datos, código y sistema) y no se fuerza la duplicación.
    """
    return append_many_to_ledger([record], path=path, force=force) > 0


def comparable(record_a: dict[str, Any], record_b: dict[str, Any]) -> bool:
    """Dos registros son comparables si comparten protocolo, tarea y dataset."""
    return (
        record_a["protocol_version"] == record_b["protocol_version"]
        and record_a["task"] == record_b["task"]
        and record_a["dataset"]["sha256"] == record_b["dataset"]["sha256"]
        and record_a["dataset"]["split"] == record_b["dataset"]["split"]
    )
