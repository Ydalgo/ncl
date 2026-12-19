# Ficha Legal: Spanish GSD (Universal Dependencies, es_gsd)

## Identificación del Recurso

| Campo | Valor |
|-------|-------|
| **Nombre** | Spanish GSD — Universal Dependencies (es_gsd) |
| **Institución** | Universal Dependencies contributors (origen: Google Universal Dependency Treebank) |
| **URL Oficial** | https://universaldependencies.org/treebanks/es_gsd/ |
| **Repositorio** | https://github.com/UniversalDependencies/UD_Spanish-GSD |
| **Contacto** | Issues del repositorio en GitHub (sin correo directo) |
| **Versión descargada** | Snapshot rama `master` (fecha acceso: 2026-12-19) |
| **Manifiesto** | `data/manifests/spanish_gsd_ud.manifest.json` |
| **Ubicación local** | `data/raw/Spanish_GSD_UD/` |

---

## Descripción del Corpus

| Aspecto | Detalle |
|---------|---------|
| **Tipo** | Treebank morfosintáctico (Universal Dependencies) |
| **Idioma** | Español |
| **Oraciones / tokens** | 16.013 oraciones / 440.184 tokens (train 14.186 / dev 1.400 / test 427) |
| **Anotación** | UPOS, XPOS, Feats, HEAD, DEPREL, lemas |
| **Formato** | CoNLL-U |
| **Origen** | Traducción y conversión de noticias, blogs y reseñas (dominio mixto) |

Archivos descargados: `es_gsd-ud-train.conllu`, `es_gsd-ud-dev.conllu`, `es_gsd-ud-test.conllu`, `LICENSE.txt`, `README.md`.

---

## Licencia y Condiciones de Uso

| Campo | Estado |
|-------|--------|
| **Licencia declarada** | **CC BY-SA 4.0** (Creative Commons Atribución-CompartirIgual 4.0 Internacional) |
| **Evidencia** | `LICENSE.txt` del repositorio: "Creative Commons License Attribution-ShareAlike 4.0 International" |
| **Texto completo** | https://creativecommons.org/licenses/by-sa/4.0/legalcode — copia en `LICENSES/CC-BY-SA-4.0.txt` |
| **Permite investigación** | ✅ Sí |
| **Permite entrenamiento ML** | ✅ Sí |
| **Permite redistribución** | ✅ Sí (con atribución + ShareAlike) |
| **Permite uso comercial** | ✅ Sí (con atribución + ShareAlike) |
| **Requiere atribución** | ✅ Obligatoria |

---

## Análisis de Licencia para NCL

| Aspecto | Resultado |
|---------|-----------|
| **Compatible con AGPL-3.0-only** | ✅ Sí (permisiva con ShareAlike compatible con GPL) |
| **Compatible con EUPL-1.2** | ⚠️ **Verificar** — CC BY-SA 4.0 no figura en el apéndice de compatibilidad de EUPL-1.2 (sí SA 3.0) |
| **Permite versión comercial** | ✅ Sí (respetando ShareAlike) |
| **Permite redistribución de textos raw** | ✅ Con atribución y ShareAlike |

**Conclusión**: ✅ **VERDE para entrenamiento** en el dataset privado. Si se distribuyen obras derivadas que incorporan el treebank, hacerlo bajo CC BY-SA 4.0 (o licencia compatible) y mantener separado del pipeline comercial propietario si no se puede cumplir ShareAlike.

---

## Análisis de Riesgo Legal

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Incompatibilidad ShareAlike 4.0 con EUPL-1.2 | Media | Medio | No mezclar obras derivadas directas en el mismo paquete; usar como dato de entrenamiento y publicar solo modelos/estadísticas |
| Origen de textos base (medios digitales) | Baja | Medio | No redistribuir textos raw; usar anotación con fines de investigación |
| Falta de atribución | Baja | Bajo | Incluir atribución en `NOTICE`/`CREDITS.md` y `dataset/SOURCES.md` |

---

## Atribución Requerida

```text
Spanish GSD Universal Dependencies (es_gsd)
Universal Dependencies contributors (origen Google Universal Dependency Treebank)
Licencia: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)
Fuente: https://github.com/UniversalDependencies/UD_Spanish-GSD
```

---

## Integración en Pipeline NCL

| Nivel | Uso | Componente |
|-------|-----|------------|
| Nivel 4 — Sintaxis | Validación sintáctica, dependencias cross-domain | `src/ncl/linguistics/`, `src/ncl/graph_theory/` |
| Evaluación | Benchmark sintáctico complementario a AnCora | `src/ncl/evaluation/` |

---

## Verificación de Integridad

```powershell
python scripts/generate_manifests.py --check --resource spanish_gsd_ud
```

SHA-256 por archivo en `data/manifests/spanish_gsd_ud.manifest.json`.

---

*Última actualización: 19-12-2026*
*Estado legal: ✅ VERDE (CC BY-SA 4.0; verificar compatibilidad ShareAlike 4.0 antes de redistribuir derivados)*
