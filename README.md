# Enseñanza de las matemáticas en la era de la IA

Revisión sistemática y análisis bibliométrico (2020–2026): datos, código y documentación.

Autores: John Sebastián Mantilla Manzano y Alejandro Sánchez Acero (Fundación Universitaria Konrad Lorenz). Repositorio: https://github.com/Sebas-Manti/ia-ensenanza-matematicas. Versión del 20 de diciembre de 2026.

## Summary (English)

This repository holds the data, code and documentation of a systematic review with descriptive bibliometric analysis of empirical studies on artificial intelligence (AI) in the teaching and assessment of mathematics published since 2020. Scopus, Dimensions, OpenAlex and arXiv were searched on 9 December 2026 (18,444 records; 11,629 unique). Three scripted filters left a corpus of 2,546 abstracts, which an AI reviewer (Claude Haiku) screened and coded with an explicit protocol. A second AI reviewer with a different model (Claude Sonnet) audited 935 of them, and the author set the decision rules and resolved the remaining disagreements. The core set of studies with original data has 705 records. Outcomes and methods were extracted from all 705 abstracts, and from the full text of 67 open-access papers. The analysis covers the education levels, sub-branches, content, teaching methods and countries of the studies, thematic groups, association tests and a specific multiple correspondence analysis. The paper (in Spanish) is in `paper/`. Every table and figure can be regenerated from `datos/` with `reproducir.sh`. Raw exports from Scopus and Dimensions and the full-text PDFs are not redistributed, because of their licences.

## Qué es

Es el material de un trabajo de curso que responde a esta pregunta: ¿qué usos de la IA se han investigado con datos en la enseñanza y la evaluación de las matemáticas desde 2020, en qué niveles y subramas, con qué contenidos y métodos, desde qué países, y cómo cambió el panorama con la IA generativa?

El estudio parte de tres decisiones. Cada término tiene una definición operacional, de modo que incluir un estudio depende de una regla escrita. Solo entran estudios con datos originales: los ensayos, las propuestas y las revisiones quedan fuera. La formación docente se trata como una subrama de la enseñanza de las matemáticas, no como un nivel educativo. La IA se define a partir de la OCDE (2024). La analítica del aprendizaje y la minería de datos educativos quedan fuera cuando la IA solo analiza o predice datos educativos (código E6). El reporte sigue PRISMA 2020 y PRISMA-S.

## Resultados clave

Todas las cifras salen de `resultados/tablas/cifras.tex`, que generan los scripts.

- **Selección.** 18 444 registros de búsqueda → 11 629 únicos → 2 546 en el corpus (pasan los filtros de tipo, idioma y año, y título, y tienen resumen) → **705 estudios en el núcleo**. En la lectura se excluyeron 1 798 registros, 40 quedaron dudosos tras los dos revisores (DD) y 3 eran duplicados.
- **Acuerdo.**
  - Calibración entre uno de los autores y los revisores: κ = 0,00 antes de discutir, por debajo del umbral previsto de 0,7.
  - Auditoría entre los dos revisores de IA: κ = 0,79 en la muestra estratificada (n = 479) y 0,62 con la ampliación (n = 803).
  - Validación posterior: uno de los autores leyó a ciegas, con el protocolo final, 40 registros: κ = 0,71, con IC 95 % de 0,43 a 0,94.
- **Periodo.** El 95,8 % del corpus y el 98,3 % del núcleo son de 2023 en adelante, es decir, posteriores a la IA generativa.
- **Países.** El núcleo tiene autores de 84 países. Indonesia (140 estudios, 19,9 %) y Estados Unidos (98, 13,9 %) son los que más aportan. Colombia tiene 19 registros en el corpus y 3 en el núcleo.
- **Nivel y área.** Predominan la universidad (249 estudios) y la secundaria (154). El 57,0 % de los resúmenes del núcleo no precisa el área matemática.
- **Función × usuario de la IA.** Un estudio puede tener más de una función-usuario: 36 estudios tienen varias (`\CifFuVarias`). Por eso las cuatro cifras siguientes suman más de 705.
  - Aprendizaje, con la IA en manos del estudiante: 501 estudios.
  - Enseñanza: 173.
  - Evaluación por el docente: 48.
  - Evaluación por el estudiante: 21.
  - De los 61 estudios evaluativos, 48 evalúan una IA con datos de sistema y no con datos de personas.
