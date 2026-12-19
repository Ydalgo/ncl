# Ficha Legal: AnCora (Universal Dependencies Spanish)

## Identificación del Recurso

| Campo | Valor |
|-------|-------|
| **Nombre** | AnCora - Universal Dependencies Spanish (es_ancora) |
| **Institución** | Universitat de Barcelona (UB) / Centro de Lingüística Teórica (CLT) |
| **URL Oficial** | https://universaldependencies.org/treebanks/es_ancora/ |
| **Contacto** | mballesteros@ub.edu / clt@ub.edu |
| **Versión consultada** | UD v2.13 (2023) / AnCora 2.0 (fecha acceso: 2026-12-19) |
| **Fecha ficha** | 2026-12-19 |

---

## Descripción del Corpus

| Aspecto | Detalle |
|---------|---------|
| **Tipo** | Treebank anotado morfosintácticamente (Universal Dependencies) |
| **Idioma** | Español (peninsular, mayormente periodístico) |
| **Tokens** | ~500,000 |
| **Oraciones** | ~17,000 |
| **Anotación** | Morfología (UPOS, XPOS, Feats), Sintaxis (HEAD, DEPREL), Lemas, NER básico |
| **Formato** | CoNLL-U (UD estándar) |
| **Divisiones** | Train / Dev / Test (particiones oficiales UD) |

---

## Licencia y Condiciones de Uso

| Campo | Estado |
|-------|--------|
| **Licencia declarada** | **CC BY 4.0** (Creative Commons Atribución 4.0 Internacional) |
| **Texto completo** | https://creativecommons.org/licenses/by/4.0/ |
| **Declaración UD** | https://universaldependencies.org/format.html#license |
| **Permite investigación** | ✅ SÍ |
| **Permite entrenamiento ML** | ✅ SÍ |
| **Permite redistribución** | ✅ SÍ (con atribución) |
| **Permite uso comercial** | ✅ **SÍ** - CC BY permite uso comercial |
| **Requiere atribución** | ✅ SÍ - Obligatoria |

---

## Análisis de Licencia para NCL

| Aspecto | Resultado |
|---------|-----------|
| **Compatible con EUPL-1.2** | ✅ Sí (CC BY 4.0 en lista compatible EUPL Apéndice) |
| **Compatible con AGPL-3.0-only** | ✅ Sí |
| **Compatible con licencia dual NCL** | ✅ **Totalmente compatible** |
| **Permite versión comercial** | ✅ Sí |
| **Permite redistribución en modelo** | ✅ Sí (embeddings, parsers, etc.) |

---

## Compatibilidad Legal Detallada

```
CC BY 4.0 → EUPL-1.2: COMPATIBLE
  - EUPL Apéndice v1.2 lista CC BY 4.0 como compatible
  
CC BY 4.0 → AGPL-3.0-only: COMPATIBLE
  - CC BY es permisiva, permite relicenciamiento
```

**Conclusión**: ✅ **USO LIBRE EN NCL** - Sin restricciones para entrenamiento, redistribución, uso comercial.

---

## Origen de los Datos (Importante)

| Capa | Origen | Licencia Original |
|-------|--------|-------------------|
| **Textos base (AnCora)** | Periódicos, novelas, textos varios | Diversas (copyright editores/autores) |
| **Anotación UD** | Universidad de Barcelona / Colaboradores UD | CC BY 4.0 (solo anotación) |

**Nota crítica**: La licencia CC BY 4.0 cubre **la anotación UD**, no necesariamente los textos base. Los textos pueden tener copyright de terceros (periódicos, editoriales). Para entrenamiento ML, esto suele considerarse "uso transformativo" (fair use / excepción TDM), pero legalmente es zona gris.

---

## Análisis de Riesgo Legal

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Copyright textos base (periódicos) | Media | Medio | Uso transformativo (entrenamiento parser/ML ≠ redistribución textos) |
| Redistribución textos completos | Baja | Alto | **NO redistribuir textos**, solo modelos/embeddings entrenados |
| Uso comercial modelos entrenados | Baja | Bajo | Modelos son obras derivadas transformativas |

**Recomendación**: ✅ **USO ACEPTABLE PARA ENTRENAMIENTO** - No redistribuir textos raw, solo artefactos entrenados (parsers, embeddings, clasificadores).

---

## Acciones Requeridas para NCL

