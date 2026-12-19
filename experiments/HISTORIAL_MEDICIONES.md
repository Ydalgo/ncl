# Historial de mediciones NCL

> Generado por `scripts/run_measurements.py` desde `experiments/HISTORIAL_MEDICIONES.jsonl`. Protocolo vigente: `NCL-EVAL-1.1`.

Solo son comparables directamente las filas con el mismo protocolo y el mismo
hash de dataset. IC al 95 % por bootstrap pareado con semilla fija.

## E001 · `intent_group` · `semantic_v0.2` / `test`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | MCC | ECE | AURC | Train (ms) | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:29 | `tfidf_logreg` | NCL-EVAL-1.0 | `db84f47cf66b` | `a74cc20e9501` | 83 | 0.6627 [0.5542, 0.7711] | 0.6230 [0.4501, 0.7059] | - | 0.2590 | - | - | 14.6062 |
| 2026-12-19T20:59:39 | `tfidf_svm` | NCL-EVAL-1.0 | `db84f47cf66b` | `a74cc20e9501` | 83 | 0.7590 [0.6627, 0.8554] | 0.6574 [0.5302, 0.7214] | - | 0.2504 | - | - | 9.5512 |
| 2026-12-19T21:10:37 | `tfidf_logreg` | NCL-EVAL-1.1 | `db84f47cf66b` | `922b6692a3f2` | 83 | 0.6627 [0.5542, 0.7711] | 0.6230 [0.4501, 0.7059] | 0.6300 | 0.2590 | 0.1305 | 525.0 | 11.9621 |
| 2026-12-19T21:10:46 | `tfidf_svm` | NCL-EVAL-1.1 | `db84f47cf66b` | `922b6692a3f2` | 83 | 0.7590 [0.6627, 0.8554] | 0.6574 [0.5302, 0.7214] | 0.7388 | 0.2504 | 0.0749 | 247.3 | 8.2719 |

## E001 · `intent_group` · `semantic_v0.2` / `transfer`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | MCC | ECE | AURC | Train (ms) | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:33 | `tfidf_logreg` | NCL-EVAL-1.0 | `69de52031acd` | `a74cc20e9501` | 49 | 0.6939 [0.5714, 0.8163] | 0.5536 [0.3613, 0.6069] | - | 0.2918 | - | - | 14.5814 |
| 2026-12-19T20:59:43 | `tfidf_svm` | NCL-EVAL-1.0 | `69de52031acd` | `a74cc20e9501` | 49 | 0.8163 [0.7143, 0.9184] | 0.6432 [0.4380, 0.6773] | - | 0.2591 | - | - | 13.4894 |
| 2026-12-19T21:10:40 | `tfidf_logreg` | NCL-EVAL-1.1 | `69de52031acd` | `922b6692a3f2` | 49 | 0.6939 [0.5714, 0.8163] | 0.5536 [0.3613, 0.6069] | 0.6671 | 0.2918 | 0.1246 | 525.0 | 8.5819 |
| 2026-12-19T21:10:50 | `tfidf_svm` | NCL-EVAL-1.1 | `69de52031acd` | `922b6692a3f2` | 49 | 0.8163 [0.7143, 0.9184] | 0.6432 [0.4380, 0.6773] | 0.7974 | 0.2591 | 0.0457 | 247.3 | 13.9870 |

## E001 · `intent_group` · `semantic_v0.2` / `val`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | MCC | ECE | AURC | Train (ms) | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:25 | `tfidf_logreg` | NCL-EVAL-1.0 | `13cc594517ee` | `a74cc20e9501` | 58 | 0.6897 [0.5690, 0.8103] | 0.5942 [0.3965, 0.6614] | - | 0.2646 | - | - | 12.8941 |
| 2026-12-19T20:59:36 | `tfidf_svm` | NCL-EVAL-1.0 | `13cc594517ee` | `a74cc20e9501` | 58 | 0.8276 [0.7241, 0.9310] | 0.6544 [0.5005, 0.7262] | - | 0.2705 | - | - | 9.4048 |
| 2026-12-19T21:10:34 | `tfidf_logreg` | NCL-EVAL-1.1 | `13cc594517ee` | `922b6692a3f2` | 58 | 0.6897 [0.5690, 0.8103] | 0.5942 [0.3965, 0.6614] | 0.6593 | 0.2646 | 0.1165 | 525.0 | 15.2446 |
| 2026-12-19T21:10:44 | `tfidf_svm` | NCL-EVAL-1.1 | `13cc594517ee` | `922b6692a3f2` | 58 | 0.8276 [0.7241, 0.9310] | 0.6544 [0.5005, 0.7262] | 0.8126 | 0.2705 | 0.0515 | 247.3 | 8.2663 |

