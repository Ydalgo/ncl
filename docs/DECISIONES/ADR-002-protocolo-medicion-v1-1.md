# ADR-002 — Ampliacion del protocolo de medicion a NCL-EVAL-1.1

## 1. Metadatos
- **ID**: ADR-002
- **Fecha**: 2026-12-19
- **Estado**: Aprobado
- **Version**: 1.1 (`NCL-EVAL-1.1`, sucede a `ADR-001` / `NCL-EVAL-1.0`)
- **Huella SHA-256**: `72e0c2f5796a89a3f0bbede600c8100207e8d3a9730c700b2e2a0ed9ff4dfcdd`

## 2. Que es
Extension compatible del historial append-only que anade metricas objetivas de coste de entrenamiento, carga en frio, throughput por lotes, calidad ante desbalanceo y abstencion independiente del umbral.

## 3. Por que existe
En `NCL-EVAL-1.0` se media la latencia de inferencia (P50/P95/P99 lote 1), pero no el coste real de **entrenar** distintos stacks (tiempo real, tiempo CPU, pico de memoria), ni el **tiempo de carga**, ni `MCC`/`balanced_accuracy`, ni la **matriz de confusion**, ni **AURC**.

## 4. Alternativas consideradas
1. **Modificar `NCL-EVAL-1.0` in-place**: descartado porque violaria `ADR-001` y mezclaria registros con distinto esquema.
2. **Crear `NCL-EVAL-1.1` con nuevo ADR y mantener intactos los registros `1.0` (elegido)**: conserva la trazabilidad historica y `comparable()` impide comparar directamente registros de versiones distintas.

## 5. Decision elegida
Se anaden al esquema `record_schema_version = 2`:
- `efficiency.training`: `train_wall_ms`, `train_cpu_ms`, `train_heap_peak_bytes`, `rss_before_bytes`, `rss_after_bytes`.
- `efficiency.load_time_ms`: tiempo de carga en frio desde disco.
- `efficiency.batch`: `batch_size`, `batch_wall_ms`, `batch_cpu_ms`, `throughput_utt_per_sec` (separado de latencia lote 1).
- `metrics.balanced_accuracy`, `metrics.mcc` y `metrics.confusion_matrix`.
- `calibration.aurc` (area bajo la curva riesgo-cobertura; menor = mejor).

## 6. Como funciona realmente
- `measure_training(fn)` captura `perf_counter`, `process_time`, `tracemalloc` y RSS opcional (`psutil` si esta instalado, sin hacerlo obligatorio).
- `measure_batch_throughput(fn, inputs)` mide inferencia por lotes por separado de `measure_latency(fn, inputs)`.
- `area_under_risk_coverage(confidences, correct)` ordena de mayor a menor confianza y promedia el riesgo acumulado.

## 7. Algoritmos y tecnologia
- `sklearn.metrics`: `balanced_accuracy_score`, `matthews_corrcoef`, `confusion_matrix`.
- `time.perf_counter`, `time.process_time`, `tracemalloc`, `psutil` (opcional).

## 8. Riesgos y limitaciones
- `rss_before_bytes` / `rss_after_bytes` valen `null` si `psutil` no esta instalado.
- Los tiempos de entrenamiento y carga dependen del hardware y deben leerse junto a `environment`.

## 9. Pruebas y verificacion
- `tests/unit/test_measurement_protocol.py` verifica la huella congelada de `NCL-EVAL-1.1`, `mcc`, `balanced_accuracy`, `confusion_matrix`, `aurc`, `measure_training`, `measure_batch_throughput` y el bloqueo de `blind`.

## 10. Evolucion
- Sustituye a `NCL-EVAL-1.0` para nuevas ejecuciones; los 11 registros `1.0` permanecen intactos en `experiments/HISTORIAL_MEDICIONES.jsonl`.
