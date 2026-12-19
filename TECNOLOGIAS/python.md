# Python — NCL

## Versión
- **Mínima**: 3.11
- **Soportadas**: 3.11, 3.12
- **Matrix CI**: 3.11, 3.12

## Gestión de Dependencias
- **Archivo**: `pyproject.toml` (PEP 621)
- **Lock**: `requirements-lock.txt` (generado via `pip compile` — futuro)
- **Entorno**: `python -m venv .venv` + `pip install -e .[dev]`

## Estándares de Código
Ver `UNIVERSALES/codigo.md` para detalles completos.

### Herramientas
| Herramienta | Propósito | Config |
|-------------|-----------|--------|
| `ruff` | Formato + Lint | `pyproject.toml` → `[tool.ruff]` |
| `mypy` | Tipado estático strict | `pyproject.toml` → `[tool.mypy]` |
| `pytest` | Tests + coverage | `pyproject.toml` → `[tool.pytest.ini_options]` |
| `reuse` | Licencias por archivo | `REUSE.toml` |

### Comandos Clave
```bash
# Formato + Lint
ruff format .
ruff check .

# Tipado
mypy src/ncl

# Tests
pytest --cov=ncl --cov-fail-under=80

# Licencias
reuse lint

# Build
python -m build
twine check dist/*
```

## Convenciones Específicas Python

### Imports
- Orden: stdlib → third-party → local (via `ruff`/`isort`)
- Relativos dentro de `ncl`: `from .core import ...`
- Evitar `import *`

### Tipado
- **Obligatorio** en código público nuevo
- `mypy --strict` pasa en CI
- `from __future__ import annotations` en todos los `.py`

### Docstrings
- Estilo Google (compatible `mkdocstrings`)
- Args, Returns, Raises, Example

### Patrones Recomendados
- Dataclasses + `field(default_factory=...)` para mutables
- Enums (str, Enum) para valores controlados
- `pydantic` para validación de entrada/salida (schemas)
- `pathlib.Path` para rutas
- `logging` estructurado (no `print` en librería)

### Async / Concurrencia
- NCL es **síncrono** en inferencia (CPU-bound)
- `asyncio` solo en CLI/API opcional (futuro)

## Empaquetado y Distribución
- **Backend**: `setuptools` + `wheel`
- **Formato**: `src-layout` (`src/ncl/`)
- **Publicación**: PyPI via `release.yml` (tag `v*`)
- **Versionado**: SemVer desde `pyproject.toml` → `__version__` en `src/ncl/__init__.py`

## Testing
Ver `UNIVERSALES/pruebas.md` y `VERIFICACION/baterias.md`.

### Marcadores pytest
| Marcador | Uso |
|----------|-----|
| `unit` | Tests unitarios rápidos |
| `adversarial` | Familias semánticas adversariales |
| `performance` | Benchmarks CPU/RAM/latencia |
| `slow` | Tests lentos (>5s) |
| `integration` | Pipeline completo, CLI |

### Cobertura
- Mínimo **80%** en código nuevo (`--cov-fail-under=80`)
- Reportes: `coverage.xml` (Codecov), terminal

## Seguridad
- `pip-audit` en CI job `security`
- No `eval`, `exec`, `pickle` en código de producción
- `secrets` module para tokens aleatorios
- `hashlib.sha256` para IDs y checksums

## Rendimiento
- **CPU-first**: Sin GPU obligatoria
- Perfilado: `python -m cProfile -o profile.stats script.py`
- Memoria: `memory_profiler` (opcional)
- Benchmarks: `pytest -m performance --benchmark-only`

## Herramientas de Desarrollo
| Herramienta | Uso |
|-------------|-----|
| `ruff` | Formato, lint, imports |
| `mypy` | Tipado estático |
| `pytest` | Tests |
| `coverage` | Cobertura |
| `reuse` | Licencias |
| `cyclonedx-bom` | SBOM |
| `pip-audit` | Vulnerabilidades |
| `twine` | Verificación paquete |
| `pre-commit` | Hooks locales (opcional) |

---

*Versión 1.0 — 19-12-2026*
*Actualizar tras cambios en toolchain o estándares*