# Gobernanza de IA — NCL

## Alcance

Este documento cubre la gobernanza de los **componentes de IA/ML** dentro de NCL:
- Encoders neuronales (DistilBERT, MiniLM, TinyBERT, etc.)
- Embeddings estáticos (Model2Vec, fastText)
- Clasificadores (LogReg, SVM, MLP, contrastivo)
- Pipeline neuro-simbólico completo

**No cubre**: Modelos de terceros descargados por el usuario (GGUF, etc.), datos de entrenamiento externos.

## Principios

1. **Transparencia (Vibecoding)**: Código generado con IA, pero arquitectura, decisiones y validación son humanas. Ver `AGENTS.md`.

2. **Reproducibilidad**: Semillas, particiones, versiones, comandos registrados. Ver `CONTRIBUTING.md`.

3. **Abstención segura**: Preferir "no sé" a alucinar. Ver `src/ncl/core/schema.py` → `Decision.abstain`.

4. **Sin autonomía ejecutiva**: NCL interpreta y recomienda; otro componente autorizado decide y ejecuta. Ver `NCLOutput.decision`.

5. **Local-first, CPU-first**: Sin servicios externos obligatorios en inferencia.

## Ciclo de Vida del Modelo

### Entrenamiento
- **Datos**: Particiones sin fuga (agrupado por conversación/fuente/plantilla)
- **Config**: `pyproject.toml`, seeds, hyperparams versionados
- **Artefactos**: Pesos (`.safetensors`/`.onnx`), tokenizer, config, métricas
- **Hashes**: SHA-256 de todos los artefactos en `modelos/manifiestos/`

### Evaluación
- **Test sets**: Separados estrictamente (blind test congelado previo a uso)
- **Métricas**: Por capacidad y fenómeno (ver `pruebas.md`)
- **Adversarial**: Familias mínimas obligatorias
- **Calibración**: Brier, ECE, Conformal Prediction

### Despliegue
- **Formato**: ONNX INT8 (portable, cuantizado)
- **Runtime**: ONNX Runtime CPU, sin dependencias PyTorch en producción
- **Verificación**: `twine check`, SBOM, tests de regresión semántica

### Monitoreo
- **Drift**: Comparar distribución de embeddings/predicciones vs. training
- **Performance**: Latencia P99, memoria, throughput en hardware objetivo
- **Errores**: Logging estructurado de abstenciones y baja confianza

## Model Cards

Cada modelo liberado incluye `MODEL_CARD.md` con:

```markdown
# Model Card: ncl-encoder-vX.Y.Z

## Uso Previsto
Comprensión de español conversacional en CPU.

## Fuera de Alcance
Generación, conocimiento enciclopédico, razonamiento complejo.

## Datos de Entrenamiento
- MASSIVE (es), MTOP (es), AnCora, sintéticos curados
- Particiones: train/val/test/transfer/blind
- Hashes SHA-256 en manifiesto

## Métricas
| Capacidad | Macro-F1 | ECE | Abstención |
|-----------|----------|-----|------------|
| Intención | 0.XX     | 0.XX| XX%        |

## Limitaciones
- Dialectos: peninsular > mexicano > rioplatense
- Longitud >50 tokens: degradación
- Ironía/sarcasmo: no evaluado

## Consideraciones Éticas
Ver `equidad.md`, `seguridad.md`.

## Contacto
GitHub: Ydalgo/ncl
```

## Evaluación de Riesgos (AI RMF)

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Alucinación (falso positivo) | Media | Alto | Abstención calibrada, umbrales por coste |
| Sesgo dialectal | Alta | Medio | Métricas desagregadas, datos aumentados |
| Fuga de datos (train→test) | Baja | Crítico | Particionado estricto, hashes, blind test |
| Degradación por cuantización | Media | Medio | Evaluar INT8 vs FP32, recalibrar post-quant |
| Dependencia upstream (HF, PyTorch) | Media | Medio | Pin versions, vendor si crítico, forks internos |

## Cadena de Suministro

- **SBOM**: SPDX 2.3 generado en release (`sbom.spdx.json`)
- **Dependencias**: Fijadas por versión en `pyproject.toml`, hashes en `requirements-lock.txt` (futuro)
- **Verificación**: `pip-audit` en CI, actions pinedas por SHA
- **Firmas**: Cosign/SLSA en releases (futuro)

## Contacto

- **Arquitectura/Decisiones**: GitHub Discussions
- **Seguridad**: GitHub Security Advisories
- **Bugs/Features**: GitHub Issues
- **Mantenedor**: Ydalgo (@Ydalgo)

---

*Versión 1.0 — 19-12-2026*
*Basado en NIST AI RMF, EU AI Act (alto riesgo: no aplica, NCL es herramienta de análisis), Model Cards (Mitchell et al.)*