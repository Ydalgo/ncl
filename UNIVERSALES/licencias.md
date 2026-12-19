# Licencias — NCL

## Licencia Principal

**Doble licencia libre disyuntiva**: `EUPL-1.2 OR AGPL-3.0-only`

SPDX: `EUPL-1.2 OR AGPL-3.0-only`

### Opciones

1. **EUPL-1.2** — European Union Public Licence v.1.2
   - Promovida por la Comisión Europea
   - 23 idiomas oficiales
   - Apéndice con licencias compatibles expresas
   - Adecuada para interoperabilidad en ecosistema europeo

2. **AGPL-3.0-only** — GNU Affero GPL v3.0 (estrictamente v3, sin `or-later`)
   - Copyleft fuerte para software en red/SaaS
   - Variante `-only` fija la versión (certidumbre jurídica)
   - Requiere poner código fuente a disposición en uso en red

### Elección
El receptor elige **una** de las dos al recibir el código. No se pueden mezclar en una misma distribución.

## Archivos de Licencia

| Archivo | Contenido |
|---------|-----------|
| `LICENSE` | Aviso principal dual |
| `LICENSES/EUPL-1.2.txt` | Texto oficial EUPL-1.2 (español) |
| `LICENSES/AGPL-3.0-only.txt` | Texto oficial AGPL-3.0-only |
| `LICENSING.md` | Explicación detallada del modelo dual |
| `REUSE.toml` | Declaración REUSE 3.0 por archivo |

## Compatibilidad

- **EUPL-1.2**: Compatible con GPL-2.0, GPL-3.0, AGPL-3.0, LGPL, MPL-2.0, Apache-2.0, BSD, MIT (ver Apéndice EUPL)
- **AGPL-3.0-only**: Compatible con GPL-3.0, AGPL-3.0

## Terceros

Ver `NOTICE` para lista de dependencias y sus licencias:
- Apache-2.0: Model2Vec, Sentence Transformers, SetFit, HuggingFace Transformers, Stanza, ONNX Runtime
- MIT: fastText, spaCy, NumPy, SciPy, scikit-learn
- BSD-3-Clause: PyTorch, scikit-learn, NumPy, SciPy
- CC-BY-4.0: Universal Dependencies, MASSIVE, PAWS-X

## Contribuciones

Todas las contribuciones (PRs fusionados) se incorporan **bajo ambas licencias**.
Requerido: `Signed-off-by` (DCO 1.1) en cada commit.

Ver `CONTRIBUTING.md` y `DCO`.

---

*Versión 1.0 — 19-12-2026*