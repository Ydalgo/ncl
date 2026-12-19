# Índice Documental — NCL

## Documentos Fundacionales

| Documento | Descripción | Ubicación |
|-----------|-------------|-----------|
| Visión y Arquitectura | Documento fundacional completo | `docs/VISION.md` |
| Análisis Proyectos Existentes | 6 pilares matemáticos + referencias | `docs/ARQUITECTURA.md` |
| Roadmap | 8 fases, hitos, KPIs, riesgos | `docs/ROADMAP.md` |

## Gobernanza y Legal

| Documento | Descripción | Ubicación |
|-----------|-------------|-----------|
| Licencia Principal | Aviso dual EUPL-1.2 OR AGPL-3.0-only | `LICENSE` |
| Textos Licencias | EUPL-1.2 (es) + AGPL-3.0-only | `LICENSES/` |
| Licenciamiento Dual | Explicación detallada | `LICENSING.md` |
| Contribución | DCO, flujo, estándares | `CONTRIBUTING.md` |
| Avisos Legal | Copyright, terceros, marcas | `NOTICE` |
| Política Marca | Nombres protegidos, uso permitido | `TRADEMARK.md` |
| Seguridad | Reporte, SLA, PGP, PQC | `SIVP.md` |
| DCO | Developer Certificate of Origin v1.1 | `DCO` |
| REUSE | Declaración licencias por archivo | `REUSE.toml` |

## Estándares Universales (UNIVERSALES/)

| Documento | Área | Ubicación |
|-----------|------|-----------|
| Arquitectura | Principios, 6 pilares, flujo datos | `UNIVERSALES/arquitectura.md` |
| Seguridad | Modelo amenazas, controles, PQC | `UNIVERSALES/seguridad.md` |
| Licencias | Dual, compatibilidad, terceros | `UNIVERSALES/licencias.md` |
| Repositorio | Ramas, PRs, CI/CD, governance | `UNIVERSALES/repositorio.md` |
| Criptografía | Inventario, PQC, migración | `UNIVERSALES/criptografia.md` |
| Código | Python, lint, tipado, commits, SPDX | `UNIVERSALES/codigo.md` |
| Pruebas | Pirámide, baterías, métricas, equidad | `UNIVERSALES/pruebas.md` |
| Equidad | Dialectos, registro, género, mitigación | `UNIVERSALES/equidad.md` |
| IA | Gobernanza, model cards, AI RMF | `UNIVERSALES/ia.md` |

## Procedimientos y Verificación

| Documento | Propósito | Ubicación |
|-----------|-----------|-----------|
| Verificar Cambios | Pre-commit, CI, review, merge | `PROCEDIMIENTOS/verificar-cambios.md` |
| Baterías Verificación | 6 baterías: código, adversarial, perf, seg, docs | `VERIFICACION/baterias.md` |
| Checklist | Resumen rápido pre-commit/push/release | `CHECKLIST.md` |

## Plantillas (docs/PLANTILLAS/)

| Plantilla | Uso | Ubicación |
|-----------|-----|-----------|
| Ficha Técnica | Componentes, experimentos, decisiones | `docs/PLANTILLAS/FICHA_TECNICA.md` |
| Ficha Idea | Propuestas, análisis impacto, decisión | `docs/PLANTILLAS/FICHA_IDEA.md` |
| Ficha Roadmap | Fases, hitos, KPIs, riesgos, validación | `docs/PLANTILLAS/FICHA_ROADMAP.md` |

## Desarrollo y Operaciones

| Documento | Descripción | Ubicación |
|-----------|-------------|-----------|
| Guía Agentes IA | Principios, convenciones, flujo, patrones | `AGENTS.md` |
| Créditos | Contribuyentes, herramientas, modelos, papers | `CREDITS.md` |
| Changelog | Keep a Changelog, SemVer | `CHANGELOG.md` |
| Configuración Proyecto | Deps, ruff, mypy, pytest, coverage, reuse | `pyproject.toml` |
| Estilo Editor | EditorConfig multiplataforma | `.editorconfig` |
| Git Ignore | Exclusiones (venv, data, models, logs) | `.gitignore` |

## Código Fuente (src/ncl/)

