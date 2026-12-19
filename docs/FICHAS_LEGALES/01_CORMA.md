# Ficha Legal: CORMA (Corpus Oral de Madrid)

## Identificación del Recurso

| Campo | Valor |
|-------|-------|
| **Nombre** | CORMA - Corpus Oral de Madrid |
| **Institución** | Universidad Complutense de Madrid / Grupo INFOling |
| **URL Oficial** | https://infoling.org/corpus/corma/ |
| **Contacto** | infoling@ucm.es / corma@ucm.es |
| **Versión consultada** | 1.0 (fecha acceso: 2026-12-19) |
| **Fecha ficha** | 2026-12-19 |

---

## Descripción del Corpus

| Aspecto | Detalle |
|---------|---------|
| **Tipo** | Corpus oral de conversación espontánea |
| **Ubicación geográfica** | Madrid, España |
| **Participantes** | 485 hablantes |
| **Conversaciones** | 106 |
| **Duración total** | ~57 horas |
| **Palabras totales** | ~469,860 |
| **Formato** | Transcripciones en TXT (seudonimizadas) |
| **Anotación** | Transcripción ortográfica, marcadores de turno, pausas, solapamientos |

---

## Licencia y Condiciones de Uso

| Campo | Estado |
|-------|--------|
| **Licencia declarada** | No especificada públicamente / Por revisar |
| **Permite investigación académica** | ✅ Probable (contactar) |
| **Permite entrenamiento ML** | ❓ Desconocido (requiere permiso explícito) |
| **Permite redistribución** | ❓ Desconocido |
| **Permite uso comercial** | ❌ Probablemente no sin autorización |
| **Requiere permiso escrito** | ✅ SÍ - Obligatorio |

---

## Restricciones Identificadas

1. **Datos personales**: Transcripciones seudonimizadas, pero contienen voces y datos demográficos
2. **Consentimiento informado**: Participantes firmaron consentimiento para investigación, no necesariamente para ML comercial
3. **Propiedad intelectual**: Universidad Complutense / Grupo INFOling
4. **Citación obligatoria**: Requerida en cualquier publicación

---

## Acciones Requeridas para NCL

| Acción | Responsable | Plazo | Estado |
|--------|-------------|-------|--------|
| Contactar INFOling (infoling@ucm.es) | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Solicitar permiso escrito para: entrenamiento ML (investigación + potencial comercial), redistribución de subconjuntos anonimizados | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Obtener acuerdo escrito (licencia/adenda) | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Descargar corpus autorizado | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Calcular SHA-256 y registrar en manifiesto | Ydalgo | Ene 2027 | ⬜ Pendiente |
| Almacenar en `data/raw/CORMA/` | Ydalgo | Ene 2027 | ⬜ Pendiente |

---

## Plantilla de Solicitud de Permiso

```
Asunto: Solicitud de permiso de uso del corpus CORMA para proyecto NCL (investigación NLU español)

Estimado equipo de INFOling:

Mi nombre es [Nombre], investigador del proyecto NCL (Núcleo de Comprensión Lingüística), 
un proyecto de código abierto (licencia dual EUPL-1.2 OR AGPL-3.0-only) que investiga 
comprensión de lenguaje español en hardware modesto sin modelos generativos masivos.

Solicitamos permiso para utilizar el corpus CORMA con los siguientes fines:
1. Entrenamiento de modelos de comprensión de lenguaje (no generativos) para clasificación de intención, detección de actos de habla, extracción de entidades
2. Evaluación de modelos en benchmark interno
3. Posible redistribución de subconjuntos anonimizados y agregados como parte de dataset de evaluación abierto

El proyecto NCL es sin ánimo de lucro, CPU-first, y prioriza privacidad y transparencia.
El corpus se usaría únicamente para investigación en comprensión de lenguaje natural en español.

¿Podrían indicarnos los términos y condiciones para este uso? Quedamos a su disposición 
para firmar cualquier acuerdo necesario.

Atentamente,
[Nombre] - Proyecto NCL - https://github.com/Ydalgo/ncl
```

---

## Referencias

- Web oficial: https://infoling.org/corpus/corma/
- Publicación de referencia: [Añadir tras contacto]
- Grupo INFOling: https://infoling.org/

---

*Última actualización: 19-12-2026*
*Próxima revisión: Tras respuesta de INFOling*