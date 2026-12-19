# Política de Seguridad y Vulnerabilidades — NCL

## Reporte de Vulnerabilidades

**NO abras issue público** para vulnerabilidades de seguridad.

### Canales Privados

| Canal | Detalles |
|-------|----------|
| **Contacto** | [GitHub](https://github.com/Ydalgo) (PGP: ver perfil GitHub) |
| **GitHub Security Advisories** | Pestaña "Security" → "Report a vulnerability" |

### Información Requerida

Incluye en el reporte:
1. Descripción clara de la vulnerabilidad
2. Pasos para reproducir (PoC si es posible)
3. Impacto estimado (confidencialidad, integridad, disponibilidad)
4. Versiones afectadas (commit/tag)
5. Si ya se ha explotado o divulgado públicamente
6. Tu información de contacto para coordinación

## Proceso de Respuesta

| Plazo | Acción |
|-------|--------|
| **24-48h** | Acuse de recibo y triaje inicial |
| **7 días** | Evaluación de severidad (CVSS), plan de mitigación |
| **30 días** | Fix desarrollado, testado y release de seguridad |
| **90 días** | Divulgación coordinada (CVE si aplica) |

## Severidad y SLA

| Severidad (CVSS) | SLA Fix | Ejemplos |
|------------------|---------|----------|
| Crítico (9.0-10.0) | 72h | RCE, SQLi, bypass auth, supply chain |
| Alto (7.0-8.9) | 7 días | Escalada privilegios, SSRF, XXE |
| Medio (4.0-6.9) | 30 días | XSS, IDOR, info disclosure |
| Bajo (0.1-3.9) | 90 días | Rate limit bypass, CSP weak |

## Alcance

### Dentro de Alcance (In-scope)
- Código fuente en `src/ncl/`
- Pipeline de inferencia y CLI/API
- Dependencias declaradas en `pyproject.toml`
- Workflows de CI/CD (`.github/workflows/`)
- Scripts de instalación/entrenamiento (`scripts/`, `experiments/`)

### Fuera de Alcance (Out-of-scope)
- Modelos/datos de terceros descargados por el usuario
- Hardware/infraestructura del usuario
- Configuración del sistema operativo
- Vulnerabilidades en dependencias transitorias ya parcheadas upstream
- Issues de privacidad no relacionados con código (ej. datos de entrenamiento)

## Divulgación Coordinada

1. Reporte privado recibido
2. Confirmación y triaje (24-48h)
3. Desarrollo de fix en rama privada
4. Release de seguridad (patch version)
5. Publicación de **GitHub Security Advisory** con CVE
6. Notificación a listas de distribución (si existen)
7. Divulgación pública tras 90 días o release, lo que antes

## Reconocimientos

Los investigadores que reporten vulnerabilidades válidas serán reconocidos
(en la medida que deseen) en:
- Security Advisory de GitHub
- CHANGELOG.md (sección Seguridad)
- Hall of Fame en README (opcional)

## Seguridad en la Cadena de Suministro

- `pip-audit` en CI (workflow `security`)
- `REUSE` para trazabilidad de licencias
- `SBOM` SPDX 2.3 generado en release (`sbom.spdx.json`)
- Dependencias fijadas por hash en `requirements-lock.txt` (futuro)
- Verificación de firmas en releases (cosign/slsa - futuro)

## Contacto PGP

```
-----BEGIN PGP PUBLIC KEY BLOCK-----
(Disponible en https://github.com/Ydalgo.gpg)
-----END PGP PUBLIC KEY BLOCK-----
```

O usar GitHub Security Advisories (recomendado para no-PGP).

---

*Versión 1.0 — 19-12-2026*
*Basada en mejores prácticas de OpenSSF, GitHub Security, y coordinación CVE.*