- **Asociación y ACM.** La asociación más fuerte es la de la función-usuario con el diseño (V de Cramér = 0,34). En el análisis de correspondencias múltiples, la primera dimensión opone la enseñanza estudiada con métodos cualitativos al aprendizaje estudiado con diseños cuasiexperimentales. La segunda separa la evaluación, estudiada con evaluación de sistema, del resto.

Las limitaciones están en la sección Limitaciones del paper. Las principales: la extracción se hizo sobre los resúmenes, salvo en una muestra de 67 textos completos; la lectura la hicieron modelos de IA; la calibración inicial no alcanzó el umbral; y la validación posterior tiene solo 40 registros.

## Estructura

```
.
├── README.md            este archivo
├── LICENSE              licencia MIT (código)
├── LICENSE-DATOS        licencia CC BY 4.0 (datos, anotaciones, documentación) y excepciones
├── CITATION.cff         cómo citar, en formato Citation File Format
├── .gitignore           archivos de sistema, Python y auxiliares de LaTeX
├── reproducir.sh        regenera resultados/ desde datos/
├── requirements.txt     versiones exactas de Python (3.12.0)
├── paper/               main.tex, refs.bib, main.pdf (37 páginas) y anexos/ (ecuaciones de Scopus y Dimensions)
├── docs/
│   ├── 1_busqueda.md          bases, ecuaciones y embudo
│   ├── 2_protocolo.md         definiciones, criterios, libro de códigos (versión 3.0)
│   ├── 3_decisiones.md        registro fechado de decisiones de los autores
│   ├── 4_revisores_ia.md      roles e instrucciones de los revisores de IA y del agente principal
│   ├── 5_bitacora.md          bitácora por fases, con cifras y archivos
│   ├── 6_reproducibilidad.md  prueba en entorno limpio y diferencias con el proyecto de trabajo
│   └── exclusiones.md         qué no se publica, por qué y qué lo reemplaza
├── datos/
│   ├── corpus.csv       2 546 registros: identificadores, decisión, codificación, extracción
│   ├── openalex/        descarga de OpenAlex del 9-dic-2026 y consultas por DOI (CC0)
│   ├── cribado/         decisiones de A y B, calibración, auditoría, resolución, validación, anotaciones de los autores (con README)
│   ├── extraccion/      extracción de resultados y metodología, estado de los PDF, países, ROR
│   ├── busqueda/        consulta de arXiv
│   └── geo/             polígonos de Natural Earth (dominio público)
├── codigo/
│   ├── 1_busqueda/      01–03: descarga y unificación
│   ├── 2_cribado/       04–14 y 36: filtros, lotes, κ, auditoría, consolidación, validación
│   ├── 3_extraccion/    26–32: extracción desde resúmenes y textos completos
│   └── 4_analisis/      15–25, 33–35, 37, 38: cifras, tablas, figuras, pruebas, ACM
└── resultados/
    ├── tablas/          82 archivos .csv/.tex, entre ellos cifras.tex (macros del paper)
    ├── figuras/         PRISMA, proceso, producción, mapas, Sankey, ACM
    └── verificacion/    copias regeneradas de los desacuerdos, para comparar con datos/cribado/
```

Cada carpeta de `codigo/` tiene un README con una fila por script: qué hace, qué lee y qué produce. Las columnas de `datos/corpus.csv` y sus valores están definidos en `docs/2_protocolo.md`.

## Cómo reproducir

Hay dos niveles. El análisis se reproduce de forma exacta. La búsqueda solo se puede repetir de forma aproximada, porque el contenido de las bases cambia con el tiempo.

