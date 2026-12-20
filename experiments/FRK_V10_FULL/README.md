# Frankenstein v10 — Fase A completa SIN poda (`NCL-EVAL-1.1`)

> Ejecutado con **`use_default_pruning=False`**. Tiempo total: **63.7 s** (730 registros). Total SQLite: **4619**.

## 1. A1 — Nuevos baselines puros y aislamiento `SGL` vs `C` (`test`)

| Modelo puro / parámetro | Acc | Macro-F1 | MCC | ECE | AURC |
|---|---|---|---|---|---|
| `model2vec--logreg` | 0.8916 | **0.8149** | 0.8813 | 0.0717 | 0.0273 |
| `tfidf+ling26_sgl--logreg@C2+ts` | 0.8313 | **0.7615** | 0.8180 | 0.0747 | 0.0415 |
| `tfidf+ling26_sgl--logreg@C1+ts` | 0.8313 | **0.7615** | 0.8180 | 0.0821 | 0.0469 |
| `char5+word+ling26_sgl--logreg@C2+ts` | 0.8313 | **0.7615** | 0.8180 | 0.0826 | 0.0384 |
| `tfidf+ling26_sgl--logreg@C0.5+ts` | 0.8313 | **0.7567** | 0.8181 | 0.1049 | 0.0539 |
| `tfidf+ling26--logreg@C0.5+ts` | 0.8193 | **0.7565** | 0.8035 | 0.0814 | 0.0464 |
| `tfidf+ling26_sgl--logreg@C4+ts` | 0.8193 | **0.7542** | 0.8040 | 0.0706 | 0.0399 |
| `tfidf+ling26--logreg@C2+ts` | 0.8072 | **0.7510** | 0.7898 | 0.0850 | 0.0388 |
| `tfidf+ling26--logreg@C4+ts` | 0.8072 | **0.7510** | 0.7898 | 0.0851 | 0.0386 |
| `tfidf+ling26--logreg@C1+ts` | 0.8072 | **0.7510** | 0.7898 | 0.1055 | 0.0423 |
| `model2vec--logreg+platt` | 0.8193 | **0.7180** | 0.8034 | 0.0934 | 0.0410 |
| `model2vec--logreg+beta` | 0.8193 | **0.7180** | 0.8034 | 0.1051 | 0.0404 |
| `minilm_int8--mahal_oas+beta` | 0.7711 | **0.7028** | 0.7514 | 0.0875 | 0.0824 |
| `minilm_int8--mahal_oas+platt` | 0.7711 | **0.7028** | 0.7514 | 0.0899 | 0.0824 |
| `minilm_int8--mahal_oas+ts` | 0.7711 | **0.7028** | 0.7514 | 0.1908 | 0.0958 |
| `model2vec--elasticnet` | 0.7590 | **0.6549** | 0.7384 | 0.1319 | 0.0711 |
| `tfidf_lsa64--logreg` | 0.6867 | **0.6385** | 0.6572 | 0.3042 | 0.1491 |
| `model2vec--ridge` | 0.7349 | **0.6377** | 0.7132 | 0.4145 | 0.2408 |
| `char_wb(2..4)--logreg@C2+ts` | 0.6867 | **0.6193** | 0.6607 | 0.0858 | 0.1130 |
| `char_wb(2..5)--logreg@C2+ts` | 0.6506 | **0.6023** | 0.6231 | 0.1422 | 0.1239 |
| `char_wb(2..4)--logreg@C1+ts` | 0.6386 | **0.5952** | 0.6109 | 0.1537 | 0.1360 |
| `char_wb(2..5)--logreg@C1+ts` | 0.6265 | **0.5858** | 0.5991 | 0.1530 | 0.1404 |
| `tfidf_nmf32--logreg` | 0.4578 | **0.4083** | 0.4119 | 0.3058 | 0.3373 |

