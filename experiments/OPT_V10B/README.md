# Fase B — Optimizaciones transparentes (`semantic_v0.2`)

## 1. Cascada mínima de 2 etapas (`a0+_sgl -> model2vec`, sin `MiniLM`)

| Cascada | Test Acc | Test F1 | Test MCC | Test ECE | Transfer F1 | Lat. esperada (ms) | Exit rates |
|---|---:|---:|---:|---:|---:|---:|---|
| `2stage:seq(a0+_sgl->m2v)@t0.85` | 0.8916 | **0.8376** | 0.8820 | 0.1003 | 0.6848 | **0.51** | `[0.7349, 0.2651]` |
| `2stage:entropy(a0+_sgl->m2v)@h0.70` | 0.9157 | **0.8577** | 0.9084 | 0.0794 | 0.6848 | **0.54** | `[0.6386, 0.3614]` |
| `2stage:entropy(a0+_sgl->m2v)@h0.90` | 0.8795 | **0.8145** | 0.8689 | 0.1058 | 0.6848 | **0.50** | `[0.747, 0.253]` |

## 2. Cuantización de `Model2Vec` (`float32` → `float16` → `int8`)

| Precisión | Tamaño proy. (MB) | Test Acc | Test F1 | Test MCC | Test ECE | Transfer F1 |
|---|---:|---:|---:|---:|---:|---:|
| `float32` | **506.4** | 0.8916 | **0.8149** | 0.8813 | 0.0717 | 0.6848 |
| `float16` | **253.2** | 0.8916 | **0.8120** | 0.8814 | 0.0715 | 0.6848 |
| `int8_sym_row` | **126.6** | 0.8916 | **0.8120** | 0.8814 | 0.0754 | 0.6848 |

## 3. Tuning de `onnxruntime` (`ORT_ENABLE_ALL`, `all-MiniLM-L6-v2 INT8`)

| `intra_op_num_threads` | P50 (ms) | P95 (ms) |
|---:|---:|---:|
| 1 | **18.635** | 20.372 |
| 2 | **11.853** | 13.064 |
| 4 | **9.767** | 10.699 |
| 8 | **8.526** | 12.408 |
