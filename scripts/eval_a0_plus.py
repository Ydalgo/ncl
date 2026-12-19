#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Experimento A0+ (Hipótesis H1): TF-IDF + rasgos lingüísticos estructurados.

Compara ``tfidf_{logreg,svm}_ling_plus`` contra ``tfidf_{logreg,svm}`` (E001)
sobre las mismas particiones ``val``, ``test`` y ``transfer`` de ``semantic_v0.2``
(nunca ``blind``), registrando resultados en ``HISTORIAL_MEDICIONES.jsonl`` bajo
el protocolo congelado ``NCL-EVAL-1.1``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from scipy.sparse import csr_matrix, hstack
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion
from sklearn.svm import LinearSVC

A0P_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(A0P_REPO_ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_semantic_v02 import DEFAULT_DATA_DIR, load_split  # noqa: E402
from run_measurements import (  # noqa: E402
    E001_MEASURED_SPLITS,
    HISTORY_MARKDOWN,
    _semantic_v02_slices,
    render_history,
)

from ncl.evaluation import (  # noqa: E402
    LEDGER_PATH,
    PROTOCOL,
    append_to_ledger,
    build_record,
    load_ledger,
    measure_batch_throughput,
    measure_latency,
    measure_python_heap_peak,
    measure_training,
    sha256_file,
)
from ncl.linguistics import LINGUISTIC_FEATURE_NAMES, extract_linguistic_matrix  # noqa: E402


class HybridTFIDFLinguisticModel:
    """Clasificador lineal sobre concatenación TF-IDF + rasgos lingüísticos."""

    def __init__(self, classifier: str = "svm", ling_weight: float = 0.5) -> None:
        self.classifier = classifier
        self.ling_weight = ling_weight
        self.labels: list[str] = []
        self.vectorizer = FeatureUnion(
            [
                (
                    "word",
                    TfidfVectorizer(
                        analyzer="word",
                        ngram_range=(1, 2),
                        max_features=10000,
                        min_df=2,
                        sublinear_tf=True,
                    ),
                ),
                (
                    "char",
                    TfidfVectorizer(
                        analyzer="char_wb",
                        ngram_range=(3, 5),
                        max_features=5000,
                        min_df=2,
                        sublinear_tf=True,
                    ),
                ),
            ]
        )
        base_clf: Any
        if classifier == "logreg":
            base_clf = LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42)
        elif classifier == "svm":
            base_clf = LinearSVC(C=1.0, class_weight="balanced", random_state=42, max_iter=5000, dual="auto")
        else:
            raise ValueError(f"Clasificador no soportado: {classifier}")
        self.clf = CalibratedClassifierCV(base_clf, cv=3, method="sigmoid")

    def _transform(self, texts: list[str], *, fit: bool = False):
        tfidf = self.vectorizer.fit_transform(texts) if fit else self.vectorizer.transform(texts)
        ling = csr_matrix(extract_linguistic_matrix(texts) * self.ling_weight)
        return hstack([tfidf, ling]).tocsr()

    def fit(self, texts: list[str], labels: list[str]) -> HybridTFIDFLinguisticModel:
        self.labels = sorted(set(labels))
        label_to_id = {lbl: i for i, lbl in enumerate(self.labels)}
        y = [label_to_id[lbl] for lbl in labels]
        x_mat = self._transform(texts, fit=True)
        self.clf.fit(x_mat, y)
        return self

    def predict(self, texts: list[str]) -> list[dict[str, Any]]:
        x_mat = self._transform(texts, fit=False)
        probs = self.clf.predict_proba(x_mat)
        preds = probs.argmax(axis=1)
        return [
            {"label": self.labels[int(idx)], "confidence": float(probs[i, int(idx)])}
            for i, idx in enumerate(preds)
        ]

    def predict_single(self, text: str) -> dict[str, Any]:
        return self.predict([text])[0]


def run_a0_plus(data_dir: Path = DEFAULT_DATA_DIR) -> list[dict[str, Any]]:
    train_path = data_dir / "train" / "data.jsonl"
    if not train_path.exists():
        print(f"[A0+] omitido: no existe {train_path}")
        return []

    train_rows = load_split(data_dir, "train")
    train_texts = [r["text"] for r in train_rows]
    train_labels = [r["intent_group"] for r in train_rows]
    records: list[dict[str, Any]] = []

    for classifier in ("logreg", "svm"):
        system_id = f"tfidf_{classifier}_ling_plus"
        model = HybridTFIDFLinguisticModel(classifier=classifier, ling_weight=0.5)
        _, train_stats = measure_training(lambda m=model: m.fit(train_texts, train_labels))
        for split in E001_MEASURED_SPLITS:
            rows = load_split(data_dir, split)
            texts = [r["text"] for r in rows]
            preds = model.predict(texts)
            efficiency = {
                "training": train_stats,
                "latency": measure_latency(model.predict_single, texts),
                "batch": measure_batch_throughput(model.predict, texts),
                "python_heap_peak_bytes": measure_python_heap_peak(lambda t=texts: model.predict(t)),
            }
            records.append(
                build_record(
                    experiment_id="E001",
                    task="intent_group",
                    system_id=system_id,
                    dataset_id="semantic_v0.2",
                    split=split,
                    dataset_sha256=sha256_file(data_dir / split / "data.jsonl"),
                    gold=[r["intent_group"] for r in rows],
                    pred=[p["label"] for p in preds],
                    confidences=[p["confidence"] for p in preds],
                    slices=_semantic_v02_slices(rows),
                    efficiency=efficiency,
                    context={
                        "train_sha256": sha256_file(train_path),
                        "n_train": len(train_rows),
                        "n_linguistic_features": len(LINGUISTIC_FEATURE_NAMES),
                        "ling_weight": model.ling_weight,
                    },
                )
            )
    return records


def main() -> int:
    records = run_a0_plus()
    added = sum(append_to_ledger(r, LEDGER_PATH) for r in records)
    HISTORY_MARKDOWN.write_text(
        render_history(load_ledger(LEDGER_PATH)), encoding="utf-8", newline="\n"
    )
    for rec in records:
        m = rec["metrics"]
        cal = rec["calibration"]
        print(
            f"{rec['system_id']} {rec['dataset']['split']}: "
            f"acc={m['accuracy']:.4f} macroF1={m['macro_f1']:.4f} "
            f"mcc={m['mcc']:.4f} ece={cal['ece']:.4f} aurc={cal['aurc']:.4f}"
        )
    print(f"registros nuevos={added} / medidos={len(records)} ({PROTOCOL.version})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
