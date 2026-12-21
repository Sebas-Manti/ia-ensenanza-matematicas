"""P6.4 (plan v3). Países de afiliación y mapa de densidad, en dos niveles: corpus (registros leídos) y núcleo (incluidos tras la lectura).
1) [Proyecto de trabajo; aquí se lee el resultado, ver abajo] Completa los países que metadatos.csv deja en 'ne' (en todo el corpus) buscando en data/raw por DOI: códigos de país de OpenAlex y de Dimensions y,
   si no hay, el país escrito al final (o dentro) de las cadenas de afiliación de OpenAlex, Dimensions y Scopus.
   Los registros sin DOI no se pueden vincular y quedan sin país. Escribe data/clean/paises_completados.csv (solo los que estaban en 'ne').
2) Mapa coroplético (Natural Earth 1:110m de data/raw/geo) con recuadro de América Latina, un panel por nivel; conteo completo: cada registro
   cuenta una vez en cada país distinto de sus autores. Escribe outputs/fig_mapa_paises.pdf y outputs/tablas/paises.{tex,csv}."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
import sys, re, csv, collections
from comun_p6 import *
# Paso 1 (versión pública). En el proyecto de trabajo este script completaba los países 'ne' leyendo por DOI las exportaciones
# de OpenAlex, Dimensions y Scopus y escribía data/clean/paises_completados.csv. Las exportaciones de Scopus y Dimensions no se
# publican (licencia), así que aquí se lee ese resultado ya calculado: datos/extraccion/paises_completados.csv.
# Rehacer el paso 1 requiere exportaciones propias de Scopus/Dimensions.
I = corpus(); NUC = {r["rid"] for r in nucleo()}
M = {r["rid"]: r for r in I}
PC = leer(EXT / "paises_completados.csv")
falt = {r["rid"] for r in I if M[r["rid"]]["pais"] in ("ne", "")}
assert falt == {r["rid"] for r in PC}, "paises_completados.csv no corresponde a los registros sin país"
fin = {r["rid"]: r["pais_final"] for r in PC}; vias = {r["rid"]: r["via"] for r in PC}
print("corpus: registros sin país en metadatos:", len(falt),
      "| completados:", sum(v != "ne" for v in fin.values()), "| siguen sin país:", sum(v == "ne" for v in fin.values()),
      dict(collections.Counter(vias.values())))
pais = {r["rid"]: (fin[r["rid"]] if r["rid"] in fin else M[r["rid"]]["pais"]) for r in I}
pais.update({k: v for k, v in correcciones_pais().items() if k in pais})  # correcciones del autor (screening/correcciones_pais.csv)
NIV = [("corpus", "Corpus", list(pais)), ("nucleo", "Núcleo", [k for k in pais if k in NUC])]
CNT = {k: collections.Counter(c for rid in ids if pais[rid] != "ne" for c in pais[rid].split(";")) for k, _, ids in NIV}
for k, nombre, ids in NIV:
    sin = sum(pais[rid] == "ne" for rid in ids)
    print(nombre, "| registros:", len(ids), "| con país:", len(ids) - sin, "| sin país:", sin, "| países distintos:", len(CNT[k]), "| asignaciones (conteo completo):", sum(CNT[k].values()))
# ---- mapa ----
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patches as mp
from matplotlib.colors import ListedColormap, BoundaryNorm
import geopandas as gpd
estilo()
g = gpd.read_file(GEO / "ne_110m_admin_0_countries.geojson")
g["iso"] = [ (a if isinstance(a, str) and re.fullmatch(r"[A-Z]{2}", a) else b) for a, b in zip(g["ISO_A2_EH"], g["ISO_A2"])]
g = g[g["iso"] != "AQ"].copy()
dibujados = set(g["iso"])
LIM = [0, 1, 2, 5, 10, 25, 50, 100, 10**6]; ETQ_C = ["Sin registros", "1", "2–4", "5–9", "10–24", "25–49", "50–99", "100 o más"]
cols = ["#EDEDED", "#D6E6F2", "#A9CCE3", "#6FA8CE", "#3A7FB5", "#1D5A94", "#0B3A6B", "#061F3D"]
norm = BoundaryNorm(LIM, len(cols)); cmap = ListedColormap(cols)
fig = plt.figure(figsize=(7.4, 7.6))
for j, (k, nombre, ids) in enumerate(NIV):
    y0 = 0.53 - 0.47 * j
    g["n"] = g["iso"].map(CNT[k]).fillna(0).astype(int)
    ax = fig.add_axes([0, y0, 1, 0.45])
    g.plot(column="n", cmap=cmap, norm=norm, linewidth=0.2, edgecolor="white", ax=ax)
    ax.set_xlim(-170, 180); ax.set_ylim(-58, 84); ax.axis("off")
    ax.set_title(f"{'ab'[j]}) {nombre} (n = {len(ids):,})".replace(",", " "), loc="left", fontsize=9)
    ax.add_patch(mp.Rectangle((-118, -56), 86, 89, fill=False, ec=COL["naranja"], lw=0.9))
    ia = fig.add_axes([0.02, y0 + 0.01, 0.25, 0.20]); g.plot(column="n", cmap=cmap, norm=norm, linewidth=0.2, edgecolor="white", ax=ia)
    ia.set_xlim(-118, -32); ia.set_ylim(-56, 33); ia.set_xticks([]); ia.set_yticks([])
    for sp_ in ia.spines.values(): sp_.set_visible(True); sp_.set_color(COL["naranja"]); sp_.set_linewidth(0.9)
    ia.set_title("América Latina", fontsize=7, pad=2, color=COL["naranja"])
h = [mp.Patch(fc=cols[i], ec="#999999", lw=0.3, label=ETQ_C[i]) for i in range(len(cols))]
fig.legend(handles=h, loc="lower center", ncol=8, frameon=False, fontsize=7, title="Registros por país de afiliación de los autores (conteo completo)", title_fontsize=7.5, bbox_to_anchor=(0.5, -0.02))
fig.savefig(FIG / "fig_mapa_paises.pdf"); plt.close(fig)
NOM = {r["ISO_A2_EH"]: r["NAME"] for _, r in g.iterrows()}
nC, nN = len(NIV[0][2]), len(NIV[1][2])
top = sorted(set(CNT["corpus"]) | set(CNT["nucleo"]), key=lambda c: (-CNT["corpus"][c], -CNT["nucleo"][c], c))
no_dib = {c: CNT["corpus"][c] for c in top if c not in dibujados}
pc = lambda a, b: f"{100 * a / b:.1f}".replace(".", ",")
fl = [[tex(NOM.get(c, c) + (" (no dibujado)" if c in no_dib else "")), miles(CNT["corpus"][c]), pc(CNT["corpus"][c], nC), miles(CNT["nucleo"][c]), pc(CNT["nucleo"][c], nN)] for c in top[:20]]
tabla_tex(TAB / "paises.tex", ["País", "Corpus $n$", "\\%", "Núcleo $n$", "\\%"], fl, "lrrrr")
escribir_csv(TAB / "paises.csv", ["iso2", "pais", "n_corpus", "n_nucleo", "dibujado"], [[c, NOM.get(c, c), CNT["corpus"][c], CNT["nucleo"][c], c in dibujados] for c in top])
print("top 10 corpus:", [(NOM.get(c, c), CNT["corpus"][c], CNT["nucleo"][c]) for c in top[:10]])
print("países con registros no dibujados en el mapa (escala 1:110m):", no_dib)
