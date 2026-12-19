# Inventario de Datasets y Recursos Lingüísticos — NCL

> **Principio**: No se incorpora ningún dataset al entrenamiento hasta disponer de ficha de procedencia completa (versión, licencia, restricciones, campos, duplicados, hash SHA-256).

> **Estado**: v2.2 — 2026-12-19. Datos descargados en `data/raw/` (8 recursos; Wikipedia: muestra lote 1), manifiestos SHA-256 versionados en `data/manifests/` (ver `data/manifests/INDEX.json`), catálogo legible en `dataset/SOURCES.md` y dataset semántico v0.2 en `data/processed/semantic_v0.2/`.

---

## Clasificación de Licencias para Dataset Privado Académico (NCL)

> **Contexto**: NCL es un dataset privado para investigación académica/experimental. No se redistribuyen los corpus originales. El modelo NCL se licencia bajo EUPL-1.2 OR AGPL-3.0-only.

| Licencia | Prioridad | Uso en Dataset Privado | Comentario |
|----------|-----------|------------------------|------------|
| **CC0 1.0** | Máxima | ✅ Sin restricciones | Dominio público efectivo |
| **CC BY 4.0 / 3.0 / 2.0** | Muy alta | ✅ Con atribución | Compatible EUPL/AGPL |
| **CC BY-SA 4.0 / 3.0** | Alta | ✅ Con atribución + ShareAlike | Compatible con EUPL 1.2 (SA 3.0 en apéndice); SA 4.0 requiere verificación |
| **CC BY-NC 4.0 / 3.0** | Media | ⚠️ Solo investigación no comercial | Separar pipeline si hay versión comercial |
| **CC BY-NC-SA 4.0 / 3.0** | Media | ⚠️ Solo investigación + ShareAlike | Separar pipeline |
| **CC BY-ND 4.0 / 3.0** | Baja | ⚠️ Sin derivados | No permite transformaciones |
| **CC BY-NC-ND 4.0 / 3.0** | Muy baja | ⚠️ Sin derivados + no comercial | Solo lectura/referencia |
| **Propietaria / Sin licencia clara** | Mínima | ❌ Requiere permiso expreso | Caso a caso |

> **Principio NCL**: Dataset privado para investigación → licencias NC/ND aceptables **si** no hay redistribución de corpus originales ni modelo comercial que los incluya. Mantener pipelines separados (investigación vs comercial).

---

## Corrección de Clasificación de Recursos Originales

| Recurso | Clasificación Anterior | **Clasificación Corregida** | Comentario |
|---------|------------------------|----------------------------|------------|
| **CORMA** | Abierto | ⚠️ **Precaución** | Descargable (Zenodo), pero licencia "Other (Open)" por confirmar; contactar autores |
| **ESLORA** | CC BY-NC 4.0 | ⚠️ **CC BY-NC 4.0 confirmado** | Solo investigación; pipeline separado para versión comercial |
| **CORPES XXI** | Propietario RAE | 🔴 **Propietario RAE** | Acceso restringido; solo consulta web; negociar licencia |
| **Spanish WordNet (MCR 3.0)** | CC BY 3.0 | ✅ **CC BY 3.0 confirmado** | Uso comercial OK (compatibilidad EUPL/AGPL) |
| **AnCora UD Spanish** | CC BY 4.0 | ✅ **CC BY 4.0 confirmado** | Anotación UD = CC BY 4.0; textos base pueden tener copyright terceros |
| **EvalEs** | Variable | 🟡 **Benchmark** | Solo evaluación; auditar cada subtarea |

---

## Nivel 1 — Fundamentos Léxicos y Gramaticales (Autoridad RAE/ASALE)

