# Protocolo v2: definiciones, criterios y libro de códigos
Versión 3.0 (17-dic-2026; agrega la sección 1.1 y la sección 4.1, campos de la Fase B de extracción, sin cambiar criterios de inclusión ni recodificar los campos de la sección 4). Versión 2.9 (15-dic-2026; solo documenta las categorías de `metodo`, sin cambiar criterios: A leyó con la 2.7 y B con la 2.8). Cambios: ver `DECISIONES.md`. Cada término que usa el protocolo está definido en la
sección 1; los revisores aplican **estas** definiciones, no su intuición.

## 0. Pregunta
¿Qué usos de la IA se han investigado con datos en la enseñanza y la evaluación de las matemáticas desde 2020,
en qué niveles y subramas, con qué contenidos y métodos, desde qué países, y cómo cambió el panorama con la IA
generativa?

## 1. Definiciones
**Inteligencia artificial (IA).** Sistema computacional que, ante cada caso, **infiere** su respuesta (una
predicción, una clasificación, una recomendación, una decisión o un contenido nuevo) a partir de un **modelo
estadístico o probabilístico estimado con datos**, en lugar de ejecutar una respuesta fijada de antemano para ese
caso. Incluye el aprendizaje automático (redes neuronales, árboles, SVM, modelos bayesianos), la IA generativa
(los LLM generan texto muestreando de una distribución de probabilidad) y los tutores y plataformas adaptativas
cuyo modelo del estudiante es probabilístico (p. ej. *Bayesian knowledge tracing*).
**Regla de decisión desde el resumen (tutores y plataformas adaptativas).** Cuenta como IA si el resumen (a) dice
"intelligent tutoring system", (b) describe un modelo del estudiante o un algoritmo (knowledge tracing, modelo
bayesiano, aprendizaje automático) o (c) nombra una plataforma de la lista cerrada del Anexo A. Si no cumple
ninguna, se marca `D`.
**IA declarada sin describir.** Si el resumen dice expresamente que la intervención usa IA ("AI-supported",
"AI-based", "con IA") y reporta resultados de esa intervención, cumple I1 aunque no diga qué IA es: se incluye (si
cumple I2 e I3) con `tipo_ia = ne`. `D` queda para cuando el resumen no dice que haya IA y no se puede saber (p. ej.
una plataforma "adaptativa" o "inteligente" sin más detalle).
La definición recoge el
núcleo de la de la OCDE (2024, doi:10.1787/623da898-en): un sistema que *infiere* cómo generar sus salidas.
**No es IA:** software que da a cada entrada una salida fijada de antemano (calculadora, GeoGebra sin componente
de IA, cuestionario con retroalimentación predefinida, plataforma de secuencia fija) y los sistemas expertos de
reglas deterministas sin componente estadístico (IA simbólica pura): si un tutor solo usa reglas fijas, va a E1.
**"Deep learning" / "aprendizaje profundo" como enfoque pedagógico** (aprender con comprensión, en oposición al
aprendizaje superficial) no es IA: va a E1. Solo cuenta como IA cuando nombra redes neuronales profundas.

Tipos de IA (campo `tipo_ia`):
- **IA generativa / LLM**: modelos que generan texto, código o imágenes (ChatGPT, GPT-4, Gemini, Copilot…).
- **Tutor inteligente**: sistema que modela al estudiante y adapta la instrucción o las pistas paso a paso.
- **Aprendizaje adaptativo**: plataforma que ajusta contenido, ritmo o dificultad a partir de un modelo aprendido
  del desempeño del estudiante. Si la adaptación es una regla fija escrita por el docente, no es IA.
- **Analítica de aprendizaje / minería de datos educativos**: modelos de ML que analizan o predicen datos sobre
  estudiantes (rendimiento, deserción, perfiles). **No entran** (E6): el estudio debe usar la IA *para enseñar o
  evaluar* matemáticas, no para analizar datos educativos. Sí entra, como cualquier contenido matemático, la
  enseñanza del análisis de datos o la estadística cuando se usa IA para enseñarla.
- **NLP para evaluación**: calificación o retroalimentación automática de respuestas abiertas.
- **Otro**: IA que cumple la definición pero no encaja en ninguno de los tipos anteriores (p. ej. reconocimiento
  de escritura a mano, visión por computador, robot con IA). El revisor escribe cuál en `detalle_otro`.

