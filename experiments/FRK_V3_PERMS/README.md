# Frankenstein v3 — Permutaciones completas de orden (`NCL-EVAL-1.1`)

> 5 tríos × 6 permutaciones × 6 topologías (`seq`, `res_seq`, `entropy_seq`, `margin_seq`, `agree_replace`, `agree_logpool`) usando `generate_topology_recipes()`. Total SQLite: **1273**.

## Top 15 en `test`

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `seq(tfidf+ling26--logreg+ts->minilm_int8--cos_proto->model2vec--logreg)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 2 | `seq(minilm_int8--cos_proto->tfidf+ling26--logreg+ts->model2vec--logreg)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 3 | `agree(tfidf+ling26--comp_nb,minilm_int8--logreg)|model2vec--logreg+replace` | 0.9036 | **0.8448** | 0.8955 | 0.1022 | 0.0307 | +0.0299 |
| 4 | `agree(minilm_int8--logreg,tfidf+ling26--comp_nb)|model2vec--logreg+replace` | 0.9036 | **0.8448** | 0.8955 | 0.1022 | 0.0307 | +0.0299 |
| 5 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8--cos_proto->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 6 | `entropy_seq(minilm_int8--cos_proto->tfidf+ling26--logreg+ts->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 7 | `agree(minilm_int8--cos_proto,model2vec--logreg)|tfidf+ling26--logreg+ts+logpool` | 0.9036 | **0.8325** | 0.8953 | 0.2355 | 0.0144 | +0.0176 |
| 8 | `agree(model2vec--logreg,minilm_int8--cos_proto)|tfidf+ling26--logreg+ts+logpool` | 0.9036 | **0.8325** | 0.8953 | 0.2355 | 0.0144 | +0.0176 |
| 9 | `res_seq(tfidf+ling26--logreg+ts->model2vec--logreg->minilm_int8--cos_proto)@t0.85` | 0.8916 | **0.8246** | 0.8821 | 0.0925 | 0.0343 | +0.0097 |
| 10 | `res_seq(tfidf+ling26--logreg+ts->minilm_int8--cos_proto->model2vec--logreg)@t0.85` | 0.8916 | **0.8246** | 0.8821 | 0.1042 | 0.0418 | +0.0097 |
| 11 | `seq(tfidf+ling26--comp_nb->minilm_int8--logreg->model2vec--logreg)@t0.85` | 0.8795 | **0.8171** | 0.8677 | 0.0666 | 0.0301 | +0.0022 |
| 12 | `margin_seq(minilm_int8--cos_proto->model2vec--logreg->tfidf+ling26--logreg+ts)@d0.50` | 0.8795 | **0.8168** | 0.8688 | 0.0345 | 0.0460 | +0.0019 |
| 13 | `margin_seq(model2vec--logreg->minilm_int8--cos_proto->tfidf+ling26--logreg+ts)@d0.50` | 0.8795 | **0.8168** | 0.8688 | 0.0345 | 0.0460 | +0.0019 |
| 14 | `agree(tfidf+ling26--logreg+ts,model2vec--logreg)|minilm_int8--cos_proto+logpool` | 0.8916 | **0.8153** | 0.8821 | 0.0819 | 0.0199 | +0.0004 |
| 15 | `agree(model2vec--logreg,tfidf+ling26--logreg+ts)|minilm_int8--cos_proto+logpool` | 0.8916 | **0.8153** | 0.8821 | 0.0819 | 0.0199 | +0.0004 |

## Top 10 en `transfer`

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `agree(tfidf+ling26--logreg+ts,model2vec--logreg)|minilm_int8--cos_proto+logpool` | 0.8980 | **0.7927** | 0.8876 | 0.1062 | 0.0130 | +0.0608 |
| 2 | `agree(model2vec--logreg,tfidf+ling26--logreg+ts)|minilm_int8--cos_proto+logpool` | 0.8980 | **0.7927** | 0.8876 | 0.1062 | 0.0130 | +0.0608 |
| 3 | `res_seq(tfidf+ling26--logreg+ts->minilm_int8--cos_proto->model2vec--logreg)@t0.85` | 0.8980 | **0.7927** | 0.8876 | 0.1183 | 0.0145 | +0.0608 |
| 4 | `res_seq(minilm_int8--cos_proto->tfidf+ling26--logreg+ts->model2vec--logreg)@t0.85` | 0.8980 | **0.7927** | 0.8876 | 0.1574 | 0.0145 | +0.0608 |
| 5 | `res_seq(minilm_int8--cos_proto->model2vec--logreg->tfidf+ling26--logreg+ts)@t0.85` | 0.8980 | **0.7927** | 0.8876 | 0.1597 | 0.0145 | +0.0608 |
| 6 | `res_seq(tfidf+ling26--logreg+ts->model2vec--logreg->minilm_int8--cos_proto)@t0.85` | 0.8980 | **0.7927** | 0.8876 | 0.1328 | 0.0166 | +0.0608 |
| 7 | `agree(minilm_int8--cos_proto,model2vec--logreg)|tfidf+ling26--logreg+ts+logpool` | 0.8980 | **0.7927** | 0.8876 | 0.2245 | 0.0194 | +0.0608 |
| 8 | `agree(model2vec--logreg,minilm_int8--cos_proto)|tfidf+ling26--logreg+ts+logpool` | 0.8980 | **0.7927** | 0.8876 | 0.2245 | 0.0194 | +0.0608 |
| 9 | `res_seq(model2vec--logreg->tfidf+ling26--logreg+ts->minilm_int8--cos_proto)@t0.85` | 0.8980 | **0.7927** | 0.8876 | 0.0814 | 0.0391 | +0.0608 |
| 10 | `res_seq(model2vec--logreg->minilm_int8--cos_proto->tfidf+ling26--logreg+ts)@t0.85` | 0.8980 | **0.7927** | 0.8876 | 0.0924 | 0.0391 | +0.0608 |