| Recurso | Tipo | Licencia | Uso en NCL | Estado | Hash/Versión |
|---------|------|----------|------------|--------|--------------|
| **CORPES XXI** | Corpus panhispánico contemporáneo | Propietaria RAE/ASALE | Consulta lexicográfica, validación | 🔴 Requiere permiso RAE | 2024 (465M+ formas) |
| **DLE (Diccionario RAE)** | Definiciones, categorías, acepciones | Propietaria RAE | Validación léxica, desambiguación | 🔍 Solo consulta API/web | 23.x |
| **DPD (Diccionario Panhispánico de Dudas)** | Construcciones, ambigüedades, usos | Propietaria RAE | Resolución ambigüedades, validación | 🔍 Solo consulta web | 2.x |
| **Corpus ASALE v0.3 (abr 2026)** | 16M+ formas, perspectiva panhispánica | Consultar | Complemento CORPES, cobertura panhispánica | 🔍 Revisar licencia | v0.3 |

**Nota**: RAE/ASALE = autoridad léxica/gramatical, **no** fuente única de entrenamiento conversacional.

---

## Nivel 2 — Conversación Real (Prioridad Máxima)

| Recurso | Tipo | Licencia | Tamaño | Uso en NCL | Estado | Hash/Versión |
|---------|------|----------|--------|------------|--------|--------------|
| **CORMA** (Zenodo) | Transcripciones conversación espontánea Madrid | Other (Open) Zenodo | 469K palabras, 57h, 106 conv. | Conversación espontánea real | 🟡 Verificar licencia Zenodo | v1 (2025.03.22) |
| **ESLORA** (USC) | 60h entrevistas + 24h conversación, anotación pragmática + actos de habla | **CC BY-NC 4.0** | 84h | Pragmática, actos de habla | 🟡 **Solo investigación** | v2.5 |
| **CORLEC** (UAM) | Conversaciones, entrevistas, debates, ámbitos especializados | Revisar | Variado | Registro formal/informal | 🟡 Revisar licencia | v.?? |
| **esCorpiusDialog v1.3** | Multilingüe, turnos, relaciones | CC BY 4.0 (parcial) | Millones registros | Estructura diálogo | ⚠️ Solo metadatos CC BY | v1.3 oct 2026 |

**Clave**:
- **ESLORA CC BY-NC 4.0** → Solo investigación; pipeline separado para versión comercial.
- **esCorpiusDialog** → CC BY 4.0 cubre metadatos/aportaciones; textos terceros no cubiertos.
- **CORMA** → descargable pero "Other (Open)" no equivale a CC BY: requiere confirmación escrita de los autores antes de entrenar o redistribuir.

---

## Nivel 3 — Estructura Conversacional y Diálogo

| Recurso | Tipo | Licencia | Uso en NCL |
|---------|------|----------|------------|
| **esCorpiusDialog** | Turnos, relaciones conversacionales | CC BY 4.0 (parcial) | Estructura diálogo, continuidad |
| **MASSIVE (es)** | Intent + Slots, ~20k | CC BY 4.0 | Benchmark NLU estándar |
| **MTOP (es)** | Semantic parsing, ~15k | Ver repo | Parsing semántico tareas |
| **MultiWOZ / SGD** | Diálogos multi-turno, estado diálogo | CC BY-SA 4.0 / Varias | Seguimiento estado (mayormente EN) |

---

## Nivel 4 — Bases Semánticas, Matemáticas y Evaluación (Recursos Abiertos Confirmados)

