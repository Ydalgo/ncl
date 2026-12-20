# Frankenstein v8 — Gran barrido SIN poda y búsqueda de punto dulce (`NCL-EVAL-1.1`)

> Ejecutado con **`use_default_pruning=False`**. Tiempo total: **70.8 s** (900 registros). Total SQLite: **3403**.

## 1. Ranking completo de piezas puras y parámetros (`test`)

| Modelo puro / parámetro | Acc | Macro-F1 | MCC | ECE | AURC |
|---|---|---|---|---|---|
| `model2vec--logreg@C1` | 0.8916 | **0.8149** | 0.8813 | 0.0717 | 0.0273 |
| `model2vec--logreg@C5` | 0.8916 | **0.8120** | 0.8814 | 0.0880 | 0.0232 |
| `model2vec--logreg@C0.2` | 0.8675 | **0.7932** | 0.8553 | 0.1480 | 0.0378 |
| `minilm_int8--lda@sh0.5+ts` | 0.8072 | **0.7320** | 0.7914 | 0.0903 | 0.0780 |
| `tfidf+ling26--logreg+ts` | 0.8072 | **0.7247** | 0.7899 | 0.0572 | 0.0715 |
| `minilm_int8--lda@shauto+ts` | 0.7952 | **0.7231** | 0.7785 | 0.0669 | 0.0817 |
| `minilm_int8--lda@sh0.25+ts` | 0.7831 | **0.7179** | 0.7646 | 0.0851 | 0.0763 |
| `model2vec--mahal_oas+ts` | 0.8193 | **0.7111** | 0.8019 | 0.2018 | 0.0881 |
| `model2vec--lda@sh0.25+ts` | 0.8193 | **0.7098** | 0.8020 | 0.0891 | 0.1065 |
| `model2vec--lda@sh0.05+ts` | 0.8313 | **0.7075** | 0.8155 | 0.0860 | 0.1072 |
| `model2vec--lda@shauto+ts` | 0.8193 | **0.7066** | 0.8026 | 0.1144 | 0.0904 |
| `minilm_int8--mahal_oas+ts` | 0.7711 | **0.7028** | 0.7514 | 0.1908 | 0.0958 |
| `model2vec--lda@sh0.5+ts` | 0.8072 | **0.7001** | 0.7894 | 0.0805 | 0.0784 |
| `model2vec|abtt1--logreg` | 0.7349 | **0.6816** | 0.7145 | 0.4925 | 0.1637 |
| `tfidf+ling26--extratrees` | 0.7831 | **0.6719** | 0.7661 | 0.1401 | 0.0407 |
| `minilm_int8--logreg@C0.2` | 0.7590 | **0.6718** | 0.7416 | 0.0779 | 0.0615 |
| `minilm_int8--logreg@C5` | 0.7590 | **0.6699** | 0.7410 | 0.1107 | 0.0624 |
| `model2vec--mlp64` | 0.7831 | **0.6508** | 0.7636 | 0.1162 | 0.0394 |
| `minilm_int8--logreg@C1` | 0.7470 | **0.6470** | 0.7300 | 0.0814 | 0.0641 |
| `model2vec|whiten--logreg` | 0.7831 | **0.6344** | 0.7642 | 0.5733 | 0.0504 |
| `minilm_int8--lda@sh0.05+ts` | 0.7470 | **0.6300** | 0.7246 | 0.0904 | 0.1789 |
| `model2vec--cos_proto` | 0.6627 | **0.6198** | 0.6358 | 0.2731 | 0.2089 |
| `minilm_int8|abtt1--logreg` | 0.6506 | **0.6198** | 0.6210 | 0.4087 | 0.1648 |
| `minilm_int8|whiten--logreg` | 0.7108 | **0.6040** | 0.6848 | 0.5798 | 0.0707 |
| `tfidf+ling26--comp_nb@a1` | 0.6747 | **0.5780** | 0.6423 | 0.2344 | 0.1461 |
| `tfidf+ling26--comp_nb@a0.5` | 0.6386 | **0.5709** | 0.6016 | 0.1357 | 0.1592 |
| `minilm_int8--mlp64` | 0.6867 | **0.5636** | 0.6611 | 0.1124 | 0.0947 |
| `tfidf+ling26--comp_nb@a0.1` | 0.5904 | **0.5289** | 0.5497 | 0.1320 | 0.1800 |
| `minilm_int8--cos_proto` | 0.5060 | **0.4487** | 0.4670 | 0.3430 | 0.2872 |
| `laya_int4--zeroshot+ts` | 0.1928 | **0.1351** | 0.1359 | 0.1114 | 0.6393 |

