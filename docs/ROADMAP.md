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

## Fase 0: Definición y Protocolo (Dic 2026 - Ene 2027) ✅ EN PROGRESO

### Entregables Completados
- [x] Documento fundacional `NUCLEO_COMPRENSION_LINGUISTICA.md` v0.1
- [x] Esquema de salida versionado (`NCLOutput`, `NCLInput`)
- [x] Ontología inicial actos/intenciones/entidades
- [x] Guía de anotación (borrador)
- [x] Política de licencias y procedencia (dual EUPL-1.2 OR AGPL-3.0-only)
- [x] Hardware de referencia y protocolo benchmark CPU
- [x] Repositorio GitHub con CI/CD, licencias, DCO, REUSE
- [x] Experimento E001: Baselines A0/A1 + reglas lingüísticas

### Entregables Pendientes (Fase 0 - Dataset Strategy)

#### 0.1 Inventario y Trazabilidad Jurídica (Ene 2027)
- [ ] Completar fichas de procedencia para 6 recursos prioritarios (ver `docs/INVENTARIO_DATASETS.md`)
  - CORMA, ESLORA, CORPES XXI, Spanish WordNet, AnCora, EvalEs
- [ ] Solicitar permisos / revisar licencias: CORMA, ESLORA (CC BY-NC), CORLEC, CORPES XXI
- [ ] Descargar, hashear (SHA-256) y almacenar recursos permitidos en `data/raw/`
- [ ] Registrar manifiestos en `data/manifests/` con versión, licencia, hash, campos

#### 0.2 Dataset Semántico Propio v0.1 (Feb 2027)
- [ ] Definir esquema de anotación semántica (intención, condición, polaridad, negación, referencias, ambigüedad)
- [ ] Extraer patrones base de CORMA/ESLORA/CORLEC (con permiso)
- [ ] Construir 500+ ejemplos semilla + familias adversariales (pares mínimos: negación, condición, modalidad, sujeto, tiempo)
- [ ] Anotación humana: mínimo 2 anotadores, resolver desacuerdos, registrar acuerdo
- [ ] Expansión controlada: paráfrasis composicionales (no solo sinónimos)
- [ ] Meta: **2,000-5,000 ejemplos anotados** para Fase 1

#### 0.3 Particiones Sin Fuga + Métricas Base (Feb 2027)
- [ ] Particiones train/val/test/transfer/blind **sin fuga** (agrupar por familia/plantilla/fuente)
- [ ] Verificación automática: 0 colisiones exactas, 0 solapamiento semántico
- [ ] Manifiestos JSON con hashes SHA-256 por partición
- [ ] Métricas base por fenómeno: negación, condición, modalidad, referencias, elipsis, ambigüedad
- [ ] Benchmark CPU: latencia P50/P99, RAM, throughput en hardware objetivo

### Criterios de Salida Fase 0
> - Inventario legal completo para 6 recursos prioritarios
> - Dataset semántico v0.1 ≥ 2,000 ejemplos con anotaciones completas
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