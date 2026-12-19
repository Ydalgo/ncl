# Ficha Legal: EvalEs (The Spanish Evaluation Benchmark)

## Identificación del Recurso

| Campo | Valor |
|-------|-------|
| **Nombre** | EvalEs - The Spanish Evaluation Benchmark |
| **Institución** | PlanTL-SANIDAD / Barcelona Supercomputing Center (BSC) / Universidad de Barcelona / UPV / UCM |
| **URL Oficial** | https://github.com/PlanTL-SANIDAD/EvalEs |
| **Contacto** | plantl-sanidad@bsc.es / evales@bsc.es |
| **Versión consultada** | 1.0 (fecha acceso: 2026-12-19) |
| **Fecha ficha** | 2026-12-19 |

---

## Descripción del Benchmark

| Aspecto | Detalle |
|---------|---------|
| **Tipo** | Suite de evaluación para modelos de lenguaje español |
| **Tareas incluidas** | Similitud semántica (STS), Reconocimiento de implicación textual (NLI), Clasificación de texto, QA, Resumen, Traducción |
| **Idioma** | Español (peninsular, algunas variedades) |
| **Formato** | JSON/JSONL, CSV, TXT |
| **Métricas oficiales** | Pearson/Spearman (STS), Accuracy/F1 (NLI/Clasificación), BLEU/ROUGE (Generación) |
| **Divisiones** | Train / Dev / Test (algunas tareas solo Test) |

### Tareas Principales

| Tarea | Dataset | Tamaño | Métrica |
|-------|---------|--------|---------|
| **STS (Similitud Semántica)** | STS-es, SICK-es, PAWS-X-es | ~10k pares | Pearson, Spearman |
| **NLI (Implicación Textual)** | XNLI-es, SNLI-es, MTEB-es | ~15k premisas-hipótesis | Accuracy, F1 |
| **Clasificación** | MLDoc-es, CatalanNews, SpanishReviews | ~50k docs | Accuracy, Macro-F1 |
| **QA** | SQuAD-es, MLQA-es, XQuAD-es | ~20k QA | F1, EM |
| **Resumen** | MLSUM-es, XLSum-es | ~10k pares | ROUGE |
| **Traducción** | WMT-es, Flores-es | ~1M pares | BLEU, chrF |

---

## Licencia y Condiciones de Uso

| Campo | Estado |
|-------|--------|
| **Licencia declarada** | **Variable por subtarea** - Revisar cada dataset componente |
| **Repositorio GitHub** | https://github.com/PlanTL-SANIDAD/EvalEs |
| **Licencia repo** | Ver LICENSE en repo (probablemente MIT/Apache-2.0 para código, variable para datos) |
| **Permite investigación** | ✅ SÍ (benchmark público) |
| **Permite evaluación modelos** | ✅ SÍ (propósito principal) |
| **Permite redistribución resultados** | ✅ SÍ (métricas, no datos) |
| **Permite uso comercial** | ❓ **Variable** - Depende de cada dataset componente |

---

## Análisis por Componente (Crítico)

| Componente | Licencia Probable | Uso Comercial | Nota |
|------------|-------------------|---------------|------|
| **STS-es / SICK-es** | CC BY / CC BY-SA | ✅/⚠️ | Verificar cada uno |
| **XNLI-es** | MIT (código) / Variable (datos) | ⚠️ | Datos XNLI original: MIT |
| **PAWS-X-es** | CC BY 4.0 | ✅ | Google Research |
| **SQuAD-es / MLQA-es** | CC BY 4.0 / MIT | ✅ | Stanford/Facebook |
| **MLSUM-es / XLSum** | CC BY / CC BY-NC | ⚠️ | XLSum tiene NC |
| **WMT / Flores** | Varias | ⚠️ | Verificar cada corpus |

---

## Análisis de Licencia para NCL

| Aspecto | Resultado |
|---------|-----------|
| **Código de evaluación (scripts)** | ✅ Probablemente MIT/Apache - Compatible |
| **Datos de benchmark (STS, NLI, QA)** | ⚠️ **Variable** - Verificar cada dataset |
| **Uso para evaluación interna** | ✅ Permitido (propósito del benchmark) |
| **Publicación de métricas** | ✅ Permitido (resultados agregados) |
| **Redistribución datos raw** | ❌ **Generalmente NO** - Cada dataset tiene su licencia |
| **Uso comercial modelos evaluados** | ✅ Irrelevante (evalúa, no entrena) |