**Enseñanza de las matemáticas.** Rama de las matemáticas que estudia la enseñanza, el aprendizaje y la evaluación
de las matemáticas (sección 97 de la MSC2020). Incluye la estadística y la probabilidad escolares y universitarias.
**Frontera (I2).** Entra la estadística en cualquier carrera. Los cursos de física o ingeniería entran solo si se
reporta un resultado sobre contenido matemático. Salen la programación y la enseñanza de la IA como contenido, salvo
que lo evaluado sea matemática (p. ej. álgebra lineal para aprendizaje automático).
**Subramas** (campo `subrama`, multietiqueta):
- enseñanza y aprendizaje: cómo se enseña o se aprende un contenido;
- evaluación: medir, calificar, diagnosticar o retroalimentar el desempeño;
- formación docente: formación inicial o continua de profesores de matemáticas;
- currículo: qué se enseña, objetivos, diseño de programas o materiales;
- dificultades y errores: errores, concepciones erróneas, dificultades de aprendizaje.

**Recurso didáctico vs. evaluativo** (campo `funcion`). Didáctico: la IA se usa para que alguien aprenda o para
enseñar (explicar, guiar, practicar, planear clases). Evaluativo: la IA se usa para medir, calificar,
retroalimentar sobre un producto o diagnosticar el desempeño de los estudiantes (predecir el rendimiento sin intervenir es E6). Ambos si hace las dos cosas.
**Frontera.** Las pistas o la retroalimentación durante la resolución son `didactica`; un juicio sobre un producto
terminado o un diagnóstico del desempeño es `evaluativa`; `ambas` solo si el estudio reporta resultados de las dos
funciones.

**Estudio con datos originales (empírico).** Presenta datos que los autores recogieron o generaron y analiza
resultados. Dos tipos (campo `tipo_dato`):
- **con personas**: estudiantes o docentes reales (experimento, cuasi-experimento, estudio de diseño evaluado,
  encuesta o entrevistas con análisis, estudio de caso con datos de aula);
- **de sistema**: una IA evaluada en una **tarea educativa real** (calificar respuestas reales de estudiantes,
  generar ejercicios valorados por expertos, un tutor probado con problemas de un currículo). Las respuestas de
  estudiantes generadas por IA (sintéticas) también valen como `sistema` si la tarea es curricular y se evalúa la
  función educativa (retroalimentar, calificar, diagnosticar).
No aporta datos: ensayo, opinión, propuesta o marco teórico, revisión de literatura, descripción de un sistema
sin evaluación. Un ensayo sobre el futuro de la enseñanza no es investigación sobre enseñanza.
**Benchmark sin tarea educativa** (un LLM resolviendo problemas de olimpiada sin uso para enseñar) no entra.
Un LLM que resuelve problemas curriculares o de examen (SAT, Gaokao, libros de texto) es `sistema` solo si su salida
cumple una función educativa (pista, retroalimentación, calificación, ítem) y se evalúa en esa función; si solo se
mide si acierta, es E5 aunque los problemas sean del currículo.

**Tipo documental.** Artículo de revista revisado por pares (corpus principal) o preprint (literatura gris,
etiquetado `revisado_pares = no`). Fuera: actas de congreso, capítulos, tesis, reseñas, editoriales.

**Nivel educativo** (campo `nivel`; equivalencias con el sistema colombiano). Es el nivel de los participantes que
aprenden o en el que ocurre la formación:
preescolar · primaria (grados 1–5) · secundaria (6–9, *middle school*, *lower secondary*) ·
media (10–11, bachillerato, *high school*, *upper secondary*) · técnico y tecnológico · universitario (pregrado) ·
posgrado · varios · no especifica. La formación docente **no** es nivel: es subrama (`formacion_docente`); en esos
estudios el nivel es el de la formación: futuros docentes (licenciatura) = `universitario`; docentes ya graduados o
en ejercicio, en cualquier formación = `posgrado`.

