# Ficha Legal: TDX Thesis Spanish Corpus

## Identificación del Recurso

| Campo | Valor |
|-------|-------|
| **Nombre** | TDX Thesis Spanish Corpus |
| **Autores** | Paul Andrei Petrea; Ona de Gibert Bonet; Carlos Gerardo Rodriguez-Penagos; Marta Villegas (SEDIA, 2022) |
| **Institución** | Secretaría de Estado de Digitalización e Inteligencia Artificial (SEDIA) / Barcelona Supercomputing Center (BSC) |
| **URL Oficial** | https://zenodo.org/records/7313149 |
| **DOI** | 10.5281/zenodo.7313149 |
| **Contacto** | Ver metadatos/README del registro Zenodo (sin correo directo en esta ficha) |
| **Versión descargada** | v1 (2022-10-26), archivo `tdx_es.txt` (README oficial disponible en el registro Zenodo) |
| **Manifiesto** | `data/manifests/tdx_thesis_es.manifest.json` |
| **Ubicación local** | `data/raw/TDX_Thesis_Spanish_Corpus/` |

---

## Descripción del Corpus

| Aspecto | Detalle |
|---------|---------|
| **Tipo** | Corpus de texto limpio extraído de tesis doctorales abiertas de `tdx.cat` |
| **Idioma** | Español |
| **Volumen** | 248.676.517 tokens · 8.156.059 oraciones · 9.790 documentos |
| **Formato** | Texto plano UTF-8 (`tdx_es.txt`, 1,59 GB); documentos separados por línea. El README oficial no se copia localmente para no introducir correos personales en el workspace |
| **Preprocesado** | Limpieza y deduplicación con pipeline Corpus-Cleaner |
| **Uso NCL** | Terminología académica especializada, vocabulario formal, dominio científico |

---

## Licencia y Condiciones de Uso

| Campo | Estado |
|-------|--------|
| **Licencia declarada** | **CC BY 4.0** (Creative Commons Atribución 4.0 Internacional) |
| **Evidencia** | Metadatos Zenodo (`license.id = cc-by-4.0`) y README: "We license the actual packaging of these data under a Attribution 4.0 International License" |
| **Texto completo** | https://creativecommons.org/licenses/by/4.0/legalcode — copia en `LICENSES/CC-BY-4.0.txt` |
| **Permite investigación** | ✅ Sí |
| **Permite entrenamiento ML** | ✅ Sí |
| **Permite redistribución** | ✅ Sí (con atribución) |
| **Permite uso comercial** | ✅ Sí (con atribución) |
| **Requiere atribución** | ✅ Obligatoria: SEDIA (2022) + autores |

---

## Análisis de Licencia para NCL

| Aspecto | Resultado |
|---------|-----------|
| **Compatible con EUPL-1.2** | ✅ Sí (CC BY 4.0 figura en apéndice de compatibilidad EUPL) |
| **Compatible con AGPL-3.0-only** | ✅ Sí |
| **Permite versión comercial** | ✅ Sí |
| **Permite redistribución en modelo** | ✅ Sí (con atribución) |

**Conclusión**: ✅ **VERDE** — uso libre en NCL con atribución.

---

## Advertencia sobre derechos de terceros

La licencia CC BY 4.0 cubre el **empaquetado** del corpus. Las tesis originales alojadas en TDX pueden tener derechos de autor de sus autores y universidades. Para NCL: usar el corpus para entrenamiento/extracción de patrones y **no redistribuir `tdx_es.txt` ni extractos largos**; en caso de duda, solicitar confirmación a los curadores.

---

## Análisis de Riesgo Legal

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Copyright de tesis subyacentes | Media | Medio | No redistribuir textos raw; publicar solo modelos/estadísticas |
| Tamaño (1,59 GB) en git | Alta | Alto | `data/raw/` está en `.gitignore`; solo se versionan manifiestos SHA-256 |
| Atribución incompleta | Baja | Bajo | Citar SEDIA 2022 + DOI en `SOURCES.md`/`CREDITS.md` |

---

## Atribución Requerida

```text
TDX Thesis Spanish Corpus (2022). Petrea, P. A.; de Gibert Bonet, O.;
Rodriguez-Penagos, C. G.; Villegas, M. Secretaría de Estado de Digitalización
e Inteligencia Artificial (SEDIA). DOI: 10.5281/zenodo.7313149
Licencia: CC BY 4.0. Fuente: https://zenodo.org/records/7313149
```

---

## Integración en Pipeline NCL

| Nivel | Uso | Componente |
|-------|-----|------------|
| Nivel 4 — General/Académico | Vocabulario formal, terminología, embeddings estáticos | `src/ncl/vector_space/`, `src/ncl/models/` |
| Evaluación | Dominio académico fuera de conversación | `src/ncl/evaluation/` |

---

## Verificación de Integridad

```powershell
python scripts/generate_manifests.py --check --resource tdx_thesis_es
```

El manifiesto incluye SHA-256 por archivo y verificación del MD5 publicado por Zenodo.

---

*Última actualización: 19-12-2026*
*Estado legal: ✅ VERDE (CC BY 4.0; no redistribuir textos raw por derechos de terceros)*
