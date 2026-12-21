"""P3. Muestra de calibración: 25 registros aleatorios de data/clean/para_lectura.csv.
Salidas: screening/calibracion.txt (rid | título | resumen | palabras clave) y
screening/calibracion_autor.csv (decision y codigo vacíos; no se sobrescribe si ya existe)."""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (data/, screening/, outputs/) y necesita data/clean/para_lectura.csv (resúmenes), que no se publica. No lo corre reproducir.sh; su resultado está en datos/cribado/calibracion_*.csv.
import csv, random
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SEMILLA, N = 20261214, 25
SCR = RAIZ / "screening"

with open(RAIZ / "data/clean/para_lectura.csv", encoding="utf-8-sig", newline="") as f:
    filas = sorted(csv.DictReader(f), key=lambda r: r["rid"])
muestra = sorted(random.Random(SEMILLA).sample(filas, N), key=lambda r: r["rid"])

def limpio(t):
    return " ".join((t or "").replace("|", "/").split())

with open(SCR / "calibracion.txt", "w", encoding="utf-8") as f:
    for r in muestra:
        f.write(" | ".join(limpio(r[c]) for c in ("rid", "titulo", "resumen", "palabras_clave")) + "\n")

autor = SCR / "calibracion_autor.csv"
if autor.exists():
    print("calibracion_autor.csv ya existe: no se toca")
else:
    with open(autor, "w", encoding="utf-8-sig", newline="") as f:  # BOM: tildes correctas en Excel
        w = csv.writer(f)
        w.writerow(["rid", "titulo", "resumen", "decision", "codigo"])
        for r in muestra:
            w.writerow([r["rid"], limpio(r["titulo"]), limpio(r["resumen"]), "", ""])
print(len(filas), "registros;", len(muestra), "en la muestra")
