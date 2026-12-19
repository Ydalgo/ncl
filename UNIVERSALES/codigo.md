# Estándares de Código — NCL

## Python

### Versión
- **Mínima**: Python 3.11
- **Objetivo**: 3.11, 3.12 (test matrix en CI)

### Formateo y Lint
- **Herramienta**: `ruff` (reemplaza Black, isort, flake8, pyupgrade, etc.)
- **Config**: `pyproject.toml` → `[tool.ruff]`
- **Line-length**: 100
- **Target**: py311
- **Select**: E, F, I, W, C4, UP, B, SIM, T20, ARG, PTH, ERA, PL, TRY
- **Ignore**: S101 (assert en tests), T201 (print en scripts), ARG001, PL002

```bash
ruff format .
ruff check .
```

### Tipado Estático
- **Herramienta**: `mypy --strict`
- **Config**: `pyproject.toml` → `[tool.mypy]`
- **Obligatorio** en código nuevo
- `disallow_untyped_defs = true`
- `no_implicit_optional = true`

```bash
mypy src/ncl
```

### Tests
- **Framework**: `pytest`
- **Cobertura**: ≥ 80% en código nuevo (`--cov-fail-under=80`)
- **Marcadores**: `unit`, `adversarial`, `performance`, `slow`, `integration`
- **Ubicación**: `tests/unit/`, `tests/adversarial/`, `tests/performance/`

```bash
pytest --cov=ncl --cov-fail-under=80
```

### Cabeceras SPDX (REUSE)
**Obligatorio** en todo archivo `.py`:

```python
# SPDX-FileCopyrightText: 2026 Ydalgo <https://github.com/Ydalgo>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only
```

Ver `REUSE.toml` para declaraciones por patrón de archivo.

### Imports
- Orden: stdlib → third-party → local (via `ruff` / `isort`)
- Relativos dentro de `ncl` (`from .core import ...`)

### Nombrado
- **snake_case**: variables, funciones, módulos, paquetes
- **PascalCase**: clases, excepciones, enums
- **UPPER_SNAKE_CASE**: constantes
- **Prefijos privados**: `_interno`, `__dunder__` solo para name mangling

### Docstrings
- **Google style** (compatible con `mkdocstrings`)
- Obligatorio en: módulos públicos, clases, funciones/métodos públicos
- Args, Returns, Raises, Example

```python
def funcion(param: str) -> int:
    """Descripción breve.

    Args:
        param: Descripción.

    Returns:
        Descripción del retorno.

    Raises:
        ValueError: Si param es inválido.
    """
```

## Commits

### Convención
- **Conventional Commits** obligatorio
- `git commit -s` (DCO 1.1)
- Formato: `tipo(ámbito): descripción`

| Tipo | Uso |
|------|-----|
| `feat` | Nueva funcionalidad |
| `fix` | Corrección de bug |
| `docs` | Documentación |
| `refactor` | Refactor sin cambio de comportamiento |
| `test` | Tests |
| `chore` | Mantenimiento, deps, CI |
| `perf` | Rendimiento |

### Ejemplos
```bash
git commit -s -m "feat(vector_space): añadir whitening para isotropía"
git commit -s -m "fix(bayesian): corregir temperature scaling en logits negativos"
git commit -s -m "docs(readme): actualizar badges y sección hardware"
```

## CI/CD

### Checks Obligatorios (pre-merge)
1. `ruff format --check .`
2. `ruff check .`
3. `mypy src/ncl`
4. `pytest --cov=ncl --cov-fail-under=80`
5. `reuse lint`
6. `python -m build && twine check dist/*`

### Workflows
Ver `.github/workflows/`:
- `ci.yml` — Completo (lint, typecheck, test, license, build, security)
- `verify.yml` — Pre-push rápido
- `release.yml` — Tags `v*` (build, SBOM, release, PyPI)

---

*Versión 1.0 — 19-12-2026*