# Reevaluación completa `V03_GOLD_FULL` (`semantic_v0.3_gold`)

> **Etiquetas humanas aplicadas (sin fuga a `train`/`val`):** `test`: 25 corregidas · `transfer`: 15 corregidas.
> **Ejecuciones medidas:** 960 en **95.0 s**. Total SQLite: **7337**.

## 1. Comparativa `w=0.00` vs `w=0.10` en examen humano

| `w` | Mejor `test` | Acc | Macro-F1 | MCC | `dempster` err. sil. (`test` / `transfer`) | Acepta local (`test` / `transfer`) |
|---:|---|---:|---:|---:|---|---|
| **0.00** | `agree(a0+_sgl,mlm_sph_proto)|m2v_lr+logpool@w0.00` | 0.8314 | **0.7233** | 0.8069 | **0 / 0** | 61.1% / 65.9% |
| **0.10** | `linpool(char_wb,mlm_mahal,m2v_lr)@w0.10` | 0.8198 | **0.7382** | 0.7949 | **0 / 0** | 69.8% / 75.0% |

## 2. Ranking de TODOS los modelos puros (`test gold`, `w=0.10`)

| # | Modelo puro | Acc | Macro-F1 | MCC | ECE | AURC |
|---|---|---|---|---|---|---|
| 1 | `a0+@w0.10` | 0.8023 | **0.6670** | 0.7748 | 0.0962 | 0.0379 |
| 2 | `a0+_sgl@w0.10` | 0.7907 | **0.6583** | 0.7617 | 0.1103 | 0.0395 |
| 3 | `mlm_lda@w0.10` | 0.7267 | **0.6196** | 0.6877 | 0.0926 | 0.1037 |
| 4 | `m2v_lr@w0.10` | 0.7674 | **0.6131** | 0.7339 | 0.0718 | 0.0719 |
| 5 | `char_wb@w0.10` | 0.6977 | **0.6046** | 0.6552 | 0.1283 | 0.1195 |
| 6 | `comp_nb@w0.10` | 0.7093 | **0.5990** | 0.6685 | 0.1016 | 0.1046 |
| 7 | `mlm_lr@w0.10` | 0.7093 | **0.5860** | 0.6688 | 0.0924 | 0.0963 |
| 8 | `m2v_en@w0.10` | 0.7326 | **0.5666** | 0.6932 | 0.0740 | 0.1053 |
| 9 | `m2v_mahal@w0.10` | 0.6860 | **0.5598** | 0.6479 | 0.1932 | 0.1472 |
| 10 | `mlm_svc_rbf@w0.10` | 0.6570 | **0.5239** | 0.6086 | 0.0975 | 0.1114 |
| 11 | `m2v_cos_proto@w0.10` | 0.6570 | **0.5119** | 0.6115 | 0.2791 | 0.1350 |
| 12 | `m2v_sph_proto@w0.10` | 0.6570 | **0.5119** | 0.6115 | 0.2791 | 0.1350 |
| 13 | `mlm_mahal@w0.10` | 0.5930 | **0.4719** | 0.5428 | 0.1275 | 0.1671 |
| 14 | `mlm_mlp64@w0.10` | 0.6628 | **0.4424** | 0.6123 | 0.1969 | 0.1109 |
| 15 | `mlm_cos_proto@w0.10` | 0.5523 | **0.4085** | 0.5000 | 0.3943 | 0.2173 |
| 16 | `mlm_sph_proto@w0.10` | 0.5523 | **0.4085** | 0.5000 | 0.3943 | 0.2173 |
| 17 | `mlm_poincare@w0.10` | 0.5349 | **0.4075** | 0.4800 | 0.4074 | 0.2420 |
| 18 | `mlm_knn@w0.10` | 0.5233 | **0.3251** | 0.4509 | 0.1599 | 0.2370 |
| 19 | `mlm_laplacian@w0.10` | 0.4244 | **0.1013** | 0.3080 | 0.1877 | 0.2827 |
| 20 | `mlm_sinkhorn@w0.10` | 0.1163 | **0.0908** | 0.0523 | 0.0446 | 0.8489 |

## 3. Top 15 híbridos/topologías en `test gold`

