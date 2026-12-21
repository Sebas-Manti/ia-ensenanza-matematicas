"""P5. Compara A (screening/A_corregido.csv) con B (screening/B/lote_B_*.csv).
Muestra 1 = lotes B_01–B_05 (dudosos + 20 % incluidos + 20 % excluidos). Muestra 2 = lotes B_06+ (incluidos de A con diseno encuesta/cualitativo/mixto/ne).
Desacuerdo = diferencia en incluir vs. no; los dudosos de A se resuelven con la decisión de B (no cuentan como desacuerdo).
screening/desacuerdos.csv lista solo los que NO se explican por E9 (ni A ni B usan E9). Escribe también outputs/auditoria_P5.csv.
Versión pública: lee datos/cribado/B_unido.csv (unión de los lotes de B), los estratos y A_corregido.csv; no repite la validación de
formato (los lotes de lectura contienen resúmenes y no se publican). Escribe resultados/tablas/auditoria_P5.csv y, para verificar,
resultados/verificacion/{desacuerdos,desacuerdos_E9,dudoso_tras_dos_revisores}.csv (sin la columna titulo)."""
# Versión del repositorio público: rutas relativas a la raíz; lee solo de datos/ y escribe solo en resultados/.
import csv, collections
from pathlib import Path
R = Path(__file__).resolve().parents[2]
CRIB = R / "datos/cribado"; TAB = R / "resultados/tablas"; VER = R / "resultados/verificacion"
TAB.mkdir(parents=True, exist_ok=True); VER.mkdir(parents=True, exist_ok=True)
def lee(p, enc="utf-8-sig"):
    with open(p, encoding=enc, newline="") as f: return list(csv.DictReader(f))
B = [{k: v for k, v in r.items() if k != "lote"} for r in lee(CRIB / "B_unido.csv")]
est = {}
for p in ("B_muestra_estratos.csv", "B_muestra2_estratos.csv"):
    est.update({r["rid"]: r["estrato"] for r in lee(CRIB / p)})
A = {r["rid"]: r for r in lee(CRIB / "A_corregido.csv", "utf-8")}
esperados = list(est)  # registros enviados a B = los de los dos archivos de estratos
ids = [r["rid"] for r in B]
print("filas B:", len(ids), "únicos:", len(set(ids)), "esperados:", len(esperados), "faltan:", len(set(esperados) - set(ids)), "sobran:", len(set(ids) - set(esperados)))
assert all(r in est for r in ids)
cruce = collections.Counter(); des = []; e9 = []; dd = []; dd_inc = []
for b in B:
    a = A[b["rid"]]; e = est[b["rid"]]
    cruce[(e, a["decision"], b["decision"])] += 1
    if a["decision"] == "dudoso":
        if b["decision"] == "dudoso": dd.append(b["rid"])
        continue
    if a["decision"] == "incluir" and b["decision"] == "dudoso":
        dd_inc.append(b["rid"]); continue  # regla DD (decisión del autor): incluido por A y dudoso para B
    if (a["decision"] == "incluir") != (b["decision"] == "incluir"):
        fila = [b["rid"], a["decision"], a["codigo"], b["decision"], b["codigo"], e]
        (e9 if "E9" in (a["codigo"], b["codigo"]) else des).append(fila)
with open(VER / "desacuerdos.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow("rid decision_A codigo_A decision_B codigo_B estrato".split()); w.writerows(sorted(des))
with open(VER / "desacuerdos_E9.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow("rid decision_A codigo_A decision_B codigo_B estrato".split()); w.writerows(sorted(e9))
with open(VER / "dudoso_tras_dos_revisores.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["rid", "decision_A", "codigo_A", "codigo_B"])
    bb = {b["rid"]: b for b in B}
    for rid in sorted(dd + dd_inc): w.writerow([rid, A[rid]["decision"], A[rid]["codigo"], bb[rid]["codigo"]])
with open(TAB / "auditoria_P5.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["estrato", "decision_A", "decision_B", "n"])
    for (e, a, b), n in sorted(cruce.items()): w.writerow([e, a, b, n])
for e in ("dudoso", "incluido", "excluido", "incluido_B2"):
    c = collections.Counter(b["decision"] for b in B if est[b["rid"]] == e)
    if c: print(f"B sobre {e}: {dict(c)}")
ex = [b for b in B if est[b["rid"]] == "excluido"]
print("incluidos hallados por B dentro de los excluidos de A:", sum(b["decision"] == "incluir" for b in ex), "de", len(ex))
print("dudosos de A que B resuelve: incluir", sum(b["decision"] == "incluir" for b in B if est[b["rid"]] == "dudoso"),
      "| excluir", sum(b["decision"] == "excluir" for b in B if est[b["rid"]] == "dudoso"), "| DD (dudoso en A y B):", len(dd), "+ incluido en A y dudoso en B:", len(dd_inc), "= ", len(dd) + len(dd_inc))
print("desacuerdos incluir vs. no con A definido:", len(des) + len(e9), "| explicados por E9:", len(e9), "| NO explicados por E9, a resolver por el autor:", len(des), "(los dudosos de B sobre incluidos de A van a DD)")
print("  no explicados, por muestra:", dict(collections.Counter(d[5] for d in des)), "| por codigo B:", dict(collections.Counter(d[4] or d[3] for d in des)))
S1 = [b for b in B if est[b["rid"]] != "incluido_B2"]
par = [(A[b["rid"]]["decision"], b["decision"]) for b in S1 if A[b["rid"]]["decision"] in ("incluir", "excluir") and b["decision"] in ("incluir", "excluir")]
n = len(par); a_i = [p[0] == "incluir" for p in par]; b_i = [p[1] == "incluir" for p in par]
po = sum(x == y for x, y in zip(a_i, b_i)) / n; pa, pb = sum(a_i) / n, sum(b_i) / n; pe = pa * pb + (1 - pa) * (1 - pb)
print(f"muestra 1: acuerdo bruto {po:.3f}; kappa {(po - pe) / (1 - pe):.3f} sobre n = {n} (estratificada, no es κ del corpus)")
# Recuento provisional con las decisiones actuales (no estima nada: son registros ya leídos o mantenidos por regla)
bb = {b["rid"]: b for b in B}
inc_A = [r for r in A.values() if r["decision"] == "incluir"]
no_leidos = [r for r in inc_A if r["rid"] not in bb]
b_inc = [r for r in inc_A if r["rid"] in bb and bb[r["rid"]]["decision"] == "incluir"]
b_exc = [r for r in inc_A if r["rid"] in bb and bb[r["rid"]]["decision"] == "excluir"]
b_dud = [r for r in inc_A if r["rid"] in bb and bb[r["rid"]]["decision"] == "dudoso"]
dud_inc = [r for r in A.values() if r["decision"] == "dudoso" and bb[r["rid"]]["decision"] == "incluir"]
print(f"incluidos de A: {len(inc_A)} = B incluye {len(b_inc)} + sin releer por diseño {len(no_leidos)} + B excluye {len(b_exc)} + B duda {len(b_dud)}")
print(f"provisional incluidos = {len(b_inc)} + {len(no_leidos)} + dudosos de A que B incluye {len(dud_inc)} = {len(b_inc) + len(no_leidos) + len(dud_inc)} (sin resolver los {len(des)} desacuerdos no-E9 ni los {len(b_dud)} dudosos de B sobre incluidos de A)")
