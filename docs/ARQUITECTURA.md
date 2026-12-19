# Análisis de Proyectos Existentes Alineados con los 6 Enfoques Matemáticos

> **Objetivo**: Identificar proyectos, papers y librerías que implementen o inspiren cada uno de los 6 pilares matemáticos para comprensión de lenguaje español en hardware modesto.

---

## 1. TEORÍA DE LA INFORMACIÓN (Shannon)

### Proyectos / Papers Relevantes

| Proyecto / Paper | Enfoque | Relevancia para NCL |
|------------------|---------|---------------------|
| **Information Bottleneck (Tishby et al., 1999/2015)** | Compresión de información preservando relevancia para tarea | Fundamento teórico para A8 (cuello de botella semántico) |
| **Minimum Description Length (MDL) / Rissanen** | Selección de modelos por compresión | Evaluar representaciones compactas |
| **Rate-Distortion Theory** | Trade-off compresión vs fidelidad semántica | Métrica para A8 |
| **Deep InfoMax / CPC (Contrastive Predictive Coding)** | Maximizar información mutua local/global | Inspiración para A3 (contrastivo) |
| **VIB (Variational Information Bottleneck)** | IB diferenciable para deep learning | Implementable en encoder compacto |

### Implementaciones Prácticas

```python
# Concepto: Medir información mutua entre utterance y intención
# I(U;Y) = H(Y) - H(Y|U)
# Objetivo: Maximizar I(Z;Y) minimizando I(Z;U) donde Z = representación comprimida
```

**Librerías**: `dit` (discrete information theory), `minepy` (MINE), implementaciones propias con PyTorch.

---

## 2. ÁLGEBRA LINEAL Y ESPACIOS VECTORIALES

### Proyectos / Papers Relevantes

| Proyecto | Descripción | Hardware Mínimo |
|----------|-------------|-----------------|
| **Model2Vec (MinishLab)** | Embeddings estáticos destilados (128M, 256-d, 101 idiomas) | CPU, ~50MB RAM |
| **fastText (Facebook)** | Subword n-grams, clasificación eficiente | CPU, muy ligero |
| **Sentence Transformers (SBERT)** | Bi-encoders, multiple loss functions | CPU con cuantización |
| **SetFit (HuggingFace)** | Contrastivo + clasificación, few-shot | CPU, <100MB |
| **TinyBERT / DistilBERT / MiniLM / ALBERT** | Encoders compactos preentrenados | CPU, 15-60MB |
| **ONNX Runtime + Quantización INT8** | Inferencia portable optimizada | Cualquier CPU |

### Para Español Específico

| Recurso | Tipo | Licencia |
|---------|------|----------|
| `potion-multilingual-128M` (Model2Vec) | Embeddings estáticos multilingües | Apache 2.0 |
| `hiiamsid/sentence_similarity_spanish_es` | SBERT fine-tuned español | Apache 2.0 |
| `BETO` / `RoBERTa-base-bne` | BERT español (BNE) | Varias |
| `spanish-billion-words-corpus` | Corpus para entrenar embeddings | CC BY |

---

## 3. PROBABILIDAD Y ESTADÍSTICA BAYESIANA

### Proyectos / Papers Relevantes

| Enfoque | Aplicación en NCL | Implementación |
|---------|-------------------|----------------|
| **Bayesian Neural Networks (BNN)** | Incertidumbre epistémica en predicciones | `pyro`, `torchbnn`, `tfp` |
| **Monte Carlo Dropout (Gal & Ghahramani)** | Aproximación bayesiana barata | Dropout en inferencia + múltiples forward passes |
| **Deep Ensembles (Lakshminarayanan et al.)** | Calibración robusta | Entrenar N modelos pequeños |
| **Conformal Prediction (Vovk et al.)** | Intervalos de predicción con cobertura garantizada | `mapie`, `nonconformist` |
| **Calibración: Temperature Scaling, Platt, Isotonic** | Probabilidades confiables para abstención | `scikit-learn`, `netcal` |
| **Bayesian Optimization (Hyperopt, Optuna)** | Búsqueda de hiperparámetros eficiente | `optuna` |

