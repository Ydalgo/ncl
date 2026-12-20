# Frankenstein v9 — Las 6 familias matemáticas adicionales (`NCL-EVAL-1.1`)

> Tiempo total: **39.7 s** (486 registros). Total SQLite: **3889**.

## 1. Baselines puros nuevos (`test`)

| Modelo puro | Acc | Macro-F1 | MCC | ECE | AURC |
|---|---|---|---|---|---|
| `tfidf+ling26_sgl--logreg+ts` | 0.8313 | **0.7615** | 0.8180 | 0.0747 | 0.0415 |
| `model2vec--logreg+isotonic` | 0.8313 | **0.7298** | 0.8170 | 0.1013 | 0.0529 |
| `minilm_int8--poincare` | 0.5301 | **0.5132** | 0.4974 | 0.3991 | 0.3141 |
| `model2vec--logreg+dirichlet` | 0.6386 | **0.4913** | 0.6070 | 0.1344 | 0.2144 |
| `model2vec--poincare` | 0.5181 | **0.4842** | 0.4969 | 0.3725 | 0.3102 |
| `model2vec--laplacian` | 0.3253 | **0.2905** | 0.2608 | 0.0951 | 0.4387 |
| `minilm_int8--laplacian` | 0.3976 | **0.1824** | 0.3364 | 0.2089 | 0.3639 |
| `model2vec--sinkhorn_ot` | 0.1687 | **0.1509** | 0.1297 | 0.0963 | 0.7913 |
| `minilm_int8--sinkhorn_ot` | 0.1084 | **0.0646** | 0.0418 | 0.0368 | 0.8132 |

## 2. Regla de Chow (costes asimétricos `prohibir ↔ autorizar/ordenar = 5.0`)

| Coste rechazo `r` | Cobertura | Acc selectiva | Coste medio | Coste sin rechazo |
|---:|---:|---:|---:|---:|
| 0.15 | 0.5783 | 0.9375 | **0.0994** | 0.1084 |
| 0.30 | 0.6867 | 0.9474 | **0.1301** | 0.1084 |
| 0.50 | 0.8072 | 0.9403 | **0.1446** | 0.1084 |
| 0.80 | 0.9880 | 0.8902 | **0.1181** | 0.1084 |

## 3. Top 15 en `test`

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `entropy_seq(tfidf+ling26_sgl--logreg+ts->minilm_int8--laplacian->model2vec--logreg)@h0.70` | 0.9157 | **0.8577** | 0.9084 | 0.0794 | 0.0218 | +0.0428 |
| 2 | `entropy_seq(minilm_int8--laplacian->tfidf+ling26_sgl--logreg+ts->model2vec--logreg)@h0.70` | 0.9157 | **0.8577** | 0.9084 | 0.0794 | 0.0218 | +0.0428 |
| 3 | `entropy_seq(tfidf+ling26_sgl--logreg+ts->minilm_int8--mahal_oas+ts->model2vec--logreg)@h0.70` | 0.9157 | **0.8577** | 0.9084 | 0.0957 | 0.0267 | +0.0428 |
| 4 | `entropy_seq(minilm_int8--mahal_oas+ts->tfidf+ling26_sgl--logreg+ts->model2vec--logreg)@h0.70` | 0.9157 | **0.8577** | 0.9084 | 0.0935 | 0.0278 | +0.0428 |
| 5 | `seq(tfidf+ling26--logreg+ts->minilm_int8--laplacian->model2vec--logreg)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 6 | `seq(minilm_int8--laplacian->tfidf+ling26--logreg+ts->model2vec--logreg)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 7 | `seq(tfidf+ling26--logreg+ts->minilm_int8--poincare->model2vec--logreg)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 8 | `seq(minilm_int8--poincare->tfidf+ling26--logreg+ts->model2vec--logreg)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 9 | `seq(tfidf+ling26--logreg+ts->minilm_int8--sinkhorn_ot->model2vec--logreg)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 10 | `seq(minilm_int8--sinkhorn_ot->tfidf+ling26--logreg+ts->model2vec--logreg)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 11 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8--laplacian->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 12 | `entropy_seq(minilm_int8--laplacian->tfidf+ling26--logreg+ts->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 13 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8--poincare->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 14 | `entropy_seq(minilm_int8--poincare->tfidf+ling26--logreg+ts->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 15 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8--sinkhorn_ot->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |

## 4. Top 10 en `transfer`

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `agree(minilm_int8--poincare,model2vec--logreg)|tfidf+ling26--logreg+ts+logpool` | 0.8980 | **0.7927** | 0.8876 | 0.2279 | 0.0189 | +0.0608 |
| 2 | `agree(model2vec--logreg,minilm_int8--poincare)|tfidf+ling26--logreg+ts+logpool` | 0.8980 | **0.7927** | 0.8876 | 0.2279 | 0.0189 | +0.0608 |
| 3 | `dempster(tfidf+ling26_sgl--logreg+ts,minilm_int8--mahal_oas+ts,model2vec--logreg)` | 0.8980 | **0.7832** | 0.8876 | 0.0576 | 0.0116 | +0.0696 |
| 4 | `dempster(tfidf+ling26_sgl--logreg+ts,minilm_int8--mahal_oas+ts,model2vec--logreg+isotonic)` | 0.8980 | **0.7832** | 0.8876 | 0.0679 | 0.0198 | +0.0696 |
| 5 | `agree(minilm_int8--poincare,model2vec--logreg)|tfidf+ling26--logreg+ts+replace` | 0.8980 | **0.7819** | 0.8877 | 0.1938 | 0.0387 | +0.0500 |
| 6 | `agree(model2vec--logreg,minilm_int8--poincare)|tfidf+ling26--logreg+ts+replace` | 0.8980 | **0.7819** | 0.8877 | 0.1938 | 0.0387 | +0.0500 |
| 7 | `bma(tfidf+ling26_sgl--logreg+ts,minilm_int8--mahal_oas+ts,model2vec--logreg)` | 0.8980 | **0.7777** | 0.8883 | 0.1428 | 0.0115 | +0.0641 |
| 8 | `agree(minilm_int8--mahal_oas+ts,model2vec--logreg)|tfidf+ling26_sgl--logreg+ts+replace` | 0.8980 | **0.7772** | 0.8888 | 0.1058 | 0.0126 | +0.0636 |
| 9 | `agree(model2vec--logreg,minilm_int8--mahal_oas+ts)|tfidf+ling26_sgl--logreg+ts+replace` | 0.8980 | **0.7772** | 0.8888 | 0.1058 | 0.0126 | +0.0636 |
| 10 | `agree(tfidf+ling26--logreg+ts,model2vec--logreg)|minilm_int8--poincare+replace` | 0.8776 | **0.7644** | 0.8653 | 0.0736 | 0.0116 | +0.0325 |
