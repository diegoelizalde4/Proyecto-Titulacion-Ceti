# -*- coding: utf-8 -*-
"""Portada e índice del documento."""
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docxlib import doc, _set_font, _bottom_border, _add_runs, h2, para, page_break, BLUE, TEAL, MUT, INK


def build():
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Cm(3.2)
    r = p.add_run("CardioDetect · Proyecto de Titulación")
    _set_font(r, 13, BLUE, bold=True)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    r = p.add_run("Desarrollo del Enmaquetado")
    _set_font(r, 30, TEAL, bold=True)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    r = p.add_run("Ingeniería, Desarrollo, Calidad e Implementación")
    _set_font(r, 15, BLUE, bold=True)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    r = p.add_run("Plataforma de apoyo al diagnóstico cardiológico mediante "
                  "clasificación de electrocardiogramas con validación médica")
    _set_font(r, 12, MUT, italic=True)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(14); p.paragraph_format.space_after = Pt(14)
    _bottom_border(p, "2F6BED", 16)

    for line, size, bold in [
        ("Diego A. Elizalde Ortiz · Diego Baca Bravo · Román A. Cruz Meléndrez", 11, False),
        ("CETI — Ingeniería en Desarrollo de Software", 11, False),
        ("Guadalajara, México · Septiembre 2026", 11, False),
    ]:
        q = doc.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        q.paragraph_format.space_after = Pt(3)
        r = q.add_run(line); _set_font(r, size, INK, bold=bold)

    page_break()

    # ---------------- índice ----------------
    h2("Contenido")
    para("El documento sigue las cuatro etapas del proceso. La primera reúne el diseño técnico "
         "del sistema y la segunda su construcción. La tercera recoge lo que se hizo para "
         "confiar en él, y la cuarta su publicación y los manuales para usarlo y mantenerlo.")

    _idx("PARTE I. INGENIERÍA DEL SISTEMA", nivel=0)
    for n, t in [(1, "Arquitectura del sistema"), (2, "Tecnologías"), (3, "Base de datos"),
                 (4, "API"), (5, "Backend")]:
        _idx(f"{n}. {t}", nivel=1)

    _idx("PARTE II. DESARROLLO DEL SISTEMA", nivel=0)
    for n, t in [(6, "Frontend"), (7, "Integración"), (8, "Autenticación"),
                 (9, "CRUD"), (10, "Validaciones")]:
        _idx(f"{n}. {t}", nivel=1)

    _idx("PARTE III. CALIDAD DEL SISTEMA", nivel=0)
    for n, t in [(11, "Pruebas"), (12, "Seguridad"), (13, "Usabilidad"),
                 (14, "Corrección de errores")]:
        _idx(f"{n}. {t}", nivel=1)

    _idx("PARTE IV. IMPLEMENTACIÓN", nivel=0)
    for n, t in [(15, "Despliegue"), (16, "Documentación"), (17, "Manual de usuario"),
                 (18, "Manual técnico")]:
        _idx(f"{n}. {t}", nivel=1)

    _idx("PARTE V. CIERRE", nivel=0)
    for t in ["19. Resumen general del proceso",
              "Anexo A. Modelo de Inteligencia Artificial",
              "Anexo B. Referencias y contratos del proyecto"]:
        _idx(t, nivel=1)

    page_break()


def _idx(texto, nivel=0):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2 if nivel else 6)
    p.paragraph_format.space_before = Pt(0 if nivel else 8)
    p.paragraph_format.left_indent = Cm(0.8 if nivel else 0)
    if nivel == 0:
        r = p.add_run(texto); _set_font(r, 12, TEAL, bold=True)
    else:
        _add_runs(p, texto)
