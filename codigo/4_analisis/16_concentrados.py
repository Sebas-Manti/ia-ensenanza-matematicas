"""P6.2. Concentrados sobre el NÚCLEO (data/clean/incluidos_final.csv, n = 705; plan v3): nivel, subrama, área, contenido, función, método
(y usuario de la IA y tipo de IA como apoyo). Escribe outputs/tablas/concentrado_<campo>.tex y .csv.
Campos multietiqueta (subrama, método, tipo_ia y nivel con varios niveles declarados): un estudio cuenta en cada categoría;
los porcentajes son sobre el número de estudios del núcleo y por eso pueden sumar más de 100 %."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
from comun_p6 import *
N = nucleo(); n = len(N)
ORDEN_NIVEL = ["preescolar", "primaria", "secundaria", "media", "tecnico_tecnologico", "universitario", "posgrado", "varios", "ne"]
res = {}
for campo in ("nivel", "subrama", "area", "funcion", "metodo", "usuario_ia", "tipo_ia"):
    c = frecuencias(N, campo)
    claves = [k for k in ORDEN_NIVEL if k in c] + [k for k in c if k not in ORDEN_NIVEL] if campo == "nivel" else [k for k, _ in c.most_common()]
    filas = [[tex(etq(campo, k)), c[k], f"{100 * c[k] / n:.1f}".replace(".", ",")] for k in claves]
    tabla_tex(TAB / f"concentrado_{campo}.tex", ["Categoría", "$n$", "\\%"], [[a, miles(b), cc] for a, b, cc in filas], "lrr")
    escribir_csv(TAB / f"concentrado_{campo}.csv", ["categoria", "n", "porcentaje_del_nucleo"], [[etq(campo, k), c[k], f"{100 * c[k] / n:.1f}"] for k in claves])
    res[campo] = {etq(campo, k): c[k] for k in claves}
# Contenido: texto libre de la lectura; se normaliza (minúsculas, sin punto final) y se listan los 25 más frecuentes
cont = collections.Counter(r["contenido"].strip().lower().rstrip(".") for r in N)
ne = cont.pop("ne", 0)
filas = [[tex(k), miles(v)] for k, v in cont.most_common(25)]
tabla_tex(TAB / "concentrado_contenido.tex", ["Contenido (texto libre, normalizado)", "$n$"], filas, "lr",
          pie=[f"No especifica", miles(ne)])
escribir_csv(TAB / "concentrado_contenido.csv", ["contenido", "n"], [[k, v] for k, v in cont.most_common()] + [["ne", ne]])
# Currículo = área + contenido: área × contenido más frecuente por área
por_area = collections.defaultdict(collections.Counter)
for r in N: por_area[etq("area", r["area"])][r["contenido"].strip().lower().rstrip(".")] += 1
escribir_csv(TAB / "concentrado_curriculo_area_contenido.csv", ["area", "n_area", "contenidos_mas_frecuentes"],
             [[a, sum(c.values()), "; ".join(f"{k} ({v})" for k, v in c.most_common(5))] for a, c in sorted(por_area.items(), key=lambda x: -sum(x[1].values()))])
print("núcleo:", n)
for campo, d in res.items(): print(campo, d)
print("contenidos distintos:", len(cont) + (1 if ne else 0), "| ne:", ne, "| el más frecuente:", cont.most_common(3))