| Recurso | Tipo | Licencia | Uso en NCL | Descarga |
|---------|------|----------|------------|----------|
| **Spanish WordNet (MCR 3.0)** | Relaciones semánticas (sinónimos, hiperónimos, merónimos) | **CC BY 3.0** ✅ | Relaciones semánticas, jerarquías | UPC/TALP (espejo NLTK en GitHub) |
| **AnCora UD Spanish** | Sintaxis, dependencias, NER | **CC BY 4.0** ✅ | Sintaxis, dependencias, NER | Universal Dependencies |
| **Spanish GSD (UD)** | Sintaxis, dependencias cross-domain | **CC BY-SA 4.0** ✅ | Validación sintáctica | Universal Dependencies |
| **Spanish PUD (UD)** | Sintaxis, noticias + Wikipedia | **CC BY-SA 3.0** ✅ | Validación cross-domain | Universal Dependencies |
| **Wikipedia ES dump** | Vocabulario general, definiciones | **CC BY-SA 4.0** ✅ | Vocabulario general, definiciones | Wikimedia dumps |
| **Tatoeba ES** | Frases + traducciones (audio excluido) | **CC BY 2.0 FR** ✅ | Equivalencias semánticas, traducciones | tatoeba.org |
| **TDX Thesis Spanish Corpus** | 246M tokens, 8,1M oraciones | **CC BY 4.0** ✅ | Terminología académica especializada | Zenodo (DOI 10.5281/zenodo.7313149) |
| **Spanish NLP Corpus** | ~499MB texto Wikipedia (2009) | **CC BY 4.0** ✅ | Vocabulario general escrito | Zenodo (DOI 10.5281/zenodo.4319957) |

### Evaluación y Benchmarks (Solo Evaluación)

| Recurso | Tareas | Licencia | Uso NCL |
|---------|--------|----------|---------|
| **EvalEs** | STS, NLI, QA, Resumen, Traducción | Variable | **Solo evaluación** (no entrenamiento) |
| **XNLI-es** | NLI / Entailment | MIT | Benchmark implicación |
| **PAWS-X-es** | Paráfrasis | CC BY 4.0 | Benchmark paráfrasis |
| **MASSIVE (es)** | Intent + Slots | CC BY 4.0 | Benchmark NLU |
| **MTOP (es)** | Semantic parsing | Ver repo | Benchmark parsing |

### Excluidos de NCL v1.0

| Recurso | Motivo |
|---------|--------|
| **CORMA** | Redistribución pública requiere permiso expreso de autores (licencia Zenodo "Other (Open)") |
| **ESLORA** | CC BY-NC 4.0: incompatible con versión comercial; queda en pipeline de investigación separado |
| **CEDEL2** | CC BY-NC-ND 3.0 ES: sin derivados ni uso comercial |
| **esCorpius** | CC BY-NC-ND 4.0: sin derivados ni uso comercial |
| **CORPES XXI** | Propietario RAE; acceso restringido |
| **Tatoeba audio** | Licencias distintas a las frases; no necesario para NCL v1.0 |

---

## Nivel 5 — Dataset Semántico Propio (CRÍTICO)

> **Objetivo**: Crear dataset propio con anotaciones semánticas explícitas que los corpus no proveen.

### Esquema de anotación por ejemplo

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `expresión` | string | Texto original |
| `intención_primaria` | string | autorizar, rechazar, solicitar, consultar, corregir, posponer, delegar |
| `intenciones_secundarias` | list[string] | matices adicionales |
| `condición` | string/null | "directa", "condicionada_si", "condicionada_aunque", "indirecta", "incertidumbre" |
| `polaridad` | enum | positive / negative / mixed / neutral |
| `negación` | bool + span | explícita / implícita / litotes |
| `referencias_contextuales` | list[dict] | anáfora, deixis, elipsis, catáfora |
| `ambigüedad` | bool + detalles | léxica, sintáctica, pragmática |
| `interpretaciones_alternativas` | list[dict] | otras lecturas válidas |
| `estado_emocional` | string/null | identificable en texto |
| `fuente_origen` | string | corpus original / sintético / humano |
| `hash_sha256` | string | trazabilidad |

### Ejemplos semilla (expandir a 20.000+)

| Expresión | Intención | Condición | Polaridad | Negación |
|-----------|-----------|-----------|-----------|----------|
| "Hazlo" | autorizar | directa | positive | false |
| "Mejor no" | rechazar | implícita | negative | true (implícita) |
| "Si no queda otra, adelante" | autorizar | condicionada_si | mixed | false |
| "¿No podrías hacerlo?" | solicitar | indirecta | positive | true (explícita) |
| "Ya veremos" | posponer | incertidumbre | neutral | false |
| "Eso no era lo que quería" | corregir | desacuerdo | negative | true |
| "Como quieras" | delegar/aceptar | dependiente_contexto | neutral | false |

