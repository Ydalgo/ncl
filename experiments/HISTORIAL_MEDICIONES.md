# Historial de mediciones NCL

> Generado por `scripts/run_measurements.py` desde `experiments/HISTORIAL_MEDICIONES.jsonl`. Protocolo vigente: `NCL-EVAL-1.0`.

Solo son comparables directamente las filas con el mismo protocolo y el mismo
hash de dataset. IC al 95 % por bootstrap pareado con semilla fija.

## E001 · `intent_group` · `semantic_v0.2` / `test`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | ECE | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:29 | `tfidf_logreg` | NCL-EVAL-1.0 | `db84f47cf66b` | `a74cc20e9501` | 83 | 0.6627 [0.5542, 0.7711] | 0.6230 [0.4501, 0.7059] | 0.2590 | 14.6062 |
| 2026-12-19T20:59:39 | `tfidf_svm` | NCL-EVAL-1.0 | `db84f47cf66b` | `a74cc20e9501` | 83 | 0.7590 [0.6627, 0.8554] | 0.6574 [0.5302, 0.7214] | 0.2504 | 9.5512 |

## E001 · `intent_group` · `semantic_v0.2` / `transfer`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | ECE | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:33 | `tfidf_logreg` | NCL-EVAL-1.0 | `69de52031acd` | `a74cc20e9501` | 49 | 0.6939 [0.5714, 0.8163] | 0.5536 [0.3613, 0.6069] | 0.2918 | 14.5814 |
| 2026-12-19T20:59:43 | `tfidf_svm` | NCL-EVAL-1.0 | `69de52031acd` | `a74cc20e9501` | 49 | 0.8163 [0.7143, 0.9184] | 0.6432 [0.4380, 0.6773] | 0.2591 | 13.4894 |

## E001 · `intent_group` · `semantic_v0.2` / `val`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | ECE | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:25 | `tfidf_logreg` | NCL-EVAL-1.0 | `13cc594517ee` | `a74cc20e9501` | 58 | 0.6897 [0.5690, 0.8103] | 0.5942 [0.3965, 0.6614] | 0.2646 | 12.8941 |
| 2026-12-19T20:59:36 | `tfidf_svm` | NCL-EVAL-1.0 | `13cc594517ee` | `a74cc20e9501` | 58 | 0.8276 [0.7241, 0.9310] | 0.6544 [0.5005, 0.7262] | 0.2705 | 9.4048 |

## E002 · `negates_main_action` · `e002_negation_diagnostic` / `diagnostic`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | ECE | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:44 | `regex_boolean` | NCL-EVAL-1.0 | `b485ed510817` | `a74cc20e9501` | 16 | 0.5000 [0.2500, 0.7500] | 0.4921 [0.2381, 0.7091] | - | 0.0084 |
| 2026-12-19T20:59:45 | `negation_scope_v0.1` | NCL-EVAL-1.0 | `b485ed510817` | `a74cc20e9501` | 16 | 1.0000 [1.0000, 1.0000] | 1.0000 [1.0000, 1.0000] | - | 0.0083 |

## E002 · `negation_type` · `e002_negation_diagnostic` / `diagnostic`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | ECE | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:47 | `negation_scope_v0.1` | NCL-EVAL-1.0 | `b485ed510817` | `a74cc20e9501` | 16 | 1.0000 [1.0000, 1.0000] | 1.0000 [0.5556, 1.0000] | - | 0.0070 |

## E002 · `temporal_vs_conditional` · `e002_temporal_conditional_diagnostic` / `diagnostic`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | ECE | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:48 | `rules_es_v0.1` | NCL-EVAL-1.0 | `7e21eba5c5b0` | `a74cc20e9501` | 6 | 1.0000 [1.0000, 1.0000] | 1.0000 [0.5000, 1.0000] | - | 0.0776 |

## E004 · `dialogue_scenario_pass` · `e004_dialogue_diagnostic` / `diagnostic`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | ECE | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:49 | `symbolic_dialogue_v0.1` | NCL-EVAL-1.0 | `3f685288550f` | `a74cc20e9501` | 4 | 1.0000 [1.0000, 1.0000] | 1.0000 [1.0000, 1.0000] | - | 0.0186 |