**Contenido** (campo `contenido`): la matemática concreta que se enseña o evalúa, en pocas palabras
("fracciones equivalentes", "derivada como razón de cambio"); "ne" si el resumen no lo dice. **Área** (campo `area`):
números, álgebra, geometría, estadística y probabilidad, cálculo, discretas y lógica, modelación, varias, ne.

**Método de enseñanza** (campo `metodo`). Definiciones documentadas **después** de la codificación: A y B solo tuvieron los
nombres de las categorías, no estas definiciones.
- práctica adaptativa: la IA ajusta ejercicios, dificultad o secuencia según el desempeño del estudiante;
- tutoría por diálogo: el estudiante conversa con la IA (chatbot, LLM, agente pedagógico), que explica, guía o da pistas;
- resolución de problemas: la actividad central es resolver problemas matemáticos con apoyo de la IA;
- visualización y manipulativos: la IA genera o anima representaciones (gráficas, simulaciones, realidad aumentada) que el estudiante explora;
- gamificación: juego o elementos de juego (puntos, niveles, retos) que incorporan IA;
- aprendizaje colaborativo: trabajo en grupo en el que la IA participa o media la interacción;
- proyectos e indagación: los estudiantes investigan o desarrollan un proyecto usando la IA;
- planeación docente con IA: el docente usa la IA para preparar clases, materiales o tareas;
- otro: método identificable que no encaja en los anteriores (se especifica en `detalle_otro`);
- ne: el resumen no describe cómo se usó la IA en la enseñanza.

**Usuario de la IA** (campo `usuario_ia`): estudiante, docente o ambos.

**Categorías residuales (valen para todos los campos).** Ningún campo queda con una categoría sin definir:
- **otro**: el estudio tiene ese rasgo, pero no encaja en ninguna categoría de la lista. Obliga a escribir cuál en
  `detalle_otro` (máx. 6 palabras). Si en la calibración un mismo "otro" se repite 3 veces o más, se vuelve categoría propia.
- **ne (no especifica)**: el resumen no da la información. No significa que el estudio no la tenga, sino que no se
  puede saber sin el texto completo. Se distingue de "otro": en "otro" la información está pero no encaja; en "ne" no está.
- **varios** (solo en `nivel`): el estudio declara dos o más niveles. Se registran los niveles declarados separados
  con `;`. "Varios" sin niveles concretos (p. ej. "K-12" o "educación básica") se usa cuando no se pueden separar.
- **varias** (solo en `area`): el estudio trabaja dos o más áreas sin que ninguna predomine.
- **ambas** (solo en `funcion`): la IA cumple a la vez un papel didáctico y uno evaluativo, y el estudio reporta los dos.
- **na (no aplica)** (solo en `uso_eval`): la función es solo didáctica, así que no hay uso evaluativo que codificar.
- **D (dudoso)**: el resumen no permite decidir uno de los criterios I1–I3. **D_regla**: la información está,
  pero ninguna regla del protocolo resuelve el caso; el autor decide y la regla nueva se agrega a `DECISIONES.md`.

**Periodo.** Pre-IA generativa (2020–2022) y post (2023 en adelante; ChatGPT se lanzó a finales de 2022).
**País.** País de afiliación de los autores, del metadato; conteo completo.
**Duplicado.** Mismo DOI, o mismo título normalizado (≥ 30 caracteres) con diferencia de año ≤ 2; se conserva la
versión publicada.

