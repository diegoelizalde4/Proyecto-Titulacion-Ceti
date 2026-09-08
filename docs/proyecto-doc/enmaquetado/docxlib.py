#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Capa de composición del documento (python-docx). La comparten todos los módulos
de contenido: portada, parte1, parte2 y cierre.

Es la misma capa probada de ../build_docx.py, con dos añadidos que pide la guía:
`parte()` para las portadillas de PARTE I y PARTE II, y `flujo()` para los
diagramas de flujo verticales que la guía usa como recurso recurrente.

Marcado admitido en los textos: **negrita**.
"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, "..", "assets", "png")

# ---------- paleta ----------
TEAL = RGBColor(0x0B, 0x4F, 0x6C)
BLUE = RGBColor(0x2F, 0x6B, 0xED)
INK = RGBColor(0x14, 0x23, 0x3A)
MUT = RGBColor(0x6A, 0x7A, 0x93)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL_H = "0B4F6C"; BLUE_H = "2F6BED"
CELLBORDER = "D8E0EA"; CODEBG = "F3F6FB"; SOFTBG = "EAF1FE"

FONT = "Arial"
MONO = "Consolas"
CONTENT_W = 16.6  # cm útiles para tablas e imágenes

doc = Document()

sec = doc.sections[0]
sec.page_width = Cm(21.59)
sec.page_height = Cm(27.94)
sec.top_margin = Cm(2.2)
sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(2.2)
sec.right_margin = Cm(2.2)

_n = doc.styles["Normal"]
_n.font.name = FONT
_n.font.size = Pt(11)
_n.font.color.rgb = INK
_n.paragraph_format.space_after = Pt(0)
_n.paragraph_format.line_spacing = 1.0

_fig = [0]
_tbl = [0]


# ---------- primitivas ----------
def _set_font(run, size=11, color=INK, bold=False, italic=False, name=FONT):
    run.font.size = Pt(size); run.font.color.rgb = color
    run.font.bold = bold; run.font.italic = italic; run.font.name = name


def _add_runs(p, text, size=11, color=INK, name=FONT):
    for i, seg in enumerate(text.split("**")):
        if seg == "":
            continue
        r = p.add_run(seg)
        _set_font(r, size, color, bold=(i % 2 == 1), name=name)


def _outline(p, lvl):
    pPr = p._p.get_or_add_pPr()
    o = OxmlElement("w:outlineLvl"); o.set(qn("w:val"), str(lvl)); pPr.append(o)


def _bottom_border(p, color_hex, sz=16):
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    b.set(qn("w:val"), "single"); b.set(qn("w:sz"), str(sz))
    b.set(qn("w:space"), "4"); b.set(qn("w:color"), color_hex)
    pbdr.append(b); pPr.append(pbdr)


def _shade(el, hex_fill):
    tcPr = el.get_or_add_tcPr() if el.tag.endswith("tc") else el
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def _para_shade(p, hex_fill):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    pPr.append(shd)


# ---------- bloques ----------
def parte(numero, titulo, entradilla):
    """Portadilla de parte (PARTE I / PARTE II), en página propia."""
    doc.add_page_break()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Cm(6)
    r = p.add_run(f"PARTE {numero}")
    _set_font(r, 15, BLUE, bold=True)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    r = p.add_run(titulo.upper())
    _set_font(r, 26, TEAL, bold=True)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(14); p.paragraph_format.space_after = Pt(10)
    _bottom_border(p, BLUE_H, 12)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.left_indent = Cm(2.5); p.paragraph_format.right_indent = Cm(2.5)
    _add_runs(p, entradilla, size=12, color=MUT)
    doc.add_page_break()


def h1(n, t):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.keep_with_next = True
    _bottom_border(p, BLUE_H, 16)
    _outline(p, 0)
    r = p.add_run(f"{n}. {t}")
    _set_font(r, 18, TEAL, bold=True)
    return p


def h2(t):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    _outline(p, 1)
    r = p.add_run(t)
    _set_font(r, 13, BLUE, bold=True)
    return p


