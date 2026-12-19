# Núcleo de Comprensión Lingüística (NCL)

**Documento fundacional — Dirección de investigación y desarrollo**  
**Versión:** 0.1  
**Fecha:** 19-12-2026  
**Estado:** Propuesta inicial; las decisiones técnicas deben validarse experimentalmente.  
**Independencia:** Proyecto autónomo. No forma parte de GuarIdA ni depende de su código, estructura, modelos, datos o calendario.

---

## 1. Visión del proyecto

Construir un núcleo ligero, local y eficiente especializado en **comprender el lenguaje humano en conversaciones**. Su función principal no será generar texto ni acumular conocimientos enciclopédicos, sino interpretar qué comunica una persona, qué pretende conseguir, cómo se relaciona su mensaje con el diálogo anterior y qué tipo de respuesta o actuación sería adecuada.

La hipótesis central es que muchas tareas previas a la respuesta de un agente pueden resolverse mediante una combinación de:

- análisis lingüístico y estructural;
- representaciones semánticas compactas;
- aprendizaje contrastivo y clasificación multitarea;
- memoria y estado conversacional explícitos;
- lógica, probabilidad y reglas verificables;
- modelos pequeños y especializados, seleccionados según la tarea.

El proyecto debe investigar si este enfoque puede ofrecer una comprensión conversacional útil con un coste muy inferior al de un modelo generativo generalista.

**No se presupone que una arquitectura pequeña vaya a igualar a un LLM.** Se pretende medir qué capacidades se pueden conseguir, con qué límites y con qué recursos, evitando presentar como comprensión general lo que solo sea clasificación de etiquetas conocidas.

### 1.1. Principio rector

> Aprender y representar significados, intenciones, relaciones y cambios de estado conversacional; no entrenar un modelo para que simplemente prediga la siguiente palabra.

Esto no descarta los Transformers ni otras arquitecturas neuronales. Significa que la generación autoregresiva no será el punto de partida ni el objetivo obligatorio.

### 1.2. Resultado que se busca

Dada una intervención y, cuando exista, el historial de conversación, el NCL debe producir una representación estructurada que permita responder a preguntas como:

1. ¿Qué ha dicho literalmente la persona?
2. ¿Qué acto comunicativo está realizando: preguntar, pedir, rechazar, aceptar, corregir, informar, proponer, etc.?
3. ¿Qué intención o intenciones expresa?
4. ¿Qué entidades, cantidades, condiciones, fechas y referencias aparecen?
5. ¿Hay negación, duda, obligación, posibilidad, preferencia o aceptación condicionada?
6. ¿Qué información depende de turnos anteriores?
7. ¿Qué parte se entiende con suficiente confianza y qué parte es ambigua?
8. ¿Debe responderse, pedir una aclaración, delegarse una tarea o abstenerse?

El NCL no tiene que resolver necesariamente la pregunta del usuario. Debe identificarla y describirla correctamente para que otro componente pueda hacerlo.

---

## 2. Alcance y límites

### 2.1. Dentro del alcance

- Comprensión de español conversacional como primera lengua objetivo.
- Diseño que permita incorporar otros idiomas posteriormente sin asumir que una traducción conserva todos los matices.
- Comprensión de mensajes aislados y conversaciones de varios turnos.
- Detección de actos de habla e intenciones, incluyendo intenciones múltiples.
- Extracción de entidades, valores, condiciones, restricciones y relaciones.
- Interpretación de negación, modalidad, temporalidad, comparación, concesión y corrección.
- Resolución de referencias como «eso», «el anterior», «hazlo», «la segunda opción» o «como te dije».
- Seguimiento de estado conversacional y memoria de trabajo acotada.
- Estimación de incertidumbre, calibración y abstención.
- Representaciones semánticas compactas, explicables y serializables.
- Inferencia local, con prioridad para CPU y hardware modesto.

### 2.2. Fuera del alcance inicial

- Generación de respuestas abiertas de calidad humana.
- Conocimiento enciclopédico general.
- Resolución autónoma de problemas matemáticos, científicos o de programación.
- Ejecución de herramientas o acciones reales.
- Sustitución de modelos especialistas.
- Detección psicológica de estados internos de una persona. El sistema podrá identificar señales lingüísticas explícitas (por ejemplo, duda o desacuerdo), pero no inferir diagnósticos ni características personales sensibles.
- Afirmar que comprende ironía, sarcasmo, humor o implicaturas complejas sin evaluaciones específicas.

La generación de lenguaje natural podrá añadirse como módulo futuro, pero no deberá confundirse con el núcleo de comprensión.

### 2.3. Diferencia entre similitud y comprensión

Dos frases pueden tener una similitud léxica o vectorial elevada y, aun así, expresar intenciones opuestas:

- «Quiero que lo hagas».
- «No quiero que lo hagas».

También pueden ser muy distintas en palabras y equivalentes en intención:

- «Prefiero dejarlo aquí».
- «No sigamos con esto».

Por tanto, el NCL no se evaluará únicamente con similitud coseno, recuperación de frases próximas o accuracy de una clasificación simple. Debe conservar la polaridad, la modalidad, las condiciones y el contexto.

---

## 3. Modelo conceptual de comprensión

Se propone separar el significado de una intervención en capas. No todas las capas tienen que ser predichas por una única red neuronal.

### 3.1. Capas de análisis

| Capa | Pregunta que responde | Ejemplos de información |
|---|---|---|
| Forma lingüística | ¿Cómo está construida la expresión? | tokens, lemas, morfología, sintaxis, puntuación |
| Contenido semántico | ¿Qué hechos, objetos o relaciones menciona? | entidades, acciones, cantidades, relaciones |
| Acto comunicativo | ¿Qué está haciendo al hablar? | pregunta, petición, rechazo, confirmación, corrección |
| Intención | ¿Qué pretende conseguir? | consultar, autorizar, detener, comparar, delegar |
| Pragmática | ¿Cómo modifica el contexto la interpretación? | cortesía, concesión, implicatura, ironía marcada como incierta |
| Estado epistémico | ¿Qué grado de certeza expresa? | certeza, duda, posibilidad, desconocimiento |
| Estado conversacional | ¿Qué cambia respecto a lo anterior? | tema activo, compromiso, preferencia, tarea pendiente |
| Decisión conversacional | ¿Qué conviene hacer a continuación? | responder, preguntar, confirmar, derivar, abstenerse |