## 2. Top 20 global en `test` (sin poda)

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `seq(tfidf+ling26--logreg+ts->minilm_int8|abtt1--logreg->model2vec--logreg@C1)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 2 | `seq(minilm_int8|abtt1--logreg->tfidf+ling26--logreg+ts->model2vec--logreg@C1)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 3 | `seq(tfidf+ling26--logreg+ts->minilm_int8|whiten--logreg->model2vec--logreg@C1)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 4 | `seq(minilm_int8|whiten--logreg->tfidf+ling26--logreg+ts->model2vec--logreg@C1)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 5 | `seq(tfidf+ling26--logreg+ts->minilm_int8--mahal_oas+ts->model2vec--logreg@C1)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0860 | 0.0368 | +0.0357 |
| 6 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8|abtt1--logreg->model2vec--logreg@C1)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 7 | `entropy_seq(minilm_int8|abtt1--logreg->tfidf+ling26--logreg+ts->model2vec--logreg@C1)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 8 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8|whiten--logreg->model2vec--logreg@C1)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 9 | `entropy_seq(minilm_int8|whiten--logreg->tfidf+ling26--logreg+ts->model2vec--logreg@C1)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 10 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8--mahal_oas+ts->model2vec--logreg@C1)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0824 | 0.0354 | +0.0266 |
| 11 | `entropy_seq(minilm_int8--mahal_oas+ts->tfidf+ling26--logreg+ts->model2vec--logreg@C1)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0815 | 0.0362 | +0.0266 |
| 12 | `seq(minilm_int8--mahal_oas+ts->tfidf+ling26--logreg+ts->model2vec--logreg@C1)@t0.85` | 0.9036 | **0.8416** | 0.8949 | 0.0829 | 0.0423 | +0.0266 |
| 13 | `seq(tfidf+ling26--logreg+ts->minilm_int8--lda@sh0.5+ts->model2vec--logreg@C1)@t0.85` | 0.8795 | **0.8345** | 0.8688 | 0.0815 | 0.0431 | +0.0196 |
| 14 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8--lda@sh0.5+ts->model2vec--logreg@C1)@h0.70` | 0.8916 | **0.8331** | 0.8819 | 0.0625 | 0.0376 | +0.0181 |
| 15 | `entropy_seq(minilm_int8--lda@sh0.5+ts->tfidf+ling26--logreg+ts->model2vec--logreg@C1)@h0.70` | 0.8916 | **0.8331** | 0.8819 | 0.0538 | 0.0480 | +0.0181 |
| 16 | `agree(minilm_int8|abtt1--logreg,model2vec--logreg@C1)|tfidf+ling26--logreg+ts+logpool` | 0.9036 | **0.8325** | 0.8953 | 0.2193 | 0.0157 | +0.0176 |
| 17 | `agree(model2vec--logreg@C1,minilm_int8|abtt1--logreg)|tfidf+ling26--logreg+ts+logpool` | 0.9036 | **0.8325** | 0.8953 | 0.2193 | 0.0157 | +0.0176 |
| 18 | `seq(model2vec--logreg@C1->minilm_int8--lda@sh0.5+ts->tfidf+ling26--comp_nb@a0.1)@t0.50` | 0.8795 | **0.8269** | 0.8685 | 0.0777 | 0.0553 | +0.0120 |
| 19 | `seq(minilm_int8--lda@sh0.5+ts->tfidf+ling26--logreg+ts->model2vec--logreg@C1)@t0.85` | 0.8795 | **0.8254** | 0.8693 | 0.0656 | 0.0690 | +0.0105 |
| 20 | `res_seq(tfidf+ling26--logreg+ts->model2vec--logreg@C1->minilm_int8|whiten--logreg)@t0.85` | 0.8916 | **0.8246** | 0.8821 | 0.0892 | 0.0341 | +0.0097 |

## 3. Top 12 global en `transfer` (sin poda)

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `linpool(tfidf+ling26--logreg+ts,minilm_int8--mahal_oas+ts,model2vec--logreg@C1)` | 0.8980 | **0.8015** | 0.8874 | 0.1557 | 0.0119 | +0.0696 |
| 2 | `dempster(tfidf+ling26--logreg+ts,minilm_int8--mahal_oas+ts,model2vec--logreg@C1)` | 0.8980 | **0.8015** | 0.8874 | 0.0980 | 0.0136 | +0.0696 |
| 3 | `agree(minilm_int8|whiten--logreg,model2vec--logreg@C1)|tfidf+ling26--logreg+ts+logpool` | 0.8980 | **0.8015** | 0.8874 | 0.2472 | 0.0158 | +0.0696 |
| 4 | `agree(model2vec--logreg@C1,minilm_int8|whiten--logreg)|tfidf+ling26--logreg+ts+logpool` | 0.8980 | **0.8015** | 0.8874 | 0.2472 | 0.0158 | +0.0696 |
| 5 | `agree(minilm_int8|whiten--logreg,model2vec--logreg@C1)|tfidf+ling26--logreg+ts+replace` | 0.8980 | **0.8010** | 0.8879 | 0.2070 | 0.0321 | +0.0691 |
| 6 | `agree(model2vec--logreg@C1,minilm_int8|whiten--logreg)|tfidf+ling26--logreg+ts+replace` | 0.8980 | **0.8010** | 0.8879 | 0.2070 | 0.0321 | +0.0691 |
| 7 | `agree(tfidf+ling26--logreg+ts,model2vec--logreg@C1)|minilm_int8|abtt1--logreg+logpool` | 0.8980 | **0.7927** | 0.8876 | 0.0988 | 0.0130 | +0.0608 |
| 8 | `agree(model2vec--logreg@C1,tfidf+ling26--logreg+ts)|minilm_int8|abtt1--logreg+logpool` | 0.8980 | **0.7927** | 0.8876 | 0.0988 | 0.0130 | +0.0608 |
| 9 | `logpool(tfidf+ling26--logreg+ts,minilm_int8--cos_proto,model2vec--logreg@C0.2)` | 0.8980 | **0.7927** | 0.8876 | 0.2109 | 0.0135 | +0.0608 |
| 10 | `res_seq(tfidf+ling26--logreg+ts->minilm_int8--cos_proto->model2vec--logreg@C0.2)@t0.85` | 0.8980 | **0.7927** | 0.8876 | 0.1333 | 0.0135 | +0.0608 |
| 11 | `res_seq(tfidf+ling26--logreg+ts->model2vec--logreg@C0.2->minilm_int8--cos_proto)@t0.85` | 0.8980 | **0.7927** | 0.8876 | 0.1193 | 0.0135 | +0.0608 |
| 12 | `agree(tfidf+ling26--logreg+ts,model2vec--logreg@C0.2)|minilm_int8--cos_proto+logpool` | 0.8980 | **0.7927** | 0.8876 | 0.1250 | 0.0135 | +0.0608 |
