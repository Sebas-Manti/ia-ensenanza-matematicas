"""Unifica las exportaciones crudas en un corpus sin duplicados.

Lee  : data/raw/{scopus,dimensions,openalex,arxiv}/  (NUNCA se modifican)
Escribe: data/clean/corpus_unificado.csv, data/clean/reporte_unificacion.txt

Regla de duplicados (decisión metodológica, ver reporte):
  1) mismo DOI (normalizado: minúsculas, sin prefijo https://doi.org/)  → mismo trabajo
  2) sin DOI coincidente: mismo título normalizado (solo [a-z0-9], primeros 150 caracteres, ≥30 caracteres)
     y |año_1 − año_2| ≤ 2. Cubre preprint vs publicado, copia en repositorio/figshare, resumen de congreso
     vs artículo. Se conserva el DOI de la versión publicada; todos los DOI fusionados quedan en `dois_fusionados`. (preprint vs versión publicada, online-first vs volumen) → mismo trabajo
Al fusionar, de cada campo se conserva el valor no vacío más largo (p. ej. el resumen más completo);
la columna `bases` registra en qué fuentes apareció el trabajo.
Uso: python3 03_unificar.py <raiz_proyecto>
"""
# REQUIERE EXPORTACIONES PROPIAS DE SCOPUS/DIMENSIONS (data/raw/scopus, data/raw/dimensions), que no se publican por licencia. Usa las rutas del proyecto de trabajo; no lo corre reproducir.sh.
import csv, glob, re, sys, pathlib, collections

csv.field_size_limit(10**9)
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
CAMPOS = ["doi", "title", "year", "abstract", "source", "authors", "countries", "language",
          "doc_type", "cited_by", "keywords", "references"]


def ndoi(d):
    d = (d or "").strip().lower()
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d)


def ntit(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())[:150]


PREPRINT_DOI = ("10.48550/arxiv", "10.35542/osf", "10.31234/osf", "10.31219/osf", "10.20944/preprints",
                "10.2139/ssrn", "10.21203/rs.", "10.22541/au.", "10.1101/", "10.31235/osf", "10.35542/")


def es_preprint(d):
    return d.startswith(PREPRINT_DOI)


def anio(y):
    try:
        return int(str(y)[:4])
    except ValueError:
        return None


def leer_scopus():
    for f in sorted(glob.glob(str(ROOT / "data/raw/scopus/*.csv"))):
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            ab = r.get("Abstract", "")
            if ab.startswith("[No abstract"):
                ab = ""
            # país = último segmento de cada afiliación
            paises = sorted({a.strip().split(",")[-1].strip() for a in r.get("Affiliations", "").split(";") if a.strip()})
            yield "scopus", r.get("EID", ""), {
                "doi": r.get("DOI", ""), "title": r.get("Title", ""), "year": r.get("Year", ""), "abstract": ab,
                "source": r.get("Source title", ""), "authors": r.get("Author full names", "") or r.get("Authors", ""),
                "countries": "; ".join(paises), "language": r.get("Language of Original Document", ""),
                "doc_type": r.get("Document Type", ""), "cited_by": r.get("Cited by", ""),
                "keywords": "; ".join(x for x in [r.get("Author Keywords", ""), r.get("Index Keywords", "")] if x),
                "references": ""}


def leer_dimensions():
    for f in sorted(glob.glob(str(ROOT / "data/raw/dimensions/*.csv"))):
        L = open(f, encoding="utf-8-sig").read().splitlines()
        i = next(k for k, l in enumerate(L) if l.startswith("Publication ID"))
        for r in csv.DictReader(L[i:]):
            yield "dimensions", r["Publication ID"], {
                "doi": r.get("DOI", ""), "title": r.get("Title", ""), "year": r.get("PubYear", ""),
                "abstract": r.get("Abstract", ""), "source": r.get("Source title/Anthology title", ""),
                "authors": r.get("Authors", ""),
                "countries": r.get("Authors Affiliations - Country of Research organization", ""),
                "language": "", "doc_type": "", "cited_by": r.get("Times cited", ""), "keywords": "",
                "references": r.get("Cited references", "")}


