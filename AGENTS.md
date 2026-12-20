# Guía para Agentes de IA — NCL

Este documento orienta a agentes de IA (Claude, GPT, Copilot, Cursor, etc.)
que trabajen en este repositorio.

---

## Principios Fundamentales

1. **Leer primero**: Antes de editar, lee los archivos relevantes y comprende el contexto.
2. **Pequeños cambios**: Un commit = una unidad lógica de cambio.
3. **Tests primero**: Si añades funcionalidad, añade tests.
4. **DCO obligatorio**: Todo commit debe llevar `Signed-off-by` (`git commit -s`).
5. **Licencia dual**: Todo código nuevo va bajo `EUPL-1.2 OR AGPL-3.0-only`.
6. **Cabeceras SPDX**: Todos los archivos `.py` deben iniciar con:
   ```python
   # SPDX-FileCopyrightText: 2026 Tu Nombre <tu@email.com>
   # SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only
   ```

---

## Estructura del Proyecto (Mental Map)

```
src/ncl/
├── core/              # Esquemas, ontología, pipeline principal
├── information_theory/ # Entropía, MI, Bottleneck, Rate-Distortion
├── vector_space/      # Embeddings, similitud, prototipos, PCA
├── bayesian/          # Calibración, incertidumbre, desambiguación
├── fuzzy_logic/       # Membresía, reglas difusas, operadores
├── graph_theory/      # Grafos utterance/diálogo, AMR-ligero
├── optimization/      # Distilación, cuantización, podado, NAS
├── linguistics/       # Reglas español, morfología, patrones
├── models/            # A0-A5: baselines, contrastivo, multitarea, recurrente
├── evaluation/        # Métricas, benchmarks, suites adversariales
└── data/              # Cargadores, particiones sin fuga, aumento
```

---

## Convenciones de Código

### Python
- **Versión**: 3.11+
- **Formato**: `ruff format` (line-length=100, double quotes)
- **Lint**: `ruff check` (E, F, I, W, C4, UP, B, SIM, T20, ARG, PTH, ERA, PL, TRY)
- **Tipado**: `mypy --strict` obligatorio en código nuevo
- **Imports**: `isort` via ruff (std lib → third party → local)

### Commits
```bash
git commit -s -m "tipo(ámbito): descripción breve"

# Tipos: feat, fix, docs, refactor, test, chore, perf
# Ejemplos:
git commit -s -m "feat(vector_space): añadir whitening para isotropía"
git commit -s -m "fix(bayesian): corregir temperature scaling en logits negativos"
git commit -s -m "docs(readme): actualizar badges y sección hardware"
```

### Tests
- Ubicación: `tests/unit/`, `tests/adversarial/`, `tests/performance/`
- Naming: `test_<modulo>_<funcionalidad>.py`
- Cobertura objetivo: ≥80% en código nuevo
- Marcadores: `@pytest.mark.unit`, `.adversarial`, `.performance`, `.slow`

---

## Flujo de Trabajo Recomendado

### 1. Entender la Tarea
```bash
# Leer docs relevantes
cat docs/ARQUITECTURA.md
cat docs/MATEMATICAS_Y_FUNDAMENTOS.md
# Explorar código existente
find src/ncl -name "*.py" | head -20
```

### 2. Crear Rama
```bash
git checkout -b feat/descripcion-corta
# o fix/, docs/, refactor/, test/, chore/
```

### 3. Desarrollar + Test
```bash
# Código + tests
# Verificar localmente:
ruff format .
ruff check .
mypy src/ncl
pytest --cov=ncl --cov-fail-under=80
reuse lint
```

### 4. Commit + Push
```bash
git add -A
git commit -s -m "tipo(scope): descripción"
git push origin feat/descripcion-corta
```

### 5. Pull Request
- Base: `main`
- Descripción clara: qué, por qué, cómo testear
- CI debe pasar (lint, typecheck, tests, license, build)

---

## Áreas de Especialización (6 Pilares)

| Módulo | Qué Implementa | Archivos Clave |
|--------|----------------|----------------|
| `information_theory` | Entropía, MI, IB, Rate-Distortion | `entropy.py`, `bottleneck.py`, `compression.py` |
| `vector_space` | Model2Vec, fastText, prototipos, PCA | `embeddings.py`, `similarity.py`, `projection.py` |
| `bayesian` | Calibración, MC Dropout, Conformal | `calibration.py`, `uncertainty.py`, `disambiguation.py` |
| `fuzzy_logic` | Membresía, reglas, T-norms | `membership.py`, `rules.py`, `operators.py` |
| `graph_theory` | UtteranceGraph, DialogueGraph, AMR-lite | `utterance_graph.py`, `dialogue_graph.py`, `amr_lite.py` |
| `optimization` | Distilación, INT8, podado, NAS | `distillation.py`, `quantization.py`, `pruning.py` |