| Acción | Responsable | Plazo | Estado |
|--------|-------------|-------|--------|
| Descargar AnCora UD v2.13 (CoNLL-U) | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Verificar checksum UD oficial | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Incluir atribución CC BY 4.0 en NOTICE/credits | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Integrar en pipeline Nivel 4 (sintaxis/dependencias) | Ydalgo | Feb 2027 | ⬜ Pendiente |
| Almacenar en `data/raw/AnCora_UD_Spanish/` | Ydalgo | Ene 2027 | ⬜ Pendiente |

---

## Atribución Requerida (CC BY 4.0)

```
AnCora Universal Dependencies Spanish (es_ancora) © 2017-2024
Universitat de Barcelona / Universal Dependencies contributors
Licencia: Creative Commons Attribution 4.0 International (CC BY 4.0)
Fuente: https://universaldependencies.org/treebanks/es_ancora/
```

En formato SPDX para REUSE:
```
SPDX-License-Identifier: CC-BY-4.0
SPDX-FileCopyrightText: 2017-2024 Universitat de Barcelona / Universal Dependencies contributors
```

---

## Integración en Pipeline NCL

| Nivel | Uso | Componente |
|-------|-----|------------|
| **Nivel 4 - Bases Semánticas** | Sintaxis, dependencias, lemas, UPOS/XPOS, NER básico | `src/ncl/linguistics/`, `src/ncl/graph_theory/` |
| **Validación morfológica** | Análisis morfosintáctico de referencia | `src/ncl/linguistics/morphology.py` |
| **Entrenamiento parser** | Datos de oro para parser de dependencias | `src/ncl/models/` (futuro) |
| **Evaluación Nivel 4** | Benchmark sintáctico | `src/ncl/evaluation/` |

---

## Descarga Oficial

| Archivo | URL | Formato | Particiones |
|---------|-----|---------|-------------|
| es_ancora-ud-test.conllu | https://github.com/UniversalDependencies/UD_Spanish-AnCora | CoNLL-U | Test oficial UD |
| es_ancora-ud-dev.conllu | https://github.com/UniversalDependencies/UD_Spanish-AnCora | CoNLL-U | Dev oficial UD |
| es_ancora-ud-train.conllu | https://github.com/UniversalDependencies/UD_Spanish-AnCora | CoNLL-U | Train oficial UD |

Repositorio: https://github.com/UniversalDependencies/UD_Spanish-AnCora

---

## Verificación de Integridad

```bash
# Tras descarga desde UD GitHub (release v2.13)
sha256sum es_ancora-ud-train.conllu es_ancora-ud-dev.conllu es_ancora-ud-test.conllu \
  > AnCora_UD_Spanish.sha256

# Registrar en data/manifests/AnCora_UD_Spanish.manifest.json
```

Hashes oficiales UD v2.13 (verificar en https://github.com/UniversalDependencies/UD_Spanish-AnCora/releases/tag/r2.13):
- train: [hash oficial]
- dev: [hash oficial]  
- test: [hash oficial]

---

## Referencias

- UD Spanish-AnCora: https://universaldependencies.org/treebanks/es_ancora/
- Repositorio GitHub: https://github.com/UniversalDependencies/UD_Spanish-AnCora
- Artículo AnCora: Taulé et al., "AnCora: Multilevel Annotated Corpora for Catalan and Spanish"
- UD Format: https://universaldependencies.org/format.html
- Licencia UD: https://universaldependencies.org/format.html#license

---

*Última actualización: 19-12-2026*
*Estado legal: ✅ **VERDE** - CC BY 4.0 compatible con dual NCL, uso comercial OK*
*Nota: Textos base pueden tener copyright terceros; uso transformativo para ML aceptable*
*Prioridad: **Alta** - Recurso estándar oro para sintaxis/dependencias español*
---

## Actualización 2026-12-19 — Descarga completada

- Descargado `UD_Spanish-AnCora-master.zip` y extraído en `data/raw/AnCora_UD_Spanish/UD_Spanish-AnCora-master/`.
- Archivos: `es_ancora-ud-{train,dev,test}.conllu` + `LICENSE.txt` (CC BY 4.0) + README.
- Estadísticas verificadas: 17.662 oraciones / 580.808 tokens.
- Manifiesto SHA-256: `data/manifests/ancora_ud_es.manifest.json`.
- Estado: ✅ descargado y verificado.
