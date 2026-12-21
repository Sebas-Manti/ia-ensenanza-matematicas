"""28 · Fase B (P9b, pasos 1–2): muestra estratificada de texto completo de acceso abierto y descarga de los PDF.
- PDF de acceso abierto = best_oa_location.pdf_url de OpenAlex, tomado de data/raw/openalex (por DOI o id OpenAlex)
  o, si el registro no está allí, consultando OpenAlex por DOI (respuestas en data/clean/openalex_oa_nucleo.json;
  si el archivo existe, no se vuelve a consultar).
- Estratos = función × usuario (19_funcion_usuario.py): ensenanza, aprendizaje, eval_estudiante, eval_docente.
  Por estrato se baraja (semilla 20261217) la lista de candidatos con PDF ordenada por rid y se toman 18 descargas
  válidas (si el estrato tiene menos, todos); si una falla se pasa al siguiente del mismo estrato. Los estratos se
  procesan del más pequeño al más grande y un registro ya tomado no se repite. Se agregan los colombianos del núcleo con PDF.
- Descarga a data/raw/texto_completo/<rid>.pdf (no se modifica después; si ya existe, no se descarga otra vez).
- Registro: data/clean/texto_completo_estado.csv (rid, estrato, url, estado ok/fallo, motivo)."""
# NO ADAPTADO al repositorio público: usa las rutas del proyecto de trabajo (data/, screening/, outputs/) y necesita data/clean/corpus_unificado.csv y la red (descarga de PDF), que no se publica. No lo corre reproducir.sh; su resultado está en datos/extraccion/texto_completo_estado.csv.
import csv, gzip, json, pathlib, random, time, urllib.parse
import requests
B = pathlib.Path(__file__).resolve().parents[1]
csv.field_size_limit(10**9)
SEMILLA, N = 20261217, 18
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36',
      'Accept': 'application/pdf,*/*;q=0.8'}
nuc = {r['rid']: r for r in csv.DictReader(open(B/'data/clean/incluidos_final.csv', encoding='utf-8'))}
cu = {r['rid']: r for r in csv.DictReader(open(B/'data/clean/corpus_unificado.csv', encoding='utf-8')) if r['rid'] in nuc}
# --- OpenAlex desde data/raw
raw = {}
for l in gzip.open(B/'data/raw/openalex/openalex_2026-12-09.jsonl.gz', 'rt', encoding='utf-8'):
    w = json.loads(l); b = w.get('best_oa_location') or {}
    v = b.get('pdf_url')
    raw[w['id']] = v
    d = (w.get('doi') or '').lower().replace('https://doi.org/', '')
    if d: raw[d] = v
def oa_id(r):
    for t in r['ids_origen'].split('|'):
        t = t.strip()
        if t.startswith('openalex:'): return t[len('openalex:'):]
cache_p = B/'data/clean/openalex_oa_nucleo.json'
cache = json.load(open(cache_p)) if cache_p.exists() else None
consultar = cache is None
if consultar: cache = {}
pdf = {}
for rid, r in sorted(cu.items()):
    d = r['doi'].lower().strip(); k = oa_id(r)
    if d and d in raw: pdf[rid] = raw[d]; continue
    if k and k in raw: pdf[rid] = raw[k]; continue
    if not d: pdf[rid] = None; continue
    if consultar:
        try:
            x = requests.get('https://api.openalex.org/works/doi:' + urllib.parse.quote(d), timeout=30)
            cache[d] = ((x.json().get('best_oa_location') or {}).get('pdf_url')) if x.status_code == 200 else None
        except Exception: cache[d] = None
        time.sleep(0.2)
    pdf[rid] = cache.get(d)
if consultar: json.dump(cache, open(cache_p, 'w'), indent=1, sort_keys=True)
# --- estratos función × usuario
def estratos(r):
    f, u = r['funcion'], r['usuario_ia']; s = []
    did, ev = f in ('didactica', 'ambas'), f in ('evaluativa', 'ambas')
    est, doc = u in ('estudiante', 'ambos'), u in ('docente', 'ambos')
    if did and doc: s.append('ensenanza')
    if did and est: s.append('aprendizaje')
    if ev and est: s.append('eval_estudiante')
    if ev and doc: s.append('eval_docente')
    return s
cand = {e: [] for e in ('ensenanza', 'aprendizaje', 'eval_estudiante', 'eval_docente')}
for rid in sorted(nuc):
    if pdf.get(rid):
        for e in estratos(nuc[rid]): cand[e].append(rid)
total = {e: sum(e in estratos(r) for r in nuc.values()) for e in cand}
dest = B/'data/raw/texto_completo'; dest.mkdir(parents=True, exist_ok=True)
def baja(rid, url):
    p = dest/f'{rid}.pdf'
    if p.exists(): return 'ok', 'ya descargado'
    try:
        x = requests.get(url, headers=UA, timeout=60, allow_redirects=True)
        if x.status_code != 200: return 'fallo', f'http {x.status_code}'
        if not x.content.startswith(b'%PDF'): return 'fallo', 'no es PDF'
        p.write_bytes(x.content); p.chmod(0o444); return 'ok', ''
    except Exception as e: return 'fallo', type(e).__name__
filas, tomado = [], set()
for e in sorted(cand, key=lambda e: len(cand[e])):
    lista = sorted(cand[e]); random.Random(SEMILLA).shuffle(lista); ok = 0
    for rid in lista:
        if ok >= N: break
        if rid in tomado: continue
        tomado.add(rid); est, mot = baja(rid, pdf[rid])
        filas.append([rid, e, pdf[rid], est, mot]); ok += est == 'ok'
    print(f'{e}: {total[e]} en el núcleo, {len(cand[e])} con PDF, {ok} descargados')
col = [r['rid'] for r in csv.DictReader(open(B/'outputs/tablas/colombia.csv', encoding='utf-8')) if r['en_nucleo'] == 'si']
for rid in sorted(col):
    if rid in tomado or not pdf.get(rid): continue
    tomado.add(rid); est, mot = baja(rid, pdf[rid]); filas.append([rid, 'colombia', pdf[rid], est, mot])
with open(B/'data/clean/texto_completo_estado.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['rid', 'estrato', 'url', 'estado', 'motivo']); w.writerows(filas)
print(f'núcleo con PDF OA: {sum(1 for v in pdf.values() if v)} de {len(nuc)}; intentos {len(filas)}, ok {sum(f[3]=="ok" for f in filas)}, fallos {sum(f[3]=="fallo" for f in filas)}')
print('colombianos del núcleo:', {r: ('pdf' if pdf.get(r) else 'sin pdf') for r in col})
