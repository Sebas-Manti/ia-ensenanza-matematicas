"""P6.5 (plan v3). Función × usuario de la IA en cuatro categorías, sobre el NÚCLEO (data/clean/incluidos_final.csv):
  enseñanza                    = función didáctica  y usuario docente
  aprendizaje                  = función didáctica  y usuario estudiante
  evaluación por el estudiante = función evaluativa y usuario estudiante
  evaluación por el docente    = función evaluativa y usuario docente
Función «ambas» cuenta en las dos funciones y usuario «ambos» en los dos usuarios, así que un estudio puede caer en varias
categorías y la suma de las cuatro supera el número de estudios (los porcentajes son sobre los estudios del núcleo).
En cada categoría se listan los 3 métodos más frecuentes (didácticas; sin «no especifica») o los 3 usos evaluativos más frecuentes
(evaluativas; campo uso_eval). Además: función × tipo de dato.
Salidas: outputs/fig_funcion_usuario.pdf, outputs/tablas/funcion_usuario.{tex,csv}, outputs/tablas/funcion_tipo_dato.{tex,csv}.
Reemplaza a los antiguos 19_plano_2x2.py (núcleo de 231) y 21_plano_2x2_corpus.py (705)."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
from comun_p6 import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patches as mp
estilo()
N = nucleo(); n = len(N)
CAT = [("ensenanza", "Enseñanza", "didactica", "docente"), ("aprendizaje", "Aprendizaje", "didactica", "estudiante"),
       ("eval_estudiante", "Evaluación por el estudiante", "evaluativa", "estudiante"), ("eval_docente", "Evaluación por el docente", "evaluativa", "docente")]
def miembros(f, u): return [r for r in N if r["funcion"] in (f, "ambas") and r["usuario_ia"] in (u, "ambos")]
def top(rs, f, k=3):
    campo = "metodo" if f == "didactica" else "uso_eval"
    c = frecuencias(rs, campo)
    for x in ("ne", "na"): c.pop(x, None)
    sin = sum(1 for r in rs if not any(v not in ("ne", "na") for v in valores(r, campo)))
    return [(etq(campo, a), b) for a, b in c.most_common(k)], sin
Q = {}
for clave, nombre, f, u in CAT:
    rs = miembros(f, u); t, sin = top(rs, f); Q[clave] = (len(rs), t, sin)
ncat = collections.Counter(sum(r["funcion"] in (f, "ambas") and r["usuario_ia"] in (u, "ambos") for _, _, f, u in CAT) for r in N)
assert sum(ncat.values()) == n and 0 not in ncat
pc = lambda a: f"{100 * a / n:.1f}".replace(".", ",")
# ---- figura: 2 × 2 (filas = función, columnas = usuario), con el nombre de la categoría en cada celda ----
fig, ax = plt.subplots(figsize=(6.6, 4.8)); ax.set_xlim(0, 2); ax.set_ylim(0, 2); ax.axis("off")
pos = {"aprendizaje": (0, 1), "ensenanza": (1, 1), "eval_estudiante": (0, 0), "eval_docente": (1, 0)}
col = {"didactica": COL["celeste"], "evaluativa": COL["naranja"]}
for clave, nombre, f, u in CAT:
    x, y = pos[clave]; m, t, sin = Q[clave]
    ax.add_patch(mp.Rectangle((x + 0.02, y + 0.02), 0.96, 0.96, fc=col[f], alpha=0.16, ec=col[f], lw=1))
    ax.text(x + 0.5, y + 0.89, nombre, ha="center", va="center", fontsize=10, fontweight="bold")
    ax.text(x + 0.5, y + 0.77, f"n = {m}  ({pc(m)} %)", ha="center", va="center", fontsize=9.5)
    ax.text(x + 0.5, y + 0.65, "Métodos más frecuentes" if f == "didactica" else "Usos evaluativos más frecuentes", ha="center", va="center", fontsize=7.5, style="italic")
    for i, (nom, c) in enumerate(t):
        ax.text(x + 0.08, y + 0.52 - 0.11 * i, f"{i + 1}. {nom} ({c})", fontsize=8, va="center")
    if sin: ax.text(x + 0.08, y + 0.12, f"{sin} sin dato en este campo", fontsize=7, va="center", color="#555555")
ax.text(0.5, 2.06, "Usa la IA el estudiante", ha="center", fontsize=9, fontweight="bold"); ax.text(1.5, 2.06, "Usa la IA el docente", ha="center", fontsize=9, fontweight="bold")
ax.text(-0.04, 1.5, "Función didáctica", rotation=90, va="center", ha="right", fontsize=9, fontweight="bold")
ax.text(-0.04, 0.5, "Función evaluativa", rotation=90, va="center", ha="right", fontsize=9, fontweight="bold")
ax.text(1.0, -0.07, f"Núcleo: {n} estudios. Función «ambas» y usuario «ambos» cuentan en cada categoría que aplique.", ha="center", fontsize=6.5)
fig.savefig(FIG / "fig_funcion_usuario.pdf"); plt.close(fig)
# ---- tabla ----
DEF = {"ensenanza": "Didáctica; docente", "aprendizaje": "Didáctica; estudiante", "eval_estudiante": "Evaluativa; estudiante", "eval_docente": "Evaluativa; docente"}
orden = ["ensenanza", "aprendizaje", "eval_estudiante", "eval_docente"]
NOMB = {c[0]: c[1] for c in CAT}
filas = [[NOMB[k], DEF[k], Q[k][0], pc(Q[k][0]), "; ".join(f"{a} ({b})" for a, b in Q[k][1]) or "—", Q[k][2]] for k in orden]
escribir_csv(TAB / "funcion_usuario.csv", ["categoria", "funcion_usuario", "n", "porcentaje_del_nucleo", "top3_metodo_o_uso_eval", "sin_dato"], filas)
tabla_tex(TAB / "funcion_usuario.tex", ["Categoría", "Función; usuario", "$n$", "\\%", "Más frecuentes ($n$)", "Sin dato"],
          [[tex(a), tex(b), miles(c), d, tex(e), f] for a, b, c, d, e, f in filas], "@{}L{2.6cm}L{2.4cm}rrL{5.2cm}r@{}")
# ---- función × tipo de dato ----
FUN = ["didactica", "evaluativa", "ambas"]; TD = ["personas", "sistema"]
ct = collections.Counter((r["funcion"], r["tipo_dato"]) for r in N)
fl = [[etq("funcion", f)] + [ct[(f, t)] for t in TD] + [sum(ct[(f, t)] for t in TD)] for f in FUN]
tt = ["Total"] + [sum(ct[(f, t)] for f in FUN) for t in TD] + [n]
cab = ["Función", "Con personas", "De sistema", "Total"]
escribir_csv(TAB / "funcion_tipo_dato.csv", cab, fl + [tt])
tabla_tex(TAB / "funcion_tipo_dato.tex", cab, [[tex(f[0])] + [miles(x) for x in f[1:]] for f in fl], "lrrr", pie=["Total"] + [miles(x) for x in tt[1:]])
print("núcleo:", n, "| categorías:", {NOMB[k]: Q[k][0] for k in orden}, "| suma:", sum(Q[k][0] for k in orden))
print("estudios por número de categorías:", dict(sorted(ncat.items())))
for k in orden: print(NOMB[k], Q[k][1], "sin dato:", Q[k][2])
print("función × tipo_dato:", {f[0]: f[1:] for f in fl})
