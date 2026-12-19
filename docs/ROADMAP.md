# Roadmap — NCL

## Visión General

| Fase | Periodo Estimado | Objetivo Principal | Hito Verificable |
|------|------------------|-------------------|------------------|
| **0** | Dic 2026 | Definición y protocolo | Ontología, esquema JSON, guía anotación, benchmark CPU |
| **1** | Ene 2027 | Baselines lineales (A0/A1) | TF-IDF + LogReg/SVM + reglas > baseline |
| **2** | Feb 2027 | Embeddings estáticos (A2) | Model2Vec + cabezas lineales/MLP |
| **3** | Mar-Abr 2027 | Aprendizaje contrastivo (A3) | Siamese/bi-encoder, negativos duros |
| **4** | May-Jun 2027 | Encoder multitarea (A4) | DistilBERT/MiniLM compartido + cabezas |
| **5** | Jul-Ago 2027 | Diálogo + Grafos (A5/A7) | GRU + estado simbólico, referencias, AMR-lite |
| **6** | Sep-Oct 2027 | Compresión + Neuro-simbólico (A8/A9) | IB/VQ-VAE, cascada condicional |
| **7** | Nov 2027 | Runtime estable | ONNX INT8, CLI/API, separación train/inference |
| **8** | Dic 2027 | Examen externo | Congelación SHA-256, evaluación ciega, publicación |

---

## Fase 0: Definición y Protocolo (Dic 2026 - Mar 2027) ✅ EN PROGRESO

### Entregables Completados
- [x] Documento fundacional `NUCLEO_COMPRENSION_LINGUISTICA.md` v0.1
- [x] Esquema de salida versionado (`NCLOutput`, `NCLInput`)
- [x] Ontología inicial actos/intenciones/entidades
- [x] Guía de anotación (borrador)
- [x] Política de licencias y procedencia (dual EUPL-1.2 OR AGPL-3.0-only)
- [x] Hardware de referencia y protocolo benchmark CPU
- [x] Repositorio GitHub con CI/CD, licencias, DCO, REUSE
- [x] Experimento E001: Baselines A0/A1 + reglas lingüísticas
- [x] Dataset semántico propio v0.1 (48 ejemplos) → v0.2 (560 ejemplos, 185 familias, 14 `intent_group`)
- [x] Inventario de datasets v2.2 (`docs/INVENTARIO_DATASETS.md`) + catálogo `dataset/SOURCES.md`
- [x] 12 fichas legales en `docs/FICHAS_LEGALES/` (6 originales + 6 recursos nuevos)
- [x] Textos de licencias de terceros en `LICENSES/` (CC BY 3.0/4.0, CC BY-SA 3.0/4.0, CC BY-NC-4.0, CC BY-NC-SA-4.0, CC BY 2.0 FR)
- [x] Descarga de 8 recursos abiertos en `data/raw/` (Wikipedia: muestra multistream lote 1) + manifiestos SHA-256 en `data/manifests/` (`INDEX.json`, 8 recursos / 27 archivos)
- [x] E001 v0.2: TF-IDF + LogReg/SVM + reglas sobre dataset v0.2 (`experiments/E001_baselines_v02/README.md`) con métricas de calibración (ECE, Brier, cobertura selectiva)
- [x] Protocolo congelado `NCL-EVAL-1.1` (`ADR-002`) + historial append-only (`experiments/HISTORIAL_MEDICIONES.jsonl`) con coste de entrenamiento, carga, MCC, AURC y bootstrap IC 95%
- [x] Ablación `A0+` (H1) + *Temperature Scaling* en `val`: `test` Accuracy **0.8072**, Macro-F1 **0.7247**, MCC **0.7899**, ECE **0.0572**
- [x] `E002` (alcance de negación + auditoría real en Tatoeba ES), `E003` (CoNLL-U `AnCora UD` con `obl:arg`/`obl:agent`: 329 destinatarios en 62 ms) y `E004` (estado conversacional multiturno 4/4, P50 0.011 ms)
- [x] Blindaje anti-datasets en Git (`AGENTS.md`, `.gitignore`, `test_no_datasets_in_git.py`; historial purgado de `.jsonl` y `blind`)
- [x] 90 tests automatizados (`tests/unit/` y `tests/adversarial/`, 0 warnings)

### Hitos Fase 0 (Dataset Strategy)

#### 0.1 Inventario y fichas de procedencia (Ene 2027) — ✅ Completado
- [x] Fichas legales de los 10 recursos prioritarios curados (8 abiertos + ESLORA + CORMA)
- [x] Fichas adicionales para CORPES XXI, EvalEs, Wikipedia ES y Spanish NLP Corpus
- [x] Clasificación corregida de licencias (CORMA precaución, ESLORA solo investigación, CORPES propietario RAE)

