# 4. Análisis

Todos adaptados: leen solo de `datos/` (y 23, de `docs/3_decisiones.md`) y escriben en `resultados/tablas/` y `resultados/figuras/`. Las rutas salen de `comun_p6.py`. `reproducir.sh` los corre en este orden: 15, 16, 17, 18, 19, 20, 21, 33, 34, 35, 37, 38, 23, 25, 22, 24.

| Script | Qué hace | Qué lee | Qué produce |
|---|---|---|---|
| `comun_p6.py` | Utilidades: rutas, corpus y núcleo (desde `datos/corpus.csv`), países finales, título o identificador (`titulo_o_id`: DOI, ID de OpenAlex, de arXiv o EID si falta el título de OpenAlex), etiquetas, tablas LaTeX, estilo de figuras | `datos/corpus.csv`, `datos/cribado/estado_final.csv`, `correcciones_pais.csv`, `datos/extraccion/paises_completados.csv` | — |
| `15_prisma.py` | Cifras del PRISMA y diagrama. Termina con error si LaTeX no compila el diagrama (p. ej., falta `newtxtext.sty`) | `datos/cribado/reporte_unificacion.txt`, `embudo.csv`, `estado_final.csv`, núcleo | `tablas/cifras.tex` (desde cero), `figuras/prisma.{tex,pdf}` |
| `16_concentrados.py` | Concentrados del núcleo por nivel, subrama, área, contenido, función, método, usuario y tipo de IA | núcleo | `tablas/concentrado_*.{csv,tex}` |
| `17_produccion.py` | Producción por año y periodo, corpus y núcleo | corpus, núcleo | `figuras/fig_produccion.pdf`, `tablas/produccion_{anio,periodo}.*` |
| `18_mapa.py` | Países de afiliación (conteo completo) y mapa. El paso que completaba países `ne` desde Scopus/Dimensions **requiere exportaciones propias de Scopus/Dimensions**; aquí se lee su resultado | corpus, núcleo, `datos/extraccion/paises_completados.csv`, `datos/geo/` | `figuras/fig_mapa_paises.pdf`, `tablas/paises.{csv,tex}` |
| `19_funcion_usuario.py` | Función × usuario en cuatro categorías | núcleo | `figuras/fig_funcion_usuario.pdf`, `tablas/funcion_usuario.*`, `funcion_tipo_dato.*` |
| `20_contingencia.py` | Nivel, método y área por función | núcleo | `tablas/contingencia_*_funcion.*` |
| `21_colombia.py` | Registros con afiliación colombiana: institución y ciudad (ROR), resumen y mapa. Instituciones desde OpenAlex (la búsqueda en Scopus/Dimensions **requiere exportaciones propias**) y, para registros sin institución, desde la anotación del autor `correcciones_institucion.csv` (vía `anotacion_autor`); ROR solo desde la caché, sin red. Título o identificador | corpus, núcleo, `datos/corpus.csv`, `datos/openalex/*.jsonl.gz`, `datos/extraccion/ror_colombia.json`, `colombia_aborda.csv`, `datos/cribado/correcciones_*`, `datos/geo/` | `tablas/colombia*.{csv,tex}`, `figuras/fig_mapa_colombia.pdf` |
| `33_tematicas.py` | Resultados por temática (área × función-usuario) | núcleo, `datos/extraccion/R_unido.csv` | `tablas/tematicas.{csv,tex}` |
| `34_asociacion_acm.py` | Chi cuadrado (Monte Carlo) con Holm y V de Cramér; ACM de casos completos | núcleo, `R_unido.csv` | `tablas/asociacion.*`, `acm_cc_*`, `figuras/fig_acm_cc.pdf` |
| `35_acm_especifica.py` | ACM específica con los 705. La figura usa posiciones fijas de etiqueta (`POS_A`, `POS_B`) y se guarda sin fecha, así que es reproducible | núcleo, `R_unido.csv` | `tablas/acm_{inercia,contribuciones,suplementarias,pasivas,individuos}.*`, `figuras/fig_acm.pdf` |
| `37_sankey.py` | Sankey usuario → función → método o uso evaluativo | núcleo | `figuras/fig_sankey_funcion.pdf`, `tablas/sankey_flujos.csv` |
| `38_acm_extremos.py` | Categorías alejadas y pasivas raras del ACM, perfiles y ejemplos (título breve o identificador) | núcleo, `R_unido.csv`, `tablas/acm_*` (de 35) | `tablas/acm_{desviaciones,extremos,extremos_perfil,extremos_ejemplos,polos}.*` |
| `23_anexo_decisiones.py` | Tabla del anexo de decisiones | `docs/3_decisiones.md` | `tablas/anexo_decisiones.tex` |
| `25_anexo_scripts.py` | Anexo con el código de los scripts 03–38 | `codigo/*/*.py` | `tablas/anexo_scripts.tex` |
| `22_cifras_paper.py` | Macros del artículo (bloque añadido a `cifras.tex`) y tablas complementarias | `datos/cribado/`, `datos/extraccion/`, `datos/openalex/openalex_oa_nucleo.json`, `datos/busqueda/`, las tablas de 07, 11, 15–21, 31, 33–38 y 36 | `tablas/cifras.tex`, `tablas/paper_*.tex` |
| `24_diagrama_proceso.py` | Diagrama del proceso de selección. Termina con error si LaTeX no compila el diagrama (p. ej., falta `newtxtext.sty`) | `tablas/cifras.tex` | `figuras/proceso.{tex,pdf}` |

**Corpus y núcleo** se leen de `datos/corpus.csv`: el título y la revista son los de OpenAlex (vacíos si el registro no está en OpenAlex).