### 3.2. Representación de salida

La representación debe ser versionada, independiente de una arquitectura concreta y capaz de conservar la evidencia textual. Es preferible una estructura con varios campos y etiquetas múltiples frente a una sola etiqueta de intención.

Ejemplo ilustrativo —no constituye todavía un esquema cerrado—:

```json
{
  "schema_version": "0.1",
  "language": "es",
  "utterance": {
    "text": "No me termina de convencer, aunque si tú crees que es lo mejor, adelante.",
    "acts": ["express_reservation", "conditional_acceptance"],
    "intent_candidates": [
      {"label": "aceptar_condicionalmente", "confidence": 0.86},
      {"label": "delegar_decision", "confidence": 0.74}
    ],
    "polarity": "mixed",
    "modality": ["conditional"],
    "stance": ["reserva", "aceptacion_condicionada"],
    "conditions": ["confianza_en_el_criterio_del_interlocutor"],
    "entities": [],
    "references": ["propuesta_anterior"],
    "evidence": [
      {"text": "No me termina de convencer", "role": "reserva"},
      {"text": "si tú crees que es lo mejor", "role": "condicion"},
      {"text": "adelante", "role": "aceptacion"}
    ]
  },
  "dialogue_update": {
    "pending_question": null,
    "commitments_added": ["autoriza_continuar_sujeto_a_condicion"],
    "preferences_added": ["mantiene_reserva"],
    "references_resolved": ["propuesta_anterior"]
  },
  "decision": {
    "recommended_next_step": "confirmar_o_continuar_con_cautela",
    "needs_clarification": false,
    "abstain": false
  }
}
```

Reglas para el esquema:

- Conservar siempre el texto original y los fragmentos que justifican las inferencias.
- Separar observaciones, predicciones e inferencias contextuales.
- Permitir varias interpretaciones candidatas.
- No convertir una confianza numérica en certeza absoluta.
- Diferenciar «no detectado» de «no existe» y de «no se puede determinar».
- Registrar la versión del modelo, del esquema y de los recursos lingüísticos.
- No ejecutar acciones desde esta salida; solo recomendar una siguiente actuación.

### 3.3. Ontología inicial

Empezar con un inventario pequeño y extensible, no con cientos de categorías difíciles de mantener.

**Actos comunicativos:** informar, preguntar, solicitar, ordenar, sugerir, proponer, aceptar, rechazar, confirmar, negar, corregir, aclarar, agradecer, disculparse, expresar reserva, delegar y cerrar.

**Dimensiones transversales:** polaridad, modalidad, temporalidad, condición, grado de certeza, preferencia, compromiso, urgencia explícita, comparación y referencia contextual.

**Objetos semánticos:** persona/agente, objeto, acción, servicio, ubicación, fecha/hora, cantidad, opción, restricción y resultado.

La ontología debe admitir etiquetas múltiples y relaciones entre ellas. Una frase puede ser simultáneamente una corrección, una negativa parcial y una petición de alternativa.

---

## 4. Arquitecturas que deben explorarse

No se debe escoger una arquitectura por popularidad. Se establecerá una batería de modelos con presupuestos comparables y se medirá qué aporta cada uno.

### A0. Referencias no neuronales y modelos lineales

**Objetivo:** construir una línea base barata, reproducible y difícil de superar injustificadamente.

Explorar:

- normalización conservadora;
- n-gramas de caracteres y palabras;
- TF-IDF;
- regresión logística;
- Linear SVM;
- Naive Bayes / NB-SVM;
- reglas lingüísticas acotadas;
- coincidencia de patrones sobre tokens y dependencias.

Ventajas: consumo bajo, entrenamiento rápido, trazabilidad y facilidad para detectar fugas. Limitación: generalización semántica y contextual limitada.

### A1. fastText y representación subword

**Objetivo:** comprobar hasta dónde llega una clasificación supervisada muy ligera basada en palabras y subpalabras.

Explorar n-gramas de caracteres, vectores de palabras y clasificación jerárquica. fastText es una referencia útil para rapidez y eficiencia, pero su repositorio oficial figura archivado desde marzo de 2024; debe tratarse como baseline y referencia, no como dependencia estratégica obligatoria.

### A2. Embeddings estáticos y clasificadores pequeños

**Objetivo:** obtener representación semántica con inferencia barata y añadir cabezas específicas.

Candidatos:

- Model2Vec, especialmente `potion-multilingual-128M` como referencia multilingüe;
- embeddings estáticos derivados de modelos mayores;
- proyecciones lineales o MLP pequeñas;
- clasificación por prototipos;
- k-NN sobre ejemplos representativos;
- combinación de representación densa y rasgos lingüísticos dispersos.

Model2Vec publica una variante multilingüe de 128M, 256 dimensiones y 101 idiomas, destilada de BGE-M3. Es una referencia especialmente pertinente para evaluar embeddings estáticos en hardware limitado. No se debe asumir que su tamaño de parámetros equivale a su huella RAM: ambas medidas se deben registrar.

### A3. Aprendizaje contrastivo / redes siamesas

**Prioridad experimental alta.**

Entrenar un encoder compacto para que:

- acerque frases que expresan el mismo acto o intención;
- separe frases con intención incompatible;
- distinga pares difíciles, como afirmación/negación o permiso/prohibición;
- aprenda similitud condicionada por el contexto;
- generalice a paráfrasis no vistas.

Explorar:

- Siamese Networks;
- bi-encoders;
- contrastive loss;
- supervised contrastive loss;
- triplet loss y variantes hard/semi-hard;
- InfoNCE / in-batch negatives;
- aprendizaje métrico por prototipos.

