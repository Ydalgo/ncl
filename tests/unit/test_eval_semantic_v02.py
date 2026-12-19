# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

# ruff: noqa: PLR2004

"""Tests de la evaluación E001 sobre el dataset semántico v0.2."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import eval_semantic_v02 as evaluation
from ncl.models.baseline import BaselineConfig, TFIDFBaseline

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "data" / "processed" / "semantic_v0.2"
EXPERIMENT_DIR = REPO_ROOT / "experiments" / "E001_baselines_v02"


def test_load_split_counts_match_manifest() -> None:
    manifest = json.loads((DATA_DIR / "manifest.json").read_text(encoding="utf-8"))
    rows = {split: evaluation.load_split(DATA_DIR, split) for split in evaluation.SPLITS}

    for split in evaluation.SPLITS:
        assert len(rows[split]) == manifest["splits"][split]["count"]
    assert sum(len(value) for value in rows.values()) == manifest["total_examples"]


def test_compute_report_perfect_and_zero() -> None:
    rows = [{"intent_group": "autorizar"}, {"intent_group": "prohibir"}]

    perfect = evaluation.compute_report(rows, ["autorizar", "prohibir"])
    assert perfect["macro_f1"] == 1.0
    assert perfect["accuracy"] == 1.0
    assert perfect["micro_f1"] == 1.0

    wrong = evaluation.compute_report(rows, ["prohibir", "autorizar"])
    assert wrong["accuracy"] == 0.0
    assert wrong["macro_f1"] == 0.0


def test_compute_phenomenon_metrics_slices_rows() -> None:
    def make_row(intent_group: str, *, has_negation: bool, condition_type: str) -> dict[str, Any]:
        return {
            "intent_group": intent_group,
            "has_negation": has_negation,
            "condition_type": condition_type,
            "modalities": [],
            "references": [],
            "is_ambiguous": False,
            "negation_type": "",
        }

    rows = [
        make_row("autorizar", has_negation=False, condition_type="direct"),
        make_row("prohibir", has_negation=True, condition_type="conditional_si"),
    ]
    predictions = ["autorizar", "prohibir"]

    metrics = evaluation.compute_phenomenon_metrics(rows, predictions)

    assert metrics["all"]["count"] == 2
    assert metrics["has_negation"]["count"] == 1
    assert metrics["condition_si"]["count"] == 1
    assert metrics["ambiguous"]["count"] == 0
    assert metrics["has_negation"]["accuracy"] == 1.0


def test_rule_detection_metrics_on_committed_test_split() -> None:
    test_rows = evaluation.load_split(DATA_DIR, "test")
    rules = evaluation.compute_rule_detection_metrics(test_rows)

    assert set(rules) == {"negation_detection", "condition_detection", "question_detection"}
    assert rules["negation_detection"]["support"] == 29
    assert rules["condition_detection"]["support"] == 26
    assert rules["question_detection"]["support"] == 10
    assert rules["negation_detection"]["f1"] >= 0.9
    assert rules["question_detection"]["f1"] >= 0.8
    assert rules["condition_detection"]["precision"] >= 0.9


def test_tfidf_baseline_and_benchmark_smoke() -> None:
    texts = [
        ("Hazlo.", "ordenar"),
        ("Debes hacerlo.", "ordenar"),
        ("Puedes hacerlo.", "autorizar"),
        ("Te permito hacerlo.", "autorizar"),
        ("No lo hagas.", "prohibir"),
        ("No debes hacerlo.", "prohibir"),
        ("Hazlo mañana.", "ordenar"),
        ("Puedes hacerlo mañana.", "autorizar"),
        ("No puedes hacerlo.", "prohibir"),
    ]
    rows = [{"text": text, "intent_group": label} for text, label in texts]
    model = TFIDFBaseline(BaselineConfig(tfidf_min_df=1, classifier="logreg", calibrate=False))
    model.fit(evaluation.to_labeled(rows), label_key="intent_group")
    predictions = model.predict([row["text"] for row in rows])
    assert len(predictions) == len(rows)
    assert all(
        prediction["label"] in {"autorizar", "ordenar", "prohibir"} for prediction in predictions
    )

    benchmark = evaluation.benchmark_model(model, rows, train_seconds=0.01, repeats=10)
    assert benchmark["single_predict_repeats"] == 10
    assert benchmark["batch_size"] == len(rows)
    assert benchmark["throughput_examples_per_second"] > 0
    assert benchmark["latency_ms"]["p50"] <= benchmark["latency_ms"]["p99"]


def test_render_report_matches_committed_readme() -> None:
    summary = json.loads((EXPERIMENT_DIR / "results_summary.json").read_text(encoding="utf-8"))
    readme = (EXPERIMENT_DIR / "README.md").read_text(encoding="utf-8")

    rendered = evaluation.render_report(summary)

    assert rendered == readme
    assert "## Resultados globales por partición (macro-F1)" in rendered
    assert "## Reglas lingüísticas E001 en test" in rendered


def test_evaluate_model_end_to_end_with_small_rows(tmp_path: Path) -> None:
    def make_rows(count: int) -> list[dict[str, Any]]:
        base = [
            ("Hazlo.", "ordenar"),
            ("Puedes hacerlo.", "autorizar"),
            ("No lo hagas.", "prohibir"),
        ]
        return [
            {
                "id": f"tiny_{index}_{label}",
                "text": f"{text[:-1]} caso {index}.",
                "intent_group": label,
                "adversarial_family": f"fam_{index}",
                "has_negation": label == "prohibir",
                "condition_type": "direct",
                "modalities": [],
                "references": [],
                "is_ambiguous": False,
                "negation_type": "explicit" if label == "prohibir" else "",
            }
            for index in range(count)
            for text, label in base
        ]

    splits = {
        "train": make_rows(5),
        "val": make_rows(2),
        "test": make_rows(2),
        "transfer": make_rows(1),
        "blind": make_rows(1),
    }
    config = BaselineConfig(
        tfidf_min_df=1,
        tfidf_word_ngram_range=(1, 1),
        tfidf_char_ngram_range=(3, 4),
        classifier="logreg",
        calibrate=False,
    )

    metrics = evaluation.evaluate_model("tiny_logreg", config, splits["train"], splits, tmp_path)

    assert metrics["n_train"] == len(splits["train"])
    assert metrics["n_test"] == len(splits["test"])
    assert (tmp_path / "tiny_logreg" / "metrics.json").is_file()
    assert (tmp_path / "tiny_logreg" / "tfidf_baseline.pkl").is_file()
    assert metrics["per_split"]["test"]["count"] == len(splits["test"])
    assert set(metrics["rules_on_test"]) == {
        "negation_detection",
        "condition_detection",
        "question_detection",
    }
