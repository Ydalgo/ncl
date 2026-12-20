# Benchmark `semantic_v0.3` (`NCL-EVAL-1.1`)

> `train=680`, `val=113`, `test=172` (core `v0.2`: `83`), `transfer=88` (core `v0.2`: `49`). Tiempo: **20.4 s**. Total SQLite: **4667**.
> McNemar `a0+` vs `2stage` en `v0.3 test (n=172)`: solo `a0+`=4, solo `2stage`=10, **`p = 0.179565`**.

## 1. Ranking completo: `v0.3` total vs slice puro `v0.2`

| Modelo / híbrido | `v0.3` test F1 | Core `v0.2` Acc | Core `v0.2` F1 | Core `v0.2` ECE | Core `transfer` F1 |
|---|---:|---:|---:|---:|---:|
| `agree(a0+_sgl,mlm_lda)|m2v+replace` | **0.8044** | 0.8193 | 0.7167 | 0.1099 | 0.6587 |
| `2stage:entropy(a0+_sgl->m2v)@h0.70` | **0.7994** | 0.8193 | 0.7196 | 0.1653 | 0.6737 |
| `dempster(a0+_sgl,mlm_mahal+beta,m2v)` | **0.7767** | 0.8072 | 0.7100 | 0.0817 | 0.7247 |
| `tfidf+ling26_sgl--logreg@C2+ts` | **0.7764** | 0.7952 | 0.6941 | 0.1461 | 0.7259 |
| `tfidf+ling26--logreg@C1+ts` | **0.7705** | 0.7831 | 0.6960 | 0.1390 | 0.6466 |
| `bma(a0+_sgl,mlm_mahal+beta,m2v)` | **0.7679** | 0.7952 | 0.6777 | 0.0835 | 0.7302 |
| `model2vec--logreg` | **0.7406** | 0.8193 | 0.7067 | 0.1375 | 0.6737 |
| `model2vec--lda@sh0.25+ts` | **0.7288** | 0.8193 | 0.7046 | 0.0875 | 0.6390 |
| `model2vec--logreg+isotonic` | **0.7153** | 0.8072 | 0.6829 | 0.0859 | 0.6388 |
| `char_wb(2..5)--logreg@C2+ts` | **0.7093** | 0.6506 | 0.6014 | 0.1391 | 0.5222 |
| `model2vec--mahal_oas+beta` | **0.7014** | 0.8072 | 0.6940 | 0.0334 | 0.6375 |
| `tfidf+ling26--extratrees` | **0.6958** | 0.7831 | 0.6592 | 0.0956 | 0.6463 |
| `model2vec--mlp64` | **0.6888** | 0.8072 | 0.7033 | 0.1059 | 0.6992 |
| `minilm_int8--lda@sh0.5+ts` | **0.6677** | 0.6867 | 0.6088 | 0.0924 | 0.4628 |
| `model2vec--elasticnet` | **0.6616** | 0.7831 | 0.6516 | 0.0743 | 0.6905 |
| `tfidf+ling26--comp_nb` | **0.6309** | 0.5783 | 0.5664 | 0.1058 | 0.5083 |
| `minilm_int8--logreg` | **0.6035** | 0.6747 | 0.5552 | 0.1456 | 0.6009 |
| `minilm_int8--mahal_oas+beta` | **0.5640** | 0.7108 | 0.5716 | 0.1465 | 0.5645 |
| `margin_seq(mlm_mahal+beta->m2v_en->a0+_sgl)@d0.50` | **0.5640** | 0.7108 | 0.5716 | 0.1465 | 0.5645 |
| `model2vec--logreg+dirichlet` | **0.5331** | 0.6145 | 0.5151 | 0.1459 | 0.4497 |
| `minilm_int8--cos_proto` | **0.4626** | 0.4699 | 0.3965 | 0.3176 | 0.4111 |
| `minilm_int8--poincare` | **0.4538** | 0.4337 | 0.4257 | 0.3092 | 0.2977 |
| `minilm_int8--laplacian` | **0.1071** | 0.2651 | 0.1058 | 0.0500 | 0.0743 |

## 2. Seguridad operativa (`silent_error_rate` en `semantic_v0.3`)

| Split | Modelo | Acepta local | Pide aclarar | Escala LLM | **Errores silenciosos** | Acc. aceptada |
|---|---|---:|---:|---:|---:|---:|
| `v03_test` | `dempster_strict` | 76.7% | 8.7% | 14.5% | **2 (1.2%)** | **98.5%** |
| `v03_test_core_v02` | `dempster_strict` | 71.1% | 7.2% | 21.7% | **1 (1.2%)** | **98.3%** |
| `v03_transfer` | `dempster_strict` | 80.7% | 8.0% | 11.4% | **3 (3.4%)** | **95.8%** |
| `v03_test` | `2stage_strict` | 84.3% | 9.3% | 6.4% | **12 (7.0%)** | **91.7%** |
| `v03_test_core_v02` | `2stage_strict` | 79.5% | 13.2% | 7.2% | **11 (13.2%)** | **83.3%** |
