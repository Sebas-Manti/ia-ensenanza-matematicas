"""35 * Fase C (P11; decisión del autor del 18-dic): ACM específica (Le Roux y Rouanet) con los 705 estudios del núcleo.
P14 (18-dic, decisión del autor): función-usuario en 3 categorías (como el Sankey, 37); categorías activas con frecuencia
< 5 % del núcleo pasan a pasivas (además de ne); figura en dos paneles con etiquetas en posiciones fijas (POS_A, POS_B).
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
# mapa factorial: dos paneles a todo el ancho, misma escala en los dos ejes de cada panel; etiquetas en posiciones fijas
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MultipleLocator
estilo()
colv = dict(zip(ACT + ["area", "sentido"], [COL["verde"], COL["rosa"], COL["azul"], COL["naranja"], "#555555", COL["celeste"]]))
K = len(act); prom = 100 / K
tam = lambda m: 8 + 0.9 * m
supb = [f for f in sup if f[0] == "pasiva" or f[1] in ("area", "sentido")]
YB = -1.2                                              # panel b: los puntos por debajo se dibujan en el borde con su coordenada
# Posición de cada etiqueta respecto de su punto, (dx, dy) en unidades de los ejes. dx > 0: texto a la derecha; dx < 0: a la izquierda;
# dx = 0: centrado arriba (dy > 0) o abajo (dy < 0). Si la etiqueta queda lejos del punto, una línea guía fina los une.
POS_A = {
    "diseno__cualitativo": (0.13, 0.03), "diseno__cuasi": (0, 0.2), "diseno__evaluacion_sistema": (0.12, 0), "diseno__mixto": (-0.1, 0),
    "funcion_usuario__aprendizaje": (0, 0.2), "funcion_usuario__ensenanza": (0.12, 0), "funcion_usuario__evaluacion": (0.12, 0),
    "nivel__media": (-0.12, -0.02), "nivel__primaria": (0, -0.13), "nivel__secundaria": (0.12, -0.03), "nivel__universitario": (-0.08, 0.17),
    "tipo_ia__adaptativo": (-0.08, -0.17), "tipo_ia__generativa_llm": (0.16, -0.1), "tipo_ia__tutor_inteligente": (-0.12, 0.1)}
POS_B = {
    "area__algebra": (-0.645, -0.288), "area__calculo": (0.278, 0.008), "area__discretas_logica": (-0.592, -0.338),
    "area__estadistica_probabilidad": (-0.619, -0.229), "area__geometria": (0.435, -0.043), "area__modelacion": (0.334, -0.046),
    "area__ne": (0.488, -0.205), "area__numeros": (-0.508, -0.153), "area__varias": (-0.673, -0.301), "diseno__correlacional": (-0.094, 0.046),
    "diseno__encuesta": (0.433, -0.012), "diseno__experimental": (-0.268, 0.114), "diseno__ne": (-0.47, 0.295),
    "funcion_usuario__varias": (0.337, -0.092), "nivel__ne": (0.42, 0), "nivel__posgrado": (0.06, 0), "nivel__preescolar": (-0.175, -0.043),
    "nivel__tecnico_tecnologico": (-0.492, -0.002), "nivel__varios": (-0.624, -0.198), "sentido__desfavorable": (0.06, 0),
    "sentido__favorable": (-0.43, 0.268), "sentido__mixto": (0.4, -0.01), "sentido__no_reporta": (0.185, 0.003), "sentido__sin_efecto": (-0.587, 0.339),
    "tipo_ia__ne": (-0.406, 0.24), "tipo_ia__nlp_evaluacion": (-0.1, 0.07), "tipo_ia__otro": (-0.208, -0.207), "tipo_ia__varios": (-0.327, -0.207)}
XA, YA = (-2.75, 2.45), (-2.95, 0.9)                  # límites del panel a
XB, YB_ = (-1.8, 1.75), (YB, 0.7)                    # límites del panel b
GUIA = 0.16                                            # distancia a partir de la cual se dibuja la línea guía
W = 6.3                                                # ancho de la figura en pulgadas (\textwidth de A4 con márgenes de 2,5 cm)
IZQ, DER, ARR, ABA, SEP = 0.6, 0.08, 0.22, 0.4, 0.44  # márgenes y separación entre paneles, en pulgadas
anc = W - IZQ - DER; ha_ = anc * (YA[1] - YA[0]) / (XA[1] - XA[0]); hb_ = anc * (YB_[1] - YB_[0]) / (XB[1] - XB[0])
H = ARR + ha_ + SEP + ARR + hb_ + ABA
fig = plt.figure(figsize=(W, H))
axs = [fig.add_axes([IZQ / W, (ABA + hb_ + SEP + ARR) / H, anc / W, ha_ / H]), fig.add_axes([IZQ / W, ABA / H, anc / W, hb_ / H])]
for ax, (xl, yl) in zip(axs, ((XA, YA), (XB, YB_))):
    ax.axhline(0, color="#BBBBBB", lw=0.5, zorder=0); ax.axvline(0, color="#BBBBBB", lw=0.5, zorder=0)
    ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel(f"Dimensión 1 (bruta {dc(ine[0][2])} %; Benzécri {dc(ine[0][4])} %)", fontsize=8.5, labelpad=2)
    ax.set_ylabel(f"Dimensión 2 (bruta {dc(ine[1][2])} %; Benzécri {dc(ine[1][4])} %)", fontsize=8.5, labelpad=2)
    ax.tick_params(labelsize=8)
    for e in (ax.xaxis, ax.yaxis): e.set_major_locator(MultipleLocator(0.5)); e.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ",").replace("-", "\u2212")))
def rotular(ax, x, y, texto, d, **kw):
    dx, dy = d
    ha = "left" if dx > 0 else "right" if dx < 0 else "center"
    va = "center" if dx != 0 else "bottom" if dy > 0 else "top"
    t = ax.text(x + dx, y + dy, texto, ha=ha, va=va, zorder=5, **kw)
    if (dx * dx + dy * dy) ** 0.5 >= GUIA:
        ax.plot([x, x + dx], [y, y + dy], color="#9A9A9A", lw=0.45, zorder=2, solid_capstyle="butt")
    return t
ax = axs[0]
for v, c, n_, x, y, c1, c2 in cont:
    fuerte = c1 > prom or c2 > prom
    ax.scatter(x, y, s=tam(n_), color=colv[v], alpha=0.85, edgecolor="white", linewidth=0.5, zorder=3)
    rotular(ax, x, y, nombre(v, c), POS_A[f"{v}__{c}"], fontsize=8.5, color=colv[v] if fuerte else "#3A3A3A", fontweight="bold" if fuerte else "normal")
ax.set_title(f"a) Categorías activas (en negrita, contribución > {dc(prom)} % en algún eje)", fontsize=9.5, loc="left", pad=4)
ley = [Line2D([], [], ls="", marker="o", ms=6, color=colv[v], label=NOMV[v]) for v in ACT]
la = ax.legend(handles=ley, loc="upper left", bbox_to_anchor=(0.015, 0.47), frameon=False, fontsize=8, title="Color: variable", title_fontsize=8,
               alignment="left", handletextpad=0.3, borderaxespad=0)
ax.add_artist(la)
lt = ax.legend(handles=[ax.scatter([], [], s=tam(m), color="#BBBBBB", edgecolor="white", linewidth=0.5, label=f"{m} estudios") for m in (25, 100, 400)],
               loc="upper left", bbox_to_anchor=(0.015, 0.22), frameon=False, fontsize=8, title="Tamaño: número de estudios", title_fontsize=8,
               alignment="left", ncol=3, columnspacing=1.2, handletextpad=0.5, borderaxespad=0)
ax = axs[1]
for t, v, c, n_, x, y in supb:
    mk = "s" if t == "pasiva" else "^"
    if y < YB:
        ax.scatter(x, YB + 0.035, marker="v", s=30, color=colv[v], alpha=0.6, zorder=3, clip_on=False)
        rotular(ax, x, YB + 0.035, nombre(v, c) + f" ({d2(x)}; {d2(y)}),\nfuera del panel".replace("-", "\u2212"), POS_B[f"{v}__{c}"], fontsize=8, color=colv[v], style="italic")
        continue
    ax.scatter(x, y, s=tam(n_), marker=mk, facecolor="none" if t != "pasiva" else colv[v], edgecolor=colv[v], alpha=0.8 if t != "pasiva" else 0.5, linewidth=0.8, zorder=3)
    rotular(ax, x, y, nombre(v, c) + (f" ({NOMV[v].lower()})" if c in ("ne", "varios", "varias") else ""), POS_B[f"{v}__{c}"],
            fontsize=8, color=colv[v], style="italic" if t == "pasiva" else "normal")
ax.set_title("b) Suplementarias (área y sentido) y categorías pasivas", fontsize=9.5, loc="left", pad=4)
ax.legend(handles=[Line2D([], [], ls="", marker="s", color="#888888", alpha=0.5, label="Pasiva (cursiva; color de su variable)"),
                   Line2D([], [], ls="", marker="^", mfc="none", color=colv["area"], label="Área (suplementaria)"),
                   Line2D([], [], ls="", marker="^", mfc="none", color=colv["sentido"], label="Sentido (suplementaria)")],
          loc="lower right", frameon=False, fontsize=8, handletextpad=0.3, borderaxespad=0.3)
fig.savefig(FIG / "fig_acm.pdf", metadata={"CreationDate": None}); plt.close(fig)  # sin fecha: dos corridas dan el mismo archivo
print("n =", n, "| activas", len(act), "| promedio de contribución", round(prom, 2), "| pasivas", [(k, int(Z[k].sum())) for k in pas], "| inercia:", ine[:3]); print("contrib. por variable:", cv)