### Metodología de construcción

1. **Base**: Extraer patrones de recursos autorizados (ESLORA investigación, recursos CC BY).
2. **Expansión**: Paráfrasis controladas manteniendo intención (perturbaciones composicionales).
3. **Anotación humana**: Mínimo 2 anotadores por ejemplo, resolver desacuerdos.
4. **Pares adversariales**: Por cada ejemplo, familia mínima cambiando 1 dimensión (negación, condición, modalidad, sujeto, tiempo).
5. **Particiones**: Train/Val/Test/Transfer/Blind **sin fuga** (agrupar por familia/plantilla/fuente).
6. **Trazabilidad**: SHA-256 de cada partición, manifiesto JSON.

### Estado v0.2 (2026-12-19)

- **Dataset**: `data/processed/semantic_v0.2/` — **560 ejemplos**, **185 familias adversariales**, taxonomía gruesa `intent_group` de **14 clases**.
- **Particiones sin fuga** (familias completas en una sola partición): train=325 · val=58 · test=83 · transfer=49 · blind=45. Verificación: 0 colisiones exactas, 0 normalizadas, 0 de familia, 0 IDs duplicados.
- **Cobertura**: todos los grupos con ≥2 ejemplos en test y ≥3 en train; 177 ejemplos con negación, 168 con condición no directa, 403 con modalidad, 34 con referencias, 2 ambiguos y 2 litotes.
- **Corrección v0.1**: v0.1 dividía por hash del texto y filtraba familias adversariales entre particiones; v0.2 agrupa por `adversarial_family` y lo verifica automáticamente.
- **Trazabilidad**: `data/processed/semantic_v0.2/manifest.json` con SHA-256 por archivo y verificación `python scripts/build_semantic_v02.py --verify`.
- **E001 v0.2** (`experiments/E001_baselines_v02/README.md`): test macro-F1 0.6574 / accuracy 0.7590 con TF-IDF + LinearSVM calibrado (LogReg: 0.6230 / 0.6627); reglas E001: negación F1 0.967, pregunta F1 0.833, condición F1 0.143 (detecta solo disparadores léxicos). Latencia P99 < 15 ms en CPU.
- **Limitación**: etiquetas anotadas por reglas/plantillas (sin revisión humana independiente todavía); test válido como baseline reproducible, no como evaluación ciega definitiva.

---

## Estructura de Dataset Recomendada para NCL

```
NCL/
├── dataset/
│   ├── lexical/
│   │   └── spanish_wordnet/
│   ├── syntax/
│   │   ├── ancora/
│   │   ├── spanish_gsd/
│   │   └── spanish_pud/
│   ├── sentences/
│   │   └── tatoeba/
│   ├── general/
│   │   ├── wikipedia/
│   │   └── spanish_nlp_corpus/
│   └── academic/
│       └── tdx/
├── LICENSES/                    # EUPL/AGPL + textos CC de terceros (CC-BY-*, CC-BY-SA-*)
├── SOURCES.md                   # Catálogo de fuentes (raíz)
├── data/
│   ├── raw/                     # Descargas locales (ignorado por git)
│   ├── manifests/               # Manifiestos SHA-256 versionados
│   └── processed/
│       └── semantic_v0.2/       # Dataset semántico propio versionado (560 ejemplos)
```

> **Nota Windows**: en el layout original `licenses/` y `LICENSES/` colisionan en sistemas de archivos insensibles a mayúsculas; se usa el directorio `LICENSES/` existente (estándar REUSE) para todos los textos de licencia.
>
> **Nota de almacenamiento**: `dataset/` contiene el esqueleto documental y los README por carpeta (versionados); los corpus externos pesados se almacenan en `data/raw/<Recurso>/` (ignorado por git) y se mapean a las carpetas lógicas de `dataset/`. Los manifiestos SHA-256 y el dataset semántico propio v0.2 (tamaño reducido y generación determinista) sí se versionan.