SetFit es una referencia práctica: ajusta Sentence Transformers mediante aprendizaje contrastivo y una cabeza de clasificación, sin requerir prompts. Sirve para medir rendimiento con pocos ejemplos por clase. No debe convertirse automáticamente en la arquitectura final.

**Riesgo clave:** el espacio semántico puede acercar frases relacionadas aunque su intención sea opuesta. Se necesitan negativos duros que difieran en negación, condición, modalidad, sujeto, tiempo o compromiso.

### A4. Encoder compacto multitarea

**Prioridad experimental alta.**

Un único encoder pequeño, compartido por varias tareas, con cabezas especializadas:

- clasificación multietiqueta de actos;
- clasificación jerárquica de intención;
- etiquetado de entidades y fragmentos;
- polaridad y modalidad;
- detección de condiciones;
- clasificación de relación entre frases;
- detección de contradicción o corrección.

DIET de Rasa es una referencia arquitectónica relevante porque comparte un Transformer para clasificación de intención y extracción de entidades, combina representación semántica y utiliza una capa CRF para etiquetas de secuencia. Se estudiará el diseño, no se asumirá que copiarlo resuelve conversación abierta.

Explorar encoders compactos entrenados desde cero y estudiantes destilados. Las familias TinyBERT, DistilBERT, MiniLM y ALBERT pueden servir como puntos de comparación, siempre que se verifiquen idioma, licencia, arquitectura real, tamaño y coste en CPU.

### A5. Modelos recurrentes para contexto conversacional

**Prioridad experimental alta para diálogo de varios turnos.**

Explorar:

- GRU;
- BiGRU cuando el contexto completo esté disponible;
- LSTM como referencia;
- atención ligera sobre los últimos turnos;
- memoria externa explícita;
- modelos jerárquicos: codificador de turno + actualizador de diálogo.

No se debe introducir todo el historial dentro del encoder en cada inferencia sin medir el coste. Una alternativa es actualizar un estado compacto por turno y conservar referencias a la evidencia original.

Comparar el estado neuronal con un estado conversacional simbólico basado en variables tipadas. La memoria no debe convertirse en una caja negra imposible de inspeccionar.

### A6. Parser lingüístico y análisis morfosintáctico

Usar herramientas existentes como componentes auxiliares, no como requisito para cada mensaje:

- spaCy: tokenización, reglas sobre tokens, reconocimiento de patrones y relaciones de dependencia;
- Stanza: lematización, categoría gramatical, rasgos morfológicos, análisis de dependencias y entidades en múltiples idiomas;
- Universal Dependencies: formato de referencia para anotación morfológica y sintáctica;
- corpus Spanish-AnCora como recurso lingüístico español, teniendo presente que su género es principalmente periodístico y no conversacional.

Medir el coste real de cargar cada modelo lingüístico. El parser completo puede ejecutarse solo cuando una tarea lo necesite.

### A7. Representación semántica estructurada y grafos

Investigar la conversión de una intervención en una estructura de entidades, eventos, roles y relaciones.

Ejemplo:

`[persona] --autoriza_condicionalmente--> [acción] --si--> [condición]`

Explorar:

- grafos dirigidos etiquetados;
- representación sujeto–relación–objeto;
- marcos semánticos y roles temáticos;
- resolución de correferencias;
- grafos de diálogo;
- reglas sobre negación, condición, tiempo y compromiso.

Esta capa puede combinar resultados neuronales con comprobaciones deterministas. No se pretende construir una ontología universal al principio.

### A8. Cuello de botella semántico y compresión

**Línea de investigación exploratoria; no priorizar antes de tener buenos baselines.**

Investigar si una frase y su contexto pueden comprimirse en un vector o código discreto pequeño que conserve la información necesaria para las tareas objetivo.

Explorar:

- autoencoders y denoising autoencoders;
- information bottleneck;
- variational autoencoders;
- vector quantization / VQ-VAE;
- distillation hacia representaciones más pequeñas;
- rate-distortion y minimum description length.

La reconstrucción literal no es el objetivo. La compresión debe evaluarse por conservación de intención, polaridad, condiciones, entidades, referencias y estado conversacional.

### A9. Arquitectura híbrida neuro-simbólica

**Candidata de integración, no punto de partida obligatorio.**

Combinar:

1. reglas y analizadores exactos para fenómenos verificables;
2. modelos pequeños para interpretación semántica;
3. contexto explícito para referencias y estado;
4. lógica para restricciones y contradicciones;
5. estimación probabilística para incertidumbre;
6. abstención cuando la evidencia no baste.

La cascada debe ser condicional: no cargar ni ejecutar un componente caro si los anteriores resuelven la petición con confianza calibrada. Evitar la concatenación indiscriminada de señales heterogéneas.

### Orden recomendado de investigación

1. A0: baselines lineales y reglas.
2. A2: embeddings estáticos + cabezas pequeñas.
3. A3: aprendizaje contrastivo con negativos difíciles.
4. A4: encoder multitarea compacto.
5. A5: estado conversacional con GRU y memoria explícita.
6. A6 y A7: analizadores y representación estructurada como apoyo.
7. A8: compresión semántica cuando exista una referencia funcional estable.
8. A9: integración selectiva de las mejores piezas.

---

## 5. Matemáticas y fundamentos que se deben estudiar

### 5.1. Álgebra lineal y geometría de espacios vectoriales

- vectores, matrices y proyecciones;
- productos escalares y similitud coseno;
- normalización y espacios métricos;
- reducción dimensional: PCA y métodos relacionados;
- matrices dispersas y representación TF-IDF;
- estabilidad y anisotropía de embeddings.

**Aplicación:** representar frases, medir relaciones semánticas y estudiar si los significados forman regiones útiles sin destruir distinciones importantes.

### 5.2. Teoría de la información

- entropía de Shannon;
- entropía condicional;
- información mutua;
- divergencia KL;
- principio de mínima descripción;
- information bottleneck;
- teoría de tasa-distorsión.