### Para Resolución de Ambigüedad ("Banco")

```python
# Modelo bayesiano simple para desambiguación
P(sentido | contexto) ∝ P(contexto | sentido) * P(sentido)

# Contexto = palabras vecinas, historial diálogo, metadata
# Puede combinarse con embeddings: P(sentido | embedding_contexto)
```

---

## 4. LÓGICA DIFUSA (Fuzzy Logic)

### Proyectos / Papers Relevantes

| Proyecto / Librería | Uso en NCL |
|---------------------|------------|
| **scikit-fuzzy (skfuzzy)** | Funciones de membresía para intensidad, certeza, modalidad |
| **PyFL (Python Fuzzy Logic)** | Reglas difusas para interpretación de grados |
| **Fuzzy Logic Toolbox (MATLAB)** | Referencia académica |
| **Interval Type-2 Fuzzy Systems** | Incertidumbre de segundo orden |

### Aplicaciones Concretas en NCL

```python
# Grados de membresía para "bastante frío"
frío = fuzzy.trapmf(temp, [0, 5, 10, 15])
bastante_frío = fuzzy.trimf(frío, [0.3, 0.6, 0.9])

# Modalidad: "puede", "debe", "quiere" como grados
obligación = fuzzy.gaussmf(fuerza_verbo, center=0.9, sigma=0.1)
posibilidad = fuzzy.gaussmf(fuerza_verbo, center=0.4, sigma=0.15)

# Negación difusa: ¬A(x) = 1 - A(x)  (o operadores más sofisticados)
```

**Integración neuro-simbólica**: Red neuronal produce scores → lógica difusa combina con reglas → salida calibrada.

---

## 5. TEORÍA DE GRAFOS

### Proyectos / Papers Relevantes

| Proyecto / Enfoque | Descripción | Relevancia |
|--------------------|-------------|------------|
| **Knowledge Graphs (KG) + LLM** | Entidades, relaciones, razonamiento | A7: representación estructurada |
| **AMR (Abstract Meaning Representation)** | Grafo semántico dirigido raíz | Estándar para semántica composicional |
| **UD (Universal Dependencies)** | Árboles de dependencias sintácticas | A6: análisis lingüístico |
| **Dialogue Graphs / Conversation Graphs** | Estado diálogo como grafo evolutivo | A5: memoria conversacional |
| **RDF/OWL + SPARQL** | Razones semánticas formales | Lógica + grafos |
| **NetworkX / PyG (PyTorch Geometric)** | Manipulación y GNNs ligeros | Implementación |

### Estructura para NCL

```python
# Grafo de intervención
UtteranceGraph:
  nodes: [Entidad, Acción, Condición, Tiempo, Referencia]
  edges: [sujeto_de, objeto_de, condicion_de, tiempo_de, refiere_a]
  attributes: {polaridad, modalidad, certeza, intensidad}

# Grafo de diálogo (estado conversacional)
DialogueGraph:
  nodes: [Tema, Compromiso, Preferencia, Pregunta_Pendiente, Acción_Pendiente]
  edges: [sigue_a, contradice, aclara, cumple, modifica]
  temporal: timestamp, turno
```

**Proyectos de referencia**:
- `AMR-parsers` (transition-based, seq2seq)
- `Stanza` / `spaCy` para UD → conversión a grafo semántico
- `Dialogue State Tracking` baselines (MultiWOZ, SGD)

---

## 6. OPTIMIZACIÓN MATEMÁTICA

### Enfoques para Representación Mínima

| Técnica | Qué Optimiza | Aplicación NCL |
|---------|--------------|----------------|
| **Autoencoders / VAE / β-VAE** | Compresión con reconstrucción | A8: cuello de botella semántico |
| **VQ-VAE / Vector Quantization** | Códigos discretos compactos | Representación discreta interpretable |
| **PCA / UMAP / t-SNE** | Reducción dimensional lineal/no-lineal | Análisis de embeddings |
| **Sparse Coding / Dictionary Learning** | Representación dispersa | Interpretabilidad |
| **Knowledge Distillation** | Modelo pequeño ≈ modelo grande | A4: encoder compacto |
| **Pruning / Quantization / Low-rank factorization** | Compresión post-entrenamiento | Runtime CPU |
| **Neural Architecture Search (NAS)** | Arquitectura óptima bajo constraints | Diseño de encoder |

