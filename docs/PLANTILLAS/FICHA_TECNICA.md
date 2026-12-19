# Ficha Técnica — [Nombre del Componente/Experimento]

## Metadatos
- **ID**: TEC-XXXX
- **Fecha**: YYYY-MM-DD
- **Autor**: [GitHub handle]
- **Estado**: Borrador / En revisión / Aprobado / Obsoleto
- **Versión**: 1.0

## Descripción
Breve descripción (2-3 líneas) del componente, experimento o decisión técnica.

## Contexto y Motivación
- Qué problema resuelve
- Por qué esta aproximación
- Alternativas consideradas y descartadas

## Especificación Técnica

### Entradas
| Parámetro | Tipo | Requerido | Descripción |
|-----------|------|-----------|-------------|
| ... | ... | Sí/No | ... |

### Salidas
| Campo | Tipo | Descripción |
|-------|------|-------------|
| ... | ... | ... |

### Dependencias
- Librerías externas (versión pinned)
- Modelos preentrenados (nombre, hash, licencia)
- Datos requeridos (fuente, partición, hash)

### Algoritmo / Arquitectura
Descripción técnica detallada (pseudocódigo, diagrama ASCII, fórmulas).

## Configuración e Hiperparámetros
| Parámetro | Valor | Justificación |
|-----------|-------|---------------|
| ... | ... | ... |

## Evaluación

### Métricas Objetivo
| Métrica | Valor Objetivo | Valor Actual |
|---------|----------------|--------------|
| ... | ... | ... |

### Dataset de Prueba
- Nombre, versión, hash, partición usada
- Métricas desagregadas por fenómeno si aplica

### Resultados de Benchmark
| Hardware | Latencia P50/P99 | RAM | Throughput |
|----------|------------------|-----|------------|
| ... | ... | ... | ... |

## Riesgos y Limitaciones
- Sesgos conocidos
- Casos de fallo esperados
- Condiciones de abstención

## Mantenimiento
- Responsable: [GitHub handle]
- Frecuencia de revisión: [trimestral/semestral]
- Próxima revisión: YYYY-MM-DD

## Trazabilidad
- Issues/PRs relacionados: #[número]
- ADRs relacionados: ADR-XXX
- Commits: `git log --oneline --grep="TEC-XXXX"`

## Aprobación
- Revisor: [GitHub handle]
- Fecha: YYYY-MM-DD
- Commit de merge: [SHA]