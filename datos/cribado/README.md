# datos/cribado

Archivos de la selección de estudios: lecturas de los revisores, calibración, auditoría, reglas y resoluciones del autor, y estado final de cada registro. Cada registro se identifica por su `rid`, que es la clave de `datos/corpus.csv`. Ningún archivo lleva títulos ni resúmenes. Los códigos (`decision`, `codigo`, nivel, subrama, etc.) se definen en `docs/2_protocolo.md`.

| Archivo | Filas | Contenido |
|---|---:|---|
| `reporte_unificacion.txt` | — | Registros por base y duplicados eliminados al unificar (script 03) |
| `embudo.csv` | 6 | Conteos del embudo: búsqueda, únicos, F1, F2, F3 y corpus |
| `excluidos_script.csv` | 9 083 | Registros que sacaron los filtros por script, con el filtro y el motivo |
| `calibracion_A.csv`, `calibracion_B.csv` | 25 c/u | Decisión y codificación de los revisores A y B en la calibración |
| `calibracion_B_notas.csv` | 6 | Notas `regla_discutible` de B en la calibración |
| `calibracion_autor_decisiones.csv` | 25 | Decisión del autor antes y después de discutir los desacuerdos |
| `calibracion_desacuerdos.csv` | 17 | Desacuerdos de la calibración |
| `A_unido.csv` | 2 546 | Lectura del revisor A (Claude Haiku) de todo el corpus |
| `correcciones_autor.csv` | 31 | Reglas del autor aplicadas a la lectura de A (E9, diseño `ne`, E7) |
| `duplicados_manual.csv` | 3 | Duplicados detectados en la lectura |
| `A_corregido.csv` | 2 546 | Lectura de A con las correcciones y los duplicados |
| `B_muestra_estratos.csv`, `B_muestra2_estratos.csv` | 609 y 326 | Estratos de la auditoría de B y de su ampliación |
| `B_unido.csv` | 935 | Lectura del revisor B (Claude Sonnet), sin ver las decisiones de A, con el lote |
| `B_notas_unido.csv` | 58 | Notas `regla_discutible` de B |
| `desacuerdos_E9.csv` | 132 | Desacuerdos A–B explicados por E9 (se resuelven a favor de B) |
| `desacuerdos.csv` | 26 | Desacuerdos A–B no explicados por E9, que resolvió el autor |
| `resolucion_autor.csv` | 26 | Resolución del autor: qué revisor gana en cada desacuerdo |
| `dudoso_tras_dos_revisores.csv` | 40 | Registros dudosos tras A y B (código DD, excluidos) |
| `estado_final.csv` | 2 546 | Estado final de cada registro (incluir, excluir, DD, duplicado), código y vía de la decisión |
| `validacion_autor_decisiones.csv` | 40 | Decisiones del autor, a ciegas, en la validación posterior |
| `correcciones_pais.csv` | 1 | Anotación del autor: corrección de país (R09848) |
| `correcciones_tipo_colombia.csv` | 3 | Anotación del autor: corrección del tipo de trabajo de excluidos colombianos |
| `correcciones_institucion.csv` | 1 | Anotación del autor: institución y ciudad de R05515, verificadas en el artículo |

## Anotaciones del autor

Son correcciones manuales que el autor hizo sobre datos o reglas, cada una con su motivo. Se publican porque cambian cifras del paper, para que se puedan revisar y para que los scripts den las mismas salidas. Ningún script las genera: las leen `21_colombia.py` y, en el caso de `correcciones_pais.csv`, también `comun_p6.paises_finales()` y `18_mapa.py`.

- **`correcciones_pais.csv`** (`rid, pais_original, pais_corregido, motivo`). R09848 sale de Colombia. OpenAlex emparejaba la afiliación ambigua «Universidad de Córdoba» con Colombia y con España, y corresponde a España.
- **`correcciones_tipo_colombia.csv`** (`rid, tipo_regla, tipo_corregido, motivo`). El tipo de trabajo de los colombianos excluidos se asigna con una regla de palabras clave sobre la columna «aborda». El autor corrigió 3 asignaciones: R10156 y R10157 pasan de caso a revisión, y R11049 pasa de revisión a ensayo. `21_colombia.py` comprueba que la regla daba el `tipo_regla` anotado antes de corregirlo.
- **`correcciones_institucion.csv`** (`rid, institucion, ciudad, pais, verificacion`).
  - R05515 no está en OpenAlex. En el proyecto de trabajo su institución salía de la exportación de Scopus, que no se publica.
  - El autor verificó la afiliación en el propio artículo, no en la exportación: DOI 10.1109/access.2020.2973026, de acceso abierto, IEEE Xplore 8990106. Los dos autores declaran el Department of Computer and Decision Sciences de la National University of Colombia at Medellín.
  - `21_colombia.py` la aplica solo a registros sin institución, con la vía `anotacion_autor`. El identificador ROR se toma de la caché por el nombre de la institución, y las coordenadas son las de la sede de Medellín.
  - Con esta anotación, las cifras de Colombia coinciden con las del proyecto de trabajo: 19 registros con institución, 2 en Medellín y 16 instituciones distintas.
