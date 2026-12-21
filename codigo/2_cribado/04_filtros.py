"""Filtros F1-F3 y código E8 del protocolo 2.4 (sección 2 y sección 3). Sin IA.

Lee    : data/clean/corpus_unificado.csv (salida de 03), data/raw/ (solo lectura)
Escribe: data/clean/para_lectura.csv     rid, titulo, resumen (<= 1200 caracteres), palabras_clave
         data/clean/metadatos.csv        rid, anio, periodo, tipo, revisado_pares, idioma, pais, fuente
         data/clean/excluidos_script.csv rid, filtro, motivo, titulo  (todo lo que sale, para el PRISMA)
         data/clean/embudo.csv           etapa, n, excluidos
         data/clean/openalex_por_doi.json  caché de las consultas por DOI (si existe, no se vuelve a consultar)
         screening/lotes/lote_NN.txt     125 registros por lote: rid | título | resumen | palabras clave
Uso: python3 scripts/04_filtros.py [raiz_proyecto]

Por qué se relee data/raw: 03 conserva de cada campo el valor MÁS LARGO entre las bases. Eso sirve para el
resumen, pero no para el tipo ("preprint" le gana a "article"), la fuente ni el país. Aquí esos tres campos se
toman por prioridad de base: Scopus > Dimensions > OpenAlex > arXiv (en el tipo, Dimensions no informa).
"""
# REQUIERE EXPORTACIONES PROPIAS DE SCOPUS/DIMENSIONS (lee la salida de 03 y data/raw). Usa las rutas del proyecto de trabajo; no lo corre reproducir.sh. Sus resultados publicados: datos/cribado/embudo.csv, excluidos_script.csv y reporte_unificacion.txt.
import collections, csv, gzip, html, importlib.util, json, pathlib, re, sys, time, unicodedata
import ssl, urllib.parse, urllib.request

try:                       # el Python de python.org en macOS no trae certificados raíz
    import certifi
    SSL = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    SSL = ssl.create_default_context()

csv.field_size_limit(10**9)
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
CLEAN, LOTES = ROOT / "data/clean", ROOT / "screening/lotes"
TAM_LOTE, MAX_RESUMEN, ANIO_MIN = 125, 1200, 2020

