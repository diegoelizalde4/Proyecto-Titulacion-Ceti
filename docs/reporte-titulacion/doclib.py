# -*- coding: utf-8 -*-
"""Formato del reporte según la Guía de estilo de los documentos de titulación del
CETI (DI-VA-200-22-02, revisión B): carta, márgenes de 2.54 cm, Arial 11 en todo
el documento (títulos incluidos), interlineado 1.5, sin sangría, texto
justificado; tablas y figuras con los aspectos básicos de APA 7."""
import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "proyecto-doc", "assets", "png")
FUENTE = "Arial"
CUERPO = 11
ANCHO_UTIL = 21.59 - 2 * 2.54          # 16.51 cm
NEGRO = RGBColor(0, 0, 0)

_CONT = {"Tabla": 0, "Figura": 0}


# ---------------------------------------------------------------------------
# Documento
# ---------------------------------------------------------------------------

def nuevo():
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21.59), Cm(27.94)
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(s, m, Cm(2.54))
    s.header_distance = s.footer_distance = Cm(1.25)
    s.different_first_page_header_footer = True

    st = doc.styles["Normal"]
    _fuente(st.font, CUERPO)
    pf = st.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before, pf.space_after = Pt(0), Pt(8)
    pf.first_line_indent = Cm(0)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for nivel, tam in ((1, 14), (2, 12), (3, 11)):
        h = doc.styles["Heading %d" % nivel]
        _fuente(h.font, tam)
        h.font.bold = True
        h.font.italic = nivel == 3
        h.font.color.rgb = NEGRO
        hp = h.paragraph_format
        hp.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        hp.space_before = Pt(18 if nivel == 1 else 12)
        hp.space_after = Pt(8 if nivel == 1 else 4)
        hp.keep_with_next = True
        hp.alignment = WD_ALIGN_PARAGRAPH.CENTER if nivel == 1 else WD_ALIGN_PARAGRAPH.LEFT
    for nombre in ("Title", "Caption", "TOC Heading"):
        try:
            _fuente(doc.styles[nombre].font, CUERPO)
            doc.styles[nombre].font.color.rgb = NEGRO
        except KeyError:
            pass
    _pie_con_numero(doc)
    _actualizar_campos_al_abrir(doc)
    return doc


def _fuente(font, tam):
    """Arial explícita en las cuatro familias y sin fuentes del tema (si el estilo
    trae asciiTheme, Word la prefiere sobre la fuente explícita)."""
    font.name = FUENTE
    font.size = Pt(tam)
    rpr = font._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), FUENTE)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]


def _campo(p, instr, cache=""):
    for tipo, texto in (("begin", None), (None, instr), ("separate", None), ("cache", cache), ("end", None)):
        r = p.add_run()
        if tipo in ("begin", "separate", "end"):
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), tipo)
            r._r.append(fc)
        elif tipo == "cache":
            r.text = texto
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = texto
            r._r.append(it)
    return p


def _pie_con_numero(doc):
    pie = doc.sections[0].footer
    p = pie.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _campo(p, "PAGE", "1")
    for r in p.runs:
        r.font.size = Pt(10)


def _actualizar_campos_al_abrir(doc):
    st = doc.settings.element
    u = OxmlElement("w:updateFields")
    u.set(qn("w:val"), "true")
    st.append(u)


# ---------------------------------------------------------------------------
# Texto
# ---------------------------------------------------------------------------

_MARCA = re.compile(r"\*\*(.+?)\*\*|\*(.+?)\*", re.S)


def _runs(p, texto, tam=None, italic=False, bold=False):
    pos = 0
    for m in _MARCA.finditer(texto):
        if m.start() > pos:
            _run(p, texto[pos:m.start()], tam, bold, italic)
        if m.group(1) is not None:
            _run(p, m.group(1), tam, True, italic)
        else:
            _run(p, m.group(2), tam, bold, True)
        pos = m.end()
    if pos < len(texto):
        _run(p, texto[pos:], tam, bold, italic)


def _run(p, texto, tam=None, bold=False, italic=False):
    r = p.add_run(texto)
    r.bold, r.italic = bold, italic
    if tam:
        r.font.size = Pt(tam)
    return r


def p(doc, texto):
    par = doc.add_paragraph()
    _runs(par, texto)
    return par


def lista(doc, items, numerada=False):
    """Pocas y sólo cuando el contenido es de verdad una enumeración."""
    for i, it in enumerate(items, 1):
        par = doc.add_paragraph()
        par.paragraph_format.left_indent = Cm(1.0)
        par.paragraph_format.first_line_indent = Cm(-0.5)
        par.paragraph_format.space_after = Pt(4)
        _runs(par, ("%d. " % i if numerada else "•  ") + it)


def h1(doc, texto, nueva_pagina=True):
    # Salto de página como propiedad del título (un párrafo con salto aparte deja
    # una hoja en blanco cuando lo anterior termina justo al final de una página).
    par = doc.add_paragraph(style="Heading 1")
    par.paragraph_format.page_break_before = nueva_pagina
    _runs(par, texto)
    return par


