"""P6.3 (plan v3). Producción por año y periodo, en dos niveles: corpus (registros leídos, data/clean/metadatos.csv + estado final)
y núcleo (incluidos tras la lectura, data/clean/incluidos_final.csv). Preprints aparte.
Preprint = revisado_pares 'no'; artículo = 'si'; 'ne' = sin fuente verificable (101 registros del corpus según 04_filtros).
Escribe outputs/fig_produccion.pdf (dos paneles: corpus y núcleo), outputs/tablas/produccion_anio.{tex,csv} y produccion_periodo.{tex,csv}."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
from comun_p6 import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
estilo()
NIV = [("corpus", "Corpus", corpus()), ("nucleo", "Núcleo", nucleo())]
TIPO = [("si", "Artículo en revista", COL["azul"]), ("no", "Preprint", COL["naranja"]), ("ne", "Sin fuente verificada", COL["gris"])]
anios = sorted({int(r["anio"]) for _, _, D in NIV for r in D})
cnt = {}
for k, _, D in NIV:
    for a in anios:
        for t, _, _ in TIPO: cnt[(k, a, t)] = 0
    for r in D: cnt[(k, int(r["anio"]), r["revisado_pares"])] += 1
tot_anio = lambda k, a: sum(cnt[(k, a, t)] for t, _, _ in TIPO)
fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.0), sharex=True)
for ax, (k, nombre, D) in zip(axs, NIV):
    base = [0] * len(anios)
    for t, et, c in TIPO:
        h = [cnt[(k, a, t)] for a in anios]
        ax.bar([str(a) for a in anios], h, bottom=base, color=c, label=et, width=0.7, edgecolor="white", linewidth=0.4)
        base = [x + y for x, y in zip(base, h)]
    for i, tt in enumerate(base):
        ax.text(i, tt + max(base) * 0.01, str(tt), ha="center", va="bottom", fontsize=7)
    ax.set_title(f"{nombre} (n = {len(D):,})".replace(",", " "), loc="left")
    ax.set_xlabel("Año de publicación"); ax.set_ylim(0, max(base) * 1.18)
    ax.axvline(2.5, color="black", lw=0.5, ls=":")
    ax.text(2.42, max(base) * 1.15, "2020–22", ha="right", va="top", fontsize=7)
    ax.text(2.58, max(base) * 1.15, "2023 en adelante", ha="left", va="top", fontsize=7)
    ax.tick_params(axis="x", labelsize=7)
axs[0].set_ylabel("Registros")
axs[0].legend(frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.85), fontsize=7)
fig.tight_layout(); fig.savefig(FIG / "fig_produccion.pdf"); plt.close(fig)
cab = ["Año"] + [f"{nombre}: {c}" for _, nombre, _ in NIV for c in ("artículo", "preprint", "sin fuente", "total")]
filas = [[a] + [x for k, _, _ in NIV for x in [cnt[(k, a, t)] for t, _, _ in TIPO] + [tot_anio(k, a)]] for a in anios]
tot = ["Total"] + [sum(f[i] for f in filas) for i in range(1, len(cab))]
escribir_csv(TAB / "produccion_anio.csv", cab, filas + [tot])
cabt = ["", r"\multicolumn{4}{c}{Corpus}", r"\multicolumn{4}{c}{Núcleo}"]
l = [r"\begin{tabular}{lrrrrrrrr}", r"\toprule", " & ".join(cabt) + r" \\", r"\cmidrule(lr){2-5}\cmidrule(lr){6-9}",
     "Año & Artículo & Preprint & Sin fuente & Total & Artículo & Preprint & Sin fuente & Total \\\\", r"\midrule"]
l += [" & ".join([str(f[0])] + [miles(x) for x in f[1:]]) + r" \\" for f in filas]
l += [r"\midrule", " & ".join(["Total"] + [miles(x) for x in tot[1:]]) + r" \\", r"\bottomrule", r"\end{tabular}"]
(TAB / "produccion_anio.tex").write_text("\n".join(l) + "\n", encoding="utf-8")
PER = [("pre", "2020–22"), ("post", "2023 en adelante")]
fp = []
for p, et in PER:
    f = [et]
    for k, _, D in NIV:
        c = collections.Counter(r["revisado_pares"] for r in D if r["periodo"] == p)
        f += [c[t] for t, _, _ in TIPO] + [sum(c.values())]
    fp.append(f)
tp = ["Total"] + [sum(f[i] for f in fp) for i in range(1, 9)]
escribir_csv(TAB / "produccion_periodo.csv", ["periodo"] + cab[1:], fp + [tp])
l = [r"\begin{tabular}{lrrrrrrrr}", r"\toprule", " & ".join(["Periodo", r"\multicolumn{4}{c}{Corpus}", r"\multicolumn{4}{c}{Núcleo}"]) + r" \\", r"\cmidrule(lr){2-5}\cmidrule(lr){6-9}",
     " & Artículo & Preprint & Sin fuente & Total & Artículo & Preprint & Sin fuente & Total \\\\", r"\midrule"]
l += [" & ".join([f[0]] + [miles(x) for x in f[1:]]) + r" \\" for f in fp]
l += [r"\midrule", " & ".join(["Total"] + [miles(x) for x in tp[1:]]) + r" \\", r"\bottomrule", r"\end{tabular}"]
(TAB / "produccion_periodo.tex").write_text("\n".join(l) + "\n", encoding="utf-8")
for k, nombre, D in NIV:
    print(nombre, len(D), "| por año:", {a: tot_anio(k, a) for a in anios}, "| preprints:", sum(cnt[(k, a, 'no')] for a in anios),
          "| por periodo:", dict(collections.Counter(r["periodo"] for r in D)))