### Métricas de Optimización (Rate-Distortion)

```
R(D) = min I(X;Z)  s.t.  E[d(X, Z)] ≤ D

Donde:
- X = utterance + contexto
- Z = representación comprimida
- d = pérdida semántica (intención, polaridad, entidades, referencias)
- D = distorsión máxima tolerable
```

---

## MAPEO: 6 ENFOQUES → ARQUITECTURAS NCL (A0-A9)

| Enfoque Matemático | Arquitecturas NCL Principales | Secundarias |
|--------------------|-------------------------------|-------------|
| 1. Teoría Información | **A8** (cuello botella), A3 (contrastivo = max MI) | A0 (MDL baseline) |
| 2. Álgebra Lineal | **A2** (embeddings estáticos), A3, A4 | A1 (fastText subword) |
| 3. Bayesiana | **A4** (calibración), A9 (incertidumbre) | A0 (Naive Bayes), A5 (filtros bayesianos) |
| 4. Lógica Difusa | **A9** (neuro-simbólico), A7 (modalidad/grado) | A6 (parsers con pesos) |
| 5. Teoría Grafos | **A7** (representación estructurada), A5 (grafo diálogo) | A6 (UD → grafo) |
| 6. Optimización | **A8** (compresión), A4 (distilación), A2 (Model2Vec) | A9 (cascada condicional) |

---

## PROYECTOS DE REFERENCIA INTEGRAL (Neuro-Simbólicos Completos)

| Proyecto | Estado | Qué Estudiar |
|----------|--------|--------------|
| **Rasa (DIET + NLU pipeline)** | Mantenimiento | Arquitectura multitarea, shared encoder, reglas + ML |
| **Snips NLU (ahora offline)** | Archivado | Pipeline ligero, intent+slots, CPU-only, arquitectura modular |
| **MindMeld (Cisco)** | Archivado | DST, knowledge base, resolver, pipeline configurable |
| **ConvLab-2/3** | Activo | Benchmark end-to-end, múltiples políticas, simuladores |
| **ParlAI (Meta)** | Activo | Tasks, datasets, evaluation, dialogue systems |
| **DeepPavlov** | Activo | Pipeline configurable, BERT + reglas, DST |
| **LangGraph / LangChain (graph-based)** | Activo | Estado conversacional como grafo, herramientas |
| **NeMo (NVIDIA)** | Activo | ASR + NLU + TTS, herramientas de compresión |

---

## DATASETS ESPAÑOL PARA ENTRENAMIENTO / EVALUACIÓN

| Dataset | Tarea | Tamaño | Licencia |
|---------|-------|--------|----------|
| **MASSIVE (es)** | Intent + Slots | ~20k/es | CC BY 4.0 |
| **MTOP (es)** | Semantic Parsing | ~15k/es | Varias |
| **Spanish-AnCora (UD)** | Sintaxis/Morfología | ~500k tokens | CC BY 4.0 |
| **XNLI (es)** | NLI / Entailment | ~7.5k/es | MIT |
| **PAWS-X (es)** | Paráfrasis | ~50k/es | CC BY 4.0 |
| **SQuAD-es / MLQA** | QA | Variables | Varias |
| **Corpus conversacionales propios** | **CRÍTICO** | Crear | Propia |

> **Inventario completo con trazabilidad jurídica**: ver `docs/INVENTARIO_DATASETS.md`
> Incluye 5 niveles: (1) Fundamentos RAE/ASALE, (2) Conversación real (CORMA, ESLORA, CORLEC, esCorpiusDialog), (3) Estructura conversacional, (4) Bases semánticas (WordNet, AnCora, FreeLing, EvalEs), (5) Dataset semántico propio.

---

## ESTRATEGIA DE DATOS (Niveles 1-5)