**Aplicación:** cuantificar incertidumbre, estudiar qué información de una frase es relevante para una tarea y medir cuánto se puede comprimir sin perder significado funcional.

### 5.3. Probabilidad, estadística y decisión

- probabilidad condicional y Bayes;
- regresión logística y modelos probabilísticos;
- calibración de probabilidades;
- Brier score, ECE y diagramas de fiabilidad;
- umbrales sensibles al coste de error;
- predicción selectiva y abstención;
- conformal prediction como línea experimental;
- intervalos de confianza mediante bootstrap.

**Aplicación:** evitar que el modelo convierta una interpretación dudosa en una afirmación tajante. La probabilidad debe estar calibrada sobre datos no usados para entrenar.

### 5.4. Aprendizaje métrico y optimización

- contrastive loss;
- supervised contrastive loss;
- triplet loss;
- InfoNCE / Multiple Negatives Ranking Loss;
- CosineSimilarityLoss, CoSENT y funciones relacionadas;
- hard negative mining;
- regularización L1/L2, dropout y weight decay;
- distillation y aprendizaje multitarea;
- cuantización y evaluación del error introducido.

**Aplicación:** aprender equivalencias y diferencias semánticas con pocos ejemplos y mantener el modelo compacto.

### 5.5. Modelos de secuencia y estado

- cadenas de Markov;
- modelos ocultos de Markov como baseline;
- GRU y LSTM;
- atención sobre secuencias;
- filtros bayesianos;
- modelos jerárquicos por turno.

**Aplicación:** interpretar una frase a la luz de mensajes anteriores y mantener el estado de diálogo sin reanalizar todo el historial.

### 5.6. Teoría de grafos

- grafos dirigidos y etiquetados;
- caminos y conectividad;
- grafos de conocimiento;
- resolución de referencias;
- propagación limitada de relaciones;
- detección de ciclos y contradicciones.

**Aplicación:** representar quién hace qué, a qué objeto, bajo qué condición y cómo se relaciona con turnos anteriores.

### 5.7. Lógica y razonamiento formal

- lógica proposicional y de predicados;
- operadores de negación;
- lógica modal: posibilidad, obligación y permiso;
- lógica temporal;
- condicionales y excepciones;
- reglas no monótonas o derrotables;
- consistencia y satisfacibilidad.

**Aplicación:** diferenciar «puedes hacerlo», «debes hacerlo», «no puedes hacerlo» y «puedes hacerlo si…». Es un área crítica para preservar el significado operativo.

### 5.8. Lingüística y pragmática

La matemática no sustituye al conocimiento lingüístico. Se deben estudiar:

- morfología y sintaxis del español;
- semántica composicional;
- actos de habla;
- presuposición e implicatura;
- deixis y correferencia;
- estructura informativa y relaciones discursivas;
- cortesía, atenuación, concesión y desacuerdo;
- variación dialectal, coloquialismos y errores de escritura.

Referencias conceptuales: teoría de actos de habla, principio cooperativo y máximas conversacionales, semántica de marcos y gramática de dependencias.

---

## 6. Proyectos y trabajos en los que fijarse

Estas referencias sirven para estudiar ideas, implementaciones, datasets y metodologías. No se recomienda incorporar todas como dependencias.

