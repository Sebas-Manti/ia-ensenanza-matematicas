"""38 * P15 (20-dic, pedido del autor): categorías alejadas del centro en el ACM específico (35) y estudios que las ilustran.
Lee outputs/tablas/acm_contribuciones.csv, acm_suplementarias.csv (incluye las pasivas) y acm_individuos.csv (coordenadas
principales de los 705 estudios; las escribe 35), data/clean/incluidos_final.csv y screening/R_unido.csv.
Categorías alejadas (regla de Le Roux y Rouanet 2010, decisión del autor del 20-dic):
  desviación de una categoría en un eje = coordenada del punto medio de sus estudios / sqrt(lambda) del eje (desviación típica
  de la nube de estudios en ese eje). |desviación| >= 1: grande (categoría alejada); >= 0,5: notable. Por la relación
  baricéntrica, la desviación coincide con la coordenada principal de la categoría que dan 35 (se comprueba con assert).
  Se analizan: a) toda categoría activa, pasiva o suplementaria con desviación grande en la dimensión 1 o en la 2;
  b) toda pasiva que no sea «no especifica» con menos de 15 estudios (aprox. 2 % del núcleo; pasivas raras).
  acm_desviaciones.csv da la desviación y su grado (grande, notable, pequeña) de todas las categorías en los dos ejes.
Para cada una: n, coordenadas, eje dominante (el de mayor |coordenada|) y perfil de sus estudios en función-usuario, diseño,
nivel, tipo de IA, área, tipo de dato y sentido (una categoría por estudio, codificadas como en 35) y en método y uso evaluativo
(multietiqueta). Ejemplos: los 2 estudios de la categoría con la coordenada más extrema en el eje dominante y en el sentido de la
categoría (desempate por rid). Título breve: el título hasta los dos puntos, cortado a 8 palabras.
Polos: por dimensión y signo, las categorías activas con contribución mayor que el promedio (100/K %) → acm_polos.csv, con el
número de estudios que tienen al menos dos de las categorías del polo y los dos estudios más extremos de ese grupo.
Salidas: outputs/tablas/acm_desviaciones.csv, acm_extremos.{csv,tex}, acm_extremos_perfil.csv, acm_extremos_ejemplos.csv, acm_polos.csv."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
import re
from comun_p6 import *
UMB_GRANDE, UMB_NOTABLE, UMB_RARA, NEJ = 1.0, 0.5, 15, 2
N = {r["rid"]: r for r in nucleo()}; FB = {r["rid"]: r for r in leer(EXT / "R_unido.csv")}
IND = {r["rid"]: (float(r["coord_d1"]), float(r["coord_d2"])) for r in leer(TAB / "acm_individuos.csv")}
assert set(IND) == set(N)
def fu(r):
    f, u = r["funcion"], r["usuario_ia"]; k = []
    if f in ("didactica", "ambas"):
        if u in ("docente", "ambos"): k.append("ensenanza")
        if u in ("estudiante", "ambos"): k.append("aprendizaje")
    if f in ("evaluativa", "ambas"): k.append("evaluacion")
    return k[0] if len(k) == 1 else "varias"
def varios(v): return "varios" if (";" in v or v == "varios") else v
UNI = {"funcion_usuario": lambda i: fu(N[i]), "diseno": lambda i: FB[i]["diseno"], "nivel": lambda i: varios(N[i]["nivel"]),
       "tipo_ia": lambda i: varios(N[i]["tipo_ia"]), "area": lambda i: N[i]["area"], "tipo_dato": lambda i: N[i]["tipo_dato"],
       "sentido": lambda i: FB[i]["sentido"]}
MUL = {"metodo": lambda i: valores(N[i], "metodo"), "uso_eval": lambda i: [x for x in valores(N[i], "uso_eval") if x != "na"],
       "analisis": lambda i: [x for x in valores(FB[i], "analisis") if x != "ne"]}
def miembros(v, c):
    if v in UNI: return sorted(i for i in N if UNI[v](i) == c)
    return sorted(i for i in N if c in MUL[v](i))
CT = leer(TAB / "acm_contribuciones.csv"); SU = leer(TAB / "acm_suplementarias.csv")
cats = [("activa", r["variable"], r["categoria"], float(r["coord_d1"]), float(r["coord_d2"])) for r in CT]
cats += [(r["tipo"], r["variable"], r["categoria"], float(r["coord_d1"]), float(r["coord_d2"])) for r in SU]
def titulo_breve(t):
    t = " ".join(t.split()); t = re.split(r"[:?]\s", t)[0]
    p = t.split(); return " ".join(p[:8]) + ("…" if len(p) > 8 else "")
ext, perf, ejs = [], [], []
LAM = [float(r["valor_propio"]) for r in leer(TAB / "acm_inercia.csv")][:2]
def desviacion(m): return [sum(IND[i][e] for i in m) / len(m) / LAM[e] ** 0.5 for e in (0, 1)]
grado = lambda d: "grande" if abs(d) >= UMB_GRANDE else ("notable" if abs(d) >= UMB_NOTABLE else "pequena")
DES = []
for tipo, v, c, x, y in cats:
    m = miembros(v, c); dv = desviacion(m)
    assert abs(dv[0] - x) < 2e-3 and abs(dv[1] - y) < 2e-3, (v, c, dv, x, y)
    DES.append([tipo, v, c, len(m), round(dv[0], 3), grado(dv[0]), round(dv[1], 3), grado(dv[1])])
escribir_csv(TAB / "acm_desviaciones.csv", ["tipo", "variable", "categoria", "n", "desv_d1", "grado_d1", "desv_d2", "grado_d2"], DES)
for tipo, v, c, x, y in cats:
    m = miembros(v, c); x, y = desviacion(m)
    alejada = max(abs(x), abs(y)) >= UMB_GRANDE
    rara = tipo == "pasiva" and c != "ne" and len(m) < UMB_RARA
    if not (alejada or rara): continue
    eje = 0 if abs(x) >= abs(y) else 1; sg = 1 if (x, y)[eje] >= 0 else -1
    orden = sorted(m, key=lambda i: (-sg * IND[i][eje], i))[:NEJ]
    motivo = "alejada" + ("+rara" if rara else "") if alejada else "rara"
    ext.append([tipo, v, c, len(m), round(x, 3), round(y, 3), eje + 1, motivo, "|".join(orden)])
    for i in orden: ejs.append([v, c, i, eje + 1, IND[i][eje], N[i]["anio"], (titulo_breve(N[i]["titulo"]) if N[i]["titulo"].strip() else titulo_o_id(i))])
    for pv in list(UNI) + list(MUL):
        cnt = collections.Counter()
        for i in m:
            for z in ([UNI[pv](i)] if pv in UNI else MUL[pv](i)): cnt[z] += 1
        for z, k in sorted(cnt.items(), key=lambda t: (-t[1], t[0])): perf.append([v, c, pv, z, k, round(100 * k / len(m), 1)])
ext.sort(key=lambda r: (r[6], (r[4], r[5])[r[6] - 1]))
escribir_csv(TAB / "acm_extremos.csv", ["tipo", "variable", "categoria", "n", "desv_d1", "desv_d2", "eje_dominante", "motivo", "ejemplos"], ext)
escribir_csv(TAB / "acm_extremos_perfil.csv", ["variable", "categoria", "perfil_variable", "perfil_categoria", "n", "pct"], perf)
escribir_csv(TAB / "acm_extremos_ejemplos.csv", ["variable", "categoria", "rid", "eje", "coord_eje", "anio", "titulo_breve"], ejs)
# polos de las activas
K = len(CT); prom = 100 / K; pol = []
for d in (1, 2):
    for sg, nom in ((1, "positivo"), (-1, "negativo")):
        cs = [(r["variable"], r["categoria"]) for r in CT if float(r[f"contrib_d{d}_pct"]) > prom and sg * float(r[f"coord_d{d}"]) > 0]
        if not cs: pol.append([d, nom, "", 0, ""]); continue
        g = [i for i in N if sum(UNI[v](i) == c for v, c in cs) >= min(2, len(cs))]
        o = sorted(g, key=lambda i: (-sg * IND[i][d - 1], i))[:NEJ]
        pol.append([d, nom, ";".join(f"{v}__{c}" for v, c in cs), len(g), "|".join(o)])
escribir_csv(TAB / "acm_polos.csv", ["dimension", "signo", "categorias", "n_con_dos_o_mas", "ejemplos"], pol)
# tabla LaTeX
NOMV = {"funcion_usuario": "Función-usuario", "diseno": "Diseño", "nivel": "Nivel", "tipo_ia": "Tipo de IA", "area": "Área", "sentido": "Sentido", "metodo": "Método", "analisis": "Análisis"}
ETF = {"ensenanza": "enseñanza", "aprendizaje": "aprendizaje", "evaluacion": "evaluación", "varias": "varias"}
ETD = {"cuasi": "cuasiexperimental", "evaluacion_sistema": "evaluación de sistema", "encuesta": "encuesta descriptiva", "cualitativo": "cualitativo", "mixto": "mixto",
       "experimental": "experimental", "correlacional": "correlacional", "ne": "no especifica"}
ETA = {"comparacion": "comparación", "correlacion": "correlación", "categorizacion": "categorización", "metricas_sistema": "métricas de sistema", "descriptivo": "descriptivo"}
def nombre(v, c):
    if c == "ne": return "no especifica"
    if v == "funcion_usuario": return ETF.get(c, c)
    if v == "diseno": return ETD.get(c, c)
    if v == "analisis": return ETA.get(c, c)
    if c in ("varios", "varias"): return c
    e = etq(v, c).split(" (")[0]; return e if e.startswith(("IA", "PLN")) else e[0].lower() + e[1:]
TIPO = {"activa": "activa", "pasiva": "pasiva", "suplementaria": "supl.", "suplementaria_0_1": "supl. 0/1"}
P = collections.defaultdict(list)
for v, c, pv, z, k, p in perf: P[(v, c, pv)].append((z, k, p))
EJT = {(v, c, i): (t, a) for v, c, i, e, ce, a, t in ejs}
d2 = lambda x: f"{x:.2f}".replace(".", ",").replace("-", "$-$")
fl = []
for tipo, v, c, n_, x, y, eje, mot, ej in ext:
    rasgos = []
    for pv in ("funcion_usuario", "diseno", "nivel", "tipo_ia"):
        if pv == v: continue
        z, k, p = P[(v, c, pv)][0]; rasgos.append(f"{NOMV[pv][0].lower() + NOMV[pv][1:]}: {nombre(pv, z)} ({p:.0f}\\,\\%)".replace(".", ","))
    ejtxt = "; ".join(f"{i} ({EJT[(v, c, i)][1]}), {tex(EJT[(v, c, i)][0])}" for i in ej.split("|"))
    fl.append([f"{tex(nombre(v, c))} ({NOMV[v][0].lower() + NOMV[v][1:]}, {TIPO[tipo]})", n_, f"{d2(x)}; {d2(y)}", "; ".join(rasgos), ejtxt])
tabla_tex(TAB / "acm_extremos.tex", ["Categoría (variable, tipo)", "$n$", "Desv. 1; 2", "Perfil de sus estudios (categoría más frecuente)", "Estudios más extremos en su eje"],
          fl, "@{}>{\\raggedright\\arraybackslash}p{2.7cm}r>{\\raggedright\\arraybackslash}p{1.4cm}>{\\raggedright\\arraybackslash}p{4.4cm}>{\\raggedright\\arraybackslash}p{5.2cm}@{}")
print("categorías alejadas o raras:", [(r[1], r[2], r[3], r[6], r[7]) for r in ext]); print("polos:", pol)
