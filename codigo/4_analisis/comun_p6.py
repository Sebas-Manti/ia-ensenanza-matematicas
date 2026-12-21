"""Utilidades compartidas de P6 (versión del repositorio público): rutas, carga de datos, etiquetas en español, tablas LaTeX y estilo de figuras."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
import csv, collections
from pathlib import Path
# Rutas relativas a la raíz del repositorio (codigo/4_analisis/ -> ../..). Se lee solo de datos/ y se escribe solo en resultados/.
R = Path(__file__).resolve().parents[2]
DATOS = R / "datos"; CRIB = DATOS / "cribado"; EXT = DATOS / "extraccion"; OA = DATOS / "openalex"; GEO = DATOS / "geo"
RES = R / "resultados"; TAB = RES / "tablas"; FIG = RES / "figuras"
TAB.mkdir(parents=True, exist_ok=True); FIG.mkdir(parents=True, exist_ok=True)

ETQ = {
 "nivel": {"preescolar": "Preescolar", "primaria": "Primaria (1–5)", "secundaria": "Secundaria (6–9)", "media": "Media (10–11)",
           "tecnico_tecnologico": "Técnico y tecnológico", "universitario": "Universitario", "posgrado": "Posgrado",
           "varios": "Varios (sin separar)", "ne": "No especifica"},
 "subrama": {"ensenanza_aprendizaje": "Enseñanza y aprendizaje", "evaluacion": "Evaluación", "formacion_docente": "Formación docente",
             "curriculo": "Currículo", "dificultades_errores": "Dificultades y errores"},
 "area": {"numeros": "Números", "algebra": "Álgebra", "geometria": "Geometría", "estadistica_probabilidad": "Estadística y probabilidad",
          "calculo": "Cálculo", "discretas_logica": "Discretas y lógica", "modelacion": "Modelación", "varias": "Varias", "ne": "No especifica"},
 "funcion": {"didactica": "Didáctica", "evaluativa": "Evaluativa", "ambas": "Ambas"},
 "metodo": {"practica_adaptativa": "Práctica adaptativa", "tutoria_dialogo": "Tutoría por diálogo", "resolucion_problemas": "Resolución de problemas",
            "visualizacion": "Visualización y manipulativos", "gamificacion": "Gamificación", "colaborativo": "Aprendizaje colaborativo",
            "proyectos_indagacion": "Proyectos e indagación", "planeacion_docente": "Planeación docente con IA", "otro": "Otro", "ne": "No especifica"},
 "uso_eval": {"calificacion": "Calificación", "retroalimentacion": "Retroalimentación", "diagnostico": "Diagnóstico",
              "generacion_items": "Generación de ítems", "na": "No aplica"},
 "usuario_ia": {"estudiante": "Estudiante", "docente": "Docente", "ambos": "Ambos"},
 "tipo_ia": {"generativa_llm": "IA generativa (LLM)", "tutor_inteligente": "Tutor inteligente", "adaptativo": "Aprendizaje adaptativo",
             "nlp_evaluacion": "PLN para evaluación", "otro": "Otro", "ne": "No especifica"},
 "tipo_dato": {"personas": "Con personas", "sistema": "De sistema"},
 "diseno": {"experimental": "Experimental", "cuasi": "Cuasiexperimental", "diseno_evaluado": "Diseño evaluado", "encuesta": "Encuesta",
            "cualitativo": "Cualitativo", "mixto": "Mixto", "evaluacion_sistema": "Evaluación de sistema", "ne": "No especifica"},
}
def etq(campo, v):
    return ETQ.get(campo, {}).get(v, v)

def leer(ruta, enc="utf-8"):
    with open(ruta, encoding=enc, newline="") as f:
        return list(csv.DictReader(f))
# Niveles de análisis (plan v3, 17-dic-2026):
#   corpus = los registros que pasan F1–F3 y tienen resumen: metadatos + estado final del cribado.
#   núcleo = los incluidos tras la lectura y la resolución, con su codificación.
# En el repositorio público ambos se leen de datos/corpus.csv (una fila por registro del corpus). Las columnas se
# renombran a las de los archivos del proyecto de trabajo (data/clean/metadatos.csv e incluidos_final.csv), con dos cambios:
# título y revista ('fuente') son los de OpenAlex (vacíos si el registro no está en OpenAlex).
_CODIGOS = ["nivel", "subrama", "contenido", "area", "funcion", "uso_eval", "metodo", "usuario_ia", "tipo_ia", "tipo_dato", "diseno", "detalle_otro"]
def _corpus_csv(): return leer(DATOS / "corpus.csv")
def _meta(r):
    return {"rid": r["rid"], "anio": r["anio"], "periodo": r["periodo"], "tipo": r["tipo"], "revisado_pares": r["revisado_pares"],
            "idioma": r["idioma"], "pais": r["pais_original"], "fuente": r["revista_openalex"]}
def nucleo():
    return [{"rid": r["rid"], "titulo": r["titulo_openalex"], **{k: v for k, v in _meta(r).items() if k != "rid"}, "via": r["via"],
             "fuente_codificacion": r["fuente_codificacion"], **{c: r["cod_" + c] for c in _CODIGOS}}
            for r in _corpus_csv() if r["decision_final"] == "incluir"]
def corpus():
    est = {r["rid"]: r for r in leer(CRIB / "estado_final.csv")}
    return [{**_meta(m), "estado": est[m["rid"]]["estado"], "codigo": est[m["rid"]]["codigo"]} for m in _corpus_csv()]
def correcciones_pais():
    """rid -> países corregidos a mano por el autor (datos/cribado/correcciones_pais.csv; metadato de país erróneo en la fuente)."""
    f = CRIB / "correcciones_pais.csv"
    return {r["rid"]: r["pais_corregido"] for r in leer(f)} if f.exists() else {}
def paises_finales():
    """rid -> países (ISO2 separados por ';' o 'ne') del corpus, con los completados por 18_mapa.py en el proyecto de trabajo
    (datos/extraccion/paises_completados.csv) y las correcciones del autor (correcciones_pais)."""
    fin = {r["rid"]: r["pais_final"] for r in leer(EXT / "paises_completados.csv")}
    fin.update(correcciones_pais())
    return {m["rid"]: fin.get(m["rid"], m["pais_original"]) for m in _corpus_csv()}
def valores(r, campo):
    v = r[campo].strip()
    return [x.strip() for x in v.split(";") if x.strip()] if v else []

def miles(n):
    return f"{n:,}".replace(",", "\\,")
def tex(s):
    return str(s).replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#")

def tabla_tex(ruta, cabecera, filas, alineacion, pie=None):
    """Tabla booktabs mínima; filas = lista de listas ya formateadas (texto LaTeX)."""
    l = ["\\begin{tabular}{" + alineacion + "}", "\\toprule", " & ".join(cabecera) + " \\\\", "\\midrule"]
    l += [" & ".join(str(c) for c in f) + " \\\\" for f in filas]
    if pie: l += ["\\midrule", " & ".join(str(c) for c in pie) + " \\\\"]
    l += ["\\bottomrule", "\\end{tabular}"]
    Path(ruta).write_text("\n".join(l) + "\n", encoding="utf-8")

def escribir_csv(ruta, cab, filas):
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(cab); w.writerows(filas)

def frecuencias(registros, campo):
    c = collections.Counter()
    for r in registros:
        for v in valores(r, campo): c[v] += 1
    return c

def estilo():
    import matplotlib as mpl
    mpl.rcParams.update({"font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"], "mathtext.fontset": "stix",
        "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
        "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6, "pdf.fonttype": 42, "savefig.bbox": "tight"})
# Paleta apta para daltonismo (Okabe-Ito, sin amarillo)
COL = {"azul": "#0072B2", "naranja": "#D55E00", "verde": "#009E73", "gris": "#7F7F7F", "celeste": "#56B4E9", "rosa": "#CC79A7"}

# Título para las tablas que listan artículos: el de OpenAlex; si el registro no está en OpenAlex, su identificador
# (DOI; si no hay, ID de OpenAlex, de arXiv o EID de Scopus), para que se pueda recuperar.
_POR_RID = None
def titulo_o_id(rid):
    global _POR_RID
    if _POR_RID is None: _POR_RID = {r["rid"]: r for r in _corpus_csv()}
    r = _POR_RID[rid]; t = " ".join(r["titulo_openalex"].split())
    if t: return t
    for k, lab in (("doi", "DOI"), ("openalex_id", "OpenAlex"), ("arxiv_id", "arXiv"), ("eid", "EID Scopus")):
        if r[k]: return f"{lab} {r[k].replace('https://openalex.org/', '')}"
    raise ValueError(f"{rid} no tiene título ni identificador")
