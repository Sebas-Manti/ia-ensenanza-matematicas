"""26 · Fase B (P9a): lotes de 100 registros del núcleo (rid | título | resumen completo) para la extracción desde
el resumen, y un lote con los registros colombianos del corpus para el campo `aborda`.
Lee data/clean/incluidos_final.csv, data/clean/para_lectura.csv y outputs/tablas/colombia.csv.
Escribe screening/lotes_R/R_01.txt ... y screening/lotes_R/colombia.txt. Sin azar (orden por rid)."""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (data/, screening/, outputs/) y necesita data/clean/para_lectura.csv (resúmenes), que no se publica. No lo corre reproducir.sh; su resultado está en datos/extraccion/R_unido.csv.
import csv, pathlib, re
B = pathlib.Path(__file__).resolve().parents[1]
csv.field_size_limit(10**9)
def limpia(t): return re.sub(r'\s+', ' ', (t or '')).replace('|', '/').strip()
lect = {r['rid']: r for r in csv.DictReader(open(B/'data/clean/para_lectura.csv', encoding='utf-8'))}
nuc = sorted(r['rid'] for r in csv.DictReader(open(B/'data/clean/incluidos_final.csv', encoding='utf-8')))
out = B/'screening/lotes_R'; out.mkdir(parents=True, exist_ok=True)
for f in out.glob('*.txt'): f.unlink()
def escribe(nombre, rids):
    with open(out/nombre, 'w', encoding='utf-8') as f:
        f.write('rid | título | resumen\n')
        for r in rids:
            f.write(f"{r} | {limpia(lect[r]['titulo'])} | {limpia(lect[r]['resumen'])}\n")
n = 0
for i in range(0, len(nuc), 100):
    n += 1; escribe(f'R_{n:02d}.txt', nuc[i:i+100])
col = sorted(r['rid'] for r in csv.DictReader(open(B/'outputs/tablas/colombia.csv', encoding='utf-8')))
escribe('colombia.txt', col)
print(f'núcleo {len(nuc)} en {n} lotes; colombia {len(col)}')
