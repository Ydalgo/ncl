# Ficha Legal: CORPES XXI (RAE/ASALE)

## Identificación del Recurso

| Campo | Valor |
|-------|-------|
| **Nombre** | CORPES XXI - Corpus del Español del Siglo XXI |
| **Institución** | Real Academia Española (RAE) / Asociación de Academias de la Lengua Española (ASALE) |
| **URL Oficial** | https://www.rae.es/corpes-xxi (página 403 - acceso restringido) / https://www.rae.es/banco-de-datos |
| **Contacto** | Teléfono: +34 91 420 14 78 / Formulario web: https://www.rae.es/ (sección "Contacte con nosotros") / Email: corpus@rae.es (verificar vigencia) |
| **Versión consultada** | 2023/2024 (465M+ formas según nota RAE dic 2026) |
| **Fecha ficha** | 2026-12-19 |

---

## Descripción del Corpus

| Aspecto | Detalle |
|---------|---------|
| **Tipo** | Corpus panhispánico de español contemporáneo (escrito y oral) |
| **Cobertura** | 1975 - presente |
| **Variedades** | Peninsular, Mexicano, Caribeño, Andino, Rioplatense, Chileno, Centroamericano, Ecuatorial, Estadounidense, Filipino |
| **Géneros** | Novelas, prensa, blogs, conversaciones, discursos, documentos administrativos, publicidad, etc. |
| **Tamaño** | ~300 millones de formas (última cifra pública) |
| **Interfaz** | Web (búsqueda, concordancias, descarga de inventarios) |
| **Descarga masiva** | ❌ No disponible públicamente |

---

## Licencia y Condiciones de Uso

| Campo | Estado |
|-------|--------|
| **Licencia declarada** | **Propietaria RAE/ASALE** - No es licencia abierta estándar |
| **Términos de uso web** | https://www.rae.es/condiciones-uso |
| **Permite consulta web** | ✅ SÍ (individual, no automatizada masiva) |
| **Permite descarga inventarios** | ✅ SÍ (resultados de búsqueda limitados) |
| **Permite descarga corpus completo** | ❌ **NO** - No autorizado |
| **Permite entrenamiento ML** | ❓ **Desconocido** - Requiere consulta expresa a RAE |
| **Permite redistribución** | ❌ **NO** - Corpus propiedad RAE/ASALE |
| **Permite uso comercial** | ❌ **NO** sin licencia expresa |

---

## Restricciones Críticas

1. **No hay licencia abierta**: La RAE no usa licencias CC ni similares para sus corpora
2. **Acceso controlado**: La interfaz web limita consultas (rate limiting, CAPTCHA)
3. **Datos de terceros**: Incluye textos con copyright de editoriales, autores, periódicos
4. **Uso automático prohibido**: Scraping/bots prohibidos en condiciones de uso
5. **Derivados**: Cualquier producto derivado requiere licencia expresa

---

## Viabilidad para NCL

| Uso | Viabilidad | Comentario |
|-----|------------|------------|
| **Consulta manual lexicográfica** | ✅ Alta | Para validar definiciones, polisemia, uso geográfico |
| **Descarga para entrenamiento** | ❌ Baja | Requiere negociación directa con RAE |
| **Validación de modelos** | ✅ Media | Consultas puntuales via web permitidas |
| **Benchmarking** | ⚠️ Media | Solo si RAE autoriza explícitamente |

---

## Acciones Requeridas para NCL

| Acción | Responsable | Plazo | Estado |
|--------|-------------|-------|--------|
| Contactar RAE (corpus@rae.es) para consultar posibilidad de licencia de investigación | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Evaluar alternativas: CORPES solo para validación manual, no entrenamiento | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Si RAE ofrece licencia académica, negociar términos | Ydalgo | Feb 2027 | ⬜ Pendiente |
| Documentar decisión final en esta ficha | Ydalgo | Feb 2027 | ⬜ Pendiente |

---

## Alternativas si RAE No Autoriza

| Alternativa | Ventaja | Desventaja |
|-------------|---------|------------|
| **CORPES solo validación** | Cumple legalidad | No entrena con sus datos |
| **CORMA/ESLORA/CORLEC** | Datos conversacionales reales | Cobertura geográfica menor |
| **Corpus ASALE v0.3** | 16M formas, panhispánico | Licencia por verificar |
| **Wikipedia + CC-BY** | Abierto, masivo | Menos control de calidad |

---

## Plantilla de Contacto RAE

```
Asunto: Consulta sobre licencia de uso investigador para CORPES XXI

Estimados/as:

Soy Ydalgo, investigador del proyecto NCL (Núcleo de Comprensión Lingüística),
proyecto de código abierto (licencia dual EUPL-1.2 OR AGPL-3.0-only) dedicado a 
la comprensión de lenguaje español en hardware modesto (CPU-first, sin modelos 
generativos masivos).

Nos interesa conocer si la RAE contempla algún tipo de licencia o autorización 
para uso investigador no comercial del corpus CORPES XXI en proyectos de 
comprensión de lenguaje natural (NLU): clasificación de intención, detección 
de actos de habla, extracción de entidades, resolución de referencias.

Nuestro proyecto es sin ánimo de lucro, transparentemente open source, y 
cualquier uso respetaría escrupulosamente los derechos de la RAE y terceros.

¿Existe algún marco de licencia académica/investigación? ¿A quién dirigir la 
solicitud formal?

Datos de contacto del proyecto: https://github.com/Ydalgo/ncl

Agradecemos su orientación.
```

**Datos de contacto RAE actualizados:**
- Teléfono: +34 91 420 14 78
- Formulario web: https://www.rae.es/ (sección "Contacte con nosotros")
- Dirección: Felipe IV, 4 - 28014 Madrid
```

---

## Referencias

- Web oficial: https://www.rae.es/corpes-xxi
- Condiciones de uso RAE: https://www.rae.es/condiciones-uso
- ASALE: https://asale.org/

---

*Última actualización: 19-12-2026*
*Prioridad: **Media** - CORPES es valioso para validación léxica, pero entrenamiento requiere negociación compleja*