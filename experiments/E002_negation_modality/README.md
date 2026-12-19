# E002 (piloto) — Alcance de negación y distinción temporal vs. condicional

> Generado automáticamente por `scripts/eval_e002_negation.py`.

## Resumen cuantitativo (con IC 95% bootstrap, 1.000 remuestreos)

| Enfoque / tarea | n | Accuracy | IC 95% |
|-----------------|---|----------|--------|
| Regex booleano (`negates_main`) | 16 | 0.5000 | [0.25, 0.75] |
| Alcance NCL Micro (`negates_main`) | 16 | 1.0000 | [1.0, 1.0] |
| Alcance NCL Micro (tipo de negación) | 16 | 1.0000 | [1.0, 1.0] |
| Temporal vs. condicional | 6 | 1.0000 | [1.0, 1.0] |

## Nota metodológica

- Batería diagnóstica pequeña: sirve para validar la corrección estructural (P002) antes de expandir con AnCora/GSD UD y anotación humana independiente.
