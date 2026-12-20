# Significancia estadística (McNemar) y perfilado de cascadas

## 1. Contexto de `semantic_v0.2` (sin textos crudos)

| Split | n | Clases | Soporte min/max | Clases <5 | Paso 1 frase | Mediana chars | Mediana palabras |
|---|---:|---:|---:|---:|---:|---:|---:|
| `train` | 325 | 14 | 6/44 | 0 | 0.31% | 27.0 | 5.0 |
| `val` | 58 | 14 | 1/10 | 9 | 1.72% | 28.0 | 5.0 |
| `test` | 83 | 14 | 2/12 | 6 | 1.20% | 28.0 | 5.0 |
| `transfer` | 49 | 14 | 1/8 | 10 | 2.04% | 26.0 | 5.0 |

## 2. Test exacto de McNemar entre modelos clave

| Split | Comparación (A vs B) | F1 A → B | Acc A → B | Solo A | Solo B | p-valor | ¿Signif. p<0,05? |
|---|---|---|---|---:|---:|---:|---|
| `test` | `a0+_vs_model2vec` | 0.7247 → **0.8149** | 0.8072 → 0.8916 | 3 | 10 | 0.0923 | No (ruido plausible) |
| `test` | `a0+_vs_seq_best` | 0.7247 → **0.8506** | 0.8072 → 0.9036 | 2 | 10 | 0.0386 | Sí |
| `test` | `model2vec_vs_seq_best` | 0.8149 → **0.8506** | 0.8916 → 0.9036 | 0 | 1 | 1.0000 | No (ruido plausible) |
| `test` | `agree_prev_vs_seq_best` | 0.8465 → **0.8506** | 0.9036 → 0.9036 | 1 | 1 | 1.0000 | No (ruido plausible) |
| `test` | `minilm_logreg_vs_minilm_lda` | 0.6470 → **0.7231** | 0.7470 → 0.7952 | 2 | 6 | 0.2891 | No (ruido plausible) |
| `transfer` | `a0+_vs_agree_cos_laya_a0+` | 0.7319 → **0.8056** | 0.8776 → 0.8980 | 0 | 1 | 1.0000 | No (ruido plausible) |

## 3. Perfilado transparente: bucle Python vs NumPy vectorizado (`run_cascade`)

| n frases | Bucle Python (ms) | NumPy vectorizado (ms) | Aceleración | Salida idéntica |
|---:|---:|---:|---:|---|
| 83 | 0.217 | **0.058** | **3.7×** | Sí |
| 10,000 | 20.760 | **2.124** | **9.8×** | Sí |
| 100,000 | 209.139 | **21.992** | **9.5×** | Sí |
