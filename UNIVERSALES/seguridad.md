# Seguridad — NCL

## Modelo de Amenazas

### Activos
- Código fuente y pesos de modelos
- Datos de entrada del usuario (utterances, historial)
- Salidas estructuradas (decisiones, entidades)
- Credenciales de CI/CD (GitHub Actions, PyPI)

### Amenazas Principales
| Amenaza | Mitigación |
|---------|------------|
| Inyección de prompt / adversarial | Validación estricta de entrada, sanitización, límites de longitud |
| Exfiltración de datos | Sin telemetría, sin red en inferencia, local-first |
| Compromiso de dependencias | `pip-audit` en CI, actions pinedas por SHA, SBOM en releases |
| Ataques de cadena de suministro | Verificación de firmas (futuro), hashes de dependencias |
| Uso malicioso de API | Rate limiting, validación de esquema, abstención en entradas anómalas |

## Controles de Seguridad

### Código
- **SAST**: Ruff (lint), MyPy (tipado estricto)
- **Dependencias**: `pip-audit` en CI job `security`
- **Actions**: Todas pinedas por SHA completo
- **Secrets**: Solo vía GitHub Secrets, nunca en código

### Runtime
- **Sin red**: Inferencia 100% local, sin llamadas externas
- **Sin telemetría**: No se envían datos a terceros
- **Memoria acotada**: Límites configurables de RAM y contexto
- **Timeouts**: Límites de tiempo de inferencia por utterance

### Cadena de Suministro
- **SBOM**: Generado en cada release (SPDX JSON via cyclonedx-py)
- **Firmas**: Verificación de firmas en releases (futuro: cosign/SLSA)
- **PQC**: Inventario criptográfico en `criptografia.md`

## Reporte de Vulnerabilidades

Ver `SIVP.md` — Canales privados, SLA por severidad, divulgación coordinada.

## Contacto Seguridad

**[GitHub Security Advisories](https://github.com/Ydalgo/ncl/security/advisories/new)** o **[GitHub](https://github.com/Ydalgo)**

---

*Versión 1.0 — 19-12-2026*