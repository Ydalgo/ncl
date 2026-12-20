# Catalogo de tecnicas, motores y optimizaciones de NCL

> **Ambito:** Inventario tecnico vivo de todas las piezas matematicas, linguistica, implementaciones, optimizaciones transparentes y contexto estadistico empleados en NCL hasta la fecha (`NCL-EVAL-1.1`, **2.307** ejecuciones registradas en SQLite local).
> **Regla metodologica:** Ninguna cifra se interpreta sin su contexto (`n`, soporte minimo por clase, paso `1/n`, longitud de frases y significancia de McNemar).

---

## 1. Contexto del banco experimental actual (`semantic_v0.2`)

Resultados verificados por [eval_stats_and_profile.py](../scripts/eval_stats_and_profile.py) y [STATS_AND_PROFILE](../experiments/STATS_AND_PROFILE/README.md) (sin textos crudos):

| Split | n | Clases | Soporte min/max | Clases <5 | Paso 1 frase (Acc) | Mediana chars | Mediana palabras |
|---|---:|---:|---:|---:|---:|---:|---:|
| `train` | 325 | 14 | 6 / 44 | 0 | 0.31 % | 27.0 | 5.0 |
| `val` | 58 | 14 | 1 / 10 | 9 | 1.72 % | 28.0 | 5.0 |
| `test` | 83 | 14 | 2 / 12 | 6 | 1.20 % | 28.0 | 5.0 |
| `transfer` | 49 | 14 | 1 / 8 | 10 | 2.04 % | 26.0 | 5.0 |

**Advertencia de ruido y potencia estadistica:**
- En `test` (`n=83`), una sola frase mueve Accuracy `1.20 %` y puede mover Macro-F1 **3–4 puntos** si cae en una clase con soporte 2.
- En `transfer` (`n=49`), 10 de las 14 clases tienen menos de 5 ejemplos (minimo 1). Un solo acierto cambia Macro-F1 en `~7 puntos`.
- **`blind`** permanece inaccesible (`BlindSplitAccessError`).

---

## 2. Significancia estadistica real (Test exacto de McNemar)

Comparaciones clave entre modelos ejecutadas en [STATS_AND_PROFILE](../experiments/STATS_AND_PROFILE/README.md):

| Split | Modelo A vs Modelo B | Macro-F1 A -> B | Acc A -> B | Solo A | Solo B | p-valor | Significativo (p < 0,05) |
|---|---|---|---|---:|---:|---:|---|
| `test` | `a0+` vs `seq(a0+ -> cos_proto -> m2v)@t0.85` | 0.7247 -> **0.8506** | 0.8072 -> 0.9036 | 2 | 10 | **0.0386** | **Si** |
| `test` | `a0+` vs `model2vec--logreg` | 0.7247 -> 0.8149 | 0.8072 -> 0.8916 | 3 | 10 | 0.0923 | No |
| `test` | `minilm_int8--logreg` vs `minilm_int8--lda` | 0.6470 -> 0.7231 | 0.7470 -> 0.7952 | 2 | 6 | 0.2891 | No |
| `test` | `model2vec--logreg` vs `seq_best` | 0.8149 -> 0.8506 | 0.8916 -> 0.9036 | 0 | 1 | 1.0000 | No (1 frase) |
| `test` | `agree_prev` vs `seq_best` | 0.8465 -> 0.8506 | 0.9036 -> 0.9036 | 1 | 1 | 1.0000 | No (ruido) |
| `transfer` | `a0+` vs `agree(cos_proto, laya)\|a0+` | 0.7319 -> **0.8056** | 0.8776 -> 0.8980 | 0 | 1 | 1.0000 | No (1 frase) |

**Lectura honesta:** la ganancia global de NCL hibrido (`seq_best`) sobre el baseline linguistico (`a0+`) **si esta demostrada estadisticamente** (`p = 0.0386`). En cambio, las diferencias de `1–3` puntos entre nuestros top hibridos (`0.8149` vs `0.8465` vs `0.8506`) **estan en el limite de resolucion de `n=83`**. El siguiente gran salto requiere `semantic_v0.3` con muchas mas frases reales.

---

## 3. Catalogo completo de tecnicas probadas