### 1. Análisis exacto desde `datos/`

#### Requisitos

- Python 3.12 con los paquetes de `requirements.txt`.
- Una distribución de TeX (TeX Live o MacTeX) con `latexmk` y `pdflatex`, y estos paquetes para los diagramas de `15_prisma.py` y `24_diagrama_proceso.py`:
  - `pgf` (tikz)
  - `standalone`
  - `newtx`, que trae `newtxtext.sty`

Con TeX Live completo o MacTeX ya están instalados. En una instalación básica (BasicTeX o TinyTeX) se agregan con:

```bash
sudo tlmgr update --self
```

```bash
sudo tlmgr install latexmk pgf standalone newtx
```

Si falta un paquete, `15_prisma.py` o `24_diagrama_proceso.py` terminan con error y dicen qué archivo `.sty` falta. Entonces `reproducir.sh` se detiene. Al final, `reproducir.sh` comprueba que existan `prisma.pdf` y `proceso.pdf`. No hace falta red.

#### Pasos

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
PYTHON=.venv/bin/python bash reproducir.sh
cd paper && latexmk -pdf main.tex
```

`reproducir.sh` corre en orden los scripts de cribado (κ, auditoría, validación), extracción (resumen frente a texto completo) y análisis, y escribe todas las tablas y figuras en `resultados/`. La prueba en un entorno limpio está en `docs/6_reproducibilidad.md`:

- 76 de las 82 tablas son idénticas byte a byte a las del proyecto de trabajo, incluido `cifras.tex`: las 1 897 cifras del paper coinciden.
- Las otras 6 son las que listan artículos (Colombia y ejemplos del ACM) y el listado de scripts. Difieren porque aquí el título, los autores y la revista vienen solo de OpenAlex, y porque los registros que no están en OpenAlex se muestran por su identificador. En el listado de scripts cambian las rutas.
- Dos corridas seguidas dan las mismas tablas y la misma `fig_acm.pdf` (mismo SHA-256). Las demás figuras solo cambian en la fecha de creación del PDF.

`paper/main.pdf` se compiló en este repositorio con esos resultados.

Los pasos que dependen de los lotes con resúmenes o de los PDF (05, 06, 09, 10, 12–14 y 26–30, 32) no se corren: sus resultados están en `datos/cribado/` y `datos/extraccion/`.

### 2. Búsqueda aproximada con las ecuaciones

Las ecuaciones de las cuatro bases están en el Anexo A del paper y en `docs/1_busqueda.md`. Para repetir la búsqueda:

- **OpenAlex y arXiv.** `codigo/1_busqueda/01_descarga_openalex.py` y `02_descarga_arxiv.py` descargan de las API públicas. Los resultados no serán los mismos del 9-dic-2026, porque las bases agregan y corrigen registros. La descarga original de OpenAlex está en `datos/openalex/`.
- **Scopus y Dimensions.** Las ecuaciones se aplican en la interfaz web de cada base y requieren acceso propio. `03_unificar.py` y `04_filtros.py` documentan cómo se unieron y filtraron las exportaciones, pero no pueden correr sin ellas.

Para comparar una búsqueda nueva con la original, use los identificadores de cada registro en `datos/corpus.csv` (ver «Identificadores»).

## Qué no se publica y por qué

El detalle, archivo por archivo, está en `docs/exclusiones.md`.

- **Exportaciones de Scopus y de Dimensions.** Sus términos de uso no permiten redistribuir los registros exportados, incluidos títulos, autores, afiliaciones y resúmenes. En su lugar se publican las ecuaciones y el DOI de cada registro, o el EID de Scopus si no tiene DOI.
- **PDF de los textos completos y textos extraídos de ellos.** Tienen licencias variadas. Se publican el DOI, la dirección de descarga y el estado de cada descarga (`datos/extraccion/texto_completo_estado.csv`), y lo que extrajo el revisor.
- **Resúmenes que no son de OpenAlex.** Incluye la descarga de arXiv y los lotes de lectura y las hojas de resolución, que llevan resúmenes de varias bases. Se pueden volver a descargar con los scripts. Los metadatos y resúmenes que sí se publican son de OpenAlex, con licencia CC0.
- **Archivos de planeación y auxiliares** del proyecto de trabajo.

Consecuencia: 288 de los 2 546 registros del corpus no tienen título en `corpus.csv`, porque no están en OpenAlex (ver «Identificadores»).

Nota sobre datos personales: en `datos/` (incluida la descarga de OpenAlex) se quitaron las direcciones de correo de los autores que aparecían en afiliaciones y resúmenes. Se reemplazaron por «[correo]» en 244 apariciones de la descarga completa y en 109 de la tabla plana. Ningún script usa esos correos: después del cambio, `reproducir.sh` da las mismas tablas y el mismo `cifras.tex`.

## Identificadores

Todos los registros de `datos/corpus.csv` tienen al menos un identificador: DOI (2 380 registros), ID de OpenAlex (2 258), EID de Scopus o ID de arXiv.

El título, los autores y la revista se publican solo cuando vienen de OpenAlex (CC0), es decir, en 2 258 registros. Los otros 288 se recuperan así: 264 por su DOI, 18 por su EID en Scopus y 6 por su ID en arXiv. Las tablas que listan artículos muestran el identificador cuando falta el título de OpenAlex.

## Anotaciones de los autores

Son correcciones manuales de los autores, cada una con su motivo, en `datos/cribado/`. Se publican porque cambian cifras del paper: así se pueden revisar, y los scripts dan las mismas salidas que en el proyecto de trabajo. Las aplica `codigo/4_analisis/21_colombia.py`. El detalle está en `datos/cribado/README.md`.

- **`correcciones_tipo_colombia.csv`.** El tipo de trabajo de los colombianos excluidos se asigna con una regla de palabras clave. Los autores corrigieron 3 asignaciones al revisar la tabla: dos casos pasan a revisión y una revisión pasa a ensayo.
- **`correcciones_institucion.csv`.** R05515 no está en OpenAlex, y su institución solo constaba en la exportación de Scopus, que no se publica. Los autores verificaron la afiliación en el propio artículo, de acceso abierto (DOI 10.1109/access.2020.2973026): Universidad Nacional de Colombia, Medellín. Con ella, las cifras de Colombia son las del paper: 19 registros con institución, 2 en Medellín y 16 instituciones distintas.

`correcciones_pais.csv` es una anotación del mismo tipo: retira de Colombia un registro con una afiliación ambigua.

## Uso de IA

El trabajo se hizo con Claude (Anthropic), en un proyecto de la aplicación de escritorio conectado a la carpeta del estudio. Los autores definieron el alcance y los criterios y responden por el resultado. La declaración completa, según las recomendaciones RAISE, está en el Anexo C del paper. Los roles y las instrucciones están en `docs/4_revisores_ia.md`, y cada decisión en `docs/3_decisiones.md`.

- **Agente principal** (Claude Opus o Sonnet, según la fase). Propuso aclaraciones al protocolo, escribió los scripts y redactó el borrador del paper. La Discusión corresponde a los autores.
- **Revisor A**, metodólogo bibliométrico y revisor sistemático (Claude Haiku). Leyó, seleccionó y codificó los 2 546 resúmenes y extrajo resultados y metodología de los 705 del núcleo.
- **Revisor B**, auditor experto en educación matemática e IA (Claude Sonnet). Auditó 935 registros sin ver las decisiones de A, extrajo los 67 textos completos y releyó sus resúmenes.
- **Autores.**
  - Uno de los autores leyó los 25 registros de la calibración y los 40 de la validación posterior.
  - Los autores fijaron las reglas para los casos no previstos y resolvieron los 26 desacuerdos finales.
  - No leyeron uno a uno los 2 546 resúmenes.
- **Scripts, no modelos.** Los filtros, el κ y todas las cifras salen de scripts que cuentan sobre archivos guardados.

**Claude Science.** Claude Science (Anthropic) es un entorno de ejecución de código que no está disponible dentro de los proyectos. Por eso los scripts se ejecutaron primero en el proyecto y después, aparte, en Claude Science, y se compararon las salidas. Claude Science corre en una máquina virtual con acceso a la red limitado a una lista de sitios permitidos. La verificación comprueba que el cálculo es reproducible. No valida las decisiones de lectura, que tomaron los revisores de IA y los autores, y la lectura de resúmenes y textos se hizo en el proyecto.

- **Proyecto de trabajo (20-dic-2026).** Se ejecutaron los 24 scripts de análisis (07–38), y las 85 salidas `.csv`/`.tex` resultaron idénticas byte a byte a las del proyecto.
- **Repositorio (20-dic-2026).**
  - Se usó una copia limpia de este repositorio, con `resultados/` vacío.
  - `reproducir.sh` se corrió en la máquina virtual con versiones de las librerías distintas a propósito de las de `requirements.txt`: Python 3.10.12, numpy 2.2.6, pandas 2.3.3, matplotlib 3.10.9, scipy 1.15.3, prince 0.22.2, adjustText 1.4.0 y geopandas 1.1.4.
  - Las 82 tablas resultaron idénticas byte a byte a las de `resultados/tablas/`, y `cifras.tex` resultó idéntico al del proyecto.
  - Las figuras PDF difieren en bytes por la versión de matplotlib.
  - La máquina virtual no tenía `newtxtext.sty`, así que el diagrama del proceso no compiló y el script terminó sin error. Por eso ahora `15_prisma.py` y `24_diagrama_proceso.py` fallan si LaTeX no compila.
  - La última corrida, del 20-dic-2026, se hizo sobre la versión publicada, con la Discusión, las licencias y los correos ya retirados: termina sin errores, las 82 tablas son idénticas y `cifras.tex` (1 897 macros) es idéntico al del proyecto. Como la máquina virtual no tiene `newtx`, se usó un `newtxtext.sty` vacío, que solo cambia la fuente de los diagramas.

## Cómo citar

Artículo:

> Mantilla Manzano, J. S. y Sánchez Acero, A. (2026). *Enseñanza de las matemáticas en la era de la IA: revisión sistemática y análisis bibliométrico (2020–2026)* [Borrador]. Fundación Universitaria Konrad Lorenz.

Datos y código:

> Mantilla Manzano, J. S. y Sánchez Acero, A. (2026). *Enseñanza de las matemáticas en la era de la IA: datos y código de la revisión sistemática* (versión del 20 de diciembre de 2026) [Repositorio]. https://github.com/Sebas-Manti/ia-ensenanza-matematicas

```bibtex
@misc{mantilla2026repo,
  author = {Mantilla Manzano, John Sebasti{\'a}n and S{\'a}nchez Acero, Alejandro},
  title  = {Ense{\~n}anza de las matem{\'a}ticas en la era de la {IA}: datos y c{\'o}digo de la revisi{\'o}n sistem{\'a}tica},
  year   = {2026},
  note   = {Versi{\'o}n del 20 de diciembre de 2026},
  url    = {https://github.com/Sebas-Manti/ia-ensenanza-matematicas}
}
```

Los datos de OpenAlex se citan como: Priem, J., Piwowar, H. y Orr, R. (2022). OpenAlex: A fully-open index of scholarly works, authors, venues, institutions, and concepts. arXiv:2205.01833.

## Licencias

- **Código** (`codigo/`, `reproducir.sh`, `requirements.txt`): MIT. Ver `LICENSE`.
- **Datos, anotaciones de los autores, resultados, documentación y artículo:** CC BY 4.0. Ver `LICENSE-DATOS`.
- **Excepciones:** `datos/openalex/` y la caché de ROR conservan su licencia CC0, y los polígonos de `datos/geo/` (Natural Earth) son de dominio público.

La cita sugerida está también en `CITATION.cff`.
