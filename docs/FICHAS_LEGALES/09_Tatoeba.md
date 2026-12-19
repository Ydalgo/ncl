# Ficha Legal: Tatoeba (frases en español)

## Identificación del Recurso

| Campo | Valor |
|-------|-------|
| **Nombre** | Tatoeba — exportaciones de frases en español (`spa`) |
| **Institución** | Asociación Tatoeba (proyecto comunitario sin ánimo de lucro) |
| **URL Oficial** | https://tatoeba.org/es |
| **Exportaciones** | https://downloads.tatoeba.org/exports/per_language/spa/ |
| **Términos de uso** | https://tatoeba.org/es/terms_of_use |
| **Contacto** | https://tatoeba.org/es/contact (formulario web / GitHub issues) |
| **Versión descargada** | Exportación diaria con fecha 2026-12-19 |
| **Manifiesto** | `data/manifests/tatoeba_es.manifest.json` |
| **Ubicación local** | `data/raw/Tatoeba_ES/` |

---

## Descripción del Corpus

| Aspecto | Detalle |
|---------|---------|
| **Tipo** | Banco de frases multilingüe con traducciones enlazadas |
| **Idioma** | Español (`spa`); enlaces español-inglés (`spa-eng`) |
| **Frases** | 444.524 frases en `spa_sentences.tsv.bz2` |
| **Campos** | `id`, `lang`, `text`; la variante `detailed` añade autor y fecha |
| **Anotación** | Sin anotación morfosintáctica; enlaces de traducción entre frases |
| **Formato** | TSV comprimido en bzip2 |

Archivos descargados: `spa_sentences.tsv.bz2`, `spa_sentences_detailed.tsv.bz2`, `spa-eng_links.tsv.bz2`.

**Excluido**: archivos de **audio** (`spa_audio.tar.bz2`, etc.) y cualquier contribución de audio, que tiene licencias propias distintas a las frases.

---

## Licencia y Condiciones de Uso

| Campo | Estado |
|-------|--------|
| **Licencia declarada** | **CC BY 2.0 FR** (Creative Commons Atribución 2.0 Francia) para las frases |
| **Texto completo** | https://creativecommons.org/licenses/by/2.0/fr/legalcode — copia en `LICENSES/CC-BY-2.0-FR.html` |
| **Permite investigación** | ✅ Sí |
| **Permite entrenamiento ML** | ✅ Sí |
| **Permite redistribución** | ✅ Sí (con atribución) |
| **Permite uso comercial** | ✅ Sí (con atribución) |
| **Requiere atribución** | ✅ Obligatoria a Tatoeba y autores de las frases |

---

## Análisis de Licencia para NCL

| Aspecto | Resultado |
|---------|-----------|
| **Compatible con EUPL-1.2** | ✅ Sí (CC BY permisiva) |
| **Compatible con AGPL-3.0-only** | ✅ Sí |
| **Permite versión comercial** | ✅ Sí |
| **Permite redistribución en modelo** | ✅ Sí (con atribución) |

**Conclusión**: ✅ **VERDE** — frases utilizables en entrenamiento, evaluación y versión comercial con atribución. No mezclar con audio (licencias separadas).

---

## Análisis de Riesgo Legal

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Mezcla con audio de licencia distinta | Baja | Medio | Audio excluido explícitamente; no descargar `*_audio*` |
| Frases con contenido sensible o PII | Baja | Medio | Filtrado básico de calidad/PII antes de entrenar |
| Atribución insuficiente | Baja | Bajo | Citar Tatoeba + enlace de exportación + CC BY 2.0 FR en `SOURCES.md` |

---

## Atribución Requerida

```text
Tatoeba — https://tatoeba.org/ (exportación de frases en español, 2026-12-19)
Frases bajo Creative Commons Attribution 2.0 France (CC BY 2.0 FR).
Autores individuales disponibles en spa_sentences_detailed.tsv.bz2.
Audio excluido (licencias propias).
```

---

## Integración en Pipeline NCL

| Nivel | Uso | Componente |
|-------|-----|------------|
| Nivel 4 — Semántica | Equivalencias semánticas, paráfrasis, traducción | `src/ncl/vector_space/`, `src/ncl/models/` |
| Nivel 5 — Dataset propio | Semillas de pares de paráfrasis y familias adversariales | `scripts/build_semantic_dataset.py` |

---

## Verificación de Integridad

```powershell
python scripts/generate_manifests.py --check --resource tatoeba_es
```

SHA-256 por archivo en `data/manifests/tatoeba_es.manifest.json`.

---

*Última actualización: 19-12-2026*
*Estado legal: ✅ VERDE (CC BY 2.0 FR; audio excluido)*