| Familia / Tecnica | Implementacion / Libreria | Peso disco | Resultado puro (`test` F1) | Mejor aporte hibrido | Estado |
|---|---|---:|---:|---|---|
| **Reglas y rasgos linguisticos (`ling26`)** | Algoritmo propio Python (`re`, `negation.py`, `pragmatics.py`, `features.py`) | ~0 MB | Base de `a0+` | Sube `a0` `0.6230 -> 0.7247` F1 | **Activa** |
| **TF-IDF + Regresion Logistica (`a0+`)** | `scikit-learn` (`TfidfVectorizer`, `LogisticRegression`) + `scipy.sparse` | 0.8 MB | **0.7247** | Etapa 1 ideal de cascadas | **Activa** |
| **TF-IDF + LinearSVC (`a0+ svm`)** | `scikit-learn` (`LinearSVC`) | 0.8 MB | ~0.72 | Diversidad en paralelo | **Activa** |
| **ComplementNB (Bayes generativo)** | `scikit-learn` (`ComplementNB`) + `scipy.sparse` | 0.8 MB | 0.5709 | Clave en **#1 MCC (`0.8955`)** | **Activa** |
| **ExtraTrees (`tfidf+ling26`)** | `scikit-learn` (`ExtraTreesClassifier`) | 1.2 MB | 0.6719 | `0.0407` AURC | **Activa** |
| **Sintaxis UD / CoNLL-U (`E003`)** | Algoritmo propio streaming (`ud_conllu.py`) | ~0 MB | `8.066` orac/s | `329` destinatarios en AnCora | **Activa** |
| **Model2Vec (`potion-multilingual-128M`)** | `safetensors` + `tokenizers` + `NumPy` (loader propio sin paquete `model2vec`) | 506.4 MB | **0.8149** | Mejor modelo individual (P99 `0.402 ms`) | **Activa** |
| **all-MiniLM-L6-v2 ONNX INT8** | `onnxruntime` (C++ AVX2) + `tokenizers` | 22.4 MB | 0.6470 (`logreg`) | P99 `3.17 ms`, gran diversidad | **Activa** |
| **LDA de Fisher con shrinkage** | `scikit-learn` (`LinearDiscriminantAnalysis`) | 22.4 MB | **0.7231** (`minilm`) | `+7.6` F1 sobre `logreg`; **#1 AURC `transfer` (`0.0092`)** | **Activa** |
| **CosinePrototypeClassifier** | Algoritmo propio `NumPy` (`models_extra.py`) | 0 MB extra | 0.4487 (`minilm`) | Clave en **#1 F1 (`0.8506`)** y **#1 AURC (`0.0144`)** | **Activa** |
| **MLP compacta (`64,`)** | `scikit-learn` (`MLPClassifier`) | ~0.2 MB extra | 0.6508 (`m2v`) | Sinergia `+0.0773` en `logpool` | **Activa** |
| **mDeBERTa-v3-base MNLI INT8** | `onnxruntime` + `tokenizers` | 338.6 MB | MCC `0.0000` (`E002`) | Ninguno | **Descartada** |
| **laya-multilingual-onnx-int4** | `onnxruntime` (INT4) + `tokenizers` (wrapper propio) | 240.6 MB | 0.1351 (P50 `256 ms`) | Consenso raro `transfer` `0.8056` | **Laboratorio** |
| **gliclass-small-v1.0 INT8** | `onnxruntime` (falta `tokenizer.json` local) | 174.1 MB | — | — | **Bloqueada offline** |
| **Temperature Scaling** | `scipy.optimize` / `NumPy` (`bayesian/calibration.py`) | 0 MB | — | Baja `test` ECE `0.2942 -> 0.0572` | **Activa** |
| **Conformal Prediction (`cp0.10`)** | Algoritmo propio `NumPy` (`bayesian/conformal.py`) | 0 MB | — | Conjuntos de cobertura garantizada | **Activa** |
| **Dempster-Shafer (`dempster_shafer_pool`)** | Algoritmo propio `NumPy` (`models_extra.py`) | 0 MB | — | Masa de ignorancia y conflicto `K` | **Activa** |
| **Borda Count (`borda_rank_pool`)** | Algoritmo propio `NumPy` (`models_extra.py`) | 0 MB | — | Ranking bueno, **rompe ECE (`0.7067`)** | **Advertencia** |
| **Stacking / Meta-clasificadores OOF** | `scikit-learn` (`StratifiedKFold`, `LogisticRegression`, `ExtraTrees`) | ~0.1 MB | 0.6658–0.6913 | Sobreajusta con `n=325` | **En espera (mas datos)** |
| **SVC-RBF (`kernel="rbf"`)** | `scikit-learn` (`SVC`) | ~0.5 MB | 0.3712–0.4744 | Flojo en `d=256..384` | **Candidata a poda** |
| **WeightedCosineKNN** | Algoritmo propio `NumPy` (`models_extra.py`) | ~0 MB | 0.3654–0.3684 | Maldicion de la dimensionalidad | **Candidata a poda** |
| **GaussianProcessClassifier (GPC)** | `scikit-learn` (`GPC` + `RBF`) | ~1 MB | 0.0034–0.1321 | Colapso en alta dimension | **Candidata a poda** |
| **All-but-the-Top (`\|abtt1`)** | Algoritmo propio `NumPy` (`vector_space/geometry.py`) | 0 MB | ΔF1 `-0.0882` | Siempre negativo | **Podada auto** |
| **Whitening (`\|whiten`)** | Algoritmo propio `NumPy` (`vector_space/geometry.py`) | 0 MB | ΔF1 `-0.1452` | Siempre negativo | **Podada auto** |
| **Mutual Information (`ling26_mi`)** | `scikit-learn` (`mutual_info_classif`) | 0 MB | Sinergia `-0.0309` | Dominado por `ling26` | **Podada auto** |
| **Post-puerta deontica (`+deontic`)** | Algoritmo propio Python (`linguistics/deontic.py`) | 0 MB | +0.0000 F1 | Sin efecto en `semantic_v0.2` | **Podada auto** |
| **Umbrales `seq@t0.50` / `seq@t0.70`** | Algoritmo propio Python (`composition/generator.py`) | 0 MB | Sinergia `-0.0581/-0.0510` | Dominado por `seq@t0.85` | **Podada auto** |

