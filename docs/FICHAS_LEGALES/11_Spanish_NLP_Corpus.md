# Ficha Legal: Spanish NLP Corpus (Spanish text corpus for NLP/linguistics research)

## Identificación del Recurso

| Campo | Valor |
|-------|-------|
| **Nombre** | Spanish text corpus for NLP/linguistics research |
| **Autor** | Héctor Fabio Cadavid Rengifo |
| **URL Oficial** | https://zenodo.org/records/4319957 |
| **DOI** | 10.5281/zenodo.4319957 |
| **Contacto** | Ver registro Zenodo (sin correo directo en esta ficha) |
| **Versión descargada** | v1 (2009-12-01); `sentences.txt.zip` |
| **Manifiesto** | `data/manifests/spanish_nlp_corpus.manifest.json` |
| **Ubicación local** | `data/raw/Spanish_NLP_Corpus/` |

---

## Descripción del Corpus

| Aspecto | Detalle |
|---------|---------|
| **Tipo** | Corpus de texto extraído de Wikipedia (herramienta de extracción web) |
| **Idioma** | Español |
| **Contenido descargado** | `sentences.txt.zip` (154,8 MB comprimido) → `sentences.txt` (498,6 MB, 6.075.660 líneas) |
| **No descargado** | `raw-data.dat.zip` (223,8 MB, salida cruda de extracción) — opcional, no necesario para v1 |
| **Formato** | Texto plano UTF-8 dentro de ZIP |
| **Uso NCL** | Vocabulario general escrito, frases enciclopédicas, embeddings estáticos |
| **Referencia** | Cadavid Rengifo & Gómez Perdomo (2009), "Web text corpus extraction system for linguistic tasks", Ingeniería e Investigación 29(3): 54-60 |

---

## Licencia y Condiciones de Uso

| Campo | Estado |
|-------|--------|
| **Licencia declarada** | **CC BY 4.0** (Creative Commons Atribución 4.0 Internacional) |
| **Evidencia** | Metadatos Zenodo (`license.id = cc-by-4.0`) |
| **Texto completo** | https://creativecommons.org/licenses/by/4.0/legalcode — copia en `LICENSES/CC-BY-4.0.txt` |
| **Permite investigación** | ✅ Sí |
| **Permite entrenamiento ML** | ✅ Sí |
| **Permite redistribución** | ✅ Sí (con atribución) |
| **Permite uso comercial** | ✅ Sí (con atribución) |
| **Requiere atribución** | ✅ Obligatoria: autor + Zenodo |

---

## Análisis de Licencia para NCL

| Aspecto | Resultado |
|---------|-----------|
| **Compatible con EUPL-1.2** | ✅ Sí (CC BY 4.0) |
| **Compatible con AGPL-3.0-only** | ✅ Sí |
| **Permite versión comercial** | ✅ Sí |
| **Permite redistribución en modelo** | ✅ Sí (con atribución) |

**Conclusión**: ✅ **VERDE** — uso libre en NCL con atribución.

---

## Advertencia sobre derechos de terceros

El corpus se extrajo de **Wikipedia (2009)**. Aunque el registro lo empaqueta como CC BY 4.0, el texto subyacente de Wikipedia está bajo CC BY-SA (y GFDL en contribuciones históricas). Recomendación: añadir **atribución a los contribuidores de Wikipedia** y no redistribuir extractos largos sin ShareAlike; usar para entrenamiento y modelos derivados.

---

## Análisis de Riesgo Legal

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Texto subyacente de Wikipedia (CC BY-SA/GFDL) | Media | Medio | Atribuir también a Wikipedia; no redistribuir textos raw |
| Contenido desactualizado (2009) | Alta | Bajo | Complementar con dump actual de Wikipedia ES cuando se descargue |
| Calidad/duplicados del pipeline de extracción | Media | Medio | Deduplicación y filtrado antes de entrenar |

---

## Atribución Requerida

```text
Spanish text corpus for NLP/linguistics research (2009).
Héctor Fabio Cadavid Rengifo. DOI: 10.5281/zenodo.4319957
Licencia del empaquetado: CC BY 4.0. Fuente: https://zenodo.org/records/4319957
Texto subyacente extraído de Wikipedia (2009) — atribución a contribuidores de Wikipedia.
```

---

## Integración en Pipeline NCL

| Nivel | Uso | Componente |
|-------|-----|------------|
| Nivel 4 — General | Vocabulario general, embeddings estáticos, cobertura léxica | `src/ncl/vector_space/` |
| Evaluación | Verificación de vocabulario fuera de dominio | `src/ncl/evaluation/` |

---

## Verificación de Integridad

```powershell
python scripts/generate_manifests.py --check --resource spanish_nlp_corpus
```

El manifiesto incluye SHA-256 y verificación del MD5 publicado por Zenodo para `sentences.txt.zip`.

---

*Última actualización: 19-12-2026*
*Estado legal: ✅ VERDE (CC BY 4.0; añadir atribución a Wikipedia por el texto subyacente)*