| # | Receta | Acc | Macro-F1 | MCC | ECE | AURC |
|---|---|---|---|---|---|---|
| 1 | `shapley(char_wb,mlm_mahal,m2v_lr)@w0.10` | 0.8198 | **0.7382** | 0.7949 | 0.1544 | 0.0555 |
| 2 | `linpool(char_wb,mlm_mahal,m2v_lr)@w0.10` | 0.8198 | **0.7382** | 0.7949 | 0.1654 | 0.0564 |
| 3 | `bma(char_wb,mlm_mahal,m2v_lr)@w0.10` | 0.8198 | **0.7365** | 0.7947 | 0.1266 | 0.0526 |
| 4 | `dempster(char_wb,mlm_mahal,m2v_lr)@w0.10` | 0.8140 | **0.7318** | 0.7878 | 0.0623 | 0.0543 |
| 5 | `res_seq(mlm_sph_proto->a0+_sgl->m2v_lr)@t0.85@w0.10` | 0.8314 | **0.7240** | 0.8069 | 0.0787 | 0.0308 |
| 6 | `logpool(a0+_sgl,mlm_sph_proto,m2v_lr)@w0.10` | 0.8314 | **0.7240** | 0.8069 | 0.0699 | 0.0312 |
| 7 | `res_seq(mlm_sph_proto->m2v_lr->a0+_sgl)@t0.85@w0.10` | 0.8314 | **0.7240** | 0.8069 | 0.0847 | 0.0312 |
| 8 | `agree(a0+_sgl,m2v_lr)|mlm_sph_proto+logpool@w0.10` | 0.8314 | **0.7240** | 0.8069 | 0.0776 | 0.0322 |
| 9 | `agree(m2v_lr,a0+_sgl)|mlm_sph_proto+logpool@w0.10` | 0.8314 | **0.7240** | 0.8069 | 0.0776 | 0.0322 |
| 10 | `agree(a0+_sgl,mlm_sph_proto)|m2v_lr+logpool@w0.00` | 0.8314 | **0.7233** | 0.8069 | 0.0913 | 0.0367 |
| 11 | `agree(mlm_sph_proto,a0+_sgl)|m2v_lr+logpool@w0.00` | 0.8314 | **0.7233** | 0.8069 | 0.0913 | 0.0367 |
| 12 | `agree(a0+_sgl,m2v_lr)|mlm_lda+logpool@w0.00` | 0.8314 | **0.7219** | 0.8080 | 0.0779 | 0.0305 |
| 13 | `agree(m2v_lr,a0+_sgl)|mlm_lda+logpool@w0.00` | 0.8314 | **0.7219** | 0.8080 | 0.0779 | 0.0305 |
| 14 | `res_seq(a0+_sgl->m2v_lr->mlm_sph_proto)@t0.85@w0.10` | 0.8314 | **0.7216** | 0.8072 | 0.0971 | 0.0334 |
| 15 | `res_seq(a0+_sgl->mlm_sph_proto->m2v_lr)@t0.85@w0.10` | 0.8314 | **0.7216** | 0.8072 | 0.0814 | 0.0345 |

## 4. Top 10 en `transfer gold`

| # | Receta | Acc | Macro-F1 | MCC | ECE | AURC |
|---|---|---|---|---|---|---|
| 1 | `agree(a0+_sgl,mlm_sph_proto)|m2v_lr+logpool@w0.00` | 0.8523 | **0.8352** | 0.8322 | 0.1574 | 0.0275 |
| 2 | `agree(mlm_sph_proto,a0+_sgl)|m2v_lr+logpool@w0.00` | 0.8523 | **0.8352** | 0.8322 | 0.1574 | 0.0275 |
| 3 | `res_seq(mlm_sph_proto->a0+_sgl->m2v_lr)@t0.85@w0.00` | 0.8523 | **0.8331** | 0.8318 | 0.1278 | 0.0301 |
| 4 | `logpool(a0+_sgl,mlm_sph_proto,m2v_lr)@w0.00` | 0.8523 | **0.8331** | 0.8318 | 0.1266 | 0.0305 |
| 5 | `res_seq(mlm_sph_proto->m2v_lr->a0+_sgl)@t0.85@w0.00` | 0.8523 | **0.8331** | 0.8318 | 0.1346 | 0.0305 |
| 6 | `agree(a0+_sgl,m2v_lr)|mlm_sph_proto+logpool@w0.00` | 0.8523 | **0.8331** | 0.8318 | 0.0973 | 0.0313 |
| 7 | `agree(m2v_lr,a0+_sgl)|mlm_sph_proto+logpool@w0.00` | 0.8523 | **0.8331** | 0.8318 | 0.0973 | 0.0313 |
| 8 | `res_seq(m2v_lr->a0+_sgl->mlm_sph_proto)@t0.85@w0.00` | 0.8523 | **0.8331** | 0.8318 | 0.1033 | 0.0335 |
| 9 | `res_seq(m2v_lr->mlm_sph_proto->a0+_sgl)@t0.85@w0.00` | 0.8523 | **0.8331** | 0.8318 | 0.0988 | 0.0431 |
| 10 | `res_seq(a0+_sgl->mlm_sph_proto->m2v_lr)@t0.85@w0.00` | 0.8523 | **0.8290** | 0.8320 | 0.1000 | 0.0304 |
