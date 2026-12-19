# SOURCES — Catálogo de recursos de datos de NCL

Catálogo detallado de recursos lingüísticos, licencias, autores, URLs y manifiestos SHA-256.

## Recursos abiertos (selección curada v1.0)

| # | Recurso | Licencia | Nivel | Autores / entidad | URL fuente | Versión / acceso | Ruta lógica | Ruta local | Manifiesto SHA-256 | Estado |
|---|---------|----------|-------|-------------------|------------|------------------|-------------|------------|--------------------|--------|
| 1 | Spanish WordNet MCR 3.0 | CC BY 3.0 | 4 | TALP-UPC / MCR 3.0; transformación NLTK `pln-fing-udelar` | https://github.com/pln-fing-udelar/wn-mcr-transform | Espejo MCR 3.0 (2022-10-10) | `dataset/lexical/spanish_wordnet/` | `data/raw/Spanish_WordNet_MCR_3.0/` | `spanish_wordnet_mcr3.manifest.json` | ✅ Descargado (2 archivos, 6,58 MB) |
| 2 | AnCora UD Spanish (`es_ancora`) | CC BY 4.0 | 4 | Universitat de Barcelona / CLT / UD contributors | https://github.com/UniversalDependencies/UD_Spanish-AnCora | Snapshot master 2026-12-19 | `dataset/syntax/ancora/` | `data/raw/AnCora_UD_Spanish/` | `ancora_ud_es.manifest.json` | ✅ Descargado (17.662 oraciones / 580.808 tokens) |
| 3 | Spanish GSD UD (`es_gsd`) | CC BY-SA 4.0 | 4 | UD contributors (origen Google UD) | https://github.com/UniversalDependencies/UD_Spanish-GSD | Snapshot master 2026-12-19 | `dataset/syntax/spanish_gsd/` | `data/raw/Spanish_GSD_UD/` | `spanish_gsd_ud.manifest.json` | ✅ Descargado (16.013 oraciones / 440.184 tokens) |
| 4 | Spanish PUD UD (`es_pud`) | CC BY-SA 3.0 | 4 | UD contributors (CoNLL 2017 PUD) | https://github.com/UniversalDependencies/UD_Spanish-PUD | Snapshot master 2026-12-19 | `dataset/syntax/spanish_pud/` | `data/raw/Spanish_PUD_UD/` | `spanish_pud_ud.manifest.json` | ✅ Descargado (1.000 oraciones / 23.750 tokens) |
| 5 | Tatoeba ES (frases + enlaces spa-eng) | CC BY 2.0 FR | 4 | Tatoeba contributors | https://downloads.tatoeba.org/exports/per_language/spa/ | Export 2026-12-19 (audio excluido) | `dataset/sentences/tatoeba/` | `data/raw/Tatoeba_ES/` | `tatoeba_es.manifest.json` | ✅ Descargado (444.524 frases) |
| 6 | TDX Thesis Spanish Corpus | CC BY 4.0 | 4 | Petrea, de Gibert Bonet, Rodriguez-Penagos, Villegas (SEDIA, 2022) | https://zenodo.org/records/7313149 (DOI 10.5281/zenodo.7313149) | v1 (2022-10-26) | `dataset/academic/tdx/` | `data/raw/TDX_Thesis_Spanish_Corpus/` | `tdx_thesis_es.manifest.json` | ✅ Descargado (248,7M tokens / 8,16M oraciones) |
| 7 | Spanish NLP Corpus (Wiki 2009) | CC BY 4.0 | 4 | Héctor Fabio Cadavid Rengifo | https://zenodo.org/records/4319957 (DOI 10.5281/zenodo.4319957) | v1 (2009-12-01) | `dataset/general/spanish_nlp_corpus/` | `data/raw/Spanish_NLP_Corpus/` | `spanish_nlp_corpus.manifest.json` | ✅ Descargado (`sentences.txt`, 498,6 MB) |
| 8 | Wikipedia ES dump (`eswiki`) | CC BY-SA 4.0 (+GFDL) | 4 | Wikimedia Foundation / contribuidores | https://dumps.wikimedia.org/eswiki/latest/ | Muestra multistream lote 1 (`p1p159400`, dump 2026-12-02) | `dataset/general/wikipedia/` | `data/raw/Wikipedia_ES/` | `wikipedia_es.manifest.json` | ✅ Descargado (muestra lote 1: 2 archivos, 323,4 MB, 70.084 entradas de índice) |

## Recursos condicionados o restringidos

| Recurso | Licencia | Nivel | Motivo / acción | Ficha legal |
|---------|----------|-------|-----------------|-------------|
| ESLORA | CC BY-NC 4.0 | 2 | Solo investigación; pipeline separado. Formulario https://eslora.usc.es/download | `docs/FICHAS_LEGALES/02_ESLORA.md` |
| CORMA | Other (Open) Zenodo | 2 | Precaución; contactar autores vía Zenodo antes de entrenar/redistribuir | `docs/FICHAS_LEGALES/01_CORMA.md` |
| CORPES XXI | Propietaria RAE | 1 | Acceso restringido; negociar licencia con RAE | `docs/FICHAS_LEGALES/03_CORPES_XXI.md` |
| CORLEC | Revisar | 2 | Contactar UAM | — |
| EvalEs | Variable por subtarea | 4 | Solo evaluación; auditar cada subtarea | `docs/FICHAS_LEGALES/06_EvalEs.md` |
| CEDEL2 | CC BY-NC-ND 3.0 ES | 2 | Excluido v1.0 (sin derivados ni comercial) | — |
| esCorpius / esCorpiusDialog | CC BY-NC-ND 4.0 / CC BY 4.0 parcial | 2-3 | esCorpius excluido; solo metadatos CC BY de esCorpiusDialog | — |
| Audio Tatoeba | Licencias propias | 4 | Excluido (solo frases) | `docs/FICHAS_LEGALES/09_Tatoeba.md` |

## Dataset semántico propio

| Versión | Ubicación | Contenido | Manifiesto | Estado |
|---------|-----------|-----------|------------|--------|
| v0.2.0 | `data/processed/semantic_v0.2/` | 560 ejemplos, 185 familias, 14 clases `intent_group`; train=325 / val=58 / test=83 / transfer=49 / blind=45 | `manifest.json` (SHA-256 por partición) | Etiquetas rule-labeled; pendiente anotación humana |

Verificación: `python scripts/build_semantic_v02.py --verify` · Generación determinista: `python scripts/build_semantic_v02.py` · Baseline E001 v0.2: `experiments/E001_baselines_v02/README.md`.

## Metadatos mínimos por registro (dataset propio)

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

## Verificación de integridad

```powershell
# Recalcular todos los SHA-256 y comparar con los manifiestos
python scripts/generate_manifests.py --check
# Regenerar manifiestos e índice
python scripts/generate_manifests.py
# Verificar hashes y ausencia de fuga del dataset semántico v0.2
python scripts/build_semantic_v02.py --verify
```

## Notas legales

- Licencia del código y dataset propio NCL: `EUPL-1.2 OR AGPL-3.0-only`.
- Corpus raw nunca se versiona en git (`data/raw/` ignorado); solo `data/manifests/`, `dataset/README.md` y `dataset/SOURCES.md`.
- `dataset/licenses/` equivale a `LICENSES/` en la raíz (Windows no distingue mayúsculas); los textos CC están en `LICENSES/`.
- Contacto: https://github.com/Ydalgo — no usar direcciones de correo no verificadas.
