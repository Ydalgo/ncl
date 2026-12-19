# Inventario de Datasets y Recursos Lingüísticos — NCL

> **Principio**: No se incorpora ningún dataset al entrenamiento hasta disponer de ficha de procedencia completa (versión, licencia, restricciones, campos, duplicados, hash SHA-256).

---

## Nivel 1 — Fundamentos Léxicos y Gramaticales (Autoridad RAE/ASALE)

| Recurso | Tipo | Licencia | Uso en NCL | Estado | Hash/Versión |
|---------|------|----------|------------|--------|--------------|
| **CORPES XXI** | Corpus panhispánico contemporáneo (novelas, prensa, conversación, discursos) | Consultar condiciones | Significado en contexto, expresiones habituales, construcciones gramaticales, variación geográfica/temporal | 🔍 Revisar licencia | v.?? |
| **DLE (Diccionario RAE)** | Definiciones, categorías gramaticales, acepciones, polisemia, variantes | Propietaria RAE | Base léxica, desambiguación, validación léxica | 🔍 Solo consulta API/web | 23.x |
| **DPD (Diccionario Panhispánico de Dudas)** | Construcciones problemáticas, ambigüedades, usos, errores frecuentes | Propietaria RAE | Resolución ambigüedades, validación gramatical | 🔍 Solo consulta | v.2.x |
| **Corpus ASALE v0.3 (abr 2026)** | 16M+ formas ortográficas, perspectiva panhispánica | Consultar | Complemento CORPES, cobertura panhispánica | 🔍 Revisar licencia | v0.3 |

**Nota**: RAE/ASALE = autoridad léxica/gramatical, **no** fuente única de entrenamiento conversacional.

---

## Nivel 2 — Conversación Real (Prioridad Máxima)

| Recurso | Tipo | Licencia | Tamaño | Uso en NCL | Estado | Hash/Versión |
|---------|------|----------|--------|------------|--------|--------------|
| **CORMA** (Madrid) | 106 conversaciones espontáneas, 485 part., 57h, 469K palabras, TXT seudonimizado | Revisar | 469K palabras | Conversación espontánea real, interrupciones, coloquialismos, organización diálogo | 🟡 Revisar reutilización | v.?? |
| **ESLORA** (USC) | 60h entrevistas + 24h conversación, transcripciones alineadas audio, anotación morfosintáctica + pragmática + actos de habla | **CC BY-NC 4.0** | 84h | Pragmática, actos de habla, intención vs estructura lingüística | 🟢 **USO INVESTIGACIÓN ONLY** (no comercial) | v.?? |
| **CORLEC** (UAM) | Conversaciones, entrevistas, debates, educación, administrativo, técnico/jurídico, UTF-8 | Revisar | Variado | Registro formal/informal, ámbitos especializados | 🟡 Revisar reutilización | v.?? |
| **esCorpiusDialog v1.3 (2025/2026)** | Multilingüe (es/ca/gl/eu), millones secuencias, turnos, relaciones conversacionales | **CC BY 4.0** (metadatos/aportaciones) | Millones registros | Estructura conversacional, turnos, referencias | ⚠️ **Solo metadatos/estructura CC BY**; textos terceros no cubiertos. v1.3 tiene estructuras "deshidratadas" | v1.3 oct 2026 |

**Clave**: 
- **ESLORA CC BY-NC 4.0** → Solo investigación, separar de distribución comercial del modelo
- **esCorpiusDialog** → CC BY 4.0 cubre metadatos/aportaciones originales, **no** textos de terceros. v1.3 = estructuras deshidratadas, no diálogos íntegros.

---

## Nivel 3 — Estructura Conversacional y Diálogo

| Recurso | Tipo | Licencia | Uso en NCL |
|---------|------|----------|------------|
| **esCorpiusDialog** (ver arriba) | Turnos, relaciones conversacionales | CC BY 4.0 (parcial) | Estructura diálogo, continuidad, dependencias |
| **MASSIVE (es)** | Intent + Slots, ~20k | CC BY 4.0 | Benchmark NLU estándar |
| **MTOP (es)** | Semantic parsing, ~15k | Ver repo | Parsing semántico tareas |
| **MultiWOZ / SGD** | Diálogos multi-turno, estado diálogo | CC BY-SA 4.0 / Varias | Seguimiento estado (mayormente EN) |

---

## Nivel 4 — Bases Semánticas, Matemáticas y Evaluación