### Metadatos mínimos por registro

```json
{
  "source": "procedencia",
  "license": "licencia original",
  "author": "autor/entidad",
  "url": "fuente original",
  "version": "versión corpus",
  "language": "es",
  "text": "contenido",
  "annotations": { "pos": [], "deps": [], "entities": [] }
}
```

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Estado 2026-12-19 | Justificación |
|-------|---------|----------|-------|-------------------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | ✅ Descargado (espejo NLTK) | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | ✅ Descargado | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | ✅ Descargado | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | ✅ Descargado (muestra lote 1, 2 archivos / 323,4 MB) | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | ✅ Descargado (sin audio) | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | ✅ Descargado | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | ✅ Descargado | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | ✅ Descargado | Cross-domain sintaxis |
| 9 | **ESLORA** | CC BY-NC 4.0 | 2 | ⚠️ Condicionado (solo investigación) | Pragmática, actos de habla |
| 10 | **CORMA** | Other (Open) Zenodo | 2 | ⚠️ Condicionado (permiso autores) | Conversación espontánea real |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si se autoriza Zenodo), CORLEC (si se autoriza).
>
> **Pendientes de permiso**: CORPES XXI (RAE), CORLEC (UAM), EvalEs (auditoría por subtarea, solo evaluación).

### Estado de descargas y manifiestos (2026-12-19)

| Recurso | Archivos | Tamaño | Manifiesto |
|---------|----------|--------|------------|
| Spanish WordNet MCR 3.0 | 2 | 6,58 MB | `data/manifests/spanish_wordnet_mcr3.manifest.json` |
| AnCora UD Spanish | 10 | 62,5 MB | `data/manifests/ancora_ud_es.manifest.json` |
| Spanish GSD UD | 5 | 27,1 MB | `data/manifests/spanish_gsd_ud.manifest.json` |
| Spanish PUD UD | 3 | 1,75 MB | `data/manifests/spanish_pud_ud.manifest.json` |
| Tatoeba ES | 3 | 17,7 MB | `data/manifests/tatoeba_es.manifest.json` |
| Spanish NLP Corpus | 1 | 154,8 MB | `data/manifests/spanish_nlp_corpus.manifest.json` |
| TDX Thesis Spanish Corpus | 1 | 1,59 GB | `data/manifests/tdx_thesis_es.manifest.json` |
| Wikipedia ES dump (muestra multistream lote 1) | 2 | 323,4 MB | `data/manifests/wikipedia_es.manifest.json` |

Los hashes SHA-256 se recalculan con `python scripts/generate_manifests.py --check` y el índice agregado está en `data/manifests/INDEX.json` (8 recursos, 27 archivos, 2.183.075.749 bytes). La muestra de Wikipedia cubre `p1`–`p159400` (70.084 entradas de índice) y su dump completo multi-GB no se descarga en Fase 0.

---

## Licencia del Modelo NCL vs Datos de Entrenamiento

| Componente | Licencia | Comentario |
|------------|----------|------------|
| **Código NCL** | EUPL-1.2 OR AGPL-3.0-only | Dual licencia copyleft |
| **Dataset semántico NCL (propio)** | EUPL-1.2 OR AGPL-3.0-only | Creado por NCL |
| **Recursos CC BY/CC BY-SA** | CC BY/SA | Atribución + ShareAlike si aplica |
| **Recursos CC BY-NC** | CC BY-NC 4.0 | Solo pipeline investigación |
| **Corpus propietarios (RAE)** | Propietaria | Solo si se concede licencia expresa |

> **Separación de pipelines**: Pipeline investigación (incluye CC BY-NC) → modelo investigación. Pipeline comercial (solo CC BY/CC0/CC BY-SA) → modelo comercial.
>
> **ShareAlike**: CC BY-SA 3.0 figura en el apéndice de compatibilidad de EUPL-1.2; CC BY-SA 4.0 no es compatible automáticamente y requiere verificación antes de combinar obras derivadas.

