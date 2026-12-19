# Equidad y Sesgos — NCL

## Principios

1. **No discriminación**: El sistema no debe producir resultados sistemáticamente peores por dialecto, registro, longitud, género gramatical, o características demográficas inferibles del lenguaje.

2. **Transparencia de limitaciones**: Documentar explícitamente qué poblaciones/dialectos están subrepresentados en datos de entrenamiento/evaluación.

3. **Evaluación desagregada**: Métricas por subgrupo (dialecto, longitud, registro, presencia de ruido), no solo agregadas.

## Dimensiones de Evaluación

| Dimensión | Subgrupos | Métrica |
|-----------|-----------|---------|
| **Dialecto/Variedad** | Peninsular, Mexicano, Rioplatense, Caribeño, Andino, etc. | Macro-F1 por variedad |
| **Registro** | Formal, coloquial, técnico, administrativo | Macro-F1 por registro |
| **Longitud** | <10, 10-30, 30-100, >100 tokens | Degradación relativa |
| **Ruido/Errores** | Limpio, typos leves, typos severos, código-switching | Robustez relativa |
| **Género gramatical** | Masculino, femenino, neutro/epiceno, mixto | Paridad en entidades/referencias |
| **Edad/Generación** | Joven (<30), adulto (30-60), mayor (>60) — inferido por vocabulario | Detección de sesgo generacional |

## Datos de Referencia

### Cobertura Actual (Estimada)
| Dialecto | MASSIVE | MTOP | AnCora | Propios | Total estimado |
|----------|---------|------|--------|---------|----------------|
| Peninsular | ✅ | ✅ | ✅ (periodístico) | 🟡 | Alto |
| Mexicano | 🟡 | 🟡 | ❌ | 🟡 | Medio |
| Rioplatense | 🟡 | 🟡 | ❌ | 🟡 | Medio |
| Caribeño | 🟡 | 🟡 | ❌ | ❌ | Bajo |
| Andino | 🟡 | 🟡 | ❌ | ❌ | Bajo |

**Leyenda**: ✅ Bueno, 🟡 Parcial, ❌ Ausente

### Acciones para Mejorar Cobertura
1. Reclutar anotadores nativos por variedad
2. Crear plantillas sintéticas composicionales por dialecto
3. Incluir corpora públicos: Corpus del Español del Siglo XXI (CORPES), Glosario de Variedades
3. Evaluar en benchmarks multilingües (XTREME-R, AmericasNLI)

## Métricas de Equidad

Para cada capacidad principal (intención, entidades, referencias, estado):

```
Equidad = 1 - (max_subgrupo(metric) - min_subgrupo(metric)) / max_subgrupo(metric)
```

Objetivo: **Equidad ≥ 0.9** (diferencia relativa < 10% entre mejor y peor subgrupo)

## Mitigación de Sesgos Conocidos

| Sesgo Detectado | Mitigación |
|-----------------|------------|
| Mejor rendimiento en español peninsular formal | Aumentar datos mexicano/rioplatense/colombiano |
| Entidades de persona: mejor en masculino genérico | Aumentar ejemplos femenino, epiceno, mixto |
| Referencias: falla más en clíticos (lo/la/le) | Reglas lingüísticas específicas + datos aumentados |
| Negación: "no está mal" → positivo | Pares adversariales obligatorios en test |
| Longitud >50 tokens: degradación | Chunking + memoria explícita, evaluar por tramos |

## Gobernanza

- **Revisión trimestral** de métricas desagregadas
- **Umbral de alarma**: Equidad < 0.85 en cualquier capacidad → bloquear release
- **Responsable**: Mantenedor principal (Ydalgo)
- **Reporte**: Incluir en CHANGELOG y release notes

## Referencias

- "Gender Bias in NLP" (Stanovsky et al., 2019)
- "Dialect Bias in NLP" (Blodgett et al., 2016)
- "Fairness in Machine Learning" (Barocas et al., 2019)
- NIST AI RMF: https://airc.nist.gov/AI_RMF_Knowledge_Base

---

*Versión 1.0 — 19-12-2026*