#### 0.2 Descarga y hashing de recursos abiertos (Ene 2027) — ✅ 8/8
- [x] Spanish WordNet MCR 3.0 (CC BY 3.0) — espejo NLTK `wn-mcr-transform`; verificar licencia del empaque con UPC
- [x] AnCora UD Spanish (CC BY 4.0) — 17.662 oraciones / 580.808 tokens
- [x] Spanish GSD UD (CC BY-SA 4.0) — 16.013 oraciones / 440.184 tokens
- [x] Spanish PUD UD (CC BY-SA 3.0) — 1.000 oraciones / 23.750 tokens
- [x] Tatoeba ES (CC BY 2.0 FR) — 444.524 frases + enlaces spa-eng; audio excluido
- [x] TDX Thesis Spanish Corpus (CC BY 4.0) — 248,7M tokens / 8,16M oraciones (1,59 GB)
- [x] Spanish NLP Corpus (CC BY 4.0) — `sentences.txt` (498,6 MB / 6.075.660 líneas)
- [x] Wikipedia ES dump (CC BY-SA 4.0 + GFDL) — muestra multistream lote 1 (`p1p159400`: 322,8 MB XML + 0,62 MB índice, 70.084 entradas); dump completo multi-GB no descargado

#### 0.3 Contactos y permisos (Ene 2027) — ⏳ Pendiente
- [ ] CORMA → autores vía Zenodo (licencia "Other (Open)" por confirmar)
- [ ] ESLORA → formulario https://eslora.usc.es/download (investigación, CC BY-NC 4.0)
- [ ] CORPES XXI → RAE (formulario web / teléfono público; sin emails inventados)
- [ ] CORLEC → UAM (revisar licencia)

#### 0.4 Manifiestos SHA-256 y verificación (Ene 2027) — ✅ Completado
- [x] `scripts/generate_manifests.py` genera `data/manifests/<clave>.manifest.json` + `INDEX.json`
- [x] Manifiestos versionados en git (corpus raw permanece en `data/raw/`, ignorado)
- [x] Verificación reproducible: `python scripts/generate_manifests.py --check`
- [x] Checksums MD5 del proveedor (Zenodo) contrastados en los manifiestos

#### 0.5 Dataset semántico v0.1 → v0.2 → expansión (Feb 2027) — 🟡 v0.2
- [x] Esquema de anotación semántica (intención, condición, polaridad, negación, referencias, ambigüedad)
- [x] v0.1: 48 ejemplos, 28 familias adversariales (detectada fuga por familia: 12 familias divididas entre splits; corregida en v0.2)
- [x] v0.2: **560 ejemplos**, **185 familias**, 14 clases `intent_group`; splits train=325 / val=58 / test=83 / transfer=49 / blind=45; familias completas en una sola partición
- [ ] Extraer patrones base de CORMA/ESLORA/CORLEC (con permiso) y recursos CC BY (Tatoeba, TDX, Wikipedia)
- [x] Construir ≥500 ejemplos semilla + familias adversariales (negación, condición, modalidad, sujeto, tiempo) — v0.2 generado por plantillas curadas; fuentes externas pendientes
- [ ] Anotación humana: mínimo 2 anotadores, resolver desacuerdos, registrar acuerdo (v0.2 es rule-labeled)
- [ ] Expansión controlada: paráfrasis composicionales (no solo sinónimos) con recursos CC BY
- [ ] Meta: **2.000-5.000 ejemplos anotados** para Fase 1 (actual: 560 sin anotación humana)

#### 0.6 Particiones sin fuga + métricas base (Feb 2027) — 🟡 v0.2
- [x] Particiones train/val/test/transfer/blind sin fuga en v0.1 (agrupación insuficiente por hash de texto)
- [x] v0.2: familias completas en una partición; verificación automática 0 colisiones exactas/normalizadas/de familia
- [x] Manifiestos JSON con hashes SHA-256 por partición del dataset v0.2 (`data/processed/semantic_v0.2/manifest.json`; verificar con `scripts/build_semantic_v02.py --verify`)
- [x] Métricas base por fenómeno en v0.2: negación, condición (si/aunque/indirecta), modalidad, referencias, ambigüedad, litotes (`experiments/E001_baselines_v02/README.md`)
- [x] Benchmark CPU en v0.2: latencia P50/P95/P99 y throughput (P99 ~9,4–10 ms; modelo ~793 KB)
- [ ] Métricas de elipsis (no anotada específicamente en v0.2) y ampliación a recursos externos

