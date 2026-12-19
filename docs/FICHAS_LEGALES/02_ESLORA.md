# Ficha Legal: ESLORA (Universidade de Santiago de Compostela)

## Identificación del Recurso

| Campo | Valor |
|-------|-------|
| **Nombre** | ESLORA - Corpus oral gallego-español |
| **Institución** | Universidade de Santiago de Compostela (USC) / Grupo LINGUATEC |
| **URL Oficial** | https://eslora.usc.es/ |
| **Contacto** | eslora@usc.es / linguatec@usc.es |
| **Versión consultada** | 1.0 (fecha acceso: 2026-12-19) |
| **Fecha ficha** | 2026-12-19 |

---

## Descripción del Corpus

| Aspecto | Detalle |
|---------|---------|
| **Tipo** | Corpus oral bilingüe gallego-español |
| **Entrevistas semidirigidas** | 60 horas |
| **Conversaciones espontáneas** | 24 horas |
| **Total** | 84 horas |
| **Transcripciones** | Alineadas con audio |
| **Anotación morfosintáctica** | ✅ Sí |
| **Anotación pragmática** | ✅ Sí |
| **Actos de habla** | ✅ Anotados |
| **Formato** | XML/TEI + TXT + audio alineado |

---

## Licencia y Condiciones de Uso

| Campo | Estado |
|-------|--------|
| **Licencia declarada** | **CC BY-NC 4.0** (Creative Commons Atribución-NoComercial 4.0 Internacional) |
| **Texto completo** | https://creativecommons.org/licenses/by-nc/4.0/ |
| **Permite investigación académica** | ✅ SÍ |
| **Permite entrenamiento ML (investigación)** | ✅ SÍ (uso no comercial) |
| **Permite redistribución** | ✅ SÍ (con atribución, no comercial) |
| **Permite uso comercial** | ❌ **NO** - Prohibido por cláusula NC |
| **Requiere atribución** | ✅ SÍ - Obligatoria |

---

## Análisis de la Cláusula NC (No Comercial)

| Aspecto | Implicación para NCL |
|---------|---------------------|
| **Entrenamiento modelo base** | ✅ Permitido si es investigación no comercial |
| **Distribución modelo abierto** | ⚠️ Solo si distribución es no comercial |
| **Versión comercial del modelo** | ❌ **PROHIBIDO** - Requiere versión separada sin ESLORA |
| **Servicios SaaS con el modelo** | ❌ **PROHIBIDO** si modelo incluye ESLORA |
| **Benchmark público** | ✅ Permitido (resultados agregados, no datos) |

---

## Estrategia de Cumplimiento para NCL

| Escenario | Acción Requerida |
|-----------|------------------|
| **Versión investigación (open source)** | ✅ Usar ESLORA libremente, mantener atribución |
| **Versión comercial potencial** | 🔴 **Separar pipeline**: entrenar modelo base SIN ESLORA, versión investigación CON ESLORA |
| **Distribución en PyPI/GitHub** | ✅ Código abierto permitido, pero documentar cláusula NC en README |
| **Servicios cloud** | ❌ No usar modelo entrenado con ESLORA |

---

## Acciones Requeridas para NCL

| Acción | Responsable | Plazo | Estado |
|--------|-------------|-------|--------|
| Confirmar interpretación CC BY-NC 4.0 con USC | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Documentar separación de pipelines (investigación vs comercial) | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Añadir cláusula NC en README y LICENSING.md | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Descargar corpus (verificar acceso) | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Calcular SHA-256 y registrar en manifiesto | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Almacenar en `data/raw/ESLORA/` | Ydalgo | Ene 2027 | ⬜ Pendiente |

---

## Plantilla de Atribución Requerida

```
Este trabajo utiliza datos del corpus ESLORA, desarrollado por el 
Grupo LINGUATEC de la Universidade de Santiago de Compostela (USC), 
bajo licencia CC BY-NC 4.0.

Atribución: ESLORA Corpus, USC/LINGUATEC, CC BY-NC 4.0
Fuente: https://eslora.usc.es/
```

---

## Referencias

- Web oficial: https://eslora.usc.es/
- Licencia CC BY-NC 4.0: https://creativecommons.org/licenses/by-nc/4.0/
- Grupo LINGUATEC: https://linguatec.usc.es/
- Publicaciones de referencia: [Añadir tras revisión]

---

*Última actualización: 19-12-2026*
*Cláusula NC: **Crítica para estrategia de distribución dual (investigación vs comercial)***