"""Valida el formato de un CSV de codificación contra la sección 4 del protocolo.
Solo imprime errores de formato (rid y campo), nunca decisiones ni conteos por categoría.
Uso: python3 scripts/06_validar_codificacion.py <registros.txt> <salida.csv> [...]"""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (data/, screening/, outputs/) y necesita los lotes de lectura con resúmenes, que no se publica. No lo corre reproducir.sh; su resultado está en datos/cribado/A_unido.csv y B_unido.csv (ya validados).
import csv, sys

COLS = ("rid,decision,codigo,nivel,subrama,contenido,area,funcion,uso_eval,metodo,usuario_ia,"
        "tipo_ia,tipo_dato,diseno,detalle_otro").split(",")
V = {k: set(v.split()) for k, v in {
    "nivel": "preescolar primaria secundaria media tecnico_tecnologico universitario posgrado varios ne",
    "subrama": "ensenanza_aprendizaje evaluacion formacion_docente curriculo dificultades_errores",
    "area": "numeros algebra geometria estadistica_probabilidad calculo discretas_logica modelacion varias ne",
    "funcion": "didactica evaluativa ambas",
    "uso_eval": "calificacion retroalimentacion diagnostico generacion_items na",
    "metodo": "practica_adaptativa tutoria_dialogo resolucion_problemas visualizacion gamificacion colaborativo "
              "proyectos_indagacion planeacion_docente otro ne",
    "usuario_ia": "estudiante docente ambos",
    "tipo_ia": "generativa_llm tutor_inteligente adaptativo nlp_evaluacion otro ne",
    "tipo_dato": "personas sistema",
    "diseno": "experimental cuasi diseno_evaluado encuesta cualitativo mixto evaluacion_sistema ne"}.items()}
MULTI = {"subrama", "tipo_ia", "uso_eval", "metodo", "nivel"}  # nivel: niveles declarados con ';' (sección 1)
COD = {"incluir": {""}, "excluir": {f"E{i}" for i in range(1, 10)}, "dudoso": {"D", "D_regla"}}

ids = [l.split(" | ")[0].strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
for ruta in sys.argv[2:]:
    err = []
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        filas = list(csv.reader(f))
    if filas[0] != COLS:
        err.append("encabezado distinto")
    if [x[0] for x in filas[1:]] != ids:
        err.append("rid faltantes, repetidos o en otro orden")
    for x in filas[1:]:
        if len(x) != len(COLS):
            err.append(f"{x[0]}: {len(x)} columnas"); continue
        r = dict(zip(COLS, x))
        if r["codigo"] not in COD.get(r["decision"], ()):
            err.append(f"{r['rid']}: decision/codigo no validos")
        if r["decision"] == "excluir":
            if any(r[c] for c in COLS[3:]):
                err.append(f"{r['rid']}: excluido con campos llenos")
            continue
        for c, ok in V.items():
            vals = r[c].split(";") if c in MULTI else [r[c]]
            if not set(vals) <= ok:
                err.append(f"{r['rid']}: {c} no valido")
        if not r["contenido"]:
            err.append(f"{r['rid']}: contenido vacio")
        hay = any("otro" in r[c].split(";") for c in ("metodo", "tipo_ia"))
        if hay != bool(r["detalle_otro"]) or len(r["detalle_otro"].split()) > 6:
            err.append(f"{r['rid']}: detalle_otro")
    print(f"{ruta}: {len(filas) - 1} filas,", "formato ok" if not err else f"{len(err)} errores")
    for e in err:
        print("  ", e)