def leer_openalex():
    for f in sorted(glob.glob(str(ROOT / "data/raw/openalex/*_plano.csv"))):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            yield "openalex", r["openalex_id"], {
                "doi": r["doi"], "title": r["title"], "year": r["year"], "abstract": r["abstract"],
                "source": r["source"], "authors": r["authors"], "countries": r["institutions_countries"],
                "language": r["language"], "doc_type": r["type"], "cited_by": r["cited_by"],
                "keywords": r["concepts_topics"], "references": ""}


def leer_arxiv():
    for f in sorted(glob.glob(str(ROOT / "data/raw/arxiv/arxiv_*.csv"))):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            yield "arxiv", r["arxiv_id"], {
                "doi": r["doi"], "title": r["title"], "year": r["year"], "abstract": r["abstract"],
                "source": "arXiv", "authors": r["authors"], "countries": "", "language": "en",
                "doc_type": "preprint", "cited_by": "", "keywords": r["categories"], "references": ""}


def main():
    registros = []
    conteo_bruto = collections.Counter()
    for lector in (leer_scopus, leer_dimensions, leer_openalex, leer_arxiv):
        for base, id_, d in lector():
            d["doi"] = ndoi(d["doi"])
            registros.append((base, id_, d))
            conteo_bruto[base] += 1

    grupos = []            # cada grupo: dict con campos fusionados + bases + ids
    por_doi, por_tit = {}, collections.defaultdict(list)
    fus_doi = fus_tit = 0
    for base, id_, d in registros:
        g = None
        if d["doi"] and d["doi"] in por_doi:
            g = por_doi[d["doi"]]; fus_doi += 1
        else:
            t, y = ntit(d["title"]), anio(d["year"])
            if len(t) >= 30:  # títulos genéricos cortos ("Editorial", "Preface") no se fusionan por título
                for cand in por_tit[t]:
                    yc = anio(cand["year"])
                    if y is None or yc is None or abs(y - yc) <= 2:
                        g = cand; fus_tit += 1; break
        if g is None:
            g = {k: "" for k in CAMPOS}; g["bases"] = set(); g["ids"] = []; g["dois"] = set()
            grupos.append(g)
            if len(ntit(d["title"])) >= 30:
                por_tit[ntit(d["title"])].append(g)
        if d["doi"] and g["doi"] and es_preprint(g["doi"]) and not es_preprint(d["doi"]):
            g["doi"] = d["doi"]   # se conserva el DOI de la versión publicada
        for k in CAMPOS:
            if k == "doi" and g["doi"]:
                continue
            v = (d.get(k) or "").strip() if isinstance(d.get(k), str) else str(d.get(k) or "")
            if len(v) > len(str(g[k])):
                g[k] = v
        g["bases"].add(base); g["ids"].append(f"{base}:{id_}")
        if d["doi"]:
            g["dois"].add(d["doi"])
        if d["doi"]:
            por_doi[d["doi"]] = g   # todas las variantes de DOI del grupo apuntan al grupo

    out = ROOT / "data/clean"; out.mkdir(parents=True, exist_ok=True)
    cols = ["rid"] + CAMPOS + ["bases", "n_bases", "dois_fusionados", "ids_origen"]
    with open(out / "corpus_unificado.csv", "w", newline="", encoding="utf-8") as fc:
        w = csv.DictWriter(fc, fieldnames=cols); w.writeheader()
        for i, g in enumerate(grupos, 1):
            fila = {k: g[k] for k in CAMPOS}
            fila.update(rid=f"R{i:05d}", bases=";".join(sorted(g["bases"])), n_bases=len(g["bases"]),
                        ids_origen=" | ".join(g["ids"]), dois_fusionados="; ".join(sorted(g["dois"])))
            w.writerow(fila)

    combos = collections.Counter(";".join(sorted(g["bases"])) for g in grupos)
    solo = collections.Counter(next(iter(g["bases"])) for g in grupos if len(g["bases"]) == 1)
    rep = [f"Registros brutos: {sum(conteo_bruto.values())}  {dict(conteo_bruto)}",
           f"Fusiones por DOI: {fus_doi}   fusiones por título+año: {fus_tit}",
           f"Trabajos únicos: {len(grupos)}",
           f"Sin resumen: {sum(1 for g in grupos if not g['abstract'])}",
           f"Sin DOI: {sum(1 for g in grupos if not g['doi'])}",
           "Aporte único por base (solo aparece ahí): " + str(dict(solo)),
           "Combinaciones de bases:"] + [f"  {c}: {n}" for c, n in combos.most_common()]
    (out / "reporte_unificacion.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
