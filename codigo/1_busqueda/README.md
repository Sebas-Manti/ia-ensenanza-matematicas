# 1. Búsqueda y unificación

> **Requieren exportaciones propias de Scopus/Dimensions.** Estos scripts documentan cómo se armó el corpus, pero `reproducir.sh` no los corre: las exportaciones de Scopus y Dimensions no se publican (licencia; ver `docs/exclusiones.md`). Sus resultados están en `datos/`. Usan las rutas del proyecto de trabajo (`data/raw/`, `data/clean/`).

| Script | Qué hace | Qué lee | Qué produce |
|---|---|---|---|
| `01_descarga_openalex.py` | Descarga de la API de OpenAlex los trabajos que cumplen la ecuación (título y resumen, 2020–2027) | API de OpenAlex (red) | `data/raw/openalex/*.jsonl.gz`, `*_plano.csv`, `*_query.txt`. La descarga del 9-dic-2026 se publica en `datos/openalex/` |
| `02_descarga_arxiv.py` | Descarga de la API de arXiv los preprints que cumplen la ecuación, desde 2020 | API de arXiv (red) | `data/raw/arxiv/*.csv` y `*_query.txt`. Solo se publica la consulta: `datos/busqueda/` |
| `03_unificar.py` | Une las cuatro bases y elimina duplicados por DOI y por título normalizado + año | `data/raw/{scopus,dimensions,openalex,arxiv}/` | `data/clean/corpus_unificado.csv` (no se publica: lleva resúmenes de Scopus/Dimensions) y `reporte_unificacion.txt` (publicado en `datos/cribado/`) |

El script 04 (filtros F1–F3 y E8) está en `2_cribado/` y tiene la misma restricción.
