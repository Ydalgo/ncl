#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""Evalúa baselines E001 (TF-IDF + LogReg/SVM) sobre el dataset semántico v0.2.

Genera métricas globales y por fenómeno (negación, condición, modalidad,
referencias, ambigüedad), análisis de errores, benchmark CPU y un informe
Markdown en ``experiments/E001_baselines_v02/``.

Uso::

    python scripts/eval_semantic_v02.py
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    precision_recall_fscore_support,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from ncl.bayesian import (  # noqa: E402
    brier_score_top1,
    expected_calibration_error,
    selective_metrics,
)
from ncl.models.baseline import (  # noqa: E402
    BaselineConfig,
    TFIDFBaseline,
    rule_based_analysis,
)

DEFAULT_DATA_DIR = REPO_ROOT / "data" / "processed" / "semantic_v0.2"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "experiments" / "E001_baselines_v02"
SPLITS = ("train", "val", "test", "transfer", "blind")
MAX_REPORTED_ERRORS = 30


@dataclass
class LabeledExample:
    """Ejemplo mínimo para el baseline TF-IDF."""

    text: str
    intent_group: str


def load_split(data_dir: Path, split: str) -> list[dict[str, Any]]:
    """Carga las filas JSONL de una partición."""
    path = data_dir / split / "data.jsonl"
    return [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]


def to_labeled(rows: list[dict[str, Any]]) -> list[LabeledExample]:
    return [LabeledExample(text=row["text"], intent_group=row["intent_group"]) for row in rows]


def compute_report(rows: list[dict[str, Any]], predictions: list[str]) -> dict[str, Any]:
    """Calcula classification_report y macro/micro/weighted F1."""
    gold = [row["intent_group"] for row in rows]
    labels = sorted(set(gold) | set(predictions))
    report = classification_report(
        gold,
        predictions,
        labels=labels,
        output_dict=True,
        zero_division=0,
    )
    return {
        "macro_f1": float(f1_score(gold, predictions, average="macro", zero_division=0)),
        "micro_f1": float(f1_score(gold, predictions, average="micro", zero_division=0)),
        "weighted_f1": float(f1_score(gold, predictions, average="weighted", zero_division=0)),
        "accuracy": float(accuracy_score(gold, predictions)),
        "classification_report": report,
    }


def slice_metrics(
    rows: list[dict[str, Any]],
    predictions: list[str],
    predicate: Callable[[dict[str, Any]], bool],
) -> dict[str, Any]:
    """Métricas en el subconjunto de filas que cumplen el predicado."""
    selected = [(row, pred) for row, pred in zip(rows, predictions, strict=True) if predicate(row)]
    if not selected:
        return {"count": 0, "accuracy": None, "macro_f1": None}
    gold = [row["intent_group"] for row, _ in selected]
    pred = [pred for _, pred in selected]
    return {
        "count": len(selected),
        "accuracy": float(sum(g == p for g, p in zip(gold, pred, strict=True)) / len(selected)),
        "macro_f1": float(f1_score(gold, pred, average="macro", zero_division=0)),
    }


def compute_phenomenon_metrics(
    rows: list[dict[str, Any]],
    predictions: list[str],
) -> dict[str, Any]:
    """Subconjuntos por fenómeno lingüístico anotado en el dataset."""
    return {
        "all": slice_metrics(rows, predictions, lambda _row: True),
        "has_negation": slice_metrics(rows, predictions, lambda row: bool(row["has_negation"])),
        "no_negation": slice_metrics(rows, predictions, lambda row: not row["has_negation"]),
        "condition_non_direct": slice_metrics(
            rows, predictions, lambda row: row["condition_type"] != "direct"
        ),
        "condition_si": slice_metrics(
            rows, predictions, lambda row: row["condition_type"] == "conditional_si"
        ),
        "condition_aunque": slice_metrics(
            rows, predictions, lambda row: row["condition_type"] == "conditional_aunque"
        ),
        "indirect": slice_metrics(
            rows, predictions, lambda row: row["condition_type"] == "indirect"
        ),
        "has_modality": slice_metrics(rows, predictions, lambda row: bool(row["modalities"])),
        "has_references": slice_metrics(rows, predictions, lambda row: bool(row["references"])),
        "ambiguous": slice_metrics(rows, predictions, lambda row: bool(row["is_ambiguous"])),
        "litotes": slice_metrics(rows, predictions, lambda row: row["negation_type"] == "litotes"),
    }