### 1.1 Definiciones de la Fase B (extracción de resultados y metodología; versión 3.0)
Se extraen de los 705 registros del núcleo leyendo el resumen, y de una muestra estratificada de acceso abierto
leyendo el texto completo (método y resultados). `ne` en estos campos = **la fuente leída no lo informa** (no que el
estudio no lo tenga).
**Resultado** (campo `resultado`): lo que el estudio reporta haber encontrado, en una frase de máx. 25 palabras, solo
con lo que dice la fuente leída (sin interpretar ni completar). Si la fuente no reporta hallazgos, `ne`.
**Sentido del resultado** (campo `sentido`): `favorable` (la IA mejora lo medido) · `mixto` (mejora en unas medidas y
no en otras) · `sin_efecto` (no hay diferencia o mejora) · `desfavorable` (la IA empeora lo medido) · `no_reporta`
(la fuente no dice en qué sentido van los resultados).
**Diseño** (campo `diseno`, Fase B; reemplaza la lista de la sección 4 solo para esta extracción):
`experimental` (asignación aleatoria a grupos) · `cuasi` (grupos sin aleatorizar, o un solo grupo con pre-post) ·
`correlacional` (asociación entre variables, sin intervención) · `encuesta` (encuesta descriptiva) · `cualitativo` ·
`mixto` (componentes cuantitativo y cualitativo) · `evaluacion_sistema` (se evalúa el desempeño de un sistema de IA
en una tarea educativa real) · `ne`.
**Temporalidad** (campo `temporalidad`): `transversal` (una sola medición) · `pre_post` (antes y después de una
intervención) · `longitudinal` (los mismos participantes en 3 o más momentos, o durante al menos un periodo
académico) · `ne`.
**Análisis** (campo `analisis`, multietiqueta con `;`): `comparacion` (diferencia entre grupos o momentos: t, ANOVA,
ANCOVA, pruebas no paramétricas) · `correlacion` (asociación o predicción: correlación, regresión, SEM) ·
`categorizacion` (análisis cualitativo por temas o categorías) · `descriptivo` (frecuencias o porcentajes sin prueba) ·
`metricas_sistema` (precisión, acuerdo con humanos, F1) · `ne`.
**Aborda** (campo `aborda`, solo registros colombianos del corpus): qué estudia el trabajo, en máx. 20 palabras.
**Fuente de lectura** (campo `fuente_lectura`): `resumen` o `texto_completo`.
**Evidencia** (campo `evidencia`, solo texto completo): máx. 15 palabras que indican dónde lo dice el texto
(sección o frase breve).

## 2. Filtros por script (sin IA)
- F1 Tipo documental: artículo de revista o preprint.
- F2 Idioma inglés, español o portugués; publicado desde 2020 hasta la fecha de búsqueda (incluye registros "en prensa" fechados 2027).
- F3 Centralidad: el **título** contiene un término de IA **y** uno matemático (diccionarios: se definen en P2 y quedan visibles en `scripts/04_filtros.py`). "STEM" en el título no cuenta como término matemático.
- Las revisiones de literatura publicadas en revista pasan F1 y se excluyen en la lectura con E4.

## 3. Criterios de lectura (Revisor A; B audita)
Incluir si se cumplen **todos**:
- I1 Hay IA según la definición, y es parte de lo que se enseña, se usa o se evalúa (no un tema de fondo).
- I2 El objeto es la enseñanza de las matemáticas (alguna subrama). Con varias asignaturas, las matemáticas deben tener resultados propios.
- I3 Aporta datos originales (con personas o de sistema), y el resumen lo dice **explícitamente** (participantes, muestra,
  diseño o resultados). Si hay que inferirlo, no cumple: E4. `D` queda solo para cuando no se puede saber si hay IA
  (si la IA se declara pero no se describe, ver sección 1: se incluye con `tipo_ia = ne`).

Exclusión (el primer código que aplique):
E1 sin IA o IA tangencial · E2 no matemáticas / matemáticas sin resultados propios · E3 no educativo ·
E4 no aporta datos originales (ensayo, propuesta, revisión, sistema sin evaluación) · E5 benchmark sin tarea educativa ·
E6 la IA solo analiza o predice datos educativos (analítica/EDM), sin usarse para enseñar o evaluar · E7 retractado, errata, no es investigación o tipo documental fuera de F1 que el script dejó pasar (capítulo, acta, tesis) · E8 sin resumen: lo marca el script antes de la lectura; se intenta
recuperar el resumen por DOI y, si no se consigue o se complica, sale directo con E8 (aparece en el PRISMA) ·
E9 percepción, opinión o autorreporte de uso de la IA sin una tarea matemática dentro del estudio (encuestas,
escalas o entrevistas sobre la IA, o sobre cuánto se usa, sin que los participantes la usen en una tarea de
matemáticas durante el estudio); E9 se aplica antes que E1. Un autorreporte de uso no es una tarea.
**E1 o E6.** E6 solo si un modelo de IA (aprendizaje automático) analiza o predice datos educativos. Si no hay tal
modelo (p. ej. "learning analytics" con NVivo o estadística clásica), o la IA solo le sirve al investigador para
analizar (p. ej. codificar entrevistas), es E1.
**E4 o E9.** E9 exige opiniones o percepciones recogidas de personas (encuesta, entrevista). Un texto bibliográfico,
teórico o de opinión de los autores es E4.
Dudoso (`D`) solo si al resumen le falta información esencial; `D_regla` si ninguna regla resuelve el caso.

