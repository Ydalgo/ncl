# Ficha de Roadmap — [Fase / Hito: Nombre]

## Metadatos
- **ID**: ROAD-XXXX
- **Fase**: [0-8] / Transversal
- **Fecha inicio estimada**: YYYY-MM-DD
- **Fecha fin estimada**: YYYY-MM-DD
- **Estado**: Planificado / En progreso / Bloqueado / Completado / Cancelado
- **Responsable**: [GitHub handle]

## Objetivo de la Fase
Descripción clara y medible de lo que se debe lograr al final de la fase.

## Hitos (Milestones)

| Hito | Descripción | Fecha objetivo | Criterio de completado | Estado |
|------|-------------|----------------|------------------------|--------|
| M1 | ... | YYYY-MM-DD | ... | Pendiente |
| M2 | ... | YYYY-MM-DD | ... | Pendiente |
| M3 | ... | YYYY-MM-DD | ... | Pendiente |

## Entregables

| Entregable | Tipo | Ubicación | Estado |
|------------|------|-----------|--------|
| ... | Código / Doc / Modelo / Dataset / Test | `src/...` / `docs/...` / `models/...` | Pendiente |

## Métricas de Éxito (KPIs de Fase)

| KPI | Valor Inicial | Valor Objetivo | Medición |
|-----|---------------|----------------|----------|
| Macro-F1 Intención | ... | ... | Test blind |
| Macro-F1 Entidades | ... | ... | Span-F1 |
| Accuracy Adversarial | ... | ... | Batería 2 |
| ECE (Calibración) | ... | ... | Test set |
| Latencia P99 (CPU) | ... | ... | Benchmark |
| RAM caliente | ... | ... | Benchmark |
| Tamaño modelo | ... | ... | `du -sh` |

## Dependencias

### Internas
- Fase anterior completada: [Sí/No] — Fase X
- PRs previos mergeados: #[números]

### Externas
- Datasets: [nombre, versión, licencia, hash]
- Modelos base: [nombre, versión, hash, licencia]
- Librerías: [nombre, versión pinned]

## Riesgos y Bloqueadores

| Riesgo/Bloqueador | Probabilidad | Impacto | Mitigación / Plan B | Estado |
|-------------------|--------------|---------|---------------------|--------|
| ... | Alta/Media/Baja | Alto/Medio/Bajo | ... | Abierto/Resuelto |

## Recursos Necesarios
- **Humanos**: [roles, dedicación estimada]
- **Computo**: [GPU/CPU, horas estimadas, presupuesto]
- **Datos**: [volumen, anotación, coste]

## Plan de Validación

### Tests de Aceptación de Fase
- [ ] Batería 1: Código (lint, typecheck, tests, coverage, license)
- [ ] Batería 2: Adversarial semántica (familias obligatorias)
- [ ] Batería 3: Rendimiento (CPU, RAM, latencia, throughput)
- [ ] Batería 4: Seguridad (pip-audit, actions SHA, SBOM)
- [ ] Batería 5: Documentación (auditoría completa)

### Evaluación Ciega (si aplica)
- Test set externo congelado: [ubicación, hash]
- Evaluador: [interno/tercero]
- Fecha planificada: YYYY-MM-DD

## Comunicación y Reporte
- **Sync semanal**: [día, hora, enlace]
- **Demo final de fase**: [fecha, audiencia]
- **Informe escrito**: `docs/informes/fase-X-YYYYMMDD.md`
- **Actualización ROADMAP.md**: [sí, tras completado]

## Decisiones de Arquitectura (ADRs)
- ADR-XXXX: [título, enlace, estado]

## Notas y Lecciones Aprendidas
(Se rellena durante/tras la fase)

---

## Registro de Cambios

| Fecha | Cambio | Autor | Commit |
|-------|--------|-------|--------|
| YYYY-MM-DD | Creación | [handle] | [SHA] |