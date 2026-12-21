"""P8.3 (plan v3). Registros del CORPUS con afiliación colombiana, marcando los que están en el NÚCLEO.
Colombia = 'CO' entre los países del registro (metadatos.csv, completados por 18_mapa.py en data/clean/paises_completados.csv).
Instituciones y ciudades (solo las colombianas), por registro, en este orden; se usa la primera fuente que dé al menos una:
  1) OpenAlex (data/raw): instituciones con country_code CO y su identificador ROR.
  2) Scopus (data/raw, campo Affiliations): segmentos que contienen «Colombia».
  3) OpenAlex (data/raw): cadenas de afiliación originales que contienen «Colombia».
  4) Dimensions (data/raw): nombres de organización (la lista de países no está alineada con la de nombres).
  Las cadenas de 2–4 se pasan por el servicio de emparejamiento de afiliaciones de ROR (api.ror.org, v2) y se aceptan solo si ROR marca
  una organización como elegida (chosen) y es de Colombia. La ciudad y las coordenadas son las de la sede registrada en ROR (GeoNames).
  Si la cadena nombra una ciudad colombiana que es sede de otra organización de la caché, se usa esa ciudad (p. ej., una sede regional).
  Las respuestas de ROR se guardan en data/clean/ror_colombia.json; si el archivo existe, el script no usa la red.
El vínculo con data/raw se hace por los identificadores de origen (ids_origen de corpus_unificado.csv: EID de Scopus, id de OpenAlex y de Dimensions).
Salidas: outputs/tablas/colombia.csv (completa), outputs/tablas/colombia.tex (longtable apaisada), outputs/tablas/colombia_ciudades.{csv,tex},
outputs/fig_mapa_colombia.pdf (registros por ciudad; corpus y núcleo).
P12: si existe outputs/tablas/colombia_aborda.csv (rid,aborda; salida del agente de P9a, no se regenera por script), la tabla .tex
añade la columna «Aborda»; los rid deben coincidir con los de la tabla. La nota final recuerda los registros retirados por
screening/correcciones_pais.csv.
P15: outputs/tablas/colombia_resumen.csv (conteos por año, periodo, tipo, idioma, institución, decisión, código, tipo de trabajo
de los excluidos según «aborda», registros que tratan evaluación y codificación de los del núcleo) y colombia_exclusion.tex; colombia_exclusion_detalle.csv (los excluidos con su tipo asignado). El tipo de la regla se reemplaza por el de
screening/correcciones_tipo_colombia.csv (correcciones del autor del 20-dic; se comprueba que la regla daba el tipo_regla anotado)."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
import re, io, csv, gzip, json, glob, time, ssl, urllib.request, urllib.parse
from comun_p6 import *
csv.field_size_limit(10**9)
P = paises_finales()
# Versión pública: título, autores y revista son los de OpenAlex (datos/corpus.csv); las instituciones se buscan solo en OpenAlex
# (datos/openalex/). En el proyecto de trabajo se buscaban además en las exportaciones de Scopus y Dimensions, que no se publican:
# rehacer ese paso requiere exportaciones propias de Scopus/Dimensions.
# Para los registros sin institución en OpenAlex, la institución y la ciudad pueden venir de una anotación del autor verificada en el
# propio artículo (datos/cribado/correcciones_institucion.csv; vía «anotacion_autor»); el identificador ROR se toma de la caché por nombre.
C = {r["rid"]: r for r in leer(DATOS / "corpus.csv")}
TIT = {rid: titulo_o_id(rid) for rid in C}  # título de OpenAlex o, si falta, el DOI (o el ID de OpenAlex o arXiv)
CORP = {r["rid"]: r for r in corpus()}
NUC = {r["rid"] for r in nucleo()}
co = [rid for rid in CORP if "CO" in P[rid].split(";")]
ids = {("openalex", C[rid]["openalex_id"]): rid for rid in co if "openalex" in C[rid]["fuente"].split(";") and C[rid]["openalex_id"]}
inst = {rid: {"openalex": [], "scopus": [], "openalex_raw": [], "dimensions": []} for rid in co}
with gzip.open(OA / "openalex_2026-12-09.jsonl.gz", "rt", encoding="utf-8") as f:
    for line in f:
        w = json.loads(line); rid = ids.get(("openalex", w.get("id", "")))
        if not rid: continue
        for a in w.get("authorships", []):
            for i in a.get("institutions", []):
                if i.get("country_code") == "CO": inst[rid]["openalex"].append((i["display_name"], (i.get("ror") or "").replace("https://ror.org/", "")))
            inst[rid]["openalex_raw"] += [s.strip() for s in (a.get("raw_affiliation_strings") or []) if "colombia" in s.lower()]
# ---- ROR (caché) ----
CACHE = EXT / "ror_colombia.json"
cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {"org": {}, "afiliacion": {}}
nuevo = False
def api(url):
    global nuevo
    nuevo = True; time.sleep(0.3)
    import certifi
    ctx = ssl.create_default_context(cafile=certifi.where())
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "revision-sistematica/1.0"}), timeout=30, context=ctx) as resp:
        return json.load(resp)
def org(ror):
    assert ror in cache["org"] or not SIN_RED, f"ROR {ror} no está en la caché"
    if ror not in cache["org"]:
        d = api(f"https://api.ror.org/v2/organizations/{ror}")
        g = d["locations"][0]["geonames_details"]
        nom = next((n["value"] for n in d["names"] if "ror_display" in n["types"]), d["names"][0]["value"])
        cache["org"][ror] = {"nombre": nom, "ciudad": g["name"], "departamento": g.get("country_subdivision_name", ""), "pais": g["country_code"], "lat": g["lat"], "lng": g["lng"]}
    return cache["org"][ror]
SIN_RED = True  # versión pública: solo la caché ROR publicada (datos/extraccion/ror_colombia.json); poner False para consultar la API de ROR
def emparejar(s):
    if s not in cache["afiliacion"] and SIN_RED:
        print("AVISO: afiliación sin emparejar en la caché ROR (no se consulta la red):", s[:100]); return ""
    if s not in cache["afiliacion"]:
        d = api("https://api.ror.org/v2/organizations?affiliation=" + urllib.parse.quote(s))
        el = [x for x in d.get("items", []) if x.get("chosen")]
        cache["afiliacion"][s] = el[0]["organization"]["id"].replace("https://ror.org/", "") if el else ""
    return cache["afiliacion"][s]
def ciudad_cadena(o, t):
    """Si la cadena de afiliación nombra la ciudad (elemento anterior a «Colombia») y esa ciudad es la sede de alguna organización
    de la caché ROR, se usa esa ciudad (con sus coordenadas) en lugar de la sede principal de la organización emparejada."""
    o = dict(o)
    partes = [y for y in (re.sub(r"[\d\-]+", " ", x).strip() for x in t.split(",")) if y]
    for i, x in enumerate(partes):
        if x.lower() == "colombia" and i > 0:
            sedes = {v["ciudad"].lower(): v for v in cache["org"].values()}
            v = sedes.get(partes[i - 1].lower())
            if v: o.update(ciudad=v["ciudad"], departamento=v["departamento"], lat=v["lat"], lng=v["lng"])
    return o
CINST = {r["rid"]: r for r in leer(CRIB / "correcciones_institucion.csv", "utf-8-sig")}
assert all(r["pais"] == "CO" for r in CINST.values())
ROR_NOMBRE = {v["nombre"]: k for k, v in cache["org"].items() if v["pais"] == "CO"}
filas, por_ciudad = [], collections.defaultdict(lambda: {"corpus": set(), "nucleo": set(), "lat": None, "lng": None, "dep": ""})
for rid in co:
    orgs, via = [], "sin_dato"
    if inst[rid]["openalex"]:
        orgs, via = [ror for _, ror in inst[rid]["openalex"] if ror], "openalex"
        sinror = sorted({n for n, ror in inst[rid]["openalex"] if not ror})
    else:
        sinror = []
        for fuente in ("scopus", "openalex_raw", "dimensions"):
            cand = [(emparejar(t), t) for t in dict.fromkeys(inst[rid][fuente])]
            cand = [(x, t) for x, t in cand if x and org(x)["pais"] == "CO"]
            if cand: orgs, via = cand, fuente; break
    if via == "openalex": orgs = [(x, "") for x in orgs]
    orgs = list(dict.fromkeys(orgs))
    O = [ciudad_cadena(org(x), t) for x, t in orgs]
    if rid in CINST:  # anotación del autor verificada en el artículo (datos/cribado/correcciones_institucion.csv)
        assert not O and via == "sin_dato", f"{rid}: la corrección de institución solo se aplica a registros sin institución"
        k = CINST[rid]; x = ROR_NOMBRE[k["institucion"]]
        sede = {v["ciudad"]: v for v in cache["org"].values() if v["pais"] == "CO"}[k["ciudad"]]
        O = [dict(org(x), ciudad=k["ciudad"], departamento=sede["departamento"], lat=sede["lat"], lng=sede["lng"])]
        orgs, via = [(x, "")], "anotacion_autor"
    orgs = list(dict.fromkeys(x for x, _ in orgs))
    insts = [o["nombre"] for o in O] + sinror
    ciudades = list(dict.fromkeys(o["ciudad"] for o in O))
    for o in O:
        c = por_ciudad[o["ciudad"]]; c["corpus"].add(rid); c["lat"], c["lng"], c["dep"] = o["lat"], o["lng"], o["departamento"]
        if rid in NUC: c["nucleo"].add(rid)
    m = CORP[rid]
    aut = [re.sub(r"\s*\(\d+\)$", "", a.strip()) for a in C[rid]["autores_openalex"].split(";") if a.strip()]
    filas.append({"rid": rid, "autores": "; ".join(aut), "anio": m["anio"], "titulo": TIT[rid], "fuente": m["fuente"], "decision_final": m["estado"],
                  "codigo": m["codigo"], "en_nucleo": "si" if rid in NUC else "no", "instituciones_colombianas": "; ".join(insts),
                  "ciudades": "; ".join(ciudades), "ror": "; ".join(orgs), "via_institucion": via,
                  "paises": P[rid], "colaboracion": "internacional" if set(P[rid].split(";")) - {"CO"} else "nacional", "_ic": [(o["nombre"], o["ciudad"]) for o in O]})
if nuevo: CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
filas.sort(key=lambda r: (r["en_nucleo"] != "si", r["anio"], r["rid"]))
escribir_csv(TAB / "colombia.csv", [k for k in filas[0] if k != "_ic"], [[v for k, v in r.items() if k != "_ic"] for r in filas])
DEC = {"incluir": "Incluido", "excluir": "Excluido", "DD": "Excluido (DD)", "duplicado": "Duplicado"}
def autores_cortos(s):
    a = s.split("; "); return "; ".join(a[:3]) + (" et al." if len(a) > 3 else "")
AB_F = EXT / "colombia_aborda.csv"
AB = {r["rid"]: r["aborda"] for r in leer(AB_F, "utf-8-sig")} if AB_F.exists() else None
if AB is not None: assert set(AB) == {r["rid"] for r in filas}, "colombia_aborda.csv no coincide con la tabla"
RET = [r for r in leer(CRIB / "correcciones_pais.csv", "utf-8-sig") if "CO" in r["pais_original"].split(";") and "CO" not in r["pais_corregido"].split(";")]
if AB is None:
    L = [r"\begin{longtable}{@{}L{1.1cm}L{3.3cm}L{0.7cm}L{5.6cm}L{3.1cm}L{1.7cm}L{0.9cm}L{4.9cm}@{}}", r"\toprule",
         r"Registro & Autores & Año & Título & Fuente & Decisión (código) & Núcleo & Institución colombiana (ciudad) \\", r"\midrule", r"\endhead",
         r"\bottomrule", r"\endlastfoot"]
else:
    L = [r"\begin{longtable}{@{}L{1.0cm}L{2.6cm}L{0.6cm}L{4.2cm}L{2.3cm}L{1.5cm}L{0.8cm}L{3.3cm}L{4.4cm}@{}}", r"\toprule",
         r"Registro & Autores & Año & Título & Fuente & Decisión (código) & Núcleo & Institución colombiana (ciudad) & Aborda \\", r"\midrule", r"\endhead",
         r"\bottomrule", r"\endlastfoot"]
NC = 8 if AB is None else 9
for r in filas:
    ic = "; ".join(f"{a} ({b})" for a, b in r["_ic"]) or (r["instituciones_colombianas"] or "Sin dato")
    dec = DEC[r["decision_final"]] + (f" ({r['codigo']})" if r["codigo"] and r["decision_final"] != "DD" else "")
    cel = [r["rid"] + ("*" if r["colaboracion"] == "internacional" else ""), autores_cortos(r["autores"]), r["anio"], r["titulo"], r["fuente"], dec, "Sí" if r["en_nucleo"] == "si" else "No", ic]
    if AB is not None: cel.append(AB[r["rid"]])
    L.append(" & ".join(tex(x) for x in cel) + r" \\ \addlinespace")
L.append(r"\multicolumn{%d}{@{}l}{\footnotesize * Colaboración internacional: coautores con afiliación fuera de Colombia (conteo completo).} \\" % NC)
if AB is not None:
    L.append(r"\multicolumn{%d}{@{}l}{\footnotesize Aborda: qué estudia el trabajo, en 20 palabras o menos, según la lectura del resumen (Fase B, Revisor A).} \\" % NC)
for c in RET:
    L.append(r"\multicolumn{%d}{@{}L{24cm}}{\footnotesize %s no figura: la base emparejaba una afiliación ambigua con una institución colombiana; país corregido de %s a %s (\texttt{datos/cribado/correcciones\_pais.csv}).} \\" % (NC, tex(c["rid"]), tex(c["pais_original"]), tex(c["pais_corregido"])))
L.append(r"\end{longtable}")
(TAB / "colombia.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
ciu = sorted(por_ciudad.items(), key=lambda kv: (-len(kv[1]["corpus"]), kv[0]))
# ---- P15: resumen del análisis de Colombia (para las macros de 22 y la tabla de exclusiones) ----
# Tipo de trabajo de los excluidos: regla por palabras clave sobre la columna «aborda» (frase del Revisor A), en este orden.
TIPOS = [("revision", r"revisi[oó]n|mapeo|bibliom"), ("percepcion", r"percepci"), ("teorico", r"an[aá]lisis (conceptual|te[oó]rico)"),
         ("casos", r"casos"), ("propuesta", r"estrategia|marco|propuesta"), ("otro", r".")]
CORF = CRIB / "correcciones_tipo_colombia.csv"   # correcciones manuales del autor al tipo asignado por la regla
CORT = {r["rid"]: r for r in leer(CORF, "utf-8-sig")} if CORF.exists() else {}
ETT = {"ensayo": "Ensayo o propuesta sin método ni datos", "revision": "Revisión o mapeo de literatura", "percepcion": "Estudio de percepciones", "teorico": "Análisis conceptual o teórico",
       "casos": "Análisis comparado de casos", "propuesta": "Propuesta o marco sin evaluación", "otro": "Otro"}
NUCF = {r["rid"]: r for r in nucleo()}; META = CORP
res = collections.Counter(); exc = collections.defaultdict(list); det = []
def suma(dim, cat, k=1): res[(dim, cat)] += k
for r in filas:
    i = r["rid"]; m = META[i]
    suma("total", "registros"); suma("anio", r["anio"]); suma("periodo", m["periodo"]); suma("tipo", m["tipo"]); suma("idioma", m["idioma"])
    suma("colaboracion", r["colaboracion"]); suma("decision", "nucleo" if r["en_nucleo"] == "si" else "excluido")
    for x in r["_ic"]: suma("institucion_registros", x[0])
    if AB is not None and re.search(r"evaluaci", AB[i], re.I): suma("aborda_evaluacion", "registros"); suma("aborda_evaluacion_" + ("nucleo" if r["en_nucleo"] == "si" else "excluido"), "registros")
    if r["en_nucleo"] == "si":
        suma("nucleo_colaboracion", r["colaboracion"])
        for campo in ("funcion", "usuario_ia", "nivel", "area", "tipo_ia", "metodo", "uso_eval", "tipo_dato"):
            for v in valores(NUCF[i], campo): suma("nucleo_" + campo, v)
    elif AB is not None:
        t = next(k for k, rx in TIPOS if re.search(rx, AB[i], re.I))
        if i in CORT: assert CORT[i]["tipo_regla"] == t, (i, t); t = CORT[i]["tipo_corregido"]
        suma("codigo", r["codigo"]); suma("excluido_tipo", t); suma("codigo_tipo", r["codigo"] + "_" + t); exc[(r["codigo"], t)].append(i)
        det.append([i, r["codigo"], t, "si" if i in CORT else "no", AB[i], r["titulo"]])
for k, v in por_ciudad.items(): res[("ciudad", k)] = len(v["corpus"]); res[("ciudad_nucleo", k)] = len(v["nucleo"])
res[("tipo_corregidos", "registros")] = sum(x[0] in CORT for x in det)
res[("instituciones", "distintas")] = len({x[0] for r in filas for x in r["_ic"]})
inst_max = max(v for (d, c), v in res.items() if d == "institucion_registros")
res[("instituciones", "con_mas_registros_n")] = inst_max
escribir_csv(TAB / "colombia_exclusion_detalle.csv", ["rid", "codigo", "tipo_trabajo", "corregido_por_autor", "aborda", "titulo"], sorted(det, key=lambda x: (x[1], x[2], x[0])))
escribir_csv(TAB / "colombia_resumen.csv", ["dimension", "categoria", "n"], [[d, c, v] for (d, c), v in sorted(res.items())])
if exc:
    tabla_tex(TAB / "colombia_exclusion.tex", ["Código", "Tipo de trabajo", "$n$", "Registros"],
              [[k[0], ETT[k[1]], len(v), ", ".join(x + ("$^\\dagger$" if x in CORT else "") for x in sorted(v))] for k, v in sorted(exc.items(), key=lambda kv: (kv[0][0], -len(kv[1]), kv[0][1]))], "llrp{6.2cm}")
escribir_csv(TAB / "colombia_ciudades.csv", ["ciudad", "departamento", "lat", "lng", "n_corpus", "n_nucleo"],
             [[k, v["dep"], v["lat"], v["lng"], len(v["corpus"]), len(v["nucleo"])] for k, v in ciu])
tabla_tex(TAB / "colombia_ciudades.tex", ["Ciudad", "Departamento", "Corpus", "Núcleo"], [[tex(k), tex(v["dep"]), len(v["corpus"]), len(v["nucleo"])] for k, v in ciu], "llrr")
# ---- mapa por ciudad ----
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.lines as ml
import geopandas as gpd
estilo()
g = gpd.read_file(GEO / "ne_110m_admin_0_countries.geojson")
fig, ax = plt.subplots(figsize=(6.2, 4.4))
g.plot(ax=ax, color="#F4F4F4", edgecolor="#BBBBBB", linewidth=0.4)
g[g["ISO_A2_EH"] == "CO"].plot(ax=ax, color="#E3EDF5", edgecolor="#7F7F7F", linewidth=0.6)
esc = 55
for k, v in ciu:
    nc, nn = len(v["corpus"]), len(v["nucleo"])
    ax.scatter(v["lng"], v["lat"], s=esc * nc, color=COL["azul"], alpha=0.35, edgecolor=COL["azul"], linewidth=0.6, zorder=3)
    if nn: ax.scatter(v["lng"], v["lat"], s=esc * nn, color=COL["naranja"], edgecolor="white", linewidth=0.4, zorder=4)
# Etiquetas en dos columnas fuera del país (oeste y este), ordenadas por latitud y separadas al menos 0,85° para que no se monten
lados = {"o": [], "e": []}
for k, v in ciu: lados["o" if v["lng"] < -74.3 else "e"].append((k, v))
for lado, items in lados.items():
    items.sort(key=lambda kv: -kv[1]["lat"]); y = 14.0
    for k, v in items:
        y = min(v["lat"] + 0.6, y - 0.85); nc, nn = len(v["corpus"]), len(v["nucleo"])
        x = -83.0 if lado == "o" else -68.6
        ax.annotate(f"{k} ({nc}" + (f"; {nn}" if nn else "") + ")", (v["lng"], v["lat"]), xytext=(x, y), textcoords="data", fontsize=6.5,
                    ha="right" if lado == "o" else "left", va="center", zorder=5, arrowprops=dict(arrowstyle="-", lw=0.4, color="#777777"))
ax.set_xlim(-90.5, -61); ax.set_ylim(-4.8, 13.8); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values(): s.set_visible(True); s.set_linewidth(0.5); s.set_color("#999999")
h = [ml.Line2D([], [], marker="o", ls="", ms=7, color=COL["azul"], alpha=0.45, label="Corpus"), ml.Line2D([], [], marker="o", ls="", ms=7, color=COL["naranja"], label="Núcleo")]
ax.legend(handles=h, loc="lower right", frameon=False, fontsize=7, title="Registros por ciudad (corpus; núcleo)", title_fontsize=7)
fig.savefig(FIG / "fig_mapa_colombia.pdf"); plt.close(fig)
vias = collections.Counter(r["via_institucion"] for r in filas)
print("corpus:", len(CORP), "| con CO:", len(co), "| en el núcleo:", sum(r["en_nucleo"] == "si" for r in filas),
      "| decisión:", dict(collections.Counter(r["decision_final"] for r in filas)), "| códigos:", dict(collections.Counter(r["codigo"] for r in filas if r["codigo"])))
print("vía de la institución:", dict(vias), "| registros con ciudad:", sum(bool(r["ciudades"]) for r in filas))
print("ciudades:", [(k, len(v["corpus"]), len(v["nucleo"])) for k, v in ciu])
print("caché ROR:", "actualizada" if nuevo else "sin cambios (sin red)")