## 4. Libro de códigos (se extrae en la misma lectura, solo si incluir o dudoso)
| Campo | Valores |
|---|---|
| nivel | preescolar, primaria, secundaria, media, tecnico_tecnologico, universitario, posgrado, varios, ne |
| subrama | ensenanza_aprendizaje, evaluacion, formacion_docente, curriculo, dificultades_errores (multi, `;`) |
| contenido | texto corto o "ne" |
| area | numeros, algebra, geometria, estadistica_probabilidad, calculo, discretas_logica, modelacion, varias, ne |
| funcion | didactica, evaluativa, ambas |
| uso_eval | calificacion, retroalimentacion, diagnostico, generacion_items, na (multi, `;`) |
| metodo | practica_adaptativa, tutoria_dialogo, resolucion_problemas, visualizacion, gamificacion, colaborativo, proyectos_indagacion, planeacion_docente, otro, ne (multi, `;`) |
| usuario_ia | estudiante, docente, ambos |
| tipo_ia | generativa_llm, tutor_inteligente, adaptativo, nlp_evaluacion, otro, ne (multi, `;`) |
| tipo_dato | personas, sistema |
| detalle_otro | texto ≤ 6 palabras si algún campo vale `otro`; vacío si no |
| diseno | experimental, cuasi, diseno_evaluado, encuesta, cualitativo, mixto, evaluacion_sistema, ne |
Multietiqueta (separar con `;`): `subrama`, `tipo_ia`, `uso_eval`, `metodo`. Los demás campos llevan una sola
etiqueta: la principal según el resumen (salvo las categorías residuales `varios`, `varias`, `ambas`).
Por script, sin lectura: `revisado_pares`, `anio`, `periodo`, `pais`, `idioma`, `fuente`.

### 4.1 Campos de la Fase B (versión 3.0; definiciones en la sección 1.1)
| Campo | Valores |
|---|---|
| resultado | frase ≤ 25 palabras o `ne` |
| sentido | favorable, mixto, sin_efecto, desfavorable, no_reporta |
| diseno | experimental, cuasi, correlacional, encuesta, cualitativo, mixto, evaluacion_sistema, ne |
| temporalidad | transversal, pre_post, longitudinal, ne |
| analisis | comparacion, correlacion, categorizacion, descriptivo, metricas_sistema, ne (multi, `;`) |
| aborda | frase ≤ 20 palabras (solo Colombia) |
| fuente_lectura | resumen, texto_completo |
| evidencia | ≤ 15 palabras (solo texto completo) |
Resúmenes: `screening/R/<lote>.csv` (rid,resultado,sentido,diseno,temporalidad,analisis). Texto completo:
`screening/T/<lote>.csv` (los mismos campos más `evidencia`).

## 5. Validación
- Calibración: 25 registros leídos por A, B y el autor antes del cribado; se esperaba κ ≥ 0,7.
  Resultado (protocolo 2.5): κ autor–A = κ autor–B = 0,00; κ A–B = 1,00 (A y B, mismo modelo). Por plazo no se repite:
  se reporta el κ inicial, sus causas y las reglas resultantes (2.6 y 2.7) como limitación. La validación la da la
  auditoría de B (P5), con un modelo distinto al de A.
- Cribado: A lee todo. B lee los incluidos y dudosos de A más un 20 % aleatorio de sus excluidos (Garritty et al. 2021).
- Reportar κ (incluir vs. no) y acuerdo por campo. Si B halla incluidos entre los excluidos de A, ampliar la verificación.
- Desacuerdos: decide el autor (`screening/resolucion_autor.csv`).
- Un registro que sigue dudoso tras A y B se excluye como `DD` ("dudoso tras dos revisores") y se reporta aparte en el PRISMA.

## Anexo A. Lista cerrada de plataformas que cuentan como IA
Se fija antes de la calibración y no cambia durante el cribado: ALEKS, MATHia, Khanmigo.
