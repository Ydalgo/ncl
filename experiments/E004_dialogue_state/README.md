# E004 (piloto) — Estado conversacional simbólico multiturno

> Generado automáticamente por `scripts/eval_e004_dialogue_state.py`.

## Resumen

- Escenarios superados: **4/4** (100.00%)
- Latencia por turno (CPU): P50=0.0111 ms | P95=0.0210 ms | P99=0.0762 ms

## Detalle por escenario

| Escenario | Resultado | Eventos superseded | Checks |
|-----------|-----------|--------------------|--------|
| `booking_replace_and_revert` | OK | 2 | action=OK, slots=OK, constraints=OK, superseded=OK |
| `reserve_change_date_and_city` | OK | 3 | action=OK, slots=OK, constraints=OK, superseded=OK |
| `flight_price_constraint` | OK | 0 | action=OK, slots=OK, constraints=OK, superseded=OK |
| `modal_correction_persistence` | OK | 1 | preference=OK, final_modal_act=OK |
