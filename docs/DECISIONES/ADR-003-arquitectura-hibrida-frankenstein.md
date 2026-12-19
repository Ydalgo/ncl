# ADR-003 — Arquitectura hibrida Frankenstein y nomenclatura canonica

## 1. Metadatos
- **ID**: ADR-003
- **Fecha**: 2026-12-19
- **Estado**: Aprobado
- **Version**: 1.0

## 2. Que es
Una convencion determinista de nombres y un registro modular (`src/ncl/composition/`) para combinar piezas independientes (encoders, rasgos linguisticos, transformaciones geometricas, cabezas, calibradores, fusiones y prediccion conformal) sin reescribir pipelines.

## 3. Por que existe
En la investigacion de NCL probaremos multiples hibridaciones ("Frankenstein") cuyos nombres no pueden improvisarse manualmente sin perder trazabilidad en `HISTORIAL_MEDICIONES.jsonl`.

## 4. Alternativas consideradas
1. **Nombres libres a mano (`modelo_v2_final_bueno`)**: descartado porque impide saber que piezas componen un resultado.
2. **Clases monoliticas por combinacion**: descartado por explosion combinatoria y codigo duplicado.
3. **Receta inmutable `HybridRecipe` + nombre canonico + hash SHA-256 corto (elegido)**: legible, determinista y compatible con `NCL-EVAL-1.1`.

## 5. Decision elegida
Formato ASCII oficial:
- Simple: `<encoder>[+<feat>...][|<geom>...][--<head>][+<cal>...]`
  - Ej.: `tfidf+ling26--logreg+ts`, `minilm_int8|whiten--logreg`
- Fusion: `fuse(<receta_1>,<receta_2>,...)+<fusion>[+<cal>...]`
  - Ej.: `fuse(tfidf+ling26--logreg+ts,minilm_int8--logreg)+logpool+cp0.10`

Cada receta genera un `recipe_hash` (primeros 8 hex de SHA-256 del diccionario canonico).

## 6. Piezas independientes incorporadas
- **Conformal Prediction**: `src/ncl/bayesian/conformal.py`
- **Logica deontica composicional**: `src/ncl/linguistics/deontic.py`
- **Seleccion MI / entropia / margen**: `src/ncl/information_theory/selection.py`
- **Geometria (`Whitener`, `AllButTheTop`, `MahalanobisOOD`)**: `src/ncl/vector_space/geometry.py`
- **Fusion (`linear_prob_pool`, `log_opinion_pool`, `fit_pool_weights`)**: `src/ncl/composition/fusion.py`
- **Registro y recetas**: `src/ncl/composition/registry.py`

## 7. Algoritmos y tecnologia
Python 3.11+, `numpy`, `scipy.optimize.minimize` (SLSQP), `scikit-learn` (`mutual_info_classif`). Sin nuevas dependencias externas.

## 8. Riesgos y limitaciones
- Los nombres de fusion muy profundos pueden alargarse; para referencias cortas usar siempre `<nombre>#<recipe_hash>` o consultar `context.recipe_hash` en el ledger.

## 9. Pruebas y verificacion
- `tests/unit/test_frankenstein_math.py` verifica dualidades deonticas, conformal prediction, MI/entropia/margen, `Whitener`/`AllButTheTop`/`MahalanobisOOD`, fusion convexa y nomenclatura canonica.

## 10. Evolucion
- v1.0 (2026-12-19): primera evaluacion en `scripts/eval_frankenstein_v1.py` bajo `NCL-EVAL-1.1`.