---

## Estrategia de Uso para NCL

| Uso | Permitido | Condición |
|-----|-----------|-----------|
| **Ejecutar evaluación oficial** | ✅ SÍ | Usar scripts oficiales, reportar métricas |
| **Comparar modelos NCL vs SOTA** | ✅ SÍ | Propósito del benchmark |
| **Incluir métricas en papers/reports** | ✅ SÍ | Citar EvalEs y datasets origen |
| **Redistribuir datasets EvalEs** | ❌ NO | Descargar de fuentes originales |
| **Modificar datasets para entrenamiento** | ❌ NO | Solo para evaluación |

---

## Acciones Requeridas para NCL

| Acción | Responsable | Plazo | Estado |
|--------|-------------|-------|--------|
| Auditar licencias de cada subtarea usada | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Documentar licencias por subtarea en esta ficha | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Configurar pipeline de evaluación automática | Ydalgo | Feb 2027 | ⬜ Pendiente |
| Integrar en `src/ncl/evaluation/` | Ydalgo | Feb 2027 | ⬜ Pendiente |
| Ejecutar benchmark base (Fase 1) | Ydalgo | Mar 2027 | ⬜ Pendiente |

---

## Subtareas Prioritarias para NCL (Fase 1-2)

| Subtarea | Relevancia NCL | Licencia Verificada |
|----------|----------------|---------------------|
| **STS-es (Similitud Semántica)** | **ALTA** - Validar embeddings, contrastive learning | ⬜ Pendiente |
| **XNLI-es (NLI/Implicación)** | **ALTA** - Validar contradicción, entailment, neutral | ⬜ Pendiente |
| **PAWS-X-es (Paráfrasis)** | **ALTA** - Validar detección paráfrasis adversariales | ⬜ Pendiente |
| **SQuAD-es (QA)** | MEDIA - Validar extracción entidades | ⬜ Pendiente |
| **Clasificación texto** | MEDIA - Validar clasificación intención | ⬜ Pendiente |

---

## Integración en Pipeline NCL

| Componente NCL | Uso EvalEs |
|----------------|------------|
| `src/ncl/evaluation/metrics.py` | Métricas oficiales (Pearson, Spearman, Accuracy, F1, BLEU, ROUGE) |
| `src/ncl/evaluation/benchmarks.py` | Runners oficiales EvalEs |
| `src/ncl/evaluation/test_suites.py` | Suites adversariales basadas en EvalEs |
| `scripts/evaluate.py` | Script unificado de evaluación |

---

## Descarga y Configuración

```bash
# Clonar repo oficial
git clone https://github.com/PlanTL-SANIDAD/EvalEs.git
cd EvalEs

# Instalar dependencias (ver requirements.txt)
pip install -r requirements.txt

# Descargar datasets (scripts oficiales)
python download_data.py --tasks sts xnli pawsx squad

# Ejecutar evaluación baseline
python evaluate.py --model mi_modelo --tasks sts xnli pawsx
```

---

## Referencias

- Repositorio oficial: https://github.com/PlanTL-SANIDAD/EvalEs
- Paper: "EvalEs: A Comprehensive Evaluation Benchmark for Spanish Language Models"
- Contacto: plantl-sanidad@bsc.es
- BSC (Barcelona Supercomputing Center): https://www.bsc.es/

---

## Verificación de Integridad

```bash
# Tras descarga datasets oficiales
sha256sum data/sts/* data/xnli/* data/pawsx/* > EvalEs_datasets.sha256
# Registrar en data/manifests/EvalEs.manifest.json
```

---

*Última actualización: 19-12-2026*
*Estado legal: ⚠️ **AMARILLO** - Variable por subtarea, auditar cada dataset componente*
*Uso en NCL: **Solo evaluación** (no entrenamiento con sus datos)*
*Prioridad: **Alta** - Benchmark estándar oro para validación modelos español*