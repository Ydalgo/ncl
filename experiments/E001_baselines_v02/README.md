# E001 — Baselines A0/A1 sobre dataset semántico v0.2

> Generado automáticamente por `scripts/eval_semantic_v02.py`.

## Configuración

- Dataset: `data/processed/semantic_v0.2` (v0.2.0)
- Ejemplos: train=325 | val=58 | test=83 | transfer=49 | blind=45
- Etiqueta objetivo: `intent_group` (14 clases)
- Baseline: TF-IDF palabras (1,2) + caracteres (3,5) + LogReg / LinearSVM calibrados

## Resultados globales por partición (macro-F1)

| Modelo | Val | Test | Transfer | Blind |
|--------|-----|------|----------|-------|
| tfidf_logreg | 0.5942 | 0.6230 | 0.5536 | 0.5275 |
| tfidf_svm | 0.6544 | 0.6574 | 0.6432 | 0.5693 |

## Benchmark CPU (test)

| Modelo | Train (s) | P50 (ms) | P95 (ms) | P99 (ms) | Throughput (ej/s) | Tamaño (KB) |
|--------|-----------|----------|----------|----------|-------------------|-------------|
| tfidf_logreg | 0.2502 | 6.783 | 8.504 | 10.340 | 5950.7 | 793.0 |
| tfidf_svm | 0.1189 | 6.936 | 8.933 | 10.079 | 6145.8 | 792.8 |

## Calibración y abstención en test

| Modelo | ECE | Brier top-1 | Cobertura (>=0.5) | Exactitud selectiva (>=0.5) |
|--------|-----|-------------|-------------------|-----------------------------|
| tfidf_logreg | 0.2590 | 0.2316 | 0.3012 | 0.9200 |
| tfidf_svm | 0.2504 | 0.1851 | 0.6024 | 0.9200 |

## Métricas por fenómeno en test

| Fenómeno | n | Mejor modelo | Accuracy | Macro-F1 |
|----------|---|--------------|----------|----------|
| all | 83 | tfidf_svm | 0.7590 | 0.6574 |
| has_negation | 29 | tfidf_logreg | 0.6552 | 0.4599 |
| no_negation | 54 | tfidf_svm | 0.8333 | 0.7782 |
| condition_non_direct | 26 | tfidf_logreg | 0.7308 | 0.5274 |
| condition_si | 2 | tfidf_logreg | 1.0000 | 1.0000 |
| condition_aunque | 4 | tfidf_logreg | 0.5000 | 0.2667 |
| indirect | 11 | tfidf_svm | 1.0000 | 1.0000 |
| has_modality | 59 | tfidf_svm | 0.8644 | 0.6612 |
| has_references | 15 | tfidf_svm | 0.7333 | 0.7048 |

## Reglas lingüísticas E001 en test

| Tarea | Precision | Recall | F1 | Soporte |
|-------|-----------|--------|----|---------|
| negation_detection | 0.935 | 1.000 | 0.967 | 29 |
| condition_detection | 1.000 | 0.231 | 0.375 | 26 |
| question_detection | 0.714 | 1.000 | 0.833 | 10 |

## Errores en test

### tfidf_logreg (28 errores)

