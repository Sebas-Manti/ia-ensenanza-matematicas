"""33 · Fase C (P11): resultados por temática del núcleo (705), temática = área × función-usuario.
Función-usuario (19_funcion_usuario.py): un estudio cuenta en cada categoría que le aplica («ambas»/«ambos»).
Por temática con n ≥ 5: n, diseño, temporalidad, análisis y sentido (Fase B, desde el resumen: screening/R_unido.csv)
y 3 resultados típicos: frases del campo `resultado` de estudios con el sentido más frecuente de la temática (si hay
menos de 3, se completa con otros sentidos), elegidas al azar con semilla 20261214 entre los que no son `ne`.
Salidas: outputs/tablas/tematicas.csv (todas las temáticas) y outputs/tablas/tematicas.tex (longtable, n ≥ 5)."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
import random
from comun_p6 import *
SEM, MIN = 20261214, 5
N = {r["rid"]: r for r in nucleo()}
FB = {r["rid"]: r for r in leer(EXT / "R_unido.csv")}
assert set(FB) == set(N)
FU = [("ensenanza", "Enseñanza", "didactica", "docente"), ("aprendizaje", "Aprendizaje", "didactica", "estudiante"),
      ("eval_estudiante", "Evaluación por el estudiante", "evaluativa", "estudiante"), ("eval_docente", "Evaluación por el docente", "evaluativa", "docente")]
def fu(r): return [k for k, _, f, u in FU if r["funcion"] in (f, "ambas") and r["usuario_ia"] in (u, "ambos")]
ETQ_FB = {"sentido": {"favorable": "favorable", "mixto": "mixto", "sin_efecto": "sin efecto", "desfavorable": "desfavorable", "no_reporta": "no reporta"},
          "diseno": {"experimental": "experimental", "cuasi": "cuasi", "correlacional": "correlacional", "encuesta": "encuesta", "cualitativo": "cualitativo",
                     "mixto": "mixto", "evaluacion_sistema": "eval. sistema", "ne": "ne"},
          "temporalidad": {"transversal": "transversal", "pre_post": "pre-post", "longitudinal": "longitudinal", "ne": "ne"},
          "analisis": {"comparacion": "comparación", "correlacion": "correlación", "categorizacion": "categorización", "descriptivo": "descriptivo",
                       "metricas_sistema": "métricas", "ne": "ne"}}
def dist(rs, c):
    k = collections.Counter(v for r in rs for v in r[c].split(";") if v)
    return "; ".join(f"{ETQ_FB[c].get(a, a)} {b}" for a, b in sorted(k.items(), key=lambda x: (-x[1], x[0])))
cel = collections.defaultdict(list)
for rid, r in sorted(N.items()):
    for k in fu(r): cel[(r["area"], k)].append(rid)
filas = []
for (a, k), ids in sorted(cel.items(), key=lambda x: (-len(x[1]), x[0])):
    rs = [FB[i] for i in ids]
    sc = collections.Counter(r["sentido"] for r in rs if r["sentido"] != "no_reporta")
    moda = sc.most_common(1)[0][0] if sc else ""
    cand = sorted(i for i in ids if FB[i]["sentido"] == moda and FB[i]["resultado"] != "ne")
    otros = sorted(i for i in ids if FB[i]["sentido"] != moda and FB[i]["resultado"] != "ne")
    rnd = random.Random(f"{SEM}-{a}-{k}"); rnd.shuffle(cand); rnd.shuffle(otros)
    tip = (cand + otros)[:3]
    filas.append({"area": a, "funcion_usuario": k, "n": len(ids), "diseno": dist(rs, "diseno"), "temporalidad": dist(rs, "temporalidad"),
                  "analisis": dist(rs, "analisis"), "sentido": dist(rs, "sentido"), "sentido_modal": moda,
                  "resultados_tipicos": " || ".join(f"{i}: {FB[i]['resultado']}" for i in tip)})
escribir_csv(TAB / "tematicas.csv", list(filas[0]), [list(f.values()) for f in filas])
NFU = {k: n for k, n, _, _ in FU}
L = [r"\begin{longtable}{@{}L{2.4cm}r L{3.6cm}L{2.6cm}L{3.2cm}L{2.8cm}L{6.6cm}@{}}", r"\toprule",
     r"Temática (área / función-usuario) & $n$ & Diseño & Temporalidad & Análisis & Sentido & Resultados típicos \\", r"\midrule", r"\endhead",
     r"\bottomrule", r"\endlastfoot"]
for f in filas:
    if f["n"] < MIN: continue
    tip = r" \newline ".join("• " + tex(x.split(": ", 1)[1]) + f" ({x.split(': ', 1)[0]})" for x in f["resultados_tipicos"].split(" || ") if x)
    L.append(" & ".join([tex(etq("area", f["area"])) + " / " + tex(NFU[f["funcion_usuario"]]), str(f["n"]), tex(f["diseno"]), tex(f["temporalidad"]),
                         tex(f["analisis"]), tex(f["sentido"]), tip]) + r" \\ \addlinespace")
L.append(r"\end{longtable}")
(TAB / "tematicas.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
print(len(filas), "temáticas;", sum(f["n"] >= MIN for f in filas), "con n ≥ 5")
for f in filas[:8]: print(f["area"], f["funcion_usuario"], f["n"], f["sentido"])
