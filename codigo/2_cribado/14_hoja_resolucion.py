"""Hoja para que el autor resuelva los desacuerdos A–B: screening/desacuerdos_con_resumen.csv
(rid, titulo, doi, resumen completo del corpus, decisión y código de A y B, gana vacía). Lee screening/desacuerdos.csv y data/clean/corpus_unificado.csv."""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (data/, screening/, outputs/) y necesita data/clean/corpus_unificado.csv (resúmenes), que no se publica. No lo corre reproducir.sh; su resultado está en datos/cribado/resolucion_autor.csv.
import csv
from pathlib import Path
csv.field_size_limit(10**9)
R = Path(__file__).resolve().parent.parent
with open(R / "screening/desacuerdos.csv", encoding="utf-8", newline="") as f:
    D = list(csv.DictReader(f))
ids = {d["rid"] for d in D}
C = {}
with open(R / "data/clean/corpus_unificado.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["rid"] in ids: C[r["rid"]] = r
with open(R / "screening/desacuerdos_con_resumen.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["rid", "titulo", "doi", "resumen", "decision_A", "codigo_A", "decision_B", "codigo_B", "gana"])
    for d in D:
        c = C[d["rid"]]
        w.writerow([d["rid"], d["titulo"], c["doi"], " ".join(c["abstract"].split()), d["decision_A"], d["codigo_A"], d["decision_B"], d["codigo_B"], ""])
print(len(D), "filas;", sum(1 for d in D if not C[d["rid"]]["abstract"].strip()), "sin resumen")
