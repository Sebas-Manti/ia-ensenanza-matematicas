"""P5 ampliada. De los incluidos de A (screening/A_corregido.csv) que B no leyó, toma los de diseno encuesta, cualitativo, mixto o ne
(los de diseno experimental, cuasi, diseno_evaluado o evaluacion_sistema se mantienen incluidos sin releer).
Escribe screening/B_muestra/lote_B_06.txt... (orden aleatorio, semilla 20261214, sin decisiones de A) y screening/B_muestra2_estratos.csv."""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (data/, screening/, outputs/) y necesita data/clean/para_lectura.csv (resúmenes), que no se publica. No lo corre reproducir.sh; su resultado está en datos/cribado/B_muestra2_estratos.csv.
import csv, random, collections
from pathlib import Path
R = Path(__file__).resolve().parent.parent
SEMILLA, TAM = 20261214, 125
LEER = {"encuesta", "cualitativo", "mixto", "ne"}
with open(R / "screening/A_corregido.csv", encoding="utf-8", newline="") as f:
    A = list(csv.DictReader(f))
with open(R / "data/clean/para_lectura.csv", encoding="utf-8-sig", newline="") as f:
    L = {r["rid"]: r for r in csv.DictReader(f)}
with open(R / "screening/B_muestra_estratos.csv", encoding="utf-8", newline="") as f:
    ya = {r["rid"] for r in csv.DictReader(f)}
resto = [r for r in A if r["decision"] == "incluir" and r["rid"] not in ya]
print("incluidos de A que B no leyó:", len(resto))
print("  por diseno:", dict(sorted(collections.Counter(r["diseno"] for r in resto).items())))
leer = sorted(r["rid"] for r in resto if r["diseno"] in LEER)
print("  a leer por B (encuesta, cualitativo, mixto, ne):", len(leer))
print("  se mantienen sin releer (experimental, cuasi, diseno_evaluado, evaluacion_sistema):", len(resto) - len(leer))
orden = leer[:]; random.Random(SEMILLA).shuffle(orden)
d = R / "screening/B_muestra"
for v in d.glob("lote_B_0[6-9].txt"): v.unlink()
for v in d.glob("lote_B_[1-9][0-9].txt"): v.unlink()
lim = lambda t: " ".join((t or "").replace("|", "/").split())
for i in range(0, len(orden), TAM):
    with open(d / f"lote_B_{i // TAM + 6:02d}.txt", "w", encoding="utf-8") as f:
        for rid in orden[i:i + TAM]:
            r = L[rid]; f.write(" | ".join([rid] + [lim(r[c]) for c in ("titulo", "resumen", "palabras_clave")]) + "\n")
with open(R / "screening/B_muestra2_estratos.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["rid", "estrato"]); w.writerows([[i, "incluido_B2"] for i in sorted(leer)])
print("lotes nuevos:", -(-len(orden) // TAM), "(lote_B_06 en adelante)")