def compute_rule_detection_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Evalúa reglas lingüísticas E001 frente a anotaciones del dataset."""
    gold_neg = [bool(row["has_negation"]) for row in rows]
    pred_neg = [bool(rule_based_analysis(row["text"])["has_negation"]) for row in rows]
    gold_cond = [row["condition_type"] != "direct" for row in rows]
    pred_cond = [bool(rule_based_analysis(row["text"])["has_condition"]) for row in rows]
    gold_question = [row["intent_group"] == "preguntar" for row in rows]
    pred_question = [bool(rule_based_analysis(row["text"])["is_question"]) for row in rows]

    results: dict[str, Any] = {}
    for name, gold, pred in (
        ("negation_detection", gold_neg, pred_neg),
        ("condition_detection", gold_cond, pred_cond),
        ("question_detection", gold_question, pred_question),
    ):
        precision, recall, f1, _ = precision_recall_fscore_support(
            gold,
            pred,
            average="binary",
            zero_division=0,
        )
        results[name] = {
            "precision": float(precision),
            "recall": float(recall),
            "f1": float(f1),
            "support": int(sum(gold)),
            "predicted": int(sum(pred)),
        }
    return results


def benchmark_model(
    model: TFIDFBaseline,
    rows: list[dict[str, Any]],
    *,
    train_seconds: float,
    repeats: int = 200,
) -> dict[str, Any]:
    """Mide latencia por frase (P50/P95/P99) y throughput en CPU."""
    texts = [row["text"] for row in rows]
    sample_cycle = texts * ((repeats // max(len(texts), 1)) + 1)
    latencies_ms: list[float] = []
    for text in sample_cycle[:repeats]:
        start = time.perf_counter()
        model.predict_single(text)
        latencies_ms.append((time.perf_counter() - start) * 1000.0)
    latencies = np.array(latencies_ms)

    batch_start = time.perf_counter()
    model.predict(texts)
    batch_seconds = time.perf_counter() - batch_start
    throughput = len(texts) / batch_seconds if batch_seconds > 0 else 0.0

    return {
        "train_seconds": round(train_seconds, 6),
        "single_predict_repeats": len(latencies_ms),
        "latency_ms": {
            "mean": round(statistics.mean(latencies_ms), 4),
            "p50": round(float(np.percentile(latencies, 50)), 4),
            "p95": round(float(np.percentile(latencies, 95)), 4),
            "p99": round(float(np.percentile(latencies, 99)), 4),
            "min": round(float(latencies.min()), 4),
            "max": round(float(latencies.max()), 4),
        },
        "batch_size": len(texts),
        "batch_seconds": round(batch_seconds, 6),
        "throughput_examples_per_second": round(throughput, 2),
    }


def evaluate_model(
    name: str,
    config: BaselineConfig,
    train_rows: list[dict[str, Any]],
    splits_rows: dict[str, list[dict[str, Any]]],
    output_dir: Path,
) -> dict[str, Any]:
    """Entrena y evalúa un baseline; devuelve resumen y escribe artefactos."""
    model = TFIDFBaseline(config)
    train_examples = to_labeled(train_rows)
    start = time.perf_counter()
    model.fit(train_examples, label_key="intent_group")
    train_seconds = time.perf_counter() - start

    model_dir = output_dir / name
    model_dir.mkdir(parents=True, exist_ok=True)
    model_path = model_dir / "tfidf_baseline.pkl"
    model.save(model_path)

    per_split: dict[str, Any] = {}
    errors: list[dict[str, Any]] = []
    for split_name in ("test", "val", "transfer", "blind"):
        rows = splits_rows[split_name]
        preds = model.predict([row["text"] for row in rows])
        predicted = [prediction["label"] for prediction in preds]
        report = compute_report(rows, predicted)
        gold_labels = [row["intent_group"] for row in rows]
        confidences = [float(prediction["confidence"]) for prediction in preds]
        correct = [p == g for p, g in zip(predicted, gold_labels, strict=True)]
        entry: dict[str, Any] = {
            "count": len(rows),
            "macro_f1": report["macro_f1"],
            "micro_f1": report["micro_f1"],
            "weighted_f1": report["weighted_f1"],
            "accuracy": report["accuracy"],
            "calibration": {
                "ece": round(expected_calibration_error(confidences, correct, n_bins=10), 4),
                "brier_top1": round(brier_score_top1(confidences, correct), 4),
                "selective_at_0_5": selective_metrics(confidences, correct, threshold=0.5),
            },
            "classification_report": report["classification_report"],
        }
        if split_name == "test":
            entry["phenomena"] = compute_phenomenon_metrics(rows, predicted)
            for row, prediction in zip(rows, preds, strict=True):
                if prediction["label"] != row["intent_group"]:
                    errors.append(
                        {
                            "id": row["id"],
                            "text": row["text"],
                            "gold": row["intent_group"],
                            "predicted": prediction["label"],
                            "confidence": round(float(prediction["confidence"]), 4),
                            "family": row["adversarial_family"],
                        }
                    )
        per_split[split_name] = entry

    test_rows = splits_rows["test"]
    benchmark = benchmark_model(model, test_rows, train_seconds=train_seconds)
    rule_metrics = compute_rule_detection_metrics(test_rows)

    metrics_payload: dict[str, Any] = {
        "experiment": "E001_baselines_v02",
        "model": name,
        "config": config.__dict__,
        "dataset_version": "0.2.0",
        "n_train": len(train_rows),
        "n_test": len(test_rows),
        "class_labels": model.labels,
        "per_split": per_split,
        "test_phenomena": per_split["test"]["phenomena"],
        "rules_on_test": rule_metrics,
        "benchmark_test": benchmark,
        "model_size_bytes": model_path.stat().st_size,
        "errors_test": errors,
    }
    (model_dir / "metrics.json").write_text(
        json.dumps(metrics_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return metrics_payload


PHENOMENA = (
    "all",
    "has_negation",
    "no_negation",
    "condition_non_direct",
    "condition_si",
    "condition_aunque",
    "indirect",
    "has_modality",
    "has_references",
    "ambiguous",
    "litotes",
)


def _render_config(summary: dict[str, Any]) -> list[str]:
    """Cabecera y configuración del informe."""
    splits = summary["splits"]
    return [
        "# E001 — Baselines A0/A1 sobre dataset semántico v0.2",
        "",
        "> Generado automáticamente por `scripts/eval_semantic_v02.py`.",
        "",
        "## Configuración",
        "",
        f"- Dataset: `data/processed/semantic_v0.2` (v{summary['dataset_version']})",
        (
            f"- Ejemplos: train={splits['train']} | val={splits['val']} | "
            f"test={splits['test']} | transfer={splits['transfer']} | "
            f"blind={splits['blind']}"
        ),
        "- Etiqueta objetivo: `intent_group` (14 clases)",
        "- Baseline: TF-IDF palabras (1,2) + caracteres (3,5) + LogReg / LinearSVM calibrados",
        "",
    ]


def _render_global_tables(summary: dict[str, Any]) -> list[str]:
    """Tablas de macro-F1 por partición y benchmark CPU."""
    lines = [
        "## Resultados globales por partición (macro-F1)",
        "",
        "| Modelo | Val | Test | Transfer | Blind |",
        "|--------|-----|------|----------|-------|",
    ]
    for name, result in summary["models"].items():
        row = [name]
        for split in ("val", "test", "transfer", "blind"):
            row.append(f"{result['per_split'][split]['macro_f1']:.4f}")
        lines.append("| " + " | ".join(row) + " |")
    lines += [
        "",
        "## Benchmark CPU (test)",
        "",
        "| Modelo | Train (s) | P50 (ms) | P95 (ms) | P99 (ms) | Throughput (ej/s) | Tamaño (KB) |",
        "|--------|-----------|----------|----------|----------|-------------------|-------------|",
    ]
    for name, result in summary["models"].items():
        benchmark = result["benchmark_test"]
        latency = benchmark["latency_ms"]
        lines.append(
            f"| {name} | {benchmark['train_seconds']:.4f} | {latency['p50']:.3f} | "
            f"{latency['p95']:.3f} | {latency['p99']:.3f} | "
            f"{benchmark['throughput_examples_per_second']:.1f} | "
            f"{result['model_size_bytes'] / 1024:.1f} |"
        )
    lines += [
        "",
        "## Calibración y abstención en test",
        "",
        "| Modelo | ECE | Brier top-1 | Cobertura (>=0.5) | Exactitud selectiva (>=0.5) |",
        "|--------|-----|-------------|-------------------|-----------------------------|",
    ]
    for name, result in summary["models"].items():
        cal = result["per_split"]["test"]["calibration"]
        sel = cal["selective_at_0_5"]
        lines.append(
            f"| {name} | {cal['ece']:.4f} | {cal['brier_top1']:.4f} | "
            f"{sel['coverage']:.4f} | {sel['selective_accuracy']:.4f} |"
        )
    lines.append("")
    return lines


def _render_phenomena(summary: dict[str, Any]) -> list[str]:
    """Tabla de métricas por fenómeno en test."""
    lines = [
        "## Métricas por fenómeno en test",
        "",
        "| Fenómeno | n | Mejor modelo | Accuracy | Macro-F1 |",
        "|----------|---|--------------|----------|----------|",
    ]
    for phenomenon in PHENOMENA:
        values = {
            name: result["test_phenomena"].get(phenomenon, {})
            for name, result in summary["models"].items()
        }
        present = {name: value for name, value in values.items() if value.get("count")}
        if not present:
            continue
        best_name, best_value = max(
            present.items(),
            key=lambda item: item[1]["accuracy"] if item[1]["accuracy"] is not None else -1.0,
        )
        lines.append(
            f"| {phenomenon} | {best_value['count']} | {best_name} | "
            f"{best_value['accuracy']:.4f} | {best_value['macro_f1']:.4f} |"
        )
    lines.append("")
    return lines


def _render_rules(summary: dict[str, Any]) -> list[str]:
    """Tabla de detección de reglas lingüísticas E001 en test."""
    lines = [
        "## Reglas lingüísticas E001 en test",
        "",
        "| Tarea | Precision | Recall | F1 | Soporte |",
        "|-------|-----------|--------|----|---------|",
    ]
    for task, value in summary["rules_on_test"].items():
        lines.append(
            f"| {task} | {value['precision']:.3f} | {value['recall']:.3f} | "
            f"{value['f1']:.3f} | {value['support']} |"
        )
    lines.append("")
    return lines


def _render_errors(summary: dict[str, Any]) -> list[str]:
    """Listado de errores en test por modelo (truncado)."""
    lines = ["## Errores en test", ""]
    for name, result in summary["models"].items():
        errors = result["errors_test"]
        lines += [f"### {name} ({len(errors)} errores)", ""]
        for error in errors[:MAX_REPORTED_ERRORS]:
            lines.append(
                f"- `{error['text']}` — gold `{error['gold']}` → pred `{error['predicted']}` "
                f"(conf {error['confidence']:.2f})"
            )
        if not errors:
            lines.append("- Sin errores.")
        if len(errors) > MAX_REPORTED_ERRORS:
            lines.append(
                f"- … y {len(errors) - MAX_REPORTED_ERRORS} errores más en `metrics.json`."
            )
        lines.append("")
    return lines


def render_report(summary: dict[str, Any]) -> str:
    """Genera informe Markdown legible del experimento."""
    lines = _render_config(summary)
    lines += _render_global_tables(summary)
    lines += _render_phenomena(summary)
    lines += _render_rules(summary)
    lines += _render_errors(summary)
    lines += [
        "## Notas",
        "",
        (
            "- El dataset v0.2 corrige la fuga por familia de v0.1: las familias adversariales "
            "completas se asignan a una sola partición y se verifican colisiones exactas, "
            "normalizadas y de familia."
        ),
        (
            "- Las métricas son sobre etiquetas generadas por reglas/plantillas; la revisión "
            "humana independiente (≥2 anotadores) queda pendiente antes de usar test como "
            "evaluación ciega definitiva."
        ),
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args(argv)

    splits_rows = {split: load_split(args.data_dir, split) for split in SPLITS}
    train_rows = splits_rows["train"]

    logreg_config = BaselineConfig(
        tfidf_word_ngram_range=(1, 2),
        tfidf_char_ngram_range=(3, 5),
        tfidf_max_features=10000,
        tfidf_min_df=2,
        classifier="logreg",
        calibrate=True,
    )
    svm_config = BaselineConfig(
        tfidf_word_ngram_range=(1, 2),
        tfidf_char_ngram_range=(3, 5),
        tfidf_max_features=10000,
        tfidf_min_df=2,
        classifier="svm",
        calibrate=True,
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    models = {
        "tfidf_logreg": evaluate_model(
            "tfidf_logreg", logreg_config, train_rows, splits_rows, args.output_dir
        ),
        "tfidf_svm": evaluate_model(
            "tfidf_svm", svm_config, train_rows, splits_rows, args.output_dir
        ),
    }

    gold_counts = Counter(row["intent_group"] for row in splits_rows["test"])
    summary: dict[str, Any] = {
        "experiment": "E001_baselines_v02",
        "dataset_version": "0.2.0",
        "splits": {split: len(rows) for split, rows in splits_rows.items()},
        "test_label_distribution": dict(sorted(gold_counts.items())),
        "models": models,
        "rules_on_test": models["tfidf_logreg"]["rules_on_test"],
    }
    (args.output_dir / "results_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    (args.output_dir / "README.md").write_text(
        render_report(summary), encoding="utf-8", newline="\n"
    )

    for name, result in models.items():
        test_metrics = result["per_split"]["test"]
        print(
            f"{name}: test macro-F1={test_metrics['macro_f1']:.4f} "
            f"accuracy={test_metrics['accuracy']:.4f} "
            f"P99={result['benchmark_test']['latency_ms']['p99']:.3f}ms"
        )
    print(f"Informe: {args.output_dir / 'README.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