# ───────────────────────── F3: DICCIONARIOS (visibles y editables) ─────────────────────────
# Se buscan en el TÍTULO, en minúsculas, sin tildes y con los guiones como espacios. Cada entrada es una
# expresión regular que debe empezar y terminar en límite de palabra; \w* admite terminaciones.
TERMINOS_IA = [
    # IA en general (EN / ES / PT)
    r"artificial intelligen\w*", r"ai", r"ais", r"a\.i\.", r"ia", r"gen ?ai", r"gen ?ia", r"gai", r"aigc", r"xai",
    r"aied", r"ai\d\w*", r"inteligencias? artificia\w*",
    # IA generativa y LLM
    r"generative (?:pre ?trained|model\w*|agent\w*|tool\w*|technolog\w*|intelligen\w*)",
    r"(?:large |small |vision |multimodal )*language models?", r"v?llms?", r"slms?", r"mllms?",
    r"(?:chat)?gpts?(?: ?\d\w*)?", r"\w*gpt", r"chat gpt", r"gemini", r"copilot", r"claude", r"deepseek\w*",
    r"llama ?\d*", r"qwen\w*", r"foundation models?", r"prompt engineering", r"prompting",
    r"retrieval augmented", r"modelos? (?:grandes? )?de (?:lenguaje|linguagem)\w*", r"ingenieria de prompts?",
    r"engenharia de prompts?", r"chat ?bots?", r"conversational agents?", r"agentes? conversaciona\w*",
    r"multi ?agent\w*", r"agentic",
    # aprendizaje automático
    r"machine learning", r"deep learning", r"reinforcement learning", r"neural networks?", r"random forests?",
    r"support vector\w*", r"decision trees?", r"bayesian networks?", r"transformer (?:based|models?)", r"bert",
    r"aprendizaje (?:automatico|profundo|de maquinas?)", r"aprendizado (?:de maquinas?|profundo|automatico)",
    r"aprendizagem (?:de maquinas?|automatica|profunda)", r"rede?s? neurona\w*", r"redes neurais",
    # tutores inteligentes y aprendizaje adaptativo (+ Anexo A del protocolo)
    r"intelligent (?:tutor\w*|learning|teaching|assess\w*|system\w*|agent\w*|assistant\w*|recommend\w*|education\w*)",
    r"cognitive tutors?", r"tutor(?:es|ia|ias)? inteligentes?", r"sistemas? (?:de )?tutor\w* inteligentes?",
    r"adaptive (?:\w+ )?(?:learning|tutor\w*|system\w*|platform\w*|instruction|assess\w*|test\w*|practice|feedback)",
    r"(?:aprendizaje|aprendizagem|plataformas?|sistemas?|ensino|evaluacion|avaliacao) adaptativ\w*",
    r"aleks", r"mathia", r"khanmigo",
    # analítica de aprendizaje / minería de datos educativos
    r"learning analytics", r"(?:educational )?data mining", r"knowledge tracing",
    r"analiticas? (?:de|del) aprendizaje", r"analitica de aprendizagem", r"mineria de datos", r"mineracao de dados",
    # NLP, evaluación automática y otros
    r"natural language processing", r"nlp", r"procesamiento del? lenguaje natural",
    r"processamento de linguagem natural",
    r"(?:automated|automatic|automatically|auto) (?:\w+ ){0,2}(?:grad\w*|scor\w*|assess\w*|feedback|evaluat\w*)",
    r"(?:calificacion|evaluacion|retroalimentacion|correccion|avaliacao|correcao) automat\w*",
    r"recommend(?:er|ation) systems?", r"sistemas? de recomenda\w*", r"computer vision", r"vision por computador\w*",
    r"visao computacional", r"handwrit\w* (?:\w+ ){0,2}recognition",
]
TERMINOS_MATE = [
    # matemáticas en general
    r"math\w*", r"matematic\w*", r"\w*math", r"etnomatematic\w*", r"ethnomathematic\w*", r"numeracy", r"numerac[iy]\w*",
    r"number sense", r"sentido numeric\w*", r"word problems?", r"problemas verbales", r"geogebra",
    # números y aritmética
    r"arithmetic\w*", r"aritmetic\w*", r"fractions?", r"fraccion(?:es)?", r"frac(?:ao|oes)", r"multiplication",
    r"multiplicacion", r"multiplicacao", r"rational numbers?", r"numeros (?:racionales|enteros|racionais|inteiros)",
    # álgebra
    r"\w*algebra\w*", r"equations?", r"ecuacion(?:es)?", r"equac(?:ao|oes)", r"polynomials?", r"polinomios?",
    r"quadratic\w*", r"matrices",
    # geometría
    r"geometr\w*", r"trigonometr\w*",
    # cálculo
    r"calculus", r"calculo", r"derivatives?", r"derivadas?", r"integrals", r"integrales",
    # estadística y probabilidad (el adjetivo "statistical" suelto NO cuenta: suele nombrar el método del estudio)
    r"statistics", r"statistical (?:literacy|reasoning|thinking|education|knowledge|concepts?|learning|problem\w*)",
    r"biostatistics", r"estadistica", r"estatistica", r"probabilit(?:y|ies)", r"probabilidad(?:es)?", r"probabilidades?",
    # lógica y demostración
    r"theorems?", r"teoremas?", r"proofs", r"proof (?:writing|assistants?|comprehension|construction)",
    r"combinatori\w*",
]
# ────────────────────────────────────────────────────────────────────────────────────────────


def compilar(terminos):
    return re.compile(r"(?<!\w)(?:" + "|".join(terminos) + r")(?!\w)")


RE_IA, RE_MATE = compilar(TERMINOS_IA), compilar(TERMINOS_MATE)


