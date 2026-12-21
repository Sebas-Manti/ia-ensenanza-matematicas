"""Descarga de arXiv (API pública) — preprints sobre IA y enseñanza de las matemáticas, 2020+.
Uso: python3 02_descarga_arxiv.py <carpeta_salida>
"""
# REQUIERE EXPORTACIONES PROPIAS DE SCOPUS/DIMENSIONS para rehacer la búsqueda completa (01–04). Este paso descarga arXiv en vivo; la descarga del 9-dic-2026 no se publica (resúmenes que no son de OpenAlex).
import csv, sys, time, urllib.parse, urllib.request, datetime, pathlib
import xml.etree.ElementTree as ET

MATE = ['"mathematics education"', '"math education"', '"mathematics teaching"', '"teaching mathematics"',
        '"mathematics learning"', '"math learning"', '"learning mathematics"', '"math tutoring"',
        '"mathematics tutoring"', '"math students"', '"mathematics students"', '"math teachers"',
        '"mathematics teachers"', '"math classroom"', '"mathematics classroom"', '"math word problems"',
        '"statistics education"', '"calculus course"', '"math homework"', '"middle school math"', '"K-12 math"']
IA = ['"artificial intelligence"', '"machine learning"', '"deep learning"', '"intelligent tutoring"',
      '"adaptive learning"', '"learning analytics"', '"knowledge tracing"', 'ChatGPT', '"large language model"',
      '"large language models"', 'LLM', 'LLMs', '"generative AI"', 'GPT-4', 'chatbot', '"conversational agent"',
      '"automated feedback"', '"automated assessment"', '"automatic grading"', '"AI tutor"']
NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def bloque(terms):
    return "(" + " OR ".join(f"abs:{t}" for t in terms) + ")"


def main(out):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    fecha = datetime.date.today().isoformat()
    q = f"{bloque(MATE)} AND {bloque(IA)}"
    filas, start, total = [], 0, None
    while total is None or start < total:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": q, "start": start, "max_results": 200, "sortBy": "submittedDate", "sortOrder": "descending"})
        xml = urllib.request.urlopen(url, timeout=90).read()
        root = ET.fromstring(xml)
        total = int(root.find("{http://a9.com/-/spec/opensearch/1.1/}totalResults").text)
        entradas = root.findall("a:entry", NS)
        if not entradas:
            break
        for e in entradas:
            anio = int(e.find("a:published", NS).text[:4])
            doi = e.find("arxiv:doi", NS)
            filas.append({
                "arxiv_id": e.find("a:id", NS).text.rsplit("/abs/", 1)[-1],
                "doi": doi.text if doi is not None else "",
                "title": " ".join(e.find("a:title", NS).text.split()),
                "year": anio,
                "authors": "; ".join(a.find("a:name", NS).text for a in e.findall("a:author", NS)),
                "categories": " ".join(c.get("term") for c in e.findall("a:category", NS)),
                "abstract": " ".join(e.find("a:summary", NS).text.split()),
            })
        start += len(entradas)
        print(f"{start}/{total}", file=sys.stderr)
        time.sleep(3)  # política de uso de arXiv
    filas = [f for f in filas if f["year"] >= 2020]
    with open(out / f"arxiv_{fecha}.csv", "w", newline="", encoding="utf-8") as fc:
        w = csv.DictWriter(fc, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    (out / f"arxiv_{fecha}_query.txt").write_text(f"search_query={q}\ntotal_api={total}\n2020+={len(filas)}\n", encoding="utf-8")
    print(f"OK {len(filas)} (2020+) de {total}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/raw/arxiv")