## 2. Top 20 global en `test`

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `seq(char5+word+ling26_sgl--logreg@C2+ts->tfidf_nmf32--logreg->model2vec--logreg)@t0.85` | 0.8916 | **0.8486** | 0.8813 | 0.0874 | 0.0280 | +0.0336 |
| 2 | `seq(tfidf_nmf32--logreg->char5+word+ling26_sgl--logreg@C2+ts->model2vec--logreg)@t0.85` | 0.8916 | **0.8486** | 0.8813 | 0.0874 | 0.0280 | +0.0336 |
| 3 | `entropy_seq(char5+word+ling26_sgl--logreg@C2+ts->tfidf_nmf32--logreg->model2vec--logreg)@h0.90` | 0.8916 | **0.8486** | 0.8813 | 0.0777 | 0.0305 | +0.0336 |
| 4 | `entropy_seq(tfidf_nmf32--logreg->char5+word+ling26_sgl--logreg@C2+ts->model2vec--logreg)@h0.90` | 0.8916 | **0.8486** | 0.8813 | 0.0777 | 0.0305 | +0.0336 |
| 5 | `seq(char5+word+ling26_sgl--logreg@C2+ts->minilm_int8--mahal_oas+ts->model2vec--logreg)@t0.85` | 0.8916 | **0.8486** | 0.8813 | 0.1036 | 0.0322 | +0.0336 |
| 6 | `entropy_seq(char5+word+ling26_sgl--logreg@C2+ts->minilm_int8--mahal_oas+ts->model2vec--logreg)@h0.90` | 0.8916 | **0.8486** | 0.8813 | 0.0940 | 0.0352 | +0.0336 |
| 7 | `seq(minilm_int8--mahal_oas+ts->char5+word+ling26_sgl--logreg@C2+ts->model2vec--logreg)@t0.85` | 0.8916 | **0.8486** | 0.8813 | 0.0932 | 0.0410 | +0.0336 |
| 8 | `entropy_seq(minilm_int8--mahal_oas+ts->char5+word+ling26_sgl--logreg@C2+ts->model2vec--logreg)@h0.90` | 0.8916 | **0.8486** | 0.8813 | 0.0866 | 0.0410 | +0.0336 |
| 9 | `entropy_seq(char5+word+ling26_sgl--logreg@C2+ts->minilm_int8--mahal_oas+ts->model2vec--logreg)@h0.50` | 0.9036 | **0.8416** | 0.8949 | 0.0765 | 0.0188 | +0.0266 |
| 10 | `entropy_seq(minilm_int8--mahal_oas+ts->char5+word+ling26_sgl--logreg@C2+ts->model2vec--logreg)@h0.50` | 0.9036 | **0.8416** | 0.8949 | 0.0790 | 0.0188 | +0.0266 |
| 11 | `entropy_seq(char5+word+ling26_sgl--logreg@C2+ts->tfidf_nmf32--logreg->model2vec--logreg)@h0.50` | 0.9036 | **0.8416** | 0.8949 | 0.0764 | 0.0188 | +0.0266 |
| 12 | `entropy_seq(tfidf_nmf32--logreg->char5+word+ling26_sgl--logreg@C2+ts->model2vec--logreg)@h0.50` | 0.9036 | **0.8416** | 0.8949 | 0.0764 | 0.0188 | +0.0266 |
| 13 | `entropy_seq(minilm_int8--mahal_oas+ts->char_wb(2..5)--logreg@C2+ts->model2vec--logreg)@h0.50` | 0.9036 | **0.8411** | 0.8945 | 0.0724 | 0.0274 | +0.0262 |
| 14 | `margin_seq(tfidf_nmf32--logreg->model2vec--logreg->char5+word+ling26_sgl--logreg@C2+ts)@d0.50` | 0.8916 | **0.8341** | 0.8818 | 0.0394 | 0.0364 | +0.0192 |
| 15 | `margin_seq(model2vec--logreg->tfidf_nmf32--logreg->char5+word+ling26_sgl--logreg@C2+ts)@d0.50` | 0.8916 | **0.8341** | 0.8818 | 0.0394 | 0.0364 | +0.0192 |
| 16 | `dempster(char_wb(2..5)--logreg@C2+ts,minilm_int8--mahal_oas+ts,model2vec--logreg)` | 0.8795 | **0.8319** | 0.8706 | 0.0790 | 0.0341 | +0.0169 |
| 17 | `agree(char5+word+ling26_sgl--logreg@C2+ts,model2vec--logreg)|tfidf_nmf32--logreg+logpool` | 0.8916 | **0.8296** | 0.8820 | 0.1169 | 0.0180 | +0.0147 |
| 18 | `agree(model2vec--logreg,char5+word+ling26_sgl--logreg@C2+ts)|tfidf_nmf32--logreg+logpool` | 0.8916 | **0.8296** | 0.8820 | 0.1169 | 0.0180 | +0.0147 |
| 19 | `logpool(char5+word+ling26_sgl--logreg@C2+ts,tfidf_nmf32--logreg,model2vec--logreg)` | 0.8916 | **0.8296** | 0.8820 | 0.1790 | 0.0188 | +0.0147 |
| 20 | `res_seq(tfidf_nmf32--logreg->char5+word+ling26_sgl--logreg@C2+ts->model2vec--logreg)@t0.85` | 0.8916 | **0.8296** | 0.8820 | 0.1855 | 0.0188 | +0.0147 |

