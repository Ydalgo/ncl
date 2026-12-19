# Ranking combinatorio Frankenstein (`NCL-EVAL-1.1` + SQLite)

> Generado automáticamente por `scripts/run_frankenstein_db.py` (sin tocar `blind`).
> Base de datos local: `datos/resultados_hibridos.db` (**265** registros totales, **59** importados retroactivamente).

## Top 20 en `test` (ordenado por Macro-F1 ↓, AURC ↑)

| # | Sistema / receta | ~MB | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 | Diversidad | F1/logMB | Cov CP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `fuse(tfidf+ling26--logreg+ts,tfidf+ling26--svm+ts,model2vec--logreg)+logpool+cp0.10` | 508.0 | 0.8795 | **0.8192** | 0.8692 | 0.0624 | 0.0228 | +0.0042 | 0.1647 | 0.3026 | 94.0% |
| 2 | `model2vec_logreg` | 506.4 | 0.8916 | **0.8149** | 0.8813 | 0.0717 | 0.0273 | - | - | - | - |
| 3 | `fuse(tfidf+ling26_mi--logreg+ts,model2vec+ling26--logreg)+linpool+cp0.10` | 507.2 | 0.8795 | **0.7976** | 0.8693 | 0.1091 | 0.0207 | +0.0166 | 0.2289 | 0.2948 | 97.6% |
| 4 | `fuse(tfidf+ling26_mi--logreg+ts,model2vec--logreg,model2vec+ling26--logreg)+linpool+cp0.10` | 1013.6 | 0.8795 | **0.7976** | 0.8693 | 0.1091 | 0.0207 | -0.0173 | 0.1687 | 0.2653 | 97.6% |
| 5 | `fuse(tfidf+ling26--svm+ts,minilm_int8--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 529.6 | 0.8554 | **0.7958** | 0.8421 | 0.0601 | 0.0260 | +0.0147 | 0.2450 | 0.2921 | 90.4% |
| 6 | `fuse(tfidf+ling26--logreg+ts,minilm_int8--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 529.6 | 0.8675 | **0.7958** | 0.8556 | 0.0821 | 0.0279 | +0.0147 | 0.2289 | 0.2920 | 90.4% |
| 7 | `fuse(tfidf+ling26--svm+ts,minilm_int8--logreg,model2vec--logreg)+logpool+cp0.10` | 529.6 | 0.8554 | **0.7958** | 0.8421 | 0.0691 | 0.0287 | -0.0192 | 0.2450 | 0.2921 | 90.4% |
| 8 | `fuse(tfidf+ling26--svm+ts,minilm_int8+ling26--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 529.6 | 0.8434 | **0.7952** | 0.8289 | 0.0618 | 0.0271 | +0.0141 | 0.2329 | 0.2918 | 91.6% |
| 9 | `fuse(tfidf+ling26--logreg+ts,minilm_int8+ling26--logreg,model2vec+ling26--logreg)+linpool+cp0.10` | 529.6 | 0.8554 | **0.7946** | 0.8429 | 0.1242 | 0.0264 | +0.0135 | 0.2169 | 0.2916 | 92.8% |
| 10 | `fuse(tfidf+ling26--logreg+ts,minilm_int8--logreg,model2vec--logreg)+logpool+cp0.10` | 529.6 | 0.8434 | **0.7883** | 0.8302 | 0.0360 | 0.0347 | -0.0266 | 0.2289 | 0.2893 | 89.2% |
| 11 | `fuse(tfidf+ling26--logreg+ts,model2vec+ling26--logreg)+logpool+cp0.10` | 507.2 | 0.8675 | **0.7872** | 0.8558 | 0.0869 | 0.0242 | +0.0061 | 0.2048 | 0.2909 | 94.0% |
| 12 | `fuse(tfidf+ling26--logreg+ts,tfidf+ling26_mi--logreg+ts,model2vec+ling26--logreg)+logpool+cp0.10` | 508.0 | 0.8675 | **0.7872** | 0.8558 | 0.0869 | 0.0242 | +0.0061 | 0.1566 | 0.2908 | 94.0% |
| 13 | `fuse(tfidf+ling26--logreg+ts,model2vec--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 1013.6 | 0.8675 | **0.7872** | 0.8558 | 0.0869 | 0.0242 | -0.0277 | 0.1566 | 0.2618 | 94.0% |
| 14 | `fuse(tfidf+ling26--logreg+ts,minilm_int8+ling26--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 529.6 | 0.8434 | **0.7850** | 0.8301 | 0.0676 | 0.0291 | +0.0039 | 0.2169 | 0.2881 | 92.8% |
| 15 | `fuse(tfidf+ling26--logreg+ts,minilm_int8+ling26--logreg,model2vec--logreg)+logpool+cp0.10` | 529.6 | 0.8434 | **0.7850** | 0.8301 | 0.0745 | 0.0302 | -0.0299 | 0.2169 | 0.2881 | 87.9% |
| 16 | `fuse(tfidf+ling26--svm+ts,minilm_int8+ling26--logreg,model2vec--logreg)+logpool+cp0.10` | 529.6 | 0.8313 | **0.7836** | 0.8159 | 0.0806 | 0.0287 | -0.0314 | 0.2329 | 0.2876 | 89.2% |
| 17 | `fuse(minilm_int8--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 528.8 | 0.8434 | **0.7823** | 0.8299 | 0.0898 | 0.0324 | +0.0012 | 0.2410 | 0.2872 | 98.8% |
| 18 | `fuse(minilm_int8--logreg,model2vec--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 1035.2 | 0.8434 | **0.7823** | 0.8299 | 0.0898 | 0.0324 | -0.0327 | 0.1807 | 0.2594 | 98.8% |
| 19 | `model2vec_logreg_ling_plus_temp` | 506.4 | 0.8675 | **0.7811** | 0.8553 | 0.0741 | 0.0256 | - | - | - | - |
| 20 | `model2vec_logreg_ling_plus` | 506.4 | 0.8675 | **0.7811** | 0.8553 | 0.0592 | 0.0260 | - | - | - | - |

## Diagnóstico Mahalanobis OOD (`train` → `test` vs `transfer`)

| Espacio | Dist. media `test` | Dist. media `transfer` |
|---|---|---|
| `minilm_int8` | 5.7112 | 5.1666 |
| `model2vec` | 6.7947 | 6.1806 |
