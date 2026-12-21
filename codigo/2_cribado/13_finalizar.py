"""P5 → P6. Une A, B y la resolución del autor y genera el núcleo (incluidos tras la lectura) y el estado final de cada registro del corpus.
Reglas (protocolo 2.8 + DECISIONES.md, 15-dic-2026):
  - A incluir, B no lo leyó (diseno experimental/cuasi/diseno_evaluado/evaluacion_sistema) -> incluir.
  - A incluir, B incluir -> incluir (codificación de A).
  - A incluir, B excluir con E9 -> excluir (A leyó con el protocolo 2.7; la regla E9 vigente es la 2.8).
  - A dudoso -> decide B; si B también duda -> DD. A incluir y B dudoso -> DD.
  - Desacuerdos incluir vs. no que no son E9 (screening/desacuerdos.csv): gana B por defecto; el autor lista en
    screening/resolucion_autor.csv (rid,gana) solo los que gana A. Codificación de la decisión que gana.
  - Duplicados -> fuera.
Plan v3 (17-dic-2026): núcleo = data/clean/incluidos_final.csv. El subconjunto de estudios con personas y diseño experimental o cuasi
(antes data/clean/nucleo.csv, n = 231) se descartó como nivel de análisis y ya no se genera.
Uso: python3 scripts/13_finalizar.py [--salida carpeta]   (sin --salida escribe data/clean/ y screening/estado_final.csv)"""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (data/, screening/, outputs/) y necesita data/clean/para_lectura.csv y metadatos.csv (títulos y revista que no son de OpenAlex), que no se publica. No lo corre reproducir.sh; su resultado está en datos/cribado/estado_final.csv y datos/corpus.csv.
import csv, collections, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
salida = Path(sys.argv[sys.argv.index("--salida") + 1]) if "--salida" in sys.argv else None
def lee(p, enc="utf-8-sig"):
    with open(R / p, encoding=enc, newline="") as f: return list(csv.DictReader(f))
A = {r["rid"]: r for r in lee("screening/A_corregido.csv", "utf-8")}
B = {r["rid"]: r for p in sorted((R / "screening/B").glob("lote_B_[0-9][0-9].csv")) for r in lee(p.relative_to(R))}
meta = {r["rid"]: r for r in lee("data/clean/metadatos.csv")}
tit = {r["rid"]: " ".join(r["titulo"].split()) for r in lee("data/clean/para_lectura.csv")}
campos = list(next(iter(A.values())))[3:]
pend = {r["rid"] for r in lee("screening/desacuerdos.csv", "utf-8")}
res = {}
res_path = R / "screening/resolucion_autor.csv"
if res_path.exists():
    for r in lee("screening/resolucion_autor.csv"):
        g = r["gana"].strip().upper()
        if r["rid"] not in pend or g not in ("A", "B"):
            sys.exit(f"resolucion_autor.csv: fila no válida {r}")
        res[r["rid"]] = g
else:
    print("AVISO: no existe screening/resolucion_autor.csv; gana B en todos los desacuerdos (resultado provisional)")
estado = {}
def inc(rid, via, fuente):
    estado[rid] = ("incluir", "", via, fuente)
for rid, a in A.items():
    b = B.get(rid)
    if a["decision"] == "duplicado":
        estado[rid] = ("duplicado", "DUP", "decision_autor", "")
    elif a["decision"] == "incluir":
        if b is None: inc(rid, "A_sin_releer", "A")
        elif b["decision"] == "incluir": inc(rid, "A+B", "A")
        elif b["decision"] == "dudoso": estado[rid] = ("DD", "DD", "A_incluir_B_dudoso", "")
        elif b["codigo"] == "E9": estado[rid] = ("excluir", "E9", "B_E9_regla", "")
        elif res.get(rid, "B") == "A": inc(rid, "A_gana_desacuerdo", "A")
        else: estado[rid] = ("excluir", b["codigo"], "B_gana_desacuerdo", "")
    elif a["decision"] == "dudoso":
        if b["decision"] == "incluir": inc(rid, "B_resuelve_dudoso", "B")
        elif b["decision"] == "excluir": estado[rid] = ("excluir", b["codigo"], "B_resuelve_dudoso", "")
        else: estado[rid] = ("DD", "DD", "A_dudoso_B_dudoso", "")
    else:  # A excluir
        if b is not None and b["decision"] == "incluir":
            if res.get(rid, "B") == "B": inc(rid, "B_gana_desacuerdo", "B")
            else: estado[rid] = ("excluir", a["codigo"], "A_gana_desacuerdo", "")
        else:
            estado[rid] = ("excluir", a["codigo"], "A", "")
d_est = (salida or R / "screening"); d_dat = (salida or R / "data/clean")
d_est.mkdir(parents=True, exist_ok=True); d_dat.mkdir(parents=True, exist_ok=True)
with open(d_est / "estado_final.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["rid", "estado", "codigo", "via"])
    for rid in A: w.writerow([rid, estado[rid][0], estado[rid][1], estado[rid][2]])
cab = ["rid", "titulo", "anio", "periodo", "tipo", "revisado_pares", "idioma", "pais", "fuente", "via", "fuente_codificacion"] + campos
filas = []
for rid in A:
    e = estado[rid]
    if e[0] != "incluir": continue
    cod = (A if e[3] == "A" else B)[rid]
    filas.append({**{"rid": rid, "titulo": tit[rid], "via": e[2], "fuente_codificacion": e[3]},
                  **{k: meta[rid][k] for k in ("anio", "periodo", "tipo", "revisado_pares", "idioma", "pais", "fuente")},
                  **{k: cod[k] for k in campos}})
with open(d_dat / "incluidos_final.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cab); w.writeheader(); w.writerows(filas)
print("estado:", dict(collections.Counter(e[0] for e in estado.values())), "| total", len(estado))
print("excluidos por código:", dict(sorted(collections.Counter(e[1] for e in estado.values() if e[0] == "excluir").items())))
print("incluidos por vía:", dict(collections.Counter(r["via"] for r in filas)))
print(f"desacuerdos por resolver: {len(pend)} | excepciones del autor (gana A): {sum(g == 'A' for g in res.values())} | gana B: {len(pend) - sum(g == 'A' for g in res.values())}")
print(f"incluidos_final.csv (núcleo): n = {len(filas)}")