```
src/ncl/
├── __init__.py                 # Exportaciones principales, versión, metadatos
├── core/                       # Esquemas, ontología, pipeline
│   ├── __init__.py
│   └── schema.py               # NCLInput, NCLOutput, UtteranceAnalysis, etc.
├── information_theory/         # Entropía, MI, Bottleneck, Rate-Distortion
│   ├── __init__.py
│   ├── entropy.py
│   └── bottleneck.py
├── vector_space/               # Embeddings, similitud, prototipos, PCA
│   ├── __init__.py
│   ├── embeddings.py
│   └── similarity.py
├── bayesian/                   # Calibración, incertidumbre, desambiguación
│   └── __init__.py
├── fuzzy_logic/                # Membresía, reglas, operadores
│   └── __init__.py
├── graph_theory/               # UtteranceGraph, DialogueGraph, AMR-lite
│   └── __init__.py
├── optimization/               # Distilación, cuantización, podado, NAS
│   └── __init__.py
├── linguistics/                # Reglas español, morfología, patrones
│   └── __init__.py
├── models/                     # A0-A5: baselines, contrastivo, multitarea, recurrente
│   └── __init__.py
├── evaluation/                 # Métricas, benchmarks, suites adversariales
│   └── __init__.py
└── data/                       # Cargadores, particiones sin fuga, aumento
    └── __init__.py
```

## Experimentos (experiments/)

```
experiments/
├── E001_baselines/           # A0/A1: TF-IDF, fastText, reglas
├── E002_embeddings_static/   # A2: Model2Vec, prototipos
├── E003_contrastive/         # A3: Siamese, triplet, InfoNCE
├── E004_multitask/           # A4: Encoder compartido + cabezas
└── E005_dialogue_state/      # A5/A7: GRU, estado simbólico, grafos
```

## Tests

```
tests/
├── unit/                     # Tests unitarios aislados
├── adversarial/              # Familias semánticas adversariales
└── performance/              # Benchmarks CPU, RAM, latencia
```

## CI/CD (.github/workflows/)

| Workflow | Trigger | Jobs |
|----------|---------|------|
| `ci.yml` | push/PR main | lint, typecheck, test, license, build, security, summary |
| `verify.yml` | PR/push main | Verificación rápida pre-push |
| `release.yml` | tag `v*` | Build, SBOM, changelog, GitHub Release, PyPI |

## Datos

```
data/
├── raw/                      # Datos crudos (no en git)
├── processed/                # Procesados, particiones (no en git)
└── manifests/                # Hashes, licencias, procedencia (no en git)
```

## Scripts

```
scripts/
├── ncl_cli.py                # CLI principal: analyze, version, schema
└── (futuros: train, eval, benchmark)
```

---

## Navegación Rápida por Rol

### Mantenedor / Arquitecto
1. `docs/VISION.md` → `docs/ROADMAP.md` → `docs/ARQUITECTURA.md`
2. `UNIVERSALES/arquitectura.md` → `UNIVERSALES/seguridad.md` → `UNIVERSALES/ia.md`
3. `PROCEDIMIENTOS/verificar-cambios.md` → `VERIFICACION/baterias.md`

### Desarrollador / Contribuidor
1. `CONTRIBUTING.md` → `AGENTS.md` → `UNIVERSALES/codigo.md`
2. `CHECKLIST.md` → `pyproject.toml` → `.editorconfig`
3. `src/ncl/core/schema.py` → `src/ncl/` (módulo correspondiente)

### Auditor / Seguridad
1. `SIVP.md` → `UNIVERSALES/seguridad.md` → `UNIVERSALES/criptografia.md`
2. `VERIFICACION/baterias.md` (Batería 4) → `.github/workflows/ci.yml` (job security)
3. `NOTICE` → `TRADEMARK.md` → `LICENSING.md`

### Evaluador / QA
1. `UNIVERSALES/pruebas.md` → `VERIFICACION/baterias.md`
2. `docs/ROADMAP.md` (KPIs por fase) → `experiments/`
3. `tests/adversarial/` → `tests/performance/`

---

*Índice generado automáticamente — Actualizar tras añadir/mover documentos*
*Versión 1.0 — 19-12-2026*