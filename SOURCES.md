# SOURCES — Catálogo de fuentes de datos de NCL

> **Actualizado**: 2026-12-19 · Detalle completo en `dataset/SOURCES.md`, `docs/INVENTARIO_DATASETS.md` y `docs/FICHAS_LEGALES/`.
> **Trazabilidad**: cada recurso descargado tiene manifiesto SHA-256 en `data/manifests/` (índice: `data/manifests/INDEX.json`).

## Recursos abiertos (selección curada v1.0)

| Recurso | Licencia | Autor / entidad | Fuente | Versión / acceso | Ubicación local | Manifiesto |
|---------|----------|-----------------|--------|------------------|-----------------|------------|
| Spanish WordNet MCR 3.0 | CC BY 3.0 | TALP-UPC / MCR 3.0 (espejo NLTK: pln-fing-udelar) | https://github.com/pln-fing-udelar/wn-mcr-transform | Espejo MCR 3.0 (2022-10-10) | `data/raw/Spanish_WordNet_MCR_3.0/` | `spanish_wordnet_mcr3.manifest.json` |
| AnCora UD Spanish (`es_ancora`) | CC BY 4.0 | Universitat de Barcelona / CLT / UD contributors | https://github.com/UniversalDependencies/UD_Spanish-AnCora | Snapshot master 2026-12-19 | `data/raw/AnCora_UD_Spanish/` | `ancora_ud_es.manifest.json` |
| Spanish GSD UD (`es_gsd`) | CC BY-SA 4.0 | UD contributors (origen Google UD) | https://github.com/UniversalDependencies/UD_Spanish-GSD | Snapshot master 2026-12-19 | `data/raw/Spanish_GSD_UD/` | `spanish_gsd_ud.manifest.json` |
| Spanish PUD UD (`es_pud`) | CC BY-SA 3.0 | UD contributors (CoNLL 2017 PUD) | https://github.com/UniversalDependencies/UD_Spanish-PUD | Snapshot master 2026-12-19 | `data/raw/Spanish_PUD_UD/` | `spanish_pud_ud.manifest.json` |
| Tatoeba ES (frases + enlaces spa-eng) | CC BY 2.0 FR | Tatoeba contributors | https://downloads.tatoeba.org/exports/per_language/spa/ | Export 2026-12-19 (audio excluido) | `data/raw/Tatoeba_ES/` | `tatoeba_es.manifest.json` |
| TDX Thesis Spanish Corpus | CC BY 4.0 | Petrea, de Gibert Bonet, Rodriguez-Penagos, Villegas (SEDIA) | https://zenodo.org/records/7313149 (DOI 10.5281/zenodo.7313149) | v1 2022-10-26 | `data/raw/TDX_Thesis_Spanish_Corpus/` | `tdx_thesis_es.manifest.json` |
| Spanish NLP Corpus (Wiki 2009) | CC BY 4.0 | Héctor Fabio Cadavid Rengifo | https://zenodo.org/records/4319957 (DOI 10.5281/zenodo.4319957) | v1 2009-12-01 | `data/raw/Spanish_NLP_Corpus/` | `spanish_nlp_corpus.manifest.json` |
| Wikipedia ES dump (`eswiki`) | CC BY-SA 4.0 (+GFDL) | Wikimedia Foundation / contribuidores | https://dumps.wikimedia.org/eswiki/latest/ | Muestra multistream lote 1 (`p1p159400`, dump 2026-12-02) | `data/raw/Wikipedia_ES/` | `wikipedia_es.manifest.json` |

## Recursos condicionados / restringidos (no descargados en v1.0)

| Recurso | Licencia | Motivo / acción |
|---------|----------|-----------------|
| ESLORA | CC BY-NC 4.0 | Solo investigación; pipeline separado. Formulario: https://eslora.usc.es/download |
| CORMA | Other (Open) Zenodo | Precaución; contactar autores vía Zenodo antes de entrenar/redistribuir |
| CORPES XXI | Propietaria RAE | Acceso restringido; negociar licencia con RAE |
| CORLEC | Revisar | Contactar UAM |
| EvalEs | Variable por subtarea | Solo evaluación; auditar cada subtarea |
| CEDEL2 / esCorpius / audio Tatoeba | CC BY-NC-ND / licencias propias | Excluidos de NCL v1.0 |

## Licencias

- Código y dataset propio NCL: `EUPL-1.2 OR AGPL-3.0-only`.
- Textos de terceros: `LICENSES/` (CC BY 3.0, CC BY 4.0, CC BY-SA 3.0, CC BY-SA 4.0, CC BY-NC 4.0, CC BY-NC-SA 4.0, CC BY 2.0 FR).
- Contacto del proyecto: https://github.com/Ydalgo (sin direcciones de correo inventadas).
