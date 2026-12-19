# Índice de Fichas Legales — NCL (Fase 0.1 actualizada)

> **Actualizado**: 2026-12-19 · 12 fichas · Estado de descargas y manifiestos SHA-256 en `data/manifests/INDEX.json`.

## Recursos con ficha legal

| # | Recurso | Nivel | Licencia | Estado legal | Comercial | Acción / estado |
|---|---------|-------|----------|--------------|-----------|-----------------|
| 01 | **CORMA** | 2 | Other (Open) Zenodo | ⚠️ Precaución | ❌ No sin permiso | Contactar autores vía Zenodo |
| 02 | **ESLORA** | 2 | CC BY-NC 4.0 | ⚠️ Solo investigación | ❌ No (pipeline separado) | Documentar separación de pipelines |
| 03 | **CORPES XXI** | 1 | Propietaria RAE | 🔴 Requiere permiso | ❌ No | Contactar RAE (formulario web / teléfono) |
| 04 | **Spanish WordNet MCR 3.0** | 4 | **CC BY 3.0** | ✅ **VERDE** | ✅ Sí | Descargado (espejo NLTK); manifiesto |
| 05 | **AnCora UD Spanish** | 4 | **CC BY 4.0** | ✅ **VERDE** | ✅ Sí | Descargado; manifiesto |
| 06 | **EvalEs** | 4 | Variable por subtarea | 🟡 **Solo evaluación** | N/A | Auditar cada subtarea antes de usar |
| 07 | **Spanish GSD (UD)** | 4 | **CC BY-SA 4.0** | ✅ **VERDE** (verificar SA 4.0) | ✅ Sí (ShareAlike) | Descargado; manifiesto |
| 08 | **Wikipedia ES dump** | 4 | **CC BY-SA 4.0** (+GFDL) | ✅ **VERDE** (verificar SA 4.0) | ✅ Sí (ShareAlike) | ✅ Muestra lote 1 descargada; manifiesto |
| 09 | **Tatoeba ES** | 4 | **CC BY 2.0 FR** | ✅ **VERDE** (audio excluido) | ✅ Sí | Descargado; manifiesto |
| 10 | **TDX Thesis Spanish Corpus** | 4 | **CC BY 4.0** | ✅ **VERDE** | ✅ Sí | Descargado; manifiesto |
| 11 | **Spanish NLP Corpus** | 4 | **CC BY 4.0** | ✅ **VERDE** (atribuir Wikipedia) | ✅ Sí | Descargado; manifiesto |
| 12 | **Spanish PUD (UD)** | 4 | **CC BY-SA 3.0** | ✅ **VERDE** (SA 3.0 compatible EUPL) | ✅ Sí | Descargado; manifiesto |

---

## Resumen de estados

| Estado | Recursos | Significado |
|--------|----------|-------------|
| ✅ **VERDE** | WordNet MCR 3.0, AnCora, GSD, PUD, Wikipedia ES, Tatoeba, TDX, Spanish NLP Corpus | Licencias permisivas/abiertas (CC BY / CC BY-SA); uso en entrenamiento y comercial con atribución |
| 🟡 **AMARILLO** | EvalEs | Variable por subtarea; solo evaluación; auditar cada dataset |
| ⚠️ **PRECAUCIÓN / SOLO INVESTIGACIÓN** | CORMA, ESLORA | Requieren permiso expreso o tienen cláusula NC; pipeline separado |
| 🔴 **ROJO / PENDIENTE** | CORPES XXI | Propietario RAE; requiere licencia negociada |

---

## Decisiones de licencia clave (v2.1)

- **Dataset privado de investigación**: se aceptan licencias NC/ND solo si no se redistribuyen los corpus originales y se mantiene un **pipeline de investigación separado** del comercial.
- **Prioridad**: CC0 > CC BY > CC BY-SA > CC BY-NC > otras.
- **ShareAlike**: CC BY-SA 3.0 es compatible con EUPL-1.2 (apéndice); **CC BY-SA 4.0 requiere verificación** antes de combinar derivados.
- **Excluidos de NCL v1.0**: CORMA (redistribución pública requiere permiso), ESLORA (comercial), CEDEL2 (CC BY-NC-ND 3.0 ES), esCorpius (CC BY-NC-ND 4.0), CORPES XXI, audio de Tatoeba.
- **Contacto**: exclusivamente vía GitHub / formularios web oficiales / teléfonos públicos; no usar direcciones de correo inventadas.

