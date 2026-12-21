"""P13. Diagrama de flujo (Sankey) sobre el NÚCLEO (705): usuario de la IA → función → método o uso evaluativo.
Columna 1, usuario de la IA (campo usuario_ia): estudiante, docente, ambos (un valor por estudio).
Columna 2, función: enseñanza (didáctica y docente), aprendizaje (didáctica y estudiante) y evaluación (evaluativa, sin separar
  por usuario; el flujo muestra de qué usuario viene). Función «ambas» aporta a la función didáctica que le toque y a evaluación;
  usuario «ambos» con función didáctica aporta a enseñanza y a aprendizaje.
Columna 3: para enseñanza y aprendizaje, los K métodos más frecuentes (campo metodo); para evaluación, los K usos evaluativos más
  frecuentes (campo uso_eval); la etiqueta «otro» no compite y va a «Otros». «Otros» = estudios con al menos una etiqueta fuera de las K; «sin dato» = estudios sin etiqueta
  especificada (metodo ne o uso_eval ne/na). Los campos son multietiqueta: un estudio puede aportar a varias bandas, por eso la
  salida de un nodo de la columna 2 puede superar su entrada. Altura del nodo = máximo entre entrada y salida.
Grosor de banda = número de estudios. Tono azul para funciones didácticas, naranja para evaluación.
Salidas: outputs/fig_sankey_funcion.pdf y outputs/tablas/sankey_flujos.csv (origen, destino, n). Matplotlib (sin plotly).
La figura 2×2 de 19_funcion_usuario.py se conserva (anexo)."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
from comun_p6 import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patches as mp
from matplotlib.path import Path as MPath
K = 4
estilo()
N = nucleo(); n = len(N)
def funciones(r):
    f, u = r["funcion"], r["usuario_ia"]; out = []
    if f in ("didactica", "ambas"):
        if u in ("docente", "ambos"): out.append("ensenanza")
        if u in ("estudiante", "ambos"): out.append("aprendizaje")
    if f in ("evaluativa", "ambas"): out.append("evaluacion")
    return out
FN = {"aprendizaje": "Aprendizaje", "ensenanza": "Enseñanza", "evaluacion": "Evaluación"}
UN = {"estudiante": "Estudiante", "docente": "Docente", "ambos": "Ambos"}
CAMPO = {"ensenanza": "metodo", "aprendizaje": "metodo", "evaluacion": "uso_eval"}
fl1 = collections.Counter((r["usuario_ia"], f) for r in N for f in funciones(r))
miembros = {f: [r for r in N if f in funciones(r)] for f in FN}
fl2, tops = collections.Counter(), {}
for f, rs in miembros.items():
    c = CAMPO[f]; fr = frecuencias(rs, c)
    for x in ("ne", "na", "otro"): fr.pop(x, None)        # la etiqueta «otro» va a «Otros»
    top = [k for k, _ in sorted(fr.items(), key=lambda kv: (-kv[1], kv[0]))[:K]]; tops[f] = top
    for k in top: fl2[(f, etq(c, k))] = fr[k]
    otros = sum(any(v not in top and v not in ("ne", "na") for v in valores(r, c)) for r in rs)
    sin = sum(not any(v not in ("ne", "na") for v in valores(r, c)) for r in rs)
    if otros: fl2[(f, "Otros")] = otros
    if sin: fl2[(f, "Sin dato")] = sin
assert sum(1 for r in N if funciones(r)) == n
escribir_csv(TAB / "sankey_flujos.csv", ["columna", "origen", "destino", "n"],
             [["usuario-funcion", UN[u], FN[f], v] for (u, f), v in sorted(fl1.items(), key=lambda kv: (list(UN).index(kv[0][0]), list(FN).index(kv[0][1])))] +
             [["funcion-" + CAMPO[f], FN[f], d, v] for (f, d), v in fl2.items()])
# ---- geometría ----
AZ, NA, GR = COL["azul"], COL["naranja"], "#9A9A9A"
colf = {"ensenanza": AZ, "aprendizaje": AZ, "evaluacion": NA}
GAP, ESC = 34, 1.0                                     # separación entre nodos (en estudios) y escala vertical
def apila(nodos):                                       # nodos: lista de (clave, altura) -> clave: (y0, y1), de arriba abajo
    tot = sum(h for _, h in nodos) + GAP * (len(nodos) - 1); y = tot; pos = {}
    for k, h in nodos: pos[k] = (y - h, y); y -= h + GAP
    return pos, tot
c1 = [(u, sum(v for (a, _), v in fl1.items() if a == u)) for u in UN]
uin = {u: h for u, h in c1}
c2h = {f: max(sum(v for (_, b), v in fl1.items() if b == f), sum(v for (a, _), v in fl2.items() if a == f)) for f in FN}
c2 = [(f, c2h[f]) for f in FN]
c3 = [((f, d), v) for f in FN for (a, d), v in fl2.items() if a == f]
GAP3 = 14
def apila3(nodos):
    tot = 0; pos = {}; prev = None
    for k, h in nodos: tot += h + (0 if prev is None else (GAP if k[0] != prev else GAP3)); prev = k[0]
    y = tot; prev = None
    for k, h in nodos:
        if prev is not None: y -= GAP if k[0] != prev else GAP3
        pos[k] = (y - h, y); y -= h; prev = k[0]
    return pos, tot
p1, t1 = apila(c1); p2, t2 = apila(c2); p3, t3 = apila3(c3)
H = max(t1, t2, t3)
for p, t in ((p1, t1), (p2, t2), (p3, t3)):
    d = (H - t) / 2
    for k in p: p[k] = (p[k][0] + d, p[k][1] + d)
X1, X2, X3, W = 0.0, 1.0, 2.0, 0.05
fig, ax = plt.subplots(figsize=(7.2, 8.6)); ax.axis("off")
def banda(xa, ya0, ya1, xb, yb0, yb1, color):
    m = (xa + xb) / 2
    v = [(xa, ya1), (m, ya1), (m, yb1), (xb, yb1), (xb, yb0), (m, yb0), (m, ya0), (xa, ya0), (xa, ya1)]
    cd = [MPath.MOVETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4, MPath.LINETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4, MPath.CLOSEPOLY]
    ax.add_patch(mp.PathPatch(MPath(v, cd), fc=color, ec="none", alpha=0.35))
# bandas columna 1 -> 2 (orden: función en columna 2; dentro, usuario)
sal1 = {u: p1[u][1] for u in UN}; ent2 = {f: p2[f][1] for f in FN}
for u in UN:
    for f in FN:
        v = fl1.get((u, f), 0)
        if not v: continue
        banda(X1 + W, sal1[u] - v, sal1[u], X2, ent2[f] - v, ent2[f], colf[f]); sal1[u] -= v; ent2[f] -= v
sal2 = {f: p2[f][1] for f in FN}
for (f, d), v in c3:
    banda(X2 + W, sal2[f] - v, sal2[f], X3, p3[(f, d)][0], p3[(f, d)][1], colf[f]); sal2[f] -= v
# nodos y etiquetas
nu = collections.Counter(r["usuario_ia"] for r in N)
for u, h in c1:
    y0, y1 = p1[u]; ax.add_patch(mp.Rectangle((X1, y0), W, y1 - y0, fc=GR, ec="none"))
    ax.text(X1 - 0.02, (y0 + y1) / 2, f"{UN[u]}\n({miles(nu[u])})", ha="right", va="center", fontsize=10)
nf = {f: len(miembros[f]) for f in FN}
nu = collections.Counter(r["usuario_ia"] for r in N)   # etiquetas de la columna 1: estudios; altura: suma de sus bandas
for f, h in c2:
    y0, y1 = p2[f]; ax.add_patch(mp.Rectangle((X2, y0), W, y1 - y0, fc=colf[f], ec="none"))
    ax.text(X2 - 0.03, (y0 + y1) / 2, f"{FN[f]}\n({miles(nf[f])})", ha="right", va="center", fontsize=10, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))
for (f, d), v in c3:
    y0, y1 = p3[(f, d)]; ax.add_patch(mp.Rectangle((X3, y0), W, y1 - y0, fc=colf[f], ec="none", alpha=0.9))
    ax.text(X3 + W + 0.02, (y0 + y1) / 2, f"{d} ({miles(v)})", ha="left", va="center", fontsize=9)
for x, t in ((X1 + W / 2, "Usuario de la IA"), (X2 + W / 2, "Función"), (X3 + W / 2, "Método o uso evaluativo")):
    ax.text(x, H + 26, t, ha="center", va="bottom", fontsize=10.5, fontweight="bold")
ax.set_xlim(-0.5, 3.1); ax.set_ylim(-6, H + 44)
fig.savefig(FIG / "fig_sankey_funcion.pdf", bbox_inches="tight"); plt.close(fig)
print("núcleo:", n, "| usuario→función:", dict(fl1), "| estudios por función:", nf)
for f in FN: print(FN[f], [(d, v) for (a, d), v in fl2.items() if a == f])
