# NCL — Núcleo de Comprensión Lingüística

![License: EUPL-1.2 or AGPL-3.0](https://img.shields.io/badge/License-EUPL--1.2%20or%20AGPL--3.0-blue.svg)
![DCO 1.1](https://img.shields.io/badge/DCO-1.1-green.svg)
![Estado](https://img.shields.io/badge/Estado-En%20desarrollo-yellow.svg)
![Plataforma](https://img.shields.io/badge/Plataforma-CPU%20first-lightgrey.svg)
![Invítame a un café](https://img.shields.io/badge/Invítame%20a%20un%20café-☕-orange.svg)

**Búsqueda de una alternativa a los LLM para entender texto en español.**  
Las iniciales significan **Núcleo de Comprensión Lingüística**, con la idea de poderse utilizar en hardware modesto, sin necesidad de correr un modelo de lenguaje natural masivo.

---

## Transparencia (Vibecoding)

NCL es un proyecto de **vibecoding** construido mediante programación asistida por Inteligencia Artificial, guiado por diseño, revisión humana, pruebas unitarias automatizadas y auditorías de seguridad. El código se genera con IA, pero la arquitectura, decisiones y validación son humanas.

---

## Licencia: EUPL-1.2 OR AGPL-3.0-only

NCL se distribuye bajo un modelo de **doble licencia libre disyuntiva** sobre una **única base de código y una única comunidad**:

```text
SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only
```

- **EUPL-1.2** — European Union Public Licence v.1.2, promovida por la Comisión Europea, con lista expresa de licencias compatibles en su Apéndice.
- **AGPL-3.0-only** — GNU Affero GPL v3.0 estricta (variante `-only`, no `or-later`), copyleft fuerte para software en red.

Ambas opciones garantizan las libertades del software libre y el copyleft en SaaS/red. No hay edición comunitaria vs empresarial ni licencias privativas paralelas.

👉 Ver [LICENSING.md](LICENSING.md) para la explicación detallada.  
👉 Ver [LICENSE](LICENSE), [LICENSES/EUPL-1.2.txt](LICENSES/EUPL-1.2.txt), [LICENSES/AGPL-3.0-only.txt](LICENSES/AGPL-3.0-only.txt).  
👉 Ver [DCO](DCO) y [CONTRIBUTING.md](CONTRIBUTING.md) para contribuciones.

---

## Visión del Proyecto

La hipótesis central: muchas tareas previas a la respuesta de un agente conversacional pueden resolverse mediante una combinación de:

- Análisis lingüístico y estructural
- Representaciones semánticas compactas
- Aprendizaje contrastivo y clasificación multitarea
- Memoria y estado conversacional explícitos
- Lógica, probabilidad y reglas verificables
- Modelos pequeños y especializados, seleccionados según la tarea

**Objetivo**: investigar si este enfoque puede ofrecer comprensión conversacional útil con un coste muy inferior al de un modelo generativo generalista, en **hardware modesto (CPU-first)**.

### Lo que NCL SÍ hace (alcance)

- Comprensión de español conversacional como primera lengua objetivo
- Detección de actos de habla e intenciones (incluyendo intenciones múltiples)
- Extracción de entidades, valores, condiciones, restricciones y relaciones
- Interpretación de negación, modalidad, temporalidad, comparación, concesión, corrección
- Resolución de referencias (anáfora, déixis, elipsis)
- Seguimiento de estado conversacional y memoria de trabajo acotada
- Estimación de incertidumbre, calibración y abstención segura
- Representaciones semánticas compactas, explicables y serializables (JSON)
- Inferencia local, CPU-first, sin servicios externos

### Lo que NCL NO hace (fuera de alcance inicial)

- Generación de respuestas abiertas de calidad humana
- Conocimiento enciclopédico general
- Resolución autónoma de problemas matemáticos, científicos o de programación
- Ejecución de herramientas o acciones reales
- Sustitución de modelos especialistas
- Detección psicológica de estados internos
- Afirmar que comprende ironía, sarcasmo o implicaturas complejas sin evaluación específica

---

## Arquitectura: 6 Pilares Matemáticos

| # | Enfoque | Aplicación en NCL |
|---|---------|-------------------|
| 1 | **Teoría de la Información (Shannon)** | Medir información, eliminar redundancias, Information Bottleneck, compresión semántica (Rate-Distortion) |
| 2 | **Álgebra Lineal y Espacios Vectoriales** | Embeddings estáticos (Model2Vec), similitud coseno, prototipos, k-NN, PCA/whitening |
| 3 | **Probabilidad y Estadística Bayesiana** | Calibración (Temperature Scaling, Conformal Prediction), incertidumbre epistémica, desambiguación ("banco") |
| 4 | **Lógica Difusa (Fuzzy Logic)** | Grados de intensidad, modalidad (obligación/permiso/posibilidad), negación difusa, reglas neuro-simbólicas |
| 5 | **Teoría de Grafos** | Grafo semántico por utterance, grafo de estado conversacional, AMR-ligero, resolución de referencias |
| 6 | **Optimización Matemática** | Distilación, cuantización INT8, podado, NAS ligero, representación mínima que conserve semántica |

---

## Hoja de Ruta (Fases)

| Fase | Descripción | Entregable |
|------|-------------|------------|
| **0** | Definición y protocolo | Ontología, esquema JSON, guía anotación, benchmark CPU |
| **1** | **A0/A1**: Baselines lineales + fastText | TF-IDF + LogReg/SVM, reglas lingüísticas acotadas |
| **2** | **A2**: Embeddings estáticos | Model2Vec (potion-multilingual-128M) + cabezas lineales/MLP |
| **3** | **A3**: Aprendizaje contrastivo | Siamese/bi-encoder, negativos duros (negación, condición, modalidad) |
| **4** | **A4**: Encoder multitarea compacto | DistilBERT/MiniLM compartido + cabezas (actos, intención, entidades, polaridad, modalidad) |
| **5** | **A5/A7**: Diálogo + Grafos | GRU + estado simbólico, referencias, grafo semántico (AMR-ligero) |
| **6** | **A8/A9**: Compresión + Neuro-simbólico | Information Bottleneck, cascada condicional reglas→embeddings→encoder→grafo |
| **7** | Runtime estable | ONNX INT8, CLI/API, separación train/inference |
| **8** | Examen externo | Congelación SHA-256, evaluación ciega, publicación resultados |

---

## Inicio Rápido

```bash
# Clonar
git clone https://github.com/Ydalgo/ncl.git
cd ncl

# Entorno de desarrollo
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .[dev]

# Verificar instalación
python -m ncl --help

# Ejecutar tests
pytest --cov=ncl --cov-fail-under=80

# Lint + formato + tipado
ruff format .
ruff check .
mypy src/ncl

# Verificación de licencias
reuse lint
```

---

## Estructura del Repositorio

```text
ncl/
├── LICENSE                    # Aviso principal dual EUPL-1.2 OR AGPL-3.0-only
├── LICENSES/                  # Textos oficiales de licencias
│   ├── EUPL-1.2.txt
│   └── AGPL-3.0-only.txt
├── LICENSING.md               # Explicación detallada del modelo dual
├── DCO                        # Developer Certificate of Origin v1.1
├── CONTRIBUTING.md            # Guía de contribución + DCO obligatorio
├── NOTICE                     # Avisos de atribución y terceros
├── REUSE.toml                 # Declaración REUSE para trazabilidad de licencias
├── pyproject.toml             # Configuración de proyecto, deps, entry-points
├── .editorconfig              # Estilo de código multiplataforma
├── .gitignore
├── .github/
│   └── workflows/             # CI: tests, lint, tipo, licencias, build
├── src/
│   └── ncl/                   # Paquete principal
│       ├── core/              # Esquemas, ontología, pipeline
│       ├── information_theory/ # Entropía, MI, Bottleneck, Rate-Distortion
│       ├── vector_space/      # Embeddings, similitud, prototipos, PCA
│       ├── bayesian/          # Calibración, incertidumbre, desambiguación
│       ├── fuzzy_logic/       # Membresía, reglas difusas, operadores
│       ├── graph_theory/      # Grafos utterance/diálogo, AMR-ligero
│       ├── optimization/      # Distilación, cuantización, podado, NAS
│       ├── linguistics/       # Reglas español, morfología ligera, patrones
│       ├── models/            # A0-A5: baselines, contrastivo, multitarea, recurrente
│       ├── evaluation/        # Métricas, benchmarks, suites adversariales
│       └── data/              # Cargadores, particiones sin fuga, aumento
├── experiments/               # Experimentos numerados E001-E005...
├── tests/
│   ├── unit/                  # Tests unitarios
│   ├── adversarial/           # Familias semánticas adversariales
│   └── performance/           # Benchmarks CPU/RAM/latencia
├── data/                      # Datos (raw/processed/manifests) - no en git
└── scripts/                   # Scripts de entrenamiento, evaluación, benchmark
```

---

## Datasets de Referencia (Español)

| Dataset | Tarea | Tamaño | Licencia |
|---------|-------|--------|----------|
| MASSIVE (es) | Intent + Slots | ~20k | CC-BY-4.0 |
| MTOP (es) | Semantic Parsing | ~15k | Ver repo |
| Spanish-AnCora (UD) | Sintaxis/Morfología | ~500k tokens | CC-BY-4.0 |
| XNLI (es) | NLI / Entailment | ~7.5k | MIT |
| PAWS-X (es) | Paráfrasis | ~50k | CC-BY-4.0 |

**Norma de uso**: la presencia en Hugging Face/GitHub no implica reutilización libre. Antes de incorporar: registrar origen, versión, licencia, atribución, partición original, transformaciones y hash SHA-256.

---

## Evaluación: Qué Significa "Comprender"

No hay un único porcentaje global. Métricas por capacidad:

| Capacidad | Métricas |
|-----------|----------|
| Intención multietiqueta | Macro-F1, micro-F1, P/R por etiqueta |
| Entidades y fragmentos | Span-F1, exact match, errores por tipo |
| Pares semánticos | ROC-AUC, PR-AUC, accuracy en pares difíciles |
| Contradicción/relación | Macro-F1 por relación, matriz confusión |
| Estado conversacional | Exactitud actualización, error slots, consistencia temporal |
| Referencias | Exactitud resolución, tasa no resueltas declaradas |
| Incertidumbre | Brier, ECE, curvas riesgo-cobertura, tasa abstención |
| Eficiencia | RAM máx, tamaño disco, carga, P50/P95/P99, msg/s |
| Robustez | Métricas por dialecto, longitud, ruido, negación, paráfrasis |

**Pruebas adversariales semánticas** (familias mínimas donde cambia una dimensión):
- "Puedes hacerlo" / "No puedes hacerlo"
- "Hazlo si está aprobado" / "Hazlo aunque no esté aprobado"
- "Quiero cancelarlo" / "No quiero cancelarlo"
- "No está mal" / "Está mal"
- "Me gustaría hacerlo" / "Me gustaría que no lo hicieras"

---

## Hardware Objetivo (Tentativo)

| Componente | Mínimo | Objetivo |
|------------|--------|----------|
| CPU | 2 cores x86_64/ARM64 | 4+ cores moderno |
| RAM | 2 GB | 4-8 GB |
| Disco | 500 MB | 2 GB |
| GPU | **Ninguna** (opcional) | Integrada / Jetson |
| Latencia P99 | < 200 ms | < 50 ms |
| Throughput | > 10 utt/s | > 50 utt/s |

Modelos por fase: Fase 1-2 <20MB, Fase 3-4 50-100MB, Fase 5-6 100-200MB, Fase 7+ <100MB (ONNX INT8).

---

## Contribuir

1. Lee [CONTRIBUTING.md](CONTRIBUTING.md) — **DCO 1.1 obligatorio** (`git commit -s`)
2. Firma el DCO en cada commit
3. Ejecuta verificaciones locales antes de push
4. Abre PR contra `main` con descripción clara

---

## Créditos y Agradecimientos

Consulta [CREDITS.md](CREDITS.md) para la lista completa de:
- Contribuyentes humanos
- Herramientas y librerías (Model2Vec, SetFit, spaCy, Stanza, scikit-learn, PyTorch, ONNX Runtime, NumPy, SciPy, Universal Dependencies, MASSIVE, MTOP, XNLI, PAWS-X)
- Modelos de referencia (potion-multilingual-128M, BETO, RoBERTa-BNE, DistilBERT, MiniLM, TinyBERT)
- Papers fundacionales (Information Bottleneck, Contrastive Learning, Conformal Prediction, DCO, EUPL, AGPL)

---

## Invítame a un café

![Invítame a un café](https://img.shields.io/badge/Invítame%20a%20un%20café-☕-orange.svg)

Si NCL te resulta útil o interesante, puedes apoyar el desarrollo:

[![Ko-fi](https://img.shields.io/badge/Ko--fi-Donate-orange?logo=kofi)](https://ko-fi.com/ydalgo)
[![GitHub Sponsors](https://img.shields.io/badge/GitHub%20Sponsors-Sponsor-pink?logo=github)](https://github.com/sponsors/Ydalgo)

---

## Contacto

- **Issues**: [GitHub Issues](https://github.com/Ydalgo/ncl/issues)
- **Discussions**: [GitHub Discussions](https://github.com/Ydalgo/ncl/discussions)
- **Contacto**: [GitHub](https://github.com/Ydalgo) (para seguridad y licenciamiento)

---

*Última actualización: 19-12-2026*