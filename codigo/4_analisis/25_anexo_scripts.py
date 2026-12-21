"""P8.5 (plan v3). Anexo de scripts: escribe outputs/tablas/anexo_scripts.tex, que transcribe con \\VerbatimInput (fvextra) el código
de los scripts 03 a 25 y de comun_p6.py, cada uno con una línea de propósito. Solo código: no incluye datos.
Los propósitos están escritos aquí; si se agrega un script, hay que agregar su línea (el script falla si falta alguna)."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
from comun_p6 import *
PROP = {
 "03_unificar.py": "Une las exportaciones de Scopus, Dimensions, OpenAlex y arXiv y elimina duplicados por DOI y por título normalizado.",
 "04_filtros.py": "Aplica los filtros F1 (tipo), F2 (idioma y año) y F3 (título), retira los registros sin resumen (E8) y corta los lotes de lectura.",
 "05_calibracion.py": "Sortea los 25 registros de la calibración (semilla 20261214).",
 "06_validar_codificacion.py": "Valida el formato de cada archivo de codificación contra el libro de códigos.",
 "07_kappa_calibracion.py": "Calcula el kappa de Cohen de la calibración entre el autor, A y B, y lista los desacuerdos.",
 "08_unir_P4.py": "Valida y une los 21 lotes del Revisor A y cuenta sus decisiones.",
 "09_aplicar_correcciones.py": "Aplica las reglas del autor sobre la lectura de A (protocolo 2.8) sin modificar los lotes originales.",
 "10_muestra_B.py": "Arma la muestra estratificada de la auditoría de B (todos los dudosos, 20 % de incluidos y 20 % de excluidos).",
 "11_comparar_AB.py": "Compara A y B, calcula el acuerdo de la auditoría y separa los desacuerdos explicados por E9 de los demás.",
 "12_muestra_B2.py": "Arma la ampliación dirigida de la auditoría: incluidos de A con diseño encuesta, cualitativo, mixto o no especificado.",
 "13_finalizar.py": "Aplica las reglas de resolución (E9, DD, decisión del autor) y escribe el estado final de cada registro y el núcleo.",
 "14_hoja_resolucion.py": "Prepara la hoja con los desacuerdos y sus resúmenes para que el autor los resuelva.",
 "comun_p6.py": "Utilidades compartidas por los scripts de análisis: rutas, carga del corpus y del núcleo, etiquetas y tablas.",
 "15_prisma.py": "Calcula las cifras del PRISMA, escribe las macros base de cifras.tex y dibuja el diagrama.",
 "16_concentrados.py": "Concentrados del núcleo por nivel, subrama, área, contenido, función, método, usuario y tipo de IA.",
 "17_produccion.py": "Producción por año y periodo en el corpus y en el núcleo.",
 "18_mapa.py": "Completa los países de afiliación desde los datos crudos y dibuja el mapa de densidad del corpus y del núcleo.",
 "19_funcion_usuario.py": "Clasifica el núcleo en enseñanza, aprendizaje, evaluación por el estudiante y evaluación por el docente.",
 "20_contingencia.py": "Tablas de contingencia del núcleo: nivel, método y área por función.",
 "21_colombia.py": "Lista los registros del corpus con afiliación colombiana, con institución y ciudad (ROR), y dibuja el mapa por ciudad.",
 "22_cifras_paper.py": "Agrega a cifras.tex las macros del artículo y escribe sus tablas complementarias.",
 "23_anexo_decisiones.py": "Convierte el registro de decisiones del autor en la tabla del anexo.",
 "24_diagrama_proceso.py": "Dibuja el diagrama de flujo del proceso de selección (quién decide y con qué n).",
 "25_anexo_scripts.py": "Genera este anexo.",
 "26_lotes_fase_b.py": "Fase B: lotes de resúmenes del núcleo y de los registros colombianos para la extracción.",
 "27_validar_fase_b.py": "Fase B: valida ids y etiquetas de la extracción (resumen, texto completo o resumen leído por Sonnet) e imprime el % de ne.",
 "28_muestra_texto.py": "Fase B: muestra estratificada por función × usuario y descarga de los PDF de acceso abierto.",
 "29_extraer_texto.py": "Fase B: extrae método y resultados del PDF, priorizando la sección de resultados.",
 "30_lotes_texto.py": "Fase B: lotes de textos completos para los agentes.",
 "31_resumen_vs_texto.py": "Fase B: compara la extracción por fuente (resumen vs. texto) y por modelo (Haiku vs. Sonnet).",
 "32_lote_resumen_sonnet.py": "Fase B: lote con los resúmenes de la muestra para la relectura con Sonnet.",
 "33_tematicas.py": "Fase C: resultados por temática (área × función-usuario): diseño, temporalidad, análisis, sentido y resultados típicos.",
 "34_asociacion_acm.py": "Fase C: chi cuadrado (o Monte Carlo) con Holm y V de Cramér por pares; ACM de casos completos (sensibilidad).",
 "35_acm_especifica.py": "Fase C: ACM específica con los 705 estudios (ne como categoría pasiva; área y sentido suplementarias).",
 "36_validacion.py": "Validación posterior: kappa del autor (a ciegas) frente a la decisión final, con IC bootstrap.",
 "37_sankey.py": "Diagrama de flujo (Sankey) del núcleo: usuario de la IA, función y método o uso evaluativo.",
 "38_acm_extremos.py": "ACM específica: categorías alejadas del centro y pasivas raras, con su perfil y los estudios más extremos.",
}
# Versión pública: los scripts están repartidos en codigo/<etapa>/; se ordenan por su número original.
RUTA = {p.name: p for p in (R / "codigo").glob("*/*.py")}
orden = sorted(x for x in RUTA if x[:2].isdigit() and x[:2] >= "03")
orden.insert(orden.index("15_prisma.py"), "comun_p6.py")
falta = [x for x in orden if x not in PROP]; sobra = [x for x in PROP if x not in orden]
assert not falta and not sobra, (falta, sobra)
L = ["% Generado por scripts/25_anexo_scripts.py. No editar a mano."]
for x in orden:
    lin = sum(1 for _ in open(RUTA[x], encoding="utf-8"))
    L += [r"\subsection*{\texttt{" + tex(x) + "}}", tex(PROP[x]) + f" ({lin} líneas.)", r"\VerbatimInput[fontsize=\letramd]{../" + RUTA[x].relative_to(R).as_posix() + "}", ""]
(TAB / "anexo_scripts.tex").write_text("\n".join(L), encoding="utf-8")
print("scripts en el anexo:", len(orden), "|", orden[0], "a", orden[-1])