def h2(doc, texto):
    par = doc.add_paragraph(style="Heading 2")
    _runs(par, texto)
    return par


def h3(doc, texto):
    par = doc.add_paragraph(style="Heading 3")
    _runs(par, texto)
    return par


def titulo_sin_indice(doc, texto, nueva_pagina=False):
    """Título centrado con el aspecto del capítulo pero fuera del índice (portada, índices)."""
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(12)
    par.paragraph_format.page_break_before = nueva_pagina
    _run(par, texto, 14, True)
    return par


def salto(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def centrado(doc, texto, tam=CUERPO, bold=False, italic=False, despues=6):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(despues)
    _runs(par, texto, tam, italic, bold)
    return par


# ---------------------------------------------------------------------------
# Tablas y figuras (APA 7: número en negritas, título en cursivas en la línea
# siguiente, arriba del elemento; nota debajo)
# ---------------------------------------------------------------------------

def _rotulo(doc, tipo, titulo):
    _CONT[tipo] += 1
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    par.paragraph_format.keep_with_next = True
    par.paragraph_format.space_after = Pt(4)
    par.paragraph_format.space_before = Pt(6)
    par.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    r = par.add_run(tipo + " ")
    r.bold = True
    _campo(par, "SEQ %s \\* ARABIC" % tipo, str(_CONT[tipo]))
    for r in par.runs[1:]:
        r.bold = True
    par.add_run().add_break()
    _run(par, titulo, italic=True)
    return _CONT[tipo]


def _nota(doc, nota):
    if not nota:
        return
    par = doc.add_paragraph()
    par.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    par.paragraph_format.space_after = Pt(10)
    _run(par, "Nota. ", CUERPO - 1, italic=True)
    _runs(par, nota, CUERPO - 1)


def _borde(celda, lado, grosor=8):
    tcPr = celda._tc.get_or_add_tcPr()
    b = tcPr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tcBorders")
        tcPr.append(b)
    e = OxmlElement("w:" + lado)
    e.set(qn("w:val"), "single")
    e.set(qn("w:sz"), str(grosor))
    e.set(qn("w:color"), "000000")
    b.append(e)


def tabla(doc, titulo, encabezados, filas, anchos, nota=None, tam=9.5):
    """Tabla con líneas horizontales al estilo APA. `anchos` en cm."""
    n = _rotulo(doc, "Tabla", titulo)
    escala = ANCHO_UTIL / sum(anchos) if sum(anchos) > ANCHO_UTIL else 1.0
    anchos = [a * escala for a in anchos]
    t = doc.add_table(rows=1, cols=len(encabezados))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    for i, h in enumerate(encabezados):
        c = t.rows[0].cells[i]
        c.width = Cm(anchos[i])
        _celda(c, "**%s**" % h, tam)
        _borde(c, "top", 10)
        _borde(c, "bottom", 6)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    juntas = len(filas) <= 12        # una tabla corta no se parte entre páginas
    for k, fila in enumerate(filas):
        row = t.add_row()
        cells = row.cells
        cant = OxmlElement("w:cantSplit")
        row._tr.get_or_add_trPr().append(cant)
        for i, v in enumerate(fila):
            cells[i].width = Cm(anchos[i])
            _celda(cells[i], str(v), tam)
            if juntas and k < len(filas) - 1:
                for par in cells[i].paragraphs:
                    par.paragraph_format.keep_with_next = True
            if k == len(filas) - 1:
                _borde(cells[i], "bottom", 10)
    if juntas:
        for c in t.rows[0].cells:
            for par in c.paragraphs:
                par.paragraph_format.keep_with_next = True
    _nota(doc, nota)
    if not nota:
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return n


def _celda(c, texto, tam):
    par = c.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = par.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before, pf.space_after = Pt(2), Pt(2)
    _runs(par, texto, tam)


def figura(doc, archivo, titulo, ancho=15.5, nota=None):
    n = _rotulo(doc, "Figura", titulo)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.keep_with_next = bool(nota)
    par.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    ruta = archivo if os.path.isabs(archivo) else os.path.join(ASSETS, archivo)
    par.add_run().add_picture(ruta, width=Cm(min(ancho, ANCHO_UTIL)))
    _nota(doc, nota)
    return n


def indice(doc):
    par = doc.add_paragraph()
    _campo(par, 'TOC \\o "1-3" \\h \\z \\u', "(Se genera al abrir el documento en Word.)")


def indice_de(doc, tipo):
    par = doc.add_paragraph()
    _campo(par, 'TOC \\h \\z \\c "%s"' % tipo, "(Se genera al abrir el documento en Word.)")


def referencias(doc, refs):
    """Lista APA con sangría francesa de 1.27 cm."""
    for ref in refs:
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        par.paragraph_format.left_indent = Cm(1.27)
        par.paragraph_format.first_line_indent = Cm(-1.27)
        _runs(par, ref)
