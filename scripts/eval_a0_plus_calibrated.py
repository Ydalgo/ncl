#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Calibración post-hoc (Temperature Scaling en ``val``) para A0+ bajo NCL-EVAL-1.1.

Ajusta la temperatura ``T`` exclusivamente sobre ``val`` y evalúa ``test`` y
``transfer`` (nunca ``blind``), demostrando que el ECE baja sin alterar las
predicciones top-1 (Accuracy / Macro-F1 / MCC).
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np

CAL_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAL_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_a0_plus import HybridTFIDFLinguisticModel  # noqa: E402
from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402
from run_measurements import (  # noqa: E402
    HISTORY_MARKDOWN,
    _semantic_v02_slices,
    render_history,
)

from ncl.bayesian import apply_temperature_scaling, fit_temperature_scaling  # noqa: E402
from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_to_ledger,
    build_record,
    load_ledger,
    measure_training,
    sha256_file,
)
from ncl.linguistics import LINGUISTIC_FEATURE_NAMES  # noqa: E402


def run_calibration(data_dir: Path = DEFAULT_DATA_DIR) -> list[dict[str, Any]]:
    train_path = data_dir / "train" / "data.jsonl"
    if not train_path.exists():
        print(f"[cal] omitido: no existe {train_path}")
        return []

    train_rows = load_split(data_dir, "train")
    val_rows = load_split(data_dir, "val")
    train_texts = [r["text"] for r in train_rows]
    train_labels = [r["intent_group"] for r in train_rows]
    val_texts = [r["text"] for r in val_rows]

    records: list[dict[str, Any]] = []
    for classifier in ("logreg", "svm"):
        model = HybridTFIDFLinguisticModel(classifier=classifier, ling_weight=0.5)
        _, train_stats = measure_training(lambda m=model: m.fit(train_texts, train_labels))
        label_to_id = {lbl: i for i, lbl in enumerate(model.labels)}

        val_probs = model.clf.predict_proba(model._transform(val_texts, fit=False))
        val_y = [label_to_id[r["intent_group"]] for r in val_rows]
        temperature = fit_temperature_scaling(val_probs, val_y)

        system_id = f"tfidf_{classifier}_ling_plus_temp"
        for split in ("test", "transfer"):
            rows = load_split(data_dir, split)
            texts = [r["text"] for r in rows]
            raw_probs = model.clf.predict_proba(model._transform(texts, fit=False))
            cal_probs = apply_temperature_scaling(raw_probs, temperature)
            pred_idx = np.argmax(cal_probs, axis=1)
            preds = [model.labels[int(i)] for i in pred_idx]
            confs = [float(cal_probs[i, int(idx)]) for i, idx in enumerate(pred_idx)]

            records.append(
                build_record(
                    experiment_id="E001",
                    task="intent_group",
                    system_id=system_id,
                    dataset_id="semantic_v0.2",
                    split=split,
                    dataset_sha256=sha256_file(data_dir / split / "data.jsonl"),
                    gold=[r["intent_group"] for r in rows],
                    pred=preds,
                    confidences=confs,
                    slices=_semantic_v02_slices(rows),
                    efficiency={"training": train_stats},
                    context={
                        "train_sha256": sha256_file(train_path),
                        "val_sha256": sha256_file(data_dir / "val" / "data.jsonl"),
                        "temperature": round(temperature, 4),
                        "n_linguistic_features": len(LINGUISTIC_FEATURE_NAMES),
                        "ling_weight": model.ling_weight,
                    },
                )
            )
    return records


def main() -> int:
    records = run_calibration()
    added = sum(append_to_ledger(r, LEDGER_PATH) for r in records)
    HISTORY_MARKDOWN.write_text(
        render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n"
    )
    for rec in records:
        m = rec["metrics"]
        cal = rec["calibration"]
        print(
            f"{rec['system_id']} {rec['dataset']['split']} "
            f"(T={rec['context']['temperature']}): "
            f"macroF1={m['macro_f1']:.4f} ece={cal['ece']:.4f} "
            f"brier={cal['brier_top1']:.4f} aurc={cal['aurc']:.4f}"
        )
    print(f"registros nuevos={added} / medidos={len(records)} ({PROTOCOL.version})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
