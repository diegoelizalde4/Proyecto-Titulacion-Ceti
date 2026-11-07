# -*- coding: utf-8 -*-
"""Llena la plantilla «Matriz diagnóstica Proyecto.docx» con el diagnóstico de CardioDetect.

Uso (desde la raíz del repo):
    ai/.venv/Scripts/python.exe docs/proyecto-doc/matriz-diagnostica/build.py

La plantilla no se modifica. Si Word tiene abierto el archivo de salida, escribe *_NUEVO.docx.
Cada corte de seguimiento de avances.py se agrega como una columna más a la derecha de la matriz;
las columnas de la plantilla conservan el diagnóstico original.
"""
import copy
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml.ns import qn
from docx.shared import Pt, Twips

sys.path.insert(0, str(Path(__file__).resolve().parent))
from avances import AVANCES  # noqa: E402
from contenido import DATOS, ESCALA, FILAS, LEYENDA, PRIORIDADES  # noqa: E402

AQUI = Path(__file__).resolve().parent
PLANTILLA = AQUI.parent / "Matriz diagnóstica Proyecto.docx"
SALIDA = AQUI.parent / "Matriz diagnóstica-CardioDetect.docx"
# Las referencias «sección N» de las columnas de avance enlazan al Project Charter. Si existe
# enlaces_charter.json (marcador -> URL de la sección en Google Docs) se usan esas direcciones;
# si no, el enlace abre el .docx del Charter, que está en la misma carpeta, en su marcador.
CHARTER = AQUI.parent / "Project Charter CardioDetect.docx"
ENLACES_DRIVE = AQUI / "enlaces_charter.json"
AZUL_ENLACE = "0563C1"

FUENTE = "Arial"
TAM = 8
AZUL = "95DCF7"          # relleno del encabezado de la plantilla
ANCHO = 19273            # ancho de la tabla de la plantilla (twips)
MARGEN_LATERAL = 425     # 0.75 cm: deja caber la tabla sin posicionarla fuera de margen
# Nº, Elemento, Pregunta, Evidencia, Valoración, Hallazgo, Brecha, Acción, un avance por corte.
# La clave es el número de cortes; un corte nuevo necesita su propio reparto de anchos.
ANCHOS_MATRIZ = {
    0: [450, 1500, 2450, 2900, 1100, 4150, 3223, 3500],
    1: [400, 1450, 1700, 2150, 1000, 2950, 2400, 2623, 4600],
    2: [380, 1250, 1350, 1800, 850, 2400, 1900, 2100, 3600, 3643],
}[len(AVANCES)]
# Prioridad, Acción, Elementos, un avance por corte.
ANCHOS_PRIORIDADES = {
    0: [1300, 15173, 2800],
    1: [1100, 8600, 1900, 7673],
    2: [900, 6200, 1500, 5300, 5373],
}[len(AVANCES)]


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


def _marcadores_charter():
    doc = Document(str(CHARTER))
    return {b.get(qn("w:name")) for b in doc.element.body.iter(qn("w:bookmarkStart"))}


MARCADORES = _marcadores_charter()
URLS = json.loads(ENLACES_DRIVE.read_text(encoding="utf-8")) if ENLACES_DRIVE.exists() else {}
NUM = r"\d+(?:\.\d+)*"
REF = re.compile(rf"([Ss]ecci(?:ón|ones) )({NUM}(?:(?:, | y | e | a ){NUM})*)|\(({NUM})\)")


def _marcador(num):
    return "sec_" + num.replace(".", "_")


def _hipervinculo(p, texto, num, size):
    marca = _marcador(num)
    h = OxmlElement("w:hyperlink")
    if marca in URLS:
        rid = p.part.relate_to(URLS[marca], RT.HYPERLINK, is_external=True)
    else:
        rid = p.part.relate_to(quote(CHARTER.name), RT.HYPERLINK, is_external=True)
        h.set(qn("w:anchor"), marca)
    h.set(qn("r:id"), rid)
    h.set(qn("w:history"), "1")
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    fuentes = OxmlElement("w:rFonts")
    for att in ("ascii", "hAnsi", "cs", "eastAsia"):
        fuentes.set(qn(f"w:{att}"), FUENTE)
    rPr.append(fuentes)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), AZUL_ENLACE)
    rPr.append(color)
    for etiqueta in ("w:sz", "w:szCs"):
        e = OxmlElement(etiqueta)
        e.set(qn("w:val"), str(int(size * 2)))
        rPr.append(e)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    r.append(rPr)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = texto
    r.append(t)
    h.append(r)
    p._p.append(h)


def _runs_enlazados(p, texto, size=TAM, bold=False):
    """Como _runs, pero cada «sección N» que existe en el Charter queda como enlace."""
    pos = 0
    for m in REF.finditer(texto):
        nums = re.findall(NUM, m.group(2)) if m.group(2) else [m.group(3)]
        if not any(_marcador(n) in MARCADORES for n in nums):
            continue
        _runs(p, texto[pos:m.start()], size=size, bold=bold)
        if m.group(3):                                   # «(19.3.4)»
            _runs(p, "(", size=size, bold=bold)
            _hipervinculo(p, m.group(3), m.group(3), size)
            _runs(p, ")", size=size, bold=bold)
        elif len(nums) == 1:                             # «sección 5.5»: enlace completo
            _hipervinculo(p, m.group(0), nums[0], size)
        else:                                            # «secciones 12.3 y 12.4»
            _runs(p, m.group(1), size=size, bold=bold)
            lista, i = m.group(2), 0
            for n in re.finditer(NUM, lista):
                _runs(p, lista[i:n.start()], size=size, bold=bold)
                if _marcador(n.group(0)) in MARCADORES:
                    _hipervinculo(p, n.group(0), n.group(0), size)
                else:
                    _runs(p, n.group(0), size=size, bold=bold)
                i = n.end()
        pos = m.end()
    _runs(p, texto[pos:], size=size, bold=bold)