---

## Fichas de Procedencia (Plantilla)

Para cada recurso incorporado, rellenar:

```markdown
## Ficha: [NOMBRE RECURSO]
- **Versión**: 
- **Fecha acceso**: 
- **URL oficial**: 
- **Licencia declarada**: 
- **Permite entrenamiento ML**: Sí/No/Parcial
- **Permite redistribución**: Sí/No
- **Permite uso comercial**: Sí/No
- **Restricciones especiales**: 
- **Campos disponibles**: 
- **Tamaño**: 
- **Duplicados detectados**: 
- **Hash SHA-256 (manifest)**: 
- **Ubicación almacenada**: `data/raw/[recurso]/`
- **Contacto proveedor**: 
- **Fecha revisión legal**: 
```

### Fichas legales disponibles (`docs/FICHAS_LEGALES/`)

| Archivo | Recurso | Licencia | Estado |
|---------|---------|----------|--------|
| `01_CORMA.md` | CORMA | Other (Open) Zenodo | ⚠️ Precaución |
| `02_ESLORA.md` | ESLORA | CC BY-NC 4.0 | ⚠️ Solo investigación |
| `03_CORPES_XXI.md` | CORPES XXI (RAE) | Propietaria | 🔴 Requiere permiso |
| `04_Spanish_WordNet.md` | Spanish WordNet MCR 3.0 | CC BY 3.0 | ✅ Verde |
| `05_AnCora_UD.md` | AnCora UD Spanish | CC BY 4.0 | ✅ Verde |
| `06_EvalEs.md` | EvalEs | Variable | 🟡 Solo evaluación |
| `07_Spanish_GSD.md` | Spanish GSD UD | CC BY-SA 4.0 | ✅ Verde (verificar SA 4.0) |
| `08_Wikipedia_ES.md` | Wikipedia ES dump | CC BY-SA 4.0 | ✅ Verde (verificar SA 4.0) |
| `09_Tatoeba.md` | Tatoeba ES | CC BY 2.0 FR | ✅ Verde (sin audio) |
| `10_TDX.md` | TDX Thesis Spanish Corpus | CC BY 4.0 | ✅ Verde |
| `11_Spanish_NLP_Corpus.md` | Spanish NLP Corpus | CC BY 4.0 | ✅ Verde (atribución Wikipedia) |
| `12_Spanish_PUD.md` | Spanish PUD UD | CC BY-SA 3.0 | ✅ Verde (SA 3.0 compatible EUPL) |

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo | Estado |
|------|-------------|-------------|----------------|--------|
| 0.1 | Completar fichas procedencia de los 10 recursos prioritarios | Ydalgo | Ene 2027 | ✅ 12 fichas creadas |
| 0.2 | Descargar recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, PUD, Tatoeba, TDX, NLP Corpus, Wikipedia) | Ydalgo | Ene 2027 | ✅ 8/8 (Wikipedia: muestra lote 1) |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 | ⏳ Pendiente (formularios web/teléfono; sin emails) |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 | ✅ Completado |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 | ✅ Completado |
| 0.6 | Descargar Wikipedia ES (dump completo o muestra representativa) y registrar manifiesto | Ydalgo | Ene 2027 | ✅ Muestra lote 1 (70.084 entradas) descargada y verificada |
| 0.7 | Expandir dataset semántico v0.1 → 2.000-5.000 (patrones + CC BY + sintético) | Ydalgo | Feb 2027 | 🟡 v0.2: 560 ejemplos (14 clases, 185 familias); pendiente ampliación y anotación humana |
| 0.8 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 + benchmark E001 | Ydalgo | Feb-Mar 2027 | 🟡 v0.2 ejecutado (test provisional sin anotación humana) |

---

*Última actualización: 2026-12-19 — v2.2 (Wikipedia lote 1, dataset semántico v0.2 y E001 v0.2).*
