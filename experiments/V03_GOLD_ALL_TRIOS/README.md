# Barrido inter-familia completo `V03_GOLD_ALL_TRIOS` (`semantic_v0.3_gold`)

> **Espacio explorado:** `4 × 8 × 5 = 160` tríos × `6` fusiones = **960 recetas** en **32.1 s**.
> **Etiquetas humanas:** `test`: 25 corregidas · `transfer`: 15 corregidas (**0 fuga** a `train`/`val`).
> **Piezas podadas (colapsaron en `V03_GOLD_FULL`):** `mlm_laplacian` (0.1013), `mlm_sinkhorn` (0.0908), `mlm_knn` (0.3251).
> **Total SQLite:** **7531** (+194 nuevas del Top 60 `val` ∪ Top 40 `test`).

## 1. Top 15 **honesto** (seleccionado por `val`, sin mirar `test`)

| # | Receta | `val` F1 | `test` Acc | `test` F1 | `transfer` F1 | Err. sil. (`te`/`tr`) | Acepta (`te`/`tr`) |
|---|---|---|---|---|---|---|---|
| 1 | `logpool(a0+,mlm_lr,m2v_lr)@w0.10` | **0.8879** | 0.8140 | **0.7053** | 0.7639 | **3/0** | 67.4%/65.9% |
| 2 | `logpool(a0+,mlm_lda,m2v_lr)@w0.10` | **0.8879** | 0.7965 | **0.6740** | 0.7509 | **2/0** | 63.9%/63.6% |
| 3 | `logpool(a0+_sgl,mlm_lr,m2v_lr)@w0.10` | **0.8879** | 0.8198 | **0.7086** | 0.7564 | **3/1** | 67.4%/67.0% |
| 4 | `median(a0+_sgl,mlm_cos_proto,m2v_mahal)@w0.10` | **0.8851** | 0.7907 | **0.6790** | 0.7366 | **0/0** | 0.6%/0.0% |
| 5 | `trimmed_mean(a0+_sgl,mlm_cos_proto,m2v_mahal)@w0.10` | **0.8851** | 0.7907 | **0.6790** | 0.7366 | **0/0** | 0.6%/0.0% |
| 6 | `median(a0+_sgl,mlm_sph_proto,m2v_mahal)@w0.10` | **0.8851** | 0.7907 | **0.6790** | 0.7366 | **0/0** | 0.6%/0.0% |
| 7 | `trimmed_mean(a0+_sgl,mlm_sph_proto,m2v_mahal)@w0.10` | **0.8851** | 0.7907 | **0.6790** | 0.7366 | **0/0** | 0.6%/0.0% |
| 8 | `logpool(a0+,mlm_lr,m2v_en)@w0.10` | **0.8845** | 0.8081 | **0.6857** | 0.7546 | **2/0** | 62.8%/63.6% |
| 9 | `logpool(a0+_sgl,mlm_lr,m2v_en)@w0.10` | **0.8845** | 0.8256 | **0.7124** | 0.7470 | **1/1** | 61.6%/65.9% |
| 10 | `median(a0+_sgl,mlm_poincare,m2v_mahal)@w0.10` | **0.8777** | 0.7849 | **0.6623** | 0.7291 | **0/0** | 0.6%/0.0% |
| 11 | `trimmed_mean(a0+_sgl,mlm_poincare,m2v_mahal)@w0.10` | **0.8777** | 0.7849 | **0.6623** | 0.7291 | **0/0** | 0.6%/0.0% |
| 12 | `logpool(a0+_sgl,mlm_lda,m2v_lr)@w0.10` | **0.8730** | 0.8081 | **0.6874** | 0.7509 | **3/0** | 65.1%/65.9% |
| 13 | `median(char_wb,mlm_cos_proto,m2v_en)@w0.10` | **0.8708** | 0.7616 | **0.6408** | 0.6980 | **0/0** | 17.4%/22.7% |
| 14 | `trimmed_mean(char_wb,mlm_cos_proto,m2v_en)@w0.10` | **0.8708** | 0.7616 | **0.6408** | 0.6980 | **0/0** | 17.4%/22.7% |
| 15 | `median(char_wb,mlm_sph_proto,m2v_en)@w0.10` | **0.8708** | 0.7616 | **0.6408** | 0.6980 | **0/0** | 17.4%/22.7% |

