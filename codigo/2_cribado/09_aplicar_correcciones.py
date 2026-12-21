"""P5. Aplica las decisiones del autor sobre la lectura de A, sin tocar screening/A/*.csv.
Lee screening/A_unido.csv, screening/correcciones_autor.csv y screening/duplicados_manual.csv.
Escribe screening/A_corregido.csv (los duplicados llevan decision=duplicado, codigo=DUP) e imprime conteos."""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (screening/). No lo corre reproducir.sh; su resultado está en datos/cribado/A_corregido.csv.
import csv, collections
from pathlib import Path
R = Path(__file__).resolve().parent.parent
def lee(p):
    with open(R / p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
A = lee("screening/A_unido.csv"); cols = list(A[0])
fix = {r["rid"]: r for r in lee("screening/correcciones_autor.csv")}
dup = {r["rid"] for r in lee("screening/duplicados_manual.csv")}
for r in A:
    c = fix.get(r["rid"])
    if c and c["decision"]:
        for k in cols[3:]: r[k] = ""
        r["decision"], r["codigo"] = c["decision"], c["codigo"]
    elif c and c["diseno"]:
        r["diseno"] = c["diseno"]
    if r["rid"] in dup:
        for k in cols[3:]: r[k] = ""
        r["decision"], r["codigo"] = "duplicado", "DUP"
with open(R / "screening/A_corregido.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(A)
print("decision:", dict(collections.Counter(r["decision"] for r in A)))
print("dudoso:", dict(collections.Counter(r["codigo"] for r in A if r["decision"] == "dudoso")))
print("excluir:", dict(sorted(collections.Counter(r["codigo"] for r in A if r["decision"] == "excluir").items())))
