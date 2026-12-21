#!/usr/bin/env bash
# Regenera todas las tablas (resultados/tablas/) y figuras (resultados/figuras/) desde datos/, en orden.
# Uso, desde cualquier carpeta:  bash reproducir.sh        (usa python3; otro intérprete: PYTHON=.venv/bin/python bash reproducir.sh)
# Requisitos: requirements.txt y TeX con latexmk/pdflatex (tikz, standalone, newtxtext). No usa la red.
# Se detiene en el primer script que falle (set -e); 15 y 24 fallan si LaTeX no compila su diagrama.
# No corre la búsqueda ni la unificación (01–04: requieren exportaciones propias de Scopus/Dimensions), ni los pasos que
# necesitan los lotes con resúmenes o los PDF (05, 06, 09, 10, 12–14, 26–30, 32); ver codigo/*/README.md.
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"
export MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1
corre() { echo "== $1"; "$PY" "codigo/$1"; }
# Cribado: acuerdo de la calibración, conteos de A, auditoría de B, validación posterior
corre 2_cribado/07_kappa_calibracion.py
corre 2_cribado/08_unir_P4.py
corre 2_cribado/11_comparar_AB.py
corre 2_cribado/36_validacion.py
# Extracción (Fase B): resumen vs. texto completo
corre 3_extraccion/31_resumen_vs_texto.py
# Análisis. 15 escribe cifras.tex desde cero; 22 le agrega su bloque y debe ir después de 15–21, 31, 33–38 y 36; 24 usa cifras.tex.
for s in 15_prisma 16_concentrados 17_produccion 18_mapa 19_funcion_usuario 20_contingencia 21_colombia \
         33_tematicas 34_asociacion_acm 35_acm_especifica 37_sankey 38_acm_extremos \
         23_anexo_decisiones 25_anexo_scripts 22_cifras_paper 24_diagrama_proceso; do
  corre "4_analisis/$s.py"
done
# Los diagramas los compila LaTeX (15 y 24): si falta alguno, la corrida no es válida.
for f in prisma.pdf proceso.pdf; do
  [ -s "resultados/figuras/$f" ] || { echo "ERROR: falta resultados/figuras/$f (¿falló LaTeX? ver README, Requisitos)" >&2; exit 1; }
done
echo "Listo: $(find resultados/tablas -type f | wc -l | tr -d ' ') tablas y $(find resultados/figuras -type f | wc -l | tr -d ' ') archivos de figuras."
