# Ficha de Idea / Propuesta — [Título]

## Metadatos
- **ID**: IDEA-XXXX
- **Fecha**: YYYY-MM-DD
- **Autor**: [GitHub handle]
- **Estado**: Propuesta / En análisis / Aceptada / Rechazada / Postergada
- **Prioridad**: Alta / Media / Baja
- **Esfuerzo estimado**: XS / S / M / L / XL (días persona)

## Resumen Ejecutivo
Descripción en 1-2 párrafos de la idea, su valor y alcance.

## Problema / Oportunidad
- Qué problema resuelve o qué oportunidad captura
- Impacto si no se hace (coste de oportunidad)
- Usuarios/beneficiarios afectados

## Solución Propuesta
Descripción técnica de alto nivel de la solución.

### Alternativas Consideradas
| Alternativa | Ventajas | Desventajas | Decisión |
|-------------|----------|-------------|----------|
| ... | ... | ... | Descartada/Seleccionada |

## Análisis de Impacto

### Arquitectura
- Módulos afectados: [`src/ncl/...`]
- Cambios breaking: Sí / No
- Migración requerida: Sí / No

### Rendimiento
- Latencia esperada: +X% / -X% / =
- Memoria esperada: +X% / -X% / =
- Tamaño modelo: +X% / -X% / =

### Datos
- Nuevos datos requeridos: Sí / No
- Cambios en particiones: Sí / No

### Licencia / Legal
- Nuevas dependencias: [lista con licencias]
- Compatibilidad EUPL-1.2 OR AGPL-3.0-only: Sí / No / Requiere análisis

## Plan de Implementación

### Fases
| Fase | Entregable | Esfuerzo | Dependencias |
|------|------------|----------|--------------|
| 1 | ... | X dias | ... |
| 2 | ... | X dias | Fase 1 |
| 3 | ... | X dias | Fase 2 |

### Criterios de Aceptación (Definition of Done)
- [ ] Tests unitarios (≥80% cobertura código nuevo)
- [ ] Tests adversariales relevantes
- [ ] Benchmark rendimiento (si aplica)
- [ ] Documentación actualizada (README, docs/, docstrings)
- [ ] CHANGELOG actualizado
- [ ] `reuse lint` pasa
- [ ] CI verde en PR

## Riesgos y Mitigación
| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| ... | Alta/Media/Baja | Alto/Medio/Bajo | ... |

## Métricas de Éxito (KPIs)
| KPI | Valor Actual | Valor Objetivo | Medición |
|-----|--------------|----------------|----------|
| ... | ... | ... | ... |

## Decisión
- **Aceptada**: [Fecha] — Commit: [SHA] — Por: [GitHub handle]
- **Rechazada**: [Fecha] — Motivo: [razón]
- **Postergada**: [Fecha] — Próxima revisión: [YYYY-MM-DD]

## Seguimiento
- Issue/PR de implementación: #[número]
- Próxima revisión: YYYY-MM-DD
- Responsable seguimiento: [GitHub handle]