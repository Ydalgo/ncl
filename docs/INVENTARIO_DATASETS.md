# Inventario de Datasets y Recursos Lingüísticos — NCL

> **Principio**: No se incorpora ningún dataset al entrenamiento hasta disponer de ficha de procedencia completa (versión, licencia, restricciones, campos, duplicados, hash SHA-256).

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
- **ESLORA CC BY-NC 4.0** → Solo investigación; pipeline separado para versión comercial
- **esCorpiusDialog** → CC BY 4.0 cubre metadatos/aportaciones; textos terceros no cubiertos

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
| **Spanish WordNet (MCR 3.0)** | Relaciones semánticas (sinónimos, hiperónimos, merónimos) | **CC BY 3.0** ✅ | Relaciones semánticas, jerarquías | UPC/TALP |
| **AnCora UD Spanish** | Sintaxis, dependencias, NER | **CC BY 4.0** ✅ | Sintaxis, dependencias, NER | Universal Dependencies |
| **Spanish GSD (UD)** | Gramática, anotación lingüística | **CC BY-SA 4.0** ✅ | Validación sintáctica | Universal Dependencies |
| **Wikipedia ES dump** | Vocabulario general, definiciones | **CC BY-SA 4.0** ✅ | Vocabulario general, definiciones | Wikimedia dumps |
| **Tatoeba ES** | Frases + traducciones | **CC BY 2.0 FR** ✅ | Equivalencias semánticas, traducciones | tatoeba.org |
| **TDX Thesis Spanish Corpus** | 246M tokens, 8.1M oraciones | **CC BY 4.0** ✅ | Terminología académica | Zenodo |
| **Spanish NLP Corpus** | ~378MB textos Wikipedia | **CC BY 4.0** ✅ | Vocabulario general escrito | Zenodo |
| **Spanish GSD (UD)** | Sintaxis, dependencias | **CC BY-SA 4.0** ✅ | Validación sintáctica | Universal Dependencies |
| **Spanish PUD (UD)** | Sintaxis, noticias | **CC BY-SA 3.0** ✅ | Validación cross-domain | Universal Dependencies |
| **Tatoeba ES** | Frases + traducciones | **CC BY 2.0 FR** ✅ | Equivalencias semánticas, traducciones | tatoeba.org |
| **TDX Thesis Corpus** | 246M tokens, académico | **CC BY 4.0** ✅ | Terminología especializada | Zenodo |
| **Spanish NLP Corpus (Wikipedia)** | ~378MB textos Wikipedia | **CC BY 4.0** ✅ | Vocabulario general escrito | Zenodo |
| **Spanish PUD (UD)** | Sintaxis, noticias | **CC BY-SA 3.0** ✅ | Validación cross-domain | Universal Dependencies |

### Evaluación y Benchmarks (Solo Evaluación)

| Recurso | Tareas | Licencia | Uso NCL |
|---------|--------|----------|---------|
| **EvalEs** | STS, NLI, QA, Resumen, Traducción | Variable | **Solo evaluación** (no entrenamiento) |
| **XNLI-es** | NLI / Entailment | MIT | Benchmark implicación |
| **PAWS-X-es** | Paráfrasis | CC BY 4.0 | Benchmark paráfrasis |
| **XNLI-es** | NLI | MIT | Benchmark implicación |
| **MASSIVE (es)** | Intent + Slots | CC BY 4.0 | Benchmark NLU |
| **MTOP (es)** | Semantic parsing | Ver repo | Benchmark parsing |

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
| `referencias_contextuales` | list[dict] | anáfora, déixis, elipsis, catáfora |
| `ambigüedad` | bool + detalles | léxica, sintáctica, pragmática |
| `interpretaciones_alternativas` | list[dict] | otras lecturas válidas |
| `estado_emocional` | string/null | identificable en texto |
| `fuente_origen` | string | corpus original / sintético / humano |
| `hash_sha256` | string | trazabilidad |

### Ejemplos semilla (expandir a 20,000+)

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

