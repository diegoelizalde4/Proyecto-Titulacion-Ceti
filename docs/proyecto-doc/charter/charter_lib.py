# -*- coding: utf-8 -*-
"""Helpers de construccion del Project Charter de CardioDetect.

Reutiliza el docx original como plantilla (estilos, fuentes, numbering) y
expone helpers para escribir el cuerpo nuevo.
"""
import copy
import os
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = r"D:\Proyecto Ceti\docs\proyecto-doc\Project Charter.docx"
COVER_PNG = os.path.join(HERE, "cover.png")

CONTENT_W = 15.9  # cm utiles en A4 con margenes de 2.54 cm


def new_doc():
    doc = Document(TEMPLATE)
    body = doc.element.body
    sectPr = body.find(qn("w:sectPr"))
    for child in list(body):
        if child is not sectPr:
            body.remove(child)
    _normalize_twips(body)
    _add_outline_levels(doc)
    _footer_page_numbers(doc)
    _update_fields_on_open(doc)
    return doc


def _normalize_twips(root):
    """Google Docs exporta medidas como '1440.0000000000002'; python-docx exige enteros."""
    for el in root.iter():
        for name, val in list(el.attrib.items()):
            if isinstance(val, str) and re.fullmatch(r"-?\d+\.\d+", val):
                el.set(name, str(int(round(float(val)))))


def _add_outline_levels(doc):
    """Garantiza que los Heading 1-4 tengan outlineLvl para que el TOC los vea."""
    for lvl, sid in enumerate(["Heading1", "Heading2", "Heading3", "Heading4"]):
        try:
            st = doc.styles.element.xpath('//w:style[@w:styleId="%s"]' % sid)[0]
        except IndexError:
            continue
        pPr = st.find(qn("w:pPr"))
        if pPr is None:
            pPr = OxmlElement("w:pPr")
            st.insert(0, pPr)
        if pPr.find(qn("w:outlineLvl")) is None:
            o = OxmlElement("w:outlineLvl")
            o.set(qn("w:val"), str(lvl))
            pPr.append(o)


def _update_fields_on_open(doc):
    st = doc.settings.element
    if st.find(qn("w:updateFields")) is None:
        u = OxmlElement("w:updateFields")
        u.set(qn("w:val"), "true")
        st.append(u)


def _field(paragraph, instr, cached=None, size=11):
    """Inserta un campo de Word (PAGE, TOC, ...) con resultado en cache."""
    r1 = paragraph.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "begin")
    r1._r.append(fc)

    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instr
    r2._r.append(it)

    r3 = paragraph.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "separate")
    r3._r.append(fc)

    if cached:
        r4 = paragraph.add_run(cached)
        r4.font.size = Pt(size)
        r4.font.italic = True
        r4.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    r5 = paragraph.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "end")
    r5._r.append(fc)


def _footer_page_numbers(doc):
    sec = doc.sections[0]
    footer = sec.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _field(p, "PAGE", cached="")
    for r in p.runs:
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)


# --------------------------------------------------------------------------
# helpers de contenido
# --------------------------------------------------------------------------
_MARK_RE = re.compile(r"\*\*(.+?)\*\*|\*(.+?)\*", re.S)


def _runs(p, text, size=None, italic=False, color=None):
    """Escribe `text` en `p` interpretando **negritas** y *cursivas*."""
    pos = 0
    for m in _MARK_RE.finditer(text):
        if m.start() > pos:
            _run(p, text[pos:m.start()], size, False, italic, color)
        if m.group(1) is not None:
            _run(p, m.group(1), size, True, italic, color)
        else:
            _run(p, m.group(2), size, False, True, color)
        pos = m.end()
    if pos < len(text):
        _run(p, text[pos:], size, False, italic, color)


def _run(p, text, size=None, bold=False, italic=False, color=None):
    if not text:
        return
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    if color:
        r.font.color.rgb = color
    return r


