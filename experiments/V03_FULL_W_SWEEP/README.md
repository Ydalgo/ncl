# Barrido completo `semantic_v0.3` × 5 pesos plata (`w ∈ {0, 0.10, 0.25, 0.50, 1.00}`)

> Tiempo total: **145.9 s** (1710 registros). Total SQLite: **6377**.

## 1. Mejor receta por peso `w` (`test n=172`)

| `w` | Mejor receta | Acc | Macro-F1 | MCC | `dempster` err. sil. (all / core) | Acepta local |
|---:|---|---:|---:|---:|---|---:|
| **0.00** | `agree(a0+_sgl,mlm_lda)|m2v_lr+logpool@w0.00` | 0.9302 | **0.8848** | 0.9209 | **0 / 0** | 61.1% |
| **0.10** | `logpool(a0+_sgl,mlm_mahal,m2v_lr)@w0.10` | 0.9302 | **0.8847** | 0.9205 | **0 / 0** | 69.8% |
| **0.25** | `agree(a0+_sgl,m2v_lr)|mlm_mahal+logpool@w0.25` | 0.9244 | **0.8773** | 0.9139 | **2 / 2** | 75.0% |
| **0.50** | `linpool(a0+_sgl,mlm_mahal,m2v_lr)@w0.50` | 0.9244 | **0.8749** | 0.9140 | **2 / 1** | 75.6% |
| **1.00** | `agree(a0+_sgl,m2v_lr)|mlm_mahal+logpool@w1.00` | 0.9302 | **0.8848** | 0.9207 | **2 / 1** | 74.4% |

## 2. Top 15 global en `test` (`n=172`)

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `agree(a0+_sgl,m2v_lr)|mlm_mahal+logpool@w1.00` | 0.9302 | **0.8848** | 0.9207 | 0.0522 | 0.0113 | +0.1067 |
| 2 | `agree(m2v_lr,a0+_sgl)|mlm_mahal+logpool@w1.00` | 0.9302 | **0.8848** | 0.9207 | 0.0522 | 0.0113 | +0.1067 |
| 3 | `agree(a0+_sgl,mlm_lda)|m2v_lr+logpool@w0.00` | 0.9302 | **0.8848** | 0.9209 | 0.1096 | 0.0153 | +0.1101 |
| 4 | `agree(mlm_lda,a0+_sgl)|m2v_lr+logpool@w0.00` | 0.9302 | **0.8848** | 0.9209 | 0.1096 | 0.0153 | +0.1101 |
| 5 | `res_seq(mlm_mahal->a0+_sgl->m2v_lr)@t0.85@w0.10` | 0.9302 | **0.8847** | 0.9205 | 0.0941 | 0.0086 | +0.0931 |
| 6 | `logpool(a0+_sgl,mlm_mahal,m2v_lr)@w0.10` | 0.9302 | **0.8847** | 0.9205 | 0.0922 | 0.0087 | +0.0931 |
| 7 | `res_seq(mlm_mahal->m2v_lr->a0+_sgl)@t0.85@w0.10` | 0.9302 | **0.8847** | 0.9205 | 0.1096 | 0.0088 | +0.0931 |
| 8 | `agree(a0+_sgl,mlm_mahal)|m2v_lr+logpool@w0.10` | 0.9302 | **0.8847** | 0.9205 | 0.0840 | 0.0095 | +0.0931 |
| 9 | `agree(mlm_mahal,a0+_sgl)|m2v_lr+logpool@w0.10` | 0.9302 | **0.8847** | 0.9205 | 0.0840 | 0.0095 | +0.0931 |
| 10 | `agree(a0+_sgl,m2v_lr)|mlm_mahal+logpool@w0.10` | 0.9302 | **0.8847** | 0.9205 | 0.0716 | 0.0100 | +0.0931 |
| 11 | `agree(m2v_lr,a0+_sgl)|mlm_mahal+logpool@w0.10` | 0.9302 | **0.8847** | 0.9205 | 0.0716 | 0.0100 | +0.0931 |
| 12 | `agree(a0+_sgl,m2v_lr)|mlm_lda+logpool@w0.00` | 0.9244 | **0.8804** | 0.9142 | 0.0910 | 0.0104 | +0.1057 |
| 13 | `agree(m2v_lr,a0+_sgl)|mlm_lda+logpool@w0.00` | 0.9244 | **0.8804** | 0.9142 | 0.0910 | 0.0104 | +0.1057 |
| 14 | `res_seq(a0+_sgl->m2v_lr->mlm_mahal)@t0.85@w0.00` | 0.9302 | **0.8799** | 0.9206 | 0.0761 | 0.0138 | +0.1052 |
| 15 | `res_seq(a0+_sgl->mlm_mahal->m2v_lr)@t0.85@w0.00` | 0.9302 | **0.8799** | 0.9206 | 0.0814 | 0.0148 | +0.1052 |

## 3. Top 10 global en `transfer` (`n=88`)

| # | Receta / topología | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 |
|---|---|---|---|---|---|---|---|
| 1 | `bma(mlm_mahal,m2v_en,a0+_sgl)@w0.00` | 0.9432 | **0.8764** | 0.9348 | 0.2086 | 0.0087 | +0.1216 |
| 2 | `dempster(mlm_mahal,m2v_en,a0+_sgl)@w0.50` | 0.9318 | **0.8736** | 0.9217 | 0.0503 | 0.0095 | +0.1253 |
| 3 | `bma(mlm_mahal,m2v_en,a0+_sgl)@w0.50` | 0.9318 | **0.8736** | 0.9217 | 0.1502 | 0.0106 | +0.1253 |
| 4 | `dempster(mlm_mahal,m2v_en,a0+_sgl)@w1.00` | 0.9205 | **0.8668** | 0.9082 | 0.0549 | 0.0124 | +0.1244 |
| 5 | `linpool(mlm_mahal,m2v_en,a0+_sgl)@w0.00` | 0.9432 | **0.8666** | 0.9350 | 0.2602 | 0.0089 | +0.1118 |
| 6 | `bma(mlm_mahal,m2v_en,a0+_sgl)@w0.10` | 0.9205 | **0.8626** | 0.9086 | 0.1805 | 0.0093 | +0.1127 |
| 7 | `bma(mlm_mahal,m2v_en,a0+_sgl)@w0.25` | 0.9205 | **0.8626** | 0.9086 | 0.1595 | 0.0109 | +0.1170 |
| 8 | `dempster(mlm_mahal,m2v_en,a0+_sgl)@w0.00` | 0.9432 | **0.8616** | 0.9345 | 0.1010 | 0.0079 | +0.1068 |
| 9 | `margin_seq(a0+_sgl->m2v_en->mlm_mahal)@d0.50@w0.00` | 0.9318 | **0.8598** | 0.9222 | 0.0494 | 0.0071 | +0.1050 |
| 10 | `bma(mlm_mahal,m2v_en,a0+_sgl)@w1.00` | 0.9205 | **0.8585** | 0.9084 | 0.1475 | 0.0131 | +0.1162 |
