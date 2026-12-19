# Ficha Legal: Wikipedia en Español (eswiki dumps)

## Identificación del Recurso

| Campo | Valor |
|-------|-------|
| **Nombre** | Wikipedia en español — dumps oficiales (`eswiki`) |
| **Institución** | Wikimedia Foundation / comunidad de Wikipedia en español |
| **URL Oficial** | https://dumps.wikimedia.org/eswiki/latest/ |
| **Política de licencias** | https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use |
| **Contacto** | https://www.mediawiki.org/wiki/Communication (sin correo directo) |
| **Versión** | `eswiki-latest` multistream lote 1 (`p1p159400`, dump 2026-12-02) |
| **Estado** | ✅ **Muestra parcial descargada y verificada** — 2 archivos, 323.419.235 bytes, 70.084 entradas de índice |
| **Ubicación** | `data/raw/Wikipedia_ES/` → lógico `dataset/general/wikipedia/` |

---

## Descripción del Recurso

| Aspecto | Detalle |
|---------|---------|
| **Tipo** | Enciclopedia colaborativa; volcado XML con historial/revisiones |
| **Idioma** | Español |
| **Formato** | XML (pages-articles / multistream), disponibles también en `bz2` |
| **Contenido útil NCL** | Texto plano enciclopédico: vocabulario general, definiciones, terminología |
| **Tamaño** | Muestra lote 1: 322,8 MB XML bz2 + 0,62 MB índice bz2 (dump completo multi-GB no descargado) |
| **Licencia del texto** | **CC BY-SA 4.0** (desde junio 2023) + GFDL para contenido antiguo según términos |

---

## Licencia y Condiciones de Uso

| Campo | Estado |
|-------|--------|
| **Licencia declarada** | **CC BY-SA 4.0** para el texto; GFDL para contribuciones históricas |
| **Texto completo** | https://creativecommons.org/licenses/by-sa/4.0/legalcode — copia en `LICENSES/CC-BY-SA-4.0.txt` |
| **Permite investigación** | ✅ Sí |
| **Permite entrenamiento ML** | ✅ Sí |
| **Permite redistribución** | ✅ Sí (con atribución + ShareAlike + historia de autores) |
| **Permite uso comercial** | ✅ Sí (respetando ShareAlike) |
| **Atribución** | Obligatoria a Wikipedia y contribuidores; en obras derivadas indicar licencia y enlace |

---

## Análisis de Licencia para NCL

| Aspecto | Resultado |
|---------|-----------|
| **Compatible con AGPL-3.0-only** | ✅ Sí |
| **Compatible con EUPL-1.2** | ⚠️ **Verificar** — CC BY-SA 4.0 no está listada automáticamente en el apéndice EUPL 1.2 |
| **Permite versión comercial** | ✅ Sí (con ShareAlike) |
| **Riesgo de contaminación ShareAlike** | ⚠️ Medio — no redistribuir extractos derivados sin licencia compatible |

**Conclusión**: ✅ **VERDE para investigación/entrenamiento privado**. Para redistribución de texto derivado, cumplir CC BY-SA 4.0. Mantener los textos en `data/raw/` (nunca en git) y publicar únicamente modelos/agregados.

---

## Análisis de Riesgo Legal

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Atribución incompleta a más de 100 autores por página | Media | Medio | Citación general a "Wikipedia, La Enciclopedia Libre — contribuidores" + URL + licencia en `SOURCES.md`; para derivados grandes usar historial del dump |
| Contenido biográfico/PPD (datos personales) | Media | Medio | Filtrar/reducir datos personales en NLP; no reutilizar con fines de perfilado |
| ShareAlike 4.0 en derivados | Media | Medio | Pipeline comercial separado; no incorporar extractos literales a código propietario |

---

## Atribución Requerida

```text
Wikipedia en español — https://es.wikipedia.org/
Texto disponible bajo Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)
y GFDL en contribuciones históricas. Contribuidores de Wikipedia, Wikimedia Foundation.
```

---

## Plan de Descarga (Fase 0)

1. ✅ Opción A (ligera, ejecutada): muestra del dump multistream lote 1 → `data/raw/Wikipedia_ES/`:
   - `eswiki-latest-pages-articles-multistream1.xml-p1p159400.bz2` (322.796.308 bytes; prefijo XML MediaWiki 0.11 validado, `p1`–`p159400`).
   - `eswiki-latest-pages-articles-multistream-index1.txt-p1p159400.bz2` (622.927 bytes; 70.084 entradas de índice).
2. Opción B (completa, no ejecutada): `eswiki-latest-pages-articles.xml.bz2` (~multi-GB) → `data/raw/Wikipedia_ES/`.
3. ✅ SHA-256 registrado en `data/manifests/wikipedia_es.manifest.json` con `scripts/generate_manifests.py`.

---

## Verificación de Integridad

Registrada en `data/manifests/wikipedia_es.manifest.json` (2026-12-19) y verificable con
`python scripts/generate_manifests.py --check --resource wikipedia_es`:

- XML multistream 1: SHA-256 `d0a11f7a69c84d8ff5803dfbc0f55245c67f2433e13233febe324b31f4a24d1d` (322.796.308 bytes).
- Índice 1: SHA-256 `59a4ce764710e73d1e1f4bd35b5113a565a50727a06e333b7baefe59b9b7778b` (622.927 bytes).
- Índice global `data/manifests/INDEX.json`: 8 recursos, 27 archivos, 2.183.075.749 bytes.

---

*Última actualización: 19-12-2026*
*Estado legal: ✅ VERDE (CC BY-SA 4.0 + GFDL); muestra parcial lote 1 descargada, hasheada y verificada*
