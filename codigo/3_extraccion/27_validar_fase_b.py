"""27 · Fase B (P9a/P9b): valida screening/R/*.csv (desde el resumen) o screening/T/*.csv (texto completo):
encabezado, ids contra la entrada, etiquetas cerradas (protocolo 3.0, sección 4.1), largo de `resultado` (≤ 25
palabras) y `evidencia` (≤ 15). Escribe screening/<R|T>_unido.csv (con fuente_lectura) e imprime faltantes,
errores y el % de ne por campo.  Uso: python3 scripts/27_validar_fase_b.py R|T|S  (S = screening/R_sonnet67.csv, resúmenes de la muestra leídos por Sonnet → screening/S_unido.csv)"""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (data/, screening/, outputs/) y necesita los lotes sueltos R/ y T/ y los textos extraídos, que no se publica. No lo corre reproducir.sh; su resultado está en datos/extraccion/R_unido.csv, S_unido.csv y T_unido.csv.
import csv, pathlib, sys
B = pathlib.Path(__file__).resolve().parents[1]
csv.field_size_limit(10**9)
modo = sys.argv[1] if len(sys.argv) > 1 else 'R'
CAT = {'sentido': {'favorable', 'mixto', 'sin_efecto', 'desfavorable', 'no_reporta'},
       'diseno': {'experimental', 'cuasi', 'correlacional', 'encuesta', 'cualitativo', 'mixto', 'evaluacion_sistema', 'ne'},
       'temporalidad': {'transversal', 'pre_post', 'longitudinal', 'ne'}}
AN = {'comparacion', 'correlacion', 'categorizacion', 'descriptivo', 'metricas_sistema', 'ne'}
cols = ['rid', 'resultado', 'sentido', 'diseno', 'temporalidad', 'analisis'] + (['evidencia'] if modo == 'T' else [])
if modo == 'R':
    esperados = sorted(r['rid'] for r in csv.DictReader(open(B/'data/clean/incluidos_final.csv', encoding='utf-8')))
else:
    esperados = sorted(p.stem for p in (B/'data/clean/texto').glob('R*.txt'))
filas, err = {}, []
archivos = [B/'screening/R_sonnet67.csv'] if modo == 'S' else sorted((B/'screening'/modo).glob('*.csv'))
for p in archivos:
    rd = csv.DictReader(open(p, encoding='utf-8-sig'))
    if rd.fieldnames != cols: err.append(f'{p.name}: encabezado {rd.fieldnames}'); continue
    for r in rd:
        r = {k: (v or '').strip() for k, v in r.items()}; rid = r['rid']
        if rid not in esperados: err.append(f'{p.name}: rid ajeno {rid}'); continue
        if rid in filas: err.append(f'{p.name}: rid repetido {rid}'); continue
        e = [k for k, v in CAT.items() if r[k] not in v]
        an = [x.strip() for x in r['analisis'].split(';') if x.strip()]
        if not an or any(x not in AN for x in an) or ('ne' in an and len(an) > 1): e.append('analisis')
        if not r['resultado'] or len(r['resultado'].split()) > 25: e.append('resultado')
        if modo == 'T' and (not r['evidencia'] or len(r['evidencia'].split()) > 15): e.append('evidencia')
        if e: err.append(f'{p.name}: {rid} {e}')
        r['analisis'] = ';'.join(an); r['archivo'] = p.name; filas[rid] = r
falt = [r for r in esperados if r not in filas]
print(f'{modo}: {len(filas)} de {len(esperados)} filas; faltantes {len(falt)}; errores {len(err)}')
for x in err[:40]: print('  ', x)
if falt: print('  faltantes:', ' '.join(falt))
with open(B/'screening'/f'{modo}_unido.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(cols + ['fuente_lectura'])
    for rid in esperados:
        if rid in filas: w.writerow([filas[rid][c] for c in cols] + ['texto_completo' if modo == 'T' else 'resumen'])
n = len(filas) or 1
ne = lambda c, v='ne': sum(filas[r][c] == v for r in filas)
print('% ne por campo: ' + ', '.join([f"resultado {100*ne('resultado')/n:.1f}", f"sentido(no_reporta) {100*ne('sentido','no_reporta')/n:.1f}",
      f"diseno {100*ne('diseno')/n:.1f}", f"temporalidad {100*ne('temporalidad')/n:.1f}", f"analisis {100*ne('analisis')/n:.1f}"]))
sys.exit(1 if err or falt else 0)
