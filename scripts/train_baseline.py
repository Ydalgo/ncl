#!/usr/bin/env python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only

"""
Script para entrenar baseline A0 (TF-IDF + LogReg/SVM) y evaluar.
"""

from __future__ import annotations
import sys
from pathlib import Path

# Añadir src al path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ncl.data.loaders import load_dev_dataset
from ncl.data.splits import create_splits, save_splits, verify_no_leakage
from ncl.models.baseline import BaselineConfig, train_baseline_experiment, TFIDFBaseline, HybridBaseline
from ncl.models.baseline import rule_based_analysis, detect_negation, detect_condition, detect_modality
from ncl.core.schema import NCLInput, NCLOutput, CommunicativeAct, Polarity, ModalityType, EvidenceSpan


def main():
    print("=" * 60)
    print("NCL - Experimento E001: Baselines (A0/A1)")
    print("=" * 60)

    # 1. Cargar dataset de desarrollo
    print("\n1. Cargando dataset de desarrollo...")
    examples = load_dev_dataset()
    print(f"   Ejemplos cargados: {len(examples)}")

    # Mostrar distribución de intenciones
    from collections import Counter
    intent_dist = Counter(ex.intent for ex in examples)
    print(f"   Intenciones únicas: {len(intent_dist)}")
    for intent, count in intent_dist.most_common():
        print(f"     {intent}: {count}")

    # 2. Crear particiones sin fuga
    print("\n2. Creando particiones estratificadas por fenómenos...")
    splits = create_splits(examples, stratify_by="phenomena", seed=42)
    for name, split in splits.items():
        print(f"   {name}: {len(split.examples)} ejemplos (hash: {split.metadata['hash']})")

    # Verificar no fuga
    verification = verify_no_leakage(splits)
    print(f"   Verificación no-fuga: {'OK' if verification['clean'] else 'FAIL'}")
    if not verification['clean']:
        for c in verification['collisions']:
            print(f"     COLISIÓN: {c['split_a']} <-> {c['split_b']}: {c['text']}")

    # Guardar particiones
    data_dir = Path(__file__).parent.parent / "data" / "processed" / "E001_baselines"
    manifest = save_splits(splits, data_dir)
    print(f"   Particiones guardadas en: {data_dir}")

    # 3. Entrenar baseline TF-IDF + LogReg
    print("\n3. Entrenando baseline TF-IDF + LogReg...")
    config = BaselineConfig(
        tfidf_word_ngram_range=(1, 2),
        tfidf_char_ngram_range=(3, 5),
        tfidf_max_features=10000,
        classifier="logreg",
        calibrate=True,
        confidence_threshold=0.7,
    )

    output_dir = Path(__file__).parent.parent / "experiments" / "E001_baselines" / "tfidf_logreg"
    result = train_baseline_experiment(
        examples=splits["train"].examples,
        output_dir=output_dir,
        label_key="intent",
        config=config,
    )
    print(f"   Macro-F1 (test): {result['macro_f1']:.4f}")
    print(f"   Modelo guardado en: {output_dir}")

    # 4. Evaluar en test set
    print("\n4. Evaluación detallada en test set...")
    model = TFIDFBaseline.load(output_dir / "tfidf_baseline.pkl")
    test_examples = splits["test"].examples
    test_texts = [ex.text for ex in test_examples]
    test_labels = [ex.intent for ex in test_examples]

    preds = model.predict(test_texts)
    pred_labels = [p["label"] for p in preds]

    from sklearn.metrics import classification_report, confusion_matrix
    report = classification_report(test_labels, pred_labels, output_dict=True, zero_division=0)
    macro_f1 = report.get('macro avg', {}).get('f1-score', 0.0)
    micro_f1 = report.get('micro avg', {}).get('f1-score', 0.0)
    weighted_f1 = report.get('weighted avg', {}).get('f1-score', 0.0)
    print(f"   Macro-F1: {macro_f1:.4f}")
    print(f"   Micro-F1: {micro_f1:.4f}")
    print(f"   Weighted-F1: {weighted_f1:.4f}")

    # Por intención
    print("\n   F1 por intención:")
    for label in sorted(set(test_labels)):
        if label in report:
            print(f"     {label}: F1={report[label]['f1-score']:.3f}, P={report[label]['precision']:.3f}, R={report[label]['recall']:.3f}")

    # 5. Probar reglas lingüísticas
    print("\n5. Probando reglas lingüísticas...")
    test_cases = [
        "No quiero cancelar la reserva",
        "Hazlo si está aprobado",
        "¿Puedes repetirlo?",
        "Me gustaría la opción B",
        "No está mal",
    ]

    for text in test_cases:
        print(f"\n   Texto: '{text}'")
        rule_result = rule_based_analysis(text)
        print(f"     Actos: {[a.value for a in rule_result['acts']]}")
        print(f"     Polaridad: {rule_result['polarity'].value}")
        print(f"     Modalidades: {[m.value for m in rule_result['modality']]}")
        print(f"     Condiciones: {rule_result['conditions']}")
        print(f"     Negación: {rule_result['has_negation']}")
        print(f"     Pregunta: {rule_result['is_question']}")
        print(f"     Imperativo: {rule_result['is_imperative']}")
        print(f"     Cortesía: {rule_result['has_courtesy']}")
        print(f"     Evidencia: {len(rule_result['evidence'])} spans")

    # 6. Probar pipeline híbrido
    print("\n6. Probando pipeline híbrido (reglas + ML)...")
    hybrid = HybridBaseline(config)
    hybrid.fit(splits["train"].examples)

    for text in test_cases[:3]:
        result = hybrid.analyze(text)
        combined = result["combined"]
        print(f"\n   Texto: '{text}'")
        print(f"     Actos: {[a.value for a in combined['acts']]}")
        print(f"     Polaridad: {combined['polarity'].value}")
        print(f"     Modalidades: {[m.value for m in combined['modality']]}")
        print(f"     Intención ML: {combined['intent']} (conf: {combined['intent_confidence']:.3f})")

    # 7. Guardar resultados consolidados
    print("\n7. Guardando resultados...")
    results_summary = {
        "experiment": "E001_baselines",
        "model": "tfidf_logreg",
        "config": config.__dict__,
        "macro_f1_test": report.get('macro avg', {}).get('f1-score', 0.0),
        "micro_f1_test": report.get('micro avg', {}).get('f1-score', 0.0),
        "weighted_f1_test": report.get('weighted avg', {}).get('f1-score', 0.0),
        "per_class_f1": {k: v['f1-score'] for k, v in report.items() if k not in ('accuracy', 'macro avg', 'weighted avg', 'micro avg')},
        "n_train": len(splits["train"].examples),
        "n_test": len(splits["test"].examples),
        "splits_manifest": manifest,
    }

    import json
    with (output_dir / "results_summary.json").open("w") as f:
        json.dump(results_summary, f, indent=2, ensure_ascii=False)

    print(f"   Resumen guardado en: {output_dir / 'results_summary.json'}")

    # 8. Probar baseline con SVM también
    print("\n8. Entrenando baseline TF-IDF + LinearSVM para comparación...")
    config_svm = BaselineConfig(
        tfidf_word_ngram_range=(1, 2),
        tfidf_char_ngram_range=(3, 5),
        tfidf_max_features=10000,
        classifier="svm",
        calibrate=True,
    )
    output_dir_svm = Path(__file__).parent.parent / "experiments" / "E001_baselines" / "tfidf_svm"
    result_svm = train_baseline_experiment(
        examples=splits["train"].examples,
        output_dir=output_dir_svm,
        label_key="intent",
        config=config_svm,
    )
    print(f"   Macro-F1 (SVM): {result_svm['macro_f1']:.4f}")

    print("\n" + "=" * 60)
    print("EXPERIMENTO E001 COMPLETADO")
    print("=" * 60)
    print(f"LogReg Macro-F1: {report['macro avg']['f1-score']:.4f}")
    print(f"SVM Macro-F1:    {result_svm['macro_f1']:.4f}")
    print(f"Resultados en: {output_dir.parent}")


if __name__ == "__main__":
    main()