def para(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.3
    _add_runs(p, text)
    return p


def bullets(items):
    for it in items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.5)
        p.paragraph_format.first_line_indent = Cm(-0.5)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.28
        r = p.add_run("•  "); _set_font(r, 11, INK)
        _add_runs(p, it)


def numbered(items):
    for i, it in enumerate(items, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.7)
        p.paragraph_format.first_line_indent = Cm(-0.7)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.28
        r = p.add_run(f"{i}.  "); _set_font(r, 11, INK, bold=True)
        _add_runs(p, it)


def code(text):
    for ln in text.split("\n"):
        stripped = ln.lstrip(" ")
        nlead = len(ln) - len(stripped)
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.3)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        _para_shade(p, CODEBG)
        r = p.add_run((" " * nlead) + stripped)
        _set_font(r, 9.5, INK, name=MONO)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def flujo(pasos, titulo=None):
    """Diagrama de flujo vertical, el recurso que la guía usa para explicar recorridos."""
    if titulo:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(2)
        r = p.add_run(titulo); _set_font(r, 10.5, BLUE, bold=True)
    for i, (etiqueta, detalle) in enumerate(pasos):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.1
        _para_shade(p, SOFTBG)
        r = p.add_run(etiqueta); _set_font(r, 11, TEAL, bold=True)
        if detalle:
            r = p.add_run("\n" + detalle); _set_font(r, 9.5, MUT)
        if i < len(pasos) - 1:
            a = doc.add_paragraph(); a.alignment = WD_ALIGN_PARAGRAPH.CENTER
            a.paragraph_format.space_after = Pt(0); a.paragraph_format.space_before = Pt(0)
            r = a.add_run("▼"); _set_font(r, 10, BLUE)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


def image(fname, width_cm, caption):
    _fig[0] += 1
    path = os.path.join(PNG, fname)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(width_cm))
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(8)
    r = c.add_run(f"Figura {_fig[0]}. {caption}")
    _set_font(r, 9, MUT, italic=True)


def _set_table_borders(t, color_hex):
    tblPr = t._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + edge)
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0"); e.set(qn("w:color"), color_hex)
        borders.append(e)
    tblPr.append(borders)
    layout = OxmlElement("w:tblLayout"); layout.set(qn("w:type"), "fixed"); tblPr.append(layout)


def _fill_cell(cell, text, header=False, mono=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.05
    color = WHITE if header else INK
    name = MONO if (mono and not header) else FONT
    for i, seg in enumerate(text.split("**")):
        if seg == "":
            continue
        r = p.add_run(seg)
        _set_font(r, 10, color, bold=(header or i % 2 == 1), name=name)
    if header:
        _shade(cell._tc, TEAL_H)
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for side, val in (("top", "40"), ("bottom", "40"), ("left", "60"), ("right", "60")):
        m = OxmlElement("w:" + side); m.set(qn("w:w"), val); m.set(qn("w:type"), "dxa"); mar.append(m)
    tcPr.append(mar)


def table(headers, rows, widths, mono_cols=()):
    """mono_cols: índices de columna que se pintan en monoespaciada (rutas, endpoints)."""
    _tbl[0] += 1
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False; t.allow_autofit = False
    _set_table_borders(t, CELLBORDER)
    total = float(sum(widths))
    colw = [Cm(CONTENT_W * w / total) for w in widths]
    for i, hcell in enumerate(headers):
        _fill_cell(t.rows[0].cells[i], hcell, header=True)
    for r in rows:
        cells = t.add_row().cells
        for i, val in enumerate(r):
            _fill_cell(cells[i], val, mono=(i in mono_cols))
    for i, w in enumerate(colw):
        for cell in t.columns[i].cells:
            cell.width = w
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def page_break():
    doc.add_page_break()


def stats():
    return {"figuras": _fig[0], "tablas": _tbl[0]}


def save(path):
    """Guarda; si el .docx está abierto en Word, escribe una copia y avisa."""
    try:
        doc.save(path)
        return path
    except PermissionError:
        alt = path.replace(".docx", "_NUEVO.docx")
        doc.save(alt)
        print("AVISO: el .docx estaba bloqueado (¿abierto en Word?). Guardado como copia.")
        return alt
