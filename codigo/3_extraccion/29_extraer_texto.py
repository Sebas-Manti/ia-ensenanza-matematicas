"""29 · Fase B (P9b, paso 3): extrae con pypdf el texto de data/raw/texto_completo/<rid>.pdf (estado ok en
data/clean/texto_completo_estado.csv) y guarda solo método y resultados (≤ 25 000 caracteres) en data/clean/texto/<rid>.txt.
Regla: inicio = primer encabezado de método cuyo tramo hasta el fin tenga ≥ 5 000 caracteres (si ninguno, el más largo) (Method(s), Methodology, Materials and methods, Research design,
Metodología, Método(s), Metodologia); fin = primer encabezado de discusión, conclusiones o referencias posterior a
un encabezado de resultados (o al inicio, si no hay resultados). Si no se halla encabezado de método, se toma el texto
desde el 20 % del documento hasta las referencias (marca `sin_encabezado`). Registro: data/clean/texto_extraccion.csv.
Versión 2 (18-dic-2026, decisión del autor): si método + resultados pasan de 25 000 caracteres no se trunca al final;
se busca la sección de resultados (Results/Findings/Resultados) y se conserva completa (hasta 17 500 si hay método;
25 000 si no), y el método ocupa el espacio restante (al menos 7 500). Si no hay encabezado de resultados dentro del tramo pero sí después, se añade."""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (data/, screening/, outputs/) y necesita los PDF de texto completo (licencias variadas), que no se publica. No lo corre reproducir.sh; su resultado está en datos/extraccion/texto_extraccion.csv.
import csv, pathlib, re
from pypdf import PdfReader
B = pathlib.Path(__file__).resolve().parents[1]
MAX = 25000
MAX_RES = 17500  # tope de la sección de resultados cuando hay método: el método conserva al menos 7 500 caracteres
H = r'^\s*(?:\d+(?:\.\d+)*\.?|[IVX]+\.)?\s*'
MET = re.compile(H + r'(materials? and methods?|methods?|methodology|research (?:design|method(?:ology)?)|study design|metodolog[íi]a|m[ée]todos?|materiales y m[ée]todos)\b[^\n]{0,40}$', re.I | re.M)
RES = re.compile(H + r'(results?|findings|resultados?|hallazgos)\b[^\n]{0,40}$', re.I | re.M)
FIN = re.compile(H + r'(discussions?|conclusions?|references|bibliography|discusi[óo]n|conclus[ãa]o|conclusiones?|referencias|refer[êe]ncias)\b[^\n]{0,40}$', re.I | re.M)
REF = re.compile(H + r'(references|bibliography|referencias|refer[êe]ncias)\s*$', re.I | re.M)
est = [r for r in csv.DictReader(open(B/'data/clean/texto_completo_estado.csv', encoding='utf-8')) if r['estado'] == 'ok']
out = B/'data/clean/texto'; out.mkdir(parents=True, exist_ok=True)
for f in out.glob('*.txt'): f.unlink()
reg = []
for r in est:
    rid = r['rid']
    try:
        t = '\n'.join((p.extract_text() or '') for p in PdfReader(str(B/'data/raw/texto_completo'/f'{rid}.pdf')).pages)
    except Exception as e:
        reg.append([rid, r['estrato'], 0, 0, 'error_pdf']); continue
    t = re.sub(r'[ \t]+', ' ', t)
    def tramo(m):
        rs = RES.search(t, m.end()); desde = rs.end() if rs else m.end()
        f = FIN.search(t, desde)
        return m.start(), (f.start() if f else len(t)), ('encabezados' if rs else 'metodo_sin_resultados')
    tramos = [tramo(m) for m in MET.finditer(t)]
    if tramos:
        # el primer encabezado de método cuyo tramo tenga ≥ 5 000 caracteres (evita el resumen estructurado); si ninguno, el más largo
        i, j, modo = next((x for x in tramos if x[1] - x[0] >= 5000), max(tramos, key=lambda x: x[1] - x[0]))
    else:
        i = int(len(t) * .2); rf = None
        for rf in REF.finditer(t): pass
        j = rf.start() if rf and rf.start() > i else len(t); modo = 'sin_encabezado'
    seg = t[i:j].strip()
    # v2 (18-dic): si el tramo pasa de MAX, no se trunca al final: se conserva la sección de resultados completa
    # (hasta MAX) y el método ocupa el espacio que quede, unidos por «[...]».
    rs = RES.search(t, i)
    if rs and rs.start() < j:
        res = t[rs.start():j].strip()
    elif rs:  # sin encabezado de resultados dentro del tramo: se busca después y se corta en el fin siguiente
        f2 = FIN.search(t, rs.end()); res = t[rs.start():(f2.start() if f2 else len(t))].strip(); modo += '+resultados'
        seg = seg + '\n[...]\n' + res
    else:
        res = ''
    if len(seg) > MAX:
        if res:
            met = t[i:rs.start()].strip() if rs.start() > i else ''
            res = res[:MAX_RES if met else MAX]
            resto = MAX - len(res) - 7
            s = (met[:resto] + '\n[...]\n' + res) if resto > 0 and met else res
            modo += '_recorte_metodo'
        else:
            s = seg[:MAX]; modo += '_truncado'
    else:
        s = seg
    if len(s) < 1500: modo += '_corto'
    (out/f'{rid}.txt').write_text(s, encoding='utf-8')
    reg.append([rid, r['estrato'], len(t), len(s), modo])
with open(B/'data/clean/texto_extraccion.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['rid', 'estrato', 'caracteres_pdf', 'caracteres_guardados', 'modo']); w.writerows(reg)
import collections
print(len(reg), 'textos;', dict(collections.Counter(x[4] for x in reg)))