#### 0.7 Benchmark baselines E001 en dataset expandido (Mar 2027) — 🟡 v0.2
- [x] Re-ejecutar E001 (TF-IDF + LogReg/SVM + reglas) sobre v0.2 (`scripts/eval_semantic_v02.py`)
- [x] Registrar métricas por partición y fenómeno: test macro-F1 0.6574 / accuracy 0.7590 (SVM); 0.6230 / 0.6627 (LogReg); transfer 0.6432 / blind 0.5693 (SVM); reglas negación F1 0.967, pregunta F1 0.833
- [ ] Híbrido E001, comparación formal v0.1→v0.2 y decisiones de arquitectura para Fase 1 (v0.1 tenía etiquetas únicas no vistas; macro-F1 0.0)

### Criterios de Salida Fase 0
> - Inventario legal completo para los 10 recursos prioritarios curados
> - Recursos abiertos descargados, hasheados (SHA-256) y verificables mediante manifiestos
> - Dataset semántico ≥ 2.000 ejemplos con anotaciones completas (v0.2: 560 rule-labeled; anotación humana pendiente)
> - Particiones verificadas sin fuga + manifiestos SHA-256
> - Métricas base por fenómeno establecidas
> - Baselines E001 reproducibles en nuevo dataset

---

## Fase 1: Baselines Reproducibles (Ene 2027)

### Arquitectura (A0/A1)
- TF-IDF (palabras + caracteres n-grams)
- Regresión Logística + Linear SVM
- fastText (si instalable reproducible)
- Reglas lingüísticas acotadas (negación, clíticos, preguntas)

### Evaluación
- Macro-F1 por acto/intención/entidad
- Latencia P99, RAM, throughput en CPU
- Comparativa: reglas vs. ML vs. híbrido

### Criterio de Éxito
> Baseline estable > 0.70 Macro-F1 en intención, > 0.80 en actos, < 50ms P99

---

## Fase 2: Embeddings Estáticos + Prototipos (Feb 2027)

### Arquitectura (A2)
- Model2Vec `potion-multilingual-128M` (256d, 101 idiomas)
- Clasificación lineal / MLP pequeña sobre embeddings
- Índice de prototipos (k-NN, few-shot)
- Whitening + PCA para isotropía

### Evaluación
- Comparar: embeddings estáticos vs. TF-IDF vs. reglas
- Análisis de varianza explicada, isotropía
- Few-shot: 5/10/20 ejemplos por clase

### Criterio de Éxito
> Embeddings estáticos superan baseline Fase 1 en ≥ 5 puntos Macro-F1 en intención

---

## Fase 3: Aprendizaje Contrastivo (Mar-Abr 2027)

### Arquitectura (A3)
- Bi-encoder (Siamese) + contrastive loss
- **Negativos duros obligatorios**:
  - Pares negación: "Puedes" / "No puedes"
  - Pares condición: "Si X" / "Aunque no X"
  - Pares modalidad: "Debes" / "Puedes" / "Quieres"
  - Pares sujeto: "Yo quiero" / "Tú quieres"
- InfoNCE / Multiple Negatives Ranking Loss
- SetFit / Sentence Transformers como referencia

### Evaluación
- ROC-AUC / PR-AUC en pares semánticos
- Accuracy en familias adversariales (ver `VERIFICACION/baterias.md`)
- Generalización a paráfrasis no vistas (PAWS-X es)

### Criterio de Éxito
> Accuracy ≥ 95% en pares adversariales negación/condición/modalidad

---

## Fase 4: Encoder Multitarea Compacto (May-Jun 2027)

### Arquitectura (A4)
- Encoder compartido: DistilBERT / MiniLM / TinyBERT (cuantizado INT8)
- Cabezas especializadas:
  - Clasificación multietiqueta actos comunicativos
  - Clasificación jerárquica intención
  - NER / Span detection (entidades, fragmentos)
  - Polaridad + Modalidad (multilabel)
  - Detección condiciones
  - Relación entre frases (contradicción, corrección)
- Pérdidas ponderadas + calibración (Temperature Scaling)
- Abstención por umbral de confianza

### Evaluación
- Macro-F1 por cabeza y fenómeno
- Calibración: Brier, ECE, Conformal Prediction
- Latencia P99, RAM, tamaño modelo

### Criterio de Éxito
> Multitarea ≥ contraste solo-intención + calibración fiable (ECE < 0.05)

---

## Fase 5: Comprensión de Diálogos (Jul-Ago 2027)

