"""P6.1. Cifras del PRISMA -> outputs/cifras.tex (macros) y diagrama -> outputs/prisma.tex (TikZ, standalone) y prisma.pdf.
Toda cifra sale de archivos generados por script: reporte_unificacion.txt, embudo.csv, estado_final.csv, incluidos_final.csv.
Niveles (plan v3): corpus = registros leídos (pasan F1–F3 con resumen; CifCorpus) y núcleo = incluidos tras la lectura (CifNucleo)."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
import re, sys, ast, csv, collections, subprocess
from comun_p6 import *
txt = (CRIB / "reporte_unificacion.txt").read_text(encoding="utf-8")
bases = ast.literal_eval(re.search(r"Registros brutos: (\d+)\s+(\{.*?\})", txt).group(2))
bruto = int(re.search(r"Registros brutos: (\d+)", txt).group(1))
emb = {r["etapa"]: int(r["n"]) for r in leer(CRIB / "embudo.csv")}
est = leer(CRIB / "estado_final.csv")
inc = nucleo()
cod = collections.Counter(r["codigo"] for r in est if r["estado"] == "excluir")
nlec = len(est)
assert nlec == emb["con_resumen"] and sum(bases.values()) == bruto == emb["busqueda"]
dup = emb["busqueda"] - emb["sin_duplicados"]
nivel = collections.Counter(v for r in inc for v in valores(r, "nivel"))
M = {"CifBusqueda": bruto, "CifScopus": bases["scopus"], "CifDimensions": bases["dimensions"], "CifOpenalex": bases["openalex"], "CifArxiv": bases["arxiv"],
     "CifDuplicados": dup, "CifUnicos": emb["sin_duplicados"], "CifFUno": emb["sin_duplicados"] - emb["F1_tipo"], "CifTrasFUno": emb["F1_tipo"],
     "CifFDos": emb["F1_tipo"] - emb["F2_idioma_anio"], "CifTrasFDos": emb["F2_idioma_anio"],
     "CifFTres": emb["F2_idioma_anio"] - emb["F3_titulo"], "CifTrasFTres": emb["F3_titulo"],
     "CifEOchoScript": emb["F3_titulo"] - emb["con_resumen"], "CifLeidos": nlec,
     "CifExcluidosLectura": sum(cod.values()), "CifDD": sum(r["estado"] == "DD" for r in est),
     "CifDuplicadosLectura": sum(r["estado"] == "duplicado" for r in est), "CifCorpus": nlec, "CifNucleo": len(inc)}
assert M["CifExcluidosLectura"] + M["CifDD"] + M["CifDuplicadosLectura"] + M["CifNucleo"] == nlec
pal = {"1": "Uno", "2": "Dos", "3": "Tres", "4": "Cuatro", "5": "Cinco", "6": "Seis", "7": "Siete", "8": "Ocho", "9": "Nueve"}
for k in range(1, 10): M["CifE" + pal[str(k)]] = cod.get(f"E{k}", 0)
for k, nom in (("preescolar", "NivPre"), ("primaria", "NivPri"), ("secundaria", "NivSec"), ("media", "NivMed"), ("tecnico_tecnologico", "NivTec"),
               ("universitario", "NivUni"), ("posgrado", "NivPos"), ("varios", "NivVar"), ("ne", "NivNe")):
    M["Cif" + nom] = nivel.get(k, 0)
(TAB / "cifras.tex").write_text("% Generado por scripts/15_prisma.py. No editar a mano.\n" +
    "".join(f"\\newcommand{{\\{k}}}{{{miles(v)}}}\n" for k, v in M.items()), encoding="utf-8")
F = r"""% Generado por scripts/15_prisma.py (diagrama PRISMA 2020 adaptado). Compilar con: latexmk -pdf prisma.tex
\documentclass[tikz,border=6pt]{standalone}
\usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\usepackage{newtxtext}
\usetikzlibrary{positioning,arrows.meta,calc,fit,backgrounds}
\input{../tablas/cifras.tex}
\begin{document}
\begin{tikzpicture}[font=\footnotesize,
 caja/.style={draw,rounded corners=1.5pt,align=center,text width=6.4cm,inner sep=4pt,minimum height=0.9cm,fill=white},
 lado/.style={draw,rounded corners=1.5pt,align=left,text width=7.4cm,inner sep=4pt,minimum height=0.9cm,fill=white},
 nucleo/.style={draw=black,very thick,rounded corners=1.5pt,align=center,text width=6.4cm,inner sep=4pt,fill=black!8},
 etapa/.style={draw,align=center,text width=1.7cm,inner sep=3pt,fill=black!10,font=\footnotesize\bfseries},
 flecha/.style={-{Latex[length=2.2mm]},thin}]
