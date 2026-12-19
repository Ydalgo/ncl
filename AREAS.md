# Áreas de Responsabilidad — NCL

## Definición de Áreas

Cada área tiene un **responsable principal** (owner) y **colaboradores**. El owner toma decisiones finales en su área y vela por el cumplimiento de estándares.

---

## 1. Arquitectura y Núcleo (Core)

**Owner**: Ydalgo (@Ydalgo)

**Alcance**:
- Esquemas de entrada/salida (`src/ncl/core/schema.py`)
- Pipeline principal y cascada condicional
- Ontología actos/intenciones/entidades
- Versionado de esquema y modelo
- Decisiones de arquitectura transversal

**Entregables**:
- `NCLInput`, `NCLOutput`, `UtteranceAnalysis`, `DialogueUpdate`, `Decision`
- Documento fundacional (`docs/VISION.md`)
- ADRs (Architecture Decision Records)

**Criterios de Calidad**:
- Esquema JSON estable, retrocompatible
- Separación observaciones/predicciones/inferencias
- Evidencia textual en toda inferencia

---

## 2. Teoría de la Información

**Owner**: [Por asignar] — Inicialmente Ydalgo

**Alcance**:
- Entropía, información mutua, divergencia KL
- Information Bottleneck (IB) práctico
- Rate-Distortion para evaluación semántica
- MDL para selección de modelos

**Módulo**: `src/ncl/information_theory/`

**Métricas Clave**:
- Compresión ratio vs pérdida semántica
- I(X;Z) vs I(Z;Y) trade-off

---

## 3. Espacios Vectoriales y Embeddings

**Owner**: [Por asignar] — Inicialmente Ydalgo

**Alcance**:
- Wrappers Model2Vec, fastText, SBERT
- Índice de prototipos (k-NN, few-shot)
- Similitud coseno, whitening, PCA
- Métricas de calidad: isotropía, anisotropía

**Módulo**: `src/ncl/vector_space/`

**Modelos de Referencia**:
- `potion-multilingual-128M` (256d, 101 langs)
- fastText (baseline subword)
- SBERT/SetFit (referencia contrastiva)

---

## 4. Estadística Bayesiana e Incertidumbre

**Owner**: [Por asignar]

**Alcance**:
- Calibración: Temperature Scaling, Platt, Isotonic
- Conformal Prediction (cobertura garantizada)
- MC Dropout / Deep Ensembles (incertidumbre epistémica)
- Desambiguación bayesiana ("banco" → financiero/asiento)

**Módulo**: `src/ncl/bayesian/`

**Métricas Clave**:
- Brier Score, ECE
- Curvas riesgo-cobertura
- Tasa abstención calibrada

---

## 5. Lógica Difusa

**Owner**: [Por asignar]

**Alcance**:
- Funciones membresía: intensidad, modalidad, certeza
- Reglas difusas: T-norms, T-conorms, negación difusa
- Integración neuro-simbólica: scores neuronales → grados difusos

**Módulo**: `src/ncl/fuzzy_logic/`

**Aplicaciones**:
- "bastante frío" → grado [0,1]
- Modalidad: obligación/permiso/posibilidad como grados
- Negación difusa: ¬A(x) = 1 - A(x) (o operadores avanzados)

---

## 6. Teoría de Grafos y Representación Semántica

**Owner**: [Por asignar]

**Alcance**:
- UtteranceGraph: entidades, eventos, roles, relaciones
- DialogueGraph: estado conversacional evolutivo
- AMR-lite / UD → grafo semántico
- Resolución referencias: anáfora, déixis, elipsis

**Módulo**: `src/ncl/graph_theory/`

**Estructuras**:
- Nodos: entidad, acción, condición, tiempo, referencia
- Aristas: sujeto_de, objeto_de, condición_de, refiere_a
- Atributos: polaridad, modalidad, certeza, intensidad

---

## 7. Optimización y Compresión

**Owner**: [Por asignar]

**Alcance**:
- Knowledge Distillation (teacher → student)
- Cuantización: INT8, ONNX Runtime, dinámica/estática/QAT
- Podado estructurado / low-rank factorization
- NAS ligero (búsqueda arquitectura bajo constraints)

**Módulo**: `src/ncl/optimization/`

**Métricas Clave**:
- Paridad FP32 vs INT8 (±1% Macro-F1)
- Tamaño modelo < 100MB (Fase 7)
- Latencia P99 < 50ms CPU

---

## 8. Lingüística y Reglas Español

**Owner**: [Por asignar] — Requiere expertise lingüística

**Alcance**:
- Reglas exactas: negación, clíticos, ser/estar, preguntas
- Morfología ligera (sin spaCy pesado en runtime)
- Patrones compilados: preguntas, órdenes corteses, condicionales
- Integración condicional: solo si aporta sobre embeddings/encoder

**Módulo**: `src/ncl/linguistics/`

**Recursos**:
- Universal Dependencies Spanish-AnCora (referencia)
- spaCy / Stanza (opcional, solo análisis profundo)

---

## 9. Modelos y Arquitecturas Neuronales (A0-A5)

**Owner**: [Por asignar]

**Alcance**:
- **A0**: Baselines — TF-IDF + LogReg/LinearSVM, Naive Bayes
- **A1**: fastText — subword n-grams, clasificación jerárquica
- **A2**: Embeddings estáticos — Model2Vec + cabezas lineales/MLP
- **A3**: Contrastivo — Siamese, triplet, InfoNCE, negativos duros
- **A4**: Multitarea — Encoder compartido (DistilBERT/MiniLM) + cabezas
- **A5**: Recurrente — GRU + estado simbólico, contexto diálogo

