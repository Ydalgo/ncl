# Benchmark de comprensión estructurada `NCL-STRUCT-V1`

> **Latencia CPU del pipeline estructural completo:** P50 **0.030 ms** · P95 **0.038 ms** · P99 **0.040 ms** (220 pasadas).

## Resumen de métricas

| Capacidad | Precision | Recall | F1 / Acc | Casos |
|---|---:|---:|---:|---:|
| **Slots** (`accion`/`objeto`/`destinatario`/`fecha`) | 0.9688 | 0.8857 | **0.9254** F1 (EM 66.67%) | 12 |
| **Negación (detección)** | — | — | **100.00%** Acc | 12 |
| **Negación (alcance acción principal)** | — | — | **83.33%** Acc | 12 |
| **Condición (`si`/`aunque`/`a menos que`)** | 1.0000 | 1.0000 | **1.0000** F1 | 10 |
| **Temporal (`cuando`/`mientras`/`en cuanto`)** | 0.7500 | 0.7500 | **0.7500** F1 | 10 |
| **Ambigüedad modal sin signos** | — | — | **90.00%** Acc | 10 |

## Fallos concretos detectados (para priorizar mejoras)

### Slots
- `Cancela la reserva el viernes` → pred `{'accion': 'reserva', 'objeto': 'reserva', 'fecha': 'viernes'}` vs exp `{'accion': 'Cancela', 'objeto': 'reserva', 'fecha': 'viernes'}`
- `Prepara el documento para Juan hoy` → pred `{'objeto': 'documento', 'destinatario': 'Juan', 'fecha': 'hoy'}` vs exp `{'accion': 'Prepara', 'objeto': 'documento', 'destinatario': 'Juan', 'fecha': 'hoy'}`
- `Revisa el contrato antes del lunes` → pred `{'objeto': 'contrato', 'fecha': 'lunes'}` vs exp `{'accion': 'Revisa', 'objeto': 'contrato', 'fecha': 'lunes'}`
- `Escribe el correo a Carlos ahora` → pred `{'objeto': 'correo', 'destinatario': 'Carlos'}` vs exp `{'objeto': 'correo', 'destinatario': 'Carlos', 'fecha': 'ahora'}`

### Negación (alcance)
- `No está nada mal el resultado` → main=True (['direct', 'litotes']) vs exp=False
- `No, mejor el viernes` → main=True (['direct']) vs exp=False

### Condicional vs Temporal
- `Si está firmado, envíalo mañana` → cond=True (exp True), temp=True (exp False)
- `En cuanto llegue Juan, empezamos` → cond=False (exp False), temp=False (exp True)

### Ambigüedad modal
- `¿Puedes hacerlo?` → amb=True vs exp=False
