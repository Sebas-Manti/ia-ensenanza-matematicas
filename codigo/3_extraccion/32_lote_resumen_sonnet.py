"""32 · Fase B (revisión del autor, 18-dic): lote con los resúmenes de los 67 registros de la muestra de texto completo
(data/clean/texto/*.txt), en el formato de 26 (rid | título | resumen), para que un agente Sonnet repita la extracción
de P9a → screening/R_sonnet67.csv. Permite separar el efecto de la fuente (resumen vs. texto, ambos Sonnet) del efecto
del modelo (resumen Haiku vs. resumen Sonnet). Escribe screening/lotes_R/S67.txt."""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (data/, screening/, outputs/) y necesita data/clean/para_lectura.csv (resúmenes), que no se publica. No lo corre reproducir.sh; su resultado está en datos/extraccion/S_unido.csv.
import csv, pathlib, re
B = pathlib.Path(__file__).resolve().parents[1]
csv.field_size_limit(10**9)
limpia = lambda t: re.sub(r'\s+', ' ', (t or '')).replace('|', '/').strip()
lect = {r['rid']: r for r in csv.DictReader(open(B/'data/clean/para_lectura.csv', encoding='utf-8'))}
rids = sorted(p.stem for p in (B/'data/clean/texto').glob('R*.txt'))
with open(B/'screening/lotes_R/S67.txt', 'w', encoding='utf-8') as f:
    f.write('rid | título | resumen\n')
    for r in rids: f.write(f"{r} | {limpia(lect[r]['titulo'])} | {limpia(lect[r]['resumen'])}\n")
print(len(rids), 'resúmenes')
