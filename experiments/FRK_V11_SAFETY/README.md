# Frankenstein v11 — Seguridad operativa (`silent_error_rate`) y `PatternGraphMatcher`

> Tiempo total: **5.8 s**. Total SQLite: **4621**.

## 1. Cobertura de `PatternGraphMatcher` y `extract_slots()`

| Split | n | Coincidencias grafo | % | Precisión grafo | % frases con ≥1 slot |
|---|---:|---:|---:|---:|---:|
| `test` | 83 | 14 | 16.9% | **0.4286** | 54.2% |
| `transfer` | 49 | 7 | 14.3% | **0.4286** | 71.4% |

## 2. Matriz de seguridad: ¿cuántos errores se escapan SIN llamar al LLM?

| Split | Modelo | Perfil | Acepta local | Pide aclarar | Escala LLM | **Errores silenciosos** | Acc. aceptada |
|---|---|---|---:|---:|---:|---:|---:|
| `test` | `2stage:entropy(a0+_sgl->m2v)@h0.70` | `estricto` | 72.3% | 10.8% | 16.9% | **2 (2.4%)** | **96.7%** |
| `test` | `2stage:entropy(a0+_sgl->m2v)@h0.70` | `equilibrado` | 83.1% | 8.4% | 8.4% | **4 (4.8%)** | **94.2%** |
| `test` | `2stage:entropy(a0+_sgl->m2v)@h0.70` | `permisivo` | 86.8% | 6.0% | 7.2% | **4 (4.8%)** | **94.4%** |
| `test` | `pattern_graph+2stage` | `estricto` | 77.1% | 8.4% | 14.5% | **9 (10.8%)** | **85.9%** |
| `test` | `pattern_graph+2stage` | `equilibrado` | 85.5% | 6.0% | 8.4% | **11 (13.2%)** | **84.5%** |
| `test` | `pattern_graph+2stage` | `permisivo` | 89.2% | 3.6% | 7.2% | **11 (13.2%)** | **85.1%** |
| `test` | `margin_seq(mahal->m2v_en->a0+_sgl)@d0.50` | `estricto` | 44.6% | 32.5% | 22.9% | **3 (3.6%)** | **91.9%** |
| `test` | `margin_seq(mahal->m2v_en->a0+_sgl)@d0.50` | `equilibrado` | 78.3% | 19.3% | 2.4% | **8 (9.6%)** | **87.7%** |
| `test` | `margin_seq(mahal->m2v_en->a0+_sgl)@d0.50` | `permisivo` | 94.0% | 4.8% | 1.2% | **11 (13.2%)** | **85.9%** |
| `test` | `dempster(a0+_sgl,mahal,m2v)` | `estricto` | 65.1% | 9.6% | 25.3% | **0 (0.0%)** | **100.0%** |
| `test` | `dempster(a0+_sgl,mahal,m2v)` | `equilibrado` | 77.1% | 7.2% | 15.7% | **3 (3.6%)** | **95.3%** |
| `test` | `dempster(a0+_sgl,mahal,m2v)` | `permisivo` | 85.5% | 8.4% | 6.0% | **6 (7.2%)** | **91.5%** |
| `transfer` | `2stage:entropy(a0+_sgl->m2v)@h0.70` | `estricto` | 77.5% | 10.2% | 12.2% | **1 (2.0%)** | **97.4%** |
| `transfer` | `2stage:entropy(a0+_sgl->m2v)@h0.70` | `equilibrado` | 81.6% | 10.2% | 8.2% | **1 (2.0%)** | **97.5%** |
| `transfer` | `2stage:entropy(a0+_sgl->m2v)@h0.70` | `permisivo` | 91.8% | 2.0% | 6.1% | **4 (8.2%)** | **91.1%** |
| `transfer` | `pattern_graph+2stage` | `estricto` | 83.7% | 6.1% | 10.2% | **5 (10.2%)** | **87.8%** |
| `transfer` | `pattern_graph+2stage` | `equilibrado` | 85.7% | 6.1% | 8.2% | **5 (10.2%)** | **88.1%** |
| `transfer` | `pattern_graph+2stage` | `permisivo` | 91.8% | 2.0% | 6.1% | **6 (12.2%)** | **86.7%** |
| `transfer` | `margin_seq(mahal->m2v_en->a0+_sgl)@d0.50` | `estricto` | 40.8% | 30.6% | 28.6% | **1 (2.0%)** | **95.0%** |
| `transfer` | `margin_seq(mahal->m2v_en->a0+_sgl)@d0.50` | `equilibrado` | 73.5% | 22.4% | 4.1% | **1 (2.0%)** | **97.2%** |
| `transfer` | `margin_seq(mahal->m2v_en->a0+_sgl)@d0.50` | `permisivo` | 89.8% | 6.1% | 4.1% | **1 (2.0%)** | **97.7%** |
| `transfer` | `dempster(a0+_sgl,mahal,m2v)` | `estricto` | 77.5% | 6.1% | 16.3% | **0 (0.0%)** | **100.0%** |
| `transfer` | `dempster(a0+_sgl,mahal,m2v)` | `equilibrado` | 83.7% | 2.0% | 14.3% | **1 (2.0%)** | **97.6%** |
| `transfer` | `dempster(a0+_sgl,mahal,m2v)` | `permisivo` | 83.7% | 4.1% | 12.2% | **1 (2.0%)** | **97.6%** |
