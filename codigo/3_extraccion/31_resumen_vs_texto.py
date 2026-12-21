"""31 · Fase B (P9b, paso 5; revisión del autor del 18-dic): en los registros de la muestra de texto completo separa
dos efectos sobre la extracción:
  - fuente: resumen (Sonnet, screening/S_unido.csv) vs. texto completo (Sonnet, screening/T_unido.csv), mismo modelo;
  - modelo: resumen leído por Haiku (screening/R_unido.csv, P9a) vs. el mismo resumen leído por Sonnet (S_unido.csv).
Por campo: % ne en cada lado (en `sentido`, no_reporta), acuerdo exacto, acuerdo cuando ninguno es ne y casos en que
el primer lado no informa y el segundo sí. En `analisis` (multietiqueta) el acuerdo compara conjuntos y se añade el
Jaccard medio. `resultado` (texto libre) solo se compara por % ne.
Salidas: outputs/tablas/resumen_vs_texto.{csv,tex}. Correr después de 27 (R, S y T).
Versión pública: lee datos/extraccion/{R,S,T}_unido.csv y escribe resultados/tablas/resumen_vs_texto.{csv,tex}."""
# Versión del repositorio público: rutas relativas a la raíz; lee solo de datos/ y escribe solo en resultados/.
import csv, pathlib
B = pathlib.Path(__file__).resolve().parents[2]
TAB = B/'resultados/tablas'; TAB.mkdir(parents=True, exist_ok=True)
lee = lambda f: {r['rid']: r for r in csv.DictReader(open(B/'datos/extraccion'/f, encoding='utf-8'))}
R, S, T = lee('R_unido.csv'), lee('S_unido.csv'), lee('T_unido.csv')
ids = sorted(set(S) & set(T)); n = len(ids)
assert set(ids) == set(T) and set(ids) <= set(R)
NE = {'sentido': 'no_reporta'}
conj = lambda v: frozenset(x for x in v.split(';') if x)
def compara(X, Y, etiqueta):
    filas = []
    for c in ['resultado', 'sentido', 'diseno', 'temporalidad', 'analisis']:
        ne = NE.get(c, 'ne')
        nx = sum(X[i][c] == ne for i in ids); ny = sum(Y[i][c] == ne for i in ids)
        gan = sum(X[i][c] == ne and Y[i][c] != ne for i in ids)
        if c == 'resultado': filas.append([etiqueta, c, n, nx, ny, gan, '', '', '', '']); continue
        eq = (lambda i: conj(X[i][c]) == conj(Y[i][c])) if c == 'analisis' else (lambda i: X[i][c] == Y[i][c])
        amb = [i for i in ids if X[i][c] != ne and Y[i][c] != ne]
        jac = ''
        if c == 'analisis' and amb:
            jac = f"{sum(len(conj(X[i][c]) & conj(Y[i][c])) / len(conj(X[i][c]) | conj(Y[i][c])) for i in amb) / len(amb):.2f}"
        filas.append([etiqueta, c, n, nx, ny, gan, sum(eq(i) for i in ids), len(amb), sum(eq(i) for i in amb), jac])
    return filas
F = compara(S, T, 'fuente') + compara(R, S, 'modelo')
with open(TAB/'resumen_vs_texto.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['comparacion', 'campo', 'n', 'ne_a', 'ne_b', 'ne_a_informa_b', 'acuerdo_exacto', 'n_ambos_informan', 'acuerdo_ambos_informan', 'jaccard_medio'])
    w.writerows(F)
pct = lambda a, b: f'{100*a/b:.1f}'.replace('.', ',') if b else '--'
nom = {'resultado': 'Resultado', 'sentido': 'Sentido$^a$', 'diseno': 'Diseño', 'temporalidad': 'Temporalidad', 'analisis': 'Análisis$^b$'}
cab = {'fuente': (r'\multicolumn{6}{@{}l}{\emph{a) Efecto de la fuente: resumen vs.\ texto completo (ambos Sonnet)}} \\', 'resumen', 'texto'),
       'modelo': (r'\multicolumn{6}{@{}l}{\emph{b) Efecto del modelo: el mismo resumen leído por Haiku vs.\ Sonnet}} \\', 'Haiku', 'Sonnet')}
L = [r'\begin{tabular}{@{}lrrrrr@{}}', r'\toprule',
     r'Campo & \% ne (A) & \% ne (B) & A no informa, B sí & Acuerdo (\%) & Acuerdo si ambos informan (\%) \\']
for e in ('fuente', 'modelo'):
    L += [r'\midrule', cab[e][0], f'\\multicolumn{{6}}{{@{{}}l}}{{\\footnotesize A = {cab[e][1]}; B = {cab[e][2]}}} \\\\', r'\addlinespace']
    for _, c, n_, nx, ny, g, ac, nb, acb, jac in [x for x in F if x[0] == e]:
        a = pct(ac, n_) if ac != '' else '--'
        b = (f'{pct(acb, nb)} ($n={nb}$)' + (f'; Jaccard {jac.replace(".", ",")}' if jac else '')) if ac != '' else '--'
        L.append(f'{nom[c]} & {pct(nx, n_)} & {pct(ny, n_)} & {g} & {a} & {b} \\\\')
L += [r'\bottomrule', r'\end{tabular}', '',
      rf'\par\footnotesize $n={n}$ registros con texto completo de acceso abierto. «ne»: la fuente leída no lo informa. '
      r'$^a$ En sentido, «ne» = no\_reporta. $^b$ Acuerdo exacto del conjunto de etiquetas; Jaccard medio cuando ambos informan.']
(TAB/'resumen_vs_texto.tex').write_text('\n'.join(L) + '\n', encoding='utf-8')
for x in F: print(x)