1. **Base**: Extraer patrones de recursos autorizados (ESLORA investigación, recursos CC BY)
2. **Expansión**: Paráfrasis controladas manteniendo intención (perturbaciones composicionales)
3. **Anotación humana**: Mínimo 2 anotadores por ejemplo, resolver desacuerdos
4. **Pares adversariales**: Por cada ejemplo, familia mínima cambiando 1 dimensión (negación, condición, modalidad, sujeto, tiempo)
5. **Particiones**: Train/Val/Test/Transfer/Blind **sin fuga** (agrupar por familia/plantilla/fuente)
6. **Trazabilidad**: SHA-256 de cada partición, manifiesto JSON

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
│
├── licenses/
│   ├── CC-BY-3.0.txt
│   ├── CC-BY-4.0.txt
│   ├── CC-BY-2.0.txt
│   ├── CC-BY-SA-4.0.txt
│   ├── CC-BY-SA-3.0.txt
│   ├── CC-BY-NC-4.0.txt
│   └── CC-BY-NC-SA-4.0.txt
│
└── SOURCES.md
```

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

## Nivel 5 — Dataset Semántico Propio (CRÍTICO)

> **Objetivo**: Crear dataset propio con anotaciones semánticas explícitas.

### Esquema de anotación por ejemplo

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `expresión` | string | Texto original |
| `intención_primaria` | string | autorizar, rechazar, solicitar, consultar, corregir, posponer, delegar |
| `intenciones_secundarias` | list[string] | matices adicionales |
| `condición` | string/null | "directa", "condicionada_si", "condicionada_aunque", "indirecta", "incertidumbre" |
| `polaridad` | enum | positive / negative / mixed / neutral |
| `negación` | bool + span | explícita / implícita / litotes |
| `referencias_contextuales` | list[dict] | anáfora, déixis, elipsis, catáfora |
| `ambigüedad` | bool + detalles | léxica, sintáctica, pragmática |
| `interpretaciones_alternativas` | list[dict] | otras lecturas válidas |
| `estado_emocional` | string/null | identificable en texto |
| `fuente_origen` | string | corpus original / sintético / humano |
| `hash_sha256` | string | trazabilidad |

### Ejemplos semilla (expandir a 20,000+)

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

1. **Base**: Extraer patrones de recursos autorizados (ESLORA investigación, recursos CC BY)
2. **Expansión**: Paráfrasis controladas manteniendo intención (perturbaciones composicionales)
3. **Anotación humana**: Mínimo 2 anotadores por ejemplo, resolver desacuerdos
4. **Pares adversariales**: Por cada ejemplo, familia mínima cambiando 1 dimensión (negación, condición, modalidad, sujeto, tiempo)
5. **Particiones**: Train/Val/Test/Transfer/Blind **sin fuga** (agrupar por familia/plantilla/fuente)
6. **Trazabilidad**: SHA-256 de cada partición, manifiesto JSON

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios para NCL v1.0 (Selección Curada)

| Orden | Recurso | Licencia | Nivel | Justificación |
|-------|---------|----------|-------|---------------|
| 1 | **Spanish WordNet MCR 3.0** | CC BY 3.0 | 4 | Relaciones semánticas, sinonimia, jerarquías |
| 2 | **AnCora UD Spanish** | CC BY 4.0 | 4 | Sintaxis, dependencias, NER |
| 3 | **Spanish GSD (UD)** | CC BY-SA 4.0 | 4 | Sintaxis, dependencias cross-domain |
| 4 | **Wikipedia ES dump** | CC BY-SA 4.0 | 4 | Vocabulario general, definiciones |
| 5 | **Tatoeba ES** | CC BY 2.0 FR | 4 | Equivalencias semánticas, traducciones |
| 6 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica especializada |
| 7 | **Spanish NLP Corpus (Wiki)** | CC BY 4.0 | 4 | Vocabulario general escrito |
| 8 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |
| 9 | **TDX Thesis Corpus** | CC BY 4.0 | 4 | Terminología académica |
| 10 | **Spanish PUD (UD)** | CC BY-SA 3.0 | 4 | Cross-domain sintaxis |

> **Para investigación privada (pipeline separado)**: ESLORA (CC BY-NC 4.0), CORMA (si autorizado Zenodo), CORLEC (si autorizado)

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

---

## Próximos Pasos (Fase 0 - Roadmap)

| Hito | Descripción | Responsable | Fecha objetivo |
|------|-------------|-------------|----------------|
| 0.1 | Completar fichas procedencia recursos prioritarios (ver tabla selección 10 curados) | Ydalgo | Ene 2027 |
| 0.2 | Descargar y hashear recursos CC BY/CC BY-SA/CC0 (WordNet, AnCora, GSD, Wiki, Tatoeba, TDX) | Ydalgo | Ene 2027 |
| 0.3 | Contactar CORMA (autores Zenodo) / RAE (CORPES) / ESLORA (formulario) | Ydalgo | Ene 2027 |
| 0.4 | Descargar, hashear (SHA-256), almacenar en `data/raw/` | Ydalgo | Ene 2027 |
| 0.5 | Registrar manifiestos en `data/manifests/` con SHA-256 | Ydalgo | Ene 2027 |
| 0.6 | Expandir dataset semántico v0.1 → 2,000-5,000 (patrones ESLORA + CC BY + sintético) | Ydalgo | Feb 2027 |
| 0.7 | Particiones train/val/test/transfer/blind sin fuga + manifiestos SHA-256 | Ydalgo | Feb 2027 |
| 0.8 | Benchmark baselines E001 en dataset expandido | Ydalgo | Mar 2027 |

---

*Documento vivo — actualizar tras cada revisión legal y nueva incorporación*
*Versión 2.0 — 19-12-2026 (actualización masiva tras revisión exhaustiva)*