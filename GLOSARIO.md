# Glosario — NCL

## A

**Abstención**: Decisión del sistema de no emitir una interpretación cuando la confianza no supera el umbral calibrado. Ver `Decision.abstain` en `src/ncl/core/schema.py`.

**Acto Comunicativo**: Función pragmática de una intervención (preguntar, solicitar, informar, rechazar, etc.). Taxonomía en `CommunicativeAct` enum.

**AMR (Abstract Meaning Representation)**: Grafo semántico dirigido con nodos conceptos y aristas relaciones. NCL usa versión simplificada (AMR-lite).

**Anáfora**: Referencia a entidad mencionada anteriormente ("eso", "el anterior", "hazlo").

## B

**Baseline**: Modelo de referencia simple (TF-IDF + LogReg) que toda arquitectura neuronal debe superar.

**Batería**: Conjunto de pruebas automatizadas agrupadas por objetivo (código, adversarial, rendimiento, seguridad, docs).

**BERT**: Arquitectura Transformer encoder-only. Variantes usadas: DistilBERT, MiniLM, TinyBERT, BETO.

**Brier Score**: Métrica de calibración probabilística (menor = mejor).

## C

**Calibración**: Ajuste de probabilidades predichas para que reflejen frecuencias reales. Métodos: Temperature Scaling, Platt, Isotonic, Conformal Prediction.

**Cascada Condicional**: Arquitectura neuro-simbólica donde componentes se ejecutan en orden de coste/confianza: reglas → embeddings → encoder neuronal → grafo → decisión.

**CLI**: Command Line Interface. En NCL: `ncl analyze "texto" --json`.

**Conformal Prediction**: Marco estadístico que produce conjuntos de predicción con cobertura garantizada (ej. 95%).

**Contrastive Learning**: Aprendizaje que acerca representaciones de pares positivos (misma intención) y aleja negativos (intención distinta).

**Correferencia**: Múltiples menciones que se refieren a la misma entidad en el discurso.

**CPU-first**: Prioridad de diseño: inferencia en CPU sin GPU obligatoria.

## D

**DCO (Developer Certificate of Origin)**: Certificación de origen de contribuciones (`Signed-off-by:`). v1.1 obligatorio.

**Déixis**: Referencia dependiente del contexto situacional ("aquí", "ahora", "tú").

**Distilación**: Transferencia de conocimiento de modelo grande (teacher) a pequeño (student).

## E

**ECE (Expected Calibration Error)**: Métrica de calibración: diferencia media entre confianza y accuracy por bins.

**Embedding**: Representación vectorial densa de texto. Tipos: estáticos (Model2Vec, fastText), contextuales (BERT).

**Entidad**: Objeto semántico extraído: persona, objeto, acción, servicio, ubicación, fecha, cantidad, opción, restricción.

**EUPL-1.2**: European Union Public Licence v1.2. Una de las dos licencias duales de NCL.

## F

**FastText**: Biblioteca Facebook para embeddings subword y clasificación eficiente.

**Few-shot**: Aprendizaje con pocos ejemplos por clase (5-20).

**Fuzzy Logic / Lógica Difusa**: Sistema de razonamiento con grados de verdad [0,1] en lugar de binario.

## G

**Grafo Semántico**: Estructura nodos (entidades, eventos) + aristas (roles semánticos, relaciones temporales, condicionales).

**GRU (Gated Recurrent Unit)**: Variante de RNN para modelado secuencial ligero.

## H

**Hard Negative Mining**: Selección de negativos difíciles (pares que difieren solo en negación, condición, modalidad) para aprendizaje contrastivo.

## I

**IB (Information Bottleneck)**: Principio de compresión que maximiza I(Z;Y) minimizando I(X;Z).

**Intención**: Objetivo pragmático del hablante (consultar, autorizar, detener, comparar, delegar).

**Information Bottleneck**: Ver IB.

**Isotropía**: Propiedad de espacio vectorial donde varianza es uniforme en todas direcciones (ideal para similitud coseno).

## L

**Licencia Dual Disyuntiva**: Modelo "EUPL-1.2 OR AGPL-3.0-only": receptor elige una de las dos.

**Local-first**: Inferencia sin servicios externos, sin red obligatoria.

## M

**Macro-F1**: F1 promedio por clase (sin ponderar por soporte). Métrica principal en NCL.

**MDL (Minimum Description Length)**: Principio de selección de modelo por compresión total.

**Model2Vec**: Método de destilación de sentence embeddings a embeddings estáticos ultra-rápidos.

**Multitarea**: Arquitectura con encoder compartido y múltiples cabezas especializadas.

## N

**NCL (Núcleo de Comprensión Lingüística)**: Este proyecto.

**NER (Named Entity Recognition)**: Detección y clasificación de entidades nombradas.

**NLU (Natural Language Understanding)**: Comprensión de lenguaje natural (no generación).

## O

**ONNX**: Formato abierto de intercambio de modelos. Runtime: ONNX Runtime CPU.

**OR (en SPDX)**: Disyuntiva inclusiva — receptor elige una opción.

## P

**PQC (Post-Quantum Cryptography)**: Criptografía resistente a computadoras cuánticas.

**Prototipo**: Centroide de embeddings para una clase/etiqueta (clasificación por similitud).

## Q

**Quantization / Cuantización**: Reducción de precisión numérica (FP32 → INT8) para velocidad/tamaño.

## R

**Rate-Distortion**: Teoría del trade-off compresión (rate) vs fidelidad (distortion).

**REUSE**: Especificación para declaración de licencias por archivo (v3.0).

## S

**SBOM (Software Bill of Materials)**: Inventario de componentes y licencias (SPDX 2.3 JSON).

**SemVer**: Versionado semántico MAJOR.MINOR.PATCH.

**SetFit**: Framework HuggingFace: contrastivo + clasificación few-shot.

**SPDX**: Software Package Data Exchange — estándar de identificación de licencias.

**Span**: Intervalo de caracteres [start, end] en texto original.

**SPDX-License-Identifier**: Etiqueta estándar de licencia (ej. `EUPL-1.2 OR AGPL-3.0-only`).

## T

**TF-IDF**: Term Frequency-Inverse Document Frequency. Baseline vectorial clásico.

**Temperature Scaling**: Calibración post-hoc: división de logits por temperatura T > 0.

## U

**Utterance**: Intervención individual en un diálogo (un mensaje).

## V

**VQ-VAE (Vector Quantized VAE)**: Autoencoder con código discreto (codebook) para compresión semántica.

## W

**Whitening**: Transformación lineal que decorrela y normaliza varianza (mejora isotropía).

---

*Versión 1.0 — 19-12-2026*
*Actualizar con cada nuevo término técnico introducido*