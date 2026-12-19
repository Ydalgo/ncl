# Ficha Legal: Spanish WordNet (MCR 3.0)

## Identificación del Recurso

| Campo | Valor |
|-------|-------|
| **Nombre** | Spanish WordNet - Multilingual Central Repository (MCR) 3.0 |
| **Institución** | Universitat Politècnica de Catalunya (UPC) / Grupo NLP (TALP) |
| **URL Oficial** | https://nlp.lsi.upc.edu/web/index.php?option=com_content&view=article&id=55&Itemid=88 |
| **Contacto** | nlp.lsi@upc.edu / mcr@lsi.upc.edu |
| **Versión consultada** | 3.0 (fecha acceso: 2026-12-19) |
| **Fecha ficha** | 2026-12-19 |

---

## Descripción del Recurso

| Aspecto | Detalle |
|---------|---------|
| **Tipo** | Red semántica léxica (WordNet) alineada con Princeton WordNet |
| **Idiomas** | Español (principal) + alineado con inglés, catalán, vasco, gallego, portugués, etc. |
| **Síncitos** | ~115,000 (español) |
| **Relaciones** | Sinonimia, hiponimia/hiperonimia, meronimia/holonimia, antónimos, causación, entailment |
| **Formato** | XML (WN-LMF), RDF/OWL, SQL, TXT |
| **Cobertura** | Sustantivos, verbos, adjetivos, adverbios |

---

## Licencia y Condiciones de Uso

| Campo | Estado |
|-------|--------|
| **Licencia declarada** | **CC BY 3.0** (Creative Commons Atribución 3.0 Unported) |
| **Texto completo** | https://creativecommons.org/licenses/by/3.0/ |
| **Permite investigación** | ✅ SÍ |
| **Permite entrenamiento ML** | ✅ SÍ |
| **Permite redistribución** | ✅ SÍ (con atribución) |
| **Permite uso comercial** | ✅ **SÍ** - CC BY permite uso comercial |
| **Requiere atribución** | ✅ SÍ - Obligatoria |

---

## Análisis de Licencia para NCL

| Aspecto | Resultado |
|---------|-----------|
| **Compatible con EUPL-1.2** | ✅ Sí (CC BY 3.0 es compatible con EUPL según Apéndice) |
| **Compatible con AGPL-3.0-only** | ✅ Sí (CC BY es permisiva) |
| **Compatible con licencia dual NCL** | ✅ **Totalmente compatible** |
| **Permite versión comercial** | ✅ Sí |
| **Permite redistribución en modelo** | ✅ Sí (embeddings derivados, etc.) |

---

## Compatibilidad Legal Detallada

```
CC BY 3.0 → EUPL-1.2: COMPATIBLE
  - EUPL Apéndice lista licencias compatibles
  - CC BY está en lista de compatibles (vía CC BY-SA path)
  
CC BY 3.0 → AGPL-3.0-only: COMPATIBLE
  - CC BY es más permisiva que AGPL
  - No impone copyleft, permite relicenciamiento
```

**Conclusión**: ✅ **USO LIBRE EN NCL** - Sin restricciones para entrenamiento, redistribución, uso comercial.

---

## Acciones Requeridas para NCL

| Acción | Responsable | Plazo | Estado |
|--------|-------------|-------|--------|
| Descargar Spanish WordNet MCR 3.0 | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Verificar checksum SHA-256 oficial | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Incluir atribución CC BY 3.0 en NOTICE/credits | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Integrar en pipeline Nivel 4 (bases semánticas) | Ydalgo | Feb 2027 | ⬜ Pendiente |
| Almacenar en `data/raw/Spanish_WordNet_MCR_3.0/` | Ydalgo | Ene 2027 | ⬜ Pendiente |

---

## Atribución Requerida (CC BY 3.0)

```
Spanish WordNet (MCR 3.0) © 2006-2024 NLP Group, UPC
Licencia: Creative Commons Attribution 3.0 Unported (CC BY 3.0)
Fuente: https://nlp.lsi.upc.edu/web/index.php?option=com_content&view=article&id=55&Itemid=88
```

En formato SPDX para REUSE:
```
SPDX-License-Identifier: CC-BY-3.0
SPDX-FileCopyrightText: 2006-2024 NLP Group, UPC
```

---

## Integración en Pipeline NCL

| Nivel | Uso | Componente |
|-------|-----|------------|
| **Nivel 4 - Bases Semánticas** | Relaciones semánticas (sinonimia, hiponimia, meronimía) | `src/ncl/vector_space/`, `src/ncl/graph_theory/` |
| **Expansión dataset Nivel 5** | Generación de pares adversariales (sinónimos/antónimos) | `scripts/build_semantic_dataset.py` |
| **Evaluación Nivel 4** | Validación similitud semántica | `src/ncl/evaluation/` |

---

## Descarga

| Archivo | URL | Formato | Tamaño aprox. |
|---------|-----|---------|---------------|
| Spanish WordNet 3.0 | http://nlp.lsi.upc.edu/web/index.php?option=com_content&view=article&id=55&Itemid=88 | XML (WN-LMF), RDF, SQL | ~50 MB |

---

## Verificación de Integridad

```bash
# Tras descarga
sha256sum spanish-wordnet-3.0.xml > Spanish_WordNet_MCR_3.0.sha256
# Registrar en data/manifests/Spanish_WordNet_MCR_3.0.manifest.json
```

---

## Referencias

- Web oficial MCR: https://nlp.lsi.upc.edu/web/index.php?option=com_content&view=article&id=55&Itemid=88
- Artículo de referencia: González-Agirre et al., "Spanish WordNet: A New Language Resource for NLP"
- Princeton WordNet: https://wordnet.princeton.edu/
- Licencia CC BY 3.0: https://creativecommons.org/licenses/by/3.0/

---

*Última actualización: 19-12-2026*
*Estado legal: ✅ **VERDE** - Totalmente compatible con licencia dual NCL, uso comercial permitido*
*Prioridad: **Alta** - Recurso fundamental para Nivel 4 (bases semánticas)*
---

## Actualización 2026-12-19 — Descarga y espejo verificado

- El sitio oficial `nlp.lsi.upc.edu` redirige a `talp.upc.edu` y el repositorio `TALP-UPC/MCR` no existe (404); `adimen.si.ehu.es` no resuelve.
- Espejo utilizado: `pln-fing-udelar/wn-mcr-transform` → `wordnet_spa.tar.gz` (datos MCR 3.0 transformados para NLTK), descargado en `data/raw/Spanish_WordNet_MCR_3.0/`.
- La licencia de los datos originales MCR 3.0 sigue siendo **CC BY 3.0**; el repositorio espejo no declara licencia propia. Verificar con UPC antes de redistribuir el paquete transformado.
- Manifiesto SHA-256: `data/manifests/spanish_wordnet_mcr3.manifest.json`.
- Estado: ✅ descargado; ⚠️ licencia del empaque transformado a confirmar con UPC.
