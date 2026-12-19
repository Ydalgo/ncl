# Ranking combinatorio Frankenstein (`NCL-EVAL-1.1` + SQLite)

> Generado automáticamente por `scripts/run_frankenstein_db.py` (sin tocar `blind`).
> Base de datos local: `datos/resultados_hibridos.db` (**727** registros totales, **0** importados retroactivamente).

## Top 20 en `test` (ordenado por Macro-F1 ↓, AURC ↑)

| # | Sistema / receta | ~MB | Acc | Macro-F1 | MCC | ECE | AURC | Sinergia F1 | Diversidad | F1/logMB | Cov CP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `fuse(tfidf+ling26--logreg+ts,tfidf+ling26--svm+ts,model2vec--logreg)+logpool+cp0.10` | 508.0 | 0.8795 | **0.8192** | 0.8692 | 0.0624 | 0.0228 | +0.0042 | 0.1647 | 0.3026 | 94.0% |
| 2 | `fuse(tfidf+ling26--logreg+ts,tfidf+ling26--svm+ts,model2vec--logreg)+logpool+cp0.10` | 508.0 | 0.8795 | **0.8192** | 0.8692 | 0.0624 | 0.0228 | +0.0042 | 0.1647 | 0.3026 | 94.0% |
| 3 | `fuse(tfidf+ling26--logreg+ts,tfidf+ling26--svm+ts,tfidf+ling26_mi--logreg+ts,model2vec--logreg)+logpool+cp0.10` | 508.8 | 0.8795 | **0.8192** | 0.8692 | 0.0624 | 0.0228 | +0.0042 | 0.1386 | 0.3026 | 94.0% |
| 4 | `model2vec_logreg` | 506.4 | 0.8916 | **0.8149** | 0.8813 | 0.0717 | 0.0273 | - | - | - | - |
| 5 | `fuse(tfidf+ling26_mi--logreg+ts,model2vec+ling26--logreg)+linpool+cp0.10` | 507.2 | 0.8795 | **0.7976** | 0.8693 | 0.1091 | 0.0207 | +0.0166 | 0.2289 | 0.2948 | 97.6% |
| 6 | `fuse(tfidf+ling26_mi--logreg+ts,model2vec--logreg,model2vec+ling26--logreg)+linpool+cp0.10` | 1013.6 | 0.8795 | **0.7976** | 0.8693 | 0.1091 | 0.0207 | -0.0173 | 0.1687 | 0.2653 | 97.6% |
| 7 | `fuse(tfidf+ling26_mi--logreg+ts,model2vec+ling26--logreg)+linpool+cp0.10` | 507.2 | 0.8795 | **0.7976** | 0.8693 | 0.1091 | 0.0207 | +0.0166 | 0.2289 | 0.2948 | 97.6% |
| 8 | `fuse(tfidf+ling26_mi--logreg+ts,model2vec--logreg,model2vec+ling26--logreg)+linpool+cp0.10` | 1013.6 | 0.8795 | **0.7976** | 0.8693 | 0.1091 | 0.0207 | -0.0173 | 0.1687 | 0.2653 | 97.6% |
| 9 | `fuse(tfidf+ling26--logreg+ts,tfidf+ling26--svm+ts,minilm_int8--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 530.4 | 0.8554 | **0.7958** | 0.8421 | 0.0601 | 0.0259 | +0.0147 | 0.2088 | 0.2920 | 90.4% |
| 10 | `fuse(tfidf+ling26--logreg+ts,tfidf+ling26--svm+ts,tfidf+ling26_mi--logreg+ts,minilm_int8--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 531.2 | 0.8554 | **0.7958** | 0.8421 | 0.0601 | 0.0259 | +0.0147 | 0.1855 | 0.2919 | 90.4% |
| 11 | `fuse(tfidf+ling26--logreg+ts,tfidf+ling26--svm+ts,minilm_int8--logreg,model2vec--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 1036.8 | 0.8554 | **0.7958** | 0.8421 | 0.0601 | 0.0259 | -0.0192 | 0.1976 | 0.2638 | 90.4% |
| 12 | `fuse(tfidf+ling26--svm+ts,minilm_int8--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 529.6 | 0.8554 | **0.7958** | 0.8421 | 0.0601 | 0.0260 | +0.0147 | 0.2450 | 0.2921 | 90.4% |
| 13 | `fuse(tfidf+ling26--svm+ts,minilm_int8--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 529.6 | 0.8554 | **0.7958** | 0.8421 | 0.0601 | 0.0260 | +0.0147 | 0.2450 | 0.2921 | 90.4% |
| 14 | `fuse(tfidf+ling26--svm+ts,tfidf+ling26_mi--logreg+ts,minilm_int8--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 530.4 | 0.8554 | **0.7958** | 0.8421 | 0.0601 | 0.0260 | +0.0147 | 0.2169 | 0.2920 | 90.4% |
| 15 | `fuse(tfidf+ling26--svm+ts,minilm_int8--logreg,model2vec--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 1036.0 | 0.8554 | **0.7958** | 0.8421 | 0.0601 | 0.0260 | -0.0192 | 0.2088 | 0.2639 | 90.4% |
| 16 | `fuse(tfidf+ling26--svm+ts,tfidf+ling26_mi--logreg+ts,minilm_int8--logreg,model2vec--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 1036.8 | 0.8554 | **0.7958** | 0.8421 | 0.0601 | 0.0260 | -0.0192 | 0.2036 | 0.2638 | 90.4% |
| 17 | `fuse(tfidf+ling26--logreg+ts,tfidf+ling26--svm+ts,tfidf+ling26_mi--logreg+ts,minilm_int8--logreg,model2vec--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 1037.6 | 0.8554 | **0.7958** | 0.8421 | 0.0601 | 0.0260 | -0.0192 | 0.1863 | 0.2638 | 90.4% |
| 18 | `fuse(tfidf+ling26--logreg+ts,minilm_int8--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 529.6 | 0.8675 | **0.7958** | 0.8556 | 0.0821 | 0.0279 | +0.0147 | 0.2289 | 0.2920 | 90.4% |
| 19 | `fuse(tfidf+ling26--logreg+ts,minilm_int8--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 529.6 | 0.8675 | **0.7958** | 0.8556 | 0.0821 | 0.0279 | +0.0147 | 0.2289 | 0.2920 | 90.4% |
| 20 | `fuse(tfidf+ling26--logreg+ts,tfidf+ling26_mi--logreg+ts,minilm_int8--logreg,model2vec+ling26--logreg)+logpool+cp0.10` | 530.4 | 0.8675 | **0.7958** | 0.8556 | 0.0821 | 0.0279 | +0.0147 | 0.2008 | 0.2920 | 90.4% |

## Diagnóstico Mahalanobis OOD (`train` → `test` vs `transfer`)

| Espacio | Dist. media `test` | Dist. media `transfer` |
|---|---|---|
| `minilm_int8` | 5.7112 | 5.1666 |
| `model2vec` | 6.7947 | 6.1806 |
