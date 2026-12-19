# Procedimiento: Verificar Cambios — NCL

## Objetivo
Garantizar que todo cambio cumpla estándares de código, licencia, seguridad y pruebas antes de merge.

## Cuándo Aplicar
- En cada Pull Request contra `main`
- En push directo a `main` (solo maintainers, tras verificación local)
- En tags de release (`v*`)

## Pasos

### 1. Verificación Local (Pre-push)
```bash
# Formato y lint
ruff format --check .
ruff check .

# Tipado estático
mypy src/ncl

# Tests con cobertura
pytest --cov=ncl --cov-fail-under=80

# Licencias REUSE
reuse lint

# Build y verificación de paquete
python -m build
python -m twine check dist/*
```

### 2. CI Automatizado (GitHub Actions)
Workflows que se ejecutan en PR/push:
- **verify.yml** — Checks rápidos (lint, typecheck, tests, license, build, security)
- **ci.yml** — Suite completa (incluye matrix Python 3.11/3.12)

Ambos deben pasar (✅ verde) para permitir merge.

### 3. Revisión Humana
- Mínimo **1 aprobación** de maintainer
- Verificar: descripción clara, tests nuevos si aplica, CHANGELOG actualizado
- Commits con `Signed-off-by` (DCO 1.1)

### 4. Merge
- **Squash and merge** o **Rebase and merge** (mantiene `Signed-off-by`)
- Borrar rama remota tras merge
- CI de `main` se ejecuta post-merge

## Criterios de Aprobación (Definition of Done)

| Criterio | Obligatorio |
|----------|-------------|
| CI verde (verify + ci) | ✅ |
| Cobertura ≥ 80% en código nuevo | ✅ |
| `reuse lint` pasa | ✅ |
| `mypy --strict` pasa | ✅ |
| `ruff format --check` + `ruff check` pasan | ✅ |
| Tests adversariales relevantes añadidos | ✅ (si aplica) |
| CHANGELOG actualizado (Keep a Changelog) | ✅ |
| Commits con `Signed-off-by` | ✅ |
| 1 aprobación maintainer | ✅ |
| Sin conflictos con `main` | ✅ |

## Excepciones
- **Hotfix crítico de seguridad**: Puede saltar revisión humana si maintainer único, pero CI obligatorio
- **Docs-only**: Puede saltar tests si solo toca `.md`, pero lint/license/build obligatorios

## Rollback
Si merge rompe `main`:
1. Revert commit en GitHub (botón "Revert")
2. Investigar en rama aparte
3. Re-aplicar fix con verificación completa

## Herramientas
- `norma --modo vibecoding verificar` — Veredicto esquemático v1
- `norma --modo vibecoding auditar codigo` — Duplicación, fuente única
- `norma --modo vibecoding auditar seguridad` — Secrets, crypto, workflows, SBOM
- `norma --modo vibecoding auditar documentacion` — Integridad documental

---

*Versión 1.0 — 19-12-2026*