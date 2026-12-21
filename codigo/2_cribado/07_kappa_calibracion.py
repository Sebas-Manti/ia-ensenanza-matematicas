"""P3. Kappa de Cohen (incluir vs. no incluir) entre A, B y autor, antes y después de la revisión del autor.
Lee screening/calibracion_{A,B,autor}.csv. Escribe outputs/kappa_calibracion.csv y screening/calibracion_desacuerdos.csv.
Versión pública: lee datos/cribado/calibracion_{A,B}.csv y calibracion_autor_decisiones.csv (sin título ni resumen);
escribe resultados/tablas/kappa_calibracion.csv y resultados/verificacion/calibracion_desacuerdos.csv (sin la columna titulo)."""
# Versión del repositorio público: rutas relativas a la raíz; lee solo de datos/ y escribe solo en resultados/.
import csv
from pathlib import Path
R = Path(__file__).resolve().parents[2]
CRIB = R / "datos/cribado"; TAB = R / "resultados/tablas"; VER = R / "resultados/verificacion"
TAB.mkdir(parents=True, exist_ok=True); VER.mkdir(parents=True, exist_ok=True)
def lee(n):
    with open(CRIB / f"calibracion_{n}.csv", encoding="utf-8-sig", newline="") as f:
        return {r["rid"]: r for r in csv.DictReader(f)}
A, B, U = lee("A"), lee("B"), lee("autor_decisiones")
assert list(A) == list(B) == list(U) and len(A) == 25
S = {"A": {k: (r["decision"], r["codigo"]) for k, r in A.items()},
     "B": {k: (r["decision"], r["codigo"]) for k, r in B.items()},
     "autor": {k: (r["decision"], r["codigo"]) for k, r in U.items()},
     "autor_revisado": {k: (r["decision_revisada"], r["codigo_revisado"]) for k, r in U.items()}}
def kappa(x, y):
    n = len(x); a = [x[k][0] == "incluir" for k in x]; b = [y[k][0] == "incluir" for k in x]
    t = [sum(p and q for p, q in zip(a, b)), sum(p and not q for p, q in zip(a, b)),
         sum(q and not p for p, q in zip(a, b)), sum(not p and not q for p, q in zip(a, b))]
    po = (t[0] + t[3]) / n; pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return t, po, (po - pe) / (1 - pe) if pe < 1 else float("nan")
with open(TAB / "kappa_calibracion.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow("par n ambos_incluir solo_1 solo_2 ninguno acuerdo kappa mismo_codigo".split())
    for x, y in (("A", "B"), ("autor", "A"), ("autor", "B"), ("autor_revisado", "A"), ("autor_revisado", "B")):
        t, po, k = kappa(S[x], S[y]); m = sum(S[x][r] == S[y][r] for r in S[x])
        w.writerow([f"{x}-{y}", 25, *t, f"{po:.3f}", f"{k:.3f}", m]); print(x, y, t, round(po, 3), round(k, 3), "decision+codigo iguales:", m)
with open(VER / "calibracion_desacuerdos.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["rid", *S])
    for k in A:
        v = [" ".join(S[s][k]).strip() for s in S]
        if len(set(v)) > 1:
            w.writerow([k, *v]); print(k, v)
