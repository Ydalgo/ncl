# Arquitectura — NCL

## Principios Arquitectónicos

1. **CPU-first**: Todo componente debe ejecutarse en CPU sin GPU obligatoria
2. **Modularidad estricta**: Encoder, memoria, reglas, cabezas y runtime sustituibles independientemente
3. **Neuro-simbólico**: Cascada condicional reglas → embeddings → encoder neuronal → grafo → decisión
4. **Observabilidad**: Cada inferencia produce evidencia textual y scores calibrados
5. **Abstención segura**: Preferir "no sé" a alucinar

## 6 Pilares Matemáticos

| Pilar | Módulo | Responsabilidad |
|-------|--------|-----------------|
| Teoría de la Información | `information_theory` | Entropía, MI, Bottleneck, Rate-Distortion |
| Álgebra Lineal | `vector_space` | Embeddings estáticos, similitud, prototipos, PCA |
| Estadística Bayesiana | `bayesian` | Calibración, incertidumbre, desambiguación |
| Lógica Difusa | `fuzzy_logic` | Grados de membresía, reglas, operadores |
| Teoría de Grafos | `graph_theory` | UtteranceGraph, DialogueGraph, AMR-lite |
| Optimización | `optimization` | Distilación, cuantización INT8, podado, NAS |

## Flujo de Datos

```
Entrada (texto + historial opcional)
    ↓
Reglas lingüísticas exactas (umbral 0.95)
    ↓ (si no resuelve)
Embeddings estáticos + prototipos (umbral 0.85)
    ↓ (si no resuelve)
Encoder neuronal compacto multitarea
    ↓
Grafo semántico + estado conversacional
    ↓
Decisión calibrada + abstención
    ↓
Salida JSON versionado (NCLOutput)
```

## Esquema de Salida

Ver `src/ncl/core/schema.py` — `NCLOutput` con:
- `utterance`: análisis de la intervención (actos, intenciones, entidades, referencias, evidencia)
- `dialogue_update`: cambios en estado conversacional
- `decision`: siguiente paso recomendado, necesita_aclaración, abstención
- Metadatos: versión, timestamps, componentes_usados, tiempo_procesamiento

## Versionado

- Esquema JSON: `schema_version` en salida
- Modelo: `model_version` en salida
- API: SemVer en `pyproject.toml`

---

*Versión 1.0 — 19-12-2026*