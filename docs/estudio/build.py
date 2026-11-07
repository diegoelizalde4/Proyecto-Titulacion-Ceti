"""Genera los PDF de los documentos de estudio de CardioDetect.

Convierte cada Markdown a HTML (con los diagramas Mermaid dibujados en el
navegador) y lo imprime a PDF con el Chromium de Playwright que ya instala la
web para sus pruebas.

    ai\\.venv\\Scripts\\python.exe docs\\estudio\\build.py              (todos)
    ai\\.venv\\Scripts\\python.exe docs\\estudio\\build.py 04-Seguridad (sólo uno)
    ai\\.venv\\Scripts\\python.exe docs\\estudio\\build.py --gemini     (todos y la carpeta de Gemini)

Necesita: el paquete `markdown` (está en ai/.venv), Node y
`web/frontend/node_modules` instalado (`npm ci` en web/frontend). Mermaid se
descarga del CDN al imprimir, así que hace falta conexión.
"""
from __future__ import annotations

import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = HERE / "pdf"

# (Markdown de origen, nombre del PDF, título corto para el pie de página)
DOCS = [
    (HERE / "README.md", "00-Indice", "Índice"),
    (REPO / "docs" / "ia" / "CardioDetect_Modulo_IA.md", "01-Modulo-de-IA", "Módulo de IA"),
    (HERE / "02-arquitectura.md", "02-Arquitectura", "Arquitectura"),
    (HERE / "03-despliegue-y-nube.md", "03-Despliegue-y-nube", "Despliegue y nube"),
    (HERE / "04-seguridad.md", "04-Seguridad", "Seguridad"),
    (HERE / "05-frontend-y-backend.md", "05-Frontend-y-backend", "Frontend y backend"),
    (HERE / "06-datos.md", "06-Datos", "Datos"),
    (HERE / "07-vision-artificial.md", "07-Vision-artificial", "Visión artificial"),
    (HERE / "08-base-de-datos.md", "08-Base-de-datos", "Base de datos"),
    (HERE / "indice-gemini.md", "Indice-Gemini", "Índice de la documentación"),
]

# Documentación en tres niveles (6 de noviembre): el nivel 2 son los documentos de arriba y los
# formales; los niveles 1 (básico) y 3 (posgrado) viven en docs/niveles, y el material de la
# presentación en docs/presentacion. Cada entrada lleva su carpeta de salida como cuarto elemento.
NIVELES = REPO / "docs" / "niveles"
PRESENTACION = REPO / "docs" / "presentacion"
TEMAS = [
    ("01", "project-charter", "Project Charter"), ("02", "documento-tecnico", "Documento técnico"),
    ("03", "enmaquetado", "Enmaquetado"), ("04", "documento-de-pruebas", "Documento de pruebas"),
    ("05", "necesidades", "Necesidades"), ("06", "matriz-diagnostica", "Matriz diagnóstica"),
    ("07", "reporte-de-titulacion", "Reporte de titulación"), ("10", "modulo-de-ia", "Módulo de IA"),
    ("11", "arquitectura", "Arquitectura"), ("12", "despliegue-y-nube", "Despliegue y nube"),
    ("13", "seguridad", "Seguridad"), ("14", "backend-web-y-app", "Backend, web y app"),
    ("15", "datos", "Datos"), ("16", "vision-artificial", "Visión artificial"),
    ("17", "base-de-datos", "Base de datos"),
]
DOCS.append((NIVELES / "README.md", "00-Niveles", "Documentación en tres niveles", NIVELES / "pdf"))
for _num, _slug, _titulo in TEMAS:
    DOCS.append((NIVELES / "basico" / f"{_num}-{_slug}.md", f"Basico-{_num}-{_slug}",
                 f"{_titulo} · nivel básico", NIVELES / "pdf"))
    DOCS.append((NIVELES / "posgrado" / f"{_num}-{_slug}.md", f"Posgrado-{_num}-{_slug}",
                 f"{_titulo} · nivel posgrado", NIVELES / "pdf"))
