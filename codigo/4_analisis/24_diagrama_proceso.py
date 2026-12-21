"""P8.4 (plan v3). Diagrama de flujo del PROCESO de selección (distinto del PRISMA): quién decidió qué, en qué orden y con qué n.
Filtros por script -> calibración (uno de los autores, A y B) -> revisor A (Haiku) y reglas de los autores -> auditoría de B (muestra + ampliación dirigida)
-> regla E9 -> regla DD -> resolución de los autores -> núcleo. La calibración se dibuja antes del cribado de A porque ocurrió antes (LOG.md, P3).
Todas las cifras son macros de outputs/cifras.tex (scripts 15 y 22): correr después de ellos.
Salidas: outputs/proceso.tex (TikZ, standalone) y outputs/proceso.pdf."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
import re, sys, subprocess
from comun_p6 import *
F = r"""% Generado por scripts/24_diagrama_proceso.py. Compilar con: latexmk -pdf proceso.tex
\documentclass[tikz,border=6pt]{standalone}
\usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\usepackage{newtxtext}
\usetikzlibrary{positioning,arrows.meta}
\input{../tablas/cifras.tex}
\begin{document}
\begin{tikzpicture}[font=\footnotesize, node distance=0.75cm,
 paso/.style={draw,rounded corners=1.5pt,align=center,text width=6.2cm,inner sep=4pt,fill=white},
 quien/.style={draw,align=center,text width=2.3cm,inner sep=3pt,fill=black!10,font=\scriptsize\bfseries},
 lado/.style={draw,rounded corners=1.5pt,align=left,text width=6.6cm,inner sep=4pt,fill=black!3,font=\scriptsize},
 fin/.style={draw=black,very thick,rounded corners=1.5pt,align=center,text width=6.2cm,inner sep=4pt,fill=black!8},
 flecha/.style={-{Latex[length=2.2mm]},thin}]
