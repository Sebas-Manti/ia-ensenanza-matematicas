# 1. Búsqueda

Búsqueda del 9 de diciembre de 2026 en cuatro bases. Las ecuaciones se transcriben de los archivos usados en la consulta (sin cambios). Las cifras salen de `datos/cribado/reporte_unificacion.txt` y `datos/cribado/embudo.csv` (scripts `codigo/1_busqueda/03_unificar.py` y `codigo/2_cribado/04_filtros.py`).

| Base | Registros | Cómo se obtuvo | ¿Exportación incluida aquí? |
|---|---:|---|---|
| Scopus | 5 575 | Exportación CSV desde la interfaz web | No (términos de uso de Scopus; ver `exclusiones.md`) |
| Dimensions (versión gratuita) | 5 575 | Exportación CSV desde la interfaz web (3 archivos) | No (términos de uso de Dimensions; ver `exclusiones.md`) |
| OpenAlex | 7 024 | API pública, `codigo/1_busqueda/01_descarga_openalex.py` | Sí: `datos/openalex/` (CC0) |
| arXiv | 270 desde 2020 (278 en la API) | API pública, `codigo/1_busqueda/02_descarga_arxiv.py` | No (contiene resúmenes que no son de OpenAlex; se puede volver a descargar con el script) |

**Embudo:** 18 444 registros → 11 629 únicos (6 094 fusiones por DOI y 721 por título + año) → F1 tipo 6 232 → F2 idioma y año 5 865 → F3 título 2 597 → con resumen 2 546 (corpus). Los 2 546 registros, con su decisión y codificación, están en `datos/corpus.csv`.

## Scopus (TITLE-ABS-KEY)

```
TITLE-ABS-KEY(
  ( math* W/2 (educat* OR teach* OR instruct* OR classroom* OR curricul* OR pedagog* OR student* OR pupil* OR teacher* OR lesson* OR homework OR tutor* OR literacy OR course* OR "word problem*") )
  OR "mathematics learning" OR "math learning" OR "learning mathematics" OR "learning math" OR "mathematical learning"
  OR ( (algebra OR geometry OR calculus OR arithmetic OR fractions OR trigonometry OR "linear algebra") W/3 (student* OR pupil* OR teacher* OR classroom* OR school* OR course* OR teaching OR tutor*) )
  OR "statistics education" OR "statistical literacy" OR "probability education" OR "teaching statistics" OR "STEM education"
)
AND TITLE-ABS-KEY(
  "artificial intelligence" OR "machine learning" OR "deep learning" OR "neural network*"
  OR "intelligent tutor*" OR "adaptive learning" OR "adaptive system*" OR "personalized learning" OR "personalised learning"
  OR "learning analytics" OR "educational data mining" OR "knowledge tracing"
  OR chatgpt OR "large language model*" OR llm OR llms OR "generative AI" OR "generative artificial intelligence"
  OR "GPT-4" OR "GPT-3" OR "GPT-3.5" OR gemini OR copilot OR "conversational agent*" OR chatbot*
  OR "natural language processing" OR "automated assessment" OR "automatic grading" OR "automated feedback"
  OR "recommender system*" OR "AI tutor*" OR "AI assisted" OR "AI based" OR "AI powered"
)
AND PUBYEAR > 2019
```

## Dimensions (título y resumen)

```
("mathematics education" OR "math education" OR "mathematical education" OR "mathematics teaching" OR "teaching mathematics" OR "teaching math" OR "mathematics learning" OR "math learning" OR "learning mathematics" OR "learning math" OR "mathematics instruction" OR "mathematics classroom" OR "mathematics classrooms" OR "mathematics teacher" OR "mathematics teachers" OR "math teachers" OR "mathematics students" OR "math students" OR "mathematics curriculum" OR "mathematical problem solving" OR "math word problems" OR "mathematics tutoring" OR "statistics education" OR "teaching statistics" OR "statistical literacy" OR "algebra students" OR "geometry students" OR "calculus students" OR "calculus course") AND ("artificial intelligence" OR "machine learning" OR "deep learning" OR "neural network" OR "intelligent tutoring" OR "adaptive learning" OR "personalized learning" OR "learning analytics" OR "educational data mining" OR "knowledge tracing" OR ChatGPT OR "large language model" OR "large language models" OR LLM OR LLMs OR "generative AI" OR "generative artificial intelligence" OR GPT-4 OR chatbot OR chatbots OR "conversational agent" OR "natural language processing" OR "automated assessment" OR "automatic grading" OR "automated feedback" OR "recommender system" OR "AI tutor")

```

## OpenAlex (filtro `title_and_abstract.search`)

```
filter=title_and_abstract.search:("mathematics education" OR "math education" OR "mathematical education" OR "mathematics teaching" OR "teaching mathematics" OR "teaching math" OR "mathematics learning" OR "math learning" OR "learning mathematics" OR "learning math" OR "mathematics instruction" OR "mathematics classroom" OR "mathematics teacher" OR "math teacher" OR "mathematics student" OR "math student" OR "mathematics curriculum" OR "mathematical problem solving" OR "math word problem" OR "mathematics tutoring" OR "statistics education" OR "teaching statistics" OR "statistical literacy" OR "algebra student" OR "geometry student" OR "calculus student" OR "calculus course" OR "educación matemática" OR "enseñanza de las matemáticas" OR "enseñanza de la matemática" OR "aprendizaje de las matemáticas" OR "aprendizaje de la matemática" OR "didáctica de la matemática" OR "docentes de matemáticas" OR "profesores de matemáticas" OR "educação matemática" OR "ensino de matemática" OR "aprendizagem matemática" OR "professores de matemática") AND ("artificial intelligence" OR "machine learning" OR "deep learning" OR "neural network" OR "intelligent tutoring" OR "adaptive learning" OR "personalized learning" OR "learning analytics" OR "educational data mining" OR "knowledge tracing" OR chatgpt OR "large language model" OR llm OR "generative ai" OR "generative artificial intelligence" OR "gpt-4" OR chatbot OR "conversational agent" OR "natural language processing" OR "automated assessment" OR "automatic grading" OR "automated feedback" OR "recommender system" OR "ai tutor" OR "inteligencia artificial" OR "inteligência artificial" OR "aprendizaje automático" OR "aprendizado de máquina"),publication_year:2020-2027
resultados=7024
descargados=7024
```

## arXiv (API, campo `abs`)

```
search_query=(abs:"mathematics education" OR abs:"math education" OR abs:"mathematics teaching" OR abs:"teaching mathematics" OR abs:"mathematics learning" OR abs:"math learning" OR abs:"learning mathematics" OR abs:"math tutoring" OR abs:"mathematics tutoring" OR abs:"math students" OR abs:"mathematics students" OR abs:"math teachers" OR abs:"mathematics teachers" OR abs:"math classroom" OR abs:"mathematics classroom" OR abs:"math word problems" OR abs:"statistics education" OR abs:"calculus course" OR abs:"math homework" OR abs:"middle school math" OR abs:"K-12 math") AND (abs:"artificial intelligence" OR abs:"machine learning" OR abs:"deep learning" OR abs:"intelligent tutoring" OR abs:"adaptive learning" OR abs:"learning analytics" OR abs:"knowledge tracing" OR abs:ChatGPT OR abs:"large language model" OR abs:"large language models" OR abs:LLM OR abs:LLMs OR abs:"generative AI" OR abs:GPT-4 OR abs:chatbot OR abs:"conversational agent" OR abs:"automated feedback" OR abs:"automated assessment" OR abs:"automatic grading" OR abs:"AI tutor")
total_api=278
2020+=270
```
