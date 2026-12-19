# Índice de Fichas Legales — NCL (Fase 0.1)

## 6 Recursos Prioritarios

| # | Recurso | Nivel | Licencia | Estado Legal | Comercial | Acción Inmediata |
|---|---------|-------|----------|--------------|-----------|------------------|
| 01 | **CORMA** | 2 | Por revisar | ❓ Pendiente contacto | ❌ No | Contactar INFOling |
| 02 | **ESLORA** | 2 | CC BY-NC 4.0 | ⚠️ NC = solo investigación | ❌ No (pipeline separado) | Documentar separación |
| 03 | **CORPES XXI** | 1 | Propietaria RAE | ❓ Pendiente contacto RAE | ❌ No | Consultar licencia investigación |
| 04 | **Spanish WordNet MCR 3.0** | 4 | **CC BY 3.0** | ✅ **VERDE** - Totalmente compatible | ✅ SÍ | Descargar e integrar |
| 05 | **AnCora UD Spanish** | 4 | **CC BY 4.0** | ✅ **VERDE** - Compatible (anotación UD) | ✅ SÍ | Descargar e integrar |
| 06 | **EvalEs** | 4 | Variable por subtarea | ⚠️ **AMARILLO** - Solo evaluación | ⚠️ Solo eval | Auditar subtareas |

---

## Resumen de Estados

| Estado | Recursos | Significado |
|--------|----------|-------------|
| 🟢 **VERDE** | Spanish WordNet, AnCora UD | Licencia permisiva (CC BY), uso comercial OK, integrar libremente |
| 🟡 **AMARILLO** | EvalEs | Variable por subtarea, solo para evaluación, auditar cada dataset |
| 🔴 **ROJO/PENDIENTE** | CORMA, ESLORA, CORPES XXI | Requieren permiso expreso / tienen cláusula NC / propietarios |

---

## Acciones Prioritarias (Ene 2027)

### Inmediatas (Semana 1-2)
1. **Contactar CORMA** (infoling@ucm.es) - Solicitar permiso escrito investigación + ML
2. **Confirmar ESLORA CC BY-NC** - Documentar separación pipeline investigación/comercial
3. **Contactar RAE** (corpus@rae.es) - Consultar licencia investigación CORPES XXI
4. **Descargar recursos VERDE** - Spanish WordNet, AnCora UD (libres)

### Semana 2-3
5. **Auditar EvalEs** - Verificar licencia de cada subtarea prioritaria (STS, XNLI, PAWS-X)
6. **Descargar y hashear** recursos VERDE + autorizados
7. **Registrar manifiestos** en `data/manifests/` con SHA-256

### Semana 3-4
8. **Resolver pendientes ROJO** - Obtener permisos escritos o descartar
9. **Actualizar fichas** con respuestas oficiales
10. **Expandir dataset semántico** usando recursos autorizados

---

## Matriz de Decisión por Recurso

| Recurso | ¿Descargar ya? | ¿Entrenar modelo base? | ¿Versión comercial? | ¿Redistribuir? |
|---------|----------------|------------------------|---------------------|----------------|
| Spanish WordNet | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Sí |
| AnCora UD | ✅ Sí | ✅ Sí* | ✅ Sí* | ✅ Sí* |
| ESLORA | ✅ Sí | ✅ Solo investigación | ❌ No | ✅ Solo investigación |
| EvalEs (subtareas) | Solo eval | ❌ No entrenar | N/A | ❌ No redistribuir datos |
| CORMA | ⏳ Permiso | ⏳ Permiso | ⏳ Permiso | ⏳ Permiso |
| CORPES XXI | ⏳ Permiso | ⏳ Permiso | ⏳ Permiso | ⏳ Permiso |

*AnCora: Textos base pueden tener copyright terceros; uso transformativo ML aceptable, no redistribuir textos raw.

---

## Próximos Pasos (Esta Semana)

1. **Enviar 3 emails de contacto** (CORMA, RAE, confirmar ESLORA)
2. **Descargar Spanish WordNet + AnCora UD** → `data/raw/`
3. **Calcular SHA-256** y crear manifiestos en `data/manifests/`
4. **Crear script de verificación** automática de licencias en CI

---

## Estructura de Archivos

```
docs/FICHAS_LEGALES/
├── README.md                    # Este archivo
├── 01_CORMA.md                  # Corpus Oral Madrid
├── 02_ESLORA.md                 # ESLORA (CC BY-NC 4.0)
├── 03_CORPES_XXI.md             # CORPES XXI (RAE)
├── 04_Spanish_WordNet.md        # Spanish WordNet MCR 3.0 (CC BY 3.0)
├── 05_AnCora_UD.md              # AnCora UD Spanish (CC BY 4.0)
└── 06_EvalEs.md                 # EvalEs Benchmark (variable)
```

---

## Próxima Revisión

**Fecha**: Tras respuestas de contactos (estimado 2-3 semanas)
**Responsable**: Ydalgo
**Criterio**: Actualizar fichas con respuestas oficiales, tomar decisiones de inclusión/exclusión

---

*Versión 1.0 - 19-12-2026*
*Responsable: Ydalgo*