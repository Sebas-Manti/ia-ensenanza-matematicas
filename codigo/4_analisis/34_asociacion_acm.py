"""34 · Fase C (P11): asociación entre variables categóricas y, como análisis de SENSIBILIDAD (anexo), ACM de casos
completos del núcleo. El ACM principal (705 estudios, ACM específica) está en 35_acm_especifica.py.
Variables (una categoría por estudio):
  nivel            (codificación de la lectura; dos o más niveles o «varios» → varios)
  area             (codificación de la lectura)
  funcion_usuario  (enseñanza, aprendizaje, evaluación por el estudiante, evaluación por el docente; si le aplican
                    dos o más → varias)
  diseno, sentido  (Fase B, desde el resumen: screening/R_unido.csv)
«ne» y «no_reporta» se tratan como dato faltante: cada prueba usa los casos completos del par, y el ACM los casos
completos de las cinco variables. En cada análisis, las categorías con menos de 5 casos se agrupan en «otras»; en el
ACM, si «otras» sigue con menos de 5 casos, esos estudios se excluyen.
Pruebas: chi cuadrado de independencia, con la V de Cramér como tamaño del efecto en todos los pares; si más del 20 % de las frecuencias esperadas es < 5, el valor p se
estima por permutación (prueba exacta por Monte Carlo, 10 000 réplicas, semilla 20261214) en lugar del chi cuadrado
asintótico (Fisher solo aplica a tablas 2×2, y no hay ninguna). Los p de los 10 pares se ajustan por comparaciones
múltiples con Holm (p_holm).
Multietiqueta en el ACM: `metodo` (lectura) y `analisis` (Fase B) entran como variables SUPLEMENTARIAS, una indicadora
0/1 por categoría (presente/ausente), sin peso en los ejes. Razón: un estudio puede tener varias etiquetas y el
libro de códigos no marca una principal (reducirlas sería una decisión no codificada); como activas, cada indicadora
contaría como una variable más y los estudios con más etiquetas pesarían más. Coordenada de una categoría
suplementaria = media de las coordenadas principales de los estudios que la tienen, dividida por la raíz del valor
propio (relación baricéntrica). Se muestran las de ≥ 5 casos, sin `ne`.
ACM con prince (indicadora completa); se reporta la inercia bruta y la corregida de Benzécri y de Greenacre
(valores propios > 1/J corregidos; porcentaje de Benzécri sobre la suma de los corregidos, de Greenacre sobre la
inercia total ajustada).
Salidas: outputs/tablas/asociacion.{csv,tex}, outputs/tablas/acm_cc_inercia.{csv,tex}, outputs/tablas/acm_cc_contribuciones.{csv,tex}, outputs/tablas/acm_cc_suplementarias.{csv,tex},
outputs/fig_acm_cc.pdf."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
import itertools, warnings
import numpy as np, pandas as pd
from scipy.stats import chi2_contingency
import prince
from comun_p6 import *
warnings.filterwarnings("ignore")
SEM, MINC, NSIM = 20261214, 5, 10000
N = {r["rid"]: r for r in nucleo()}; FB = {r["rid"]: r for r in leer(EXT / "R_unido.csv")}
FU = [("ensenanza", "didactica", "docente"), ("aprendizaje", "didactica", "estudiante"), ("eval_estudiante", "evaluativa", "estudiante"), ("eval_docente", "evaluativa", "docente")]
def fu(r):
    k = [c for c, f, u in FU if r["funcion"] in (f, "ambas") and r["usuario_ia"] in (u, "ambos")]
    return k[0] if len(k) == 1 else "varias"
def nivel(v): return "varios" if (";" in v or v == "varios") else v
D = pd.DataFrame([{"rid": i, "nivel": nivel(N[i]["nivel"]), "area": N[i]["area"], "funcion_usuario": fu(N[i]),
                   "diseno": FB[i]["diseno"], "sentido": FB[i]["sentido"]} for i in sorted(N)]).set_index("rid")
VARS = ["nivel", "area", "funcion_usuario", "diseno", "sentido"]
NOMV = {"nivel": "Nivel", "area": "Área", "funcion_usuario": "Función-usuario", "diseno": "Diseño", "sentido": "Sentido"}
D = D.replace({"ne": np.nan, "no_reporta": np.nan})
def agrupa(s):
    c = s.value_counts(); poco = c[c < MINC].index
    return s.where(~s.isin(poco), "otras")
ETF = {"ensenanza": "enseñanza", "aprendizaje": "aprendizaje", "eval_estudiante": "eval. estudiante", "eval_docente": "eval. docente", "varias": "varias"}
# ---- pruebas por pares ----
rng = np.random.default_rng(SEM); filas = []
for a, b in itertools.combinations(VARS, 2):
    X = D[[a, b]].dropna(); X = X.assign(**{a: agrupa(X[a]), b: agrupa(X[b])})
    t = pd.crosstab(X[a], X[b]); n = int(t.values.sum())
    chi2, p, gl, esp = chi2_contingency(t, correction=False)
    v = float(np.sqrt(chi2 / (n * (min(t.shape) - 1))))
    metodo = "chi2"
    if (esp < 5).mean() > 0.2:
        xa, xb = X[a].to_numpy(), X[b].to_numpy(); mayor = 0
        for _ in range(NSIM):
            c2 = chi2_contingency(pd.crosstab(xa, rng.permutation(xb)), correction=False)[0]; mayor += c2 >= chi2 - 1e-9
        p, metodo = (mayor + 1) / (NSIM + 1), "monte_carlo"
    filas.append([a, b, n, t.shape[0], t.shape[1], round(chi2, 2), gl, p, round(v, 3), metodo])
orden = sorted(range(len(filas)), key=lambda i: filas[i][7]); m = len(filas); acum = 0
for r_, i in enumerate(orden):
    acum = max(acum, min(1, (m - r_) * filas[i][7])); filas[i].append(acum)
escribir_csv(TAB / "asociacion.csv", ["var1", "var2", "n", "filas", "columnas", "chi2", "gl", "p", "v_cramer", "metodo_p", "p_holm"], filas)
fp = lambda p: "< 0,001" if p < 0.001 else f"{p:.3f}".replace(".", ",")
tabla_tex(TAB / "asociacion.tex", ["Variables", "$n$", "Tabla", "$\\chi^2$", "gl", "$p$", "$p$ (Holm)", "V de Cramér"],
          [[f"{NOMV[a]} × {NOMV[b]}", n, f"{r}×{c}", f"{x:.2f}".replace(".", ","), g, fp(p) + ("$^\\dagger$" if m == "monte_carlo" else ""), fp(ph), f"{v:.2f}".replace(".", ",")]
           for a, b, n, r, c, x, g, p, v, m, ph in sorted(filas, key=lambda f: -f[8])], "lrrrrrrr")
# ---- ACM ----
A = D[VARS].dropna().copy()
for v in VARS: A[v] = agrupa(A[v])
for _ in range(3):  # si «otras» sigue con < 5 casos, esos estudios salen del ACM (evita modalidades raras que dominan los ejes)
    for v in VARS:
        c = A[v].value_counts(); A = A[~A[v].isin(c[c < MINC].index)]
print("ACM: casos completos", len(D[VARS].dropna()), "| usados", len(A))
A["funcion_usuario"] = A["funcion_usuario"].map(lambda x: ETF.get(x, x))
K = sum(A[v].nunique() for v in VARS); J = len(VARS); ndim = 5
acm = prince.MCA(n_components=K - J, random_state=SEM, correction=None).fit(A)  # todas las dimensiones (para Greenacre)
eig = np.array(acm.eigenvalues_); tot = (K - J) / J
assert abs(eig.sum() - tot) < 1e-6
benz = np.array([((J / (J - 1)) * (l - 1 / J)) ** 2 if l > 1 / J else 0 for l in eig])
gre_tot = (J / (J - 1)) * (np.sum(eig ** 2) - (K - J) / J ** 2)
ine = [[d + 1, round(float(l), 4), round(100 * l / tot, 1), round(float(b), 5), round(100 * b / benz.sum(), 1), round(100 * b / gre_tot, 1)]
       for d, (l, b) in enumerate(zip(eig[:ndim], benz[:ndim]))]
escribir_csv(TAB / "acm_cc_inercia.csv", ["dimension", "valor_propio", "inercia_pct", "valor_benzecri", "inercia_benzecri_pct", "inercia_greenacre_pct"], ine)
dc = lambda x: f"{x:.1f}".replace(".", ",")
tabla_tex(TAB / "acm_cc_inercia.tex", ["Dimensión", "Valor propio", "\\% inercia bruta", "\\% Benzécri", "\\% Greenacre"],
          [[d, f"{l:.3f}".replace(".", ","), dc(p), dc(bp), dc(gp)] for d, l, p, _, bp, gp in ine], "rrrrr")
# ---- suplementarias multietiqueta (indicadoras 0/1) ----
F = acm.row_coordinates(A); sup = []
ETS = {"metodo": lambda c: etq("metodo", c), "analisis": lambda c: {"comparacion": "comparación", "correlacion": "correlación", "categorizacion": "categorización",
       "descriptivo": "descriptivo", "metricas_sistema": "métricas de sistema"}.get(c, c)}
for v, fuente in (("metodo", N), ("analisis", FB)):
    for c in sorted({x for i in A.index for x in fuente[i][v].split(";") if x and x != "ne"}):
        tiene = [i for i in A.index if c in fuente[i][v].split(";")]
        if len(tiene) < MINC: continue
        g = F.loc[tiene, [0, 1]].mean() / np.sqrt(eig[:2])
        sup.append([v, c, len(tiene), round(float(g[0]), 3), round(float(g[1]), 3)])
escribir_csv(TAB / "acm_cc_suplementarias.csv", ["variable", "categoria", "n", "coord_d1", "coord_d2"], sup)
tabla_tex(TAB / "acm_cc_suplementarias.tex", ["Variable (suplementaria)", "Categoría", "$n$", "Coord. 1", "Coord. 2"],
          [["Método" if v == "metodo" else "Análisis", tex(ETS[v](c)), n_, f"{x:.2f}".replace(".", ","), f"{y:.2f}".replace(".", ",")] for v, c, n_, x, y in sup], "llrrr")
co = acm.column_coordinates(A); ct = acm.column_contributions_
modal = A.melt().value_counts().rename("n")
cont = []
for idx in co.index:
    var, cat = idx.split("__", 1) if "__" in idx else idx.split("_", 1)
    cont.append([var, cat, int(modal.get((var, cat), 0)), round(float(co.loc[idx, 0]), 3), round(float(co.loc[idx, 1]), 3),
                 round(100 * float(ct.loc[idx, 0]), 1), round(100 * float(ct.loc[idx, 1]), 1)])
escribir_csv(TAB / "acm_cc_contribuciones.csv", ["variable", "categoria", "n", "coord_d1", "coord_d2", "contrib_d1_pct", "contrib_d2_pct"], cont)
ETC = lambda v, c: ETF.get(c, c) if v == "funcion_usuario" else (etq(v, c) if v in ("nivel", "area") else c.replace("_", " "))
tabla_tex(TAB / "acm_cc_contribuciones.tex", ["Variable", "Categoría", "$n$", "Coord. 1", "Coord. 2", "Contrib. 1 (\\%)", "Contrib. 2 (\\%)"],
          [[NOMV[v], tex(ETC(v, c)), n_, f"{x:.2f}".replace(".", ","), f"{y:.2f}".replace(".", ","), dc(c1), dc(c2)] for v, c, n_, x, y, c1, c2 in
           sorted(cont, key=lambda f: (VARS.index(f[0]), -f[5]))], "llrrrrr")
# ---- mapa factorial ----
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
estilo(); fig, ax = plt.subplots(figsize=(6.4, 5.2))
colv = dict(zip(VARS, [COL["azul"], COL["naranja"], COL["verde"], COL["rosa"], COL["gris"]]))
for v, c, n_, x, y, c1, c2 in cont:
    ax.scatter(x, y, s=12 + 2 * n_ ** 0.8, color=colv[v], alpha=0.75, edgecolor="white", linewidth=0.4)
    ax.annotate(ETC(v, c), (x, y), xytext=(3, 3), textcoords="offset points", fontsize=6.5, color=colv[v])
for v, c, n_, x, y in sup:
    ax.scatter(x, y, marker="^", s=18, facecolor="none", edgecolor="#444444", linewidth=0.6)
    ax.annotate(ETS[v](c), (x, y), xytext=(3, -7), textcoords="offset points", fontsize=6, color="#444444", style="italic")
ax.scatter([], [], marker="^", facecolor="none", edgecolor="#444444", label="Método / análisis (suplementarias)")
ax.axhline(0, color="#BBBBBB", lw=0.5); ax.axvline(0, color="#BBBBBB", lw=0.5)
ax.set_xlabel(f"Dimensión 1 (bruta {dc(ine[0][2])} %; Greenacre {dc(ine[0][5])} %)"); ax.set_ylabel(f"Dimensión 2 (bruta {dc(ine[1][2])} %; Greenacre {dc(ine[1][5])} %)")
for v in VARS: ax.scatter([], [], color=colv[v], label=NOMV[v])
ax.legend(frameon=False, loc="best", fontsize=7)
fig.savefig(FIG / "fig_acm_cc.pdf"); plt.close(fig)
print("pruebas:", [(f[0], f[1], f[2], f[8], round(f[10], 4)) for f in filas])
print("ACM n =", len(A), "| categorías activas", K, "| inercia:", ine[:3])
