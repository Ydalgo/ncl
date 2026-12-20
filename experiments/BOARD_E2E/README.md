# Benchmark end-to-end: Mesa de 3 Expertos (`NCLMicroEngine` + `Dempster strict`)

> Arranque en frío (encoders `MiniLM INT8` + `Model2Vec`): **1520 ms**. Casos enviados a `datos/cola_revision_gold.jsonl` (local): **73**.

| Split | n | Acc | Macro-F1 | MCC | Acepta local | Pide aclarar | Escala LLM | **Errores silenciosos** | **Acc. aceptada** | P50 / P95 / P99 (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `test` | 172 | 0.9244 | **0.8704** | 0.9139 | 70.3% | 10.5% | 19.2% | **1** | **99.2%** | 4.81 / 6.01 / 6.87 |
| `transfer` | 88 | 0.9205 | **0.8326** | 0.9079 | 75.0% | 8.0% | 17.0% | **0** | **100.0%** | 4.80 / 6.22 / 6.66 |