| Recurso | Tipo | Licencia | Uso en NCL |
|---------|------|----------|------------|
| **Spanish WordNet (MCR 3.0)** | Relaciones semánticas (sinónimos, hiperónimos, merónimos) | **CC BY 3.0** (comercial OK) | Relaciones semánticas, sinonimia, jerarquías |
| **Open Multilingual WordNet** | Alineado cross-lingual | Varias | Transferencia multilingüe |
| **AnCora (UD Spanish)** | Sintaxis, dependencias, NER | **CC BY 4.0** (UD) | Estructura gramatical, dependencias |
| **Spanish GSD (UD)** | Gramática, anotación lingüística | **CC BY 4.0** | Validación sintáctica |
| **FreeLing** | Análisis morfológico, NER, dependencias | GPL/LGPL | Pipeline lingüístico auxiliar |
| **EvalEs** | Similitud semántica, implicación textual (NLI) | Ver repo | Evaluación comprensión, pares adversariales |

---

## Nivel 5 — Dataset Semántico Propio (CRÍTICO)

> **Objetivo**: Crear dataset propio con anotaciones semánticas explícitas que los corpus no proveen.

### Esquema de anotación por ejemplo

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `expresión` | string | Texto original |
| `intención_primaria` | string | etiqueta: autorizar, rechazar, solicitar, consultar, corregir, posponer, delegar, etc. |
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

1. **Base**: Extraer patrones de CORMA, ESLORA, CORLEC (con permiso)
2. **Expansión**: Paráfrasis controladas manteniendo intención (no sustitución sinónios simple)
3. **Anotación humana**: Mínimo 2 anotadores por ejemplo, resolver desacuerdos
4. **Pares adversariales**: Por cada ejemplo, crear familia mínima cambiando 1 dimensión (negación, condición, modalidad, sujeto, tiempo)
5. **Particiones**: Train/Val/Test/Transfer/Blind **sin fuga** (agrupar por familia/plantilla/fuente)
6. **Trazabilidad**: SHA-256 de cada partición, manifiesto JSON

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
| 0.1 | Completar fichas de procedencia para 6 recursos prioritarios | Ydalgo | Ene 2027 |
| 0.2 | Solicitar permisos/revisar licencias CORMA, ESLORA, CORLEC | Ydalgo | Ene 2027 |
| 0.3 | Descargar y hashear recursos permitidos | Ydalgo | Ene 2027 |
| 0.4 | Construir dataset semántico v0.1 (500 ejemplos + pares adversariales) | Ydalgo + anotadores | Feb 2027 |
| 0.5 | Particiones train/val/test/transfer/blind sin fuga + manifiestos | Ydalgo | Feb 2027 |
| 0.6 | Benchmark baselines (E001) en nuevo dataset | Ydalgo | Mar 2027 |

---

## Recursos Prioritarios Iniciales (6)

| Orden | Fuente | Nivel | Justificación |
|-------|--------|-------|---------------|
| 1 | **CORMA** | 2 | Conversación espontánea real, coloquialismos, interrupciones |
| 2 | **ESLORA** | 2 | Pragmática, actos de habla, intención vs estructura (CC BY-NC) |
| 3 | **CORPES XXI** | 1 | Significado en contexto, variación geográfica, uso real |
| 4 | **Spanish WordNet (MCR 3.0)** | 4 | Relaciones semánticas, sinonimia, jerarquías (CC BY 3.0) |
| 5 | **AnCora (UD)** | 4 | Sintaxis, dependencias, NER (CC BY 4.0) |
| 6 | **EvalEs** | 4 | Evaluación similitud/implicación, benchmark independiente |

---

## Notas de Licencia Críticas

| Recurso | Licencia | Implicación NCL |
|---------|----------|-----------------|
| **ESLORA** | CC BY-NC 4.0 | **Solo investigación**. Modelo final si se distribuye comercialmente → separar pipeline: entrenar con ESLORA, pero modelo base sin ESLORA para versión comercial |
| **esCorpiusDialog v1.3** | CC BY 4.0 (parcial) | Solo metadatos/estructura. Textos terceros **no** cubiertos. Estructuras "deshidratadas" |
| **CORMA / CORLEC / CORPES** | Por revisar | Contactar proveedores antes de usar en entrenamiento |
| **Spanish WordNet** | CC BY 3.0 | ✅ Uso comercial permitido |
| **AnCora / UD** | CC BY 4.0 | ✅ Uso comercial permitido |
| **MASSIVE / MTOP** | CC BY 4.0 / Varias | ✅ Benchmark estándar |

---

*Documento vivo — actualizar tras cada revisión legal y nueva incorporación*
*Versión 1.0 — 19-12-2026*