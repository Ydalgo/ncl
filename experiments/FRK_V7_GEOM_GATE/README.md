# Frankenstein v7 — Mahalanobis regularizada, Prototipos Esféricos y Entropy Gating (`NCL-EVAL-1.1`)

> Tiempo total: **23.3 s** (196 registros). Mejores geometrías en `val`: `minilm_int8--mahal_oas`, `model2vec--mahal_oas`. Total SQLite: **2503**.

## 1. Baselines puros nuevos (`test`)

| Modelo puro | Acc | Macro-F1 | MCC | ECE | AURC |
|---|---|---|---|---|---|
| `model2vec--mahal_oas` | 0.8193 | **0.7111** | 0.8019 | 0.7146 | 0.0635 |
| `model2vec--mahal_ledoit_wolf` | 0.8193 | **0.7111** | 0.8019 | 0.7141 | 0.0635 |
| `minilm_int8--mahal_oas` | 0.7711 | **0.7028** | 0.7514 | 0.6786 | 0.0824 |
| `minilm_int8--mahal_ledoit_wolf` | 0.7711 | **0.7028** | 0.7514 | 0.6786 | 0.0826 |
| `model2vec--mahal_diag` | 0.6867 | **0.6215** | 0.6601 | 0.6023 | 0.2213 |
| `model2vec--spherical_proto` | 0.6506 | **0.6009** | 0.6229 | 0.2688 | 0.2106 |
| `minilm_int8--mahal_diag` | 0.5181 | **0.4625** | 0.4809 | 0.4329 | 0.2941 |
| `minilm_int8--spherical_proto` | 0.5060 | **0.4487** | 0.4670 | 0.3482 | 0.2883 |

## 2. Top 10 Entropy+Margin+Cost Gating (`test`)

| Gate | Acc | Macro-F1 | MCC | ECE | Lat. esperada (ms) |
|---|---|---|---|---|---:|
| `egate(model2vec--logreg->minilm_int8--cos_proto->tfidf+ling26--logreg+ts)@h0.75_m0.20` | 0.8795 | **0.8168** | 0.8688 | 0.0382 | 1.01 |
| `egate(minilm_int8--cos_proto->model2vec--logreg->tfidf+ling26--logreg+ts)@h0.75_m0.20` | 0.8795 | **0.8168** | 0.8688 | 0.0382 | 3.67 |
| `egate(model2vec--logreg->tfidf+ling26--logreg+ts->minilm_int8--cos_proto)@h0.95_m0.10` | 0.8795 | **0.8071** | 0.8685 | 0.0446 | 0.44 |
| `egate(model2vec--logreg->minilm_int8--cos_proto->tfidf+ling26--logreg+ts)@h0.95_m0.10` | 0.8795 | **0.8071** | 0.8685 | 0.0446 | 0.75 |
| `egate(minilm_int8--cos_proto->model2vec--logreg->tfidf+ling26--logreg+ts)@h0.95_m0.10` | 0.8795 | **0.8071** | 0.8685 | 0.0446 | 3.64 |
| `egate(model2vec--logreg->minilm_int8--cos_proto->tfidf+ling26--logreg+ts)@h0.55_m0.30` | 0.8675 | **0.7952** | 0.8553 | 0.0409 | 1.22 |
| `egate(minilm_int8--cos_proto->model2vec--logreg->tfidf+ling26--logreg+ts)@h0.55_m0.30` | 0.8675 | **0.7952** | 0.8553 | 0.0409 | 3.69 |
| `egate(tfidf+ling26--logreg+ts->minilm_int8--cos_proto->model2vec--logreg)@h0.75_m0.20` | 0.8313 | **0.7742** | 0.8155 | 0.0599 | 0.70 |
| `egate(minilm_int8--cos_proto->tfidf+ling26--logreg+ts->model2vec--logreg)@h0.75_m0.20` | 0.8313 | **0.7742** | 0.8155 | 0.0599 | 3.63 |
| `egate(model2vec--logreg->tfidf+ling26--logreg+ts->minilm_int8--cos_proto)@h0.75_m0.20` | 0.8434 | **0.7648** | 0.8287 | 0.0306 | 0.62 |

## 3. Top 12 global en `test`

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `seq(tfidf+ling26--logreg+ts->minilm_int8--mahal_oas->model2vec--logreg)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 2 | `seq(minilm_int8--mahal_oas->tfidf+ling26--logreg+ts->model2vec--logreg)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 3 | `entropy_seq(tfidf+ling26--logreg+ts->minilm_int8--mahal_oas->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 4 | `entropy_seq(minilm_int8--mahal_oas->tfidf+ling26--logreg+ts->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 5 | `res_seq(tfidf+ling26--logreg+ts->model2vec--logreg->minilm_int8--mahal_oas)@t0.85` | 0.8916 | **0.8246** | 0.8821 | 0.0931 | 0.0344 | +0.0097 |
| 6 | `res_seq(tfidf+ling26--logreg+ts->minilm_int8--mahal_oas->model2vec--logreg)@t0.85` | 0.8916 | **0.8246** | 0.8821 | 0.1072 | 0.0426 | +0.0097 |
| 7 | `agree(tfidf+ling26--logreg+ts,minilm_int8--mahal_oas)|model2vec--logreg+replace` | 0.8916 | **0.8184** | 0.8813 | 0.2674 | 0.1197 | +0.0035 |
| 8 | `agree(minilm_int8--mahal_oas,tfidf+ling26--logreg+ts)|model2vec--logreg+replace` | 0.8916 | **0.8184** | 0.8813 | 0.2674 | 0.1197 | +0.0035 |
| 9 | `margin_seq(minilm_int8--mahal_oas->model2vec--logreg->tfidf+ling26--logreg+ts)@d0.50` | 0.8795 | **0.8168** | 0.8688 | 0.0345 | 0.0460 | +0.0019 |
| 10 | `margin_seq(model2vec--logreg->minilm_int8--mahal_oas->tfidf+ling26--logreg+ts)@d0.50` | 0.8795 | **0.8168** | 0.8688 | 0.0345 | 0.0460 | +0.0019 |
| 11 | `egate(minilm_int8--cos_proto->model2vec--logreg->tfidf+ling26--logreg+ts)@h0.75_m0.20` | 0.8795 | **0.8168** | 0.8688 | 0.0382 | 0.0473 | +0.0019 |
| 12 | `egate(model2vec--logreg->minilm_int8--cos_proto->tfidf+ling26--logreg+ts)@h0.75_m0.20` | 0.8795 | **0.8168** | 0.8688 | 0.0382 | 0.0473 | +0.0019 |
