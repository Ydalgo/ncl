# ADR-001 — Protocolo de medicion congelado NCL-EVAL-1.0

## 1. Metadatos
- **ID**: ADR-001
- **Fecha**: 2026-12-19
- **Estado**: Aprobado
- **Version**: 1.0 (`NCL-EVAL-1.0`)
- **Huella SHA-256**: `1d68ddd990bb9e8ec614d2745e00a7eb71ce867bf67f6fec05ec7357ea7a48fc`

## 2. Que es
Un protocolo unico, congelado e inmutable de evaluacion (`src/ncl/evaluation/protocol.py`) y un historial append-only (`experiments/HISTORIAL_MEDICIONES.jsonl` + `experiments/HISTORIAL_MEDICIONES.md`) que garantiza que todas las mediciones de NCL sean comparables historicamente entre versiones.

## 3. Por que existe
Sin parametros de medicion congelados, una mejora aparente en F1, ECE o latencia puede venir de cambiar el numero de bins de ECE, la semilla de bootstrap, el calentamiento de CPU o el dataset. Este ADR fija las reglas objetivas antes de seguir iterando modelos.

## 4. Alternativas consideradas
1. **Scripts independientes por experimento**: descartado por deriva de metricas, umbrales y semillas entre `E001`, `E002`, `E004`.
2. **Solo metricas puntuales (sin IC ni soporte)**: descartado porque con subconjuntos pequenos (`condition_si`, `condition_aunque`) oculta la incertidumbre estadistica.
3. **Protocolo congelado con huella SHA-256 y ledger append-only (elegido)**: permite comparacion historica estricta sin servicios externos ni bases de datos pesadas.

## 5. Decision elegida
Se adopta `NCL-EVAL-1.0` con parametros inmutables verificados por test:
- `bootstrap_resamples = 1000`, `bootstrap_seed = 20261219`, `ci_level = 0.95`
- `ece_bins = 10`, `selective_thresholds = (0.5, 0.7, 0.9)`
- `latency_warmup = 20`, `latency_repeats = 200`
- `min_support_reportable = 10`, `float_decimals = 4`

Cualquier cambio a uno de estos parametros exige nueva `PROTOCOL_VERSION` y un nuevo ADR.

## 6. Como funciona realmente
1. `scripts/run_measurements.py` ejecuta las suites registradas (`E001`, `E002`, `E004`).
2. `build_record()` calcula metricas de clasificacion con IC 95% bootstrap, calibracion (ECE, Brier, cobertura selectiva), slices por fenomeno con marca `low_support`, latencia con calentamiento y huellas SHA-256 de protocolo, dataset y codigo (`src/ncl`).
3. `append_to_ledger()` es idempotente y nunca guarda textos de ejemplos.
4. `split="blind"` lanza `BlindSplitAccessError` salvo `allow_blind=True`, dejando `blind_exposed=True`.
5. `comparable(a, b)` solo devuelve `True` si coinciden `protocol_version`, `task`, `dataset.sha256` y `dataset.split`.

## 7. Algoritmos y tecnologia
- Python 3.11+, `numpy`, `scikit-learn`, `hashlib` (SHA-256), `tracemalloc`, `time.perf_counter`.
- Bootstrap pareado por percentiles con generador `numpy.random.default_rng`.

## 8. Riesgos y limitaciones
- Los tiempos P50/P95/P99 dependen del hardware de ejecucion; por eso cada registro guarda `environment` (`platform`, `machine`, `processor`, `cpu_count`, `python`, versiones de paquetes).
- Los subconjuntos con `n < 10` se marcan `low_support=True` y no deben usarse como evidencia concluyente.

## 9. Pruebas y verificacion
- `tests/unit/test_measurement_protocol.py` verifica:
  - huella SHA-256 exacta de `PROTOCOL`;
  - bloqueo de `blind`;
  - idempotencia de `append_to_ledger`;
  - comparabilidad estricta con `comparable()`;
  - marca `low_support` en slices y determinismo de bootstrap/latencia.

## 10. Evolucion
- v1.0 (2026-12-19): congelacion inicial para `E001`, `E002` y `E004`. Futuras tareas (`E003`, `E005`, `semantic_v0.3`) se anadiran como nuevos registros compatibles con `NCL-EVAL-1.0`.
