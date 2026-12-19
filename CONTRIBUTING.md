# Guía de Contribución a NCL

Gracias por tu interés en contribuir a **NCL (Núcleo de Comprensión Lingüística)**.
Este documento describe el proceso y los requisitos para que tu contribución
pueda ser aceptada e integrada.

---

## 1. Certificación de Origen (DCO 1.1) — Obligatorio

**Todas las contribuciones requieren `Signed-off-by`** en el mensaje de commit.
Esto certifica que tienes derecho a aportar el código bajo la doble licencia
del proyecto (`EUPL-1.2 OR AGPL-3.0-only`).

### Cómo firmar

```bash
git commit -s -m "Tu mensaje de commit"
```

Esto añade automáticamente al final del mensaje:

```text
Signed-off-by: Tu Nombre <tu@email.com>
```

### Qué certifica el DCO

- (a) La contribución es tuya y tienes derecho a licenciarla bajo EUPL-1.2 OR AGPL-3.0-only; **o**
- (b) Se basa en trabajo previo cubierto por licencia open source compatible y tienes derecho a someterlo con modificaciones bajo la misma licencia; **o**
- (c) Te fue proporcionada directamente por alguien que certificó (a), (b) o (c) y no la modificaste.
- (d) Entiendes que la contribución es pública y se mantiene un registro indefinido.

**El DCO no transfiere derechos de autor** ni concede facultades de relicenciamiento unilateral.

---

## 2. Licenciamiento de Contribuciones

Toda contribución aceptada (PR fusionado) se incorpora **bajo ambas licencias**:
`EUPL-1.2 OR AGPL-3.0-only`. No se aceptan contribuciones bajo otras licencias.

---

## 3. Flujo de Trabajo

1. **Fork** del repositorio `Ydalgo/ncl`
2. **Crea una rama** descriptiva: `feat/descripcion-corta`, `fix/descripcion-corta`, `docs/...`
3. **Desarrolla** con commits atómicos y firmados (`git commit -s`)
4. **Ejecuta pruebas y linters** localmente (ver sección 5)
5. **Abre Pull Request** contra `main` con descripción clara
6. **Revisión**: al menos una aprobación + CI verde
7. **Merge** (squash o rebase, manteniendo `Signed-off-by`)

---

## 4. Estándares de Código

### Python

- **Versión mínima**: Python 3.11
- **Formateo**: `ruff format` (Black-compatible, line-length=100)
- **Linting**: `ruff check` (incluye pyflakes, pycodestyle, isort, etc.)
- **Tipado**: `mypy --strict` en código nuevo
- **Tests**: `pytest -xvs` con cobertura ≥ 80% en código nuevo

### Estructura de Commits

Usa **Conventional Commits** (prefijos):

```
feat: nueva funcionalidad
fix: corrección de bug
docs: cambios en documentación
refactor: refactor sin cambio de comportamiento
test: añadir/modificar tests
chore: mantenimiento, dependencias, CI
perf: mejora de rendimiento
```

Ejemplo:
```bash
git commit -s -m "feat(vector_space): añadir whitening de embeddings para isotropía"
```

### Cabeceras de Archivo (REUSE/SPDX)

Todo archivo fuente debe iniciar con:

```python
# SPDX-FileCopyrightText: 2026 Tu Nombre <tu@email.com>
# SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only
```

---

## 5. Verificación Local (pre-push)

```bash
# Instalar dependencias de desarrollo
pip install -e .[dev]

# Formateo + Lint + Tipado
ruff format .
ruff check .
mypy src/ncl

# Tests con cobertura
pytest --cov=ncl --cov-fail-under=80

# Verificación de licencias REUSE
reuse lint
```

---

## 6. Reporte de Vulnerabilidades

**No abras issue público** para vulnerabilidades de seguridad.
Envía los detalles a: **[GitHub](https://github.com/Ydalgo)** (PGP disponible en perfil GitHub).

---

## 7. Código de Conducta

Este proyecto sigue el [Contributor Covenant v2.1](https://www.contributor-covenant.org/version/2/1/code_of_conduct/).
El acoso, lenguaje excluyente o comportamiento inaceptable no se tolera.
Reportes: **[GitHub](https://github.com/Ydalgo)**

---

## 8. Créditos y Agradecimientos

Consulta [CREDITS.md](CREDITS.md) para la lista de contribuyentes,
herramientas y modelos que hacen posible NCL.

---

## 9. Contacto

Para dudas sobre contribución: **[GitHub](https://github.com/Ydalgo)** o abre un *Discussion* en GitHub.

---

*Última actualización: 19-12-2026*