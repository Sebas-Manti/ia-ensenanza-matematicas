"""Descarga de OpenAlex (API pública) — revisión IA en enseñanza de las matemáticas.

Reproducible: misma query, mismo filtro de años. Guarda la respuesta cruda (JSONL, un work por línea)
en data/raw/openalex/ y una tabla plana en data/raw/openalex/*_plano.csv.
Uso: python3 01_descarga_openalex.py <carpeta_salida>
"""
# REQUIERE EXPORTACIONES PROPIAS DE SCOPUS/DIMENSIONS para rehacer la búsqueda completa (01–04). Este paso descarga OpenAlex en vivo: una corrida nueva no devuelve exactamente la descarga del 9-dic-2026, que está en datos/openalex/.
import csv, json, sys, time, urllib.parse, urllib.request, datetime, pathlib

MATE = [
    # inglés
    '"mathematics education"', '"math education"', '"mathematical education"', '"mathematics teaching"',
    '"teaching mathematics"', '"teaching math"', '"mathematics learning"', '"math learning"',
    '"learning mathematics"', '"learning math"', '"mathematics instruction"', '"mathematics classroom"',
    '"mathematics teacher"', '"math teacher"', '"mathematics student"', '"math student"',
    '"mathematics curriculum"', '"mathematical problem solving"', '"math word problem"', '"mathematics tutoring"',
    '"statistics education"', '"teaching statistics"', '"statistical literacy"',
    '"algebra student"', '"geometry student"', '"calculus student"', '"calculus course"',
    # español
    '"educación matemática"', '"enseñanza de las matemáticas"', '"enseñanza de la matemática"',
    '"aprendizaje de las matemáticas"', '"aprendizaje de la matemática"', '"didáctica de la matemática"',
    '"docentes de matemáticas"', '"profesores de matemáticas"',
    # portugués
    '"educação matemática"', '"ensino de matemática"', '"aprendizagem matemática"', '"professores de matemática"',
]
IA = [
    '"artificial intelligence"', '"machine learning"', '"deep learning"', '"neural network"',
    '"intelligent tutoring"', '"adaptive learning"', '"personalized learning"', '"learning analytics"',
    '"educational data mining"', '"knowledge tracing"', 'chatgpt', '"large language model"', 'llm',
    '"generative ai"', '"generative artificial intelligence"', '"gpt-4"', 'chatbot', '"conversational agent"',
    '"natural language processing"', '"automated assessment"', '"automatic grading"', '"automated feedback"',
    '"recommender system"', '"ai tutor"',
    '"inteligencia artificial"', '"inteligência artificial"', '"aprendizaje automático"', '"aprendizado de máquina"',
]
ANIOS = "2020-2027"


def query():
    return f"({' OR '.join(MATE)}) AND ({' OR '.join(IA)})"


def reconstruir_resumen(inv):
    if not inv:
        return ""
    pos = {}
    for palabra, idx in inv.items():
        for i in idx:
            pos[i] = palabra
    return " ".join(pos[i] for i in sorted(pos))


def main(out):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    fecha = datetime.date.today().isoformat()
    q = query()
    filtro = f"title_and_abstract.search:{q},publication_year:{ANIOS}"
    pagina, n, total = 1, 0, None
    crudo = out / f"openalex_{fecha}.jsonl"
    plano = out / f"openalex_{fecha}_plano.csv"
    campos = ["openalex_id", "doi", "title", "year", "type", "language", "source", "authors",
              "institutions_countries", "cited_by", "abstract", "concepts_topics"]
    with open(crudo, "w", encoding="utf-8") as fj, open(plano, "w", newline="", encoding="utf-8") as fc:
        w = csv.DictWriter(fc, fieldnames=campos); w.writeheader()
        while True:
            url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
                {"filter": filtro, "per-page": 200, "page": pagina, "sort": "publication_date:desc"})  # sin API key: page= hasta 10 000
            for intento in range(5):
                try:
                    with urllib.request.urlopen(url, timeout=60) as r:
                        d = json.load(r); break
                except Exception as e:
                    print("reintento", intento, e, file=sys.stderr); time.sleep(5 * (intento + 1))
            else:
                raise SystemExit("OpenAlex no respondió tras 5 intentos")
            total = d["meta"]["count"]
            for wk in d["results"]:
                fj.write(json.dumps(wk, ensure_ascii=False) + "\n")
                src = ((wk.get("primary_location") or {}).get("source") or {})
                paises = sorted({c for a in wk.get("authorships", []) for c in (a.get("countries") or [])})
                w.writerow({
                    "openalex_id": wk["id"], "doi": (wk.get("doi") or "").replace("https://doi.org/", ""),
                    "title": wk.get("title") or "", "year": wk.get("publication_year"), "type": wk.get("type"),
                    "language": wk.get("language"), "source": src.get("display_name") or "",
                    "authors": "; ".join(a["author"]["display_name"] for a in wk.get("authorships", [])),
                    "institutions_countries": ";".join(paises), "cited_by": wk.get("cited_by_count"),
                    "abstract": reconstruir_resumen(wk.get("abstract_inverted_index")),
                    "concepts_topics": "; ".join(t["display_name"] for t in (wk.get("topics") or [])),
                })
                n += 1
            if not d["results"] or n >= total:
                break
            pagina += 1
            print(f"{n}/{total}", file=sys.stderr)
            time.sleep(0.2)
    (out / f"openalex_{fecha}_query.txt").write_text(f"filter={filtro}\nresultados={total}\ndescargados={n}\n", encoding="utf-8")
    print(f"OK {n} de {total} → {crudo.name}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/raw/openalex")
