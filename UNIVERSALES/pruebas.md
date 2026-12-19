# Estrategia de Pruebas — NCL

## Pirámide de Pruebas

```
           ████████
         ████████████   E2E / Integración (pocos, críticos)
       ████████████████
    ████████████████████   Contrato / API (schemas, CLI)
  ████████████████████████
████████████████████████████   Unitarios (muchos, rápidos, aislados)
```

## Categorías

### 1. Unitarios (`tests/unit/`)
- **Objetivo**: Funciones/clases individuales, lógica pura
- **Cobertura**: ≥ 80% código nuevo
- **Velocidad**: < 100ms por test
- **Aislamiento**: Mocks para dependencias externas
- **Marcador**: `@pytest.mark.unit`

### 2. Adversariales Semánticas (`tests/adversarial/`)
- **Objetivo**: Familias mínimas donde cambia una dimensión crítica
- **Familias obligatorias**:
  - Negación: "Puedes" / "No puedes"
  - Condición: "Hazlo si X" / "Hazlo aunque no X"
  - Modalidad: "Debes" / "Puedes" / "Quieres"
  - Polaridad: "Está bien" / "No está mal" / "Está mal"
  - Sujeto: "Yo quiero" / "Tú quieres" / "Él quiere"
  - Tiempo: "Ahora" / "Mañana" / "Ayer"
  - Referencia: "Eso" / "Lo anterior" / "La segunda opción"
- **Marcador**: `@pytest.mark.adversarial`

### 3. Rendimiento (`tests/performance/`)
- **Objetivo**: Latencia, memoria, throughput en CPU
- **Métricas**: P50/P95/P99, RAM fría/caliente, msg/s
- **Hardware objetivo**: 2-4 cores, 2-8 GB RAM, sin GPU
- **Marcador**: `@pytest.mark.performance`

### 4. Integración / Contrato (`tests/integration/` - futuro)
- **Objetivo**: Pipeline completo, CLI, schemas JSON
- **Validación**: `NCLOutput` serializable, esquema JSON Schema
- **Marcador**: `@pytest.mark.integration`

## Datasets de Prueba

### Internos (versionados en repo)
- `data/processed/test_*.jsonl` — Casos curados por fenómeno
- `data/manifests/` — Hashes SHA-256, licencias, particiones

### Externos (descarga en CI)
- MASSIVE (es) — Intent + Slots
- MTOP (es) — Semantic Parsing
- XNLI (es) — NLI
- PAWS-X (es) — Paráfrasis
- Spanish-AnCora (UD) — Sintaxis

### Particiones Sin Fuga
- Agrupado por: conversación, fuente, autor, plantilla, familia de paráfrasis
- Separación estricta: train / val / test / transfer / blind
- Ver `src/ncl/data/splits.py`

## Métricas por Capacidad

| Capacidad | Métricas |
|-----------|----------|
| Intención multietiqueta | Macro-F1, micro-F1, P/R por etiqueta |
| Entidades (spans) | Span-F1, exact match, errores por tipo |
| Pares semánticos | ROC-AUC, PR-AUC, accuracy en pares difíciles |
| Contradicción/relación | Macro-F1 por relación, matriz confusión |
| Estado conversacional | Exactitud actualización, error slots, consistencia |
| Referencias | Exactitud resolución, tasa no resueltas declaradas |
| Incertidumbre | Brier, ECE, curvas riesgo-cobertura, tasa abstención |
| Eficiencia | RAM máx, tamaño disco, carga, P50/P95/P99, msg/s |
| Robustez | Métricas por dialecto, longitud, ruido, negación, paráfrasis |

## Calibración y Abstención

- **Brier Score** y **ECE** (Expected Calibration Error) obligatorios
- **Conformal Prediction** para intervalos con cobertura garantizada
- **Umbrales sensibles al coste**: falso positivo en autorización ≠ error en intención conversacional
- **Abstención**: `needs_clarification=True` o `abstain=True` con `abstain_reason`

## CI/CD

```yaml
# En verify.yml y ci.yml
- pytest --cov=ncl --cov-fail-under=80 -m "unit or adversarial"
- pytest -m performance --benchmark-only  # separado, no bloqueante
```

## Datos Sintéticos

Reglas (ver `CONTRIBUTING.md` y `src/ncl/data/augmentation.py`):
- Plantillas agrupadas antes de particionar
- Variantes de una frase no cruzan particiones
- No sustituyen datos reales
- Marcados con procedencia y método
- Perturbaciones composicionales (no solo sinónimos)

---

*Versión 1.0 — 19-12-2026*