# Licenciamiento Dual de NCL (EUPL-1.2 OR AGPL-3.0-only)

**Licenciamiento Dual de NCL (EUPL-1.2 OR AGPL-3.0-only)**

![EUPL v. 1.2](https://img.shields.io/badge/EUPL-v.1.2-blue.svg)
![GNU AGPLv3](https://img.shields.io/badge/AGPL-v3.0--only-orange.svg)

**NCL (Núcleo de Comprensión Lingüística)** se distribuye bajo un modelo de **doble licencia libre disyuntiva** sobre una **única base de código y una única comunidad**:

```text
SPDX-License-Identifier: EUPL-1.2 OR AGPL-3.0-only
```

Cualquier usuario o entidad que reciba el proyecto puede elegir utilizar, modificar y redistribuir el código bajo los términos de **una** de estas dos licencias libres alternativas:

1. **EUPL-1.2** (European Union Public Licence v. 1.2) — opción europea promovida por la Comisión Europea, disponible en 23 idiomas oficiales y con mecanismos expresos de compatibilidad en su Apéndice.

2. **AGPL-3.0-only** (GNU Affero General Public License v3.0, estrictamente versión 3) — licencia copyleft fuerte de la Free Software Foundation con variante explícita `-only` (NO `AGPL-3.0-or-later`).

No existe una edición comunitaria frente a una empresarial ni se comercializan licencias privativas paralelas. Ambas opciones garantizan las libertades del software libre y el copyleft en red/SaaS.

---

## Precisión jurídica: red, SaaS e interoperabilidad

Tanto **EUPL-1.2** como **AGPL-3.0-only** contemplan la distribución y la comunicación o interacción por red cuando el software se ofrece como servicio.

La diferencia principal entre ambas licencias no es simplemente "proteger o no el SaaS", sino su **régimen de compatibilidad, interoperabilidad y obligaciones específicas**:

- **EUPL-1.2** incluye una lista expresa de licencias compatibles en su Apéndice para facilitar la integración con otros proyectos libres y resulta especialmente adecuada para proyectos que buscan máxima interoperabilidad en el ecosistema europeo e internacional.

- **AGPL-3.0-only** aplica las obligaciones de reciprocidad y puesta a disposición del código fuente bajo los términos específicos de la familia GNU Affero v3, con la certeza de que la versión de la licencia no cambiará unilateralmente (variante `-only`).

---

## Contribuciones y DCO 1.1

Para evitar fragmentar la base de código en partes incompatibles entre sí:

- **Toda contribución aceptada se incorpora bajo ambas licencias alternativas** (EUPL-1.2 OR AGPL-3.0-only).
- **Todas las contribuciones requieren certificación de origen mediante DCO 1.1** (Developer Certificate of Origin, `Signed-off-by: Nombre <correo>`).
- El **DCO 1.1** acredita que el colaborador tiene derecho a aportar el código bajo las licencias declaradas del proyecto (EUPL-1.2 OR AGPL-3.0-only), pero **no transfiere los derechos de autor** ni concede facultades adicionales de relicenciamiento unilateral.

Consulta [CONTRIBUTING.md](CONTRIBUTING.md) para las instrucciones prácticas de contribución y firma DCO.

---

## Mapa de archivos de licenciamiento

| Archivo | Responsabilidad |
|---------|-----------------|
| `LICENSE` | Aviso principal de doble licencia disyuntiva (EUPL-1.2 OR AGPL-3.0-only) |
| `LICENSES/EUPL-1.2.txt` | Texto oficial completo de EUPL-1.2 (en español; otros idiomas en [EUPL](https://joinup.ec.europa.eu/collection/eupl/eupl-text-eupl-12)) |
| `LICENSES/AGPL-3.0-only.txt` | Texto oficial completo de AGPL-3.0-only |
| `DCO` | Texto oficial del Developer Certificate of Origin v1.1 |
| `LICENSING.md` | Este archivo: explicación detallada del modelo de doble licencia y decisiones jurídicas |
| `CONTRIBUTING.md` | Reglas de contribución, incorporación dual y Signed-off-by (DCO 1.1) |
| `REUSE.toml` | Declaración y trazabilidad de licencias conforme a la especificación REUSE |
| `NOTICE` | Avisos de atribución, copyright y terceros |

---

## Especificación REUSE

Este proyecto sigue la [especificación REUSE](https://reuse.software/) para la declaración de licencias a nivel de archivo. El archivo `REUSE.toml` y las cabeceras SPDX en cada archivo fuente permiten la verificación automatizada:

```bash
reuse lint
```

---

## Preguntas frecuentes

### ¿Por qué doble licencia?

Para maximizar la compatibilidad y adopción: EUPL-1.2 es nativa en el marco jurídico europeo y tiene lista expresa de licencias compatibles; AGPL-3.0-only es el estándar copyleft fuerte reconocido globalmente para software en red. El usuario elige la que mejor se adapte a su contexto jurídico.

### ¿Puedo cambiar de licencia después de recibir el código?

Sí. Al recibir el código bajo `EUPL-1.2 OR AGPL-3.0-only`, usted elige una. Una vez elegida, esa es la licencia que rige su uso y redistribución. No puede "mezclar" las dos en una misma distribución.

### ¿Qué pasa con las contribuciones de terceros?

Todas las contribuciones aceptadas (PRs fusionados) se incorporan **bajo ambas licencias**. El DCO 1.1 garantiza que el contribuyente tiene derecho a hacerlo.

### ¿Esto afecta a modelos/datos entrenados con NCL?

No. La licencia cubre el **código fuente del proyecto NCL**. Los modelos entrenados, datasets generados o salidas del sistema son obra del usuario y no derivan automáticamente de la licencia del código (salvo que el usuario incorpore código sustancial de NCL en ellos).

### ¿Qué significa "AGPL-3.0-only" frente a "AGPL-3.0-or-later"?

`-only` fija la versión a v3.0 exactamente. No se concede permiso automático para versiones futuras que publique la FSF. Esto da certidumbre jurídica: los términos no cambiarán sin consentimiento explícito de los titulares de derechos.

---

## Contacto legal

Para consultas sobre licenciamiento: **[GitHub](https://github.com/Ydalgo)**

*Este documento es informativo y no sustituye el texto legal de las licencias.*