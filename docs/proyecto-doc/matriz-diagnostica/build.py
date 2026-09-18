# -*- coding: utf-8 -*-
"""Llena la plantilla «Matriz diagnóstica Proyecto.docx» con el diagnóstico de CardioDetect.

Uso (desde la raíz del repo):
    ai/.venv/Scripts/python.exe docs/proyecto-doc/matriz-diagnostica/build.py

La plantilla no se modifica. Si Word tiene abierto el archivo de salida, escribe *_NUEVO.docx.
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Twips

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contenido import DATOS, ESCALA, FILAS, LEYENDA, PRIORIDADES  # noqa: E402

AQUI = Path(__file__).resolve().parent
PLANTILLA = AQUI.parent / "Matriz diagnóstica Proyecto.docx"
SALIDA = AQUI.parent / "Matriz diagnóstica-CardioDetect.docx"

FUENTE = "Arial"
TAM = 8
AZUL = "95DCF7"          # relleno del encabezado de la plantilla
ANCHO = 19273            # ancho de la tabla de la plantilla (twips)
MARGEN_LATERAL = 425     # 0.75 cm: deja caber la tabla sin posicionarla fuera de margen
# Nº, Elemento, Pregunta, Evidencia, Valoración, Hallazgo, Brecha, Acción
ANCHOS_MATRIZ = [450, 1500, 2450, 2900, 1100, 4150, 3223, 3500]


# --------------------------------------------------------------------------
def _runs(p, texto, size=TAM, bold=False):
    for i, trozo in enumerate(re.split(r"\*\*", texto)):
        if not trozo:
            continue
        r = p.add_run(trozo)
        r.font.name = FUENTE
        r._element.rPr.rFonts.set(qn("w:cs"), FUENTE)
        r._element.rPr.rFonts.set(qn("w:eastAsia"), FUENTE)
        r.font.size = Pt(size)
        r.bold = bold or (i % 2 == 1)


def _formato(p, after=2, align=None):
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.0
    if align is not None:
        p.alignment = align


def _escribe(cell, contenido, size=TAM, bold=False, align=None):
    textos = contenido if isinstance(contenido, list) else [contenido]
    p = cell.paragraphs[0]
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    for i, t in enumerate(textos):
        if i:
            p = cell.add_paragraph()
        _formato(p, after=2 if i < len(textos) - 1 else 0, align=align)
        _runs(p, t, size=size, bold=bold)


def _antes_de_tblLook(tblPr, el):
    look = tblPr.find(qn("w:tblLook"))
    if look is not None:
        look.addprevious(el)
    else:
        tblPr.append(el)


def _bordes(tbl):
    b = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), "auto")
        b.append(e)
    _antes_de_tblLook(tbl.tblPr, b)


def _margen_celdas(tblPr, lados=60, arriba=30):
    viejo = tblPr.find(qn("w:tblCellMar"))
    if viejo is not None:
        tblPr.remove(viejo)
    m = OxmlElement("w:tblCellMar")
    for lado, w in (("top", arriba), ("left", lados), ("bottom", arriba), ("right", lados)):
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:w"), str(w))
        e.set(qn("w:type"), "dxa")
        m.append(e)
    _antes_de_tblLook(tblPr, m)


def _relleno(cell, color=AZUL):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def _tabla(doc, filas, anchos, encabezado=None):
    assert sum(anchos) == ANCHO, sum(anchos)
    n = len(filas) + (1 if encabezado else 0)
    t = doc.add_table(rows=n, cols=len(anchos))
    _bordes(t._tbl)
    t.autofit = False
    _margen_celdas(t._tbl.tblPr)
    tblW = t._tbl.tblPr.find(qn("w:tblW"))
    tblW.set(qn("w:w"), str(ANCHO))
    tblW.set(qn("w:type"), "dxa")
    for i, col in enumerate(t._tbl.tblGrid.findall(qn("w:gridCol"))):
        col.set(qn("w:w"), str(anchos[i]))
    for row in t.rows:
        for i, c in enumerate(row.cells):
            c.width = Twips(anchos[i])
    return t


# --------------------------------------------------------------------------
def _datos(doc):
    t = _tabla(doc, DATOS, [1900, 7700, 1900, 7773])
    for fila, (e1, v1, e2, v2) in zip(t.rows, DATOS):
        c = fila.cells
        for idx in (0, 2):
            _relleno(c[idx])
        _escribe(c[0], e1, bold=True)
        _escribe(c[1], v1)
        _escribe(c[2], e2, bold=True)
        _escribe(c[3], v2)
        for celda in c:
            celda.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    return t


def _matriz(tabla):
    tblPr = tabla._tbl.tblPr
    flotante = tblPr.find(qn("w:tblpPr"))
    if flotante is not None:        # la plantilla la ancla a la página; se deja en el flujo
        tblPr.remove(flotante)
    _margen_celdas(tblPr)
    # Mismas columnas y encabezados; se reparte el ancho según el volumen de texto de cada una.
    assert sum(ANCHOS_MATRIZ) == ANCHO
    for col, w in zip(tabla._tbl.tblGrid.findall(qn("w:gridCol")), ANCHOS_MATRIZ):
        col.set(qn("w:w"), str(w))
    for row in tabla.rows:
        for celda, w in zip(row.cells, ANCHOS_MATRIZ):
            celda._tc.get_or_add_tcPr().get_or_add_tcW().set(qn("w:w"), str(w - 30))
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            trPr.insert(0, OxmlElement("w:cantSplit"))
    for fila in FILAS:
        row = tabla.rows[fila["n"]]
        c = row.cells
        assert c[0].text.strip() == str(fila["n"]), (c[0].text, fila["n"])
        assert c[1].text.strip() == fila["elemento"], (c[1].text, fila["elemento"])
        _escribe(c[3], fila["evidencia"])
        _escribe(c[4], [f"**{fila['valor']}**", ESCALA[fila["valor"]]],
                 align=WD_ALIGN_PARAGRAPH.CENTER)
        _escribe(c[5], fila["hallazgo"])
        _escribe(c[6], fila["brecha"])
        _escribe(c[7], fila["accion"])


def _parrafo(doc, texto, size=TAM + 1, after=4, bold=False):
    p = doc.add_paragraph()
    _formato(p, after=after)
    _runs(p, texto, size=size, bold=bold)
    return p


def _sintesis(doc):
    valores = {f["elemento"]: f["valor"] for f in FILAS}
    media = sum(valores.values()) / len(valores)
    altos = [e for e, v in valores.items() if v == max(valores.values())]
    bajos = sorted(((v, e) for e, v in valores.items() if v <= 2))

    def lista(xs):
        return ", ".join(xs[:-1]) + " y " + xs[-1] if len(xs) > 1 else xs[0]

    _parrafo(doc, "")
    _parrafo(doc, "Síntesis del diagnóstico", size=10, bold=True)
    _parrafo(doc,
             f"La valoración media de los {len(valores)} elementos fue de **{media:.1f} sobre 5**. "
             f"Obtuvieron la calificación más alta ({max(valores.values())}) "
             f"{lista([f'«{e}»' for e in altos])}, que corresponden al trabajo técnico. Los más "
             f"débiles son de gestión del proyecto: "
             f"{lista([f'«{e}» ({v})' for v, e in bajos])}. El diagnóstico muestra un "
             "sistema construido, probado y desplegado, cuya documentación de investigación y de "
             "gestión no avanzó al mismo ritmo. Las acciones siguientes se ordenaron por prioridad "
             "para el segundo parcial.")
    t = _tabla(doc, PRIORIDADES, [1300, 15173, 2800], encabezado=True)
    for i, txt in enumerate(["Prioridad", "Acción", "Elementos que atiende (Nº)"]):
        c = t.rows[0].cells[i]
        _relleno(c)
        _escribe(c, txt, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for fila, (pri, accion, elems) in zip(t.rows[1:], PRIORIDADES):
        _escribe(fila.cells[0], pri, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        _escribe(fila.cells[1], accion)
        _escribe(fila.cells[2], elems, align=WD_ALIGN_PARAGRAPH.CENTER)
        for c in fila.cells:
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


# --------------------------------------------------------------------------
def build():
    doc = Document(str(PLANTILLA))
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Twips(MARGEN_LATERAL)
    sec.top_margin = sec.bottom_margin = Twips(1134)

    matriz = doc.tables[0]
    _matriz(matriz)

    datos = _datos(doc)
    leyenda = _parrafo(doc, LEYENDA, size=TAM, after=6)
    leyenda.paragraph_format.space_before = Pt(6)
    matriz._tbl.addprevious(datos._tbl)
    matriz._tbl.addprevious(leyenda._p)

    _sintesis(doc)

    destino = SALIDA
    try:
        doc.save(str(destino))
    except PermissionError:
        destino = SALIDA.with_name(SALIDA.stem + "_NUEVO.docx")
        doc.save(str(destino))
    print("OK", destino)


if __name__ == "__main__":
    build()
