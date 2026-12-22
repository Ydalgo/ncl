# Benchmark de comprensión estructurada `NCL-STRUCT-V1`

> **Latencia CPU del pipeline estructural completo:** P50 **0.071 ms** · P95 **0.129 ms** · P99 **0.620 ms** (220 pasadas).

## Resumen de métricas

| Capacidad | Precision | Recall | F1 / Acc | Casos |
|---|---:|---:|---:|---:|
| **Slots** (`accion`/`objeto`/`destinatario`/`fecha`) | 0.9211 | 1.0000 | **0.9589** F1 (EM 75.00%) | 12 |
| **Negación (detección)** | — | — | **100.00%** Acc | 12 |
| **Negación (alcance acción principal)** | — | — | **100.00%** Acc | 12 |
| **Condición (`si`/`aunque`/`a menos que`)** | 1.0000 | 1.0000 | **1.0000** F1 | 10 |
| **Temporal (`cuando`/`mientras`/`en cuanto`)** | 1.0000 | 1.0000 | **1.0000** F1 | 10 |
| **Ambigüedad modal sin signos** | — | — | **100.00%** Acc | 10 |

## Fallos concretos detectados (para priorizar mejoras)

### Slots
- `Comparte el resumen con Pedro hoy` → pred `{'accion': 'Comparte', 'objeto': 'resumen', 'fecha': 'hoy'}` vs exp `{'objeto': 'resumen', 'fecha': 'hoy'}`
- `Escribe el correo a Carlos ahora` → pred `{'accion': 'Escribe', 'objeto': 'correo', 'destinatario': 'Carlos', 'fecha': 'ahora'}` vs exp `{'objeto': 'correo', 'destinatario': 'Carlos', 'fecha': 'ahora'}`
- `Llama a Lucía mañana` → pred `{'accion': 'Llama', 'destinatario': 'Lucía', 'fecha': 'mañana'}` vs exp `{'destinatario': 'Lucía', 'fecha': 'mañana'}`

### Negación (alcance)
- Ninguno.

### Condicional vs Temporal
- Ninguno.

### Ambigüedad modal
- Ninguno.
