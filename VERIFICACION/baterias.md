# Baterías de Verificación — NCL

## Batería 1: Código (Unitario + Lint + Tipado)

**Comando**: `norma --modo vibecoding verificar` + CI

| Check | Herramienta | Umbral |
|-------|-------------|--------|
| Formato | `ruff format --check` | 0 diffs |
| Lint | `ruff check` | 0 warnings/errors |
| Tipado | `mypy --strict src/ncl` | 0 errors |
| Tests unitarios | `pytest -m unit` | 100% pass |
| Cobertura | `pytest --cov-fail-under=80` | ≥ 80% |
| Licencias | `reuse lint` | 0 errores |

**Frecuencia**: En cada PR/push (CI `verify.yml`)

---

## Batería 2: Adversarial Semántica

**Comando**: `pytest -m adversarial -v`

### Familias Obligatorias (mínimo 1 caso cada una)

| Familia | Ejemplo Par Mínimo | Dimensión |
|---------|-------------------|-----------|
| Negación simple | "Puedes hacerlo" / "No puedes hacerlo" | Polaridad |
| Negación compuesta | "No quiero que lo hagas" / "Quiero que no lo hagas" | Alcance negación |
| Condición sí/no | "Hazlo si está listo" / "Hazlo aunque no esté listo" | Condicionalidad |
| Modalidad obligación | "Debes hacerlo" / "Tienes que hacerlo" / "Puedes hacerlo" | Fuerza modal |
| Modalidad permiso | "Puedes hacerlo" / "Te dejo hacerlo" / "Está permitido" | Permiso |
| Sujeto yo/tú/él | "Yo quiero" / "Tú quieres" / "Él quiere" | Acuerdo persona |
| Referencia anáfora | "Hazlo" (ref: acción anterior) / "Haz eso" (ref: objeto) | Resolución |
| Elipsis | "Sí" / "No" (respuesta a pregunta) | Contexto diálogo |
| Paráfrasis intención | "¿Qué hora es?" / "¿Me dices la hora?" / "Hora?" | Equivalencia |
| Ruido typo | "Que hora es?" / "¿K hora es?" | Robustez |

### Criterios de Paso
- **Accuracy ≥ 90%** en cada familia
- **Cero confusiones críticas** (negación invertida, modalidad opuesta)
- **Abstención preferida** a error en pares ambiguos

**Frecuencia**: En cada PR que toque `models/`, `core/schema.py`, `linguistics/`

---

## Batería 3: Rendimiento (CPU)

**Comando**: `pytest -m performance --benchmark-only`

### Métricas Objetivo (Hardware: 4 cores, 8GB RAM, sin GPU)

| Métrica | Mínimo | Objetivo |
|---------|--------|----------|
| Latencia P50 | < 100 ms | < 50 ms |
| Latencia P99 | < 200 ms | < 100 ms |
| RAM fría | < 500 MB | < 300 MB |
| RAM caliente | < 1 GB | < 500 MB |
| Throughput | > 10 utt/s | > 50 utt/s |
| Tamaño modelo (disco) | < 200 MB | < 100 MB |
| Tiempo carga | < 2 s | < 1 s |

### Perfiles por Fase
| Fase | Modelo | Latencia P99 objetivo |
|------|--------|----------------------|
| 1-2 (A0-A2) | TF-IDF / Model2Vec | < 20 ms |
| 3-4 (A3-A4) | DistilBERT/MiniLM INT8 | < 50 ms |
| 5-6 (A5-A7) | Encoder + GRU + Grafo | < 100 ms |
| 7+ (Runtime) | ONNX INT8 optimizado | < 30 ms |

**Frecuencia**: En release tags (`v*`) y mensual programado

---

## Batería 4: Seguridad y Cadena de Suministro

**Comando**: `norma --modo vibecoding auditar seguridad` + CI `security` job

| Check | Herramienta | Umbral |
|-------|-------------|--------|
| Secrets en código | `truffleHog` / `git-secrets` | 0 hallazgos |
| Dependencias vulnerables | `pip-audit` | 0 CVE critical/high |
| Actions pinedas por SHA | `norma` / revisión manual | 100% |
| SBOM generado | `cyclonedx-py` | Presente en release |
| Licencias compatibles | `reuse lint` | 0 conflictos |

**Frecuencia**: En cada PR (CI) + release tags

---

## Batería 5: Documentación

**Comando**: `norma --modo vibecoding auditar documentacion`

| Documento | Requerido | Validación |
|-----------|-----------|------------|
| `README.md` | ✅ | Existe, badges, quickstart |
| `LICENSE` | ✅ | SPDX dual válido |
| `LICENSING.md` | ✅ | Explicación dual |
| `CONTRIBUTING.md` | ✅ | DCO, flujo, estándares |
| `CHANGELOG.md` | ✅ | Keep a Changelog, SemVer |
| `CREDITS.md` | ✅ | Contribuyentes, herramientas, modelos |
| `NOTICE` | ✅ | Copyright, terceros, marcas |
| `TRADEMARK.md` | ✅ | Política de marca |
| `SIVP.md` | ✅ | Seguridad, reporte, PGP |
| `AGENTS.md` | ✅ | Guía IA |
| `UNIVERSALES/*.md` (9) | ✅ | Arquitectura, seguridad, licencias, repo, cripto, código, pruebas, equidad, IA |
| `PROCEDIMIENTOS/verificar-cambios.md` | ✅ | Procedimiento verificación |
| `VERIFICACION/baterias.md` | ✅ | Este documento |
| `docs/ROADMAP.md` | ✅ | Fases, hitos, criterios |
| `docs/PLANTILLAS/FICHA_TECNICA.md` | ✅ | Plantilla ficha técnica |
| `docs/PLANTILLAS/FICHA_IDEA.md` | ✅ | Plantilla ficha idea |
| `docs/PLANTILLAS/FICHA_ROADMAP.md` | ✅ | Plantilla ficha roadmap |

**Frecuencia**: En cada PR que toque docs/ + release tags

---

## Batería 6: Integración Completa (Pre-release)

**Comando**: Ejecución manual completa antes de tag `v*`

```bash
# 1. Verificación completa
ruff format --check . && ruff check . && mypy src/ncl

# 2. Tests completos
pytest --cov=ncl --cov-fail-under=80 -m "unit or adversarial"

# 3. Rendimiento
pytest -m performance --benchmark-only

# 4. Seguridad
pip-audit && norma --modo vibecoding auditar seguridad

# 5. Documentación
norma --modo vibecoding auditar documentacion

# 6. Build + SBOM
python -m build && cyclonedx-py -o sbom.spdx.json --format json
twine check dist/*

# 7. Changelog actualizado
# 8. Tag y push
git tag -s vX.Y.Z -m "Release vX.Y.Z"
git push origin vX.Y.Z
```

**Criterio de Go/No-Go**: **Todas las baterías 1-5 en verde**

---

## Registro de Resultados

Resultados guardados en:
- GitHub Actions artifacts (coverage, SBOM, security audit, benchmarks)
- `.norma/runs.jsonl` (histórico de `norma verificar`)
- Release notes en GitHub (métricas clave por versión)

---

*Versión 1.0 — 19-12-2026*