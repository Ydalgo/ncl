# Frankenstein v5 — Sondeo de parámetros, `minilm_int8--lda` y Stacking (`NCL-EVAL-1.1`)

> Tiempo total: **29.1 s** (326 registros). Total SQLite: **1923**.

## 1. Sondeo retroactivo de parámetros (12 variantes)

| Variante | Test Acc | Test F1 | Test MCC | Test ECE | Transfer F1 |
|---|---|---|---|---|---|
| `probe:seq(a0+,cos_proto@tau5,m2v)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.6848 |
| `probe:seq(a0+,cos_proto@tau20,m2v)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.6848 |
| `probe:entropy_seq(a0+,cos_proto,m2v)@h0.95` | 0.9036 | **0.8506** | 0.8947 | 0.0672 | 0.6848 |
| `probe:seq(a0+,cos_proto,m2v)@t0.90` | 0.9036 | **0.8416** | 0.8949 | 0.0796 | 0.6848 |
| `probe:seq(a0+,cos_proto,m2v)@t0.95` | 0.8916 | **0.8149** | 0.8813 | 0.0768 | 0.6848 |
| `probe:entropy_seq(a0+,cos_proto,m2v)@h0.45` | 0.8916 | **0.8149** | 0.8813 | 0.0794 | 0.6848 |
| `probe:model2vec--logreg@C5` | 0.8916 | **0.8120** | 0.8814 | 0.0880 | 0.6808 |
| `probe:model2vec--logreg@C0.2` | 0.8675 | **0.7932** | 0.8553 | 0.1480 | 0.7260 |
| `probe:minilm_int8--lda@sh0.5` | 0.8072 | **0.7320** | 0.7914 | 0.1745 | 0.5389 |
| `probe:dempster(a0+,mlm_lda,m2v)@ip0.5` | 0.8072 | **0.7320** | 0.7914 | 0.1336 | 0.6699 |
| `probe:dempster(a0+,mlm_lda,m2v)@ip2` | 0.8072 | **0.7300** | 0.7911 | 0.1734 | 0.6699 |
| `probe:minilm_int8--lda@sh0.1` | 0.7711 | **0.7015** | 0.7512 | 0.2223 | 0.6787 |

## 2. Stacking / Meta-clasificadores OOF (`test`)

| Meta-modelo | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|
| `stack(4base)--logreg` | 0.7831 | **0.6658** | 0.7657 | 0.1380 | 0.0446 | -0.1491 |
| `stack(4base+ling26)--logreg` | 0.7952 | **0.6824** | 0.7789 | 0.1355 | 0.0768 | -0.1325 |
| `stack(4base+ling26)--extratrees` | 0.8072 | **0.6913** | 0.7925 | 0.0870 | 0.0304 | -0.1236 |

## 3. Top 15 global en `test`

