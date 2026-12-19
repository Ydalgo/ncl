# Repositorio — NCL

## Estructura de Ramas

- `main` — Rama principal, protegida, solo merge vía PR con CI verde
- `feat/*`, `fix/*`, `docs/*`, `refactor/*`, `test/*`, `chore/*` — Ramas de trabajo
- `release/v*` — Tags de versión (ej. `v0.1.0`)

## Convenciones

### Commits
- **Conventional Commits** obligatorio
- `Signed-off-by` (DCO 1.1) en todos los commits
- Formato: `tipo(ámbito): descripción`
- Tipos: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`

### Pull Requests
- Base: `main`
- Descripción: qué, por qué, cómo testear
- CI obligatorio: lint, typecheck, tests, license-check, build
- Mínimo 1 aprobación
- Merge: squash o rebase (mantiene `Signed-off-by`)

### Versionado
- **SemVer** estricto (MAJOR.MINOR.PATCH)
- Tags: `vX.Y.Z` (ej. `v0.1.0`)
- Changelog: `CHANGELOG.md` formato Keep a Changelog

## CI/CD

### Workflows
| Workflow | Trigger | Propósito |
|----------|---------|-----------|
| `ci.yml` | push/PR a main | Lint, typecheck, tests, coverage, license, build, security |
| `verify.yml` | PR/push a main | Pre-push: todas las checks rápidas |
| `release.yml` | tag `v*` | Build, SBOM, changelog, GitHub Release, PyPI publish |

### Permisos
- `contents: read` por defecto
- `contents: write` + `packages: write` solo en release
- Mínimo privilegio

## Seguridad GitHub

- Branch protection en `main`: CI requerido, 1 approval, no force push
- Actions pinedas por SHA completo
- Secrets solo en GitHub Settings
- Dependabot para actualizaciones de seguridad (futuro)

## Governance

- **BDFL**: Ydalgo (decisiones finales de arquitectura)
- **Colaboradores**: Via PR + DCO
- **Issues/Discussions**: GitHub Issues y Discussions
- **Seguridad**: GitHub Security Advisories

---

*Versión 1.0 — 19-12-2026*