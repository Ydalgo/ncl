# Frankenstein v12 — Mapa de la **Mesa de Expertos** (`semantic_v0.2`)

> Tiempo total: **7.6 s**. Guía base para diseñar `semantic_v0.3` y asignar roles a cada experto.

## 1. ¿En qué es mejor cada experto? (por clase en `test`)

| Clase (`intent_group`) | Soporte | Mejor F1 | Ganadores |
|---|---:|---:|---|
| `aceptar` | 2 | **0.667** | `a0+_sgl`, `comp_nb`, `extratrees` |
| `autorizar` | 10 | **1.000** | `a0+_sgl`, `extratrees` |
| `corregir` | 3 | **0.667** | `mlm_lda` |
| `delegar` | 2 | **0.800** | `a0+_sgl` |
| `evaluar` | 4 | **1.000** | `mlm_mahal`, `mlm_lda`, `m2v_en` |
| `expresar_deseo` | 8 | **0.941** | `extratrees`, `m2v_lr` |
| `informar` | 6 | **1.000** | `m2v_lr`, `m2v_en` |
| `ordenar` | 6 | **0.769** | `a0+_sgl` |
| `posponer` | 3 | **1.000** | `char_wb`, `comp_nb` |
| `preguntar` | 10 | **1.000** | `a0+_sgl`, `extratrees`, `mlm_lda`, `m2v_lr` |
| `prohibir` | 12 | **0.957** | `m2v_lr` |
| `rechazar` | 4 | **0.667** | `a0+_sgl` |
| `solicitar` | 5 | **1.000** | `extratrees`, `m2v_lr` |
| `sugerir` | 8 | **1.000** | `a0+_sgl`, `char_wb`, `extratrees`, `mlm_mahal` |

## 2. Rendimiento por fenómeno lingüístico (`Macro-F1` en `test`)

| Fenómeno | a0+_sgl | char_wb | comp_nb | extratrees | mlm_mahal | mlm_lda | m2v_lr | m2v_en |
|---|---|---|---|---|---|---|---|---|
| `has_negation` | 0.656 | 0.307 | 0.282 | 0.464 | 0.490 | 0.565 | 0.747 | 0.526 |
| `no_negation` | 0.792 | 0.536 | 0.542 | 0.766 | 0.659 | 0.674 | 0.735 | 0.634 |
| `condition_non_direct` | 0.647 | 0.636 | 0.580 | 0.561 | 0.547 | 0.574 | 0.561 | 0.429 |
| `condition_aunque` | 0.733 | 0.556 | 0.333 | 0.556 | 0.250 | 0.250 | 0.250 | 0.250 |
| `indirect` | 1.000 | 1.000 | 0.714 | 1.000 | 0.714 | 0.714 | 1.000 | 0.667 |
| `has_modality` | 0.752 | 0.571 | 0.602 | 0.699 | 0.723 | 0.760 | 0.706 | 0.590 |
| `has_references` | 0.628 | 0.286 | 0.381 | 0.587 | 0.438 | 0.457 | 0.610 | 0.610 |

## 3. Mejores parejas complementarias (*menor double-fault rate*)

| Pareja | Ambos fallan (%) | Solo uno falla (%) |
|---|---:|---:|
| `a0+_sgl + m2v_lr` | **4.8%** | 18.1% |
| `char_wb + m2v_lr` | **6.0%** | 33.7% |
| `comp_nb + m2v_lr` | **7.2%** | 32.5% |
| `extratrees + m2v_lr` | **7.2%** | 18.1% |
| `a0+_sgl + m2v_en` | **9.6%** | 21.7% |
| `mlm_mahal + m2v_lr` | **9.6%** | 14.5% |
| `mlm_lda + m2v_lr` | **9.6%** | 10.8% |
| `mlm_lda + m2v_en` | **10.8%** | 21.7% |

## 4. Evaluación del Crítico / Validador de Errores (`AUROC`)

| Señal del Crítico | AUROC fallo `2stage` | AUROC fallo `m2v_lr` |
|---|---:|---:|
| `board_disagreement (8)` | **0.8976** | **0.8956** |
| `1 - max_prob(dempster)` | **0.8628** | **0.8514** |
| `1 - margin(dempster)` | **0.8590** | **0.8483** |
| `entropy(dempster)` | **0.8571** | **0.8468** |
| `dempster_conflict_K` | **0.8571** | **0.8784** |
| `entropy(2stage)` | **0.8120** | **0.7673** |
| `mahalanobis_OOD_dist` | **0.8102** | **0.8228** |

## 5. Curva de aprendizaje (¿cuánto crecen con más datos?)

| % `train` | n | `a0+` F1 | `m2v_lr` F1 | `mlm_mahal` F1 |
|---:|---:|---:|---:|---:|
| 25% | 81 | 0.5366 | **0.4434** | 0.4193 |
| 50% | 162 | 0.7145 | **0.6445** | 0.5443 |
| 75% | 244 | 0.7325 | **0.7195** | 0.6521 |
| 100% | 325 | 0.7510 | **0.8149** | 0.7028 |

## 6. Prueba de estrés ortográfico (sin tildes y con erratas)

| Condición | `a0+_sgl` | `char_wb` | `m2v_lr` | `mlm_mahal` |
|---|---:|---:|---:|---:|
| `limpio` | 0.7615 | **0.6023** | 0.8149 | 0.7028 |
| `sin_tildes` | 0.7469 | **0.5629** | 0.8009 | 0.7028 |
| `sin_tildes+errata` | 0.5959 | **0.5397** | 0.6244 | 0.6234 |