### Arquitectura (A5 + A7)
- Turn encoder + GRU/BiGRU ligero para contexto
- Estado conversacional **simbólico explícito**:
  - Preguntas pendientes
  - Compromisos, preferencias
  - Referencias resueltas/pendientes
  - Tema activo, cambios de tema
- Referencias: anáfora, déixis, elipsis, catáfora
- Grafo semántico por utterance (AMR-lite / UD + reglas)
- Grafo de diálogo (estado evolutivo)

### Evaluación
- Exactitud actualización estado (slots, compromisos)
- Resolución de referencias (coref, elipsis)
- Consistencia temporal en diálogos >10 turnos
- Cambios de tema detectados correctamente

### Criterio de Éxito
> Estado conversacional ≥ 90% exactitud en MultiWOZ-es / SGD-es adaptado

---

## Fase 6: Compresión + Integración Neuro-Simbólica (Sep-Oct 2027)

### Arquitectura (A8 + A9)
- **A8**: Information Bottleneck / VQ-VAE / Distilación agresiva
  - Evaluar por conservación semántica (no reconstrucción)
  - Rate-Distortion: bits vs. pérdida intención/polaridad/entidades
- **A9**: Cascada condicional
  1. Reglas exactas (negación, clíticos, preguntas) → umbral 0.95
  2. Embeddings + prototipos → umbral 0.85
  3. Encoder neuronal multitarea → resto
  4. Grafo semántico + estado simbólico
  5. Decisión calibrada + abstención

### Evaluación
- Ablación por componente (quitar cada etapa → medir degradación)
- Latencia total P99 < 50ms (CPU)
- Modelo final < 100MB (ONNX INT8)

### Criterio de Éxito
> Cascada completa supera encoder neuronal solo en robustez + abstención

---

## Fase 7: Runtime Estable (Nov 2027)

### Entregables
- Exportación ONNX INT8 verificada (paridad FP32 ±1% Macro-F1)
- Cuantización: dynamic → static → QAT si necesario
- CLI estable: `ncl analyze "texto" --history '[...]' --json`
- API HTTP opcional (FastAPI, `/analyze`, `/health`)
- Separación completa: `src/ncl/` (lib) vs `experiments/` (train)
- Tests de regresión semántica automatizados
- Documentación: mkdocs + mkdocstrings en GitHub Pages

### Criterio de Éxito
> `pip install ncl` → `ncl analyze "¿Hora?"` funciona en < 100ms CPU

---

## Fase 8: Examen Externo (Dic 2027)

### Proceso
1. **Congelación**: Código, datos, pesos, config, tokenizer, umbrales → SHA-256
2. **Auditoría**: Particiones, licencias, hashes, procedencia
3. **Evaluación ciega**: Test set externo nunca visto (por tercero o proceso automatizado)
4. **Informe**: Métricas por capacidad, errores por fenómeno, límites, casos de abstención
5. **Publicación**: Resultados positivos y negativos, dataset de test, reproducibilidad

### Criterio de Éxito
> Relación calidad/recursos superior a referencias disponibles para tareas delimitadas

---

## Dependencias Críticas

| Dependencia | Riesgo | Mitigación |
|-------------|--------|------------|
| Model2Vec / potion-multilingual | Repo archivado / sin updates | Vendorizar, fork interno |
| fastText | Repo archivado | Solo baseline, no crítico |
| Datasets (MASSIVE, MTOP) | Licencia / versión | Registrar hash, versión, licencia en manifiesto |
| ONNX Runtime | Compatibilidad ops | Test matrix versiones, fallback PyTorch |
| Anotación datos propios | Coste / tiempo | Sintéticos composicionales + crowdsourcing gradual |

---

## Métricas de Seguimiento (KPIs)

| KPI | Meta Fase 4 | Meta Fase 7 |
|-----|-------------|-------------|
| Macro-F1 Intención | ≥ 0.85 | ≥ 0.90 |
| Macro-F1 Entidades (Span) | ≥ 0.80 | ≥ 0.88 |
| Accuracy Pares Adversariales | ≥ 0.95 | ≥ 0.98 |
| ECE (Calibración) | ≤ 0.05 | ≤ 0.02 |
| Tasa Abstención (correcta) | ≥ 15% | ≥ 20% |
| Latencia P99 (CPU) | < 100ms | < 50ms |
| RAM caliente | < 500MB | < 300MB |
| Tamaño modelo | < 150MB | < 100MB |

---

*Versión 1.0 — 19-12-2026*
*Actualizar tras cada hito de fase completada*