# Checklist de Verificación — NCL

## Pre-commit (Local)
- [ ] `ruff format --check .` — Sin diffs
- [ ] `ruff check .` — 0 warnings/errors
- [ ] `mypy src/ncl` — 0 errors
- [ ] `pytest --cov=ncl --cov-fail-under=80 -q` — Pass
- [ ] `reuse lint` — 0 errores
- [ ] `git commit -s` — Signed-off-by presente

## Pre-push / PR
- [ ] CI `verify.yml` verde
- [ ] CI `ci.yml` verde (incluye matrix 3.11/3.12)
- [ ] Cobertura ≥ 80% en código nuevo
- [ ] Tests adversariales relevantes añadidos
- [ ] CHANGELOG actualizado (Keep a Changelog)
- [ ] Descripción PR clara: qué, por qué, cómo testear
- [ ] Mínimo 1 aprobación maintainer

## Pre-release (Tag `v*`)
- [ ] Todas las baterías 1-5 en verde
- [ ] `pytest -m performance` cumple objetivos CPU/RAM/latencia
- [ ] `pip-audit` — 0 CVE critical/high
- [ ] `cyclonedx-py` genera `sbom.spdx.json` válido
- [ ] `python -m build && twine check dist/*` — Pass
- [ ] CHANGELOG con entrada para la versión
- [ ] Tag firmado: `git tag -s vX.Y.Z`
- [ ] Release notes generadas
- [ ] SBOM adjunto en release

## Documentación (Auditoría `norma`)
- [ ] `README.md` — Existe, badges, quickstart
- [ ] `LICENSE` — SPDX dual válido
- [ ] `LICENSING.md` — Explicación dual
- [ ] `CONTRIBUTING.md` — DCO, flujo, estándares
- [ ] `CHANGELOG.md` — Keep a Changelog, SemVer
- [ ] `CREDITS.md` — Contribuyentes, herramientas, modelos
- [ ] `NOTICE` — Copyright, terceros, marcas
- [ ] `TRADEMARK.md` — Política de marca
- [ ] `SIVP.md` — Seguridad, reporte, PGP
- [ ] `AGENTS.md` — Guía IA
- [ ] `UNIVERSALES/arquitectura.md`
- [ ] `UNIVERSALES/seguridad.md`
- [ ] `UNIVERSALES/licencias.md`
- [ ] `UNIVERSALES/repositorio.md`
- [ ] `UNIVERSALES/criptografia.md`
- [ ] `UNIVERSALES/codigo.md`
- [ ] `UNIVERSALES/pruebas.md`
- [ ] `UNIVERSALES/equidad.md`
- [ ] `UNIVERSALES/ia.md`
- [ ] `PROCEDIMIENTOS/verificar-cambios.md`
- [ ] `VERIFICACION/baterias.md`
- [ ] `docs/ROADMAP.md`
- [ ] `docs/PLANTILLAS/FICHA_TECNICA.md`
- [ ] `docs/PLANTILLAS/FICHA_IDEA.md`
- [ ] `docs/PLANTILLAS/FICHA_ROADMAP.md`

## Código (SPDX + Calidad)
- [ ] Todos los `.py` tienen cabecera SPDX
- [ ] `pyproject.toml` sin email inventado
- [ ] `REUSE.toml` con copyright correcto
- [ ] Actions pinedas por SHA completo
- [ ] `requirements-lock.txt` generado (futuro)

## Seguridad
- [ ] `pip-audit` sin CVE critical/high
- [ ] No secrets en código/historial
- [ ] SBOM generado en release
- [ ] PQC inventario en `UNIVERSALES/criptografia.md`

---

*Última revisión: 19-12-2026*
*Ejecutar `norma --modo vibecoding verificar` para veredicto automatizado*