## 2. Mejor receta **con `0 / 0` errores silenciosos** (ordenada por `val`)

- **`median(a0+_sgl,mlm_cos_proto,m2v_mahal)@w0.10`** → `val` F1 **0.8851** · `test` Acc 0.7907 / F1 **0.6790** · `transfer` F1 **0.7366** · acepta **0.6% / 0.0%** · **0 / 0 errores silenciosos**.

## 3. Top 15 por `test gold` (solo diagnóstico — no usar para elegir sin `val`)

| # | Receta | `val` F1 | `test` Acc | `test` F1 | `transfer` F1 | Err. sil. (`te`/`tr`) | Acepta (`te`/`tr`) |
|---|---|---|---|---|---|---|---|
| 1 | `linpool(char_wb,mlm_mahal,m2v_lr)@w0.10` | 0.8312 | 0.8198 | **0.7382** | 0.7498 | 0/0 | 2.3%/3.4% |
| 2 | `bma(char_wb,mlm_mahal,m2v_lr)@w0.10` | 0.8287 | 0.8198 | **0.7365** | 0.6684 | 1/0 | 22.7%/31.8% |
| 3 | `dempster(char_wb,mlm_mahal,m2v_lr)@w0.10` | 0.8360 | 0.8140 | **0.7318** | 0.7126 | 5/2 | 55.2%/63.6% |
| 4 | `dempster(char_wb,mlm_cos_proto,m2v_lr)@w0.10` | 0.8102 | 0.8140 | **0.7299** | 0.5944 | 5/2 | 55.8%/60.2% |
| 5 | `dempster(char_wb,mlm_sph_proto,m2v_lr)@w0.10` | 0.8102 | 0.8140 | **0.7299** | 0.5944 | 5/2 | 55.8%/60.2% |
| 6 | `dempster(char_wb,mlm_poincare,m2v_lr)@w0.10` | 0.8102 | 0.8140 | **0.7299** | 0.5944 | 5/2 | 55.8%/60.2% |
| 7 | `dempster(char_wb,mlm_lda,m2v_lr)@w0.10` | 0.8403 | 0.8081 | **0.7280** | 0.6857 | 8/2 | 65.1%/67.0% |
| 8 | `median(a0+_sgl,mlm_lr,m2v_lr)@w0.10` | 0.8369 | 0.8140 | **0.7279** | 0.6065 | 2/2 | 59.9%/65.9% |
| 9 | `trimmed_mean(a0+_sgl,mlm_lr,m2v_lr)@w0.10` | 0.8369 | 0.8140 | **0.7279** | 0.6065 | 2/2 | 59.9%/65.9% |
| 10 | `logpool(a0+_sgl,mlm_poincare,m2v_lr)@w0.10` | 0.7747 | 0.8314 | **0.7242** | 0.7069 | 0/0 | 47.1%/54.5% |
| 11 | `logpool(a0+_sgl,mlm_cos_proto,m2v_lr)@w0.10` | 0.7747 | 0.8314 | **0.7240** | 0.7069 | 0/0 | 48.8%/54.5% |
| 12 | `logpool(a0+_sgl,mlm_sph_proto,m2v_lr)@w0.10` | 0.7747 | 0.8314 | **0.7240** | 0.7069 | 0/0 | 48.8%/54.5% |
| 13 | `logpool(char_wb,mlm_mahal,m2v_en)@w0.10` | 0.8149 | 0.8081 | **0.7226** | 0.7659 | 1/0 | 33.7%/39.8% |
| 14 | `linpool(char_wb,mlm_cos_proto,m2v_lr)@w0.10` | 0.8123 | 0.8140 | **0.7211** | 0.5944 | 0/0 | 0.0%/0.0% |
| 15 | `linpool(char_wb,mlm_sph_proto,m2v_lr)@w0.10` | 0.8123 | 0.8140 | **0.7211** | 0.5944 | 0/0 | 0.0%/0.0% |
