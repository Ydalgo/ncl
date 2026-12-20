# Frankenstein v6 — `laya-multilingual-onnx-int4` (mmBERT-base 4-bit) (`NCL-EVAL-1.1`)

> Tamaño real: **240,6 MB**. Carga en frío: **2455 ms**. Latencia `test`: P50 **256.0 ms** · P95 **476.6 ms** · P99 **715.8 ms**. Temperatura `val`: **10.000**. Tiempo total script: **103.6 s**. Total SQLite: **2307**.

> **Nota honesta sobre `gliclass-small-v1.0`:** su snapshot local contiene el ONNX INT8 (174,1 MB, vocab DeBERTa-v3-small 128k), pero carece de `tokenizer.json` en caché, por lo que queda bloqueado en modo 100 % offline.

## 1. Baseline puro de `laya-multilingual-onnx-int4`

| Modelo puro | Split | Acc | Macro-F1 | MCC | ECE | AURC |
|---|---|---|---|---|---|---|
| `laya_int4--zeroshot` | `test` | 0.1928 | **0.1351** | 0.1359 | 0.1418 | 0.6392 |
| `laya_int4--zeroshot` | `transfer` | 0.0816 | **0.0510** | 0.0253 | 0.2605 | 0.8858 |
| `laya_int4--zeroshot+ts` | `test` | 0.1928 | **0.1351** | 0.1359 | 0.1114 | 0.6393 |
| `laya_int4--zeroshot+ts` | `transfer` | 0.0816 | **0.0510** | 0.0253 | 0.0405 | 0.8858 |

## 2. Top 15 en `test` (con Laya INT4 en la batidora)

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `seq(tfidf+ling26--logreg+ts->laya_int4--zeroshot+ts->model2vec--logreg)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 2 | `seq(laya_int4--zeroshot+ts->tfidf+ling26--logreg+ts->model2vec--logreg)@t0.85` | 0.9036 | **0.8506** | 0.8947 | 0.0782 | 0.0346 | +0.0357 |
| 3 | `entropy_seq(tfidf+ling26--logreg+ts->laya_int4--zeroshot+ts->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 4 | `entropy_seq(laya_int4--zeroshot+ts->tfidf+ling26--logreg+ts->model2vec--logreg)@h0.70` | 0.9036 | **0.8416** | 0.8949 | 0.0710 | 0.0308 | +0.0266 |
| 5 | `res_seq(tfidf+ling26--logreg+ts->model2vec--logreg->laya_int4--zeroshot+ts)@t0.85` | 0.8916 | **0.8246** | 0.8821 | 0.0950 | 0.0341 | +0.0097 |
| 6 | `res_seq(tfidf+ling26--logreg+ts->laya_int4--zeroshot+ts->model2vec--logreg)@t0.85` | 0.8916 | **0.8246** | 0.8821 | 0.1110 | 0.0425 | +0.0097 |
| 7 | `margin_seq(laya_int4--zeroshot+ts->model2vec--logreg->tfidf+ling26--logreg+ts)@d0.50` | 0.8795 | **0.8168** | 0.8688 | 0.0345 | 0.0460 | +0.0019 |
| 8 | `margin_seq(model2vec--logreg->laya_int4--zeroshot+ts->tfidf+ling26--logreg+ts)@d0.50` | 0.8795 | **0.8168** | 0.8688 | 0.0345 | 0.0460 | +0.0019 |
| 9 | `agree(laya_int4--zeroshot+ts,model2vec--logreg)|tfidf+ling26--logreg+ts+logpool` | 0.8916 | **0.8160** | 0.8817 | 0.2047 | 0.0224 | +0.0011 |
| 10 | `agree(model2vec--logreg,laya_int4--zeroshot+ts)|tfidf+ling26--logreg+ts+logpool` | 0.8916 | **0.8160** | 0.8817 | 0.2047 | 0.0224 | +0.0011 |
| 11 | `agree(tfidf+ling26--logreg+ts,model2vec--logreg)|laya_int4--zeroshot+ts+logpool` | 0.8916 | **0.8153** | 0.8821 | 0.0794 | 0.0197 | +0.0004 |
| 12 | `agree(model2vec--logreg,tfidf+ling26--logreg+ts)|laya_int4--zeroshot+ts+logpool` | 0.8916 | **0.8153** | 0.8821 | 0.0794 | 0.0197 | +0.0004 |
| 13 | `logpool(tfidf+ling26--logreg+ts,laya_int4--zeroshot+ts,model2vec--logreg)` | 0.8916 | **0.8153** | 0.8821 | 0.1786 | 0.0206 | +0.0004 |
| 14 | `res_seq(laya_int4--zeroshot+ts->tfidf+ling26--logreg+ts->model2vec--logreg)@t0.85` | 0.8916 | **0.8153** | 0.8821 | 0.1786 | 0.0206 | +0.0004 |
| 15 | `res_seq(laya_int4--zeroshot+ts->model2vec--logreg->tfidf+ling26--logreg+ts)@t0.85` | 0.8916 | **0.8153** | 0.8821 | 0.1811 | 0.0206 | +0.0004 |

## 3. Top 10 en `transfer`

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `agree(minilm_int8--cos_proto,laya_int4--zeroshot+ts)|tfidf+ling26--logreg+ts+replace` | 0.8980 | **0.8056** | 0.8885 | 0.1508 | 0.0150 | +0.0737 |
| 2 | `agree(laya_int4--zeroshot+ts,minilm_int8--cos_proto)|tfidf+ling26--logreg+ts+replace` | 0.8980 | **0.8056** | 0.8885 | 0.1508 | 0.0150 | +0.0737 |
| 3 | `agree(minilm_int8--cos_proto,laya_int4--zeroshot+ts)|tfidf+ling26--logreg+ts+logpool` | 0.8776 | **0.7644** | 0.8670 | 0.4609 | 0.0176 | +0.0325 |
| 4 | `agree(laya_int4--zeroshot+ts,minilm_int8--cos_proto)|tfidf+ling26--logreg+ts+logpool` | 0.8776 | **0.7644** | 0.8670 | 0.4609 | 0.0176 | +0.0325 |
| 5 | `agree(minilm_int8--cos_proto,laya_int4--zeroshot+ts)|model2vec--logreg+replace` | 0.8776 | **0.7626** | 0.8662 | 0.1573 | 0.0185 | +0.0778 |
| 6 | `agree(laya_int4--zeroshot+ts,minilm_int8--cos_proto)|model2vec--logreg+replace` | 0.8776 | **0.7626** | 0.8662 | 0.1573 | 0.0185 | +0.0778 |
| 7 | `agree(minilm_int8--cos_proto,laya_int4--zeroshot+ts)|model2vec--logreg+logpool` | 0.8776 | **0.7538** | 0.8664 | 0.4569 | 0.0202 | +0.0690 |
| 8 | `agree(laya_int4--zeroshot+ts,minilm_int8--cos_proto)|model2vec--logreg+logpool` | 0.8776 | **0.7538** | 0.8664 | 0.4569 | 0.0202 | +0.0690 |
| 9 | `agree(tfidf+ling26--logreg+ts,model2vec--logreg)|laya_int4--zeroshot+ts+logpool` | 0.8776 | **0.7533** | 0.8659 | 0.1041 | 0.0134 | +0.0214 |
| 10 | `agree(model2vec--logreg,tfidf+ling26--logreg+ts)|laya_int4--zeroshot+ts+logpool` | 0.8776 | **0.7533** | 0.8659 | 0.1041 | 0.0134 | +0.0214 |