**Módulo**: `src/ncl/models/`

**Exportación**: ONNX INT8, cuantización verificada

---

## 10. Evaluación y Métricas

**Owner**: [Por asignar]

**Alcance**:
- Métricas por capacidad: Macro-F1, Span-F1, ROC-AUC, Brier, ECE
- Baterías: código, adversarial, rendimiento, seguridad, docs
- Pruebas adversariales semánticas (familias mínimas)
- Benchmarks CPU: latencia P50/P95/P99, RAM, throughput
- Calibración y abstención: Conformal Prediction

**Módulo**: `src/ncl/evaluation/`

**Métricas Obligatorias por Release**:
- Macro-F1 intención ≥ 0.90 (Fase 7)
- Accuracy adversarial negación/condición ≥ 0.98
- ECE ≤ 0.02
- Latencia P99 < 50ms CPU

---

## 11. Datos y Particiones

**Owner**: [Por asignar]

**Alcance**:
- Cargadores: MASSIVE, MTOP, AnCora, XNLI, PAWS-X, sintéticos
- Particiones sin fuga: por conversación, fuente, autor, plantilla
- Aumento: perturbaciones composicionales (no solo sinónimos)
- Manifestos: hashes SHA-256, licencias, procedencia, versión

**Módulo**: `src/ncl/data/`

**Principio Crítico**: **No fuga entre particiones** — Agrupar antes de dividir.

---

## 12. CI/CD, Seguridad y Cadena de Suministro

**Owner**: Ydalgo (@Ydalgo)

**Alcance**:
- Workflows: `ci.yml`, `verify.yml`, `release.yml`
- Actions pinedas por SHA completo
- `pip-audit` + `cyclonedx-py` (SBOM SPDX)
- `reuse lint` + `ruff` + `mypy --strict`
- Permisos mínimos: `contents: read` por defecto

**Archivos**:
- `.github/workflows/ci.yml`
- `.github/workflows/verify.yml`
- `.github/workflows/release.yml`
- `REUSE.toml`, `pyproject.toml`

---

## 13. Documentación y Gobernanza

**Owner**: Ydalgo (@Ydalgo)

**Alcance**:
- Documentos UNIVERSALES/ (9 áreas)
- PROCEDIMIENTOS/, VERIFICACION/, PLANTILLAS/
- CHECKLIST, INDICE, AREAS, GLOSARIO, ROADMAP
- AGENTS.md, CREDITS.md, CHANGELOG.md
- LICENSING, TRADEMARK, SIVP, CONTRIBUTING

**Estándares**:
- Keep a Changelog + SemVer
- REUSE 3.0 compliance
- DCO 1.1 obligatorio

---

## 14. Equidad, Ética y Accesibilidad

**Owner**: [Por asignar] — Requiere perspectiva multidisciplinar

**Alcance**:
- Evaluación desagregada por dialecto, registro, longitud, género
- Mitigación sesgos: datos aumentados, reglas, umbrales
- Transparencia limitaciones: `equidad.md`, `ia.md`
- Accesibilidad: CLI usable, output JSON estructurado

**Métricas**:
- Equidad ≥ 0.9 (diferencia relativa < 10% entre subgrupos)
- Documentación de cobertura dialectal actual

---

## 15. Infraestructura y Developer Experience

**Owner**: Ydalgo (@Ydalgo)

**Alcance**:
- `pyproject.toml`: deps, ruff, mypy, pytest, coverage, build
- `.editorconfig`, `.gitignore`, `REUSE.toml`
- `scripts/ncl_cli.py`: analyze, version, schema
- `Makefile` / `justfile` (futuro): comandos comunes
- Dev container / GitHub Codespaces (futuro)

---

## Matriz de Responsabilidades (RACI)

| Área | Owner | Colaboradores | Revisor |
|------|-------|---------------|---------|
| 1. Core/Arquitectura | Ydalgo | — | — |
| 2. Info Theory | TBD | Ydalgo | Ydalgo |
| 3. Vector Space | TBD | Ydalgo | Ydalgo |
| 4. Bayesian | TBD | — | Ydalgo |
| 5. Fuzzy Logic | TBD | — | Ydalgo |
| 6. Graph Theory | TBD | — | Ydalgo |
| 7. Optimization | TBD | — | Ydalgo |
| 8. Linguistics | TBD (lingüista) | Ydalgo | Ydalgo |
| 9. Models (A0-A5) | TBD | Ydalgo | Ydalgo |
| 10. Evaluation | TBD | Ydalgo | Ydalgo |
| 11. Data | TBD | Ydalgo | Ydalgo |
| 12. CI/CD/Security | Ydalgo | — | — |
| 13. Docs/Governance | Ydalgo | — | — |
| 14. Equity/Ethics | TBD | Ydalgo | Ydalgo |
| 15. Infra/DX | Ydalgo | — | — |

---

## Proceso de Asignación de Owner

1. **Auto-nominación** en GitHub Discussions o Issue
2. **Aprobación** por maintainer principal (Ydalgo)
3. **Compromiso**: Mínimo 1 PR/mes en el área, revisión de PRs ajenos
4. **Revisión trimestral**: Rotación o confirmación voluntaria

---

## Contacto

- **Coordinación general**: Ydalgo (@Ydalgo) — GitHub Discussions
- **Seguridad**: GitHub Security Advisories
- **Licencias**: Ver `LICENSING.md`

---

*Versión 1.0 — 19-12-2026*
*Actualizar tras cada asignación/cambio de owner*