---

## Patrones Comunes en NCL

### Pipeline Condicional (core/pipeline.py)
```python
# No ejecutar todo siempre: cascada por confianza
if rules.resolve(utterance, threshold=0.95):
    return rules.result
if embeddings.classify(utterance, threshold=0.85):
    return embeddings.result
return neural_encoder.full_analysis(utterance)
```

### Esquema de Salida (core/schema.py)
```python
# Siempre usar NCLOutput, NCLInput, UtteranceAnalysis, etc.
# Serializar con .to_json()
output = NCLOutput(utterance=analysis, ...)
print(output.to_json())
```

### Métricas por Fenómeno (evaluation/metrics.py)
```python
# No solo accuracy global: macro-F1 por etiqueta, por fenómeno
evaluate_by_phenomenon(predictions, references, phenomena=["negation", "condition", "modality"])
```

---

## Qué NO Hacer

- ❌ Commit sin `Signed-off-by`
- ❌ Archivos `.py` sin cabeceras SPDX
- ❌ Hardcodear rutas absolutas
- ❌ Añadir dependencias sin justificar en PR
- ❌ **Subir datasets a Git (REGLA ESTRICTA, sin excepciones):** prohibido versionar `data/raw/`, `data/processed/**/*.jsonl`, `all.jsonl`, `train/val/test/transfer/blind` o corpus de terceros. En Git solo van las **plantillas y scripts reproducibles** para regenerar esos JSONL (`scripts/`), manifiestos SHA-256 (`data/manifests/`) y resúmenes agregados sin textos (`manifest.json`, `audit_report.json`, `*_summary.json`). Verificado automáticamente por `tests/unit/test_no_datasets_in_git.py`.
- ❌ **Saltarse el protocolo de medición congelado (`NCL-EVAL-1.1`):** toda medición oficial debe pasar por `ncl.evaluation` / `scripts/run_measurements.py` y registrarse en `experiments/HISTORIAL_MEDICIONES.jsonl`. Prohibido modificar parámetros de `ProtocolConfig` sin nueva versión y ADR (ver `docs/DECISIONES/ADR-002-protocolo-medicion-v1-1.md`).
- ❌ **Hibridar una capa sin medirla sola primero (efecto retroactivo):** toda capa/pieza/gate nuevo debe evaluarse primero de forma aislada como base puro en `NCL-EVAL-1.1` y SQLite (`datos/resultados_hibridos.db`) antes de pasar al generador combinatorio.
- ❌ **Reevaluar solo el último modelo o híbrido (REGLA ESTRICTA):** cada vez que se reevalúe (nueva versión de dataset, revisión humana *gold*, cambio de pesos o nuevo perfil), la reevaluación debe ejecutarse sobre **todos los tipos de modelos, capas e híbridos acumulados durante la investigación**, no únicamente sobre la última variante, para preservar comparabilidad histórica completa.
- ❌ Subir modelos grandes a git (`models/`, `*.bin`, `*.pt`, `*.onnx`, etc. en .gitignore)
- ❌ Desactivar `mypy --strict` o `ruff` sin razón documentada
- ❌ Mezclar licencias incompatibles (ver `REUSE.toml`)
- ❌ Asumir GPU disponible (CPU-first siempre)

---

## Recursos de Referencia Rápida

| Archivo | Qué Contiene |
|---------|--------------|
| `NUCLEO_COMPRENSION_LINGUISTICA.md` | Documento fundacional completo |
| `ANALISIS_PROYECTOS_EXISTENTES.md` | Análisis de proyectos relacionados |
| `LICENSING.md` | Explicación licencia dual |
| `CONTRIBUTING.md` | Guía contribución + DCO |
| `pyproject.toml` | Deps, config ruff/mypy/pytest/coverage |
| `REUSE.toml` | Declaración licencias por archivo |
| `.github/workflows/` | CI: lint, typecheck, tests, license, build |

---

## Contacto

Para dudas sobre arquitectura o proceso: **[GitHub](https://github.com/Ydalgo)**
Para issues técnicos: [GitHub Issues](https://github.com/Ydalgo/ncl/issues)
Para discusiones de diseño: [GitHub Discussions](https://github.com/Ydalgo/ncl/discussions)

---

*Los agentes de IA pueden proponer código, hipótesis y análisis, pero ninguna afirmación experimental se acepta sin ejecución verificable y revisión de datos.*