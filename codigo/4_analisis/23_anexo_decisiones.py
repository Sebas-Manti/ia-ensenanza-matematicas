"""P7. Convierte la tabla de protocolo/DECISIONES.md en outputs/tablas/anexo_decisiones.tex (longtable del Anexo F). Sin cambios de redacción."""
# Versión del repositorio público: rutas relativas a la raíz (comun_p6.py); lee solo de datos/ y escribe solo en resultados/.
import re
from comun_p6 import *
def celda(t):
    t = t.strip()
    trozos = re.split(r"(`[^`]*`)", t); out = []
    for x in trozos:
        cod = x.startswith("`"); x = x.strip("`") if cod else x
        x = re.sub(r"\*\*(.+?)\*\*", r"\1", x)
        x = "".join({"&": r"\&", "%": r"\%", "#": r"\#", "$": r"\$", "_": r"\_\allowbreak{}", "/": r"/\allowbreak{}", "κ": r"$\kappa$", "→": r"$\rightarrow$", "×": r"$\times$", "§": r"\S{}"}.get(c, c) for c in x)
        x = re.sub(r'"([^"]*)"', r"«\1»", x)
        out.append(r"\texttt{" + x + "}" if cod else x)
    return "".join(out)
filas = []
for l in (R / "docs/3_decisiones.md").read_text(encoding="utf-8").splitlines():
    if not re.match(r"\| \d{4}-", l): continue
    c = [x.strip() for x in l.strip().strip("|").split(" | ")]
    assert len(c) == 4, (len(c), l[:120])
    filas.append(c)
cab = r"Fecha & Decisión & Motivo & Pendiente \\"
L = [r"\begin{longtable}{@{}L{1.7cm}L{7.1cm}L{4.0cm}L{1.9cm}@{}}", r"\toprule", cab, r"\midrule", r"\endhead", r"\bottomrule", r"\endlastfoot"]
L += [" & ".join(celda(x) for x in f) + r" \\ \addlinespace" for f in filas] + [r"\end{longtable}"]
(TAB / "anexo_decisiones.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
print("decisiones en DECISIONES.md:", len(filas), "| filas escritas:", len(filas))