def normal(t):
    t = re.sub(r"<[^>]+>", " ", html.unescape(html.unescape(t or "")))
    t = "".join(c for c in unicodedata.normalize("NFKD", t.lower()) if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", re.sub(r"[-‐‑‒–—_/]", " ", t)).strip()


def limpio(t):
    t = re.sub(r"<[^>]+>", " ", html.unescape(html.unescape(t or "")))
    t = re.sub(r"\s+", " ", t).strip()
    return re.sub(r"^(?:abstract|resumen|resumo)\s*[:.\-–—]?\s+(?=[A-ZÁÉÍÓÚ¿\"“])", "", t, flags=re.I)


# ── lectura de las fuentes crudas (reusa los lectores de 03) ──
spec = importlib.util.spec_from_file_location("unificar", ROOT / "scripts/03_unificar.py")
u = importlib.util.module_from_spec(spec)
_argv, sys.argv = sys.argv, ["03", str(ROOT)]
spec.loader.exec_module(u)
sys.argv = _argv

PRIORIDAD = ("scopus", "dimensions", "openalex", "arxiv")
RE_ACTAS = re.compile(r"conference|proceedings|congres|\banais d|\bactas d|lecture notes|communications in computer|"
                      r"symposium|simposio|advances in social science, education and humanities")
RE_LIBRO = re.compile(r"encyclopedia|handbook|ebooks?\b|book series")
RE_PREPRINT = re.compile(r"arxiv|ssrn|preprints|research square|psyarxiv|edarxiv|osf|techrxiv|authorea")


def cargar_crudos():
    crudo = {}
    for lector in (u.leer_scopus, u.leer_dimensions, u.leer_openalex, u.leer_arxiv):
        for base, id_, d in lector():
            crudo[f"{base}:{id_}"] = (base, d)
    return crudo


def ubicacion(w):
    """Resumen mínimo de un work de OpenAlex: tipo, tipo de fuente, fuente, raw_type."""
    locs = w.get("locations") or []
    p = w.get("primary_location") or {}
    for l in [p] + locs:                       # si alguna ubicación es revista, vale esa
        if ((l.get("source") or {}).get("type")) == "journal":
            p = l
            break
    s = p.get("source") or {}
    return {"tipo": w.get("type") or "", "src": s.get("type") or "",
            "fuente": s.get("display_name") or p.get("raw_source_name") or "",
            "raw": (p.get("raw_type") or "").lower(), "idioma": w.get("language") or ""}


def cargar_openalex():
    f = next((ROOT / "data/raw/openalex").glob("openalex_*.jsonl.gz"))
    with gzip.open(f, "rt", encoding="utf-8") as fh:
        return {w["id"]: ubicacion(w) for w in map(json.loads, fh)}


class OpenAlexPorDOI:
    """Consulta por DOI en bloques de 50, con caché en disco. Un fallo no detiene el script."""
    def __init__(self):
        self.ruta = CLEAN / "openalex_por_doi.json"
        self.cache = json.loads(self.ruta.read_text(encoding="utf-8")) if self.ruta.exists() else {}
        self.fallos = 0

    def pedir(self, dois):
        falta = sorted({d for d in dois if d and d not in self.cache and not re.search(r"[|,\s]", d)})
        for i in range(0, len(falta), 50):
            bloque = falta[i:i + 50]
            q = urllib.parse.urlencode({"filter": "doi:" + "|".join(bloque), "per-page": 100, "select":
                                        "id,doi,type,language,primary_location,locations,abstract_inverted_index"})
            datos = None
            for intento in range(4):
                try:
                    with urllib.request.urlopen(f"https://api.openalex.org/works?{q}", timeout=60, context=SSL) as r:
                        datos = json.load(r)
                    break
                except Exception as e:
                    self.error = repr(e)
                    time.sleep(2 ** intento)
            if datos is None:
                self.fallos += len(bloque)
                continue
            for d in bloque:
                self.cache[d] = None           # consultado y no encontrado, salvo que aparezca abajo
            for w in datos["results"]:
                inv = w.get("abstract_inverted_index") or {}
                pos = {i: p for p, idx in inv.items() for i in idx}
                self.cache[u.ndoi(w["doi"])] = dict(ubicacion(w), resumen=" ".join(pos[i] for i in sorted(pos)))
            time.sleep(0.2)
        self.ruta.write_text(json.dumps(self.cache, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")


def tipo_openalex(o):
    """(tipo, revisado_pares, motivo) según OpenAlex."""
    f = normal(o["fuente"])
    if o["tipo"] == "preprint":
        return "preprint", "no", ""
    if o["tipo"] in ("article", "review"):
        if RE_ACTAS.search(f):
            return None, "", "acta de congreso"
        if RE_LIBRO.search(f) or o["src"] in ("book series", "ebook platform"):
            return None, "", "libro o capítulo"
        if re.search(r"thesis|report|dissert|culminating", o["raw"]):
            return None, "", o["raw"]
        if RE_PREPRINT.search(f):
            return "preprint", "no", ""
        if o["src"] == "journal" or (not o["src"] and o["raw"] == "journal-article"):
            return "articulo", "si", ""
        return "articulo", "ne", ""            # declarado artículo, pero depositado en repositorio o sin fuente
    return None, "", o["tipo"] or "sin tipo"


def clasificar(fila, partes, oa, red):
    """F1. Devuelve (tipo, revisado_pares, motivo_exclusion). Prioridad: Scopus > OpenAlex > arXiv > DOI."""
    tsc = [d["doc_type"].strip().lower() for b, _, d in partes if b == "scopus"]
    if tsc:
        if any(t in ("article", "review", "short survey") for t in tsc):
            return "articulo", "si", ""
        return None, "", tsc[0] or "sin tipo"
    res = [tipo_openalex(oa[i]) for b, i, _ in partes if b == "openalex" and i in oa]
    consulta = red.cache.get(fila["doi"])
    if not res and consulta:
        res = [tipo_openalex(consulta)]
    for objetivo in (("articulo", "si"), ("articulo", "ne"), ("preprint", "no")):   # gana la versión publicada
        for r in res:
            if r[:2] == objetivo:
                return r
    # arXiv (o DOI de preprint) sin artículo publicado: queda como preprint, salvo versión en actas o libro
    hay_arxiv = any(b == "arxiv" for b, _, _ in partes)
    if res:
        return res[0]
    fu = normal(" ".join(d["source"] for b, _, d in partes if b == "dimensions"))
    if RE_ACTAS.search(fu):
        return None, "", "acta de congreso"
    if "978" in fila["doi"] or RE_LIBRO.search(fu):
        return None, "", "libro o capítulo"
    if hay_arxiv or u.es_preprint(fila["doi"]) or RE_PREPRINT.search(fu):
        return "preprint", "no", ""
    if fila["doi"] and fu:                     # respaldo: revista con DOI que OpenAlex no encontró
        return "articulo", "ne", ""
    return None, "", "sin tipo verificable"


IDIOMAS = {"english": "en", "spanish": "es", "portuguese": "pt"}


def idioma(fila, partes, red):
    for base in PRIORIDAD:
        for b, _, d in partes:
            if b == base and d["language"].strip():
                v = [IDIOMAS.get(x.strip().lower(), x.strip().lower()) for x in d["language"].split(";")]
                return next((x for x in v if x in ("en", "es", "pt")), v[0])
    c = red.cache.get(fila["doi"])
    return (c or {}).get("idioma") or detectar_idioma(fila["title"] + " " + fila["abstract"])


FUNCIONALES = {"en": "the of and in to for with on by from is are this that",
               "es": "el la los las de del y en con para por una que se",
               "pt": "o a os as do da dos das e em no na com para por uma que"}


def detectar_idioma(t):
    """Respaldo si ninguna base informa el idioma: el de más palabras funcionales (mínimo 10 % del texto)."""
    pal = re.findall(r"[^\W\d_]+", t.lower())
    if not pal:
        return ""
    n = {k: sum(x in set(v.split()) for x in pal) / len(pal) for k, v in FUNCIONALES.items()}
    mejor = max(n, key=n.get)
    return mejor if n[mejor] >= 0.10 else ""


# ── países: todo a código ISO-2 ──
ALIAS = {"united states": "US", "usa": "US", "united kingdom": "GB", "uk": "GB", "russian federation": "RU",
         "russia": "RU", "south korea": "KR", "north korea": "KP", "hong kong": "HK", "macao": "MO", "macau": "MO",
         "singapore": "SG", "viet nam": "VN", "vietnam": "VN", "czech republic": "CZ", "czechia": "CZ",
         "turkey": "TR", "turkiye": "TR", "iran": "IR", "bahrain": "BH", "malta": "MT", "mauritius": "MU",
         "taiwan": "TW", "palestine": "PS", "brunei darussalam": "BN", "brunei": "BN", "norway": "NO", "france": "FR",
         "north macedonia": "MK", "bosnia and herzegovina": "BA", "dominican republic": "DO", "laos": "LA",
         "lao people's democratic republic": "LA", "syrian arab republic": "SY", "syria": "SY", "tanzania": "TZ",
         "democratic republic congo": "CD", "congo": "CG", "cote d'ivoire": "CI", "eswatini": "SZ", "kosovo": "XK",
         "equatorial guinea": "GQ", "south sudan": "SS", "cape verde": "CV", "maldives": "MV", "barbados": "BB",
         "andorra": "AD", "liechtenstein": "LI", "monaco": "MC", "grenada": "GD", "saint kitts and nevis": "KN",
         "samoa": "WS", "tonga": "TO", "guam": "GU", "seychelles": "SC", "moldova": "MD", "bolivia": "BO",
         "venezuela": "VE", "curacao": "CW", "reunion": "RE", "state of palestine": "PS", "guadeloupe": "GP",
         "macedonia": "MK", "micronesia": "FM", "american samoa": "AS", "faroe islands": "FO"}


def mapa_paises():
    g = json.loads((ROOT / "data/raw/geo/ne_110m_admin_0_countries.geojson").read_text(encoding="utf-8"))
    m = {}
    for f in g["features"]:
        p = {k.upper(): v for k, v in f["properties"].items()}
        iso = p.get("ISO_A2_EH") or p.get("ISO_A2")
        if not iso or not re.fullmatch(r"[A-Z]{2}", iso):
            continue
        for k in ("NAME", "NAME_LONG", "ADMIN", "FORMAL_EN", "NAME_EN"):
            if p.get(k):
                m[normal(p[k])] = iso
    m.update({normal(k): v for k, v in ALIAS.items()})
    return m


def paises(partes, mapa, sin_mapa):
    for base in PRIORIDAD:
        cod = set()
        for b, _, d in partes:
            if b != base:
                continue
            for x in d["countries"].split(";"):
                x = x.strip().strip(".")
                if re.fullmatch(r"[A-Z]{2}", x):
                    cod.add(x)
                elif x and normal(x) in mapa:
                    cod.add(mapa[normal(x)])
                elif x:
                    sin_mapa[x] += 1
        if cod:
            return ";".join(sorted(cod))
    return "ne"


def escribir(ruta, cols, filas):
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(filas)


def main():
    corpus = list(csv.DictReader(open(CLEAN / "corpus_unificado.csv", encoding="utf-8")))
    crudo, oa, red, mapa = cargar_crudos(), cargar_openalex(), OpenAlexPorDOI(), mapa_paises()
    n_bruto = len(crudo)
    for r in corpus:
        r["partes"] = []
        for k in r["ids_origen"].split(" | "):
            b, i = k.split(":", 1)
            r["partes"].append((b, i, crudo[k][1]))
    # registros sin tipo en ninguna base (solo Dimensions, o Dimensions+arXiv): se consulta su DOI
    red.pedir([r["doi"] for r in corpus if not {"scopus", "openalex"} & {b for b, _, _ in r["partes"]}])

    fuera = []

    def sale(r, filtro, motivo):
        fuera.append({"rid": r["rid"], "filtro": filtro, "motivo": motivo, "titulo": limpio(r["title"])})

    f1 = []
    for r in corpus:
        r["tipo"], r["revisado_pares"], motivo = clasificar(r, r["partes"], oa, red)
        f1.append(r) if r["tipo"] else sale(r, "F1", motivo)
    f2 = []
    for r in f1:
        r["idioma"], r["anio"] = idioma(r, r["partes"], red), u.anio(r["year"])
        if r["idioma"] not in ("en", "es", "pt"):
            sale(r, "F2", "idioma " + (r["idioma"] or "desconocido"))
        elif not r["anio"] or r["anio"] < ANIO_MIN:
            sale(r, "F2", f"año {r['anio']}")
        else:
            f2.append(r)
    f3 = []
    for r in f2:
        t = normal(r["title"])
        ia, ma = bool(RE_IA.search(t)), bool(RE_MATE.search(t))
        if ia and ma:
            f3.append(r)
        else:
            sale(r, "F3", "sin término de IA ni matemático" if not (ia or ma) else
                 "sin término de IA" if not ia else "sin término matemático")
    # E8: sin resumen, tras intentar recuperarlo por DOI (se prueban todos los DOI fusionados)
    sin = [r for r in f3 if not limpio(r["abstract"])]
    dois = {r["rid"]: [d for d in dict.fromkeys([r["doi"]] + r["dois_fusionados"].split("; ")) if d] for r in sin}
    red.pedir([d for v in dois.values() for d in v])
    recuperados = 0
    leer = []
    for r in f3:
        r["resumen"] = limpio(r["abstract"])
        if not r["resumen"]:
            r["resumen"] = next((limpio(red.cache[d]["resumen"]) for d in dois[r["rid"]]
                                 if red.cache.get(d) and red.cache[d].get("resumen")), "")
            recuperados += bool(r["resumen"])
        leer.append(r) if r["resumen"] else sale(r, "E8", "sin resumen")

    sin_mapa = collections.Counter()
    for r in leer:
        r["pais"] = paises(r["partes"], mapa, sin_mapa)
        r["periodo"] = "pre" if r["anio"] <= 2022 else "post"
        r["fuente"] = next((limpio(d["source"]) for base in PRIORIDAD for b, _, d in r["partes"]
                            if b == base and d["source"].strip()), "") or "ne"
        r["titulo"], r["palabras_clave"] = limpio(r["title"]), limpio(r["keywords"])
        r["resumen"] = r["resumen"][:MAX_RESUMEN].rstrip()

    escribir(CLEAN / "para_lectura.csv", ["rid", "titulo", "resumen", "palabras_clave"],
             [{k: r[k] for k in ("rid", "titulo", "resumen", "palabras_clave")} for r in leer])
    cols = ["rid", "anio", "periodo", "tipo", "revisado_pares", "idioma", "pais", "fuente"]
    escribir(CLEAN / "metadatos.csv", cols, [{k: r[k] for k in cols} for r in leer])
    escribir(CLEAN / "excluidos_script.csv", ["rid", "filtro", "motivo", "titulo"], fuera)

    LOTES.mkdir(parents=True, exist_ok=True)
    for v in LOTES.glob("lote_*.txt"):
        v.unlink()
    for i in range(0, len(leer), TAM_LOTE):
        with open(LOTES / f"lote_{i // TAM_LOTE + 1:02d}.txt", "w", encoding="utf-8") as f:
            for r in leer[i:i + TAM_LOTE]:
                f.write(" | ".join([r["rid"]] + [r[k].replace("|", "/") for k in
                                                 ("titulo", "resumen", "palabras_clave")]) + "\n")

    etapas = [("busqueda", n_bruto), ("sin_duplicados", len(corpus)), ("F1_tipo", len(f1)),
              ("F2_idioma_anio", len(f2)), ("F3_titulo", len(f3)), ("con_resumen", len(leer))]
    filas = [{"etapa": e, "n": n, "excluidos": (etapas[i - 1][1] - n) if i else 0} for i, (e, n) in enumerate(etapas)]
    escribir(CLEAN / "embudo.csv", ["etapa", "n", "excluidos"], filas)
    for x in filas:
        print(f"{x['etapa']:<16}{x['n']:>7}   (-{x['excluidos']})")
    print(f"E8 = {len(f3) - len(leer)}   (sin resumen al llegar: {len(sin)}; recuperados por DOI: {recuperados})")
    if red.fallos:
        print(f"AVISO: {red.fallos} DOI sin consultar por error de red: {red.error}")
    if sin_mapa:
        print("AVISO: países sin código:", dict(sin_mapa.most_common(15)), file=sys.stderr)


if __name__ == "__main__":
    main()
