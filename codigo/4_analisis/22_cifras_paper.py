"""P7 (actualizado en P8, plan v3). Cifras y tablas que usa paper/main.tex y que no estaban en P6. Se corre DESPUÉS de 15–21.
Niveles: corpus = registros leídos (macros CifCorpus...); núcleo = incluidos tras la lectura (macros CifNuc..., CifNucleo y, por
compatibilidad, las de producción, idioma y países sin prefijo: CifArticulos, CifAnio..., CifPais...).
Agrega un bloque a outputs/cifras.tex (el que escribe 15_prisma.py); si se vuelve a correr 15, hay que volver a correr este.
Solo cuenta sobre archivos ya generados: screening/, data/clean/, outputs/ y el registro de la búsqueda en arXiv (data/raw).
P15: macros CifFcAcmExt*, CifFcAcmPolo* (38) y CifColRes* (21).
Escribe además en outputs/tablas/: paper_paises, paper_contenido, paper_tipo_ia_periodo, paper_acuerdo_campos, paper_diseno (.tex)."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
import json, re, unicodedata
from comun_p6 import *
M, MARCA = {}, "% --- Bloque generado por scripts/22_cifras_paper.py. No editar a mano. ---\n"
def pon(k, v):
    assert re.fullmatch(r"[A-Za-z]+", k) and k not in M, k
    M[k] = v if isinstance(v, str) else miles(v)
def dec(x, d): return f"{abs(x) if abs(x) < 10**-d / 2 else x:.{d}f}".replace(".", ",")
def pct(a, b): return dec(100 * a / b, 1)
def camel(s): return "".join(p.capitalize() for p in s.split("_"))
def S(p): return leer((EXT if p in ("R_unido.csv", "S_unido.csv", "T_unido.csv") else CRIB) / p, "utf-8-sig")
def kappa(t):
    """t = (ambos incluyen, solo A, solo B, ninguno) -> n, acuerdo, kappa de Cohen"""
    a, b, c, d = t; n = a + b + c + d; po = (a + d) / n
    pe = ((a + b) * (a + c) + (c + d) * (b + d)) / n**2
    return n, po, (po - pe) / (1 - pe)

# --- búsqueda ---
q = next((DATOS / "busqueda").glob("arxiv_*_query.txt")).read_text(encoding="utf-8")
pon("CifArxivApi", int(re.search(r"total_api=(\d+)", q).group(1)))

# --- calibración ---
K = {r["par"]: r for r in leer(TAB / "kappa_calibracion.csv", "utf-8-sig")}
aA = K["autor-A"]
pon("CifCalN", int(aA["n"]))
for k, p in (("AB", "A-B"), ("AutorA", "autor-A"), ("AutorB", "autor-B"), ("RevA", "autor_revisado-A"), ("RevB", "autor_revisado-B")):
    pon("CifKappaCal" + k, dec(float(K[p]["kappa"]), 2))
pon("CifCalAutorInc", int(aA["ambos_incluir"]) + int(aA["solo_1"])); pon("CifCalRevInc", int(aA["ambos_incluir"]) + int(aA["solo_2"]))
pon("CifCalDesac", int(aA["solo_1"]) + int(aA["solo_2"])); pon("CifCalAcuerdo", pct(int(aA["ambos_incluir"]) + int(aA["ninguno"]), int(aA["n"])))
D = S("calibracion_desacuerdos.csv")
assert all(r["A"] == r["B"] for r in D)
DI = [r for r in D if r["autor"].startswith("incluir") != r["A"].startswith("incluir")]
assert len(DI) == int(aA["solo_1"]) + int(aA["solo_2"])
cau = collections.Counter(("autor_incluye " if r["autor"].startswith("incluir") else "autor_excluye ") + (r["A"].split()[-1] if r["autor"].startswith("incluir") else r["autor"].split()[-1]) for r in DI)
for k, c in (("EDatos", "autor_incluye E4"), ("EPercep", "autor_incluye E9"), ("EDecl", "autor_incluye D"), ("ERegla", "autor_incluye D_regla"), ("EAnal", "autor_excluye E6")):
    pon("CifCal" + k, cau.pop(c))
assert not cau, cau

# --- lectura de A y auditoría de B ---
A0, A = S("A_unido.csv"), {r["rid"]: r for r in S("A_corregido.csv")}
for p, c in (("CifA", collections.Counter(r["decision"] for r in A0)), ("CifACor", collections.Counter(r["decision"] for r in A.values()))):
    for k, d in (("Inc", "incluir"), ("Exc", "excluir"), ("Dud", "dudoso")): pon(p + k, c[d])
# Versión pública: los lotes sueltos no se publican. A: 125 registros por lote (04_filtros.py) -> lotes = techo(n / 125).
# B: datos/cribado/B_unido.csv conserva el lote de cada fila (columna 'lote').
import math
pon("CifLotesA", math.ceil(len(A0) / 125)); BU = leer(CRIB / "B_unido.csv", "utf-8-sig"); pon("CifLotesB", len({r["lote"] for r in BU}))
B = {r["rid"]: {k: v for k, v in r.items() if k != "lote"} for r in BU}
aud = {}
for r in leer(TAB / "auditoria_P5.csv", "utf-8-sig"): aud[(r["estrato"], r["decision_A"], r["decision_B"])] = int(r["n"])
g = lambda *k: aud.get(k, 0)
est = lambda e: sum(n for k, n in aud.items() if k[0] == e)
pon("CifBTotal", sum(aud.values())); assert len(B) == sum(aud.values())
pon("CifBMuestra", est("dudoso") + est("incluido") + est("excluido"))
pon("CifBDud", est("dudoso")); pon("CifBInc", est("incluido")); pon("CifBExc", est("excluido")); pon("CifBAmp", est("incluido_B2"))
pon("CifBExcHalla", g("excluido", "excluir", "incluir"))
pon("CifBIncExcluye", g("incluido", "incluir", "excluir")); pon("CifBAmpInc", g("incluido_B2", "incluir", "incluir")); pon("CifBAmpExc", g("incluido_B2", "incluir", "excluir"))
pon("CifBAmpDud", g("incluido_B2", "incluir", "dudoso"))
pon("CifBDudInc", g("dudoso", "dudoso", "incluir")); pon("CifBDudExc", g("dudoso", "dudoso", "excluir")); pon("CifBDudDud", g("dudoso", "dudoso", "dudoso"))
pon("CifDDInc", g("incluido", "incluir", "dudoso") + g("incluido_B2", "incluir", "dudoso"))
t1 = (g("incluido", "incluir", "incluir"), g("incluido", "incluir", "excluir"), g("excluido", "excluir", "incluir"), g("excluido", "excluir", "excluir"))
t2 = (t1[0] + g("incluido_B2", "incluir", "incluir"), t1[1] + g("incluido_B2", "incluir", "excluir"), t1[2], t1[3])
for suf, t in (("Aud", t1), ("Amp", t2)):
    n, po, k = kappa(t); pon("CifKappa" + suf + "N", n); pon("CifKappa" + suf, dec(k, 2)); pon("CifAcuerdo" + suf, dec(100 * po, 1))
noaud = sum(r["decision"] == "excluir" and r["rid"] not in B for r in A.values()); pon("CifExcSinAuditar", noaud)
pon("CifDesacENueve", len(S("desacuerdos_E9.csv"))); des = S("desacuerdos.csv"); pon("CifDesacAutor", len(des))
gana = collections.Counter(r["gana"].strip() for r in S("resolucion_autor.csv")); assert sum(gana.values()) == len(des)
pon("CifGanaA", gana["A"]); pon("CifGanaB", gana["B"])

# --- núcleo (I) y corpus (CP) ---
I, CP = nucleo(), corpus(); nI, nC = len(I), len(CP)
via = collections.Counter(r["via"] for r in I)
pon("CifViaAB", via["A+B"]); pon("CifViaSinReleer", via["A_sin_releer"]); pon("CifViaDudoso", via["B_resuelve_dudoso"]); pon("CifViaAutor", via["A_gana_desacuerdo"])
assert sum(via.values()) == via["A+B"] + via["A_sin_releer"] + via["B_resuelve_dudoso"] + via["A_gana_desacuerdo"]
pon("CifViaSinReleerP", pct(via["A_sin_releer"], nI))
assert nC == len(A); pon("CifNucleoP", pct(nI, nC))
for pref, D in (("Cif", I), ("CifCorpus", CP)):              # producción e idioma: núcleo (Cif...) y corpus (CifCorpus...)
    rp = collections.Counter(r["revisado_pares"] for r in D)
    pon(pref + "Articulos", rp["si"]); pon(pref + "Preprints", rp["no"]); pon(pref + "SinFuente", rp["ne"]); pon(pref + "PreprintsP", pct(rp["no"], len(D)))
    an = collections.Counter(r["anio"] for r in D)
    for a, s in (("2020", "Veinte"), ("2021", "VeintiUno"), ("2022", "VeintiDos"), ("2023", "VeintiTres"), ("2024", "VeintiCuatro"), ("2025", "VeintiCinco"), ("2026", "VeintiSeis"), ("2027", "VeintiSiete")):
        pon(pref + "Anio" + s, an.pop(a, 0))
    assert not an
    pon(pref + "AnioDosUltimosP", pct(sum(r["anio"] in ("2025", "2026") for r in D), len(D)))
    pe_ = collections.Counter(r["periodo"] for r in D); pon(pref + "Pre", pe_["pre"]); pon(pref + "Post", pe_["post"]); pon(pref + "PreP", pct(pe_["pre"], len(D))); pon(pref + "PostP", pct(pe_["post"], len(D)))
    idi = collections.Counter(r["idioma"] for r in D)
    for k, s in (("en", "En"), ("es", "Es"), ("pt", "Pt")): pon(pref + "Idi" + s, idi[k]); pon(pref + "Idi" + s + "P", pct(idi[k], len(D)))
pe = collections.Counter(r["periodo"] for r in I)
for pref, datos in (("CifNuc", I),):                          # CifNuc<Campo><Categoria> y ...P (porcentaje sobre estudios del núcleo)
    for campo in ("nivel", "subrama", "area", "metodo", "funcion", "usuario_ia", "tipo_ia", "diseno", "tipo_dato"):
        c = frecuencias(datos, campo)
        for k in ETQ[campo]: pon(pref + camel(campo) + camel(k), c[k]); pon(pref + camel(campo) + camel(k) + "P", pct(c[k], len(datos)))
for r in leer(TAB / "concentrado_nivel.csv"):                 # control: coincide con 16
    assert r["n"] == str(frecuencias(I, "nivel")[{v: k for k, v in ETQ["nivel"].items()}[r["categoria"]]])

# --- función × tipo de dato y función × usuario (núcleo; 19_funcion_usuario.py) ---
ft = collections.Counter((r["funcion"], r["tipo_dato"]) for r in I)
for f, s in (("didactica", "Did"), ("evaluativa", "Eval"), ("ambas", "Ambas")):
    tot = ft[(f, "personas")] + ft[(f, "sistema")]
    for t, u in (("personas", "Per"), ("sistema", "Sis")): pon(f"CifFt{s}{u}", ft[(f, t)]); pon(f"CifFt{s}{u}P", pct(ft[(f, t)], tot))
pon("CifSisEvalP", pct(ft[("evaluativa", "sistema")], sum(r["tipo_dato"] == "sistema" for r in I)))
FU = (("Ensenanza", "Enseñanza", "didactica", "docente"), ("Aprendizaje", "Aprendizaje", "didactica", "estudiante"),
      ("EvalEst", "Evaluación por el estudiante", "evaluativa", "estudiante"), ("EvalDoc", "Evaluación por el docente", "evaluativa", "docente"))
ref = {r["categoria"]: int(r["n"]) for r in leer(TAB / "funcion_usuario.csv")}
for k, nom, f, usr in FU:
    n = sum(r["funcion"] in (f, "ambas") and r["usuario_ia"] in (usr, "ambos") for r in I)
    assert n == ref[nom]; pon("CifFu" + k, n); pon("CifFu" + k + "P", pct(n, nI))
pon("CifFuVarias", sum(sum(r["funcion"] in (f, "ambas") and r["usuario_ia"] in (usr, "ambos") for _, _, f, usr in FU) > 1 for r in I))
def celda(f, usr, campo, v): return sum(r["funcion"] in (f, "ambas") and r["usuario_ia"] in (usr, "ambos") and v in valores(r, campo) for r in I)
for k, a in (("AprendizajeDialogo", ("didactica", "estudiante", "metodo", "tutoria_dialogo")), ("AprendizajeProblemas", ("didactica", "estudiante", "metodo", "resolucion_problemas")),
             ("AprendizajeAdaptativa", ("didactica", "estudiante", "metodo", "practica_adaptativa")),
             ("EnsenanzaPlaneacion", ("didactica", "docente", "metodo", "planeacion_docente")), ("EvalDocCalif", ("evaluativa", "docente", "uso_eval", "calificacion")),
             ("EvalDocItems", ("evaluativa", "docente", "uso_eval", "generacion_items")), ("EvalEstRetro", ("evaluativa", "estudiante", "uso_eval", "retroalimentacion")),
             ("EvalEstDiag", ("evaluativa", "estudiante", "uso_eval", "diagnostico"))): pon("CifFu" + k, celda(*a))

# --- países ---
P = leer(TAB / "paises.csv"); PF = paises_finales()
for pref, D, col in (("Cif", I, "n_nucleo"), ("CifCorpus", CP, "n_corpus")):
    sin = sum(PF[r["rid"]] == "ne" for r in D)
    pon(pref + "SinPais", sin); pon(pref + "ConPais", len(D) - sin); pon(pref + "Paises", sum(int(r[col]) > 0 for r in P))
    pon(pref + "PaisesNoDib", sum(r["dibujado"] == "False" and int(r[col]) > 0 for r in P))
ES = {"ID": "Indonesia", "US": "Estados Unidos", "TR": "Turquía", "CN": "China", "KR": "Corea del Sur", "BR": "Brasil", "DE": "Alemania", "PH": "Filipinas", "EC": "Ecuador",
      "GB": "Reino Unido", "NG": "Nigeria", "ES": "España", "MX": "México", "IL": "Israel", "MY": "Malasia", "HK": "Hong Kong", "IN": "India", "GH": "Ghana", "AT": "Austria",
      "TH": "Tailandia", "TW": "Taiwán", "CO": "Colombia", "SA": "Arabia Saudita", "PE": "Perú", "AU": "Australia", "VN": "Vietnam", "ZA": "Sudáfrica", "JP": "Japón",
      "CL": "Chile", "AE": "Emiratos Árabes Unidos", "PK": "Pakistán", "CA": "Canadá", "AR": "Argentina", "PT": "Portugal", "IT": "Italia", "FR": "Francia", "NL": "Países Bajos", "JO": "Jordania", "EG": "Egipto"}
for pref, D, col in (("Cif", I, "n_nucleo"), ("CifCorpus", CP, "n_corpus")):
    cp = {r["iso2"]: int(r[col]) for r in P}
    for k, s in (("ID", "Indonesia"), ("US", "EstadosUnidos"), ("TR", "Turquia"), ("CN", "China"), ("KR", "Corea"), ("BR", "Brasil"), ("PH", "Filipinas"), ("EC", "Ecuador"), ("MX", "Mexico"), ("AR", "Argentina"), ("CO", "Colombia")):
        pon(pref + "Pais" + s, cp.get(k, 0)); pon(pref + "Pais" + s + "P", pct(cp.get(k, 0), len(D)))
    pon(pref + "PaisTopDosP", pct(sum(any(c in PF[r["rid"]].split(";") for c in ("ID", "US")) for r in D), len(D)))
top15 = P[:15]; assert all(r["iso2"] in ES for r in top15), [r["iso2"] for r in top15 if r["iso2"] not in ES]
tabla_tex(TAB / "paper_paises.tex", ["País o territorio", "Corpus $n$", "\\%", "Núcleo $n$", "\\%"],
          [[ES[r["iso2"]], miles(int(r["n_corpus"])), pct(int(r["n_corpus"]), nC), miles(int(r["n_nucleo"])), pct(int(r["n_nucleo"]), nI)] for r in top15], "lrrrr")

# --- Colombia (21_colombia.py) ---
CO = leer(TAB / "colombia.csv"); assert len(CO) == sum("CO" in PF[r["rid"]].split(";") for r in CP)
pon("CifColCorpus", len(CO)); pon("CifColNucleo", sum(r["en_nucleo"] == "si" for r in CO)); pon("CifColCiudades", len(leer(TAB / "colombia_ciudades.csv")))
cc = collections.Counter(r["codigo"] for r in CO if r["decision_final"] == "excluir")
pon("CifColExcluidos", sum(cc.values())); pon("CifColECuatro", cc["E4"]); pon("CifColENueve", cc["E9"])
pon("CifColConInstitucion", sum(bool(r["instituciones_colombianas"]) for r in CO))
pon("CifColInternacional", sum(r["colaboracion"] == "internacional" for r in CO))
pon("CifColCorreccionesPais", len(correcciones_pais()))

# --- contenido: une variantes con y sin tilde ---
TIL = {"matematico": "matemático", "matematicos": "matemáticos", "matematica": "matemática", "matematicas": "matemáticas", "algebra": "álgebra", "resolucion": "resolución", "aritmetica": "aritmética",
       "basica": "básica", "calculo": "cálculo", "estadistica": "estadística", "modelacion": "modelación", "geometria": "geometría", "geometrico": "geométrico", "logico": "lógico", "multiplicacion": "multiplicación", "division": "división", "alfabetizacion": "alfabetización", "planeacion": "planeación", "geometricas": "geométricas", "geometrica": "geométrica"}
def sint(s): return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
cont = collections.Counter(sint(r["contenido"].strip().lower().rstrip(".")) for r in I); ne = cont.pop("ne"); pon("CifNucContNe", ne); pon("CifNucContNeP", pct(ne, nI)); pon("CifNucContDistintos", len(cont))
uni = lambda s: re.sub(r"\bi\b", "I", re.sub(r"\w+", lambda m: TIL.get(m.group(), m.group()), s))
rep = [[tex(uni(k).capitalize().replace("Cálculo i", "Cálculo I")), v] for k, v in sorted(cont.items(), key=lambda x: (-x[1], x[0])) if v >= 3]
pon("CifNucContMinimo", 3)
tabla_tex(TAB / "paper_contenido.tex", ["Contenido declarado en el resumen", "$n$"], rep, "lr", pie=["No especifica", ne])
print("contenido n>=3:", rep)

# --- tipo de IA × periodo (corpus) ---
fp = {p: frecuencias([r for r in I if r["periodo"] == p], "tipo_ia") for p in ("pre", "post")}
orden = sorted(ETQ["tipo_ia"], key=lambda k: -(fp["pre"][k] + fp["post"][k]))
tabla_tex(TAB / "paper_tipo_ia_periodo.tex", ["Tipo de IA", "2020--22", "2023 en adelante", "Total"], [[etq("tipo_ia", k), fp["pre"][k], fp["post"][k], fp["pre"][k] + fp["post"][k]] for k in orden], "lrrr", pie=["Estudios", pe["pre"], pe["post"], nI])
pon("CifLlmPre", fp["pre"]["generativa_llm"]); pon("CifLlmPost", fp["post"]["generativa_llm"]); pon("CifLlmPostP", pct(fp["post"]["generativa_llm"], pe["post"]))

# --- diseño (corpus) ---
cd = collections.Counter((r["diseno"], r["tipo_dato"]) for r in I); dt = frecuencias(I, "diseno")
tabla_tex(TAB / "paper_diseno.tex", ["Diseño", "Con personas", "De sistema", "Total"], [[etq("diseno", k), cd[(k, "personas")], cd[(k, "sistema")], v] for k, v in dt.most_common()], "lrrr",
          pie=["Total", sum(v for (d, t), v in cd.items() if t == "personas"), sum(v for (d, t), v in cd.items() if t == "sistema"), nI])

# --- acuerdo A–B por campo, en los registros que los dos incluyeron ---
dos = [k for k, b in B.items() if A[k]["decision"] == "incluir" and b["decision"] == "incluir"]; assert len(dos) == via["A+B"]
NOM = {"nivel": "Nivel", "subrama": "Subrama", "area": "Área", "funcion": "Función", "uso_eval": "Uso evaluativo", "metodo": "Método", "usuario_ia": "Usuario de la IA", "tipo_ia": "Tipo de IA", "tipo_dato": "Tipo de dato", "diseno": "Diseño"}
ac = {c: sum(set(valores(A[k], c)) == set(valores(B[k], c)) for k in dos) for c in NOM}
for c in NOM: pon("CifAc" + camel(c), pct(ac[c], len(dos)))
tabla_tex(TAB / "paper_acuerdo_campos.tex", ["Campo", "Coincidencias", "\\%"], [[NOM[c], ac[c], pct(ac[c], len(dos))] for c in sorted(NOM, key=lambda c: -ac[c])], "lrr")

# --- Fase B: extracción de resultados y metodología (26–31) ---
NUM = {"resultado": "Resultado", "sentido": "Sentido", "diseno": "Diseno", "temporalidad": "Temporalidad", "analisis": "Analisis"}
NEV = lambda c: "no_reporta" if c == "sentido" else "ne"
for pref, f in (("CifFbRes", "R_unido.csv"), ("CifFbSon", "S_unido.csv"), ("CifFbTex", "T_unido.csv")):
    X = S(f); pon(pref + "N", len(X))
    for c, k in NUM.items(): pon(pref + "Ne" + k, pct(sum(r[c] == NEV(c) for r in X), len(X)))
XR = S("R_unido.csv")
for c in ("sentido", "diseno", "temporalidad"):
    for v, k in collections.Counter(r[c] for r in XR).items(): pon("CifFbRes" + camel(c) + camel(v), k)
for v, k in collections.Counter(a for r in XR for a in r["analisis"].split(";")).items(): pon("CifFbResAnalisis" + camel(v), k)
TE = leer(EXT / "texto_completo_estado.csv")
pon("CifFbIntentos", len(TE)); pon("CifFbDescargados", sum(r["estado"] == "ok" for r in TE)); pon("CifFbFallos", sum(r["estado"] == "fallo" for r in TE))
for e in ("ensenanza", "aprendizaje", "eval_estudiante", "eval_docente", "colombia"):
    pon("CifFbMuestra" + camel(e), sum(r["estado"] == "ok" and r["estrato"] == e for r in TE))
CA = json.loads((OA / "openalex_oa_nucleo.json").read_text(encoding="utf-8"))
pon("CifFbConsultasDoi", len(CA))
TX = leer(EXT / "texto_extraccion.csv")
pon("CifFbRecorteMetodo", sum("recorte_metodo" in r["modo"] for r in TX)); pon("CifFbTruncados", sum("truncado" in r["modo"] for r in TX))
pon("CifFbSinEncabezado", sum(r["modo"].startswith("sin_encabezado") for r in TX))
for r in leer(TAB / "resumen_vs_texto.csv"):
    if r["campo"] == "resultado": continue
    k = "CifFb" + camel(r["comparacion"]) + NUM[r["campo"]]
    pon(k + "Ac", pct(int(r["acuerdo_exacto"]), int(r["n"]))); pon(k + "AcAmbos", pct(int(r["acuerdo_ambos_informan"]), int(r["n_ambos_informan"])))
    pon(k + "NAmbos", int(r["n_ambos_informan"])); pon(k + "Gana", int(r["ne_a_informa_b"]))
    if r["jaccard_medio"]: pon(k + "Jaccard", r["jaccard_medio"].replace(".", ","))

# --- Fase C: temáticas, asociación y ACM (33–35; correr antes que este) ---
TM = leer(TAB / "tematicas.csv"); pon("CifFcTematicas", len(TM)); pon("CifFcTematicasCinco", sum(int(r["n"]) >= 5 for r in TM))
VN = {"nivel": "Nivel", "area": "Area", "funcion_usuario": "Fu", "diseno": "Diseno", "sentido": "Sentido"}
for r in leer(TAB / "asociacion.csv"):
    k = "CifFcAs" + VN[r["var1"]] + VN[r["var2"]]
    pon(k + "N", int(r["n"])); pon(k + "V", dec(float(r["v_cramer"]), 2)); p_ = float(r["p"])
    pon(k + "P", "< 0,001" if p_ < 0.001 else dec(p_, 3)); ph = float(r["p_holm"])
    pon(k + "PHolm", "< 0,001" if ph < 0.001 else dec(ph, 3))
IN = leer(TAB / "acm_inercia.csv"); IC = leer(TAB / "acm_cc_inercia.csv")
for i, nm in enumerate(("Uno", "Dos")):
    pon("CifFcAcmIne" + nm, IN[i]["inercia_pct"].replace(".", ",")); pon("CifFcAcmBenz" + nm, IN[i]["inercia_benzecri_pct"].replace(".", ","))
    pon("CifFcAcmCcIne" + nm, IC[i]["inercia_pct"].replace(".", ",")); pon("CifFcAcmCcBenz" + nm, IC[i]["inercia_benzecri_pct"].replace(".", ","))
    pon("CifFcAcmCcGre" + nm, IC[i]["inercia_greenacre_pct"].replace(".", ","))
pon("CifFcAcmN", sum(int(r["n"]) for r in leer(TAB / "acm_contribuciones.csv") if r["variable"] == "funcion_usuario") + sum(int(r["n"]) for r in leer(TAB / "acm_suplementarias.csv") if r["tipo"] == "pasiva" and r["variable"] == "funcion_usuario"))
pon("CifFcAcmPasivas", sum(int(r["n"]) for r in leer(TAB / "acm_suplementarias.csv") if r["tipo"] == "pasiva"))
pon("CifFcAcmCcN", sum(int(r["n"]) for r in leer(TAB / "acm_cc_contribuciones.csv") if r["variable"] == "nivel"))

# --- P12: macros de detalle de la Fase C y validación posterior (36; correr antes que este) ---
def letras(x):
    x = unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode()
    return "".join(p.capitalize() for p in re.split(r"[^A-Za-z]+", x) if p)
for r in TM: pon("CifFcTem" + letras(r["area"]) + letras(r["funcion_usuario"]), int(r["n"]))
VA = {"funcion_usuario": "Fu", "diseno": "Diseno", "nivel": "Nivel", "tipo_ia": "TipoIa", "area": "Area", "sentido": "Sentido", "metodo": "Metodo", "analisis": "Analisis"}
DIM = (("d1", "Uno"), ("d2", "Dos"))
def acm_macros(pref, f):
    tot = collections.defaultdict(lambda: [0.0, 0.0])
    for r in leer(TAB / f):
        k = VA[r["variable"]] + letras(r["categoria"])
        for i, (d, nm) in enumerate(DIM):
            pon(pref + "Ctr" + k + nm, dec(float(r[f"contrib_{d}_pct"]), 1)); pon(pref + "Co" + k + nm, dec(float(r[f"coord_{d}"]), 2))
            tot[r["variable"]][i] += float(r[f"contrib_{d}_pct"])
    for v, (a, b) in tot.items(): pon(pref + "Tot" + VA[v] + "Uno", dec(a, 1)); pon(pref + "Tot" + VA[v] + "Dos", dec(b, 1))
acm_macros("CifFcAcm", "acm_contribuciones.csv"); acm_macros("CifFcAcmCc", "acm_cc_contribuciones.csv")
for r in leer(TAB / "acm_suplementarias.csv"):
    k = "CifFcAcmSup" + VA[r["variable"]] + letras(r["categoria"])
    for d, nm in DIM: pon(k + nm, dec(float(r[f"coord_{d}"]), 2))
PS = leer(TAB / "acm_pasivas.csv"); KA = len(leer(TAB / "acm_contribuciones.csv"))
pon("CifFcAcmK", KA); pon("CifFcAcmPromCtr", dec(100 / KA, 1)); pon("CifFcAcmPasivasMenor", sum(r["motivo"] == "menos_5pct" for r in PS))
pon("CifFcAcmPasivasNe", sum(r["motivo"] == "ne" for r in PS)); pon("CifFcAcmNPasivas", len(PS))
pon("CifFcAcmBenzTres", IN[2]["inercia_benzecri_pct"].replace(".", ",")); pon("CifFcAcmIneTres", IN[2]["inercia_pct"].replace(".", ","))
pon("CifFcAcmCcBenzTres", IC[2]["inercia_benzecri_pct"].replace(".", ","))
# tabla compacta de temáticas (n >= 5) para el texto; la completa (tematicas.tex) va en anexo
FUN = {"aprendizaje": "Aprendizaje", "ensenanza": "Enseñanza", "eval_docente": "Eval. por el docente", "eval_estudiante": "Eval. por el estudiante"}
ARE = {"ne": "No especifica", "algebra": "Álgebra", "calculo": "Cálculo", "geometria": "Geometría", "numeros": "Números", "varias": "Varias",
       "estadistica_probabilidad": "Estadística y probabilidad", "modelacion": "Modelación", "discretas_logica": "Discretas y lógica"}
def cuenta(cad): return {" ".join(t.split()[:-1]): int(t.split()[-1]) for t in cad.split("; ") if t}
filas_t = []
for r in TM:
    n = int(r["n"])
    if n < 5: continue
    di = cuenta(r["diseno"]); te = cuenta(r["temporalidad"]); se = cuenta(r["sentido"])
    vmax = max(v for k, v in di.items() if k != "ne"); dmax = " / ".join(sorted(k for k, v in di.items() if k != "ne" and v == vmax))
    filas_t.append([ARE[r["area"]], FUN[r["funcion_usuario"]], n, f"{dmax} ({pct(vmax, n)})", pct(n - te.get("ne", 0), n), pct(se.get("favorable", 0), n), pct(se.get("no reporta", 0), n)])
tabla_tex(TAB / "paper_tematicas.tex", ["Área", "Función-usuario", "$n$", "Diseño más frecuente (\\%)", "Temp. (\\%)", "Fav. (\\%)", "No rep. (\\%)"], filas_t, "llrlrrr")
VL = leer(TAB / "validacion_resumen.csv")[0]
pon("CifValN", int(VL["n"])); pon("CifValAutorInc", int(VL["autor_incluye"])); pon("CifValFinalInc", int(VL["final_incluye"]))
pon("CifValAcuerdo", dec(float(VL["acuerdo"]), 2)); pon("CifValKappa", dec(float(VL["kappa"]), 2))
pon("CifValIcInf", dec(float(VL["ic_inf"]), 2)); pon("CifValIcSup", dec(float(VL["ic_sup"]), 2))
pon("CifValRemuestreos", int(VL["remuestreos"])); pon("CifValDesac", int(VL["desacuerdos"]))

# --- P13: Sankey usuario → función → método o uso evaluativo (37; correr antes que este) ---
SK = leer(TAB / "sankey_flujos.csv"); ent = collections.Counter()
for r in SK:
    pon("CifSk" + letras(r["origen"]) + letras(r["destino"]), int(r["n"]))
    if r["columna"] == "usuario-funcion": ent[r["destino"]] += int(r["n"])
for f, v in ent.items(): pon("CifSkN" + letras(f), v)

# --- P15: categorías alejadas del ACM (38) y resumen de Colombia (21); correr 35, 38 y 21 antes que este ---
VA.update({"tipo_dato": "TipoDato", "uso_eval": "UsoEval"})
for r in leer(TAB / "acm_extremos.csv"): pon("CifFcAcmExt" + VA[r["variable"]] + letras(r["categoria"]) + "N", int(r["n"]))
for r in leer(TAB / "acm_extremos_perfil.csv"):
    k = "CifFcAcmExt" + VA[r["variable"]] + letras(r["categoria"]) + VA[r["perfil_variable"]] + letras(r["perfil_categoria"])
    pon(k + "N", int(r["n"])); pon(k + "P", dec(float(r["pct"]), 1))
DV = leer(TAB / "acm_desviaciones.csv")
for e, nm in (("d1", "Uno"), ("d2", "Dos")):
    pon("CifFcAcmDesvGrande" + nm, sum(r["grado_" + e] == "grande" for r in DV)); pon("CifFcAcmDesvNotable" + nm, sum(r["grado_" + e] == "notable" for r in DV))
pon("CifFcAcmDesvCategorias", len(DV)); pon("CifFcAcmRaraUmbral", 15); pon("CifFcAcmRaraP", pct(15, nI))
for r in leer(TAB / "acm_polos.csv"):
    pon("CifFcAcmPolo" + ("Uno", "Dos")[int(r["dimension"]) - 1] + ("Pos" if r["signo"] == "positivo" else "Neg") + "N", int(r["n_con_dos_o_mas"]))
ANIO = {str(2020 + i): w for i, w in enumerate(["Veinte", "Veintiuno", "Veintidos", "Veintitres", "Veinticuatro", "Veinticinco", "Veintiseis", "Veintisiete"])}
for r in leer(TAB / "colombia_resumen.csv"):
    if r["dimension"] == "institucion_registros": continue
    DIG = dict(zip("0123456789", ["Cero", "Uno", "Dos", "Tres", "Cuatro", "Cinco", "Seis", "Siete", "Ocho", "Nueve"]))
    c = ANIO[r["categoria"]] if r["dimension"] == "anio" else letras(re.sub(r"\d", lambda m: " " + DIG[m.group()] + " ", r["categoria"]))
    pon("CifColRes" + letras(r["dimension"]) + c, int(r["n"]))

# --- 21-dic (Discusión): formación docente entre los estudios de enseñanza del ACM. La función-usuario en tres categorías es la de
# 35_acm_especifica.py (enseñanza = didáctica con usuario docente o ambos, sin otra categoría); se comprueba que da el mismo n que el ACM.
def fu3(r):
    f, u = r["funcion"], r["usuario_ia"]; k = []
    if f in ("didactica", "ambas"):
        if u in ("docente", "ambos"): k.append("ensenanza")
        if u in ("estudiante", "ambos"): k.append("aprendizaje")
    if f in ("evaluativa", "ambas"): k.append("evaluacion")
    return k[0] if len(k) == 1 else "varias"
ENS = [r for r in nucleo() if fu3(r) == "ensenanza"]
assert str(len(ENS)) == M["CifFcAcmExtFuEnsenanzaN"], (len(ENS), M["CifFcAcmExtFuEnsenanzaN"])
FD = sum("formacion_docente" in r["subrama"].split(";") for r in ENS)
pon("CifFuEnsenanzaFormDoc", FD); pon("CifFuEnsenanzaFormDocP", pct(FD, len(ENS)))

base = (TAB / "cifras.tex").read_text(encoding="utf-8").split(MARCA)[0]
choque = [k for k in M if f"{{\\{k}}}" in base]; assert not choque, choque
(TAB / "cifras.tex").write_text(base + MARCA + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()), encoding="utf-8")
print(len(M), "macros nuevas"); print({k: v for k, v in M.items() if not re.match(r"Cif(Nuc|Cor)[A-Z]\w*(Nivel|Subrama|Area|Metodo|TipoIa|Diseno|UsuarioIa|TipoDato|Funcion)", k) and not k.startswith(("CifNucNivel", "CifCor"))})
for c in NOM: print(c, ac[c], end="; ")