- `Me apunto.` — gold `aceptar` → pred `evaluar` (conf 0.47)
- `No me apunto.` — gold `rechazar` → pred `evaluar` (conf 0.42)
- `Puedes publicar el texto.` — gold `autorizar` → pred `ordenar` (conf 0.27)
- `Te doy permiso para publicar el texto.` — gold `autorizar` → pred `prohibir` (conf 0.42)
- `Te permito publicar el texto.` — gold `autorizar` → pred `prohibir` (conf 0.32)
- `Puedes usar el ordenador.` — gold `autorizar` → pred `ordenar` (conf 0.29)
- `Te doy permiso para usar el ordenador.` — gold `autorizar` → pred `prohibir` (conf 0.35)
- `Te permito usar el ordenador.` — gold `autorizar` → pred `sugerir` (conf 0.22)
- `No son las tres, son las dos.` — gold `corregir` → pred `prohibir` (conf 0.52)
- `Corrección: son las dos, no las tres.` — gold `corregir` → pred `prohibir` (conf 0.53)
- `Confío en tu criterio.` — gold `delegar` → pred `informar` (conf 0.17)
- `Quiero cancelar la reserva.` — gold `expresar_deseo` → pred `solicitar` (conf 0.27)
- `Quiero publicar el texto.` — gold `expresar_deseo` → pred `ordenar` (conf 0.27)
- `La tienda cierra a las nueve.` — gold `informar` → pred `ordenar` (conf 0.26)
- `El tren sale a las ocho.` — gold `informar` → pred `preguntar` (conf 0.35)
- `El tren no sale a las ocho.` — gold `informar` → pred `preguntar` (conf 0.22)
- `Hazlo mañana.` — gold `ordenar` → pred `informar` (conf 0.35)
- `No lo hagas mañana.` — gold `prohibir` → pred `informar` (conf 0.28)
- `Hazlo ahora.` — gold `ordenar` → pred `informar` (conf 0.20)
- `No lo hagas ahora.` — gold `prohibir` → pred `autorizar` (conf 0.15)
- `Debes hacerlo.` — gold `ordenar` → pred `prohibir` (conf 0.34)
- `Hazlo.` — gold `ordenar` → pred `autorizar` (conf 0.18)
- `No lo hagas.` — gold `prohibir` → pred `autorizar` (conf 0.15)
- `¿Puedes hacerlo?` — gold `solicitar` → pred `prohibir` (conf 0.29)
- `¿Hablas inglés?` — gold `preguntar` → pred `posponer` (conf 0.18)
- `Aunque haya alternativa, prefiero no.` — gold `rechazar` → pred `prohibir` (conf 0.37)
- `Aunque sea fácil, no quiero.` — gold `rechazar` → pred `expresar_deseo` (conf 0.34)
- `No, mejor no.` — gold `rechazar` → pred `sugerir` (conf 0.17)

### tfidf_svm (20 errores)

- `Me apunto.` — gold `aceptar` → pred `evaluar` (conf 0.52)
- `No me apunto.` — gold `rechazar` → pred `evaluar` (conf 0.41)
- `Puedes usar el ordenador.` — gold `autorizar` → pred `ordenar` (conf 0.28)
- `Más bien es azul, no verde.` — gold `corregir` → pred `prohibir` (conf 0.19)
- `No son las tres, son las dos.` — gold `corregir` → pred `prohibir` (conf 0.57)
- `Corrección: son las dos, no las tres.` — gold `corregir` → pred `prohibir` (conf 0.59)
- `La tienda cierra a las nueve.` — gold `informar` → pred `ordenar` (conf 0.41)
- `La tienda no cierra a las nueve.` — gold `informar` → pred `prohibir` (conf 0.40)
- `El tren sale a las ocho.` — gold `informar` → pred `preguntar` (conf 0.41)
- `El tren no sale a las ocho.` — gold `informar` → pred `prohibir` (conf 0.36)
- `María trabaja en Madrid.` — gold `informar` → pred `delegar` (conf 0.33)
- `María no trabaja en Madrid.` — gold `informar` → pred `prohibir` (conf 0.35)
- `Hazlo mañana.` — gold `ordenar` → pred `informar` (conf 0.44)
- `No lo hagas mañana.` — gold `prohibir` → pred `informar` (conf 0.31)
- `Hazlo ahora.` — gold `ordenar` → pred `informar` (conf 0.29)
- `Hazlo.` — gold `ordenar` → pred `informar` (conf 0.17)
- `¿Hablas inglés?` — gold `preguntar` → pred `posponer` (conf 0.21)
- `Aunque haya alternativa, prefiero no.` — gold `rechazar` → pred `prohibir` (conf 0.55)
- `Aunque sea fácil, no quiero.` — gold `rechazar` → pred `prohibir` (conf 0.29)
- `No, mejor no.` — gold `rechazar` → pred `prohibir` (conf 0.26)

## Notas

- El dataset v0.2 corrige la fuga por familia de v0.1: las familias adversariales completas se asignan a una sola partición y se verifican colisiones exactas, normalizadas y de familia.
- Las métricas son sobre etiquetas generadas por reglas/plantillas; la revisión humana independiente (≥2 anotadores) queda pendiente antes de usar test como evaluación ciega definitiva.
