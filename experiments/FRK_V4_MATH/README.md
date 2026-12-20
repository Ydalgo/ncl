# Frankenstein v4 — Kernels, GPC, LDA, k-NN coseno, ExtraTrees y Dempster-Shafer (`NCL-EVAL-1.1`)

> Tiempo total: **50.8 s** (324 registros). Mejores piezas nuevas en `val`: `minilm_int8--lda`, `model2vec--lda`. Total SQLite: **1597**.

## 1. Baselines puros nuevos (`test`)

| Modelo puro | Acc | Macro-F1 | MCC | ECE | AURC |
|---|---|---|---|---|---|
| `minilm_int8--lda` | 0.7952 | **0.7231** | 0.7785 | 0.1895 | 0.0880 |
| `model2vec--lda` | 0.8193 | **0.7066** | 0.8026 | 0.1660 | 0.0984 |
| `tfidf+ling26--extratrees` | 0.7831 | **0.6719** | 0.7661 | 0.1401 | 0.0407 |
| `minilm_int8--svc_rbf` | 0.5904 | **0.4744** | 0.5640 | 0.1787 | 0.1513 |
| `model2vec--extratrees` | 0.5060 | **0.4525** | 0.4651 | 0.2441 | 0.3741 |
| `model2vec--svc_rbf` | 0.4819 | **0.3712** | 0.4485 | 0.1332 | 0.3447 |
| `minilm_int8--cos_knn` | 0.3855 | **0.3684** | 0.3286 | 0.1524 | 0.3673 |
| `model2vec--cos_knn` | 0.4217 | **0.3654** | 0.3755 | 0.1537 | 0.3466 |
| `model2vec--gpc` | 0.3855 | **0.1321** | 0.3509 | 0.3278 | 0.2616 |
| `minilm_int8--gpc` | 0.0241 | **0.0034** | 0.0000 | 0.0473 | 0.9394 |

## 2. Top 15 en `test` (puras + Dempster-Shafer + permutaciones completas)

