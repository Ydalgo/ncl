# Ficha Legal: Spanish PUD (Universal Dependencies, es_pud)

## Identificación del Recurso

| Campo | Valor |
|-------|-------|
| **Nombre** | Spanish PUD — Parallel Universal Dependencies (es_pud) |
| **Institución** | Universal Dependencies contributors (CoNLL 2017 Shared Task, PUD) |
| **URL Oficial** | https://universaldependencies.org/treebanks/es_pud/ |
| **Repositorio** | https://github.com/UniversalDependencies/UD_Spanish-PUD |
| **Contacto** | Issues del repositorio en GitHub (sin correo directo) |
| **Versión descargada** | Snapshot rama `master` (fecha acceso: 2026-12-19) |
| **Manifiesto** | `data/manifests/spanish_pud_ud.manifest.json` |
| **Ubicación local** | `data/raw/Spanish_PUD_UD/` |

---

## Descripción del Corpus

| Aspecto | Detalle |
|---------|---------|
| **Tipo** | Treebank paralelo (1.000 oraciones alineadas con otros idiomas) |
| **Idioma** | Español |
| **Oraciones / tokens** | 1.000 oraciones / 23.750 tokens (solo test) |
| **Dominios** | Noticias (750) y Wikipedia (250) |
| **Anotación** | UPOS, XPOS, Feats, HEAD, DEPREL, lemas |
| **Formato** | CoNLL-U (`es_pud-ud-test.conllu`) |

**Nota**: Todo el treebank está etiquetado como `test`. Si se usa para entrenar, emplear validación cruzada de 10 pliegues (según README oficial).

---

## Licencia y Condiciones de Uso

| Campo | Estado |
|-------|--------|
| **Licencia declarada** | **CC BY-SA 3.0** (Creative Commons Atribución-CompartirIgual 3.0) |
| **Evidencia** | `LICENSE.txt` del repositorio: texto de CC BY-SA 3.0 |
| **Texto completo** | https://creativecommons.org/licenses/by-sa/3.0/legalcode — copia en `LICENSES/CC-BY-SA-3.0.txt` |
| **Permite investigación** | ✅ Sí |
| **Permite entrenamiento ML** | ✅ Sí |
| **Permite redistribución** | ✅ Sí (con atribución + ShareAlike) |
| **Permite uso comercial** | ✅ Sí (con atribución + ShareAlike) |
| **Requiere atribución** | ✅ Obligatoria |

---

## Análisis de Licencia para NCL

| Aspecto | Resultado |
|---------|-----------|
| **Compatible con EUPL-1.2** | ✅ Sí — CC BY-SA 3.0 figura en el apéndice de licencias compatibles de EUPL-1.2 |
| **Compatible con AGPL-3.0-only** | ✅ Sí (ShareAlike compatible con copyleft GPL) |
| **Permite versión comercial** | ✅ Sí (con ShareAlike) |
| **Permite redistribución de textos raw** | ✅ Con atribución y ShareAlike 3.0 |

**Conclusión**: ✅ **VERDE** — utilizable en NCL (investigación y comercial) manteniendo atribución y ShareAlike en obras derivadas.

---

## Análisis de Riesgo Legal

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Traducciones automáticas/profesionales con derechos de terceros | Baja | Medio | No redistribuir textos raw; usar como benchmark |
| Confusión con `es_gsd`/`es_ancora` en atribución | Baja | Bajo | Citar recurso exacto (`es_pud`) en `SOURCES.md` |
| Tamaño reducido (1.000 oraciones) | Alta | Bajo | Usar como validación cross-domain, no como corpus principal |

---

## Atribución Requerida

```text
Spanish PUD — Parallel Universal Dependencies (es_pud)
Universal Dependencies contributors (CoNLL 2017 Shared Task)
Licencia: Creative Commons Attribution-ShareAlike 3.0 (CC BY-SA 3.0)
Fuente: https://github.com/UniversalDependencies/UD_Spanish-PUD
```

---

## Integración en Pipeline NCL

| Nivel | Uso | Componente |
|-------|-----|------------|
| Nivel 4 — Sintaxis | Validación cross-domain (noticias + Wikipedia) | `src/ncl/linguistics/`, `src/ncl/evaluation/` |
| Benchmark | Evaluación de generalización sintáctica | `src/ncl/evaluation/` |

---

## Verificación de Integridad

```powershell
python scripts/generate_manifests.py --check --resource spanish_pud_ud
```

SHA-256 por archivo en `data/manifests/spanish_pud_ud.manifest.json`.

---

*Última actualización: 19-12-2026*
*Estado legal: ✅ VERDE (CC BY-SA 3.0 compatible con EUPL-1.2 y AGPL-3.0)*
