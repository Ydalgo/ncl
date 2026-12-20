# Construcción de `semantic_v0.3` (local, sin textos en Git)

> Base: `semantic_v0.2` + **538** frases reales de **Tatoeba ES** (`CC-BY-2.0-FR`) aceptadas por consenso estricto (`>=2/3` familias + `Dempster-Shafer`, conflicto medio `K = 0.2372`). Fugas entre particiones: **0**. `blind` intacto.

| Split | Total `n` | Base `v0.2` | Plata `Tatoeba ES` | Soporte min/max | Clases <5 |
|---|---:|---:|---:|---:|---:|
| `train` | **680** | 325 | 355 | 15/139 | 0 |
| `val` | **113** | 58 | 55 | 1/24 | 7 |
| `test` | **172** | 83 | 89 | 2/40 | 3 |
| `transfer` | **88** | 49 | 39 | 1/26 | 5 |
