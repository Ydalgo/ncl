# Frankenstein v3 — Nuevas familias matemáticas (`NCL-EVAL-1.1`)

> Bayes (`ComplementNB`), Prototipos Coseno, `MLP64` y `Borda Count`. Total SQLite: **913**.

| # | Receta / modelo | ~MB | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|---|
| 1 | `logpool(tfidf+ling26--logreg+ts,minilm_int8--cos_proto,model2vec--logreg)` | 529.6 | 0.8916 | **0.8153** | 0.8821 | 0.1600 | 0.0218 | +0.0004 |
| 2 | `logpool(tfidf+ling26--logreg+ts,minilm_int8--logreg,model2vec--mlp64)` | 529.6 | 0.8795 | **0.8020** | 0.8694 | 0.0757 | 0.0238 | +0.0773 |
| 3 | `borda(tfidf+ling26--logreg+ts,minilm_int8--logreg,model2vec--mlp64)` | 529.6 | 0.8675 | **0.7966** | 0.8562 | 0.7287 | 0.0263 | +0.0719 |
| 4 | `logpool(tfidf+ling26--logreg+ts,minilm_int8--mlp64,model2vec--mlp64)` | 529.6 | 0.8554 | **0.7760** | 0.8437 | 0.0595 | 0.0301 | +0.0513 |
| 5 | `logpool(tfidf+ling26--comp_nb,minilm_int8--logreg,model2vec--logreg)` | 529.6 | 0.8434 | **0.7752** | 0.8298 | 0.1270 | 0.0282 | -0.0398 |
| 6 | `borda(tfidf+ling26--logreg+ts,minilm_int8--cos_proto,model2vec--logreg)` | 529.6 | 0.8313 | **0.7529** | 0.8177 | 0.6937 | 0.1042 | -0.0621 |
| 7 | `agree(tfidf+ling26--logreg+ts,minilm_int8--logreg)|model2vec--mlp64+replace` | 529.6 | 0.8434 | **0.7511** | 0.8303 | 0.0568 | 0.0315 | +0.0264 |
| 8 | `agree(minilm_int8--logreg,tfidf+ling26--logreg+ts)|model2vec--mlp64+replace` | 529.6 | 0.8434 | **0.7511** | 0.8303 | 0.0568 | 0.0315 | +0.0264 |
| 9 | `entropy_seq(minilm_int8--logreg->tfidf+ling26--logreg+ts->model2vec--mlp64)@h0.70` | 529.6 | 0.8313 | **0.7465** | 0.8175 | 0.0730 | 0.0351 | +0.0218 |
| 10 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8--logreg->model2vec--mlp64)@h0.70` | 529.6 | 0.8313 | **0.7465** | 0.8175 | 0.0735 | 0.0367 | +0.0218 |
| 11 | `entropy_seq(minilm_int8--logreg->model2vec--mlp64->tfidf+ling26--logreg+ts)@h0.70` | 529.6 | 0.8193 | **0.7453** | 0.8025 | 0.0880 | 0.0436 | +0.0206 |
| 12 | `entropy_seq(model2vec--mlp64->minilm_int8--logreg->tfidf+ling26--logreg+ts)@h0.70` | 529.6 | 0.8193 | **0.7453** | 0.8025 | 0.0845 | 0.0441 | +0.0206 |
| 13 | `borda(tfidf+ling26--logreg+ts,minilm_int8--mlp64,model2vec--mlp64)` | 529.6 | 0.8313 | **0.7422** | 0.8180 | 0.6932 | 0.0288 | +0.0175 |
| 14 | `borda(tfidf+ling26--comp_nb,minilm_int8--logreg,model2vec--logreg)` | 529.6 | 0.8193 | **0.7395** | 0.8046 | 0.6813 | 0.0358 | -0.0755 |
| 15 | `logpool(tfidf+ling26--comp_nb,minilm_int8--cos_proto,model2vec--mlp64)` | 529.6 | 0.8193 | **0.7253** | 0.8033 | 0.2440 | 0.0312 | +0.0744 |
| 16 | `agree(tfidf+ling26--logreg+ts,model2vec--mlp64)|minilm_int8--logreg+replace` | 529.6 | 0.8072 | **0.7120** | 0.7927 | 0.0681 | 0.0390 | -0.0127 |
| 17 | `agree(model2vec--mlp64,tfidf+ling26--logreg+ts)|minilm_int8--logreg+replace` | 529.6 | 0.8072 | **0.7120** | 0.7927 | 0.0681 | 0.0390 | -0.0127 |
| 18 | `agree(minilm_int8--logreg,model2vec--mlp64)|tfidf+ling26--logreg+ts+replace` | 529.6 | 0.8072 | **0.7091** | 0.7902 | 0.0549 | 0.0500 | -0.0156 |
| 19 | `agree(model2vec--mlp64,minilm_int8--logreg)|tfidf+ling26--logreg+ts+replace` | 529.6 | 0.8072 | **0.7091** | 0.7902 | 0.0549 | 0.0500 | -0.0156 |
| 20 | `borda(tfidf+ling26--comp_nb,minilm_int8--cos_proto,model2vec--mlp64)` | 529.6 | 0.7711 | **0.7087** | 0.7506 | 0.6357 | 0.0683 | +0.0579 |
