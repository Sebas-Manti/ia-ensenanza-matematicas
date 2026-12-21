"""P4. Valida y une screening/A/lote_NN.csv. Comprueba ids completos y únicos contra data/clean/para_lectura.csv.
Escribe screening/A_unido.csv, outputs/conteos_P4.csv e imprime los conteos. Las etiquetas se validan con 06_validar_codificacion.py.
Versión pública: los lotes de lectura (con resúmenes) y los lotes sueltos de A no se publican. Se parte de datos/cribado/A_unido.csv
(la unión ya validada), se comprueban los ids contra datos/corpus.csv y se escribe resultados/tablas/conteos_P4.csv.
Repetir la validación de formato y la unión requiere los lotes del proyecto de trabajo."""
# Versión del repositorio público: rutas relativas a la raíz; lee solo de datos/ y escribe solo en resultados/.
import csv, collections
from pathlib import Path
R = Path(__file__).resolve().parents[2]
TAB = R / "resultados/tablas"; TAB.mkdir(parents=True, exist_ok=True)
with open(R / "datos/cribado/A_unido.csv", encoding="utf-8-sig", newline="") as f:
    filas = list(csv.DictReader(f))
with open(R / "datos/corpus.csv", encoding="utf-8-sig", newline="") as f:
    esperados = [r["rid"] for r in csv.DictReader(f)]
ids = [r["rid"] for r in filas]
print("filas:", len(ids), "únicos:", len(set(ids)), "esperados:", len(esperados),
      "faltan:", len(set(esperados) - set(ids)), "sobran:", len(set(ids) - set(esperados)))
c = collections.Counter(r["decision"] for r in filas)
ce = collections.Counter(r["codigo"] for r in filas if r["decision"] == "excluir")
cd = collections.Counter(r["codigo"] for r in filas if r["decision"] == "dudoso")
with open(TAB / "conteos_P4.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["grupo", "valor", "n"])
    for g, cc in (("decision", c), ("codigo_excluir", ce), ("codigo_dudoso", cd)):
        for k, v in sorted(cc.items()):
            w.writerow([g, k, v])
print("decision:", dict(c)); print("excluir:", dict(sorted(ce.items()))); print("dudoso:", dict(cd))