---

## 4. Optimizaciones transparentes (mismo resultado, menor coste)

### 4.1 Ya implementadas y medidas

| Optimizacion | Ubicacion | Antes | Despues | Aceleracion | Cambio de resultado |
|---|---|---:|---:|---:|---|
| **`bootstrap_ci()` vectorizado** (`bincount`) | [protocol.py](../src/ncl/evaluation/protocol.py) | 11 m 24 s (360 reg.) | **29.1 s** (326 reg.) | **~24x total** | Ninguno (identico) |
| **Cache por proceso (`lru_cache`)** | `protocol.py` (`code_fingerprint`, `git_info`, `env`) | 360x I/O y `git` | 1x por proceso | Eliminado | Ninguno |
| **`append_many_to_ledger()` en lote** | `protocol.py` | $O(N^2)$ relecturas | $O(N)$ | Lineal | Ninguno |
| **Cache local `.npz` de probabilidades** | `datos/laya_probs_v02.npz` | ~45 s inferencia | ~1 ms carga | **>10.000x** | Ninguno (exacto) |
| **`run_cascade_vectorized()` en NumPy** | [eval_stats_and_profile.py](../scripts/eval_stats_and_profile.py) | `20.76 ms` (`n=10k`) | **`2.12 ms`** (`n=10k`) | **9.8x** (`9.5x` en `100k`) | Ninguno (`allclose`) |

### 4.2 Preparadas / recomendadas segun escala (`n`)

| Escala (`n` frases) | Optimizacion / Tecnologia | Motivo |
|---|---|---|
| `< 1.000` (actual) | `NumPy` vectorizado + caches `.npz` + `lru_cache` | Ya cubre casi todo el coste sin complejidad de compilacion. |
| `1.000 – 50.000` | `onnxruntime` con `GraphOptimizationLevel.ORT_ENABLE_ALL`, `intra_op_num_threads` ajustado y batching dinamico | Reduce latencia de encoders Transformer/INT4 en CPU. |
| `> 50.000` | **`Numba` (`@njit`)** o **`Cython`** para bucles de evaluacion/rutas dinamicas; **Rust (`PyO3`/`maturin`)** para `negation.py` y `features.py` | Cuando el parsing textual en Python puro supere el coste del clasificador. |
| Analisis offline (paper/informes) | **R** (opcional, fuera del runtime) | Pruebas de DeLong, modelos mixtos y graficos de publicacion sin afectar el motor CPU-first. |
| Nunca en el runtime de NCL | R / Julia en caliente por peticion | El coste de serializacion Python <-> R/Julia supera el calculo real en inferencia de 1 frase. |

---

## 5. Notas de reproducibilidad y trazabilidad
- Las metricas oficiales viven en [HISTORIAL_MEDICIONES.jsonl](../experiments/HISTORIAL_MEDICIONES.jsonl) (Git, sin textos) y en `datos/resultados_hibridos.db` (SQLite local, gitignored).
- La lista negra automatica vive en [PRUNED_PATTERNS.json](../experiments/PRUNED_PATTERNS.json) y se aplica por defecto en [generator.py](../src/ncl/composition/generator.py).
- **No se suben datasets ni bases de datos a GitHub** (verificado por `tests/unit/test_no_datasets_in_git.py`).
