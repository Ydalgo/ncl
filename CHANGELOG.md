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
- 21 tests unitarios en `tests/unit/` (dataset v0.2, E001 v0.2, manifiestos SHA-256)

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