\node[paso] (s1) {\textbf{1. Filtros por script} (03--04)\\ \CifUnicos{} únicos $\rightarrow$ F1 \CifTrasFUno{} $\rightarrow$ F2 \CifTrasFDos{} $\rightarrow$ F3 \CifTrasFTres\\ E8 sin resumen: $-$\CifEOchoScript\\ \textbf{Corpus: \CifCorpus}};
\node[quien,left=0.4cm of s1] {Script};
\node[paso,below=of s1] (s2) {\textbf{2. Calibración} (05, 07)\\ \CifCalN{} registros al azar leídos por separado\\ $\kappa$ (uno de los autores): A $=\CifKappaCalAutorA$; B $=\CifKappaCalAutorB$\\ $\kappa$ A--B $=\CifKappaCalAB$};
\node[quien,left=0.4cm of s2] {Uno de los autores,\\ A y B (Sonnet)};
\node[lado,right=0.6cm of s2] (l2) {Los \CifCalDesac{} desacuerdos sobre incluir dan las reglas de las versiones 2.6 y 2.7 del protocolo. La calibración no se repitió.};
\node[paso,below=of s2] (s3) {\textbf{3. Cribado y codificación} (08)\\ \CifCorpus{} resúmenes, \CifLotesA{} lotes, protocolo 2.7\\ incluir \CifAInc{} · excluir \CifAExc{} · dudoso \CifADud};
\node[quien,left=0.4cm of s3] {Revisor A\\ (Haiku)};
\node[paso,below=of s3] (s4) {\textbf{4. Reglas de los autores} (09; protocolo 2.8)\\ incluir \CifACorInc{} · excluir \CifACorExc{} · dudoso \CifACorDud\\ duplicados \CifDuplicadosLectura};
\node[quien,left=0.4cm of s4] {Autores};
\node[lado,right=0.6cm of s4] (l4) {E9 para encuestas o autorreportes de uso sin tarea matemática; diseño admite \emph{no especifica}; duplicados y tipos documentales fuera.};
\node[paso,below=of s4] (s5) {\textbf{5. Auditoría} (10--12; protocolo 2.8, sin ver a A)\\ Muestra estratificada: \CifBMuestra{} (\CifBDud{} dudosos, \CifBInc{} incluidos, \CifBExc{} excluidos)\\ $\kappa=\CifKappaAud$ ($n=\CifKappaAudN$)\\ Ampliación dirigida: \CifBAmp{} incluidos de A con diseño encuesta, cualitativo, mixto o no especificado\\ $\kappa=\CifKappaAmp$ ($n=\CifKappaAmpN$) \quad Total leído por B: \CifBTotal};
\node[quien,left=0.4cm of s5] {Revisor B\\ (Sonnet)};
\node[lado,right=0.6cm of s5] (l5) {Sin segunda lectura: \CifViaSinReleer{} incluidos de A (experimental, cuasi, diseño evaluado o evaluación de sistema) y \CifExcSinAuditar{} excluidos de A.\\[2pt] Dudosos de A: B incluye \CifBDudInc, excluye \CifBDudExc{} y duda en \CifBDudDud.};
\node[paso,below=of s5] (s6) {\textbf{6. Regla E9} (13)\\ \CifDesacENueve{} desacuerdos (A incluye, B excluye por E9) $\rightarrow$ gana B};
\node[quien,left=0.4cm of s6] {Regla de los autores};
\node[paso,below=of s6] (s7) {\textbf{7. Regla DD} (13)\\ Dudosos tras los dos revisores: \CifDD{} $\rightarrow$ excluidos\\ (\CifBDudDud{} dudosos en A y B; \CifDDInc{} incluidos por A, dudosos en B)};
\node[quien,left=0.4cm of s7] {Regla de los autores};
\node[paso,below=of s7] (s8) {\textbf{8. Resolución} (14, 13)\\ \CifDesacAutor{} desacuerdos restantes, con el resumen a la vista\\ gana A: \CifGanaA{} · gana B: \CifGanaB};
\node[quien,left=0.4cm of s8] {Autores};
\node[fin,below=of s8] (s9) {\textbf{Núcleo: \CifNucleo}\\ A y B incluyen \CifViaAB{} · A sin segunda lectura \CifViaSinReleer\\ B resuelve un dudoso \CifViaDudoso{} · A gana en la resolución \CifViaAutor};
\node[lado,right=0.6cm of s9] (l9) {Del corpus salen \CifExcluidosLectura{} excluidos, \CifDD{} por la regla DD y \CifDuplicadosLectura{} duplicados.};
\foreach \a/\b in {s1/s2,s2/s3,s3/s4,s4/s5,s5/s6,s6/s7,s7/s8,s8/s9}{\draw[flecha] (\a) -- (\b);}
\foreach \a/\b in {s2/l2,s4/l4,s5/l5,s9/l9}{\draw[flecha] (\a) -- (\b);}
\end{tikzpicture}
\end{document}
"""
(FIG / "proceso.tex").write_text(F, encoding="utf-8")
# Si latexmk falla (p. ej., falta newtxtext.sty, tikz o standalone), el script termina con error y reproducir.sh se detiene.
# Se borra antes el PDF anterior para que un fallo no deje una figura vieja que parezca nueva.
(FIG / "proceso.pdf").unlink(missing_ok=True)
try:
    r = subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "proceso.tex"], cwd=FIG, capture_output=True, text=True)
except FileNotFoundError:
    sys.exit("ERROR: no se encontró latexmk. Instale una distribución de TeX (ver README, Requisitos).")
subprocess.run(["latexmk", "-c", "proceso.tex"], cwd=FIG, capture_output=True)  # borra auxiliares (deja proceso.pdf)
if r.returncode != 0 or not (FIG / "proceso.pdf").exists():
    print(r.stdout[-1500:], r.stderr[-500:], sep="\n", file=sys.stderr)
    falta = sorted(set(re.findall(r"File `([^']+)' not found", r.stdout)))
    sys.exit(f"ERROR: latexmk no pudo compilar proceso.tex (código {r.returncode})" + (f"; falta: {', '.join(falta)}" if falta else "") + ". Ver README, Requisitos.")
print("latexmk: ok")