# Cada titulo numerado lleva un marcador «sec_5_5» (seccion 5.5): la matriz diagnostica enlaza
# a esos marcadores desde sus columnas de avance.
_TITULO_NUM = re.compile(r"^(\d+(?:\.\d+)*)\.? ")
_MARCADORES = set()


def marcador(num):
    return "sec_" + num.replace(".", "_")


def _marca(p):
    m = _TITULO_NUM.match(p.text)
    if not m or marcador(m.group(1)) in _MARCADORES:
        return
    nombre = marcador(m.group(1))
    _MARCADORES.add(nombre)
    ident = str(5000 + len(_MARCADORES))
    inicio = OxmlElement("w:bookmarkStart")
    inicio.set(qn("w:id"), ident)
    inicio.set(qn("w:name"), nombre)
    fin = OxmlElement("w:bookmarkEnd")
    fin.set(qn("w:id"), ident)
    pPr = p._p.find(qn("w:pPr"))
    if pPr is not None:
        pPr.addnext(inicio)
    else:
        p._p.insert(0, inicio)
    p._p.append(fin)


def h1(doc, text):
    p = doc.add_paragraph(style="Heading 1")
    _runs(p, text)
    _marca(p)
    return p


def h1_sin_indice(doc, text):
    """Titulo con la apariencia de Heading 1 pero fuera de la tabla de contenido."""
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.size = Pt(20)
    pf = p.paragraph_format
    pf.space_before = Pt(20)
    pf.space_after = Pt(6)
    pf.keep_with_next = True
    return p


def h2(doc, text):
    p = doc.add_paragraph(style="Heading 2")
    _runs(p, text)
    _marca(p)
    return p


def h3(doc, text):
    p = doc.add_paragraph(style="Heading 3")
    _runs(p, text)
    _marca(p)
    return p


def h4(doc, text):
    p = doc.add_paragraph(style="Heading 4")
    _runs(p, text)
    _marca(p)
    return p


def para(doc, text, align_justify=True):
    p = doc.add_paragraph()
    _runs(p, text)
    if align_justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def note(doc, text):
    """Bloque destacado (aviso / seccion reservada)."""
    p = doc.add_paragraph()
    _runs(p, text, italic=True, color=RGBColor(0x43, 0x43, 0x43))
    p.paragraph_format.left_indent = Cm(0.6)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    _left_bar(p, "0B4F6C")
    return p


def _left_bar(p, hexcolor):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "18")
    left.set(qn("w:space"), "8")
    left.set(qn("w:color"), hexcolor)
    bdr.append(left)
    pPr.append(bdr)


def bullets(doc, items, level=0):
    out = []
    for it in items:
        p = doc.add_paragraph()
        _runs(p, it)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        _numbering(p, num_id=1, ilvl=level)
        p.paragraph_format.left_indent = Cm(0.63 + 0.63 * level)
        p.paragraph_format.first_line_indent = Cm(-0.63)
        out.append(p)
    return out


def numbers(doc, items, num_id=2, level=0):
    out = []
    for it in items:
        p = doc.add_paragraph()
        _runs(p, it)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        _numbering(p, num_id=num_id, ilvl=level)
        p.paragraph_format.left_indent = Cm(0.63 + 0.63 * level)
        p.paragraph_format.first_line_indent = Cm(-0.63)
        out.append(p)
    return out


def _numbering(p, num_id, ilvl=0):
    pPr = p._p.get_or_add_pPr()
    numPr = OxmlElement("w:numPr")
    e = OxmlElement("w:ilvl")
    e.set(qn("w:val"), str(ilvl))
    numPr.append(e)
    e = OxmlElement("w:numId")
    e.set(qn("w:val"), str(num_id))
    numPr.append(e)
    pPr.append(numPr)