| # | Receta / modelo | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `probe:seq(a0+,cos_proto@tau5,m2v)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0000 |
| 2 | `probe:seq(a0+,cos_proto@tau20,m2v)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0000 |
| 3 | `probe:entropy_seq(a0+,cos_proto,m2v)@h0.95` | 0.9036 | **0.8506** | 0.8947 | 0.0672 | 0.0399 | +0.0000 |
| 4 | `probe:seq(a0+,cos_proto,m2v)@t0.90` | 0.9036 | **0.8416** | 0.8949 | 0.0796 | 0.0296 | +0.0000 |
| 5 | `agree(tfidf+ling26--comp_nb,minilm_int8--lda)|model2vec--logreg+replace` | 0.8916 | **0.8203** | 0.8815 | 0.0508 | 0.0165 | +0.0053 |
| 6 | `agree(minilm_int8--lda,tfidf+ling26--comp_nb)|model2vec--logreg+replace` | 0.8916 | **0.8203** | 0.8815 | 0.0508 | 0.0165 | +0.0053 |
| 7 | `agree(tfidf+ling26--logreg+ts,minilm_int8--lda)|model2vec--logreg+replace` | 0.8916 | **0.8184** | 0.8813 | 0.0822 | 0.0176 | +0.0035 |
| 8 | `agree(minilm_int8--lda,tfidf+ling26--logreg+ts)|model2vec--logreg+replace` | 0.8916 | **0.8184** | 0.8813 | 0.0822 | 0.0176 | +0.0035 |
| 9 | `probe:entropy_seq(a0+,cos_proto,m2v)@h0.45` | 0.8916 | **0.8149** | 0.8813 | 0.0794 | 0.0322 | +0.0000 |
| 10 | `probe:seq(a0+,cos_proto,m2v)@t0.95` | 0.8916 | **0.8149** | 0.8813 | 0.0768 | 0.0331 | +0.0000 |
| 11 | `probe:model2vec--logreg@C5` | 0.8916 | **0.8120** | 0.8814 | 0.0880 | 0.0232 | +0.0000 |
| 12 | `margin_seq(model2vec--logreg->tfidf+ling26--logreg+ts->minilm_int8--lda)@d0.50` | 0.8675 | **0.8046** | 0.8555 | 0.0495 | 0.1139 | -0.0103 |
| 13 | `seq(tfidf+ling26--logreg+ts->minilm_int8--lda->model2vec--logreg)@t0.85` | 0.8434 | **0.7999** | 0.8298 | 0.1295 | 0.1695 | -0.0151 |
| 14 | `probe:model2vec--logreg@C0.2` | 0.8675 | **0.7932** | 0.8553 | 0.1480 | 0.0378 | +0.0000 |
| 15 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8--lda->model2vec--logreg)@h0.70` | 0.8434 | **0.7908** | 0.8304 | 0.1510 | 0.1950 | -0.0242 |

## 4. Top 10 global en `transfer`

| # | Receta / modelo | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `agree(minilm_int8--lda,model2vec--logreg)|tfidf+ling26--logreg+ts+replace` | 0.8980 | **0.7819** | 0.8877 | 0.0819 | 0.0092 | +0.0500 |
| 2 | `agree(model2vec--logreg,minilm_int8--lda)|tfidf+ling26--logreg+ts+replace` | 0.8980 | **0.7819** | 0.8877 | 0.0819 | 0.0092 | +0.0500 |
| 3 | `agree(tfidf+ling26--logreg+ts,minilm_int8--lda)|minilm_int8--cos_proto+replace` | 0.8776 | **0.7445** | 0.8692 | 0.0869 | 0.0378 | +0.0126 |
| 4 | `agree(minilm_int8--lda,tfidf+ling26--logreg+ts)|minilm_int8--cos_proto+replace` | 0.8776 | **0.7445** | 0.8692 | 0.0869 | 0.0378 | +0.0126 |
| 5 | `agree(minilm_int8--lda,model2vec--logreg)|minilm_int8--cos_proto+replace` | 0.8776 | **0.7421** | 0.8693 | 0.0277 | 0.0109 | +0.0573 |
| 6 | `agree(model2vec--logreg,minilm_int8--lda)|minilm_int8--cos_proto+replace` | 0.8776 | **0.7421** | 0.8693 | 0.0277 | 0.0109 | +0.0573 |
| 7 | `probe:model2vec--logreg@C0.2` | 0.8776 | **0.7260** | 0.8657 | 0.1354 | 0.0446 | +0.0000 |
| 8 | `agree(minilm_int8--lda,minilm_int8--cos_proto)|tfidf+ling26--logreg+ts+replace` | 0.8776 | **0.7200** | 0.8672 | 0.1166 | 0.0426 | -0.0120 |
| 9 | `agree(minilm_int8--cos_proto,minilm_int8--lda)|tfidf+ling26--logreg+ts+replace` | 0.8776 | **0.7200** | 0.8672 | 0.1166 | 0.0426 | -0.0120 |
| 10 | `stack(4base)--logreg` | 0.8571 | **0.7190** | 0.8419 | 0.0688 | 0.0160 | -0.0129 |
