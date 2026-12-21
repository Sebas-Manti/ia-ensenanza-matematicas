"""35 * Fase C (P11; decisión del autor del 18-dic): ACM específica (Le Roux y Rouanet) con los 705 estudios del núcleo.
P14 (18-dic, decisión del autor): función-usuario en 3 categorías (como el Sankey, 37); categorías activas con frecuencia
< 5 % del núcleo pasan a pasivas (además de ne); figura en dos paneles con adjustText.
Variables activas (una categoría por estudio):
  funcion_usuario  enseñanza (didáctica y docente), aprendizaje (didáctica y estudiante), evaluación (evaluativa, sin separar
                   por usuario); un estudio en dos o más de ellas (usuario «ambos» o función «ambas») → varias
  diseno           Fase B, desde el resumen (screening/R_unido.csv)
  nivel            dos o más niveles o «varios» → varios
  tipo_ia          dos o más tipos → varios
`ne` y toda categoría con frecuencia < 5 % de los estudios (n_k / n < 0,05) son categorías PASIVAS (sin agrupar en «otras»):
conserva las masas del ACM, pero se excluye de la nube, así que no genera inercia ni define ejes.
Cálculo: P = Z/(nQ), masas de fila 1/n y de columna n_k/(nQ) de la tabla completa; DVS de los residuos estandarizados
restringidos a las categorías activas. Coordenadas principales: filas F = sqrt n*U*Sigma; categorías G = V*Sigma/sqrt c_k.
Contribución de una categoría activa = c_k*G_k²/lambda. Pasivas y suplementarias: coordenada = media de las coordenadas de
los estudios que la tienen / sqrt lambda (relación baricéntrica).
Suplementarias: área y sentido (con su ne / no_reporta) y, como indicadoras 0/1, método y análisis (multietiqueta).
Inercia: bruta (lambda y % sobre la inercia de la nube específica) y corregida de Benzécri (lambda > 1/Q;
lambda' = [Q/(Q-1)*(lambda - 1/Q)]², % sobre la suma de los lambda').
Comprobación: sin categorías pasivas, los valores propios coinciden con los de prince.MCA (assert).
Figura: (a) activas, con etiqueta solo si su contribución supera el promedio 100/K % en la dim. 1 o la 2 (K = categorías
activas); (b) suplementarias (área y sentido) y pasivas, con etiqueta. Misma escala en los dos ejes y en los dos paneles.
Salidas: outputs/tablas/acm_inercia.{csv,tex}, acm_contribuciones.{csv,tex}, acm_suplementarias.{csv,tex},
acm_pasivas.{csv,tex} (categorías pasivas y motivo), acm_individuos.csv (P15: coordenadas principales de los estudios), outputs/fig_acm.pdf."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
import numpy as np, pandas as pd, prince
from comun_p6 import *
SEM, MINC, NDIM, UMBRAL = 20261214, 5, 5, 0.05
N = {r["rid"]: r for r in nucleo()}; FB = {r["rid"]: r for r in leer(EXT / "R_unido.csv")}
def fu(r):
    f, u = r["funcion"], r["usuario_ia"]; k = []
    if f in ("didactica", "ambas"):
        if u in ("docente", "ambos"): k.append("ensenanza")
        if u in ("estudiante", "ambos"): k.append("aprendizaje")
    if f in ("evaluativa", "ambas"): k.append("evaluacion")
    return k[0] if len(k) == 1 else "varias"
def varios(v): return "varios" if (";" in v or v == "varios") else v
ACT = ["funcion_usuario", "diseno", "nivel", "tipo_ia"]
D = pd.DataFrame([{"rid": i, "funcion_usuario": fu(N[i]), "diseno": FB[i]["diseno"], "nivel": varios(N[i]["nivel"]), "tipo_ia": varios(N[i]["tipo_ia"]),
                   "area": N[i]["area"], "sentido": FB[i]["sentido"]} for i in sorted(N)]).set_index("rid")
n, Q = len(D), len(ACT)
Z = pd.get_dummies(D[ACT], prefix_sep="__").astype(float)
pas = [k for k in Z.columns if k.split("__")[1] == "ne" or Z[k].sum() / n < UMBRAL]
escribir_csv(TAB / "acm_pasivas.csv", ["variable", "categoria", "n", "pct", "motivo"],
             [[k.split("__")[0], k.split("__")[1], int(Z[k].sum()), round(100 * Z[k].sum() / n, 1), "ne" if k.split("__")[1] == "ne" else "menos_5pct"] for k in pas])
act = [k for k in Z.columns if k not in pas]
def amce(Z, activas):
    r = 1 / n; c = Z.sum(0).to_numpy() / (n * Q)
    M = (Z.to_numpy() / (n * Q) - r * c) / np.sqrt(r * c)
    idx = [list(Z.columns).index(k) for k in activas]
    U, s, Vt = np.linalg.svd(M[:, idx], full_matrices=False)
    lam = s ** 2; keep = lam > 1e-12
    U, s, Vt, lam = U[:, keep], s[keep], Vt[keep], lam[keep]
    F = np.sqrt(n) * U * s; G = (Vt.T * s) / np.sqrt(c[idx])[:, None]
    ctr = (c[idx][:, None] * G ** 2) / lam
    return lam, F, G, ctr, c[idx]
# comprobación contra prince (ACM estándar, sin pasivas)
lam0 = amce(Z, list(Z.columns))[0]
ref = np.array(prince.MCA(n_components=len(lam0), random_state=SEM, correction=None).fit(D[ACT]).eigenvalues_)
assert np.allclose(lam0[:len(ref)], ref, atol=1e-8), (lam0[:5], ref[:5])
lam, F, G, CTR, CM = amce(Z, act)
escribir_csv(TAB / "acm_individuos.csv", ["rid", "coord_d1", "coord_d2"], [[i, round(float(F[j, 0]), 4), round(float(F[j, 1]), 4)] for j, i in enumerate(D.index)])  # P15: para 38
tot = lam.sum(); nd = min(NDIM, len(lam))
benz = np.array([((Q / (Q - 1)) * (l - 1 / Q)) ** 2 if l > 1 / Q else 0.0 for l in lam])
ine = [[d + 1, round(float(lam[d]), 4), round(100 * lam[d] / tot, 1), round(float(benz[d]), 5), round(100 * benz[d] / benz.sum(), 1)] for d in range(nd)]
escribir_csv(TAB / "acm_inercia.csv", ["dimension", "valor_propio", "inercia_pct", "valor_benzecri", "inercia_benzecri_pct"], ine)
dc = lambda x: f"{x:.1f}".replace(".", ","); d2 = lambda x: f"{x:.2f}".replace(".", ",")
tabla_tex(TAB / "acm_inercia.tex", ["Dimensión", "Valor propio", "\\% inercia bruta", "\\% inercia corregida (Benzécri)"],
          [[d, f"{l:.3f}".replace(".", ","), dc(p), dc(bp)] for d, l, p, _, bp in ine], "rrrr")
ETF = {"ensenanza": "enseñanza", "aprendizaje": "aprendizaje", "evaluacion": "evaluación", "varias": "varias"}
ETD = {"cuasi": "cuasiexperimental", "evaluacion_sistema": "evaluación de sistema", "encuesta": "encuesta descriptiva"}
ETS = {"sentido": lambda c: c.replace("_", " "), "diseno": lambda c: ETD.get(c, c),
       "analisis": lambda c: {"comparacion": "comparación", "correlacion": "correlación", "categorizacion": "categorización", "metricas_sistema": "métricas de sistema"}.get(c, c)}
def nombre(v, c):
    if c == "ne": return "no especifica"
    if v == "funcion_usuario": return ETF.get(c, c)
    if v in ETS: return ETS[v](c)
    return etq(v, c) if c not in ("varios", "otras") else c
NOMV = {"funcion_usuario": "Función-usuario", "diseno": "Diseño", "nivel": "Nivel", "tipo_ia": "Tipo de IA", "area": "Área", "sentido": "Sentido", "metodo": "Método", "analisis": "Análisis"}
cont = []
for j, k in enumerate(act):
    v, c = k.split("__"); cont.append([v, c, int(Z[k].sum()), round(float(G[j, 0]), 3), round(float(G[j, 1]), 3), round(100 * float(CTR[j, 0]), 1), round(100 * float(CTR[j, 1]), 1)])
escribir_csv(TAB / "acm_contribuciones.csv", ["variable", "categoria", "n", "coord_d1", "coord_d2", "contrib_d1_pct", "contrib_d2_pct"], cont)
cv = {v: (sum(f[5] for f in cont if f[0] == v), sum(f[6] for f in cont if f[0] == v)) for v in ACT}
fl = []
for v in ACT:
    fl += [[NOMV[v], tex(nombre(v, c)), n_, d2(x), d2(y), dc(c1), dc(c2)] for vv, c, n_, x, y, c1, c2 in sorted([f for f in cont if f[0] == v], key=lambda f: -f[5])]
    fl.append([r"\textit{Total " + NOMV[v][0].lower() + NOMV[v][1:] + "}", "", "", "", "", dc(cv[v][0]), dc(cv[v][1])])
tabla_tex(TAB / "acm_contribuciones.tex", ["Variable activa", "Categoría", "$n$", "Coord. 1", "Coord. 2", "Contrib. 1 (\\%)", "Contrib. 2 (\\%)"], fl, "llrrrrr")
tabla_tex(TAB / "acm_pasivas.tex", ["Variable", "Categoría", "$n$", "\\% del núcleo", "Motivo"],
          [[NOMV[k.split("__")[0]], tex(nombre(*k.split("__"))), int(Z[k].sum()), dc(100 * Z[k].sum() / n), "no especifica" if k.split("__")[1] == "ne" else "< 5 \\%"] for k in pas], "llrrl")
# pasivas y suplementarias (baricéntricas)
def bari(mask): return F[mask][:, :2].mean(0) / np.sqrt(lam[:2])
sup = []
for k in pas:
    v, c = k.split("__"); m = Z[k].to_numpy() == 1; g = bari(m); sup.append(["pasiva", v, c, int(m.sum()), round(float(g[0]), 3), round(float(g[1]), 3)])
for v in ("area", "sentido"):
    for c in sorted(D[v].unique()):
        m = (D[v] == c).to_numpy()
        if m.sum() >= MINC: g = bari(m); sup.append(["suplementaria", v, c, int(m.sum()), round(float(g[0]), 3), round(float(g[1]), 3)])
for v, fuente in (("metodo", N), ("analisis", FB)):
    for c in sorted({x for i in D.index for x in fuente[i][v].split(";") if x and x != "ne"}):
        m = np.array([c in fuente[i][v].split(";") for i in D.index])
        if m.sum() >= MINC: g = bari(m); sup.append(["suplementaria_0_1", v, c, int(m.sum()), round(float(g[0]), 3), round(float(g[1]), 3)])
escribir_csv(TAB / "acm_suplementarias.csv", ["tipo", "variable", "categoria", "n", "coord_d1", "coord_d2"], sup)
TIPO = {"pasiva": "pasiva", "suplementaria": "supl.", "suplementaria_0_1": "supl. 0/1"}
tabla_tex(TAB / "acm_suplementarias.tex", ["Variable", "Tipo", "Categoría", "$n$", "Coord. 1", "Coord. 2"],
          [[NOMV[v], TIPO[t], tex(nombre(v, c)), n_, d2(x), d2(y)] for t, v, c, n_, x, y in sup], "lllrrr")
# mapa factorial: dos paneles, misma escala
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from adjustText import adjust_text
estilo()
colv = dict(zip(ACT + ["area", "sentido"], [COL["verde"], COL["rosa"], COL["azul"], COL["naranja"], "#555555", COL["celeste"]]))
K = len(act); prom = 100 / K
tam = lambda m: 8 + 0.9 * m
pts_a = [(x, y) for v, c, n_, x, y, c1, c2 in cont]
supb = [f for f in sup if f[0] == "pasiva" or f[1] in ("area", "sentido")]
YB = -1.2                                              # panel b: los puntos por debajo se dibujan en el borde con su coordenada
pts_b = [(x, max(y, YB + 0.1)) for t, v, c, n_, x, y in supb]
def limites(pts, pad=0.35):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs) - pad, max(xs) + pad), (min(ys) - pad, max(ys) + pad)
fig, axs = plt.subplots(2, 1, figsize=(7.6, 13.2), gridspec_kw={"height_ratios": [1.15, 1]})
for ax, pts in zip(axs, (pts_a, pts_b)):
    ax.axhline(0, color="#BBBBBB", lw=0.5, zorder=0); ax.axvline(0, color="#BBBBBB", lw=0.5, zorder=0)
    (x0, x1), (y0, y1) = limites(pts); ax.set_xlim(x0 - 0.3, x1 + 0.3); ax.set_ylim(max(y0, YB) if ax is axs[1] else y0, y1 + 0.5); ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel(f"Dimensión 1 (bruta {dc(ine[0][2])} %; Benzécri {dc(ine[0][4])} %)", fontsize=9)
    ax.set_ylabel(f"Dimensión 2 (bruta {dc(ine[1][2])} %; Benzécri {dc(ine[1][4])} %)", fontsize=9)
from matplotlib.ticker import FuncFormatter
for ax in axs:
    for e in (ax.xaxis, ax.yaxis): e.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ",").replace("-", "\u2212")))
ax = axs[0]; txt = []
for v, c, n_, x, y, c1, c2 in cont:
    et = c1 > prom or c2 > prom
    ax.scatter(x, y, s=tam(n_), color=colv[v], alpha=0.85 if et else 0.45, edgecolor="white", linewidth=0.5, zorder=3)
    if et: txt.append(ax.text(x, y, nombre(v, c), fontsize=9.5, color=colv[v], zorder=4))
np.random.seed(SEM)  # semilla fija para numpy; además cada llamada lleva iter_lim: sin él, adjustText corta por tiempo (1 s) y la figura cambia según la velocidad de la máquina
adjust_text(txt, x=[p[0] for p in pts_a], y=[p[1] for p in pts_a], ax=ax, expand=(1.4, 1.8), iter_lim=1000, arrowprops=dict(arrowstyle="-", color="#999999", lw=0.4))
ax.set_title(f"a) Categorías activas (etiqueta si contribución > {dc(prom)} % en algún eje)", fontsize=10, loc="left")
ax = axs[1]; txt = []
for t, v, c, n_, x, y in supb:
    mk = "s" if t == "pasiva" else "^"; fuera = y < YB
    if fuera:
        ax.annotate(nombre(v, c) + f" ({d2(x)}; {d2(y)}) fuera del panel", (x, YB + 0.1), xytext=(x - 0.6, YB + 0.3), fontsize=8.5, color=colv[v], style="italic",
                    arrowprops=dict(arrowstyle="-|>", color=colv[v], lw=0.6)); ax.scatter(x, YB + 0.08, marker="v", s=30, color=colv[v], alpha=0.6, zorder=3); continue
    ax.scatter(x, y, s=tam(n_), marker=mk, facecolor="none" if t != "pasiva" else colv[v], edgecolor=colv[v], alpha=0.8 if t != "pasiva" else 0.5, linewidth=0.8, zorder=3)
    txt.append(ax.text(x, y, nombre(v, c) + (f" ({NOMV[v].lower()})" if c in ("ne", "varios", "varias") else ""), fontsize=8.5, color=colv[v], style="italic" if t == "pasiva" else "normal", zorder=4))
np.random.seed(SEM)  # semilla fija para numpy; además cada llamada lleva iter_lim: sin él, adjustText corta por tiempo (1 s) y la figura cambia según la velocidad de la máquina
adjust_text(txt, x=[p[0] for p in pts_b if p[1] > YB + 0.1], y=[p[1] for p in pts_b if p[1] > YB + 0.1], ax=ax, expand=(1.35, 1.8), force_text=(0.6, 1.0), iter_lim=1500, arrowprops=dict(arrowstyle="-", color="#999999", lw=0.4))
ax.set_title("b) Suplementarias (área y sentido) y categorías pasivas", fontsize=10, loc="left")
ley = [Line2D([], [], ls="", marker="o", color=colv[v], label=NOMV[v] + " (activa)") for v in ACT]
ley += [Line2D([], [], ls="", marker="s", color="#888888", alpha=0.5, label="Pasiva: no especifica o < 5 % (color de su variable)"),
        Line2D([], [], ls="", marker="^", mfc="none", color=colv["area"], label="Área (suplementaria)"),
        Line2D([], [], ls="", marker="^", mfc="none", color=colv["sentido"], label="Sentido (suplementaria)")]
ley += [plt.scatter([], [], s=tam(m), color="#BBBBBB", label=f"{m} estudios") for m in (25, 100, 400)]
fig.legend(handles=ley, loc="lower center", ncol=3, frameon=False, fontsize=8.5, title="Color: variable; símbolo: tipo; tamaño proporcional al número de estudios", title_fontsize=8.5)
fig.subplots_adjust(bottom=0.15, hspace=0.18, left=0.1, right=0.98, top=0.97)
fig.savefig(FIG / "fig_acm.pdf", metadata={"CreationDate": None}); plt.close(fig)  # sin fecha: dos corridas dan el mismo archivo
print("n =", n, "| activas", len(act), "| promedio de contribución", round(prom, 2), "| pasivas", [(k, int(Z[k].sum())) for k in pas], "| inercia:", ine[:3]); print("contrib. por variable:", cv)