\node[caja] (b1) at (0,0) {\textbf{Registros identificados en cuatro bases}\\ Scopus \CifScopus; Dimensions \CifDimensions;\\ OpenAlex \CifOpenalex; arXiv \CifArxiv\\ Total: \CifBusqueda};
\node[lado,right=1cm of b1] (e1) {Duplicados eliminados: \CifDuplicados};
\node[caja,below=0.9cm of b1] (b2) {Trabajos únicos: \CifUnicos};
\node[lado,right=1cm of b2] (e2) {\textbf{F1.} Tipo documental distinto de artículo o preprint (actas, capítulos, tesis, reseñas, editoriales): \CifFUno};
\node[caja,below=0.9cm of b2] (b3) {Artículos y preprints: \CifTrasFUno};
\node[lado,right=1cm of b3] (e3) {\textbf{F2.} Idioma distinto de inglés, español o portugués, o año anterior a 2020: \CifFDos};
\node[caja,below=0.9cm of b3] (b4) {Tras F2: \CifTrasFDos};
\node[lado,right=1cm of b4] (e4) {\textbf{F3.} Título sin término de IA o sin término matemático: \CifFTres};
\node[caja,below=0.9cm of b4] (b5) {Tras F3: \CifTrasFTres};
\node[lado,right=1cm of b5] (e5) {\textbf{E8.} Sin resumen recuperable (por script): \CifEOchoScript};
\node[nucleo,below=2.9cm of b5] (b6) {\textbf{Corpus: leídos por los revisores}\\ \CifCorpus};
\node[lado,right=1cm of b6,text width=7.4cm] (e6) {\textbf{Excluidos en la lectura: \CifExcluidosLectura}\\
 E1 sin IA o IA tangencial: \CifEUno\\ E2 no es matemática o sin resultados propios: \CifEDos\\ E3 no educativo: \CifETres\\
 E4 sin datos originales: \CifECuatro\\ E5 evaluación de IA sin tarea educativa: \CifECinco\\ E6 analítica sin uso para enseñar o evaluar: \CifESeis\\
 E7 retractado, errata o fuera de tipo documental: \CifESiete\\ E8 sin resumen (lectura): \CifEOcho\\ E9 percepción o autorreporte sin tarea: \CifENueve\\[2pt]
 \textbf{Dudosos tras dos revisores (DD): \CifDD}\\ \textbf{Duplicados detectados en la lectura: \CifDuplicadosLectura}};
\node[nucleo,below=2.8cm of b6] (b7) {\textbf{Núcleo: incluidos tras la lectura}\\ \CifNucleo};
\node[lado,right=1cm of b7,text width=7.4cm] (n1) {\textbf{Clasificación por nivel educativo} (solo clasifica, no excluye)\\
 Preescolar \CifNivPre; primaria \CifNivPri; secundaria \CifNivSec; media \CifNivMed;\\ técnico y tecnológico \CifNivTec; universitario \CifNivUni; posgrado \CifNivPos;\\ varios \CifNivVar; no especifica \CifNivNe\\ {\scriptsize Un estudio con varios niveles cuenta en cada uno.}};
\foreach \a/\b in {b1/b2,b2/b3,b3/b4,b4/b5,b5/b6,b6/b7}{\draw[flecha] (\a) -- (\b);}
\foreach \a/\b in {b1/e1,b2/e2,b3/e3,b4/e4,b5/e5,b6/e6}{\draw[flecha] (\a) -- (\b);}
\draw[flecha] (b7) -- (n1);
\node[etapa,left=0.5cm of b1] {Identi\-fica\-ción};
\node[etapa,left=0.5cm of b3] {Cribado\\ por script};
\node[etapa,left=0.5cm of b6] {Lectura};
\node[etapa,left=0.5cm of b7] {Incluidos};
\end{tikzpicture}
\end{document}
"""
(FIG / "prisma.tex").write_text(F, encoding="utf-8")
# Si latexmk falla (p. ej., falta newtxtext.sty, tikz o standalone), el script termina con error y reproducir.sh se detiene.
# Se borra antes el PDF anterior para que un fallo no deje una figura vieja que parezca nueva.
(FIG / "prisma.pdf").unlink(missing_ok=True)
try:
    r = subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "prisma.tex"], cwd=FIG, capture_output=True, text=True)
except FileNotFoundError:
    sys.exit("ERROR: no se encontró latexmk. Instale una distribución de TeX (ver README, Requisitos).")
subprocess.run(["latexmk", "-c", "prisma.tex"], cwd=FIG, capture_output=True)  # borra auxiliares (deja prisma.pdf)
if r.returncode != 0 or not (FIG / "prisma.pdf").exists():
    print(r.stdout[-1500:], r.stderr[-500:], sep="\n", file=sys.stderr)
    falta = sorted(set(re.findall(r"File `([^']+)' not found", r.stdout)))
    sys.exit(f"ERROR: latexmk no pudo compilar prisma.tex (código {r.returncode})" + (f"; falta: {', '.join(falta)}" if falta else "") + ". Ver README, Requisitos.")
print("latexmk: ok")
print({k: v for k, v in M.items() if k in ("CifBusqueda", "CifDuplicados", "CifUnicos", "CifCorpus", "CifExcluidosLectura", "CifDD", "CifDuplicadosLectura", "CifNucleo")})
