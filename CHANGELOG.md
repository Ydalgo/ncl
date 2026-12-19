# Changelog

Todas las versiones notables de este proyecto se documentan en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.es/1.0.0/)
y este proyecto adhiere a [Semantic Versioning](https://semver.org/lang/es/).

---

## [0.1.0-dev] - 2026-12-19

### Añadido
- Documento fundacional `NUCLEO_COMPRENSION_LINGUISTICA.md` (v0.1)
- Análisis de proyectos existentes alineados con 6 pilares matemáticos
- Esquema de salida versionado (`NCLOutput`, `NCLInput`) con serialización JSON
- Módulo Teoría de la Información: entropía, información mutua, KL, Information Bottleneck, Rate-Distortion
- Módulo Espacios Vectoriales: wrappers Model2Vec/fastText, índice de prototipos, similitud coseno, PCA, whitening, isotropía
- Estructura de repositorio completa siguiendo arquitectura NCL (A0-A9)
- Licenciamiento dual EUPL-1.2 OR AGPL-3.0-only con REUSE compliance
- DCO 1.1, CONTRIBUTING.md, NOTICE, LICENSING.md
- CI/CD: lint (ruff), type-check (mypy), tests (pytest + coverage), license-check (reuse), build, security (pip-audit)
- GitHub workflows: CI, Verify (pre-push), Release
- Muestra parcial verificada de Wikipedia ES (multistream lote 1: 2 archivos, 323,4 MB, 70.084 entradas de índice) + manifiesto `wikipedia_es`
- Dataset semántico propio v0.2 (`data/processed/semantic_v0.2/`): 560 ejemplos, 185 familias adversariales, 14 clases `intent_group`, 5 particiones sin fuga y manifiesto SHA-256
- Scripts `build_semantic_v02.py`, `eval_semantic_v02.py` y evaluación E001 v0.2 en `experiments/E001_baselines_v02/` (test macro-F1 0.6574 con TF-IDF + LinearSVM; reglas de negación F1 0.967)
- E001 v0.2: TF-IDF + LogReg/SVM + reglas sobre dataset v0.2 (`experiments/E001_baselines_v02/README.md`) con calibración y abstención selectiva
- Protocolo de medición congelado **`NCL-EVAL-1.1`** (`ADR-001` y `ADR-002`): historial append-only en `experiments/HISTORIAL_MEDICIONES.jsonl` + `.md` con IC 95% bootstrap, `MCC`, `balanced_accuracy`, matriz de confusión, `ECE`, `Brier`, `AURC`, coste de entrenamiento (`train_wall_ms`, `train_cpu_ms`, `heap_peak`, RSS opcional), carga en frío y throughput por lotes
- Esquema semántico tipado v0.2 (`SemanticAction`, `SemanticCondition`, `UncertaintyStatus`, `DialogueItemStatus`) e interfaces `Protocol` intercambiables (`src/ncl/core/interfaces.py`)
- Analizador de alcance de negación (`src/ncl/linguistics/negation.py`), pragmática de ambigüedad modal sin signos y corrección retrospectiva (`src/ncl/linguistics/pragmatics.py`) y extractor de 26 rasgos lingüísticos estructurados (`src/ncl/linguistics/features.py`)
- Lector streaming de Universal Dependencies CoNLL-U (`src/ncl/linguistics/ud_conllu.py`) con extracción de ámbitos sintácticos de negación y marcos `SemanticAction` (mapeando `obl:arg`, `obl:agent` y `obl` con `a`/`para` en `AnCora UD`: 329 destinatarios, 1.211 acciones en 62 ms)
- Gestor simbólico de estado conversacional multiturno (`src/ncl/dialogue/state.py`) + benchmark reproducible `E004` (4/4, P50 0.0111 ms)
- Ablación `A0+` (`TF-IDF + rasgos lingüísticos`, Hipótesis H1) y calibración *Temperature Scaling* en `val`: `tfidf_logreg_ling_plus_temp` alcanza en `test` **Accuracy 0.8072 / Macro-F1 0.7247 / MCC 0.7899 / ECE 0.0572 / AURC 0.0715** (y en `transfer` **Accuracy 0.8776 / Macro-F1 0.7319 / ECE 0.0903**)
- Auditor automático de datasets `P005` (`scripts/audit_dataset.py`) con Cohen's kappa y minador streaming de frases reales de **Tatoeba ES** (`scripts/mine_tatoeba_es.py`, 1.517 frases en local, solo resumen SHA-256 en Git)
- Guarda automática CI (`tests/unit/test_no_datasets_in_git.py`) y regla estricta en `AGENTS.md` prohibiendo subir datasets/`.jsonl`/`blind` a Git
- Suite ampliada a **90 tests automatizados** (`tests/unit/` y `tests/adversarial/`, 0 warnings)

### Cambiado
- Inventario de datasets v2.2, roadmap Fase 0 (0.2–0.7), fichas legales y catálogos actualizados con Wikipedia lote 1, dataset v0.2 y E001 v0.2
- `scripts/generate_manifests.py`: 8 recursos registrados, `PENDING` vacío
- `scripts/build_semantic_dataset.py`: campo `intent_group` añadido al esquema legacy v0.1

### Deprecado
- N/A

### Eliminado
- N/A

### Correcciones
- v0.1 del dataset semántico: fuga por familia (12 de 28 familias divididas entre particiones por split por hash del texto); corregida en v0.2 agrupando familias completas y verificando colisiones exactas, normalizadas y de familia
- `scripts/eval_semantic_v02.py`: métricas macro/micro/weighted calculadas con sklearn `f1_score`/`accuracy_score` (evita `KeyError` de `classification_report(output_dict=True)` cuando no hay predicciones de una clase)

### Seguridad
- N/A

---

## Plantilla para futuras versiones

## [X.Y.Z] - YYYY-MM-DD

### Añadido
- Nueva funcionalidad

### Cambiado
- Cambio en funcionalidad existente

### Deprecado
- Funcionalidad que será eliminada

### Eliminado
- Funcionalidad eliminada

### Correcciones
- Corrección de bug

### Seguridad
- Mejora de seguridad