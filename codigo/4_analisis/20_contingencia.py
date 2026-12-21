"""P6.6. Tablas de contingencia sobre el NÚCLEO (data/clean/incluidos_final.csv; plan v3): nivel×función, método×función, área×función.
Campos multietiqueta (nivel con varios niveles, método): un estudio cuenta en cada categoría, así que el total de la tabla puede superar el número de estudios;
se imprime y se anota. Salidas: outputs/tablas/contingencia_<campo>_funcion.{tex,csv}. Sin pruebas de asociación (fase siguiente)."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
from comun_p6 import *
N = nucleo(); n = len(N)
FUN = ["didactica", "evaluativa", "ambas"]
ORD = ["preescolar", "primaria", "secundaria", "media", "tecnico_tecnologico", "universitario", "posgrado", "varios", "ne"]
for campo in ("nivel", "metodo", "area"):
    t = collections.defaultdict(collections.Counter)
    for r in N:
        for v in valores(r, campo): t[v][r["funcion"]] += 1
    claves = [k for k in ORD if k in t] if campo == "nivel" else sorted(t, key=lambda k: -sum(t[k].values()))
    filas = [[etq(campo, k)] + [t[k][f] for f in FUN] + [sum(t[k].values())] for k in claves]
    tot = ["Total"] + [sum(t[k][f] for k in claves) for f in FUN] + [sum(sum(t[k].values()) for k in claves)]
    cab = [campo.capitalize() if campo != "metodo" else "Método"] + [etq("funcion", f) for f in FUN] + ["Total"]
    cab[0] = {"nivel": "Nivel", "metodo": "Método", "area": "Área"}[campo]
    escribir_csv(TAB / f"contingencia_{campo}_funcion.csv", cab, filas + [tot])
    tabla_tex(TAB / f"contingencia_{campo}_funcion.tex", cab, [[tex(f[0])] + [miles(x) for x in f[1:]] for f in filas], "lrrrr", pie=["Total"] + [miles(x) for x in tot[1:]])
    print(campo, "| total de celdas:", tot[-1], "| estudios:", n, "|", {f[0]: f[1:] for f in filas})