### Nivel 1 — Fundamentos Léxicos/Gramaticales
- **CORPES XXI** (RAE): significado en contexto, variación geográfica
- **DLE/DPD** (RAE): base léxica, desambiguación, validación gramatical
- **Corpus ASALE v0.3**: 16M+ formas, perspectiva panhispánica

### Nivel 2 — Conversación Real (Prioridad Máxima)
| Recurso | Licencia | Clave |
|---------|----------|-------|
| **CORMA** (Madrid) | Revisar | 106 conversaciones espontáneas, 57h, 469K palabras |
| **ESLORA** (USC) | **CC BY-NC 4.0** | 84h, anotación pragmática + actos de habla → **solo investigación** |
| **CORLEC** (UAM) | Revisar | Registros formales/informales, ámbitos especializados |
| **esCorpiusDialog v1.3** | **CC BY 4.0 (parcial)** | Estructuras turnos/relaciones; textos terceros **no** cubiertos |

> ⚠️ **ESLORA CC BY-NC**: Solo investigación. Separar pipeline para versión comercial.

### Nivel 3 — Estructura Conversacional
- esCorpiusDialog (estructura turnos/referencias)
- MASSIVE/MTOP (benchmark NLU estándar)
- MultiWOZ/SGD (diálogos multi-turno, mayormente EN)

### Nivel 4 — Bases Semánticas y Evaluación
- **Spanish WordNet (MCR 3.0)**: CC BY 3.0 ✅ comercial
- **AnCora / Spanish GSD (UD)**: CC BY 4.0 ✅
- **FreeLing**: GPL/LGPL (auxiliar)
- **EvalEs**: Evaluación similitud/implicación, benchmark independiente

### Nivel 5 — Dataset Semántico Propio (CRÍTICO)
> **Meta**: 2,000-5,000 ejemplos anotados con esquema completo:
> - Intención primaria/secundaria, condición, polaridad, negación, referencias, ambigüedad
> - Pares adversariales obligatorios (familias mínimas: negación, condición, modalidad, sujeto, tiempo)
> - Particiones train/val/test/transfer/blind **sin fuga** (agrupar por familia/plantilla/fuente)
> - Manifiestos SHA-256, anotación humana 2+ anotadores

---

## RECURSOS PRIORITARIOS INICIALES (6)

| Orden | Fuente | Nivel | Justificación |
|-------|--------|-------|---------------|
| 1 | **CORMA** | 2 | Conversación espontánea real, coloquialismos, interrupciones |
| 2 | **ESLORA** | 2 | Pragmática, actos de habla, intención vs estructura (CC BY-NC) |
| 3 | **CORPES XXI** | 1 | Significado en contexto, variación geográfica, uso real |
| 4 | **Spanish WordNet (MCR 3.0)** | 4 | Relaciones semánticas, sinonimia, jerarquías (CC BY 3.0) |
| 5 | **AnCora (UD)** | 4 | Sintaxis, dependencias, NER (CC BY 4.0) |
| 6 | **EvalEs** | 4 | Evaluación similitud/implicación, benchmark independiente |

---

## NOTA DE LICENCIA CRÍTICA

| Recurso | Licencia | Implicación NCL |
|---------|----------|-----------------|
| **ESLORA** | CC BY-NC 4.0 | **Solo investigación**. Modelo comercial → separar pipeline |
| **esCorpiusDialog v1.3** | CC BY 4.0 (parcial) | Solo metadatos/estructura; textos terceros no cubiertos |
| **CORMA / CORLEC / CORPES** | Por revisar | Contactar proveedores antes de entrenar |
| **Spanish WordNet** | CC BY 3.0 | ✅ Uso comercial permitido |
| **AnCora / UD** | CC BY 4.0 | ✅ Uso comercial permitido |
| **MASSIVE / MTOP** | CC BY 4.0 / Varias | ✅ Benchmark estándar |

> **Regla**: No incorporar dataset hasta ficha completa (versión, licencia, restricciones, campos, duplicados, hash SHA-256).

## HOJA DE RUTA DE INVESTIGACIÓN PRIORIZADA

