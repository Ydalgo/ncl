# Créditos y Agradecimientos — NCL

Este proyecto es posible gracias al trabajo de muchas personas, comunidades
y organizaciones. Aquí reconocemos sus aportaciones.

---

## Contribuyentes Humanos

| Nombre | Rol | Contacto |
|--------|-----|----------|
| Ydalgo | Fundador, Arquitecto, Desarrollador principal | [@Ydalgo](https://github.com/Ydalgo) |

*¿Quieres aparecer aquí? Haz una contribución y firma el DCO.*

---

## Colaboradores de IA (Iniciación y Documento Fundacional)

| Modelo | Proveedor | Rol en el Proyecto |
|--------|-----------|-------------------|
| **Nemotron 3 Ultra** (550B A55B) | NVIDIA | Co-autor del documento fundacional `NUCLEO_COMPRENSION_LINGUISTICA.md`, arquitectura de 6 pilares matemáticos, diseño de esquema de salida, estructura de repositorio, licenciamiento dual, CI/CD, y configuración inicial completa del repositorio |
| **ChatGPT (OpenAI)** | OpenAI | Colaborador técnico de investigación — Modelo: ChatGPT (OpenAI), GPT-6. Co-autor del documento fundacional `NUCLEO_COMPRENSION_LINGUISTICA.md`, visión del proyecto, hipótesis central, alcance y límites, ontología inicial, hoja de ruta de 8 fases, y decisiones de ingeniería |
| **Antigravity (Gemini Helium)** | Google DeepMind | Colaborador técnico de auditoría e investigación — Auditoría técnica inicial del prototipo, detección de bugs en código/métricas E001, duplicados, higiene de repositorio y propuesta de nuevas líneas de investigación (NLI unificador, ámbito de negación con UD, extractores de spans estilo GLiNER, destilación offline y A2+) |

*Estos modelos de IA participaron activamente en la concepción, diseño arquitectónico y redacción del documento fundacional. La autoría final y responsabilidad del proyecto recae en el mantenedor humano (Ydalgo).*

---

## Herramientas y Librerías Fundamentales

### Embeddings y Representación Vectorial
| Proyecto | Licencia | Uso en NCL |
|----------|----------|------------|
| [Model2Vec](https://github.com/MinishLab/model2vec) | Apache-2.0 | Embeddings estáticos destilados (potion-multilingual-128M) |
| [fastText](https://github.com/facebookresearch/fastText) | MIT | Baseline clasificación subword |
| [Sentence Transformers](https://www.sbert.net/) | Apache-2.0 | Referencia bi-encoders, loss functions |
| [SetFit](https://github.com/huggingface/setfit) | Apache-2.0 | Referencia aprendizaje contrastivo few-shot |

### Deep Learning e Inferencia
| Proyecto | Licencia | Uso en NCL |
|----------|----------|------------|
| [PyTorch](https://pytorch.org/) | BSD-3-Clause | Framework principal para encoders neuronales |
| [ONNX Runtime](https://onnxruntime.ai/) | MIT | Inferencia optimizada, cuantización INT8 |
| [Hugging Face Transformers](https://huggingface.co/transformers) | Apache-2.0 | Modelos preentrenados (DistilBERT, MiniLM, TinyBERT, ALBERT) |

### Análisis Lingüístico
| Proyecto | Licencia | Uso en NCL |
|----------|----------|------------|
| [spaCy](https://spacy.io/) | MIT | Tokenización, dependencias, reglas, patrones (opcional) |
| [Stanza](https://stanfordnlp.github.io/stanza/) | Apache-2.0 | Morfología, sintaxis, UD multilingüe (referencia) |
| [Universal Dependencies](https://universaldependencies.org/) | CC-BY-4.0 | Formato de anotación morfosintáctica de referencia |

### Machine Learning Clásico
| Proyecto | Licencia | Uso en NCL |
|----------|----------|------------|
| [scikit-learn](https://scikit-learn.org/) | BSD-3-Clause | Baselines: TF-IDF, LogReg, LinearSVM, Naive Bayes |
| [NumPy](https://numpy.org/) | BSD-3-Clause | Cálculo numérico base |
| [SciPy](https://scipy.org/) | BSD-3-Clause | Funciones científicas, optimización |

### Estadística y Calibración
| Proyecto | Licencia | Uso en NCL |
|----------|----------|------------|
| [MAPIE](https://github.com/QuantumBlackLabs/mapie) | BSD-3-Clause | Conformal Prediction |
| [netcal](https://github.com/philipperemy/netcal) | MIT | Calibración de probabilidades |

---

## Modelos de Referencia (Preentrenados)

| Modelo | Origen | Licencia | Dimensión | Idiomas |
|--------|--------|----------|-----------|---------|
| `potion-multilingual-128M` | Model2Vec (destilado de BGE-M3) | Apache-2.0 | 256 | 101 |
| `BETO` / `RoBERTa-base-bne` | BNE | Varias | 768 | Español |
| `DistilBERT-base-multilingual` | HuggingFace | Apache-2.0 | 768 | 104 |
| `MiniLM` | Microsoft | MIT | 384/768 | Multilingüe |
| `TinyBERT` | Huawei | Apache-2.0 | 312/768 | Multilingüe |

---

## Datasets y Benchmarks (Español)

| Dataset | Tarea | Tamaño | Licencia | Uso |
|---------|-------|--------|----------|-----|
| [MASSIVE](https://github.com/alexa/massive) | Intent + Slots | ~20k/es | CC-BY-4.0 | Benchmark principal |
| [MTOP](https://aclanthology.org/2021.eacl-main.257/) | Semantic Parsing | ~15k/es | Ver repo | Parsing semántico |
| [Spanish-AnCora (UD)](https://universaldependencies.org/treebanks/es_ancora/) | Sintaxis/Morfología | ~500k tok | CC-BY-4.0 | Análisis lingüístico |
| [XNLI](https://github.com/facebookresearch/XNLI) | NLI | ~7.5k/es | MIT | Entailment |
| [PAWS-X](https://github.com/google-research-datasets/paws) | Paráfrasis | ~50k/es | CC-BY-4.0 | Similitud semántica |

---

## Papers y Fundamentos Teóricos

| Paper | Año | Concepto Clave para NCL |
|-------|-----|-------------------------|
| Tishby & Zaslavsky, "Deep Learning and the Information Bottleneck Principle" | 2015 | Information Bottleneck, compresión semántica |
| Gal & Ghahramani, "Dropout as a Bayesian Approximation" | 2016 | MC Dropout para incertidumbre |
| Vovk et al., "Algorithmic Learning in a Random World" | 2005 | Conformal Prediction |
| Banarescu et al., "Abstract Meaning Representation" | 2013 | AMR para representación semántica |
| Reimers & Gurevych, "Sentence-BERT" | 2019 | Bi-encoders, contrastive learning |
| Tunstall et al., "SetFit: Efficient Few-Shot Learning" | 2022 | Contrastivo + clasificación few-shot |
| Min et al., "Model2Vec: Distilling Sentence Embeddings" | 2024 | Embeddings estáticos ultra-rápidos |

---

## Estándares y Especificaciones

| Especificación | Versión | Uso en NCL |
|----------------|---------|------------|
| [REUSE](https://reuse.software/) | 3.0 | Declaración de licencias por archivo |
| [SPDX](https://spdx.dev/) | 2.3 | Identificadores de licencia estándar |
| [DCO](https://developercertificate.org/) | 1.1 | Certificación de origen de contribuciones |
| [Conventional Commits](https://www.conventionalcommits.org/) | 1.0 | Formato de mensajes de commit |
| [Semantic Versioning](https://semver.org/) | 2.0 | Versionado del proyecto |
| [Keep a Changelog](https://keepachangelog.es/) | 1.0 | Formato de CHANGELOG |

---

## Infraestructura y Servicios

| Servicio | Uso |
|----------|-----|
| GitHub | Hosting, Issues, Discussions, Actions (CI/CD) |
| GitHub Token Manager (gtm) | Autenticación segura sin tokens expuestos |
| OpenCode | Asistente de desarrollo IA (este proyecto) |

---

## Inspiración Arquitectónica

| Proyecto | Qué se estudió |
|----------|----------------|
| [Rasa](https://github.com/RasaHQ/rasa) | DIET: encoder compartido, multitarea, CRF |
| [Snips NLU](https://github.com/snipsco/snips-nlu) | Pipeline ligero CPU-only, modular |
| [ConvLab](https://github.com/ConvLab/ConvLab) | Benchmark end-to-end, políticas, simuladores |
| [DeepPavlov](https://github.com/deepmipt/DeepPavlov) | Pipeline configurable, BERT + reglas |
| [LangGraph](https://github.com/langchain-ai/langgraph) | Estado conversacional como grafo |

---

## Agradecimientos Especiales

- **Comunidad open source española** por corpus, herramientas y conocimiento compartido
- **Comisión Europea** por EUPL-1.2, licencia diseñada para interoperabilidad
- **Free Software Foundation** por AGPL-3.0, copyleft fuerte para software en red
- **The Linux Foundation** por DCO, certificación de origen simple y efectiva
- **REUSE Initiative** por especificación de licencias trazable y automatizable

---

## Cómo Añadir Créditos

Si tu trabajo (código, datos, paper, idea) ha influido en NCL y no aparece aquí,
abre un PR editando este archivo. Se añadirá bajo la misma licencia dual del proyecto.

---

*Última actualización: 19-12-2026*