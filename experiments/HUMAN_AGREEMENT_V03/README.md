# Auditoría de acuerdo humano (`gold_human_reviewed` vs `semantic_v0.3`)

> Subconjunto revisado manualmente: **n = 73** frases más difíciles/escaladas por `Dempster strict` (cero fuga, cero textos en Git).

## 1. Acuerdo global y por origen (Cohen's kappa)

| Subconjunto | n | Humano vs `v0.3` Acc | **Kappa `v0.3`** | Humano vs Mesa Acc | **Kappa Mesa** | Macro-F1 Mesa |
|---|---:|---:|---:|---:|---:|---:|
| **Total escaladas** | 73 | 45.2% | **0.405** | 41.1% | **0.363** | 0.387 |
| `semantic_v0.2` | 38 | 57.9% | **0.532** | 50.0% | **0.451** | 0.444 |
| `tatoeba_es_silver` | 35 | 31.4% | **0.266** | 31.4% | **0.263** | 0.273 |

## 2. Principales desacuerdos (`humano` vs etiqueta previa `v0.3`)

| Humano (`gold`) | Previa `v0.3` | Frases |
|---|---|---:|
| `corregir` | `informar` | 3 |
| `informar` | `posponer` | 3 |
| `prohibir` | `posponer` | 3 |
| `prohibir` | `sugerir` | 2 |
| `solicitar` | `preguntar` | 2 |
| `autorizar` | `delegar` | 1 |
| `ordenar` | `expresar_deseo` | 1 |
| `prohibir` | `expresar_deseo` | 1 |
| `posponer` | `ordenar` | 1 |
| `ordenar` | `prohibir` | 1 |
