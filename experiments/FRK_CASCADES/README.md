# Cascadas secuenciales permutadas (`NCL-EVAL-1.1`)

> 6 permutaciones × 3 umbrales (`0.50`, `0.70`, `0.85`) sobre `semantic_v0.2` (sin tocar `blind`).

| # | Orden de cascada | Acc | Macro-F1 | MCC | ECE | Sinergia F1 | Etapas medias | Lat. esp. (ms) | Salida [E1, E2, E3] |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `seq(tfidf+ling26--logreg+ts->minilm_int8--logreg->model2vec--logreg)@t0.85` | 0.8916 | **0.8422** | 0.8816 | 0.0699 | +0.0272 | 1.71 | 13.48 | 55%/18%/27% |
| 2 | `seq(minilm_int8--logreg->tfidf+ling26--logreg+ts->model2vec--logreg)@t0.85` | 0.8916 | **0.8331** | 0.8819 | 0.0696 | +0.0181 | 1.69 | 8.32 | 58%/16%/27% |
| 3 | `seq(model2vec--logreg->minilm_int8--logreg->tfidf+ling26--logreg+ts)@t0.50` | 0.8795 | **0.8098** | 0.8689 | 0.0421 | -0.0051 | 1.19 | 1.54 | 87%/7%/6% |
| 4 | `seq(model2vec--logreg->minilm_int8--logreg->tfidf+ling26--logreg+ts)@t0.70` | 0.8675 | **0.8052** | 0.8557 | 0.0447 | -0.0098 | 1.35 | 2.67 | 78%/8%/13% |
| 5 | `seq(model2vec--logreg->tfidf+ling26--logreg+ts->minilm_int8--logreg)@t0.50` | 0.8675 | **0.7864** | 0.8558 | 0.0244 | -0.0285 | 1.17 | 2.10 | 87%/10%/4% |
| 6 | `seq(minilm_int8--logreg->model2vec--logreg->tfidf+ling26--logreg+ts)@t0.70` | 0.8313 | **0.7755** | 0.8159 | 0.0833 | -0.0395 | 1.37 | 4.85 | 76%/11%/13% |
| 7 | `seq(model2vec--logreg->tfidf+ling26--logreg+ts->minilm_int8--logreg)@t0.70` | 0.8434 | **0.7752** | 0.8301 | 0.0347 | -0.0398 | 1.34 | 3.38 | 78%/10%/12% |
| 8 | `seq(tfidf+ling26--logreg+ts->minilm_int8--logreg->model2vec--logreg)@t0.50` | 0.8313 | **0.7712** | 0.8158 | 0.0587 | -0.0437 | 1.12 | 12.24 | 92%/5%/4% |
| 9 | `seq(model2vec--logreg->minilm_int8--logreg->tfidf+ling26--logreg+ts)@t0.85` | 0.8434 | **0.7677** | 0.8291 | 0.0741 | -0.0473 | 1.58 | 4.35 | 66%/10%/24% |
| 10 | `seq(minilm_int8--logreg->tfidf+ling26--logreg+ts->model2vec--logreg)@t0.70` | 0.8313 | **0.7653** | 0.8159 | 0.1052 | -0.0496 | 1.34 | 6.09 | 76%/14%/10% |
| 11 | `seq(minilm_int8--logreg->model2vec--logreg->tfidf+ling26--logreg+ts)@t0.85` | 0.8313 | **0.7593** | 0.8158 | 0.0902 | -0.0557 | 1.66 | 6.22 | 58%/18%/24% |
| 12 | `seq(tfidf+ling26--logreg+ts->minilm_int8--logreg->model2vec--logreg)@t0.70` | 0.8313 | **0.7592** | 0.8165 | 0.1053 | -0.0557 | 1.35 | 12.80 | 75%/16%/10% |
| 13 | `seq(tfidf+ling26--logreg+ts->model2vec--logreg->minilm_int8--logreg)@t0.50` | 0.8193 | **0.7569** | 0.8030 | 0.0480 | -0.0580 | 1.12 | 12.11 | 92%/5%/4% |
| 14 | `seq(tfidf+ling26--logreg+ts->model2vec--logreg->minilm_int8--logreg)@t0.85` | 0.8193 | **0.7433** | 0.8048 | 0.0854 | -0.0716 | 1.67 | 12.86 | 55%/22%/23% |
| 15 | `seq(model2vec--logreg->tfidf+ling26--logreg+ts->minilm_int8--logreg)@t0.85` | 0.8193 | **0.7390** | 0.8054 | 0.0783 | -0.0759 | 1.57 | 5.16 | 66%/11%/23% |
| 16 | `seq(minilm_int8--logreg->tfidf+ling26--logreg+ts->model2vec--logreg)@t0.50` | 0.7952 | **0.7213** | 0.7786 | 0.0984 | -0.0937 | 1.14 | 4.48 | 89%/7%/4% |
| 17 | `seq(minilm_int8--logreg->model2vec--logreg->tfidf+ling26--logreg+ts)@t0.50` | 0.7952 | **0.7177** | 0.7785 | 0.0979 | -0.0972 | 1.17 | 3.93 | 89%/5%/6% |
| 18 | `seq(tfidf+ling26--logreg+ts->model2vec--logreg->minilm_int8--logreg)@t0.70` | 0.7952 | **0.7077** | 0.7774 | 0.0748 | -0.1072 | 1.37 | 12.44 | 75%/13%/12% |