for _src, _name, _short in [("01-discursos-lona.md", "01-Discursos-lona", "Discursos de la lona"),
                            ("02-exposicion-formal.md", "02-Exposicion-formal", "Exposición formal"),
                            ("03-preguntas-y-respuestas.md", "03-Preguntas-y-respuestas", "Preguntas y respuestas")]:
    DOCS.append((PRESENTACION / _src, _name, _short, PRESENTACION / "pdf"))

# Carpeta que se sube a Gemini: (PDF de origen, nombre en la carpeta). Los documentos
# formales 01 a 06 y el notebook histórico (90) se generan aparte y aquí no se tocan.
GEMINI = REPO / "docs" / "pdf-gemini"
GEMINI_PDFS = [
    (OUT / "Indice-Gemini.pdf", "00-Indice.pdf"),
    (REPO / "docs" / "reporte-titulacion" / "CardioDetect_Reporte_de_Proyecto.pdf", "07-Reporte-de-titulacion.pdf"),
    (OUT / "01-Modulo-de-IA.pdf", "10-Estudio-modulo-de-IA.pdf"),
    (OUT / "02-Arquitectura.pdf", "11-Estudio-arquitectura.pdf"),
    (OUT / "03-Despliegue-y-nube.pdf", "12-Estudio-despliegue-y-nube.pdf"),
    (OUT / "04-Seguridad.pdf", "13-Estudio-seguridad.pdf"),
    (OUT / "05-Frontend-y-backend.pdf", "14-Estudio-backend-web-y-app.pdf"),
    (OUT / "06-Datos.pdf", "15-Estudio-datos.pdf"),
    (OUT / "07-Vision-artificial.pdf", "16-Estudio-vision-artificial.pdf"),
    (OUT / "08-Base-de-datos.pdf", "17-Estudio-base-de-datos.pdf"),
    (NIVELES / "pdf" / "00-Niveles.pdf", "20-Niveles-indice.pdf"),
]
# Niveles: básico de los formales 21-27 y de estudio 30-37; posgrado de los formales 41-47 y de
# estudio 50-57; presentación 80-82.
for _num, _slug, _titulo in TEMAS:
    _n = int(_num)
    _gb, _gp = 20 + _n, 40 + _n
    GEMINI_PDFS.append((NIVELES / "pdf" / f"Basico-{_num}-{_slug}.pdf", f"{_gb}-Basico-{_slug}.pdf"))
    GEMINI_PDFS.append((NIVELES / "pdf" / f"Posgrado-{_num}-{_slug}.pdf", f"{_gp}-Posgrado-{_slug}.pdf"))
GEMINI_PDFS += [
    (PRESENTACION / "pdf" / "01-Discursos-lona.pdf", "80-Discursos-lona.pdf"),
    (PRESENTACION / "pdf" / "02-Exposicion-formal.pdf", "81-Exposicion-formal.pdf"),
    (PRESENTACION / "pdf" / "03-Preguntas-y-respuestas.pdf", "82-Preguntas-y-respuestas.pdf"),
]

CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
html { font-size: 10.5pt; }
body { font-family: "Segoe UI", Calibri, Arial, sans-serif; color: #1c2430; line-height: 1.45; margin: 0; }
h1 { font-size: 21pt; color: #173f8a; margin: 0 0 6pt; line-height: 1.2; }
h2 { font-size: 15pt; color: #173f8a; margin: 20pt 0 6pt; padding-bottom: 3pt; border-bottom: 1.5pt solid #c9d6ee;
     break-after: avoid; }
h3 { font-size: 12pt; color: #24324a; margin: 14pt 0 4pt; break-after: avoid; }
h4 { font-size: 10.5pt; margin: 10pt 0 3pt; break-after: avoid; }
p { margin: 0 0 6pt; }
ul, ol { margin: 0 0 6pt; padding-left: 18pt; }
li { margin: 1pt 0; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 10pt; font-size: 9pt; break-inside: auto; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th { background: #e8eef9; color: #173f8a; text-align: left; font-weight: 600; }
th, td { border: 0.6pt solid #b9c5d9; padding: 3pt 5pt; vertical-align: top; }
code { font-family: Consolas, "Cascadia Mono", monospace; font-size: 8.8pt; background: #f1f4f9;
       padding: 0 2pt; border-radius: 2pt; }
pre { background: #f4f6fa; border: 0.6pt solid #d5dce8; border-radius: 3pt; padding: 6pt 8pt;
      font-size: 8.4pt; line-height: 1.35; white-space: pre-wrap; word-break: break-word; break-inside: avoid; }
pre code { background: none; padding: 0; font-size: inherit; }
pre.mermaid { background: #fff; border: none; text-align: center; padding: 4pt 0; }
pre.mermaid svg { max-width: 100%; height: auto; }
img { display: block; max-width: 100%; margin: 6pt auto 2pt; break-inside: avoid; }
blockquote { margin: 6pt 0; padding: 4pt 10pt; border-left: 3pt solid #8fb0e8; background: #f5f8fd; color: #33415a; }
.math { text-align: center; margin: 6pt 0 8pt; overflow-x: auto; }
.katex { font-size: 1.05em; }
hr { border: none; border-top: 0.6pt solid #c9d6ee; margin: 12pt 0; }
a { color: #1d55c4; text-decoration: none; }
strong { color: #111a28; }
"""

HTML = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>{title}</title>
<style>{css}</style>
<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16/dist/katex.min.css">
<script src="https://cdn.jsdelivr.net/npm/katex@0.16/dist/katex.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16/dist/contrib/auto-render.min.js"></script>
</head><body>
{body}
<script>
  (async () => {{
    try {{
      mermaid.initialize({{ startOnLoad: false, theme: "neutral", securityLevel: "loose",
        flowchart: {{ htmlLabels: true, useMaxWidth: true }}, sequence: {{ useMaxWidth: true }},
        er: {{ useMaxWidth: true }}, fontFamily: "Segoe UI, Arial, sans-serif" }});
      renderMathInElement(document.body, {{ delimiters: [
        {{ left: "$$", right: "$$", display: true }}, {{ left: "\\\\(", right: "\\\\)", display: false }}],
        throwOnError: false }});
      await mermaid.run({{ querySelector: "pre.mermaid" }});
    }} catch (e) {{ console.error(e); window.__mermaidError = String(e); }}
    window.__listo = true;
  }})();
</script>
</body></html>
"""

MERMAID_RE = re.compile(r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.S)
# Formulas LaTeX: se apartan antes de Markdown (que se comeria los _ y las \{) y se
# devuelven intactas para que KaTeX las dibuje en el navegador.
DISPLAY_RE = re.compile(r"^\$\$[ \t]*\n(.*?)\n\$\$[ \t]*$", re.S | re.M)
INLINE_RE = re.compile(r"\$(\\[^$\n]+?)\$")
# En docs/niveles las fórmulas en línea pueden empezar con cualquier símbolo ($g$, $n_{MI}$). Para no
# confundirlas con los $1 y $2 del SQL, primero se apartan los bloques y fragmentos de código.
BROAD_INLINE_RE = re.compile(r"(?<![\\$\w])\$([^\s$](?:[^$\n]*?[^\s$\\])?)\$(?![\w$])")
FENCE_RE = re.compile(r"^```.*?^```[ \t]*$", re.S | re.M)
CODE_SPAN_RE = re.compile(r"`[^`\n]+`")


LIST_ITEM_RE = re.compile(r"^\s*(?:\d+\.|[-*])\s")


def fix_lists(text: str) -> str:
    """Acerca el Markdown estilo GitHub a lo que espera Python-Markdown: sangría de 4
    espacios en la continuación de un inciso, una fórmula dentro del inciso que la rodea
    y una línea en blanco antes de un inciso que sigue a texto."""
    lines = text.split("\n")
    out: list[str] = []
    fenced = False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            out.append(line)
            continue
        if fenced:
            out.append(line)
            continue
        if re.match(r"^ {3}\S", line):
            line = " " + line
        if re.match(r"^MATHTOKEN\d+X$", line):
            nxt = next((l for l in lines[i + 1:] if l.strip()), "")
            if nxt.startswith("   "):
                line = "    " + line
        prev = out[-1] if out else ""
        if LIST_ITEM_RE.match(line) and prev.strip() and not LIST_ITEM_RE.match(prev) \
                and not prev.lstrip().startswith("|"):
            out.append("")
        out.append(line)
    return "\n".join(out)


def to_html(src: Path, title: str) -> str:
    text = src.read_text(encoding="utf-8")
    maths: list[str] = []

    def keep(tex: str, display: bool) -> str:
        maths.append(f"$${html.escape(tex)}$$" if display else f"\\({html.escape(tex)}\\)")
        return f"MATHTOKEN{len(maths) - 1}X"

    if "niveles" in src.parts:
        codes: list[str] = []

        def hide(m: re.Match) -> str:
            codes.append(m.group(0))
            return f"CODETOKEN{len(codes) - 1}X"

        text = FENCE_RE.sub(hide, text)
        text = CODE_SPAN_RE.sub(hide, text)
        text = DISPLAY_RE.sub(lambda m: keep(m.group(1), True), text)
        text = BROAD_INLINE_RE.sub(lambda m: keep(m.group(1), False), text)
        text = re.sub(r"CODETOKEN(\d+)X", lambda m: codes[int(m.group(1))], text)
    else:
        text = DISPLAY_RE.sub(lambda m: keep(m.group(1), True), text)
        text = INLINE_RE.sub(lambda m: keep(m.group(1), False), text)
    text = fix_lists(text)
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    body = re.sub(r"<p>MATHTOKEN(\d+)X</p>", lambda m: f'<div class="math">{maths[int(m.group(1))]}</div>', body)
    body = re.sub(r"MATHTOKEN(\d+)X", lambda m: maths[int(m.group(1))], body)
    # Mermaid lee el texto del elemento: se devuelve al original sin escapar.
    body = MERMAID_RE.sub(lambda m: f'<pre class="mermaid">{html.unescape(m.group(1))}</pre>', body)
    # Las imágenes se escriben relativas al Markdown; el HTML vive en una carpeta temporal.
    body = re.sub(r'<img ([^>]*?)src="(?!https?:|data:|file:)([^"]+)"',
                  lambda m: '<img %ssrc="%s"' % (m.group(1), (src.parent / m.group(2)).resolve().as_uri()),
                  body)
    return HTML.format(title=html.escape(title), css=CSS, body=body)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="cardio-estudio-"))
    jobs = []
    # Con argumentos se generan sólo esos (p. ej. `build.py 04-Seguridad`); con
    # --gemini se generan todos y se copian a docs/pdf-gemini con su número.
    gemini = "--gemini" in sys.argv[1:]
    solo_niveles = "--niveles" in sys.argv[1:]
    wanted = {a for a in sys.argv[1:] if not a.startswith("--")}
    for entry in DOCS:
        src, name, short = entry[:3]
        outdir = entry[3] if len(entry) > 3 else OUT
        if wanted and name not in wanted:
            continue
        if solo_niveles and outdir == OUT:
            continue
        outdir.mkdir(parents=True, exist_ok=True)
        page = tmp / f"{name}.html"
        page.write_text(to_html(src, short), encoding="utf-8")
        jobs.append(f"{page}|{outdir / (name + '.pdf')}|{short}")
    printer = HERE / "print.mjs"
    result = subprocess.run(["node", str(printer), *jobs], cwd=REPO)
    if gemini and result.returncode == 0:
        GEMINI.mkdir(parents=True, exist_ok=True)
        for src, name in GEMINI_PDFS:
            shutil.copy2(src, GEMINI / name)
            print(f"pdf-gemini/{name}")
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