### Inmediato (Semanas 1-4): Baselines + Fundamentos
1. **A0**: TF-IDF + LogReg/LinearSVM + reglas lingüísticas → baseline reproducibles
2. **A2**: Model2Vec (potion-multilingual-128M) + cabezas lineales/MLP → embeddings estáticos
3. **Definir**: Esquema semántico JSON, ontología actos/intenciones, métricas por fenómeno

### Corto plazo (Meses 1-3): Representación + Contraste
4. **A3**: Aprendizaje contrastivo con **negativos duros** (negación, condición, modalidad)
   - SetFit / Sentence Transformers como referencia
   - Mining de negativos difíciles en español
5. **A6**: spaCy/Stanza solo cuando aporte → análisis morfosintáctico condicional

### Medio plazo (Meses 3-6): Multitarea + Diálogo
6. **A4**: Encoder compacto multitarea (DistilBERT/MiniLM destilado + cabezas)
   - Pérdidas ponderadas, calibración, abstención
7. **A5**: GRU/estado recurrente + memoria simbólica explícita
   - Referencias, correferencias, estado diálogo
8. **A7**: Conversión a grafo semántico (AMR-ligero / UD + reglas)

### Exploratorio (Meses 6+): Compresión + Integración
9. **A8**: Information Bottleneck / VQ-VAE / Distilación agresiva
   - Evaluar por conservación semántica, no reconstrucción
10. **A9**: Cascada neuro-simbólica condicional
    - Reglas exactas → embeddings → encoder neuronal → grafo → decisión

---

## HARDWARE OBJETIVO: ESPECIFICACIONES TENTATIVAS

| Componente | Especificación Mínima | Especificación Objetivo |
|------------|----------------------|-------------------------|
| **CPU** | 2 cores x86_64 / ARM64 | 4+ cores moderno |
| **RAM** | 2 GB (modelo + OS) | 4-8 GB |
| **Disco** | 500 MB (pesos + código) | 2 GB |
| **GPU** | **Ninguna** (opcional) | Integrada / Jetson |
| **Latencia P99** | < 200 ms / utterance | < 50 ms |
| **Throughput** | > 10 utt/s | > 50 utt/s |

**Modelos objetivo por fase**:
- Fase 1-2: < 20 MB (TF-IDF, Model2Vec, fastText)
- Fase 3-4: 50-100 MB (DistilBERT/MiniLM cuantizado INT8)
- Fase 5-6: 100-200 MB (encoder + GRU + cabezas)
- Fase 7+: < 100 MB (ONNX INT8 + poda)

---

## PRÓXIMOS PASOS ACCIONABLES

1. **Crear repositorio NCL** con estructura del documento fundacional
2. **Implementar A0** (baselines) con `scikit-learn` + `spaCy` reglas simples
3. **Descargar y probar Model2Vec** (`potion-multilingual-128M`) en CPU
4. **Diseñar dataset de desarrollo** con fenómenos críticos (negación, condición, modalidad, referencias)
5. **Definir esquema JSON de salida** versionado y validador (Pydantic/JSON Schema)
6. **Configurar evaluación**: particiones sin fugas, métricas por fenómeno, benchmark CPU

---

## RECURSOS CLAVE PARA ESTUDIAR (Papers + Código)

### Teoría
- Tishby & Zaslavsky, "Deep Learning and the Information Bottleneck Principle" (2015)
- Gal & Ghahramani, "Dropout as a Bayesian Approximation" (2016)
- Vovk et al., "Algorithmic Learning in a Random World" (Conformal Prediction)
- Banarescu et al., "Abstract Meaning Representation" (AMR)

### Implementaciones
- Model2Vec: https://github.com/MinishLab/model2vec
- SetFit: https://github.com/huggingface/setfit
- Sentence Transformers Losses: https://www.sbert.net/docs/sentence_transformer/loss_overview.html
- Rasa DIET: https://github.com/RasaHQ/rasa
- ONNX Runtime Quantization: https://onnxruntime.ai/docs/how-to/quantization.html

---

*Documento vivo — actualizar conforme avance la investigación experimental.*