def _formato(p, after=2, align=None):
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.0
    if align is not None:
        p.alignment = align


def _escribe(cell, contenido, size=TAM, bold=False, align=None, enlaces=False):
    textos = contenido if isinstance(contenido, list) else [contenido]
    escribe_runs = _runs_enlazados if enlaces else _runs
    p = cell.paragraphs[0]
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    for i, t in enumerate(textos):
        if i:
            p = cell.add_paragraph()
        _formato(p, after=2 if i < len(textos) - 1 else 0, align=align)
        escribe_runs(p, t, size=size, bold=bold)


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
    for av in AVANCES:
        _agrega_columna(tabla, av["titulo"])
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
        previo = fila["valor"]
        for k, av in enumerate(AVANCES):
            valor, texto = av["filas"][fila["n"]]
            cambio = "sin cambio" if valor == previo else f"antes {previo}"
            _escribe(c[8 + k], [f"**Valoración: {valor}** ({cambio})", texto], enlaces=True)
            previo = valor


def _agrega_columna(tabla, titulo):
    """Copia la última columna de la plantilla (formato incluido) y cambia su encabezado."""
    grid = tabla._tbl.tblGrid
    grid.append(copy.deepcopy(grid.findall(qn("w:gridCol"))[-1]))
    for row in tabla.rows:
        ultima = row._tr.findall(qn("w:tc"))[-1]
        nueva = copy.deepcopy(ultima)
        for p in nueva.findall(qn("w:p"))[1:]:
            nueva.remove(p)
        for el in nueva.iter():         # Word exige identificadores de párrafo únicos
            for att in [a for a in el.attrib if a.endswith("}paraId") or a.endswith("}textId")]:
                del el.attrib[att]
        ultima.addnext(nueva)
    textos = list(tabla.rows[0]._tr.findall(qn("w:tc"))[-1].iter(qn("w:t")))
    textos[0].text = titulo
    for t in textos[1:]:
        t.text = ""


def _parrafo(doc, texto, size=TAM + 1, after=4, bold=False, enlaces=False):
    p = doc.add_paragraph()
    _formato(p, after=after)
    (_runs_enlazados if enlaces else _runs)(p, texto, size=size, bold=bold)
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
    t = _tabla(doc, PRIORIDADES, ANCHOS_PRIORIDADES, encabezado=True)
    encabezados = ["Prioridad", "Acción", "Elementos que atiende (Nº)"]
    for i, txt in enumerate(encabezados + [av["titulo"] for av in AVANCES]):
        c = t.rows[0].cells[i]
        _relleno(c)
        _escribe(c, txt, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for j, (fila, (pri, accion, elems)) in enumerate(zip(t.rows[1:], PRIORIDADES)):
        _escribe(fila.cells[0], pri, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        _escribe(fila.cells[1], accion)
        _escribe(fila.cells[2], elems, align=WD_ALIGN_PARAGRAPH.CENTER)
        for k, av in enumerate(AVANCES):
            _escribe(fila.cells[3 + k], av["prioridades"][j], enlaces=True)
        for c in fila.cells:
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    antes = {f["n"]: f["valor"] for f in FILAS}
    for av in AVANCES:
        ahora = {n: v for n, (v, _) in av["filas"].items()}
        _seguimiento(doc, av, antes, ahora)
        antes = ahora


def _seguimiento(doc, av, antes, ahora):
    """Párrafo de síntesis de un corte; las cifras salen de las valoraciones."""
    nombres = {f["n"]: f["elemento"] for f in FILAS}
    media_antes = sum(antes.values()) / len(antes)
    media = sum(ahora.values()) / len(ahora)
    subieron = [n for n in ahora if ahora[n] > antes[n]]
    criticos = [n for n in subieron if antes[n] <= 2]
    otros = [n for n in subieron if antes[n] > 2]

    def lista(ns, con_valor=False):
        xs = [f"«{nombres[n]}»" + (f" ({antes[n]} a {ahora[n]})" if con_valor else "")
              for n in ns]
        return ", ".join(xs[:-1]) + " y " + xs[-1] if len(xs) > 1 else xs[0]

    _parrafo(doc, "")
    _parrafo(doc, "Seguimiento al " + av["fecha"], size=10, bold=True)
    texto = (f"La valoración media pasó de **{media_antes:.1f} a {media:.1f} sobre 5**. ")
    if criticos:
        texto += f"Los elementos críticos del diagnóstico subieron: {lista(criticos, True)}. "
    if otros:
        texto += (f"También mejoraron {lista(otros)}. " if criticos
                  else f"Subieron a {max(ahora.values())} {lista(otros)}. ")
    minimo = min(ahora.values())
    if minimo == max(ahora.values()):
        texto += f"Los {len(ahora)} elementos quedan en {minimo}. " + av["pendientes"]
    else:
        texto += f"La valoración más baja es ahora {minimo}. " + av["pendientes"]
    _parrafo(doc, texto, enlaces=True)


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