def code(doc, text, size=8.5):
    for line in text.split("\n"):
        p = doc.add_paragraph()
        r = p.add_run(line if line else " ")
        r.font.name = "Consolas"
        r.font.size = Pt(size)
        rpr = r._r.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts")
            rpr.insert(0, rf)
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(a), "Consolas")
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.left_indent = Cm(0.4)
    return doc


def _set_cell_borders(tbl, color="9AA6B2"):
    tblPr = tbl._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + edge)
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), color)
        borders.append(e)
    tblPr.append(borders)


def _shade(cell, hexfill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexfill)
    tcPr.append(shd)


def table(doc, headers, rows, widths, size=9, header_fill="E8EEF4"):
    """widths en cm; deben sumar <= CONTENT_W."""
    assert abs(sum(widths) - CONTENT_W) < 1.0, \
        "anchos fuera de rango (%s cm)" % sum(widths)
    t = doc.add_table(rows=1, cols=len(headers))
    t.autofit = False
    _set_cell_borders(t)
    tblPr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    tblW.set(qn("w:type"), "dxa")
    tblW.set(qn("w:w"), str(int(Cm(sum(widths)).twips)))
    grid = t._tbl.find(qn("w:tblGrid"))
    if grid is not None:
        for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
            gc.set(qn("w:w"), str(int(Cm(w).twips)))

    hdr = t.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    trPr.append(th)
    for i, htext in enumerate(headers):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        _shade(c, header_fill)
        p = c.paragraphs[0]
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(2)
        _runs(p, "**%s**" % htext, size=size)
    for row in rows:
        r = t.add_row()
        for i, val in enumerate(row):
            c = r.cells[i]
            c.width = Cm(widths[i])
            p = c.paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(2)
            _runs(p, val, size=size)
    doc.add_paragraph()
    return t


# Numero escrito en el codigo -> numero final, por tipo de leyenda. Las leyendas se numeran en
# orden de aparicion, asi que quitar o agregar una tabla no obliga a renumerar a mano.
_LEYENDAS = {"Tabla": {}, "Figura": {}}
_LEYENDA_RE = re.compile(r"^(Tabla|Figura) (\d+)\.")


def caption(doc, text):
    m = _LEYENDA_RE.match(text)
    if m:
        tipo, escrito = m.group(1), int(m.group(2))
        final = len(_LEYENDAS[tipo]) + 1
        _LEYENDAS[tipo][escrito] = final
        text = "%s %d.%s" % (tipo, final, text[m.end():])
    p = doc.add_paragraph()
    _runs(p, text, size=9, italic=True, color=RGBColor(0x66, 0x66, 0x66))
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def renumerar_referencias(doc):
    """Corrige en el texto las menciones «tabla N» y «figura N» con la numeracion final.

    Se llama al terminar el documento, porque hay menciones que preceden a su leyenda.
    """
    ref = re.compile(r"\b([Tt]abla|[Ff]igura) (\d+)(?!\.\d)")

    def cambia(m):
        mapa = _LEYENDAS[m.group(1).capitalize()]
        n = int(m.group(2))
        return "%s %d" % (m.group(1), mapa.get(n, n))

    def parrafos():
        for p in doc.paragraphs:
            yield p
        for t in doc.tables:
            for row in t.rows:
                for c in row.cells:
                    for p in c.paragraphs:
                        yield p

    for p in parrafos():
        if _LEYENDA_RE.match(p.text):
            continue
        for r in p.runs:
            if ref.search(r.text):
                r.text = ref.sub(cambia, r.text)


def page_break(doc):
    p = doc.add_paragraph()
    p.add_run().add_break(WD_BREAK.PAGE)
    return p


def toc(doc):
    p = doc.add_paragraph()
    _field(
        p,
        ' TOC \\o "1-3" \\h \\z \\u ',
        cached=("Para generar el indice: haz clic sobre esta linea, pulsa F9 "
                "(o clic derecho > Actualizar campos) y elige "
                "\u00abActualizar toda la tabla\u00bb."),
    )
    return p