## 3. Top 12 global en `transfer`

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `margin_seq(minilm_int8--mahal_oas+ts->model2vec--elasticnet->tfidf+ling26_sgl--logreg@C1+ts)@d0.50` | 0.9184 | **0.8414** | 0.9103 | 0.1045 | 0.0355 | +0.1278 |
| 2 | `margin_seq(model2vec--elasticnet->minilm_int8--mahal_oas+ts->tfidf+ling26_sgl--logreg@C1+ts)@d0.50` | 0.9184 | **0.8414** | 0.9103 | 0.1101 | 0.0355 | +0.1278 |
| 3 | `dempster(char5+word+ling26_sgl--logreg@C2+ts,minilm_int8--mahal_oas+ts,model2vec--logreg)` | 0.8980 | **0.7832** | 0.8876 | 0.0982 | 0.0129 | +0.0655 |
| 4 | `copeland(tfidf+ling26_sgl--logreg@C2+ts,minilm_int8--mahal_oas+beta,model2vec--logreg+beta)` | 0.8980 | **0.7772** | 0.8888 | 0.7556 | 0.1027 | +0.0636 |
| 5 | `agree(char5+word+ling26_sgl--logreg@C2+ts,tfidf_nmf32--logreg)|model2vec--logreg+logpool` | 0.8980 | **0.7636** | 0.8880 | 0.1519 | 0.0124 | +0.0459 |
| 6 | `agree(tfidf_nmf32--logreg,char5+word+ling26_sgl--logreg@C2+ts)|model2vec--logreg+logpool` | 0.8980 | **0.7636** | 0.8880 | 0.1519 | 0.0124 | +0.0459 |
| 7 | `agree(char5+word+ling26_sgl--logreg@C2+ts,model2vec--logreg)|tfidf_nmf32--logreg+logpool` | 0.8980 | **0.7636** | 0.8880 | 0.0748 | 0.0134 | +0.0459 |
| 8 | `agree(model2vec--logreg,char5+word+ling26_sgl--logreg@C2+ts)|tfidf_nmf32--logreg+logpool` | 0.8980 | **0.7636** | 0.8880 | 0.0748 | 0.0134 | +0.0459 |
| 9 | `logpool(char5+word+ling26_sgl--logreg@C2+ts,tfidf_nmf32--logreg,model2vec--logreg)` | 0.8980 | **0.7636** | 0.8880 | 0.0934 | 0.0139 | +0.0459 |
| 10 | `res_seq(char5+word+ling26_sgl--logreg@C2+ts->tfidf_nmf32--logreg->model2vec--logreg)@t0.85` | 0.8980 | **0.7636** | 0.8880 | 0.0481 | 0.0139 | +0.0459 |
| 11 | `res_seq(char5+word+ling26_sgl--logreg@C2+ts->model2vec--logreg->tfidf_nmf32--logreg)@t0.85` | 0.8980 | **0.7636** | 0.8880 | 0.0770 | 0.0139 | +0.0459 |
| 12 | `res_seq(tfidf_nmf32--logreg->char5+word+ling26_sgl--logreg@C2+ts->model2vec--logreg)@t0.85` | 0.8980 | **0.7636** | 0.8880 | 0.1022 | 0.0139 | +0.0459 |