---

## Matriz de decisión por recurso

| Recurso | ¿Descargar ya? | ¿Entrenar modelo base? | ¿Versión comercial? | ¿Redistribuir textos raw? |
|---------|----------------|------------------------|---------------------|---------------------------|
| Spanish WordNet MCR 3.0 | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Con atribución (verificar espejo) |
| AnCora UD | ✅ Sí | ✅ Sí* | ✅ Sí* | ❌ No (textos base de terceros) |
| Spanish GSD | ✅ Sí | ✅ Sí | ✅ Sí (ShareAlike) | ⚠️ Con CC BY-SA 4.0 |
| Spanish PUD | ✅ Sí | ✅ Sí | ✅ Sí (ShareAlike) | ⚠️ Con CC BY-SA 3.0 |
| Wikipedia ES | ✅ Sí (muestra lote 1) | ✅ Sí | ✅ Sí (ShareAlike) | ⚠️ Con CC BY-SA 4.0 + historial |
| Tatoeba ES (frases) | ✅ Sí | ✅ Sí | ✅ Sí | ✅ Con atribución (audio NO) |
| TDX Thesis Corpus | ✅ Sí | ✅ Sí | ✅ Sí | ❌ No (tesis de terceros) |
| Spanish NLP Corpus | ✅ Sí | ✅ Sí | ✅ Sí | ⚠️ Atribuir también a Wikipedia |
| EvalEs (subtareas) | Solo eval | ❌ No entrenar | N/A | ❌ No redistribuir |
| ESLORA | ✅ Solo investigación | ⚠️ Solo investigación | ❌ No | ❌ Solo investigación |
| CORMA | ⚠️ Con permiso | ⚠️ Con permiso | ⚠️ Con permiso | ❌ Con permiso |
| CORPES XXI | ❌ Con permiso | ❌ Con permiso | ❌ Con permiso | ❌ Con permiso |

\* AnCora: los textos base pueden tener copyright de terceros; uso transformativo ML aceptable, no redistribuir textos raw.

---

## Archivos de esta carpeta

```text
docs/FICHAS_LEGALES/
├── README.md                    # Este índice
├── 01_CORMA.md                  # Corpus Oral Madrid (precaución)
├── 02_ESLORA.md                 # ESLORA (CC BY-NC 4.0)
├── 03_CORPES_XXI.md             # CORPES XXI (RAE, propietario)
├── 04_Spanish_WordNet.md        # Spanish WordNet MCR 3.0 (CC BY 3.0)
├── 05_AnCora_UD.md              # AnCora UD Spanish (CC BY 4.0)
├── 06_EvalEs.md                 # EvalEs Benchmark (variable, solo eval)
├── 07_Spanish_GSD.md            # Spanish GSD UD (CC BY-SA 4.0)
├── 08_Wikipedia_ES.md           # Wikipedia ES dump (CC BY-SA 4.0)
├── 09_Tatoeba.md                # Tatoeba ES (CC BY 2.0 FR; audio excluido)
├── 10_TDX.md                    # TDX Thesis Spanish Corpus (CC BY 4.0)
├── 11_Spanish_NLP_Corpus.md     # Spanish NLP Corpus (CC BY 4.0)
└── 12_Spanish_PUD.md            # Spanish PUD UD (CC BY-SA 3.0)
```

---

## Próximos pasos legales

1. Contactar CORMA (autores vía Zenodo) y RAE (formulario web / teléfono público) para permisos.
2. Confirmar con UPC la vigencia de CC BY 3.0 para el paquete MCR 3.0 transformado antes de redistribuirlo.
3. ✅ Wikipedia ES: muestra parcial lote 1 descargada, hasheada y registrada en `data/manifests/wikipedia_es.manifest.json` (dump completo no descargado).
4. Auditar subtareas de EvalEs (licencia individual) antes de usar en evaluación.
5. Mantener actualizado `data/manifests/INDEX.json` y `dataset/SOURCES.md` con cada alta.

---

*Versión 2.0 — 19-12-2026*
*Responsable: Ydalgo*
