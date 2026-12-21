# 2. Cribado

`reproducir.sh` corre **07, 08, 11 y 36**, adaptados: leen solo de `datos/` y escriben en `resultados/`. Los demás usan las rutas del proyecto de trabajo y necesitan archivos que no se publican; sus resultados ya están en `datos/cribado/`.

| Script | Qué hace | Qué lee | Qué produce |
|---|---|---|---|
| `04_filtros.py` | **Requiere exportaciones propias de Scopus/Dimensions.** Filtros F1 (tipo), F2 (idioma y año), F3 (título), retiro de los registros sin resumen (E8) y lotes de lectura | `data/clean/corpus_unificado.csv`, `data/raw/` | `para_lectura.csv`, `metadatos.csv`, lotes (no publicados); `embudo.csv`, `excluidos_script.csv` (publicados en `datos/cribado/`, este sin títulos) |
| `05_calibracion.py` | No adaptado. Sortea los 25 registros de la calibración (semilla 20261214) | `data/clean/para_lectura.csv` | `screening/calibracion.txt` y la hoja del autor (publicada sin resúmenes: `datos/cribado/calibracion_autor_decisiones.csv`) |
| `06_validar_codificacion.py` | No adaptado. Valida el formato de un archivo de codificación contra el libro de códigos | un lote de lectura y su CSV de codificación | Errores de formato por pantalla |
| `07_kappa_calibracion.py` | Kappa de Cohen de la calibración entre autor, A y B | `datos/cribado/calibracion_A.csv`, `calibracion_B.csv`, `calibracion_autor_decisiones.csv` | `resultados/tablas/kappa_calibracion.csv`; `resultados/verificacion/calibracion_desacuerdos.csv` |
| `08_unir_P4.py` | Comprueba los ids de la lectura de A y cuenta sus decisiones (la unión y validación de lotes original necesita los lotes, no publicados) | `datos/cribado/A_unido.csv`, `datos/corpus.csv` | `resultados/tablas/conteos_P4.csv` |
| `09_aplicar_correcciones.py` | No adaptado. Aplica las reglas del autor a la lectura de A | `screening/A_unido.csv`, `correcciones_autor.csv`, `duplicados_manual.csv` | `screening/A_corregido.csv` (publicado en `datos/cribado/`) |
| `10_muestra_B.py` | No adaptado. Muestra estratificada para la auditoría de B (semilla 20261214) | `screening/A_corregido.csv`, `data/clean/para_lectura.csv` | lotes de B (no publicados) y `B_muestra_estratos.csv` (publicado) |
| `11_comparar_AB.py` | Compara A y B: cruce por estrato, desacuerdos E9 y no E9, regla DD | `datos/cribado/A_corregido.csv`, `B_unido.csv`, `B_muestra_estratos.csv`, `B_muestra2_estratos.csv` | `resultados/tablas/auditoria_P5.csv`; `resultados/verificacion/desacuerdos.csv`, `desacuerdos_E9.csv`, `dudoso_tras_dos_revisores.csv` |
| `12_muestra_B2.py` | No adaptado. Ampliación dirigida de la auditoría de B | `screening/A_corregido.csv`, `data/clean/para_lectura.csv` | lotes B_06–B_08 (no publicados) y `B_muestra2_estratos.csv` (publicado) |
| `13_finalizar.py` | No adaptado. Aplica las reglas de resolución y escribe el estado final y el núcleo | `screening/A_corregido.csv`, lotes de B, `resolucion_autor.csv`, `data/clean/metadatos.csv`, `para_lectura.csv` | `estado_final.csv` (publicado) e `incluidos_final.csv` (consolidado en `datos/corpus.csv`) |
| `14_hoja_resolucion.py` | No adaptado. Hoja de desacuerdos con resúmenes para el autor | `screening/desacuerdos.csv`, `data/clean/corpus_unificado.csv` | `desacuerdos_con_resumen.csv` (no publicado); la resolución está en `datos/cribado/resolucion_autor.csv` |
| `36_validacion.py` | Validación posterior: kappa del autor (a ciegas) frente a la decisión final, IC bootstrap (semilla 20261218) | `datos/cribado/validacion_autor_decisiones.csv`, `estado_final.csv` | `resultados/tablas/validacion.csv`, `validacion_resumen.csv` |

`resultados/verificacion/` contiene archivos que ya están en `datos/cribado/`: se regeneran para comprobar que coinciden byte a byte.