| # | Receta / modelo | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `agree(tfidf+ling26--logreg+ts,minilm_int8--lda)|model2vec--logreg+replace` | 0.8916 | **0.8184** | 0.8813 | 0.0822 | 0.0176 | +0.0035 |
| 2 | `agree(minilm_int8--lda,tfidf+ling26--logreg+ts)|model2vec--logreg+replace` | 0.8916 | **0.8184** | 0.8813 | 0.0822 | 0.0176 | +0.0035 |
| 3 | `margin_seq(model2vec--logreg->tfidf+ling26--logreg+ts->minilm_int8--lda)@d0.50` | 0.8675 | **0.8046** | 0.8555 | 0.0495 | 0.1139 | -0.0103 |
| 4 | `res_seq(tfidf+ling26--logreg+ts->model2vec--lda->minilm_int8--lda)@t0.85` | 0.8554 | **0.8009** | 0.8419 | 0.0980 | 0.0933 | +0.0762 |
| 5 | `seq(tfidf+ling26--logreg+ts->minilm_int8--lda->model2vec--logreg)@t0.85` | 0.8434 | **0.7999** | 0.8298 | 0.1295 | 0.1695 | -0.0151 |
| 6 | `seq(tfidf+ling26--logreg+ts->model2vec--lda->minilm_int8--lda)@t0.85` | 0.8554 | **0.7980** | 0.8426 | 0.1079 | 0.1555 | +0.0732 |
| 7 | `res_seq(tfidf+ling26--logreg+ts->minilm_int8--lda->model2vec--lda)@t0.85` | 0.8434 | **0.7979** | 0.8298 | 0.1121 | 0.1153 | +0.0732 |
| 8 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8--lda->model2vec--logreg)@h0.70` | 0.8434 | **0.7908** | 0.8304 | 0.1510 | 0.1950 | -0.0242 |
| 9 | `margin_seq(tfidf+ling26--logreg+ts->minilm_int8--lda->model2vec--logreg)@d0.50` | 0.8434 | **0.7877** | 0.8286 | 0.0786 | 0.1197 | -0.0272 |
| 10 | `seq(tfidf+ling26--logreg+ts->minilm_int8--lda->model2vec--lda)@t0.85` | 0.8313 | **0.7870** | 0.8172 | 0.1349 | 0.1639 | +0.0623 |
| 11 | `entropy_seq(tfidf+ling26--logreg+ts->model2vec--lda->minilm_int8--lda)@h0.70` | 0.8554 | **0.7849** | 0.8426 | 0.1269 | 0.1717 | +0.0602 |
| 12 | `margin_seq(model2vec--logreg->minilm_int8--lda->tfidf+ling26--logreg+ts)@d0.50` | 0.8554 | **0.7811** | 0.8428 | 0.1060 | 0.1990 | -0.0338 |
| 13 | `agree(minilm_int8--lda,model2vec--logreg)|tfidf+ling26--logreg+ts+replace` | 0.8554 | **0.7804** | 0.8423 | 0.0999 | 0.0443 | -0.0346 |
| 14 | `agree(model2vec--logreg,minilm_int8--lda)|tfidf+ling26--logreg+ts+replace` | 0.8554 | **0.7804** | 0.8423 | 0.0999 | 0.0443 | -0.0346 |
| 15 | `margin_seq(tfidf+ling26--extratrees->minilm_int8--lda->model2vec--lda)@d0.50` | 0.8434 | **0.7801** | 0.8306 | 0.1662 | 0.2478 | +0.0570 |

## 3. Top 10 en `transfer`

| # | Receta / modelo | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `agree(minilm_int8--lda,model2vec--logreg)|tfidf+ling26--logreg+ts+replace` | 0.8980 | **0.7819** | 0.8877 | 0.0819 | 0.0092 | +0.0500 |
| 2 | `agree(model2vec--logreg,minilm_int8--lda)|tfidf+ling26--logreg+ts+replace` | 0.8980 | **0.7819** | 0.8877 | 0.0819 | 0.0092 | +0.0500 |
| 3 | `seq(minilm_int8--cos_proto->model2vec--lda->tfidf+ling26--logreg+ts)@t0.85` | 0.8776 | **0.7659** | 0.8660 | 0.1298 | 0.1130 | +0.0340 |
| 4 | `entropy_seq(minilm_int8--cos_proto->model2vec--lda->tfidf+ling26--logreg+ts)@h0.70` | 0.8776 | **0.7659** | 0.8660 | 0.1298 | 0.1130 | +0.0340 |
| 5 | `margin_seq(minilm_int8--cos_proto->model2vec--lda->tfidf+ling26--logreg+ts)@d0.50` | 0.8776 | **0.7659** | 0.8660 | 0.1298 | 0.1130 | +0.0340 |
| 6 | `seq(model2vec--lda->minilm_int8--cos_proto->tfidf+ling26--logreg+ts)@t0.85` | 0.8776 | **0.7659** | 0.8660 | 0.1298 | 0.1130 | +0.0340 |
| 7 | `entropy_seq(model2vec--lda->minilm_int8--cos_proto->tfidf+ling26--logreg+ts)@h0.70` | 0.8776 | **0.7659** | 0.8660 | 0.1298 | 0.1130 | +0.0340 |
| 8 | `margin_seq(model2vec--lda->minilm_int8--cos_proto->tfidf+ling26--logreg+ts)@d0.50` | 0.8776 | **0.7659** | 0.8660 | 0.1298 | 0.1130 | +0.0340 |
| 9 | `agree(tfidf+ling26--logreg+ts,model2vec--lda)|minilm_int8--cos_proto+replace` | 0.8776 | **0.7651** | 0.8669 | 0.0617 | 0.0144 | +0.0332 |
| 10 | `agree(model2vec--lda,tfidf+ling26--logreg+ts)|minilm_int8--cos_proto+replace` | 0.8776 | **0.7651** | 0.8669 | 0.0617 | 0.0144 | +0.0332 |
