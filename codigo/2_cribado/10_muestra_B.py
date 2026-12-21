"""P5 recortada. Arma la muestra de B desde screening/A_corregido.csv:
todos los dudosos + 20 % de los incluidos + 20 % de los excluidos (semilla 20261214). Los duplicados no entran.
Escribe screening/B_muestra/lote_B_NN.txt (rid | título | resumen | palabras clave, orden aleatorio, SIN decisiones de A)
y screening/B_muestra_estratos.csv (rid, estrato; solo para el análisis, no se le da a B)."""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (data/, screening/, outputs/) y necesita data/clean/para_lectura.csv (resúmenes), que no se publica. No lo corre reproducir.sh; su resultado está en datos/cribado/B_muestra_estratos.csv.
import csv, random
from pathlib import Path
R = Path(__file__).resolve().parent.parent
SEMILLA, TAM = 20261214, 125
with open(R / "screening/A_corregido.csv", encoding="utf-8", newline="") as f:
    A = list(csv.DictReader(f))
with open(R / "data/clean/para_lectura.csv", encoding="utf-8-sig", newline="") as f:
    L = {r["rid"]: r for r in csv.DictReader(f)}
rng = random.Random(SEMILLA)
est = []
for dec, frac, nombre in (("dudoso", 1.0, "dudoso"), ("incluir", 0.2, "incluido"), ("excluir", 0.2, "excluido")):
    ids = sorted(r["rid"] for r in A if r["decision"] == dec)
    k = len(ids) if frac == 1 else round(frac * len(ids))
    est += [(i, nombre) for i in sorted(rng.sample(ids, k))]
    print(nombre, "de", len(ids), "->", k)
orden = est[:]; rng.shuffle(orden)
d = R / "screening/B_muestra"; d.mkdir(exist_ok=True)
for v in d.glob("lote_B_*.txt"): v.unlink()
lim = lambda t: " ".join((t or "").replace("|", "/").split())
for i in range(0, len(orden), TAM):
    with open(d / f"lote_B_{i // TAM + 1:02d}.txt", "w", encoding="utf-8") as f:
        for rid, _ in orden[i:i + TAM]:
            r = L[rid]; f.write(" | ".join([rid] + [lim(r[c]) for c in ("titulo", "resumen", "palabras_clave")]) + "\n")
with open(R / "screening/B_muestra_estratos.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["rid", "estrato"]); w.writerows(sorted(est))
print("total:", len(orden), "lotes:", -(-len(orden) // TAM))