## E002 · `negates_main_action` · `e002_negation_diagnostic` / `diagnostic`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | MCC | ECE | AURC | Train (ms) | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:44 | `regex_boolean` | NCL-EVAL-1.0 | `b485ed510817` | `a74cc20e9501` | 16 | 0.5000 [0.2500, 0.7500] | 0.4921 [0.2381, 0.7091] | - | - | - | - | 0.0084 |
| 2026-12-19T20:59:45 | `negation_scope_v0.1` | NCL-EVAL-1.0 | `b485ed510817` | `a74cc20e9501` | 16 | 1.0000 [1.0000, 1.0000] | 1.0000 [1.0000, 1.0000] | - | - | - | - | 0.0083 |
| 2026-12-19T21:10:51 | `regex_boolean` | NCL-EVAL-1.1 | `b485ed510817` | `922b6692a3f2` | 16 | 0.5000 [0.2500, 0.7500] | 0.4921 [0.2381, 0.7091] | 0.3239 | - | - | - | 0.0074 |
| 2026-12-19T21:10:52 | `negation_scope_v0.1` | NCL-EVAL-1.1 | `b485ed510817` | `922b6692a3f2` | 16 | 1.0000 [1.0000, 1.0000] | 1.0000 [1.0000, 1.0000] | 1.0000 | - | - | - | 0.0111 |
| 2026-12-19T21:14:15 | `regex_boolean` | NCL-EVAL-1.1 | `b485ed510817` | `9baff061785e` | 16 | 0.5000 [0.2500, 0.7500] | 0.4921 [0.2381, 0.7091] | 0.3239 | - | - | - | 0.0078 |
| 2026-12-19T21:14:17 | `negation_scope_v0.1` | NCL-EVAL-1.1 | `b485ed510817` | `9baff061785e` | 16 | 1.0000 [1.0000, 1.0000] | 1.0000 [1.0000, 1.0000] | 1.0000 | - | - | - | 0.0104 |

## E002 · `negation_type` · `e002_negation_diagnostic` / `diagnostic`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | MCC | ECE | AURC | Train (ms) | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:47 | `negation_scope_v0.1` | NCL-EVAL-1.0 | `b485ed510817` | `a74cc20e9501` | 16 | 1.0000 [1.0000, 1.0000] | 1.0000 [0.5556, 1.0000] | - | - | - | - | 0.0070 |
| 2026-12-19T21:10:54 | `negation_scope_v0.1` | NCL-EVAL-1.1 | `b485ed510817` | `922b6692a3f2` | 16 | 1.0000 [1.0000, 1.0000] | 1.0000 [0.5556, 1.0000] | 1.0000 | - | - | - | 0.0076 |
| 2026-12-19T21:14:18 | `negation_scope_v0.1` | NCL-EVAL-1.1 | `b485ed510817` | `9baff061785e` | 16 | 1.0000 [1.0000, 1.0000] | 1.0000 [0.5556, 1.0000] | 1.0000 | - | - | - | 0.0066 |

## E002 · `temporal_vs_conditional` · `e002_temporal_conditional_diagnostic` / `diagnostic`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | MCC | ECE | AURC | Train (ms) | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:48 | `rules_es_v0.1` | NCL-EVAL-1.0 | `7e21eba5c5b0` | `a74cc20e9501` | 6 | 1.0000 [1.0000, 1.0000] | 1.0000 [0.5000, 1.0000] | - | - | - | - | 0.0776 |
| 2026-12-19T21:10:55 | `rules_es_v0.1` | NCL-EVAL-1.1 | `7e21eba5c5b0` | `922b6692a3f2` | 6 | 1.0000 [1.0000, 1.0000] | 1.0000 [0.5000, 1.0000] | 1.0000 | - | - | - | 0.1158 |
| 2026-12-19T21:14:19 | `rules_es_v0.1` | NCL-EVAL-1.1 | `7e21eba5c5b0` | `9baff061785e` | 6 | 1.0000 [1.0000, 1.0000] | 1.0000 [0.5000, 1.0000] | 1.0000 | - | - | - | 0.0707 |

## E004 · `dialogue_scenario_pass` · `e004_dialogue_diagnostic` / `diagnostic`

| Fecha (UTC) | Sistema | Protocolo | Dataset SHA | Código SHA | n | Accuracy [IC95] | Macro-F1 [IC95] | MCC | ECE | AURC | Train (ms) | P99 (ms) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-19T20:59:49 | `symbolic_dialogue_v0.1` | NCL-EVAL-1.0 | `3f685288550f` | `a74cc20e9501` | 4 | 1.0000 [1.0000, 1.0000] | 1.0000 [1.0000, 1.0000] | - | - | - | - | 0.0186 |
| 2026-12-19T21:10:56 | `symbolic_dialogue_v0.1` | NCL-EVAL-1.1 | `3f685288550f` | `922b6692a3f2` | 4 | 1.0000 [1.0000, 1.0000] | 1.0000 [1.0000, 1.0000] | 0.0000 | - | - | - | 0.0667 |