| Proyecto / recurso | Qué estudiar | Qué no asumir |
|---|---|---|
| [Model2Vec](https://github.com/MinishLab/model2vec) | Embeddings estáticos, destilación, velocidad y huella | Que la similitud vectorial sea comprensión pragmática |
| [SetFit](https://github.com/huggingface/setfit) | Aprendizaje contrastivo, pocos ejemplos, cabezas de clasificación | Que el rendimiento few-shot se traslade automáticamente a diálogos largos |
| [Sentence Transformers](https://www.sbert.net/) | Encoders, formatos de pares/tripletes y funciones de pérdida | Que todas las funciones de pérdida sirvan para todos los objetivos |
| [fastText](https://github.com/facebookresearch/fastText) | N-gramas subword y clasificación eficiente | El repositorio está archivado; no adoptarlo como núcleo mantenido |
| [Rasa DIET](https://github.com/RasaHQ/rasa) | Encoder compartido, clasificación de intención y extracción de entidades | Rasa Open Source figura en mantenimiento; estudiar la arquitectura, no asumir desarrollo activo |
| [spaCy](https://spacy.io/) | Reglas lingüísticas, patrones sobre tokens y dependencias | No cargar modelos grandes si una regla simple resuelve la tarea |
| [Stanza](https://stanfordnlp.github.io/stanza/) | Análisis morfológico y sintáctico multilingüe | Medir coste de los modelos neuronales por idioma |
| [Universal Dependencies](https://universaldependencies.org/) | Anotación común de morfología y sintaxis | Las anotaciones periodísticas no representan por sí solas el habla conversacional |
| [MTEB](https://github.com/embeddings-benchmark/mteb) | Diseño de benchmarks de embeddings y diversidad de tareas | No usarlo como única evaluación de comprensión conversacional |
| [ONNX Runtime](https://onnxruntime.ai/) | Inferencia portable y cuantización | La cuantización puede variar la calidad; reevaluar siempre |
| [Candle](https://github.com/huggingface/candle) | Inferencia y operaciones de ML desde Rust | No migrar el entrenamiento a Rust antes de tener una arquitectura estable |
| [Burn](https://burn.dev/) | Entrenamiento e inferencia en Rust y diferentes backends | Evaluar madurez, operadores necesarios y coste de implementación antes de adoptarlo |

### 6.1. Datasets públicos y benchmarks

Los datasets se deben estudiar por tarea, idioma, tipo de conversación, calidad de anotación y licencia. No deben mezclarse sin una taxonomía común.

| Dataset | Uso potencial | Limitaciones / precauciones |
|---|---|---|
| [MASSIVE](https://github.com/alexa/massive) | Intenciones y slots; muchas lenguas, incluido español; buen primer benchmark multilingüe | Predomina la interacción puntual con asistente; no representa conversación libre completa |
| [MASSIVE — artículo](https://aclanthology.org/2023.acl-long.235/) | Comprender diseño, anotación y particiones | Revisar versión del dataset: el repositorio documenta una actualización con catalán |
| [MTOP](https://aclanthology.org/2021.eacl-main.257/) | Parsing semántico orientado a tareas, intents y slots multilingües | Es principalmente lenguaje de tareas; comprobar cobertura y licencia de cada versión |
| [CLINC150](https://archive.ics.uci.edu/dataset/570/clinc150) | Clasificación de intenciones y detección fuera de dominio | Principalmente inglés; no sirve por sí solo para medir español |
| [Schema-Guided Dialogue](https://github.com/google-research-datasets/dstc8-schema-guided-dialogue) | Conversaciones multiturno, slots, estado de diálogo y dominios nuevos | Mayoritariamente inglés y orientado a asistentes de tareas; revisar CC BY-SA 4.0 y obligaciones de atribución/compartición |
| [MultiWOZ](https://github.com/budzianowski/multiwoz) | Seguimiento de estado en diálogos multiturno | Datos en inglés y orientados a reservas/tareas; controlar las distintas versiones y correcciones |
| [SLURP](https://github.com/pswietojanski/slurp) | Comprensión de lenguaje hablado, intenciones y slots | Principalmente inglés; parte textual disponible y recursos de audio adicionales |
| [UD Spanish-AnCora](https://universaldependencies.org/treebanks/es_ancora/) | Morfología, sintaxis y dependencias del español | Género periodístico; licencia CC BY 4.0 indicada en el recurso |

Otros recursos que se podrán incorporar tras revisar su licencia y calidad: XNLI para inferencia textual multilingüe, datasets de paráfrasis, corpus de preguntas/respuestas, conversaciones de soporte y corpus españoles de diálogo.

**Norma de uso de datos:** la presencia de un dataset en Hugging Face o GitHub no significa que se pueda reutilizar sin condiciones. Antes de incorporarlo se registrarán origen, versión, licencia, atribución, finalidad permitida, partición original, transformaciones y hash de los ficheros.

---

## 7. Lenguajes y herramientas de desarrollo

### 7.1. Python: lenguaje principal de investigación

Usarlo para:

- preparación y auditoría de datos;
- experimentos de modelos;
- entrenamiento y evaluación;
- análisis estadístico;
- generación de informes reproducibles;
- prototipos de parsers y reglas.

Herramientas iniciales:

- Python 3.12 o versión estable compatible con el ecosistema escogido;
- PyTorch para experimentos neuronales;
- scikit-learn para baselines clásicos;
- NumPy y SciPy para cálculo;
- Sentence Transformers y SetFit para pruebas contrastivas;
- Model2Vec para embeddings estáticos;
- spaCy y Stanza como componentes opcionales;
- Polars o Pandas para análisis de datos;
- pytest para pruebas;
- Ruff para estilo y análisis estático;
- Pydantic o JSON Schema para validar estructuras.

No incorporar todas las bibliotecas al runtime final. El entorno de investigación puede ser más pesado que el producto de inferencia.

### 7.2. Rust: candidato para el núcleo de ejecución

Usarlo cuando los algoritmos estén validados y el perfilado demuestre que conviene:

- procesar texto y estructuras;
- mantener estado conversacional;
- ejecutar reglas y validadores;
- gestionar memoria y concurrencia;
- exponer una biblioteca y una CLI ligeras;
- integrar inferencia ONNX o modelos compatibles.

Explorar `ort`/ONNX Runtime, Candle o Burn solo cuando exista una necesidad concreta. No es obligatorio entrenar en Rust.

### 7.3. C/C++: uso excepcional

Reservarlo para:

- una dependencia de inferencia que lo requiera;
- una operación crítica demostrada por perfilado;
- interoperabilidad con runtimes existentes.

No iniciar el proyecto con varios lenguajes de bajo nivel. La complejidad de compilación, empaquetado y depuración puede superar el beneficio temprano.

### 7.4. Formatos e interoperabilidad

- JSONL para corpus anotados y ejemplos de evaluación;
- Parquet para análisis de grandes volúmenes;
- JSON Schema para el contrato de salida;
- ONNX como formato portable de inferencia cuando sea viable;
- Safetensors para pesos cuando el ecosistema lo permita;
- SQLite para metadatos, trazabilidad y catálogos locales, si resulta necesario.

### 7.5. Arquitectura de software recomendada

Separar estrictamente:

1. `datos`: esquemas, importadores, normalización, linaje y licencias;
2. `linguistica`: tokenización, reglas y análisis lingüístico;
3. `modelos`: encoders, cabezas y pesos;
4. `entrenamiento`: experimentos y configuración;
5. `evaluacion`: pruebas, métricas, particiones y exámenes ciegos;
6. `dialogo`: memoria, referencias y estado de conversación;
7. `motor`: inferencia, selección de componentes y abstención;
8. `interfaces`: CLI y API;
9. `documentacion`: decisiones, protocolos y resultados.

Mantener investigación y runtime separados para no cargar PyTorch, notebooks o herramientas de entrenamiento al ejecutar el núcleo.

---

## 8. Estrategia de datos y anotación

La calidad y diversidad de los datos probablemente será tan importante como la arquitectura.

### 8.1. Unidades de datos

Conservar al menos tres niveles:

- **Intervención:** un mensaje individual con sus etiquetas lingüísticas y pragmáticas.
- **Par de intervenciones:** relación entre dos mensajes, como equivalencia, contradicción, respuesta, aclaración o corrección.
- **Diálogo:** secuencia completa con referencias, estado y evolución de compromisos.

No entrenar el seguimiento conversacional únicamente con frases aisladas.

### 8.2. Fenómenos imprescindibles

El corpus debe cubrir de forma deliberada:

- afirmación y negación;
- dobles negaciones;
- preguntas directas e indirectas;
- peticiones y órdenes corteses;
- aceptación, rechazo y aceptación condicionada;
- concesiones y reservas;
- preferencias y comparaciones;
- permisos, prohibiciones, obligaciones y posibilidades;
- correcciones y rectificaciones;
- referencias anafóricas y deixis;
- elipsis y mensajes muy cortos;
- errores ortográficos y gramaticales;
- lenguaje coloquial y regional;
- cambios de tema;
- varios objetivos en una intervención;
- ironía y sarcasmo como categorías difíciles con posibilidad de abstención;
- mensajes que requieren información adicional.

### 8.3. Datos sintéticos

Pueden ampliar la cobertura, pero no sustituir los ejemplos reales.

Reglas:

- las plantillas y familias de generación se agrupan antes de dividir;
- variantes de una misma frase no pueden caer a ambos lados de una partición;
- el conjunto sintético no se presenta como evidencia independiente de generalización;
- las frases generadas por otra IA se marcan con su procedencia y método;
- las etiquetas sintéticas se revisan mediante muestreo humano;
- introducir perturbaciones composicionales, no solo sustitución de sinónimos.

### 8.4. Anotación y desacuerdo

- Definir una guía de anotación con ejemplos positivos, negativos y fronterizos.
- Permitir varias etiquetas cuando la frase contenga varios actos.
- Separar desacuerdo real de error de anotación.
- Registrar quién o qué produjo cada etiqueta.
- Medir acuerdo entre anotadores cuando sea posible.
- Conservar casos ambiguos en lugar de forzar una etiqueta única.

### 8.5. Prevención estricta de fugas

- Agrupar por conversación, fuente, autor, plantilla y familia de paráfrasis.
- Eliminar duplicados exactos y buscar duplicados semánticos entre particiones.
- Separar por origen y no solo por cadena literal.
- Congelar código, datos, configuración, tokenizer, pesos y umbrales antes del examen final.
- Calcular hashes SHA-256 de los artefactos congelados.
- Ejecutar el examen ciego una sola vez por versión oficial.
- Después de consultar resultados, el examen queda expuesto y no puede volver a considerarse ciego.
- Todo ajuste posterior exige un nuevo examen independiente.

Los exámenes previos de otros proyectos no serán reutilizados como examen ciego de NCL. Tampoco se transferirán sus resultados como evidencia de rendimiento del nuevo proyecto.

---

## 9. Evaluación: qué significa que el sistema comprende

No debe existir un único porcentaje global que esconda fallos críticos.

### 9.1. Métricas

| Capacidad | Métricas recomendadas |
|---|---|
| Intención multietiqueta | Macro-F1, micro-F1, precisión/recobrado por etiqueta |
| Entidades y fragmentos | Span-F1, exact match, errores por tipo |
| Pares semánticos | ROC-AUC, PR-AUC, accuracy por pares difíciles |
| Contradicción / relación | Macro-F1 por relación y matriz de confusión |
| Estado conversacional | Exactitud de actualización, error de slots y consistencia temporal |
| Referencias | Exactitud de resolución y tasa de referencias no resueltas correctamente declaradas |
| Incertidumbre | Brier, ECE, curvas de riesgo-cobertura y tasa de abstención |
| Eficiencia | RAM máxima, tamaño en disco, tiempo de carga, P50/P95/P99, mensajes por segundo |
| Robustez | Métricas por dialecto, longitud, ruido, dominio, negación y paráfrasis |

### 9.2. Conjuntos de evaluación separados

1. Entrenamiento.
2. Validación para selección de modelo e hiperparámetros.
3. Prueba interna agrupada por conversación/fuente.
4. Prueba de transferencia a dominios o fuentes no vistos.
5. Examen ciego externo, congelado antes de su uso.

Siempre que sea posible, mantener una prueba española independiente de los corpus de entrenamiento. Las traducciones paralelas no deben dividirse entre entrenamiento y examen como si fueran ejemplos independientes.

### 9.3. Pruebas adversariales semánticas

Crear familias mínimas donde cambie una sola dimensión:

- «Puedes hacerlo» / «No puedes hacerlo».
- «Hazlo si está aprobado» / «Hazlo aunque no esté aprobado».
- «Quiero cancelarlo» / «No quiero cancelarlo».
- «No está mal» / «Está mal».
- «Me gustaría hacerlo» / «Me gustaría que no lo hicieras».
- «Si no hay alternativa, adelante» / «Aunque haya alternativa, adelante».

También probar paráfrasis que mantengan la intención con vocabulario diferente. El objetivo es que el sistema aprenda composición y no memorice frases.

### 9.4. Eficiencia en hardware modesto

Evaluar en CPU como escenario principal. GPU será una opción, no un requisito.

Registrar siempre:

- hardware y sistema operativo;
- versión de runtime y dependencias;
- número de hilos;
- precisión numérica y cuantización;
- tamaño de modelo en disco;
- RAM de proceso en frío y en caliente;
- tiempo de carga;
- latencia P50/P95/P99 con lote 1;
- rendimiento con lotes pequeños;
- uso de CPU y, si se puede medir, energía.

No mezclar latencia de carga con latencia de inferencia. No comparar cifras obtenidas con diferentes condiciones como si fueran equivalentes.

### 9.5. Criterio de éxito

El NCL será útil si ofrece una relación calidad/recursos superior a las referencias disponibles para tareas conversacionales delimitadas, conserva información crítica y sabe abstenerse.

No se fijará un objetivo de accuracy global arbitrario antes de obtener las líneas base. Los umbrales se definirán por tarea y coste del error. Una falsa autorización o una negación perdida puede ser mucho más grave que confundir dos intenciones conversacionales cercanas.

---

## 10. Hoja de ruta propuesta

### Fase 0 — Definición y protocolo

Entregables:

- alcance y no objetivos aprobados;
- esquema inicial de representación semántica;
- ontología inicial de actos e intenciones;
- guía de anotación;
- política de licencias y procedencia;
- hardware de referencia y protocolo de benchmark.

No entrenar modelos todavía.

### Fase 1 — Línea base reproducible

Implementar A0 y A1:

- TF-IDF de palabras y caracteres;
- regresión logística y Linear SVM;
- baseline fastText si resulta instalable y reproducible;
- reglas lingüísticas muy acotadas;
- evaluación por fenómeno y por partición.

Resultado: establecer el mínimo que cualquier arquitectura neuronal debe superar.

### Fase 2 — Embeddings y prototipos

Implementar A2:

- embeddings estáticos Model2Vec;
- clasificación lineal y MLP pequeña;
- búsqueda por prototipos;
- comparación de representaciones densas y dispersas;
- pruebas con memoria RAM y CPU reales.

Resultado: determinar si un modelo de representación estática basta para tareas frecuentes.

### Fase 3 — Aprendizaje contrastivo

Implementar A3:

- pares positivos y negativos;
- negativos difíciles de negación, modalidad y condición;
- prueba de paráfrasis;
- SetFit/Sentence Transformers como referencia;
- estudio de dimensiones del embedding y cuantización.

Resultado: comprobar si el modelo aprende equivalencias semánticas robustas.

### Fase 4 — Comprensión multitarea

Implementar A4:

- encoder compartido compacto;
- cabezas para actos, intención, entidades, polaridad, modalidad y condiciones;
- pérdidas ponderadas;
- calibración y abstención;
- destilación si aporta reducción real.

Resultado: una representación conjunta de la intervención.

### Fase 5 — Comprensión de diálogos

Implementar A5 y parte de A7:

- codificador de turno;
- GRU o memoria recurrente ligera;
- estado simbólico explícito;
- referencias y correferencias;
- actualización y borrado controlado de estado;
- pruebas de conversaciones largas y cambios de tema.

Resultado: comprender la intervención dentro de su diálogo, no solo de forma aislada.

### Fase 6 — Integración neuro-simbólica y compresión

Integrar A6, A7, A8 y A9 solo donde la evidencia muestre mejora.

Resultado: una cascada mínima, explicable, medible y de carga condicional.

### Fase 7 — Runtime estable

- exportación ONNX cuando proceda;
- cuantización y evaluación de pérdida;
- API/CLI estable;
- runtime CPU-first;
- separación completa del entorno de entrenamiento;
- pruebas de compatibilidad y reproducibilidad.

### Fase 8 — Examen externo

- congelación SHA-256;
- auditoría de particiones y licencias;
- evaluación ciega por un proceso independiente;
- informe de errores y límites;
- publicación de resultados negativos y positivos.

---

## 11. Estructura inicial del repositorio

Propuesta orientativa, no una obligación prematura:

```text
NCL/
├── README.md
├── LICENSE
├── CITATION.cff
├── pyproject.toml
├── docs/
│   ├── VISION.md
│   ├── ARQUITECTURA.md
│   ├── MATEMATICAS_Y_FUNDAMENTOS.md
│   ├── DATOS_Y_LICENCIAS.md
│   ├── PROTOCOLO_EXPERIMENTAL.md
│   ├── DECISIONES/
│   └── BENCHMARKS/
├── datos/
│   ├── fuentes/
│   ├── esquemas/
│   ├── desarrollo/
│   ├── validacion/
│   └── manifiestos/
├── ncl/
│   ├── linguistica/
│   ├── semantica/
│   ├── intenciones/
│   ├── dialogo/
│   ├── incertidumbre/
│   ├── motor/
│   └── interfaces/
├── experimentos/
│   ├── E001_baselines/
│   ├── E002_embeddings_estaticos/
│   ├── E003_contrastivo/
│   ├── E004_multitarea/
│   └── E005_estado_dialogo/
├── modelos/
│   ├── candidatos/
│   ├── congelados/
│   └── manifiestos/
├── tests/
│   ├── unitarios/
│   ├── regresion_semantica/
│   ├── adversariales/
│   └── rendimiento/
└── runtime-rust/             # Solo cuando se justifique
```

Los conjuntos de datos completos y los pesos grandes no deben subirse al repositorio Git por defecto. Guardar metadatos, scripts de descarga, licencias y hashes; almacenar artefactos en un repositorio o ubicación apropiada.

---

## 12. Principios de ingeniería y gobernanza

1. **Independencia:** NCL tiene repositorio, identidad, roadmap, decisiones, licencia y ciclos de versión propios. No debe importar módulos internos de GuarIdA.
2. **Local-first:** no exigir servicios externos, APIs de pago ni conexión a Internet para inferencia normal.
3. **CPU-first:** cada arquitectura debe tener una evaluación de CPU antes de considerarse viable.
4. **Modularidad:** encoder, memoria, reglas, cabezas y runtime deben poder sustituirse sin rediseñar todo el sistema.
5. **Trazabilidad:** cada resultado debe enlazarse a código, datos, pesos, configuración y hardware identificados.
6. **Reproducibilidad:** semillas, particiones, versiones y comandos de ejecución registrados.
7. **No ocultar errores:** informar por categoría y fenómeno; no usar un promedio global para esconder fallos críticos.
8. **Abstención segura:** es preferible declarar ambigüedad a inventar una interpretación.
9. **No ejecutar acciones:** el núcleo interpreta y recomienda; otro componente autorizado decide y ejecuta.
10. **Privacidad:** los corpus deben minimizar datos personales; aplicar reglas de retención, anonimización y control de acceso.
11. **Licencias:** revisar por separado licencia de código, pesos, corpus, tokenizer y datos derivados.
12. **Idioma del proyecto:** español como idioma de documentación, decisiones, informes y comunicación. Se conservarán en su forma original los nombres técnicos, APIs e identificadores necesarios.
13. **Colaboración entre IA:** las IA pueden proponer código, hipótesis y análisis, pero ninguna afirmación experimental se acepta sin ejecución verificable y revisión de datos.

### 12.1. Interfaz futura con otros sistemas

Aunque NCL será autónomo, puede exponer una API estable para que otros sistemas lo consuman más adelante. La integración con GuarIdA sería una posibilidad futura, no un requisito ni una dependencia.

Contrato conceptual:

```text
entrada:
  texto
  contexto_conversacional_opcional
  idioma_opcional
  presupuesto_de_inferencia_opcional

salida:
  representacion_semantica
  estado_conversacional_actualizado
  alternativas_de_interpretacion
  confianza_calibrada
  evidencia_textual
  recomendacion_de_siguiente_paso
  necesita_aclaracion
  motivo_de_abstencion
```

La API no debe incluir credenciales, permisos ni ejecución de herramientas. La autoridad pertenece al sistema consumidor.

---

## 13. Riesgos científicos y técnicos

| Riesgo | Consecuencia | Mitigación |
|---|---|---|
| Aprender etiquetas en vez de significado | Buena puntuación en examen conocido y mala generalización | Nuevas fuentes, composicionalidad, pruebas contrafactuales y examen ciego |
| Fugas por paráfrasis o plantillas | Métricas artificialmente elevadas | Agrupación por familias, fuente y conversación; detección de duplicados semánticos |
| Confundir similitud con equivalencia | Negaciones y condiciones interpretadas mal | Negativos difíciles y evaluación de relaciones semánticas |
| Clasificación demasiado rígida | No reconocer intenciones mixtas o nuevas | Multietiqueta, jerarquía, detección fuera de dominio y abstención |
| Memoria conversacional defectuosa | Resolver referencias hacia el turno equivocado | Estado explícito, evidencia y pruebas de cambios de tema |
| Dependencia excesiva del parser | Carga y fragilidad lingüística | Parser opcional y medición por tarea |
| Encoder pequeño insuficiente | Límite de generalización | Comparar varios tamaños y transferencias, sin asumir que aumentar tamaño sea la única solución |
| Cuantización degradante | Pérdida de distinciones sutiles | Medir cada precisión y recalibrar después de cuantizar |
| Dataset poco representativo del español | Sesgo hacia español traducido o formal | Conversación natural, variedades, coloquialismos y revisión humana |
| Sobrearquitectura prematura | Complejidad superior al beneficio | Baselines primero y decisiones basadas en ablaciones |

---

## 14. Decisiones iniciales recomendadas

Para comenzar sin dispersión:

1. Adoptar **Python** como lenguaje único de investigación inicial.
2. Mantener **Rust en reserva** para el runtime tras conocer los cuellos de botella.
3. Definir el esquema semántico y la taxonomía antes de generar grandes datasets.
4. Construir baselines TF-IDF + clasificadores lineales.
5. Compararlos con Model2Vec y SetFit.
6. Probar pares contrastivos difíciles en español antes de entrenar una arquitectura multitarea.
7. Incorporar contexto mediante GRU y memoria explícita solo después de disponer de una línea base fiable por intervención.
8. No incluir generación de texto en la primera versión.
9. No declarar un ganador a partir de un solo examen o de una sola métrica.
10. Mantener los datos de entrenamiento, validación y prueba totalmente separados por procedencia.

### Primer hito verificable

El primer hito no será «tener un modelo». Será disponer de un **protocolo de comprensión conversacional en español**, con:

- ontología inicial versionada;
- esquema de salida validable;
- conjunto de desarrollo con procedencia y licencias registradas;
- particiones sin contaminación;
- batería de negación, condición, modalidad, paráfrasis y referencias;
- baselines clásicos reproducibles;
- benchmark de CPU y memoria.

Una vez logrado, se podrá saber si una arquitectura neuronal pequeña aporta una mejora real y en qué fenómenos.

---

## 15. Referencias técnicas principales

### Arquitecturas, modelos y entrenamiento

- Model2Vec: <https://github.com/MinishLab/model2vec>
- Model2Vec multilingüe 128M: <https://huggingface.co/minishlab/potion-multilingual-128M>
- SetFit: <https://github.com/huggingface/setfit>
- Documentación de pérdidas de Sentence Transformers: <https://www.sbert.net/docs/sentence_transformer/loss_overview.html>
- fastText: <https://github.com/facebookresearch/fastText>
- Rasa DIET: <https://github.com/RasaHQ/rasa/blob/3.6.x/docs/docs/components.mdx>

### Lingüística y comprensión

- spaCy — coincidencia basada en reglas: <https://spacy.io/usage/rule-based-matching/>
- Stanza: <https://stanfordnlp.github.io/stanza/>
- Universal Dependencies: <https://universaldependencies.org/introduction.html>
- Spanish-AnCora: <https://universaldependencies.org/treebanks/es_ancora/>

### Datasets y evaluación

- MASSIVE: <https://github.com/alexa/massive>
- Artículo MASSIVE: <https://aclanthology.org/2023.acl-long.235/>
- MTOP: <https://aclanthology.org/2021.eacl-main.257/>
- CLINC150: <https://archive.ics.uci.edu/dataset/570/clinc150>
- Schema-Guided Dialogue: <https://github.com/google-research-datasets/dstc8-schema-guided-dialogue>
- MultiWOZ: <https://github.com/budzianowski/multiwoz>
- SLURP: <https://github.com/pswietojanski/slurp>
- MTEB: <https://github.com/embeddings-benchmark/mteb>
- Artículo MTEB: <https://aclanthology.org/2023.eacl-main.148/>

### Inferencia y optimización

- PyTorch — exportación ONNX: <https://docs.pytorch.org/tutorials/beginner/onnx/intro_onnx.html>
- ONNX Runtime — cuantización: <https://onnxruntime.ai/docs/how-to/quantization.html>
- Candle: <https://github.com/huggingface/candle>
- Burn: <https://burn.dev/docs/burn/>

---

## 16. Nota de revisión

Este documento establece una dirección de investigación, no una arquitectura aprobada ni una promesa de rendimiento. Las referencias enlazadas son puntos de partida; antes de adoptar código, modelos o corpus se deben comprobar sus versiones, actividad, licencias, requisitos y compatibilidad.

La decisión más importante es mantener el foco: **NCL debe aprender a interpretar comunicación humana con el menor coste razonable, no convertirse poco a poco en otro modelo generalista ni en un conjunto de reglas que memorice ejemplos.**
