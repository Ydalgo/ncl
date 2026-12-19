# Topologías avanzadas Frankenstein v2 (`NCL-EVAL-1.1`)

> Bases puras + 6 permutaciones en consenso 2+1, residual, margen, entropía y `+deontic`. Total SQLite: **859**.

| # | Sistema / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 | Lat. esp. (ms) |
|---|---|---|---|---|---|---|---|---|
| 1 | `agree(tfidf+ling26--logreg+ts,minilm_int8--logreg)|model2vec--logreg+replace` | 0.9036 | **0.8465** | 0.8948 | 0.0555 | 0.0330 | +0.0316 | 15.23 |
| 2 | `agree(minilm_int8--logreg,tfidf+ling26--logreg+ts)|model2vec--logreg+replace` | 0.9036 | **0.8465** | 0.8948 | 0.0555 | 0.0330 | +0.0316 | 15.23 |
| 3 | `entropy_seq(minilm_int8--logreg->tfidf+ling26--logreg+ts->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0602 | 0.0300 | +0.0266 | 9.06 |
| 4 | `entropy_seq(minilm_int8--logreg->tfidf+ling26--logreg+ts->model2vec--logreg)@h0.70+deontic` | 0.9036 | **0.8416** | 0.8949 | 0.0602 | 0.0300 | +0.0266 | 9.06 |
| 5 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8--logreg->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0573 | 0.0318 | +0.0266 | 13.66 |
| 6 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8--logreg->model2vec--logreg)@h0.70+deontic` | 0.9036 | **0.8416** | 0.8949 | 0.0574 | 0.0318 | +0.0266 | 13.66 |
| 7 | `model2vec--logreg+deontic` | 0.8916 | **0.8149** | 0.8813 | 0.0712 | 0.0270 | +0.0000 | - |
| 8 | `model2vec--logreg` | 0.8916 | **0.8149** | 0.8813 | 0.0717 | 0.0273 | +0.0000 | - |
| 9 | `margin_seq(model2vec--logreg->minilm_int8--logreg->tfidf+ling26--logreg+ts)@d0.50+deontic` | 0.8795 | **0.8146** | 0.8685 | 0.0299 | 0.0452 | -0.0003 | 2.63 |
| 10 | `margin_seq(model2vec--logreg->minilm_int8--logreg->tfidf+ling26--logreg+ts)@d0.50` | 0.8795 | **0.8146** | 0.8685 | 0.0294 | 0.0456 | -0.0003 | 2.63 |
| 11 | `agree(minilm_int8--logreg,model2vec--logreg)|tfidf+ling26--logreg+ts+logpool` | 0.8795 | **0.8103** | 0.8697 | 0.0766 | 0.0222 | -0.0047 | 6.45 |
| 12 | `agree(model2vec--logreg,minilm_int8--logreg)|tfidf+ling26--logreg+ts+logpool` | 0.8795 | **0.8103** | 0.8697 | 0.0766 | 0.0222 | -0.0047 | 6.45 |
| 13 | `res_seq(tfidf+ling26--logreg+ts->model2vec--logreg->minilm_int8--logreg)@t0.85` | 0.8675 | **0.7984** | 0.8557 | 0.0705 | 0.0347 | -0.0165 | 12.98 |
| 14 | `res_seq(tfidf+ling26--logreg+ts->minilm_int8--logreg->model2vec--logreg)@t0.85` | 0.8675 | **0.7984** | 0.8557 | 0.0710 | 0.0365 | -0.0165 | 13.49 |
| 15 | `agree(tfidf+ling26--logreg+ts,model2vec--logreg)|minilm_int8--logreg+logpool` | 0.8675 | **0.7938** | 0.8560 | 0.0923 | 0.0218 | -0.0211 | 13.01 |
| 16 | `agree(model2vec--logreg,tfidf+ling26--logreg+ts)|minilm_int8--logreg+logpool` | 0.8675 | **0.7938** | 0.8560 | 0.0923 | 0.0218 | -0.0211 | 13.01 |
| 17 | `res_seq(model2vec--logreg->tfidf+ling26--logreg+ts->minilm_int8--logreg)@t0.85` | 0.8675 | **0.7938** | 0.8560 | 0.0719 | 0.0304 | -0.0211 | 5.27 |
| 18 | `res_seq(model2vec--logreg->minilm_int8--logreg->tfidf+ling26--logreg+ts)@t0.85` | 0.8675 | **0.7938** | 0.8560 | 0.0718 | 0.0310 | -0.0211 | 4.64 |
| 19 | `margin_seq(minilm_int8--logreg->tfidf+ling26--logreg+ts->model2vec--logreg)@d0.50` | 0.8434 | **0.7925** | 0.8288 | 0.0951 | 0.0518 | -0.0225 | 6.08 |
| 20 | `margin_seq(minilm_int8--logreg->tfidf+ling26--logreg+ts->model2vec--logreg)@d0.50+deontic` | 0.8434 | **0.7925** | 0.8288 | 0.0951 | 0.0518 | -0.0225 | 6.08 |
| 21 | `margin_seq(tfidf+ling26--logreg+ts->minilm_int8--logreg->model2vec--logreg)@d0.50` | 0.8434 | **0.7899** | 0.8292 | 0.0883 | 0.0574 | -0.0250 | 12.63 |
| 22 | `margin_seq(tfidf+ling26--logreg+ts->minilm_int8--logreg->model2vec--logreg)@d0.50+deontic` | 0.8434 | **0.7899** | 0.8292 | 0.0882 | 0.0574 | -0.0250 | 12.63 |
| 23 | `margin_seq(model2vec--logreg->tfidf+ling26--logreg+ts->minilm_int8--logreg)@d0.50+deontic` | 0.8554 | **0.7888** | 0.8428 | 0.0246 | 0.0462 | -0.0262 | 3.16 |
| 24 | `margin_seq(model2vec--logreg->tfidf+ling26--logreg+ts->minilm_int8--logreg)@d0.50` | 0.8554 | **0.7888** | 0.8428 | 0.0240 | 0.0466 | -0.0262 | 3.16 |
| 25 | `res_seq(minilm_int8--logreg->model2vec--logreg->tfidf+ling26--logreg+ts)@t0.85` | 0.8554 | **0.7868** | 0.8430 | 0.0780 | 0.0343 | -0.0282 | 7.23 |
