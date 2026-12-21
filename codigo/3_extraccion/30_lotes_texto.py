"""30 · Fase B (P9b, paso 4): reparte los textos de data/clean/texto/ en lotes de ~6 (orden por rid, reparto
circular en ceil(n/6) lotes) → screening/lotes_T/T_<nn>.txt, una línea por rid. Sin azar."""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (data/, screening/, outputs/) y necesita los textos extraídos de los PDF, que no se publica. No lo corre reproducir.sh; su resultado está en datos/extraccion/T_unido.csv.
import pathlib
B = pathlib.Path(__file__).resolve().parents[1]
rids = sorted(p.stem for p in (B/'data/clean/texto').glob('R*.txt'))
out = B/'screening/lotes_T'; out.mkdir(parents=True, exist_ok=True)
for f in out.glob('*.txt'): f.unlink()
k = -(-len(rids) // 6)
for n in range(k):
    (out/f'T_{n+1:02d}.txt').write_text('\n'.join(rids[n::k]) + '\n', encoding='utf-8')
print(f'{len(rids)} textos en {k} lotes')
