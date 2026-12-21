"""P12. Validación posterior del protocolo final: el autor decide a ciegas 40 registros nuevos y se compara con la decisión final
del cribado (screening/estado_final.csv). Kappa de Cohen sobre incluir vs. no incluir (excluir, D y DD cuentan como no incluir),
con IC 95 % bootstrap percentil (5 000 remuestreos de registros con numpy.random.RandomState, semilla 20261218,
registros ordenados por rid; percentiles 2,5 y 97,5 de numpy.percentile). Reproduce el cálculo hecho en Claude Science el 18-dic.
Lee screening/validacion_autor.csv (separador ';', primera línea = título) y screening/estado_final.csv.
Las decisiones del autor con errores tipográficos ('Exlcuir', 'Excliuir') se leen como excluir.
Escribe outputs/tablas/validacion.csv (rid, autor, final, codigos) y outputs/validacion_resumen.csv (cifras que lee 22).
La muestra de 40 (semilla 20261217) se sacó antes, fuera de los scripts numerados; este script solo la compara.
Versión pública: lee datos/cribado/validacion_autor_decisiones.csv (rid, decision, codigo; sin título ni resumen) y
datos/cribado/estado_final.csv; escribe resultados/tablas/validacion.csv y validacion_resumen.csv."""
# Versión del repositorio público: rutas relativas a la raíz; lee solo de datos/ y escribe solo en resultados/.
import csv
import numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2]
TAB = R / "resultados/tablas"; TAB.mkdir(parents=True, exist_ok=True)
SEMILLA, B = 20261218, 5000
with open(R / "datos/cribado/validacion_autor_decisiones.csv", encoding="utf-8-sig", newline="") as f:
    filas = list(csv.reader(f))
assert filas[0] == ["rid", "decision", "codigo"]
filas = [None, None] + [[r[0], "", "", r[1], r[2]] for r in filas[1:]]  # mismas posiciones que el archivo original (rid;titulo;resumen;decision;codigo)
NORM = {"incluir": "incluir", "excluir": "excluir", "exlcuir": "excluir", "excliuir": "excluir", "d": "D"}
U = {r[0]: (NORM[r[3].strip().lower()], r[4].strip()) for r in filas[2:]}
assert len(U) == 40
with open(R / "datos/cribado/estado_final.csv", encoding="utf-8-sig", newline="") as f:
    F = {r["rid"]: (r["estado"], r["codigo"]) for r in csv.DictReader(f)}
assert all(k in F for k in U)
rids = sorted(U)
a = [U[k][0] == "incluir" for k in rids]; b = [F[k][0] == "incluir" for k in rids]
def kappa(idx):
    n = len(idx); x = [a[i] for i in idx]; y = [b[i] for i in idx]
    po = sum(p == q for p, q in zip(x, y)) / n; pa, pb = sum(x) / n, sum(y) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return po, ((po - pe) / (1 - pe) if pe < 1 else float("nan"))
po, k = kappa(range(len(rids)))
rng = np.random.RandomState(SEMILLA); bs = []
for _ in range(B):
    kk = kappa(list(rng.randint(0, len(rids), len(rids))))[1]
    if kk == kk: bs.append(kk)
lo, hi = np.percentile(bs, [2.5, 97.5])
des = [r for r, p, q in zip(rids, a, b) if p != q]
with open(TAB / "validacion.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["rid", "autor", "codigo_autor", "final", "codigo_final", "acuerdo"])
    for r, p, q in zip(rids, a, b): w.writerow([r, *U[r], *F[r], "si" if p == q else "no"])
res = {"n": len(rids), "autor_incluye": sum(a), "final_incluye": sum(b), "acuerdo": f"{po:.3f}", "kappa": f"{k:.3f}",
       "ic_inf": f"{lo:.3f}", "ic_sup": f"{hi:.3f}", "remuestreos": B, "remuestreos_validos": len(bs), "semilla": SEMILLA,
       "desacuerdos": len(des), "desacuerdos_rid": ";".join(des)}
with open(TAB / "validacion_resumen.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(res); w.writerow(res.values())
print(res)
