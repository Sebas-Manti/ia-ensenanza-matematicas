# 3. Extracción (Fase B)

`reproducir.sh` corre solo **31**, adaptado. Los demás necesitan resúmenes que no son de OpenAlex, los PDF o los textos extraídos, que no se publican; usan las rutas del proyecto de trabajo y sus resultados están en `datos/extraccion/`.

| Script | Qué hace | Qué lee | Qué produce |
|---|---|---|---|
| `26_lotes_fase_b.py` | No adaptado. Lotes de resúmenes del núcleo y de los registros colombianos para la extracción | `data/clean/incluidos_final.csv`, `para_lectura.csv`, `outputs/tablas/colombia.csv` | `screening/lotes_R/` (no publicado) |
| `27_validar_fase_b.py` | No adaptado. Valida ids y etiquetas de la extracción y une los lotes | `screening/R/`, `screening/T/`, `screening/R_sonnet67.csv` | `R_unido.csv`, `T_unido.csv`, `S_unido.csv` (publicados en `datos/extraccion/`) |
| `28_muestra_texto.py` | No adaptado. Muestra estratificada de acceso abierto (semilla 20261217) y descarga de los PDF | `data/clean/corpus_unificado.csv`, `incluidos_final.csv`, OpenAlex, red | PDF (no publicados) y `texto_completo_estado.csv` (publicado, con la URL de cada PDF) |
| `29_extraer_texto.py` | No adaptado. Extrae método y resultados de cada PDF con pypdf | los PDF | textos (no publicados) y `texto_extraccion.csv` (publicado) |
| `30_lotes_texto.py` | No adaptado. Reparte los textos en lotes para los agentes | `data/clean/texto/` | `screening/lotes_T/` (no publicado) |
| `31_resumen_vs_texto.py` | Compara la extracción por fuente (resumen vs. texto, ambos Sonnet) y por modelo (Haiku vs. Sonnet) | `datos/extraccion/R_unido.csv`, `S_unido.csv`, `T_unido.csv` | `resultados/tablas/resumen_vs_texto.{csv,tex}` |
| `32_lote_resumen_sonnet.py` | No adaptado. Lote con los 67 resúmenes de la muestra para la relectura con Sonnet | `data/clean/para_lectura.csv`, `data/clean/texto/` | `screening/lotes_R/S67.txt` (no publicado) |
