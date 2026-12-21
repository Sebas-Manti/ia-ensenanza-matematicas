# 6. Reproducibilidad

Prueba del 20-dic-2026, después de los ajustes finales (anotación de la institución de R05515, identificadores en lugar de títulos faltantes y semilla del ACM):

- Se usó una copia de la carpeta sin `resultados/`, un entorno virtual nuevo con Python 3.12.0 y `requirements.txt`, variables de entorno vacías; los scripts no usan la red.
- `bash reproducir.sh` terminó sin errores: 82 tablas y 11 archivos de figuras.
- Las salidas se compararon por SHA-256 con las del proyecto de trabajo (`revision-IA-mat-v2/outputs/`), que se verificaron el 20-dic en Claude Science.
- Una segunda corrida seguida dio las 82 tablas y `fig_acm.pdf` idénticas byte a byte. Las demás figuras solo cambian en la fecha de creación del PDF.

## Verificación en Claude Science (20-dic-2026)

Un revisor corrió una copia limpia de este repositorio, con `resultados/` vacío, en la máquina virtual de Claude Science, que tiene acceso a la red limitado a una lista de sitios permitidos.

- Usó a propósito versiones de las librerías distintas de las de `requirements.txt`: Python 3.10.12, numpy 2.2.6, pandas 2.3.3, matplotlib 3.10.9, scipy 1.15.3, prince 0.22.2, adjustText 1.4.0 y geopandas 1.1.4.
- Resultado: las 82 tablas son idénticas byte a byte a las de `resultados/tablas/`, y `cifras.tex` es idéntico al del proyecto de trabajo. La última corrida, sobre la versión publicada (Discusión, licencias y correos retirados incluidos), da lo mismo con 1 897 macros; como la máquina virtual no tiene `newtx`, se usó un `newtxtext.sty` vacío, que solo cambia la fuente de los diagramas.
- Frente a `outputs/tablas/` del proyecto, 71 de 77 tablas son iguales. Las 6 que difieren son las esperadas, descritas abajo.
- Las figuras PDF difieren en bytes por la versión de matplotlib.
- Hallazgo: la máquina virtual no tenía `newtxtext.sty`, así que el diagrama del proceso no compiló y aun así `reproducir.sh` terminó con código 0. Desde entonces `15_prisma.py` y `24_diagrama_proceso.py` terminan con error si LaTeX falla, y `reproducir.sh` comprueba al final que existan `prisma.pdf` y `proceso.pdf`.

## Después de quitar los correos (21-dic-2026)

Se reemplazaron por «[correo]» las direcciones de correo de `datos/openalex/`: 244 apariciones en 51 registros de la descarga completa y 109 en la tabla plana. `reproducir.sh` en una copia limpia dio las 82 tablas, `resultados/verificacion/` y `fig_acm.pdf` idénticos a los anteriores, y `cifras.tex` idéntico al del proyecto de trabajo.

## Tablas: 76 de 82 idénticas byte a byte

`cifras.tex` es idéntico: las 1 897 cifras del paper coinciden con las del proyecto de trabajo. Las 6 tablas que difieren son las que listan artículos y la del anexo de scripts:

| Tabla | Qué cambia | Por qué |
|---|---|---|
| `colombia.csv`, `colombia.tex` | Autores (8 filas) y revista (2) con la grafía de OpenAlex. R05515 aparece con su DOI en lugar del título, sin revista y con `via_institucion = anotacion_autor` en lugar de `scopus` | Título, autores y revista vienen solo de OpenAlex, y R05515 no está en OpenAlex. Su institución y su ciudad (Universidad Nacional de Colombia, Medellín) vienen de `datos/cribado/correcciones_institucion.csv`, una anotación del autor verificada en el propio artículo |
| `colombia_exclusion_detalle.csv` | R05515 con su DOI en lugar del título | No está en OpenAlex |
| `acm_extremos_ejemplos.csv`, `acm_extremos.tex` | 5 ejemplos con DOI (o EID de Scopus) en lugar del título breve, y 1 título en mayúsculas | Títulos de OpenAlex. Los registros que no están allí se muestran por su DOI. R05334 no tiene DOI, ID de OpenAlex ni de arXiv, así que se muestra su EID de Scopus |
| `anexo_scripts.tex` | Rutas `../codigo/<etapa>/` y número de líneas | Los scripts se adaptaron a la estructura pública. Este anexo ya no está en el paper |

`resultados/verificacion/` (desacuerdos de calibración, desacuerdos A–B, E9 y DD) coincide byte a byte con `datos/cribado/`.

## Figuras

- `prisma.tex` y `proceso.tex`: solo cambia la línea `\input{../tablas/cifras.tex}`, por la nueva ubicación de las macros.
- `prisma.pdf`, `proceso.pdf`, `fig_produccion.pdf`, `fig_mapa_paises.pdf`, `fig_mapa_colombia.pdf`, `fig_funcion_usuario.pdf`, `fig_sankey_funcion.pdf` y `fig_acm_cc.pdf`: idénticos salvo la fecha de creación y el identificador del PDF.
- `fig_acm.pdf`: la posición de las etiquetas difiere de la del proyecto de trabajo, pero ahora es reproducible.
  - La causa: `adjust_text` corta por tiempo (1 s) si no recibe `iter_lim`, así que el resultado dependía de la velocidad de la máquina.
  - `35_acm_especifica.py` fija la semilla de numpy antes de cada `adjust_text` (`np.random.seed(20261214)`), da `iter_lim` a las dos llamadas (1 000 y 1 500) y guarda el PDF sin fecha.
  - Tres corridas seguidas de 35 y dos de `reproducir.sh` dieron el mismo SHA-256.
  - Las coordenadas y las tablas del ACM no cambian.
  - Desde el 21-dic-2026 la figura ya no usa adjustText: las etiquetas tienen posiciones fijas en el script. Dos corridas de `reproducir.sh` dan el mismo SHA-256 de `fig_acm.pdf`, y las 82 tablas y `cifras.tex` no cambian; en `anexo_scripts.tex` solo cambia el número de líneas de 35.

## Paper

`paper/main.tex` lee de `../resultados/` y `paper/main.pdf` se compiló en este repositorio, después de `reproducir.sh`, con `latexmk -pdf main.tex`. Tiene 35 páginas, sin errores ni referencias indefinidas. Sus cifras son las mismas del PDF del proyecto de trabajo, porque `cifras.tex` es idéntico. Solo cambian la posición de las etiquetas del ACM y, en la tabla de ejemplos del ACM, los títulos que faltan en OpenAlex.
