# dataset/ — Esqueleto lógico del dataset NCL

Este directorio contiene la **estructura lógica** recomendada para los datos de NCL y su documentación de procedencia. Los corpus pesados **no se versionan en git**: viven en `data/raw/<Recurso>/` (ignorado por `.gitignore`) y sus hashes SHA-256 se registran en `data/manifests/`.

## Estructura

```text
dataset/
├── README.md
├── SOURCES.md                     # Catálogo de fuentes, licencias y manifiestos
├── lexical/
│   └── spanish_wordnet/           # Spanish WordNet MCR 3.0 (CC BY 3.0)
├── syntax/
│   ├── ancora/                    # AnCora UD Spanish (CC BY 4.0)
│   ├── spanish_gsd/               # Spanish GSD UD (CC BY-SA 4.0)
│   └── spanish_pud/               # Spanish PUD UD (CC BY-SA 3.0)
├── sentences/
│   └── tatoeba/                   # Tatoeba ES frases + enlaces (CC BY 2.0 FR)
├── general/
│   ├── wikipedia/                 # Wikipedia ES dump (CC BY-SA 4.0) — muestra lote 1
│   └── spanish_nlp_corpus/        # Spanish NLP Corpus (CC BY 4.0)
└── academic/
    └── tdx/                       # TDX Thesis Spanish Corpus (CC BY 4.0)
```

## Mapeo entre `dataset/`, `data/raw/` y manifiestos

| Carpeta lógica | Directorio local (`data/raw/`) | Manifiesto SHA-256 |
|----------------|-------------------------------|--------------------|
| `lexical/spanish_wordnet/` | `Spanish_WordNet_MCR_3.0/` | `spanish_wordnet_mcr3.manifest.json` |
| `syntax/ancora/` | `AnCora_UD_Spanish/` | `ancora_ud_es.manifest.json` |
| `syntax/spanish_gsd/` | `Spanish_GSD_UD/` | `spanish_gsd_ud.manifest.json` |
| `syntax/spanish_pud/` | `Spanish_PUD_UD/` | `spanish_pud_ud.manifest.json` |
| `sentences/tatoeba/` | `Tatoeba_ES/` | `tatoeba_es.manifest.json` |
| `general/wikipedia/` | `Wikipedia_ES/` (muestra lote 1) | `wikipedia_es.manifest.json` |
| `general/spanish_nlp_corpus/` | `Spanish_NLP_Corpus/` | `spanish_nlp_corpus.manifest.json` |
| `academic/tdx/` | `TDX_Thesis_Spanish_Corpus/` | `tdx_thesis_es.manifest.json` |

Los textos de licencias de terceros están en `LICENSES/` (raíz del repositorio, estándar REUSE; en Windows `licenses/` y `LICENSES/` son el mismo directorio).

## Reglas

1. Ningún corpus externo se copia al repositorio git; se versionan README, catálogo de fuentes, manifiestos SHA-256 y el dataset semántico propio v0.2 (`data/processed/semantic_v0.2/`, reducido y determinista); el resto de `data/processed/` está ignorado.
2. Cada alta nueva requiere: ficha legal en `docs/FICHAS_LEGALES/`, entrada en `dataset/SOURCES.md`, descarga en `data/raw/` y manifiesto generado con `python scripts/generate_manifests.py`.
3. Los pipelines de investigación (CC BY-NC / permisos especiales) y comercial (CC BY / CC0 / CC BY-SA con ShareAlike cumplido) se mantienen separados.
4. Licencias NC/ND no se mezclan con el pipeline comercial; los textos raw con copyright de terceros (AnCora, TDX, Wikipedia) no se redistribuyen.
5. Dataset semántico propio v0.2 (560 ejemplos, 14 clases `intent_group`, particiones sin fuga y manifiesto SHA-256): `data/processed/semantic_v0.2/`; generador `scripts/build_semantic_v02.py`; evaluación E001 v0.2 en `experiments/E001_baselines_v02/`.
