#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera cardiodetect_documento.docx directamente con python-docx (sin LibreOffice).
Reutiliza los PNG en assets/png/ (renderizados a partir de los SVG de assets/).

Uso:  py build_docx.py     ->  escribe cardiodetect_documento.docx

Nota de toolchain: este generador sustituye al flujo previo (gen_docx.py -> .fodt ->
LibreOffice --convert-to docx), que requeria LibreOffice y cairosvg. Aqui solo se
necesita `pip install python-docx`. Las imagenes provienen de assets/png/ (por ahora
extraidas del docx anterior; cuando haya un rasterizador SVG->PNG en el equipo se
regeneran desde assets/*.svg con los mismos nombres de archivo).
"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, "assets", "png")

# ---------- paleta ----------
TEAL = RGBColor(0x0B, 0x4F, 0x6C)
BLUE = RGBColor(0x2F, 0x6B, 0xED)
INK  = RGBColor(0x14, 0x23, 0x3A)
MUT  = RGBColor(0x6A, 0x7A, 0x93)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL_H = "0B4F6C"; BLUE_H = "2F6BED"
HEADBORDER = "B9C4D2"; CELLBORDER = "D8E0EA"; CODEBG = "F3F6FB"

FONT = "Arial"
MONO = "Consolas"
CONTENT_W = 16.6  # cm utiles para tablas/imagenes

doc = Document()

# ---------- pagina ----------
sec = doc.sections[0]
sec.page_width  = Cm(21.59)
sec.page_height = Cm(27.94)
sec.top_margin    = Cm(2.2)
sec.bottom_margin = Cm(2.0)
sec.left_margin   = Cm(2.2)
sec.right_margin  = Cm(2.2)

# Normal base
_n = doc.styles["Normal"]
_n.font.name = FONT
_n.font.size = Pt(11)
_n.font.color.rgb = INK
_n.paragraph_format.space_after = Pt(0)
_n.paragraph_format.line_spacing = 1.0

_fig = [0]
_tbl = [0]

# ---------- helpers ----------
def _set_font(run, size=11, color=INK, bold=False, italic=False, name=FONT):
    run.font.size = Pt(size); run.font.color.rgb = color
    run.font.bold = bold; run.font.italic = italic; run.font.name = name

def _add_runs(p, text, size=11, color=INK, name=FONT):
    # markup ligero: **negrita**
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

def code(text):
    for ln in text.split("\n"):
        stripped = ln.lstrip(" ")
        nlead = len(ln) - len(stripped)
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.3)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        _para_shade(p, CODEBG)
        r = p.add_run((" " * nlead) + stripped)
        _set_font(r, 9.5, INK, name=MONO)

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

def _set_table_borders(table, color_hex):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + edge)
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0"); e.set(qn("w:color"), color_hex)
        borders.append(e)
    tblPr.append(borders)
    layout = OxmlElement("w:tblLayout"); layout.set(qn("w:type"), "fixed"); tblPr.append(layout)

def _fill_cell(cell, text, header=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.05
    color = WHITE if header else INK
    for i, seg in enumerate(text.split("**")):
        if seg == "":
            continue
        r = p.add_run(seg)
        _set_font(r, 10, color, bold=(header or i % 2 == 1))
    if header:
        _shade(cell._tc, TEAL_H)
    # padding vertical de celda
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for side, val in (("top", "40"), ("bottom", "40"), ("left", "60"), ("right", "60")):
        m = OxmlElement("w:" + side); m.set(qn("w:w"), val); m.set(qn("w:type"), "dxa"); mar.append(m)
    tcPr.append(mar)

def table(headers, rows, widths):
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
            _fill_cell(cells[i], val)
    for i, w in enumerate(colw):
        for cell in t.columns[i].cells:
            cell.width = w
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def page_break():
    doc.add_page_break()

# =====================================================================
# PORTADA
# =====================================================================
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Cm(3.5)
r = p.add_run("CardioDetect · Proyecto de Titulación"); _set_font(r, 13, BLUE, bold=True)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(10)
r = p.add_run("Documento Técnico del Proyecto"); _set_font(r, 30, TEAL, bold=True)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(8)
r = p.add_run("Enmaquetado, Ingeniería, Arquitectura, Tecnologías, Base de Datos, API, Backend, "
              "Modelo de IA y Desarrollo (Frontend, Integración, Autenticación, CRUD, Validaciones)")
_set_font(r, 13, MUT, italic=True)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(12)
_bottom_border(p, BLUE_H, 16)

for line in [
    "Plataforma de soporte clínico cardiológico — clasificación de ECG bajo Human-in-the-Loop",
    "Diego A. Elizalde Ortiz · Diego Baca Bravo · Román A. Cruz Meléndrez",
    "CETI — Ingeniería en Desarrollo de Software · Guadalajara, México · Septiembre 2026",
]:
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(line); _set_font(r, 11, INK)

page_break()

# Indice
h2("Contenido")
bullets([
    "1. Desarrollo del enmaquetado",
    "2. Ingeniería",
    "3. Arquitectura del sistema",
    "4. Tecnologías",
    "5. Base de datos",
    "6. API",
    "7. Backend",
    "8. Modelo de Inteligencia Artificial",
    "9. Frontend (Desarrollo)",
    "10. Integración (Desarrollo)",
    "11. Autenticación (Desarrollo)",
    "12. CRUD (Desarrollo)",
    "13. Validaciones (Desarrollo)",
    "14. Referencias (contratos del proyecto)",
])
page_break()

# =====================================================================
# 1. ENMAQUETADO
# =====================================================================
h1(1, "Desarrollo del enmaquetado")
para("El maquetado de la interfaz fue la primera línea de trabajo del proyecto. En una plataforma de "
     "soporte clínico la interfaz es el punto donde la salida del modelo se convierte en una decisión "
     "médica, de modo que se le aplicó el mismo rigor que al esquema de base de datos y a los contratos "
     "de integración. Antes de escribir código de producción se diseñaron las 47 pantallas del sistema en "
     "formato vectorial, a partir de bocetos en Figma. Los archivos SVG quedaron versionados en el "
     "repositorio y son la referencia que implementa el frontend.")

h2("1.1 Objetivos y alcance")
para("El maquetado se planteó con cuatro objetivos. El primero fue fijar la experiencia antes de "
     "programar: al diseñar cada flujo completo, incluidos los caminos de error, no hubo que improvisar "
     "la interfaz durante el desarrollo, que es donde los cambios cuestan más. El segundo fue establecer "
     "un contrato entre diseño y frontend, con los SVG como referencia exacta de espaciados, colores y "
     "jerarquía visual.")
para("El tercer objetivo fue anticipar los estados difíciles. Cada pantalla se diseñó también en sus "
     "versiones de error, carga y vacío, de manera que la aplicación no quedara sin diseño ante una falla "
     "o una ausencia de datos. El cuarto fue poner el flujo clínico en el centro: el recorrido "
     "Human-in-the-Loop, en el que el médico revisa el prediagnóstico y decide, ordena el diseño completo "
     "de la plataforma web.")
para("El alcance cubrió las dos superficies del sistema. La **plataforma web del médico** reúne 22 "
     "pantallas y es la herramienta de trabajo clínico: triaje, expediente, estudio con IA, validación y "
     "emisión de recetas. La **aplicación móvil del paciente** reúne 25 pantallas y concentra la captura "
     "y subida del ECG, el seguimiento del estudio y la consulta de recetas.")

h2("1.2 Enfoque “diseño primero”")
para("En CardioDetect el diseño precedió a la implementación. El proceso siguió cinco pasos. Primero se "
     "definieron los flujos de usuario por rol. Después se bocetaron en baja fidelidad para acordar "
     "estructura y navegación. El tercer paso fue el diseño de alta fidelidad en vectorial, ya con el "
     "sistema de diseño aplicado. El cuarto, dibujar de forma explícita los cuatro estados de cada "
     "pantalla. El quinto, exportar a SVG y versionar el archivo en el repositorio. Sólo entonces "
     "comenzó la implementación del frontend, que tomó el SVG como fuente de verdad.")
para("Este orden redujo el retrabajo: las decisiones visuales se tomaron una sola vez, en el soporte más "
     "barato de modificar. También abrió el trabajo en paralelo, porque el frontend avanzó contra los "
     "diseños mientras el backend y el módulo de IA se construían contra sus propios contratos.")

h2("1.3 Sistema de diseño (design tokens)")
para("La paleta, la tipografía, los radios y los espaciados se centralizaron en un archivo único de "
     "**design tokens** (shared/design-tokens/tokens.json), del que se derivan el tema de la web "
     "(theme.css) y el del móvil. Un token es una variable con significado semántico: se declara «color "
     "de urgencia» en lugar de un rojo hexadecimal suelto. Así la identidad visual se cambia en un solo "
     "lugar y ambas plataformas hablan el mismo lenguaje. En este producto el color codifica gravedad "
     "clínica (rojo para infarto o urgencia, verde para normal, ámbar para los casos intermedios), razón "
     "por la que se administra de forma centralizada.")
table(
    ["Token", "Valor", "Uso"],
    [
        ["**brand.primary**", "#2F6BED", "Acciones, navegación activa, enlaces"],
        ["**cardioRed**", "#E5484D", "Infarto, urgente, anomalías, denegar"],
        ["**semantic.success**", "#16A34A", "Normal, autorizar, validado"],
        ["**semantic.warning**", "#F59E0B", "Latidos anormales / historial"],
        ["**surface.background**", "#F3F6FB", "Fondo del área de contenido"],
        ["**typography.web**", "Inter", "Tipografía base de la web (Roboto en móvil)"],
    ],
    widths=[3, 2, 6],
)
para("Los tokens fijan además una escala de espaciado que evita los márgenes arbitrarios, los radios de "
     "esquina y las sombras. Dos pantallas dibujadas por personas distintas, o una pantalla web y su "
     "equivalente móvil, comparten así el mismo ritmo visual sin coordinación manual.")

h2("1.4 Los cuatro estados de cada pantalla")
para("Cada pantalla se dibujó en cuatro estados y no únicamente en el ideal. La mayoría de los defectos "
     "de experiencia aparecen cuando algo sale distinto de lo previsto, y dibujar esos casos por "
     "adelantado eliminó la ambigüedad para quien programa.")
table(
    ["Estado", "Cuándo aparece", "Qué comunica"],
    [
        ["**Normal**", "Datos presentes y correctos", "El contenido esperado, listo para operar"],
        ["**Cargando**", "Mientras llega la respuesta (p. ej. la IA)", "Progreso; evita la sensación de bloqueo"],
        ["**Vacío**", "No hay datos aún (sin estudios, sin pacientes)", "Qué es y cómo empezar (llamada a la acción)"],
        ["**Error**", "Falla de red, imagen inválida, 422 de la IA", "Qué ocurrió y cómo recuperarse"],
    ],
    widths=[2, 5, 5],
)
para("El estado de carga pesa sobre todo en la pantalla de estudio, donde la inferencia tarda unos "
     "segundos. El de error se corresponde con la respuesta 422 del microservicio de IA, la que indica "
     "que la imagen no contiene un electrocardiograma legible; ese caso tiene pantalla propia en lugar de "
     "un mensaje genérico.")

h2("1.5 Arquitectura de información y navegación")
para("La navegación se organizó por rol, con recorridos cortos hacia las tareas frecuentes. El médico "
     "entra al triaje, profundiza en un paciente y su expediente, abre un estudio para revisar el "
     "prediagnóstico y, si procede, emite una receta. El paciente sigue un recorrido lineal: captura el "
     "ECG, lo sube, consulta su estado y revisa resultados y recetas. La figura 1 resume el mapa "
     "completo.")
image("diag-navegacion.png", 16.6, "Flujo de navegación del enmaquetado (web y móvil).")

h2("1.6 Inventario de pantallas")
para("Las pantallas se agruparon por dominio funcional. La tabla siguiente resume los grupos principales "
     "de cada plataforma.")
table(
    ["Plataforma", "Grupo de pantallas", "Ejemplos"],
    [
        ["Web (médico)", "Acceso y triaje", "Login, dashboard/triaje"],
        ["Web (médico)", "Pacientes y expediente", "Lista de pacientes, expediente clínico, notas"],
        ["Web (médico)", "Estudio y HITL", "Estudio con IA, validación, estado de error (422)"],
        ["Web (médico)", "Recetas", "Nueva receta, catálogo, firma electrónica"],
        ["Móvil (paciente)", "Acceso y onboarding", "Login, enrolamiento, permisos de cámara"],
        ["Móvil (paciente)", "Captura de ECG", "Tomar/subir foto, guía de encuadre, estados"],
        ["Móvil (paciente)", "Seguimiento", "Estado del estudio, resultado, recetas"],
    ],
    widths=[2.5, 3.5, 6],
)

h2("1.7 Pantallas representativas")
para("Las figuras siguientes proceden de los diseños SVG del repositorio y muestran el estado normal de "
     "los flujos principales.")
image("screen-web-dashboard.png", 15.5, "Web — Dashboard/triaje del médico (02-dashboard).")
image("screen-web-estudio.png", 15.5, "Web — Estudio con IA y validación HITL: imagen del ECG, confianza por clase y anomalías (05-estudio-ia).")
image("screen-mobile-subirecg.png", 6.6, "Móvil — Captura y subida de ECG por el paciente (04-subir-ecg).")
para("El recorrido del paciente en el móvil se mantuvo lineal y de baja carga: una pantalla de inicio "
     "que resume su estado, el listado de sus estudios, sus recetas y los estados intermedios, como el "
     "que aparece mientras la IA analiza el ECG recién subido.")
image("mob-inicio.png", 5.6, "Móvil — Inicio del paciente (03-inicio).")
image("mob-estudios.png", 5.6, "Móvil — Mis estudios (05-mis-estudios).")
image("mob-recetas.png", 5.6, "Móvil — Recetas del paciente (06-recetas).")
image("mob-analizando.png", 5.6, "Móvil — Estado de análisis en curso tras subir el ECG (22-subir-ecg-analizando).")

h2("1.8 El flujo HITL en el diseño")
para("La pantalla de estudio concentró el mayor esfuerzo de diseño. En ella conviven la imagen del ECG, "
     "el prediagnóstico con su confianza por clase, la explicabilidad —recuadros de anomalías sobre la "
     "imagen y barras de z-score— y los tres controles de decisión del médico: autorizar, denegar o "
     "corregir. La jerarquía visual deja claro que la IA sugiere y el médico decide, de modo que ninguna "
     "predicción llega al expediente sin validación humana.")

h2("1.9 Accesibilidad y usabilidad clínica")
para("Los colores semánticos se eligieron buscando contraste suficiente para una lectura rápida en "
     "entornos clínicos. La gravedad nunca se comunica sólo por color: cada indicador lleva su etiqueta "
     "textual, «Infarto» o «Normal», para no depender de la percepción cromática. La información crítica "
     "—clase predicha y confianza— domina la pantalla y los detalles quedan en segundo plano hasta que se "
     "solicitan. Las dos tareas frecuentes del médico, revisar y decidir, se alcanzan en pocos pasos "
     "desde el triaje.")

h2("1.10 Del enmaquetado al código")
para("El frontend web implementó las pantallas diseñadas: Login, Dashboard, Pacientes, Expediente y "
     "Estudio. El tema visual (theme.css) se extrajo de los tokens, con lo que la fidelidad respecto al "
     "diseño quedó asegurada. Como los estados de error, carga y vacío ya estaban dibujados, el código "
     "los cubrió sin ambigüedad. En la pantalla de estudio la implementación fue más allá del "
     "enmaquetado y añadió explicabilidad: recuadros de anomalías sobre la imagen, barras de z-score y "
     "mini-gráficas de las derivaciones.")
para("Cada pantalla de código conserva un diseño de origen identificable. La pantalla de error de "
     "estudio, por ejemplo, corresponde al diseño 12-estudio-ia-error.svg, que el propio contrato de la "
     "IA referencia. Esa trazabilidad hace verificable que la implementación respeta el diseño y "
     "concentra el mantenimiento: un cambio se localiza en su SVG y se propaga al componente "
     "correspondiente. Los tokens cierran el círculo, porque un ajuste de identidad visual se hace una "
     "sola vez y alcanza a las dos plataformas.")

# =====================================================================
# 2. INGENIERIA
# =====================================================================
page_break()
h1(2, "Ingeniería")
para("Un solo criterio ordenó la ingeniería del proyecto: congelar los contratos de integración antes de "
     "programar, para que tres personas pudieran avanzar en paralelo sin bloquearse. De ahí se derivan la "
     "metodología, la organización del trabajo, la estrategia de pruebas y el flujo de integración "
     "continua que se describen a continuación.")

h2("2.1 Metodología")
para("El proyecto se organizó con Scrum en sprints de dos semanas. Cada sprint partía de un objetivo de "
     "incremento, se planificaba en tareas, se ejecutaba con reuniones breves de sincronización y "
     "terminaba con una revisión y una retrospectiva. Al ser un equipo de tres personas, la ceremonia se "
     "mantuvo ligera y el peso recayó sobre el producto funcionando y la integración temprana.")
para("El Sprint 0 no produjo funcionalidad, sino contratos. Congelar el esquema de base de datos, la "
     "especificación OpenAPI de la API y el contrato del microservicio de IA antes de programar fue lo "
     "que hizo viable el trabajo en paralelo de los sprints posteriores.")

h2("2.2 Principios de ingeniería")
para("Los contratos se congelaron primero: el esquema de base de datos, la especificación de la API y el "
     "contrato del microservicio de IA. Mientras un componente no estuvo listo, los demás trabajaron "
     "contra simulaciones que respetaban ese mismo contrato. El trabajo se cortó además en rebanadas "
     "verticales antes que por capas: se completó el flujo de punta a punta —subir el ECG, inferir, "
     "validar y recetar— antes de dar por terminada ninguna capa por separado, con lo que los riesgos de "
     "integración aparecieron pronto.")
para("La validación médica y su trazabilidad se trataron como requisito de primera clase desde el inicio, "
     "igual que el cumplimiento normativo: la NOM-024, el control de acceso por rol, el cifrado de al "
     "menos 128 bits y el uso obligatorio de HTTPS se diseñaron al comienzo del proyecto. Por último, "
     "ningún cambio se integró a la rama principal sin sus pruebas y sin la integración continua en "
     "verde.")

h2("2.3 Equipo y líneas de trabajo")
para("El trabajo se repartió en tres líneas con responsables definidos, cada una alineada con un "
     "componente del sistema y con su propio contrato de integración.")
table(
    ["Integrante", "Workstream primario", "Componente"],
    [
        ["Diego Elizalde (PM)", "Módulo de IA + coordinación y documentación", "ai/"],
        ["Diego Baca", "Backend, API y BD + Seguridad", "backend/"],
        ["Román Cruz", "Frontend web (React) + móvil (Kotlin)", "web/ , mobile/"],
    ],
    widths=[3, 6, 2.5],
)
para("La separación se sostiene porque las interfaces entre líneas están fijadas por contrato: el "
     "frontend consume la API por OpenAPI, el backend consume la IA por el contrato de predicción y todos "
     "comparten el esquema de datos. Cuando un cambio en una línea afecta a un contrato, pasa por control "
     "de cambios y se comunica al resto del equipo.")

h2("2.4 Gestión por contratos (Sprint 0)")
para("Los contratos congelados son tres y forman la columna vertebral de la integración.")
table(
    ["Contrato", "Artefacto", "Congela"],
    [
        ["API REST", "docs/api/openapi.yaml", "Rutas, JWT/RBAC, formas de petición y respuesta"],
        ["Microservicio de IA", "docs/api/ia-openapi.yaml + ia-service.md", "Entrada/salida de /predict, códigos de error"],
        ["Modelo de datos", "docs/db/schema.sql + ERD.md", "Entidades, relaciones, reglas de integridad"],
    ],
    widths=[2.6, 4.4, 5],
)
para("Como las especificaciones OpenAPI son legibles por máquina, se sirvieron como simulaciones con "
     "Prism. El frontend pudo así probar contra respuestas realistas antes de que existiera el backend, y "
     "el backend validó su cliente de IA contra el contrato antes de que la IA estuviera desplegada.")

h2("2.5 Requerimientos no funcionales clave")
para("Los requerimientos no funcionales expresan las cualidades exigidas al sistema en seguridad, "
     "rendimiento y cumplimiento normativo, y condicionaron la arquitectura desde el inicio.")
table(
    ["ID", "Requerimiento"],
    [
        ["RNF-02", "Cifrado ≥128 bits de datos sensibles y de recetas (además de TLS en tránsito)."],
        ["RNF-03", "Control de acceso por rol (RBAC): paciente y médico, con aislamiento de datos."],
        ["RNF-05", "Latencia de inferencia < 5 s por imagen en CPU."],
        ["NOM-024", "Receta estructurada con catálogo oficial + firma electrónica simple."],
    ],
    widths=[1.5, 9],
)

h2("2.6 Estrategia de pruebas")
para("La calidad se sostiene sobre una pirámide de pruebas: una base amplia de pruebas unitarias "
     "rápidas, una capa intermedia de integración y de comportamiento, y una cima reducida de pruebas de "
     "extremo a extremo. El proyecto combinó desarrollo guiado por pruebas, escribiendo la prueba antes "
     "que el código, con especificación por comportamiento en lenguaje Gherkin, legible por todo el "
     "equipo.")
table(
    ["Nivel", "Herramientas", "Qué verifica"],
    [
        ["Unitario (TDD)", "Vitest, pytest", "Lógica de funciones y módulos aislados"],
        ["Integración / contrato", "supertest, TestClient", "Rutas de la API y del servicio de IA"],
        ["Comportamiento (BDD)", "Cucumber / Gherkin", "Escenarios de negocio (login, HITL, receta)"],
        ["Extremo a extremo", "Playwright", "Flujos completos en la interfaz web"],
    ],
    widths=[2.8, 3.2, 5],
)
para("El módulo de IA mantiene una suite de 84 pruebas que cubren la extracción de señal, las "
     "características, el contrato de predicción y la compuerta de validez. El backend cubre sus rutas "
     "con pruebas de integración y escenarios de comportamiento.")
image("diag-pruebas-ci.png", 16.6, "Pirámide de pruebas y pipeline de CI/CD: de las pruebas unitarias al despliegue gated.")

h2("2.7 Flujo de trabajo y calidad")
para("Cada tarea se desarrolla en una rama corta creada desde la principal, con prefijo según su "
     "naturaleza, y se integra por Pull Request; no se hace push directo. Para integrar hacen falta dos "
     "cosas: la integración continua en verde y la revisión de otro integrante.")
para("Una tarea se da por terminada cuando cumple sus criterios de aceptación, tiene las pruebas en "
     "verde, respeta los contratos y los diseños, no introduce secretos en el código y deja la "
     "documentación actualizada. Los mensajes de commit se escriben en español y se enlazan con la tarea, "
     "de modo que el historial refleja la evolución del proyecto.")

h2("2.8 Integración y despliegue continuos")
para("La automatización se apoya en GitHub Actions. Cada Pull Request dispara un pipeline por componente "
     "que ejecuta el análisis estático y las pruebas, y sólo con todo en verde puede integrarse. El "
     "despliegue a Azure está condicionado: la imagen de contenedor se construye siempre, pero se "
     "promueve de forma controlada.")
table(
    ["Etapa", "Acción", "Condición"],
    [
        ["Lint", "Análisis estático por componente", "Bloqueante"],
        ["Pruebas", "TDD (Vitest/pytest) + BDD (Cucumber)", "Bloqueante"],
        ["Build", "Construcción de imagen Docker", "Tras pruebas en verde"],
        ["Deploy", "Publicación a Azure", "Gated (controlado)"],
    ],
    widths=[2, 5.5, 3.5],
)

h2("2.9 Gestión de riesgos")
para("El equipo mantiene un registro de riesgos con su mitigación. Los más relevantes para la ingeniería "
     "del sistema son los tres siguientes.")
table(
    ["Riesgo", "Descripción", "Mitigación"],
    [
        ["R-05", "Las métricas de la IA podrían no sostenerse con fotos reales de celular.",
         "Validación externa con fotos reales + escáner de documento (preprocesamiento)."],
        ["R-03", "Costo/latencia de la inferencia en la nube.",
         "IA sin estado + scale-to-zero; ML clásico en CPU (sin GPU)."],
        ["R-06", "Elegir una tecnología de backend ejecutable desde el día 1.",
         "Node/Express/TS bajo el MISMO contrato OpenAPI; decisión reversible (ADR-006)."],
    ],
    widths=[1.5, 4.5, 5],
)

h2("2.10 Decisiones de arquitectura (ADR)")
para("Las decisiones técnicas relevantes quedaron documentadas como registros de decisión de "
     "arquitectura, que recogen el contexto, la decisión y sus consecuencias. Entre ellas figuran el "
     "contrato único de API con backend intercambiable (ADR-006), el prototipo móvil en React Native "
     "(ADR-007), la prioridad del recall en el modelo (ADR-005) y la elección de aprendizaje automático "
     "clásico frente a aprendizaje profundo por costo de cómputo (ADR-001).")
para("Cada registro sigue una plantilla breve: título, estado, contexto, decisión y consecuencias. "
     "Documentarlos evitó volver a discutir acuerdos ya tomados y permite que quien se incorpore al "
     "proyecto entienda por qué el sistema es como es, y no sólo cómo funciona.")

h2("2.11 Cronograma por sprints")
para("El trabajo avanzó en sprints de dos semanas desde el Sprint 0 de contratos, por cortes verticales "
     "de valor. El cronograma siguiente resume los hitos principales.")
table(
    ["Sprint", "Objetivo", "Entregable"],
    [
        ["Sprint 0", "Congelar contratos y diseño", "OpenAPI, esquema BD, contrato IA, enmaquetado"],
        ["Sprint 1", "Pipeline de IA (extracción → features)", "Señal calibrada + matriz de features"],
        ["Sprint 2", "Clasificación y servicio /predict", "XGBoost + FastAPI + compuerta de validez"],
        ["Sprint 3", "Backend y flujo HITL", "API, orquestación IA, validación, auditoría"],
        ["Sprint 4", "Frontend web + recetas", "Dashboard, estudio, receta NOM-024"],
        ["Sprint 5", "Móvil (paciente) + seguridad", "App paciente, Entra/MFA, firma TOTP"],
        ["Sprint 6", "Endurecimiento y validación externa", "Robustez, R-05, despliegue Azure"],
    ],
    widths=[1.6, 4.4, 5.0],
)

h2("2.12 Herramientas de colaboración")
para("El repositorio central es un monorepo alojado en GitHub, con Pull Requests, revisiones e issues. "
     "El avance por sprint se sigue en un tablero de proyecto y la integración continua corre en GitHub "
     "Actions, de modo que el estado de cada comprobación queda visible en el propio Pull Request. La "
     "documentación —contratos, plan de desarrollo, registros de decisión y modelo de seguridad— vive en "
     "el directorio docs/ del mismo repositorio.")
para("Guardar la documentación junto al código, y no en una herramienta aparte, hace que evolucione con "
     "el proyecto y somete cada cambio de contrato al mismo control de revisión que el código.")

h2("2.13 Métricas de calidad")
para("La calidad se mide con cuatro indicadores objetivos: la cobertura de pruebas por componente, el "
     "número de pruebas en verde, el estado del pipeline de integración continua y la ausencia de "
     "secretos y de dependencias con vulnerabilidades conocidas. Los cuatro son condición de "
     "integración: una prueba en rojo o una caída de cobertura bloquean la fusión, con lo que la calidad "
     "no se degrada en silencio.")

h2("2.14 Modelo de ramificación")
para("El repositorio sigue un modelo simple. La rama principal se mantiene siempre en verde y "
     "desplegable, y cada tarea se desarrolla en una rama corta con prefijo según su naturaleza, que se "
     "integra por Pull Request.")
table(
    ["Prefijo", "Uso"],
    [
        ["feat/", "Nueva funcionalidad"],
        ["fix/", "Corrección de defecto"],
        ["docs/", "Documentación (contratos, ADR, este documento)"],
        ["chore/", "Tareas de mantenimiento, dependencias, CI"],
    ],
    widths=[2, 9],
)

h2("2.15 Trazabilidad de requisitos")
para("Cada requisito está enlazado con su implementación y con su prueba. El RNF-05, que fija la "
     "latencia de inferencia por debajo de cinco segundos, tiene una prueba en la suite de la IA que lo "
     "verifica; cada contrato tiene escenarios que lo ejercitan. Recorrer esa cadena de requisito a "
     "código y a prueba hace demostrable el cumplimiento y descubre las regresiones cuando un cambio "
     "rompe una garantía acordada antes.")

h2("2.16 Roles y responsabilidades")
para("Cada integrante lidera una línea de trabajo, pero varias responsabilidades se comparten para "
     "evitar puntos únicos de conocimiento. La matriz siguiente indica quién es responsable (R) y quién "
     "apoya o revisa (A) en las áreas transversales.")
table(
    ["Área", "Elizalde (PM/IA)", "Baca (Backend)", "Cruz (Front/Móvil)"],
    [
        ["Contratos e integración", "R", "R", "A"],
        ["Seguridad y cumplimiento", "A", "R", "A"],
        ["Documentación", "R", "A", "A"],
        ["CI/CD y calidad", "A", "R", "A"],
        ["Experiencia de usuario", "A", "A", "R"],
    ],
    widths=[3.2, 2.6, 2.6, 2.6],
)

# =====================================================================
# 3. ARQUITECTURA  (SECCION EXPANDIDA)
# =====================================================================
page_break()
h1(3, "Arquitectura del sistema")
para("CardioDetect es un sistema distribuido de cuatro componentes desplegables por separado que se "
     "comunican sólo mediante contratos explícitos: OpenAPI 3.0.3 para la API REST y un contrato propio "
     "para el microservicio de IA. Con esa separación, los tres integrantes del equipo desarrollaron, "
     "probaron y desplegaron su componente en paralelo, y cada pieza escala y evoluciona sin arrastrar a "
     "las demás. Los clientes, es decir la aplicación móvil del paciente y la plataforma web del médico, "
     "no acceden a la base de datos ni al modelo: hablan únicamente con la API REST, que orquesta el "
     "sistema y constituye su única frontera de confianza.")
para("Tres exigencias del dominio clínico gobernaron el diseño. La seguridad del paciente obliga a que "
     "ninguna predicción automática se convierta en diagnóstico sin la validación de un médico. La "
     "trazabilidad exige registrar de forma inmutable cada decisión relevante, de modo que sea posible "
     "reconstruir qué recomendó la IA, quién la revisó y qué se resolvió. La NOM-024-SSA3-2012, que "
     "el proyecto toma como referencia, condiciona el manejo, el cifrado y la firma de la "
     "información clínica. La "
     "arquitectura que sigue está construida alrededor de esas tres exigencias.")
para("Conviene leer este capítulo sabiendo que CardioDetect es hoy un prototipo académico y no un "
     "dispositivo médico certificado. El nivel de aislamiento, el dimensionamiento de instancias y el "
     "objetivo de disponibilidad se fijaron con criterio de prototipo, buscando equilibrio entre costo, "
     "simplicidad y realismo, y cada uno se acompaña de su ruta de migración hacia un entorno productivo "
     "de mayor exigencia.")
image("diag-arquitectura.png", 16.6, "Vista general de la arquitectura y su despliegue en Azure.")

h2("3.1 Principios de arquitectura")
para("Ocho principios, aplicados de forma transversal a los cuatro componentes, explican las decisiones "
     "estructurales del sistema. El primero es el de contratos primero: el esquema de base de datos, la "
     "especificación OpenAPI y el contrato del microservicio de IA se congelaron en el Sprint 0 y son la "
     "única fuente de verdad de la integración. El segundo es la separación de responsabilidades: cada "
     "componente tiene una función única y se comunica con los demás sólo por interfaces versionadas, sin "
     "dependencias ocultas ni acceso directo a la base de datos ajena.")
para("El tercero es que el microservicio de IA no guarda estado entre peticiones: recibe una imagen y "
     "devuelve un JSON, propiedad que habilita el escalado horizontal y el escalado a cero. El cuarto "
     "trata la validación humana como invariante: el modelo nunca emite un diagnóstico por sí solo, su "
     "salida es siempre un prediagnóstico sujeto a revisión médica, y la compuerta de validez rechaza con "
     "un 422 las imágenes que no son electrocardiogramas plausibles, de modo que no entren al flujo "
     "clínico.")
para("El quinto principio es de orientación a la nube, siguiendo la metodología de los doce factores: "
     "configuración por entorno, procesos efímeros e intercambiables, registros tratados como flujo de "
     "eventos y paridad entre desarrollo y producción gracias a los contenedores. El sexto es la defensa "
     "en profundidad, con TLS en tránsito, autenticación por token y autorización por rol en la API, "
     "cifrado en reposo de los datos sensibles, secretos en Key Vault y una red interna privada para el "
     "microservicio de IA, que no se expone a Internet.")
para("El séptimo principio impone trazabilidad: el inicio de sesión, la validación médica y la creación y "
     "firma de recetas se registran en una bitácora que sólo admite inserciones. El octavo cubre la "
     "tolerancia a fallos, con tiempos de espera y reintentos controlados entre componentes y una "
     "degradación predecible cuando una dependencia deja de responder.")

h2("3.2 Vista de componentes")
para("El sistema se descompone en cinco piezas lógicas: dos clientes, el orquestador central, el "
     "microservicio de inferencia y la capa de datos e infraestructura.")
table(
    ["Componente", "Responsabilidad", "Tecnología", "Interfaz"],
    [
        ["**App móvil (paciente)**", "Captura y sube la foto del ECG; consulta estudios y recetas.",
         "Kotlin / Jetpack Compose", "HTTPS → API REST"],
        ["**Plataforma web (médico)**", "Aloja el flujo HITL y la emisión de recetas; triaje y expediente.",
         "React · Vite · TypeScript", "HTTPS → API REST"],
        ["**Backend / API REST**", "Orquestador central: auth, estudios, validación, recetas, auditoría, cifrado.",
         "Node · Express · TypeScript", "OpenAPI 3.0.3 (JWT)"],
        ["**Microservicio de IA**", "Prediagnóstico a partir de la imagen; localización de anomalías.",
         "Python · FastAPI · XGBoost", "POST /predict (X-Service-Key)"],
        ["**Datos e infraestructura**", "Expedientes, imágenes y secretos.",
         "PostgreSQL · Blob Storage · Key Vault", "Red interna / privada"],
    ],
    widths=[2.4, 4.3, 3.1, 2.5],
)
para("La **aplicación móvil** es el punto de entrada del paciente y tiene un alcance acotado a "
     "propósito: capturar una fotografía nítida del ECG impreso, subirla y consultar el estado del "
     "estudio y las recetas emitidas. No muestra información de otros pacientes ni funciones clínicas. La "
     "**plataforma web** es, en cambio, la superficie donde ocurre el trabajo clínico: revisar el "
     "prediagnóstico con su explicabilidad, decidir entre autorizar, denegar o corregir, y emitir la "
     "receta estructurada cuando procede.")
para("El **backend** concentra la lógica de negocio y de seguridad. Es el único componente con el que "
     "hablan los clientes y el único que lee y escribe en la base de datos, invoca al microservicio de IA "
     "o accede al almacenamiento de imágenes; media entre piezas que, por diseño, no se conocen entre sí. "
     "El **microservicio de IA** hace un uso intensivo de CPU y está aislado para escalar por separado; "
     "recibe una imagen y devuelve clase, confianza por clase, anomalías y un indicador de calidad, o un "
     "422 cuando la imagen no es un electrocardiograma válido.")
para("En la capa de **datos e infraestructura**, PostgreSQL guarda el modelo relacional —expedientes, "
     "estudios, predicciones, validaciones, recetas y auditoría—, Blob Storage guarda las imágenes de ECG "
     "separadas de la base relacional, y Key Vault custodia los secretos y las claves de cifrado.")

h2("3.3 Vista lógica en capas")
para("Físicamente el sistema es un conjunto de servicios, pero también se deja leer como una pila de "
     "capas con responsabilidades delimitadas. Una petición del cliente las atraviesa de arriba hacia "
     "abajo.")
table(
    ["Capa", "Función", "Piezas"],
    [
        ["Presentación", "Interfaz de usuario y captura de datos.", "App móvil, plataforma web"],
        ["Entrega / borde", "Terminación TLS, balanceo, protección perimetral (WAF).",
         "Front Door / Application Gateway"],
        ["Orquestación (API)", "Autenticación, autorización, ruteo, coordinación del flujo.",
         "API REST (Node/Express)"],
        ["Dominio / servicios", "Reglas de negocio: estudios, HITL, recetas, auditoría, cifrado.",
         "Módulos del backend"],
        ["Inteligencia", "Inferencia y localización de anomalías.",
         "Microservicio de IA, Azure Functions"],
        ["Datos", "Persistencia relacional, objetos binarios y secretos.",
         "PostgreSQL, Blob, Key Vault"],
    ],
    widths=[2.4, 5.6, 4.6],
)

h2("3.4 Flujo extremo a extremo (HITL)")
image("diag-flujo-hitl.png", 16.6, "Recorrido de un estudio: de la captura al registro de la validación médica.")
para("El flujo de validación humana es el caso de uso central del sistema y pone en juego a todos los "
     "componentes. Comienza con la **captura**: el paciente desde la aplicación, o el médico desde la "
     "web, sube la fotografía del ECG a la API en una petición autenticada. El backend valida el archivo "
     "—tipo y tamaño máximo de 15 MB—, lo almacena en Blob Storage y crea el registro del estudio en "
     "PostgreSQL con su estado inicial.")
para("Viene después la **inferencia**. El backend invoca al microservicio de IA por la red interna, "
     "autenticándose con una clave de servicio. El servicio ejecuta el pipeline por capas y devuelve "
     "clase, confianza por clase, anomalías y calidad, o un 422 si la imagen no contiene un "
     "electrocardiograma plausible. El resultado se persiste en la tabla de predicciones junto con la "
     "versión del modelo que lo produjo, dato imprescindible para la trazabilidad.")
para("La **revisión médica** cierra el ciclo: el médico abre el estudio en la web, examina la "
     "explicabilidad y autoriza, deniega o corrige la clase. Su decisión, con autor, fecha y hora, se "
     "escribe en la bitácora de sólo inserción, de manera que ninguna acción clínica queda sin registro. "
     "Si procede, emite además una receta estructurada contra el catálogo oficial y la firma con una "
     "segunda credencial.")

h2("3.5 Estilo y patrones arquitectónicos")
para("La arquitectura combina seis patrones establecidos, escogidos por su ajuste a las exigencias del "
     "dominio. La **orquestación mediante una API central** hace que el backend coordine piezas que no se "
     "conocen entre sí, lo que reduce el acoplamiento y concentra la seguridad en un solo punto. La "
     "interfaz **REST sobre HTTPS con token** resulta uniforme, sencilla de consumir desde web y móvil y "
     "fácil de simular durante el desarrollo en paralelo.")
para("El **microservicio especializado y sin estado** para la IA aísla una carga intensiva en CPU, con "
     "dependencias propias como XGBoost y neurokit2, y la escala y la costea por separado. El **almacén "
     "de objetos separado de la base relacional** mantiene los binarios pesados en Blob Storage y deja "
     "en la base sólo la referencia, con lo que la base permanece ligera y barata de respaldar.")
para("El **registro de eventos de sólo inserción** es la fuente de verdad sobre lo ocurrido y sostiene "
     "los requisitos de trazabilidad y cumplimiento. Por último, la **compuerta de validez** aplica un "
     "criterio de fallo temprano: la respuesta 422 ante una señal que no es un electrocardiograma "
     "protege la seguridad clínica antes de que un dato inválido avance por el flujo.")

h2("3.6 Distribución de instancias y balanceo de carga")
para("La API y el microservicio de IA guardan poco o ningún estado, así que se despliegan como varias "
     "réplicas detrás de un balanceador de carga: no hay un punto único de fallo y el tráfico se reparte "
     "de manera uniforme. En Azure, la nube elegida para el proyecto, ese papel lo cumplen Application "
     "Gateway con cortafuegos de aplicación para el tráfico HTTP de la API y Azure Load Balancer para el "
     "reparto interno; una eventual distribución global añadiría Front Door. El balanceador ejecuta "
     "sondas de salud y retira de la rotación cualquier instancia que deje de responder.")
para("La sesión de la API viaja dentro del token y el microservicio de IA no guarda estado alguno, de "
     "modo que no hace falta afinidad de sesión: cualquier réplica atiende cualquier petición. Esto "
     "simplifica el balanceo y aprovecha mejor las instancias disponibles.")
table(
    ["Función", "Equivalente AWS", "Servicio en CardioDetect (Azure)"],
    [
        ["Balanceo HTTP (L7) + WAF", "ALB", "Application Gateway (WAF v2)"],
        ["Balanceo de red (L4)", "NLB", "Azure Load Balancer"],
        ["Distribución global / CDN", "CloudFront + ELB", "Azure Front Door"],
        ["Sondas de salud", "Target group health checks", "Health probes"],
        ["Autoescalado de instancias", "Auto Scaling Group", "Reglas de autoescalado (App Service / Container Apps)"],
    ],
    widths=[3.3, 3.0, 4.7],
)

h2("3.7 Escalabilidad y elasticidad")
para("Al no guardar estado los componentes de cómputo, el escalado es horizontal: ante más carga se "
     "añaden réplicas en lugar de máquinas más grandes. El dimensionamiento sigue el patrón de uso de un "
     "entorno clínico, con un perfil diurno marcado, y se definió en tres regímenes.")
para("En la franja nocturna, de 19:00 a 07:00, la capacidad baja al mínimo: una sola réplica de la API y "
     "el microservicio de IA escalado a cero, porque apenas hay tráfico. En la franja diurna, de 07:00 a "
     "19:00, se sostiene una capacidad base dimensionada a la demanda media prevista, para que las "
     "peticiones se atiendan sin esperas ni arranques en frío perceptibles. Ante los picos entran las "
     "reglas de autoescalado, que añaden réplicas según el uso de CPU, la longitud de la cola HTTP o el "
     "número de peticiones simultáneas, y las liberan cuando la demanda vuelve a la normalidad.")
para("El microservicio de IA se apoya en el escalado a cero de Azure Container Apps: cuando no hay "
     "estudios que procesar, no consume cómputo. Las cargas dirigidas por eventos, como la localización "
     "de anomalías, pueden implementarse además con Azure Functions. Son funciones que se disparan al "
     "producirse un hecho concreto, por ejemplo la llegada de una imagen nueva al almacenamiento, se "
     "ejecutan de forma efímera y se cobran por ejecución, sin mantener un servidor encendido.")
table(
    ["Componente", "Noche (19–07)", "Día (07–19)", "Pico", "Mecanismo"],
    [
        ["API REST", "1 réplica", "2–3 réplicas", "Hasta N réplicas", "Autoescalado por CPU/cola HTTP"],
        ["Microservicio de IA", "0 (scale-to-zero)", "1–2 réplicas", "Escala bajo demanda", "Container Apps (KEDA)"],
        ["IA por eventos (anomalías/errores)", "0", "Por evento", "Por evento", "Azure Functions (event-driven)"],
        ["Web (estáticos)", "CDN", "CDN", "CDN", "Front Door / caché de borde"],
        ["PostgreSQL", "Nivel base", "Nivel base", "Escala vertical", "Flexible Server (tier ajustable)"],
    ],
    widths=[3.3, 2.1, 2.1, 2.1, 3.0],
)

h2("3.8 Capacidad del sistema")
para("La capacidad se dimensionó a partir del presupuesto de latencia y del volumen esperado de "
     "estudios. El RNF-05 fija la latencia de inferencia por debajo de cinco segundos por imagen en CPU, "
     "y ese límite gobierna el tamaño y el número de réplicas del microservicio de IA. Los objetivos de "
     "la tabla siguiente se plantearon con criterio de prototipo y son el punto de partida para afinarlos "
     "con datos reales de uso.")
table(
    ["Dimensión", "Objetivo (prototipo)", "Nota"],
    [
        ["Latencia de inferencia", "< 5 s / imagen (CPU)", "RNF-05; medido en el servicio de IA"],
        ["Latencia de API (p95)", "< 800 ms (sin IA)", "Operaciones CRUD y consultas"],
        ["Rendimiento (throughput)", "≈ 300–500 estudios/día", "Perfil diurno; escalable por réplicas"],
        ["Concurrencia sostenida", "20–50 peticiones simultáneas", "Repartidas por el balanceador"],
        ["Tamaño de imagen ECG", "1–5 MB (máx. 15 MB)", "Validado en el backend antes de subir"],
        ["Crecimiento de datos", "Lineal por estudio", "Binarios en Blob; metadatos en PostgreSQL"],
    ],
    widths=[3.3, 3.3, 4.4],
)

h2("3.9 Disponibilidad y SLA")
para("Como prototipo, CardioDetect se fija un objetivo de disponibilidad del 99.9 %, equivalente a unos "
     "43 minutos de indisponibilidad al mes como máximo. La cifra es alcanzable apoyándose en servicios "
     "administrados de Azure, que ofrecen sus propios acuerdos de nivel de servicio, y desplegando la API "
     "con más de una réplica para que ninguna instancia sea un punto único de fallo. En una etapa "
     "productiva el objetivo subiría con redundancia entre zonas de disponibilidad y respaldos con "
     "recuperación ante desastres.")
para("La disponibilidad se sostiene también con degradación controlada. Si el microservicio de IA no "
     "responde, la API sigue sirviendo el historial, los expedientes y las recetas ya emitidas, y el "
     "estudio queda a la espera de inferencia en lugar de fallar por completo. La inferencia se reintenta "
     "cuando el servicio vuelve.")
table(
    ["Aspecto", "Prototipo", "Ruta productiva"],
    [
        ["Objetivo de disponibilidad", "99.9 % (tres nueves)", "≥ 99.95 % multi-zona"],
        ["Redundancia de la API", "≥ 2 réplicas", "Réplicas en varias zonas"],
        ["Recuperación de datos", "Respaldos automáticos", "Respaldo geo-redundante + DR"],
        ["Degradación", "IA opcional; API sigue operando", "Cola de reintentos gestionada"],
    ],
    widths=[3.4, 3.3, 4.3],
)

h2("3.10 Aislamiento y seguridad de las instancias")
para("El prototipo emplea un aislamiento ligero: los componentes corren como contenedores sobre "
     "plataformas administradas y compartidas de Azure, con aislamiento a nivel de proceso y de "
     "contenedor y segmentación de red mediante una red virtual. Ese nivel resulta adecuado para datos de "
     "prueba y uso académico, y prioriza la simplicidad operativa y el costo. Queda documentado porque la "
     "elección fue consciente: por tratarse de un prototipo se usaron las tecnologías administradas "
     "disponibles en lugar de una infraestructura de aislamiento fuerte.")
para("Endurecer el sistema para un entorno clínico real supone migrar a instancias con tenencia "
     "dedicada, como un App Service Environment aislado o, en el extremo, servidores físicos dedicados, "
     "que satisfacen las exigencias regulatorias de separación de cargas. La arquitectura no cambiaría: "
     "al estar contenerizada y basada en contratos, el mismo sistema se reubica en infraestructura de "
     "mayor aislamiento sin reescribirlo.")
para("Los controles vigentes en el prototipo son cinco: red virtual segmentada, microservicio de IA no "
     "expuesto a Internet y alcanzable sólo por la red interna, autenticación entre backend e IA mediante "
     "una clave de servicio, secretos y claves de cifrado en Key Vault, y grupos de seguridad de red. El "
     "endurecimiento futuro añadiría endpoints privados para la base de datos y el almacenamiento, "
     "tenencia dedicada y aislamiento por zonas para una separación fuerte de cargas.")

h2("3.11 Contenerización y despliegue con Docker")
para("Cada componente se empaqueta como imagen de Docker propia, con construcción en varias etapas para "
     "reducir su tamaño, de modo que desplegar consiste en promover un artefacto inmutable y versionado. "
     "Docker es lo que vuelve realista el resto de la arquitectura: da paridad entre desarrollo y "
     "producción, reproduce la nube en local —docker-compose levanta la API, la IA y la base de datos con "
     "un solo comando— y aporta el arranque rápido que el autoescalado necesita para añadir réplicas en "
     "segundos.")
para("De ahí se siguen cuatro consecuencias prácticas. La imagen que se prueba en integración continua "
     "es exactamente la que corre en producción, lo que elimina las discrepancias de entorno. Las "
     "plataformas de Azure consumen esa imagen directamente desde un registro de contenedores, sin atar "
     "el sistema a un proveedor. Cada versión es una imagen etiquetada, así que revertir un despliegue "
     "consiste en volver a la etiqueta anterior. Y los contenedores ligeros arrancan lo bastante rápido "
     "para sostener el escalado a cero y la elasticidad descritos antes.")

h2("3.12 Despliegue en Azure")
para("Los componentes se corresponden con los servicios administrados de Azure de la siguiente manera.")
table(
    ["Servicio de Azure", "Componente", "Configuración / escala"],
    [
        ["App Service", "Backend / API (Node/Express)", "≥ 2 réplicas; autoescalado por CPU/cola"],
        ["Container Apps", "Microservicio de IA (FastAPI)", "Scale-to-zero; escala por eventos (KEDA)"],
        ["Azure Functions", "IA por eventos (anomalías / errores)", "Event-driven; cobro por ejecución"],
        ["PostgreSQL Flexible Server", "Base de datos", "Tier ajustable; respaldos automáticos"],
        ["Blob Storage", "Imágenes de ECG", "Almacenamiento de objetos; acceso privado"],
        ["Key Vault", "Secretos y claves de cifrado", "Custodia central de secretos"],
        ["Application Gateway / Front Door", "Balanceo y protección (WAF)", "L7 + WAF; sondas de salud"],
        ["Container Registry", "Imágenes Docker", "Fuente de artefactos de despliegue"],
        ["Application Insights", "Observabilidad", "Logs, métricas y trazas"],
    ],
    widths=[3.6, 3.6, 4.2],
)

h2("3.13 Resiliencia y tolerancia a fallos")
para("Las llamadas del backend a la IA usan tiempos de espera acotados y reintentos con retroceso "
     "progresivo, pensados para los picos transitorios. La compuerta de validez rechaza pronto las "
     "imágenes inválidas y evita que se propague un prediagnóstico sin fundamento. Cuando la IA no "
     "responde, el estudio queda pendiente y el resto del sistema sigue operando, según se describió en "
     "el apartado 3.9.")
para("La creación de estudios está diseñada para no duplicar registros ante un reintento. En cuanto a "
     "los datos, PostgreSQL cuenta con respaldos automáticos y el almacenamiento de objetos con "
     "redundancia.")

h2("3.14 Observabilidad")
para("La operación se sostiene con Application Insights, que centraliza registros, métricas y trazas de "
     "todos los componentes. Se instrumentan sobre todo la latencia de inferencia, la tasa de errores de "
     "la API y el consumo del presupuesto de disponibilidad, con alertas cuando cualquiera se acerca a su "
     "umbral. La bitácora de auditoría, aunque existe por cumplimiento, aporta además una traza funcional "
     "completa del ciclo de vida de cada estudio.")

h2("3.15 Vista física y entornos")
para("El sistema se despliega en tres entornos con la misma definición de contenedores, de modo que lo "
     "que se prueba es lo que se libera.")
table(
    ["Entorno", "Propósito", "Infraestructura"],
    [
        ["Local", "Desarrollo y pruebas del desarrollador", "docker-compose (API + IA + PostgreSQL)"],
        ["Staging / CI", "Integración y pruebas automatizadas", "GitHub Actions + imágenes Docker"],
        ["Producción", "Operación real (prototipo)", "Azure (App Service, Container Apps, datos)"],
    ],
    widths=[2.4, 4.6, 5.6],
)

# =====================================================================
# 4. TECNOLOGIAS
# =====================================================================
page_break()
h1(4, "Tecnologías")
para("Tres criterios guiaron la selección tecnológica. El ajuste al problema, para que cada herramienta "
     "resolviera bien su parte del dominio. El costo de operación, favoreciendo cómputo barato y "
     "escalable en la nube. Y la intercambiabilidad, de modo que cualquier pieza pudiera sustituirse "
     "detrás de su contrato sin reescribir el resto.")

h2("4.1 Panorama general")
para("La tabla siguiente resume, componente por componente, el lenguaje y el marco de trabajo "
     "empleados, las herramientas de prueba asociadas y la infraestructura sobre la que se despliega "
     "cada pieza.")
table(
    ["Componente", "Lenguaje / Framework", "Pruebas", "Infraestructura"],
    [
        ["IA", "Python · FastAPI · XGBoost · neurokit2 · ONNX (futuro)", "pytest", "Docker → Container Apps"],
        ["Backend", "Node · Express · TypeScript · zod", "Vitest · supertest · Cucumber", "App Service"],
        ["Web", "React · Vite · TypeScript", "Vitest · Playwright", "Nginx · Docker"],
        ["Móvil", "Kotlin · Jetpack Compose", "JUnit · Espresso", "Android"],
        ["Datos", "PostgreSQL · Blob · Key Vault", "—", "Azure"],
        ["DevOps", "GitHub Actions (CI/CD) · Docker", "TDD + BDD", "Azure (deploy gated)"],
    ],
    widths=[2, 5.5, 3, 3.5],
)

image("diag-stack.png", 16.6, "Stack tecnológico por capa, con las pruebas que lo atraviesan de forma transversal.")

h2("4.2 Módulo de IA")
para("El módulo de IA se construyó en Python, el ecosistema de referencia para visión por computadora y "
     "aprendizaje automático. La detección del cuadriculado y de las derivaciones y la extracción de la "
     "señal se resuelven con OpenCV y NumPy. Las características clínicas se calculan con neurokit2 y "
     "SciPy, la clasificación corre sobre XGBoost y el servicio HTTP se expone con FastAPI sobre Uvicorn. "
     "El modelo se serializa junto con sus metadatos en un único archivo y queda pendiente, como trabajo "
     "opcional, su exportación a ONNX para inferencia portable.")
table(
    ["Biblioteca", "Rol en el pipeline"],
    [
        ["OpenCV · NumPy", "Procesamiento de imagen y extracción por capas"],
        ["neurokit2 · SciPy", "Detección de picos R y features clínicas (FC, RR, ST, ondas)"],
        ["XGBoost · scikit-learn", "Clasificador de 4 clases y utilidades de evaluación"],
        ["FastAPI · Uvicorn", "Microservicio /predict y /health"],
        ["pytest", "Suite de pruebas del pipeline y del contrato"],
    ],
    widths=[3.2, 7.8],
)

h2("4.3 Backend: elección de Node.js")
para("El backend se implementó en Node.js con Express y TypeScript sobre PostgreSQL. La decisión se tomó "
     "en el Sprint 0 y quedó registrada como ADR-006. El plan inicial contemplaba Laravel, y cinco "
     "razones inclinaron la balanza hacia Node.")
para("La primera fue la disponibilidad del entorno: el equipo no contaba con una cadena de PHP y "
     "Composer operativa, y sí con Node. Elegir una tecnología ejecutable y verificable desde el primer "
     "día evitó construir a ciegas contra un entorno inexistente. La segunda fue reducir la superficie de "
     "aplicación a un solo lenguaje, ya que el frontend web, el prototipo móvil y el backend comparten "
     "TypeScript; en un equipo de tres personas eso abarata el cambio de contexto y permite compartir los "
     "tipos del contrato entre cliente y servidor. La tercera, ligada a la anterior, es que las mismas "
     "interfaces describen la API en ambos extremos, de modo que un cambio de contrato rompe la "
     "compilación en lugar de fallar en silencio durante la ejecución.")
para("La cuarta razón fue mantener pocas dependencias y auditables: express, jsonwebtoken, multer y zod. "
     "El hash de contraseñas usa la biblioteca estándar de Node, sin dependencias criptográficas de "
     "terceros, y menos dependencias significan menos vulnerabilidades que vigilar. La quinta fue el "
     "ajuste al patrón de despliegue: Node 20 trae fetch, FormData y Blob nativos, con lo que reenviar la "
     "imagen al microservicio de IA no requiere añadir un cliente HTTP, y su arranque rápido encaja con "
     "los contenedores y el autoescalado.")
para("La contrapartida es real. Laravel habría aportado de serie mapeo objeto-relacional, migraciones, "
     "autenticación y validación; con Node esas piezas hubo que construirlas o añadirlas de forma "
     "explícita, con zod para la validación y una capa de persistencia propia sobre PostgreSQL. Se aceptó "
     "ese trabajo adicional a cambio de la homogeneidad de lenguaje y de un entorno ejecutable desde el "
     "inicio.")
para("La decisión admite marcha atrás. Como la integración es por contrato, cualquier implementación que "
     "respete la misma especificación OpenAPI, incluida una escrita en Laravel, puede sustituir al "
     "backend sin tocar los clientes ni el microservicio de IA. El backend actual está verificado de "
     "extremo a extremo contra la IA real y cubierto por pruebas unitarias y de comportamiento.")
para("Las dependencias del backend son deliberadamente pocas.")
table(
    ["Dependencia", "Uso"],
    [
        ["express", "Servidor HTTP y ruteo por dominio"],
        ["jsonwebtoken", "Emisión y verificación de JWT (access/refresh)"],
        ["multer", "Recepción de la imagen (multipart, límite 15 MB)"],
        ["zod", "Validación de esquemas de entrada"],
        ["crypto (stdlib)", "Hash de contraseñas con scrypt (sin dependencias externas)"],
    ],
    widths=[3, 8],
)

h2("4.4 Frontend web")
para("La plataforma web se desarrolló con React, Vite y TypeScript. React aporta un modelo de "
     "componentes adecuado para la interfaz del flujo de validación médica, Vite da un ciclo de "
     "desarrollo rápido con recarga en caliente y TypeScript alinea los tipos del cliente con los del "
     "contrato de la API. El tema visual deriva de los design tokens y las pruebas combinan Vitest en el "
     "nivel unitario con Playwright en el de extremo a extremo. En producción se sirve como archivos "
     "estáticos tras Nginx dentro de un contenedor.")

h2("4.5 Móvil")
para("La aplicación del paciente tiene como objetivo Kotlin con Jetpack Compose, y JUnit y Espresso "
     "para las pruebas. Como el entorno de desarrollo carecía de la cadena de herramientas de Android, "
     "se construyó además un prototipo en React Native con Expo (ADR-007) que consume el mismo backend y "
     "sí pudo ejecutarse y verificarse. La captura de la fotografía se apoyará en un escáner de documento "
     "en el propio dispositivo, que recorta y endereza la imagen antes de subirla.")

h2("4.6 Datos e infraestructura")
para("Los datos residen en PostgreSQL, con el modelo relacional de expedientes, estudios, predicciones, "
     "validaciones, recetas y auditoría. Las imágenes van a Blob Storage y los secretos y claves de "
     "cifrado a Key Vault. Todo se despliega sobre Microsoft Azure, según se detalla en el capítulo de "
     "arquitectura.")

h2("4.7 DevOps")
para("La automatización se apoya en GitHub Actions para la integración y entrega continuas, en Docker "
     "para el empaquetado por componente y en docker-compose para el entorno local, que levanta la API, "
     "la IA y la base de datos con un solo comando. El despliegue a Azure está condicionado. La "
     "contenerización es lo que da paridad entre desarrollo y producción y hace posible el autoescalado.")

h2("4.8 Decisiones clave")
para("Cinco decisiones concentran el peso de la selección tecnológica. El backend se escribió en Node "
     "bajo contrato único (ADR-006), por disponibilidad del entorno, homogeneidad de lenguaje con la web "
     "y el móvil y tipado de extremo a extremo; al programar contra la especificación OpenAPI, la "
     "elección puede revertirse sin tocar a los clientes. El microservicio de IA no persiste nada y "
     "escala a cero, con el consiguiente ahorro de costo.")
para("En tercer lugar se optó por aprendizaje automático clásico en CPU frente a aprendizaje profundo, "
     "por menor consumo de cómputo, latencia acotada e interpretabilidad (ADR-001). La exportación a ONNX "
     "quedó como trabajo futuro: el cuello de botella está en la visión por computadora y no en el árbol "
     "de decisión, así que la unidad desplegable sigue siendo el contenedor del servicio. Por último, los "
     "design tokens compartidos dan una sola fuente de estilo para la web y el móvil.")

h2("4.9 Aprendizaje automático clásico frente a aprendizaje profundo")
para("XGBoost sobre características clínicas se eligió frente a una red neuronal profunda sobre píxeles "
     "por su relación entre exactitud y costo. Con un conjunto de datos de tamaño moderado, el "
     "aprendizaje clásico alcanza una exactitud comparable con una fracción del cómputo, corre en CPU —lo "
     "que hace posible el escalado a cero— y ofrece interpretabilidad natural mediante la importancia de "
     "las características y las puntuaciones z. El aprendizaje profundo queda como trabajo futuro "
     "condicionado, por ejemplo una red convolucional unidimensional sobre la señal y no sobre los "
     "píxeles.")
table(
    ["Criterio", "ML clásico (XGBoost)", "Deep Learning"],
    [
        ["Datos necesarios", "Moderados", "Muchos"],
        ["Hardware", "CPU (sin GPU)", "GPU recomendable"],
        ["Latencia", "Baja (ms)", "Mayor"],
        ["Interpretabilidad", "Alta (features, z-score)", "Baja (caja negra)"],
        ["Costo en la nube", "Bajo (scale-to-zero)", "Alto"],
    ],
    widths=[2.6, 4.2, 4.2],
)

h2("4.10 Entorno local y contenedores")
para("El entorno de desarrollo se levanta con Docker Compose, que arranca la API, el microservicio de IA "
     "y la base de datos con un solo comando y reproduce la topología de producción en la máquina del "
     "desarrollador. Se evita así la configuración manual y se consigue paridad entre ambos entornos: el "
     "backend encuentra a la IA por el nombre de servicio de la red interna.")
code('''# docker-compose (esquemático)
services:
  ia:       # microservicio FastAPI
    build: ./ai
    ports: ["8000:8000"]
  backend:  # API Node/Express
    build: ./web/backend
    environment:
      IA_URL: http://ia:8000
    ports: ["4000:4000"]
    depends_on: [ia]
  db:       # PostgreSQL (producción)
    image: postgres:16''')
para("Además, para probar la plataforma sin la cadena de herramientas completa, el proyecto contempla un "
     "**entorno local ejecutable** que arranca el servidor y sirve la aplicación, documentado con "
     "instrucciones reproducibles para poner en marcha el sistema en un equipo nuevo (descarga de "
     "dependencias incluida).")

h2("4.11 Portabilidad e intercambiabilidad")
para("Dos ideas sostienen la libertad futura del proyecto. La contenerización hace que cada componente "
     "sea una imagen que corre igual en local, en integración continua y en la nube. La programación "
     "contra contratos permite reimplementar el backend en otra tecnología, llevar la persistencia de "
     "memoria a PostgreSQL o exportar la IA a otro formato sin que los clientes lo noten, porque las "
     "interfaces permanecen estables.")

h2("4.12 Criterios de selección")
para("Todas las tecnologías se evaluaron con los mismos criterios, lo que da coherencia al conjunto.")
table(
    ["Criterio", "Peso en la decisión"],
    [
        ["Ajuste al problema", "Que la herramienta resuelva bien su parte del dominio"],
        ["Costo de operación", "Cómputo barato y escalable (CPU, scale-to-zero)"],
        ["Intercambiabilidad", "Poder sustituir la pieza tras su contrato"],
        ["Madurez y soporte", "Ecosistema estable, documentado y sin CVEs abiertas"],
        ["Curva del equipo", "Tecnologías que el equipo puede dominar en el plazo"],
    ],
    widths=[3, 8],
)

h2("4.13 Versionado y fijación de dependencias")
para("Las dependencias están fijadas a versiones concretas para que las construcciones sean "
     "reproducibles: el mismo commit produce la misma imagen en cualquier máquina y en cualquier "
     "momento. Las actualizaciones se hacen de forma deliberada, con las pruebas como red de seguridad, "
     "y la integración continua audita las dependencias en busca de vulnerabilidades conocidas, "
     "bloqueando la integración si aparece una crítica. Es un control de la cadena de suministro de "
     "software y forma parte del cumplimiento de las recomendaciones de OWASP.")

h2("4.14 Pruebas por componente")
para("Cada componente trae su propia cadena de pruebas, alineada con su ecosistema, y todas se ejecutan "
     "en la integración continua.")
table(
    ["Componente", "Unitario", "Integración / E2E"],
    [
        ["IA (Python)", "pytest", "TestClient de FastAPI (contrato /predict)"],
        ["Backend (Node)", "Vitest", "supertest (rutas) + Cucumber (BDD)"],
        ["Web (React)", "Vitest", "Playwright (flujos de UI)"],
        ["Móvil (Kotlin)", "JUnit", "Espresso"],
    ],
    widths=[2.6, 3.0, 5.4],
)
para("Los tres niveles —unitario, de integración y de comportamiento— se repiten en todos los "
     "componentes, aunque cada lenguaje use sus propias herramientas. Así la calidad es comparable en "
     "todo el sistema sin forzar una única tecnología de pruebas.")

h2("4.15 Costo de operación en la nube")
para("La selección tecnológica también atendió al gasto de operación, factor decisivo en un prototipo. "
     "Cuatro decisiones concentran el efecto: ejecutar la IA en CPU y no en GPU, escalar a cero el "
     "microservicio cuando no hay tráfico, apoyarse en servicios administrados que evitan operar "
     "servidores propios y programar la capacidad según el horario clínico. Con ellas el costo tiende a "
     "seguir el uso real en lugar de mantener capacidad ociosa encendida.")
table(
    ["Palanca de costo", "Efecto"],
    [
        ["IA en CPU (sin GPU)", "Elimina el mayor costo de cómputo del ML"],
        ["Scale-to-zero de la IA", "Cero costo de inferencia sin tráfico"],
        ["Servicios administrados", "Sin costo de operar infraestructura propia"],
        ["Escalado programado", "Capacidad alineada al horario clínico"],
    ],
    widths=[3.4, 7.6],
)

h2("4.16 Trabajo futuro tecnológico")
para("Quedan abiertas cuatro líneas de evolución que no comprometen la arquitectura actual: exportar el "
     "clasificador a ONNX para una inferencia portable, incorporar el escáner de documento en el propio "
     "teléfono para robustecer la captura de fotografías reales, endurecer el backend con segundo factor "
     "de autenticación y límites de tasa, y añadir Azure Functions para las cargas de IA dirigidas por "
     "eventos. Las cuatro son sustituciones o adiciones que respetan los contratos congelados, de manera "
     "que pueden abordarse de forma incremental.")

# =====================================================================
# 5. BASE DE DATOS
# =====================================================================
page_break()
h1(5, "Base de datos")
para("El modelo de datos es un esquema relacional en PostgreSQL, congelado en el Sprint 0 y documentado "
     "en docs/db/schema.sql y docs/db/ERD.md. Las migraciones del backend implementan ese modelo; el "
     "archivo SQL sirve de referencia y no es la fuente de verdad de producción. El diseño antepone la "
     "integridad de los datos clínicos, la trazabilidad y el cumplimiento normativo a la comodidad de "
     "escritura.")

h2("5.1 Modelo y convenciones")
para("Las entidades de negocio usan claves primarias UUID generadas con pgcrypto, lo que impide "
     "enumerar recursos a partir de identificadores secuenciales. Los dominios cerrados —rol, clase de "
     "ECG, estado de estudio, acción de validación y estado de receta— se modelan como tipos enumerados, "
     "de modo que la propia base de datos restringe los valores admisibles.")
para("Las marcas de tiempo llevan zona horaria y toman el instante actual por defecto en las entidades "
     "relevantes. Las estructuras flexibles —confianza por clase, anomalías, antecedentes, alergias y "
     "metadatos de auditoría— se guardan en campos JSONB, que combinan lo relacional con lo "
     "semiestructurado allí donde aporta. El correo electrónico usa el tipo CITEXT, con lo que su "
     "unicidad no distingue mayúsculas de minúsculas.")

h2("5.2 Diagrama entidad-relación")
para("El diagrama siguiente recoge las entidades del sistema y las relaciones que las unen. Se lee "
     "desde la cuenta de usuario hacia el expediente, y de éste hacia los estudios, las predicciones, "
     "las validaciones y las recetas.")
image("diag-erd.png", 16.6, "Diagrama entidad-relación de CardioDetect.")

h2("5.3 Entidades principales")
para("Cada entidad cubre una parcela del dominio clínico. La tabla resume su propósito y las claves o "
     "particularidades que conviene tener presentes al leer el esquema.")
table(
    ["Entidad", "Propósito", "Claves / notas"],
    [
        ["users", "Cuenta de acceso (paciente o médico)", "PK id; email UK (CITEXT); signature_password_hash"],
        ["doctors / patients", "Perfil por rol (1–1 con users)", "patients.doctor_id vincula RBAC; record_number UK"],
        ["studies", "Estudio de ECG subido", "image_blob_url; status; patient_id FK"],
        ["predictions", "Resultado de la IA (1–1 con study)", "predicted_class; confidence, anomalies (jsonb)"],
        ["validations", "Decisión HITL del médico", "action; final_class; doctor_id; validated_at"],
        ["prescriptions / items", "Receta estructurada NOM-024", "items referencian el catálogo oficial"],
        ["medications_catalog", "Cuadro Básico de Medicamentos", "key PK (clave oficial)"],
        ["audit_log", "Bitácora inmutable", "append-only (sin UPDATE/DELETE); actor_id, ip, metadata"],
    ],
    widths=[2.5, 4.6, 5.4],
)

h2("5.4 Tipos enumerados")
para("Los dominios cerrados se modelan como tipos enumerados de PostgreSQL, lo que evita valores "
     "inválidos y deja documentado el conjunto permitido en el propio esquema.")
table(
    ["Enum", "Valores"],
    [
        ["user_role", "patient, doctor"],
        ["ecg_class", "MI, HB, PMI, Normal"],
        ["study_status", "procesando, prediagnosticado, validado, no_procesado"],
        ["validation_action", "authorize, deny, correct"],
        ["prescription_status", "draft, signed"],
    ],
    widths=[3, 8],
)

h2("5.5 Relaciones y cardinalidades")
para("Las relaciones entre entidades llevan asociada una regla de integridad que decide qué ocurre "
     "cuando se elimina el extremo del que dependen. Conviene leerlas junto con el diagrama del apartado "
     "anterior.")
table(
    ["Relación", "Cardinalidad", "Regla"],
    [
        ["users → doctors / patients", "1 – 1", "El perfil hereda el id del usuario (ON DELETE CASCADE)"],
        ["doctors → patients", "1 – N", "patients.doctor_id (RBAC; ON DELETE SET NULL)"],
        ["patients → studies", "1 – N", "studies.patient_id (ON DELETE CASCADE)"],
        ["studies → predictions", "1 – 1", "predictions.study_id UNIQUE"],
        ["studies → validations", "1 – 1", "validations.study_id UNIQUE"],
        ["prescriptions → items", "1 – N", "items ≥ 1; medication_key referencia el catálogo"],
    ],
    widths=[3.2, 2.0, 5.8],
)

h2("5.6 Reglas de diseño")
para("Seis reglas gobiernan el esquema. El control de acceso por rol (RNF-03) hace que un paciente vea "
     "sólo lo suyo y que un médico llegue únicamente a sus pacientes, a través de doctor_id. La firma "
     "electrónica exigida por la NOM-024 se apoya en signature_password_hash, una segunda credencial "
     "distinta de la de acceso que hace falta para firmar recetas. Las recetas son estructuradas: los "
     "fármacos siempre referencian una clave del catálogo oficial y no admiten texto libre.")
para("La bitácora sólo admite inserciones y registra los inicios de sesión, las validaciones médicas, la "
     "creación y firma de recetas y los accesos. Los campos sensibles se cifran en la capa de aplicación "
     "con clave de al menos 128 bits custodiada en Key Vault, conforme al RNF-02. Por último, las "
     "cascadas de integridad referencial mantienen la coherencia cuando se elimina un usuario o un "
     "paciente.")

h2("5.7 Integridad y control de acceso en el modelo")
para("El control de acceso vive también en el esquema, no sólo en la aplicación. La columna "
     "patients.doctor_id materializa la relación entre médico y paciente que el backend consulta para "
     "autorizar cada operación: un médico lee y escribe estudios, validaciones y recetas únicamente de "
     "los pacientes cuyo doctor_id coincide con su identidad. Restricciones adicionales validan rangos, "
     "como una edad entre 0 y 150 años, y dominios cerrados, como el sexo, con lo que disminuye la "
     "posibilidad de almacenar datos inválidos.")

h2("5.8 Bitácora de sólo inserción")
para("La tabla audit_log es la fuente de verdad sobre lo ocurrido en el sistema. Admite inserciones y "
     "nada más: no acepta actualizaciones ni borrados, de manera que la traza resulta inmutable. Cada "
     "entrada guarda el actor, la acción —inicio de sesión, validación, firma de receta o consulta de "
     "expediente—, la entidad afectada, la dirección IP y metadatos en JSONB. Un índice por actor y fecha "
     "hace eficiente reconstruir la actividad de un usuario.")

h2("5.9 Requisitos de la NOM-024 en el modelo")
para("El esquema atiende los requisitos de la NOM-024-SSA3-2012 que el prototipo cubre en las "
     "recetas; la firma electrónica avanzada que pide la norma queda fuera del prototipo. Cada "
     "prescription_item referencia obligatoriamente una clave del catálogo de medicamentos, lo que "
     "elimina el texto libre. La firma se representa con el cambio de estado a signed y su marca "
     "temporal, queda ligada al médico que la ejecutó y se registra en la bitácora. La segunda "
     "credencial, almacenada aparte de la de acceso, es la que sostiene la firma electrónica simple.")

h2("5.10 Índices y rendimiento")
para("Los índices cubren los accesos frecuentes del dominio: los pacientes de un médico, los estudios de "
     "un paciente ordenados por fecha descendente, las recetas por paciente y la actividad registrada por "
     "usuario. Con ellos, las consultas del triaje, del expediente y de la auditoría se resuelven sin "
     "recorrer tablas completas.")

h2("5.11 Definición del esquema")
para("El esquema declara primero los tipos enumerados y después las tablas. Los identificadores se "
     "generan con gen_random_uuid y el correo es un CITEXT único. El fragmento siguiente muestra la "
     "definición de usuarios y del perfil de paciente, donde se ancla el control de acceso por "
     "doctor_id.")
code('''CREATE TYPE user_role  AS ENUM ('patient', 'doctor');
CREATE TYPE ecg_class  AS ENUM ('MI', 'HB', 'PMI', 'Normal');

CREATE TABLE users (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role                    user_role   NOT NULL,
    email                   CITEXT      NOT NULL UNIQUE,
    password_hash           TEXT        NOT NULL,
    signature_password_hash TEXT,                 -- solo médicos (firma NOM-024)
    created_at              TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE patients (
    id            UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    doctor_id     UUID REFERENCES doctors(id) ON DELETE SET NULL,   -- RBAC
    full_name     TEXT NOT NULL,
    record_number TEXT NOT NULL UNIQUE,           -- EXP-000000
    age           INT  CHECK (age >= 0 AND age < 150),
    sex           CHAR(1) CHECK (sex IN ('M', 'F')),
    background    JSONB NOT NULL DEFAULT '[]',
    allergies     JSONB NOT NULL DEFAULT '[]'
);''')

h2("5.12 Ciclo de vida del estudio")
para("El estado de un estudio modela una pequeña máquina de estados que refleja el recorrido de "
     "validación médica. Las transiciones son deterministas y quedan registradas en la auditoría.")
image("diag-estados.png", 16.6, "Máquinas de estado del estudio y de la receta; ninguna transición implica borrado.")
table(
    ["Estado", "Significado", "Transición"],
    [
        ["procesando", "Estudio creado; imagen almacenada", "→ prediagnosticado / no_procesado"],
        ["prediagnosticado", "La IA devolvió una predicción", "→ validado"],
        ["validado", "El médico decidió (HITL)", "estado final"],
        ["no_procesado", "La IA no pudo procesar (o 422)", "→ (reintento) procesando"],
    ],
    widths=[2.4, 4.6, 4.0],
)

h2("5.13 Datos semiestructurados (JSONB)")
para("Algunas estructuras son variables por naturaleza y se guardan como JSONB, lo que combina el "
     "modelo relacional con la flexibilidad sin renunciar a la integridad. La predicción almacena así la "
     "confianza por clase y la lista de anomalías; el paciente, sus antecedentes y sus alergias.")
code('''-- predictions.confidence
{ "MI": 0.594, "HB": 0.313, "Normal": 0.082, "PMI": 0.011 }

-- predictions.anomalies
[ { "lead": "aVR", "label": "Desnivel ST", "z": -7.73, "bbox": [400,0,400,276] } ]

-- patients.background / patients.allergies
["Hipertensión", "Diabetes tipo 2"]     ["Penicilina"]''')
para("JSONB admite consultas e índices dentro del propio documento cuando hacen falta, lo que evita "
     "crear tablas auxiliares para estructuras que sólo se leen como un todo.")

h2("5.14 Migraciones, respaldos y recuperación")
para("En producción el esquema se aplica mediante migraciones versionadas del backend, de manera que la "
     "evolución de la base de datos resulte reproducible y revisable. La base corre sobre PostgreSQL "
     "Flexible Server, con respaldos automáticos y cifrado en reposo a cargo del proveedor; las imágenes "
     "residen en Blob Storage con almacenamiento redundante. La recuperación contempla la restauración a "
     "un punto en el tiempo y, en la ruta productiva, un respaldo geo-redundante para desastres.")

h2("5.15 Consultas representativas")
para("Las consultas del dominio se apoyan en los índices descritos. Los dos ejemplos siguientes, los "
     "estudios recientes de un paciente y la revisión de la actividad de un usuario, se resuelven de "
     "forma eficiente.")
code('''-- Últimos estudios de un paciente (triaje / expediente)
SELECT s.id, s.status, s.created_at, p.predicted_class, p.confidence
FROM studies s
LEFT JOIN predictions p ON p.study_id = s.id
WHERE s.patient_id = $1
ORDER BY s.created_at DESC
LIMIT 20;

-- Actividad reciente de un usuario (auditoría)
SELECT action, entity, entity_id, created_at
FROM audit_log
WHERE actor_id = $1
ORDER BY created_at DESC
LIMIT 50;''')

h2("5.16 Rendimiento y escalado de datos")
para("El crecimiento de datos es lineal por estudio: cada estudio añade una fila y su predicción, y una "
     "imagen en Blob (no en la base relacional). Al mantener los binarios fuera de PostgreSQL, la base "
     "permanece ligera y barata de respaldar, y las consultas del triaje y del expediente se sirven con "
     "índices sin escaneos completos. En caso de necesidad, PostgreSQL Flexible Server permite escalar de "
     "forma vertical el tier, y las lecturas intensivas pueden derivarse a réplicas de sólo lectura.")

h2("5.17 Privacidad de los datos")
para("El modelo maneja datos clínicos sensibles, así que la privacidad se resuelve en la propia base. "
     "La información personal identificable y el contenido de las recetas se cifran en la capa de "
     "aplicación con claves de al menos 128 bits custodiadas en Key Vault, antes de persistirse; "
     "PostgreSQL y el almacenamiento de objetos añaden su propio cifrado en reposo. Todo acceso pasa por "
     "el backend con control de rol, sin rutas directas a la base, y las imágenes de ECG no se exponen "
     "nunca mediante URL públicas permanentes. La bitácora completa la trazabilidad de quién accedió a "
     "qué y cuándo.")

# =====================================================================
# 6. API
# =====================================================================
page_break()
h1(6, "API")
para("La API REST es el contrato público del sistema y la única superficie con la que hablan los "
     "clientes web y móvil. Está especificada en OpenAPI 3.0.3 y quedó congelada en el Sprint 0, de modo "
     "que el frontend pudo desarrollarse contra simulaciones antes de que el backend existiera. Autentica "
     "con token de portador, autoriza por rol y orquesta la base de datos y el microservicio de IA.")

h2("6.1 Principios de diseño")
para("La API está orientada a recursos: sustantivos en las rutas y verbos HTTP para las operaciones. Su "
     "contrato es legible por máquina, lo que hace posible generar simulaciones, validar peticiones y "
     "documentar de forma ejecutable. La seguridad se aplica de manera uniforme: toda ruta protegida "
     "exige un token válido y la autorización por rol se comprueba siempre del mismo modo.")
para("Los errores también son uniformes, con un cuerpo homogéneo en el backend y otro en el servicio de "
     "IA, acompañados de códigos HTTP con significado. El servidor no guarda estado de sesión —éste viaja "
     "en el token—, lo que hace posible el escalado horizontal.")

h2("6.2 Autenticación y autorización")
para("El acceso se obtiene en POST /auth/login, que devuelve un token de acceso de vida corta y uno de "
     "refresco de vida larga. El primero viaja en la cabecera Authorization de cada petición; cuando "
     "expira, POST /auth/refresh emite otro sin volver a pedir credenciales. La autorización distingue "
     "los roles de paciente y de médico, y algunas rutas exigen el segundo, como la validación de un "
     "estudio o la creación de recetas.")
code('''// Respuesta de POST /auth/login
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "expires_in": 900,
  "user": { "id": "…", "role": "doctor", "full_name": "Dr. …", "email": "…" }
}''')
para("En el modelo de seguridad objetivo, descrito en el capítulo de backend, el inicio de sesión se "
     "delega a un proveedor de identidad con segundo factor obligatorio y el backend se limita a validar "
     "el token en lugar de emitirlo. El backend actual emite su propio token mientras esa integración no "
     "se realiza.")

image("diag-api.png", 16.6, "Mapa de la API: endpoints agrupados por dominio y códigos de respuesta con significado.")

h2("6.3 Endpoints principales")
para("Los endpoints se agrupan por dominio de negocio: acceso, pacientes, estudios, catálogo y "
     "recetas. La tabla recoge los principales con su método, su propósito y las restricciones de "
     "autorización que les aplican.")
table(
    ["Método y ruta", "Descripción", "Notas"],
    [
        ["**POST /auth/login**", "Inicia sesión (paciente o médico)", "Devuelve access + refresh token"],
        ["**GET /me**", "Perfil del usuario autenticado", "JWT"],
        ["**GET /patients**", "Lista de pacientes del médico", "Solo rol doctor (RBAC)"],
        ["**GET /patients/{id}**", "Expediente clínico", "RBAC por doctor_id"],
        ["**POST /studies**", "Sube ECG y crea estudio", "Dispara inferencia con IA"],
        ["**GET /studies/{id}**", "Detalle con predicción y anomalías", "—"],
        ["**POST /studies/{id}/validate**", "Validación HITL", "authorize / deny / correct"],
        ["**GET /medications**", "Catálogo oficial (solo lectura)", "Cuadro Básico"],
        ["**POST /prescriptions**", "Crea receta (borrador)", "Solo claves del catálogo"],
        ["**POST /prescriptions/{id}/sign**", "Firma y emite la receta", "Segunda contraseña (NOM-024)"],
    ],
    widths=[4.5, 5, 4],
)

h2("6.4 Ciclo de vida de un estudio vía la API")
para("La secuencia que ejercita la API de extremo a extremo empieza con la autenticación en "
     "POST /auth/login. El cliente sube después el ECG a POST /studies, lo que dispara la inferencia, y "
     "consulta el detalle en GET /studies/{id}, que ya incluye la predicción y sus anomalías. El médico "
     "decide en POST /studies/{id}/validate y, si procede, crea la receta en POST /prescriptions y la "
     "firma en POST /prescriptions/{id}/sign. Cada paso relevante queda registrado en la bitácora de "
     "auditoría.")

h2("6.5 Contrato con el microservicio de IA")
para("El backend consume el microservicio por la red interna con una clave de servicio. El endpoint "
     "principal es POST /predict, que recibe la imagen en una petición multipart. Su respuesta correcta "
     "tiene la forma siguiente, aquí abreviada.")
code('''{
  "model_version": "1.0.0",
  "predicted_class": "MI",
  "confidence": { "MI": 0.594, "HB": 0.313, "Normal": 0.082, "PMI": 0.011 },
  "anomalies": [
    { "lead": "aVR", "label": "Desnivel ST", "z": -7.73, "bbox": [400, 0, 400, 276] }
  ],
  "quality": { "is_ecg": true, "n_valid_leads": 13 },
  "processing_ms": 322.6
}''')
para("El campo predicted_class toma uno de los cuatro valores posibles y corresponde siempre al máximo "
     "de confidence, cuyas cuatro clases suman aproximadamente uno. Si la señal no es un "
     "electrocardiograma plausible, la compuerta de validez hace que el servicio responda 422 en vez de "
     "emitir un prediagnóstico sin fundamento. Las anomalías incluyen un recuadro en coordenadas de "
     "píxel sobre la imagen recibida, que el frontend escala al mostrarla, y la versión del modelo viaja "
     "en cada respuesta y se persiste junto con la predicción para dejar trazabilidad.")

h2("6.6 Manejo de errores")
para("El servicio de IA y el backend responden cada uno con un cuerpo de error uniforme. Los códigos "
     "HTTP tienen un significado preciso, lo que permite a los clientes reaccionar de forma específica: "
     "un 422 de la IA, por ejemplo, lleva a la pantalla de imagen no válida.")
table(
    ["Código", "Identificador", "Significado"],
    [
        ["400", "missing_image", "Falta la imagen en la petición"],
        ["401", "unauthorized", "Token ausente/ inválido o clave de servicio incorrecta"],
        ["403", "—", "Autenticado pero sin permiso (RBAC)"],
        ["413", "payload_too_large", "Imagen mayor a 15 MB"],
        ["415", "unsupported_media_type", "Formato no soportado"],
        ["422", "signal_not_detected", "La imagen no es un ECG plausible (compuerta de validez)"],
        ["503", "model_not_loaded / ia_unreachable", "Modelo no cargado o IA inaccesible"],
    ],
    widths=[1.5, 4.0, 5.5],
)

h2("6.7 Validación de entrada")
para("El backend valida cada petición antes de procesarla. Los cuerpos JSON pasan por esquemas de zod "
     "que comprueban tipos, campos obligatorios y enumeraciones, y la subida de imagen se limita a 15 MB "
     "en el middleware de multipart. Una validación fallida devuelve 422 con el detalle de los campos "
     "erróneos, de modo que ningún dato malformado avanza hacia la base de datos o la IA.")

h2("6.8 Versionado y evolución del contrato")
para("El contrato evoluciona, pero de forma gobernada. La versión de la API y la del modelo de IA "
     "viajan de forma explícita, y esta última se persiste en cada predicción para dejar trazabilidad y "
     "hacer posibles las pruebas de no regresión. Cualquier cambio sobre los contratos congelados pasa "
     "por el control de cambios, de manera que se comunica y se versiona antes de romper a los "
     "consumidores.")

h2("6.9 Ejemplos de petición y respuesta")
para("La subida de un estudio se hace por multipart e incluye la imagen; la respuesta devuelve el "
     "estudio creado con su predicción.")
code('''# Subir un ECG (médico)
POST /api/studies      Authorization: Bearer <token>
Content-Type: multipart/form-data
  patient_id=<uuid>
  image=<archivo.jpg>

# Respuesta 201
{
  "id": "…", "patient_id": "…", "status": "prediagnosticado",
  "prediction": {
    "model_version": "1.0.0", "predicted_class": "MI",
    "confidence": { "MI": 0.59, "HB": 0.31, "Normal": 0.08, "PMI": 0.01 },
    "anomalies": [ { "lead": "aVR", "label": "Desnivel ST", "z": -7.7, "bbox": [400,0,400,276] } ]
  }
}''')

para("La consulta del detalle devuelve la predicción con su explicabilidad y, si ya existe, la "
     "validación del médico, con lo que la pantalla de estudio recibe todo lo necesario en una sola "
     "petición.")
code('''# Detalle de un estudio
GET /api/studies/{id}      Authorization: Bearer <token>

# Respuesta 200 (abreviada)
{
  "id": "…", "status": "validado",
  "prediction": { "predicted_class": "MI", "confidence": { … }, "anomalies": [ … ] },
  "validation": { "action": "authorize", "final_class": "MI", "validated_at": "2026-09-03T…" }
}''')

h2("6.10 Convenciones")
para("El formato de intercambio es JSON en UTF-8, y multipart se reserva para la subida de la imagen. "
     "Las fechas siguen el formato ISO-8601 con zona horaria, coherente con el tipo usado en la base de "
     "datos. Las entidades de negocio se identifican por UUID, de modo que no puedan enumerarse. Las "
     "rutas nombran los recursos en plural y las acciones que no encajan en el modelo CRUD aparecen como "
     "subrecursos. Los errores comparten un cuerpo uniforme con código HTTP significativo y, en las "
     "validaciones, el detalle campo por campo.")

h2("6.11 Seguridad de la API")
para("Toda la API viaja sobre HTTPS con TLS 1.2 o superior. Cada petición protegida exige un token "
     "válido y la autorización por rol se comprueba de forma consistente. El intercambio de recursos "
     "entre orígenes se habilita sólo para el frontend web y la aplicación móvil, y los puntos sensibles "
     "—inicio de sesión, verificación del código temporal y firma— tienen límites de tasa para frenar la "
     "fuerza bruta. La superficie de la IA no es pública: sólo el backend la alcanza por la red interna "
     "con su clave de servicio.")

h2("6.12 Salud y disponibilidad")
para("La API expone un endpoint de salud que informa de su estado y de la conectividad con el "
     "microservicio de IA, para que el balanceador y la orquestación de la nube decidan si una réplica "
     "puede recibir tráfico. Junto con el despliegue en varias réplicas, ese mecanismo sostiene el "
     "objetivo de disponibilidad y hace posible la degradación controlada cuando la IA no responde.")

h2("6.13 Autorización por rol")
para("La autorización se resuelve por rol y por propiedad del recurso. La matriz siguiente resume el "
     "acceso a las operaciones principales.")
table(
    ["Operación", "Paciente", "Médico"],
    [
        ["Subir estudio (POST /studies)", "Sí (su expediente)", "Sí (sus pacientes)"],
        ["Ver estudio (GET /studies/{id})", "Sólo el propio", "Sólo de sus pacientes"],
        ["Validar (POST /studies/{id}/validate)", "No", "Sí (HITL)"],
        ["Crear/firmar receta", "No", "Sí (cédula verificada)"],
        ["Listar pacientes", "No", "Sí (los suyos)"],
    ],
    widths=[5.0, 3.0, 3.0],
)

h2("6.14 Idempotencia y reintentos")
para("Los clientes reintentan ante errores de red sin efectos indeseados: la creación de estudios está "
     "diseñada para no duplicar registros y las operaciones de lectura son idempotentes por naturaleza. "
     "Cuando la IA resulta inalcanzable y la API devuelve 503, el cliente reintenta la subida más tarde y "
     "el estudio queda en un estado desde el que la inferencia puede completarse sin perder la imagen ya "
     "cargada. Esa previsibilidad ante fallos transitorios forma parte del contrato implícito de la API.")

h2("6.15 Documentación viva y mocks")
para("El contrato OpenAPI es un artefacto ejecutable además de documentación. A partir de él se generan "
     "simulaciones que devuelven respuestas realistas, lo que permitió al frontend desarrollar y probar "
     "la interfaz antes de que existiera el backend, y a éste validar su cliente de IA antes de desplegar "
     "el modelo. Mantener el contrato vivo alinea a las tres líneas de trabajo y reduce los errores de "
     "integración, porque cuando el código y el contrato divergen las pruebas lo detectan.")

h2("6.16 Ejemplo de cuerpo de error")
para("Los errores llevan un cuerpo uniforme y un código HTTP con significado. Cuando la compuerta de "
     "validez rechaza una imagen que no es un electrocardiograma, la respuesta 422 indica la causa para "
     "que la interfaz muestre la pantalla adecuada.")
code('''// 422 — la imagen no es un ECG plausible
{
  "error": "signal_not_detected",
  "message": "La imagen no parece ser un ECG válido.",
  "detail": "few_valid_leads, low_signal_amplitude"
}

// 422 — validación de datos del backend
{
  "message": "Datos inválidos.",
  "errors": { "action": ["Invalid enum value"] }
}''')

# =====================================================================
# 7. BACKEND
# =====================================================================
page_break()
h1(7, "Backend")
para("El backend orquesta el sistema y es su única frontera de confianza. Es el componente con el que "
     "hablan los clientes web y móvil, y el único que lee y escribe en la base de datos, accede al "
     "almacenamiento de imágenes o invoca al microservicio de IA. Concentra la lógica de negocio y de "
     "seguridad: autentica y autoriza, recibe y almacena las imágenes de ECG, coordina la inferencia, "
     "persiste los resultados, gestiona la validación médica y la emisión de recetas, y escribe la "
     "bitácora de auditoría.")
para("Está implementado en Node.js con Express y TypeScript sobre PostgreSQL, decisión justificada en "
     "el apartado 4.3 y registrada en ADR-006, y cumple el contrato OpenAPI congelado. Todo el código "
     "que aparece en este capítulo procede del sistema real.")

h2("7.1 Responsabilidades del backend")
para("El backend asume seis responsabilidades. Valida la identidad del usuario y aplica control de "
     "acceso por rol en cada petición. Recibe la imagen del ECG, la almacena y orquesta su inferencia. "
     "Llama al microservicio de predicción, interpreta su respuesta —incluido el 422 de imagen "
     "inválida— y persiste el resultado.")
para("Registra además la decisión del médico y su trazabilidad, crea recetas estructuradas contra el "
     "catálogo oficial y gestiona su firma electrónica, y sostiene el cumplimiento normativo mediante el "
     "cifrado de datos sensibles, la gestión de secretos y una bitácora de auditoría inmutable.")

h2("7.2 Estructura interna y módulos")
para("El backend se organiza por responsabilidad, con separación clara entre el ruteo por dominio, los "
     "servicios de integración, la persistencia, la autenticación y los middlewares transversales.")
table(
    ["Módulo", "Responsabilidad"],
    [
        ["**routes/**", "Endpoints por dominio: auth, me, patients, studies, medications, prescriptions"],
        ["**services/iaClient**", "Orquesta la IA: reenvía la imagen a POST {IA_URL}/predict"],
        ["**store/**", "Persistencia (demo en memoria; PostgreSQL en producción)"],
        ["**auth/**", "JWT (emisión/validación) y hashing de contraseñas (scrypt)"],
        ["**middleware/**", "Autenticación y control de acceso por rol (RBAC)"],
        ["**config.ts**", "Configuración por variables de entorno (con defaults de desarrollo)"],
        ["**types.ts**", "Tipos del dominio, alineados con el contrato OpenAPI"],
    ],
    widths=[3, 8],
)
image("diag-backend.png", 16.6, "Backend: módulos, ciclo de vida de una petición y dependencias externas.")
para("El ensamblado de la aplicación monta los enrutadores bajo el prefijo /api, habilita el "
     "intercambio entre orígenes y el análisis de JSON, y expone un endpoint de salud que comprueba "
     "además la conectividad con la IA.")
code('''export function createApp() {
  const app = express();
  app.use(cors());
  app.use(express.json({ limit: "2mb" }));

  app.get("/health", async (_req, res) => {
    res.json({ status: "ok", ia_connected: await iaHealth() });
  });

  app.use("/api", authRouter);
  app.use("/api", meRouter);
  app.use("/api", patientsRouter);
  app.use("/api", studiesRouter);
  app.use("/api", medicationsRouter);
  app.use("/api", prescriptionsRouter);
  return app;
}''')

para("El punto de entrada del proceso arranca el servidor en el puerto configurado y el resto de la "
     "aplicación se compone a partir de createApp. Esa separación simplifica las pruebas, porque la "
     "aplicación puede instanciarse sin abrir ningún puerto.")
code('''// server.ts
import { createApp } from "./app.js";
import { config } from "./config.js";
createApp().listen(config.port, () => {
  console.log(`CardioDetect backend escuchando en :${config.port}`);
});''')

h2("7.3 Configuración por entorno")
para("La configuración sensible o dependiente del entorno se inyecta por variables de entorno, con "
     "valores por defecto sólo para el desarrollo local. Sigue así el principio de los doce factores y "
     "mantiene el repositorio sin un solo secreto: en producción los valores vienen de Azure Key Vault a "
     "través de una identidad administrada.")
table(
    ["Variable", "Propósito"],
    [
        ["PORT", "Puerto de escucha del backend"],
        ["JWT_SECRET", "Secreto de firma de los JWT (demo; en prod se valida el de Entra)"],
        ["ACCESS_TTL_SEC / REFRESH_TTL_SEC", "Vida de los tokens de acceso y de refresco"],
        ["IA_URL", "URL del microservicio de IA (p. ej. http://ia:8000 en docker-compose)"],
        ["IA_SERVICE_KEY", "Clave de servicio para autenticar la llamada a la IA (X-Service-Key)"],
    ],
    widths=[3.6, 7.4],
)

para("La configuración se lee una sola vez al arrancar y se expone como un objeto inmutable. El "
     "microservicio de IA se localiza por IA_URL, que en el entorno de docker-compose es el nombre del "
     "servicio dentro de la red interna.")
code('''export const config = {
  port: Number(process.env.PORT ?? 4000),
  jwtSecret: process.env.JWT_SECRET ?? "dev-secret-cardiodetect-change-me",
  accessTtlSec: Number(process.env.ACCESS_TTL_SEC ?? 900),          // 15 min
  refreshTtlSec: Number(process.env.REFRESH_TTL_SEC ?? 60*60*24*7), // 7 días
  iaUrl: process.env.IA_URL ?? "http://localhost:8000",
  iaServiceKey: process.env.IA_SERVICE_KEY ?? "",
};''')

h2("7.4 Modelo de dominio y tipos")
para("Los tipos del dominio viven en un único módulo, alineados con el contrato OpenAPI y con el "
     "esquema de la base de datos: User y UserAuth, Patient, Study, Prediction, Anomaly, Validation, "
     "Prescription y AuditEntry. Un estudio, por ejemplo, referencia a su paciente y guarda su estado, la "
     "predicción del modelo y la validación del médico.")
code('''export interface Study {
  id: string;
  patient_id: string;
  image_url: string;
  status: "procesando" | "prediagnosticado" | "validado" | "no_procesado";
  created_at: string;
  prediction?: Prediction | null;
  validation?: Validation | null;
}''')
para("Separar User, con los datos públicos, de UserAuth, que añade los hash de contraseña y de firma, "
     "evita filtrar credenciales: las respuestas de la API exponen sólo el primero.")
para("La predicción de la IA se modela con su versión de modelo, la confianza por clase y la lista de "
     "anomalías con su explicabilidad (feature, z-score, valor, dirección y bounding box), de modo que la "
     "web pueda dibujar cada hallazgo sobre la imagen:")
code('''export interface Anomaly {
  lead: string; label: string; feature?: string; z?: number;
  value?: number; normal_mean?: number; normal_std?: number;
  direction?: "alta" | "baja"; bbox: number[] | null;
}
export interface Prediction {
  model_version: string;
  predicted_class: EcgClass;                 // "MI" | "HB" | "PMI" | "Normal"
  confidence: Record<string, number>;
  anomalies: Anomaly[];
  quality?: { is_ecg: boolean; score: number; reasons: string[] };
}''')

h2("7.5 Contratos que implementa el backend")
para("El backend está atado a dos contratos congelados: **hacia arriba** implementa el contrato OpenAPI "
     "que consumen los clientes, y **hacia abajo** consume el contrato del microservicio de IA. Ambos son "
     "machine-readable y mockeables, lo que permitió construir y probar el backend de forma "
     "independiente. Además, el backend materializa el **esquema de datos** de docs/db/schema.sql: sus "
     "tipos y su persistencia reflejan las mismas entidades, claves y reglas de integridad.")

h2("7.6 Autenticación: JWT")
para("En la implementación actual, el login valida las credenciales y emite dos tokens: un **access "
     "token** de vida corta (15 min por defecto) y un **refresh token** de vida larga. Ambos son JWT "
     "firmados que incluyen el sujeto (id), el rol y el tipo de token, de modo que un refresh token no "
     "puede usarse como token de acceso:")
code('''export function signAccess(user: User): string {
  return jwt.sign({ sub: user.id, role: user.role, type: "access" },
    config.jwtSecret, { expiresIn: config.accessTtlSec });
}
export function verify(token: string): TokenPayload {
  return jwt.verify(token, config.jwtSecret) as TokenPayload;
}''')
para("En el **modelo objetivo de seguridad** (§7.15) el backend deja de emitir tokens de login y pasa a "
     "**validar** el JWT emitido por Azure Entra External ID (verificando firma vía JWKS, iss, aud y "
     "expiración), extrayendo el rol de los claims. La estructura interna de verificación es equivalente; "
     "cambia el emisor de confianza.")

h2("7.7 Hash de contraseñas")
para("Las contraseñas nunca se guardan en claro. El backend usa **scrypt** (de la biblioteca estándar de "
     "Node, sin dependencias externas), con una **sal aleatoria** por contraseña y comparación en tiempo "
     "constante para evitar ataques de temporización:")
code('''export function hashPassword(plain: string): string {
  const salt = randomBytes(16).toString("hex");
  const derived = scryptSync(plain, salt, 64).toString("hex");
  return `${salt}:${derived}`;
}
export function verifyPassword(plain: string, stored: string): boolean {
  const [salt, hash] = stored.split(":");
  const derived = scryptSync(plain, salt, 64);
  const hashBuf = Buffer.from(hash, "hex");
  return hashBuf.length === derived.length && timingSafeEqual(hashBuf, derived);
}''')

h2("7.8 Middleware de autenticación y RBAC")
para("La autorización se aplica de forma transversal con dos middlewares: requireAuth valida el token y "
     "carga al usuario; requireDoctor restringe una ruta al rol médico. El control de acceso es "
     "consistente en toda la API y falla de forma segura (401/403) ante tokens ausentes, inválidos o de "
     "tipo incorrecto:")
code('''export function requireAuth(req, res, next) {
  const header = req.header("authorization") ?? "";
  const token = header.startsWith("Bearer ") ? header.slice(7) : null;
  if (!token) return res.status(401).json({ message: "No autenticado." });
  try {
    const payload = verify(token);
    if (payload.type !== "access") throw new Error("wrong token type");
    const user = store.users.find((u) => u.id === payload.sub);
    if (!user) return res.status(401).json({ message: "Usuario no encontrado." });
    req.user = user;
    next();
  } catch {
    return res.status(401).json({ message: "Token inválido o expirado." });
  }
}''')

table(
    ["Contrato", "Dirección", "El backend…"],
    [
        ["OpenAPI (API REST)", "hacia los clientes", "implementa las rutas y formas de respuesta"],
        ["Contrato /predict (IA)", "hacia la IA", "consume el microservicio y traduce su salida"],
        ["Esquema de datos", "hacia la BD", "materializa entidades, claves y reglas de integridad"],
    ],
    widths=[3.0, 2.6, 5.4],
)

h2("7.9 Endpoints por dominio")
para("Los endpoints se agrupan por dominio de negocio. A continuación se describe cada grupo con su "
     "responsabilidad y sus reglas de autorización.")

h2("7.9.1 Autenticación (auth)")
para("POST /auth/login valida credenciales y devuelve los tokens; POST /auth/refresh renueva el acceso; "
     "POST /auth/logout cierra la sesión; GET /me devuelve el perfil del usuario autenticado. Cada login, "
     "exitoso o fallido, se registra en la bitácora:")
code('''authRouter.post("/auth/login", (req, res) => {
  const { email, password } = parsed.data;
  const user = store.users.find((u) => u.email.toLowerCase() === email.toLowerCase());
  if (!user || !verifyPassword(password, user.passwordHash)) {
    store.log(email, "login_failed", "auth");
    return res.status(401).json({ message: "Correo o contraseña incorrectos." });
  }
  store.log(user.email, "login", "auth");
  res.json({ access_token: signAccess(user), refresh_token: signRefresh(user),
    token_type: "Bearer", expires_in: config.accessTtlSec, user: publicUser(user) });
});''')

para("POST /auth/refresh valida el refresh token (rechazando un access token usado como refresh) y emite "
     "un nuevo par; GET /me devuelve el perfil público del usuario autenticado. El logout responde 204 "
     "sin cuerpo:")
code('''authRouter.post("/auth/refresh", (req, res) => {
  const token = req.body?.refresh_token;
  if (!token) return res.status(401).json({ message: "Falta refresh_token." });
  try {
    const payload = verify(token);
    if (payload.type !== "refresh") throw new Error("bad type");
    const user = store.users.find((u) => u.id === payload.sub);
    if (!user) throw new Error("no user");
    res.json({ access_token: signAccess(user), refresh_token: signRefresh(user),
      token_type: "Bearer", expires_in: config.accessTtlSec, user: publicUser(user) });
  } catch { res.status(401).json({ message: "Refresh token inválido." }); }
});
authRouter.get("/me", requireAuth, (req, res) => res.json(publicUser(req.user!)));''')

h2("7.9.2 Pacientes y expediente (patients)")
para("GET /patients lista los pacientes del médico autenticado; GET /patients/{id} devuelve el "
     "expediente clínico. Ambas rutas exigen rol médico y aplican RBAC por doctor_id: un médico sólo "
     "accede a pacientes cuyo doctor_id coincide con su identidad. El expediente incluye antecedentes, "
     "alergias y el historial de estudios, y es la base para las notas clínicas por paciente.")
para("El expediente permite además **notas clínicas** visibles sólo desde el portal del médico, que "
     "registran de forma automática el médico autor, la fecha y la hora, de modo que cada anotación sea "
     "trazable y no repudiable dentro del historial del paciente.")
para("El listado de pacientes se restringe siempre a los del médico autenticado; no existe forma de "
     "enumerar pacientes ajenos, ni siquiera conociendo sus identificadores:")
code('''patientsRouter.get("/patients", requireAuth, requireDoctor, (req, res) => {
  res.json(store.patientsOf(req.user!.id));   // sólo los pacientes del médico
});
patientsRouter.get("/patients/:id", requireAuth, requireDoctor, (req, res) => {
  const p = store.patients.find((x) => x.id === req.params.id);
  if (!p || p.doctor_id !== req.user!.id)
    return res.status(403).json({ message: "Sin acceso." });
  res.json(p);
});''')

h2("7.9.3 Estudios: subida y orquestación (studies)")
para("POST /studies es el endpoint más importante: recibe la imagen (multipart, límite 15 MB), resuelve "
     "el paciente (el propio expediente si es paciente; un patient_id válido y accesible si es médico), "
     "crea el estudio en estado procesando, llama a la IA y persiste el resultado. Si la IA responde con "
     "éxito, el estudio pasa a prediagnosticado; si falla, a no_procesado, y el error se registra:")
code('''studiesRouter.post("/studies", requireAuth, upload.single("image"), async (req, res) => {
  if (!req.file) return res.status(422).json({ message: "Falta la imagen (campo 'image')." });
  // ... resolver paciente (RBAC) ...
  const study = { id: randomUUID(), patient_id: patientId, status: "procesando", /* ... */ };
  store.studies.push(study);

  const result = await predictEcg(req.file.buffer, req.file.originalname, req.file.mimetype);
  if (result.ok) {
    study.prediction = result.prediction;
    study.status = "prediagnosticado";
  } else {
    study.status = "no_procesado";
    store.log(req.user!.email, `ia_error:${result.error}`, `study:${study.id}`);
  }
  store.log(req.user!.email, "study_created", `study:${study.id}`);
  res.status(201).json(study);
});''')
para("GET /studies/{id} devuelve el detalle con predicción y validación, verificando que quien consulta "
     "sea el médico responsable o el paciente dueño del estudio. La comprobación de acceso distingue "
     "ambos roles y falla de forma segura ante cualquier otro caso:")
code('''studiesRouter.get("/studies/:id", requireAuth, (req, res) => {
  const s = store.studies.find((x) => x.id === req.params.id);
  if (!s) return res.status(404).json({ message: "Estudio no encontrado." });
  const patient = store.patients.find((p) => p.id === s.patient_id);
  const isDoctor = req.user!.role === "doctor" && patient?.doctor_id === req.user!.id;
  const isOwner  = req.user!.role === "patient" && patient?.user_id === req.user!.id;
  if (!isDoctor && !isOwner)
    return res.status(403).json({ message: "Sin acceso a este estudio." });
  res.json(s);
});''')

h2("7.9.4 Validación HITL (studies/validate)")
para("POST /studies/{id}/validate registra la decisión clínica. Exige rol médico y acceso al estudio; "
     "valida el cuerpo con zod (action ∈ authorize/deny/correct, corrected_class requerido al corregir); "
     "calcula la clase final; guarda la validación; marca el estudio como validado; y registra la acción. "
     "Esta es la materialización del principio Human-in-the-Loop:")
code('''const predicted = s.prediction?.predicted_class ?? "Normal";
const finalClass =
  action === "correct" ? corrected_class! :
  action === "deny"    ? "Normal" : predicted;
s.validation = { id: randomUUID(), doctor_id: req.user!.id, action,
  final_class: finalClass, note, validated_at: new Date().toISOString() };
s.status = "validado";
store.log(req.user!.email, `validate:${action}`, `study:${s.id}`);''')

h2("7.9.5 Catálogo de medicamentos (medications)")
para("GET /medications expone el Cuadro Básico de Medicamentos en modo solo lectura. Es la fuente que "
     "restringe las recetas: cada ítem recetado debe referenciar una clave existente de este catálogo, "
     "eliminando el texto libre y garantizando el cumplimiento de la NOM-024.")

h2("7.9.6 Recetas y firma (prescriptions)")
para("POST /prescriptions crea una receta en estado borrador (draft); exige rol médico, valida el "
     "paciente por RBAC y **rechaza cualquier clave de medicamento que no exista en el catálogo**, "
     "eliminando el texto libre exigido por la NOM-024:")
code('''const invalid = data.items.filter(
  (it) => !store.medications.some((m) => m.key === it.medication_key));
if (invalid.length)
  return res.status(422).json({ message: "Claves de medicamento no válidas.",
    errors: { items: invalid.map((i) => `Clave desconocida: ${i.medication_key}`) } });
const rx = { id: randomUUID(), doctor_id: req.user!.id, patient_id: data.patient_id,
  items: data.items, status: "draft", signed_at: null, created_at: new Date().toISOString() };
store.prescriptions.push(rx);''')
para("POST /prescriptions/{id}/sign firma la receta: hoy exige una **segunda "
     "credencial** (contraseña de firma, distinta de la de acceso) y cambia el estado a signed:")
code('''prescriptionsRouter.post("/prescriptions/:id/sign", requireAuth, requireDoctor, (req, res) => {
  const rx = store.prescriptions.find((r) => r.id === req.params.id);
  if (!rx) return res.status(404).json({ message: "Receta no encontrada." });
  if (rx.doctor_id !== req.user!.id)
    return res.status(403).json({ message: "Sin acceso a esta receta." });
  const pass = req.body?.signature_password;
  if (!pass || !verifyPassword(pass, req.user!.signatureHash)) {
    store.log(req.user!.email, "sign_failed", `rx:${rx.id}`);
    return res.status(401).json({ message: "Contraseña de firma incorrecta." });
  }
  rx.status = "signed"; rx.signed_at = new Date().toISOString();
  store.log(req.user!.email, "prescription_signed", `rx:${rx.id}`);
  res.json(rx);
});''')
para("En el modelo objetivo (§7.15) esta segunda credencial evoluciona a un **código TOTP de firma "
     "dedicado** (paso de autenticación reforzada), manteniendo los mismos códigos de error (401 código "
     "inválido, 423 bloqueo).")

h2("7.9.7 Notas clínicas del paciente")
para("Dentro del expediente, el portal del médico permite registrar **notas clínicas** sobre el "
     "paciente, visibles sólo para el personal médico (no para el paciente). Cada nota guarda de forma "
     "**automática** el médico autor, la fecha y la hora, de modo que quede trazada y sea no repudiable. "
     "Las notas se tratan como registros de sólo-inserción asociados al expediente, y su creación queda "
     "reflejada en la bitácora de auditoría junto con el resto de accesos al expediente.")

h2("7.10 Conexión con el microservicio de IA")
para("El backend consume la IA a través de un cliente dedicado (iaClient). Reenvía la imagen como "
     "multipart al endpoint /predict, adjunta la clave de servicio X-Service-Key cuando está configurada, "
     "y traduce la respuesta al tipo Prediction del backend. Distingue con cuidado los fallos de red "
     "(503, IA inaccesible) de los rechazos del propio servicio (por ejemplo, 422 de imagen no válida):")
code('''export async function predictEcg(buffer, filename, contentType): Promise<IaResult> {
  const form = new FormData();
  form.append("image", new Blob([new Uint8Array(buffer)], { type: contentType }), filename);
  const headers = {};
  if (config.iaServiceKey) headers["X-Service-Key"] = config.iaServiceKey;

  let res;
  try {
    res = await fetch(`${config.iaUrl}/predict`, { method: "POST", body: form, headers });
  } catch (e) {
    return { ok: false, status: 503, error: "ia_unreachable",
      message: `No se pudo contactar al servicio de IA en ${config.iaUrl}` };
  }
  const body = await res.json().catch(() => ({}));
  if (!res.ok) return { ok: false, status: res.status,
    error: body.error ?? "ia_error", message: body.message ?? "La IA rechazó la imagen." };
  return { ok: true, prediction: { /* model_version, predicted_class, confidence, anomalies... */ } };
}''')
para("La superficie de la IA es privada: el microservicio **no se expone a Internet**; sólo el backend, "
     "por la red interna y con la clave de servicio, puede invocarlo. Esto reduce la superficie de ataque "
     "y mantiene a la IA como una dependencia interna sin estado. El backend además sondea la salud de la "
     "IA para su propio healthcheck:")
code('''export async function iaHealth(): Promise<boolean> {
  try { const res = await fetch(`${config.iaUrl}/health`); return res.ok; }
  catch { return false; }
}''')

h2("7.11 Conexión con la base de datos")
para("La persistencia se abstrae tras una interfaz de almacenamiento (store). Hoy existe una "
     "implementación **en memoria** para el entorno local, que se siembra con un usuario "
     "médico especial, pacientes de ejemplo, un estudio ya prediagnosticado (para probar el HITL) y un "
     "subconjunto del Cuadro Básico. En producción esta interfaz se sustituye por **PostgreSQL** "
     "implementando el esquema de docs/db/schema.sql, sin cambiar la lógica de las rutas:")
code('''class Store {
  users: UserAuth[] = [];
  patients: Patient[] = [];
  studies: Study[] = [];
  medications: Medication[] = [];
  prescriptions: Prescription[] = [];
  audit: AuditEntry[] = [];

  log(actor, action, entity) {
    this.audit.push({ actor, action, entity, at: new Date().toISOString() });
  }
  patientsOf(doctorId) { return this.patients.filter((p) => p.doctor_id === doctorId); }
  patientByUser(userId) { return this.patients.find((p) => p.user_id === userId); }
}''')
para("La separación entre la lógica de dominio y la persistencia es lo que permite sustituir el "
     "almacén en memoria por PostgreSQL sin tocar las rutas, y —si algún día hiciera falta— reimplementar "
     "el backend completo detrás del mismo contrato, sin afectar al frontend ni a la IA.")

para("Para la demostración, el almacén se **siembra** con un médico especial, pacientes de ejemplo, el "
     "Cuadro Básico y un estudio ya prediagnosticado que permite probar el HITL sin depender de la IA:")
code('''this.users.push({
  id: doctorId, role: "doctor", full_name: config.specialUser.fullName,
  email: config.specialUser.email,
  passwordHash: hashPassword(config.specialUser.password),
  signatureHash: hashPassword(config.specialUser.signaturePassword),
});
this.medications.push(
  { key: "0501", name: "Losartán",  presentation: "Tableta 50 mg" },
  { key: "0101", name: "Ácido acetilsalicílico", presentation: "Tableta 100 mg" },
  { key: "0231", name: "Atorvastatina", presentation: "Tableta 20 mg" },
);''')

h2("7.12 Conexión con el almacenamiento de imágenes")
para("Las imágenes de ECG son binarios pesados y no se guardan en la base de datos relacional, sino en "
     "**Blob Storage**; la base de datos sólo persiste su URL (image_blob_url). El acceso a las imágenes "
     "se hace **a través del backend** o mediante **URLs firmadas de corta duración (SAS)**, sin URLs "
     "públicas permanentes, de modo que una imagen clínica nunca queda expuesta de forma abierta.")

h2("7.13 Orquestación del flujo HITL")
para("El backend coordina el recorrido completo de un estudio: recibe y almacena la imagen, invoca a la "
     "IA, persiste la predicción con su versión de modelo, expone el detalle con explicabilidad al "
     "médico, registra su decisión y, si procede, encadena la receta. En cada transición actualiza el "
     "estado del estudio (procesando → prediagnosticado → validado; o no_procesado ante fallo) y escribe "
     "en la bitácora. Si la IA no está disponible, el estudio no se pierde: queda en un estado que "
     "permite reintentar la inferencia más tarde.")

table(
    ["Paso", "Acción del backend", "Estado / registro"],
    [
        ["1", "Recibe y valida la imagen (≤ 15 MB); resuelve el paciente (RBAC)", "crea estudio: procesando"],
        ["2", "Almacena la imagen en Blob", "image_blob_url"],
        ["3", "Llama a POST /predict (X-Service-Key)", "—"],
        ["4", "Persiste la predicción (o mapea 422 / 503)", "prediagnosticado / no_procesado"],
        ["5", "El médico decide (authorize/deny/correct)", "validado + audit_log"],
        ["6", "Opcional: crea y firma la receta", "signed + audit_log"],
    ],
    widths=[1.0, 6.2, 3.8],
)

h2("7.14 Manejo de errores del backend")
para("El backend responde con cuerpos uniformes y códigos HTTP significativos. Las validaciones de "
     "entrada devuelven 422 con el detalle de los campos; la ausencia o invalidez de token, 401; la "
     "falta de permiso, 403; los recursos inexistentes, 404. Los errores de la IA se propagan con su "
     "código (por ejemplo, 422 de imagen inválida se mapea a la pantalla de error de estudio; 503 si la "
     "IA es inaccesible). Este manejo consistente permite a los clientes reaccionar de forma específica y "
     "predecible.")

h2("7.15 Modelo de seguridad")
para("El grado de seguridad global del proyecto se definió como **Reforzado (orientado a NOM-024)**. El "
     "backend es el punto donde se concentran la mayoría de estos controles. El modelo combina identidad "
     "federada con MFA, una firma de recetas con segundo factor dedicado, verificación de cédula "
     "profesional y controles transversales de cifrado, RBAC y auditoría.")

h2("7.15.1 Identidad y MFA (login)")
para("El login se delega a **Azure Entra External ID** (CIAM) para ambos roles, con **MFA obligatoria** "
     "por app autenticadora TOTP (RFC 6238). El protocolo es OpenID Connect / OAuth 2.0 con Authorization "
     "Code + PKCE desde web y móvil, de modo que el cliente nunca maneja la contraseña contra el backend. "
     "El backend **no emite** tokens de login: valida el JWT de acceso emitido por Entra (firma vía JWKS, "
     "iss, aud, expiración) y extrae el rol. Los roles son patient, doctor y admin.")

h2("7.15.2 Firma de recetas (NOM-024)")
para("La firma de una receta exige un **segundo factor dedicado y separado** del MFA de login: un "
     "**TOTP de firma** que el médico registra como una entrada independiente en su app autenticadora. "
     "Al firmar, el médico re-ingresa el código; el backend valida el TOTP (ventana ±1, anti-replay), "
     "comprueba que la **cédula esté verificada** y aplica **bloqueo temporal** tras varios intentos "
     "fallidos (423 Locked). El **no repudio** se logra ligando la firma a doctor_id + cédula + hash del "
     "contenido de la receta + timestamp, todo escrito en la bitácora append-only. El secreto TOTP se "
     "almacena **cifrado** (Key Vault), nunca en claro.")

para("El TOTP de firma se implementa con una librería estándar (RFC 6238), sin credenciales externas. "
     "El enrolamiento genera un secreto que el médico registra escaneando un QR; la verificación al "
     "firmar comprueba el código con ventana ±1 y anti-replay:")
code('''import { authenticator } from "otplib";
// 1) Enrolamiento (una vez, al habilitar la firma del médico)
const secret = authenticator.generateSecret();       // guardar CIFRADO (Key Vault)
const uri = authenticator.keyuri(medico.email, "CardioDetect (Firma)", secret);
// el médico escanea el QR de `uri` en su app autenticadora

// 2) Al firmar (POST /prescriptions/{id}/sign)
const ok = authenticator.verify({ token: req.body.signature_totp, secret });
// ok === true -> registrar firma (doctor + cédula + hash receta + timestamp) en audit_log''')

h2("7.15.3 Verificación de cédula profesional")
para("La cédula profesional se verifica **manualmente por un administrador**: el médico la captura al "
     "darse de alta (estado pendiente), un usuario con rol admin la revisa (consulta al Registro Nacional "
     "de Profesionistas / SEP) y la marca verificada, registrando quién y cuándo. **Regla dura:** sólo "
     "médicos con la cédula verificada pueden firmar recetas. Toda verificación queda en la bitácora.")

h2("7.15.4 RBAC y aislamiento de datos")
para("El control de acceso por rol es estricto: patient, doctor y admin, con aislamiento por doctor_id y "
     "autorización a nivel de recurso. Un paciente sólo ve lo suyo; un médico sólo accede a sus "
     "pacientes; el admin gobierna la verificación de cédulas. Este aislamiento se aplica en cada "
     "endpoint y está anclado además en el modelo de datos.")

h2("7.15.5 Cifrado y gestión de secretos")
para("El cifrado en tránsito emplea TLS 1.2 o superior en todos los extremos, con HSTS y redirección "
     "forzosa de HTTP a HTTPS. Los datos personales de los pacientes y el contenido de las recetas se "
     "cifran además en la capa de aplicación con al menos 128 bits —se recomienda AES-256-GCM— y las "
     "claves se custodian en Azure Key Vault; PostgreSQL y el almacenamiento de objetos añaden su propio "
     "cifrado en reposo.")
para("Key Vault guarda también los secretos temporales de firma, la clave de servicio de la IA y las "
     "cadenas de conexión, a los que se accede mediante una identidad administrada. El repositorio no "
     "contiene ningún secreto: sólo el archivo de ejemplo con los nombres de las variables.")

h2("7.15.6 Controles transversales y anti-abuso")
para("Los controles recomendados por OWASP se aplican de forma transversal: validación de entrada, "
     "prevención de inyección, control de acceso, cabeceras de seguridad y auditoría de dependencias en "
     "la integración continua para descartar vulnerabilidades conocidas. Contra el abuso hay límites de "
     "tasa y protección de fuerza bruta en el inicio de sesión, la verificación del código temporal y la "
     "firma.")
para("La superficie de la IA queda fuera del alcance público, protegida por su clave de servicio y sin "
     "guardar estado. Las imágenes de ECG se sirven a través del backend o mediante enlaces firmados de "
     "corta duración, nunca con URL públicas permanentes.")

h2("7.16 Bitácora de auditoría")
para("El backend escribe en la bitácora append-only cada acción crítica: login (y login fallido), "
     "cambios de MFA, verificación de cédula, validaciones HITL, creación y firma de recetas, y accesos a "
     "expedientes. La bitácora es inmutable (sólo inserciones) y liga cada evento a su actor, momento y "
     "recurso, sosteniendo tanto la trazabilidad clínica como los requisitos de cumplimiento. El registro "
     "es una operación de una sola línea, invocada desde cada punto sensible del código:")
code('''log(actor: string, action: string, entity: string) {
  this.audit.push({ actor, action, entity, at: new Date().toISOString() });
}
// ejemplos de uso a lo largo del backend:
store.log(user.email, "login", "auth");
store.log(req.user!.email, `validate:${action}`, `study:${s.id}`);
store.log(req.user!.email, "prescription_signed", `rx:${rx.id}`);''')

h2("7.17 Pruebas del backend")
para("El backend se desarrolla con TDD y BDD. Las pruebas unitarias y de contrato (Vitest + supertest) "
     "verifican cada ruta —autenticación, RBAC, subida y orquestación, validación HITL, recetas y "
     "firma— y los escenarios de negocio se especifican en Gherkin y se ejecutan con Cucumber. Entre las "
     "pruebas mínimas de seguridad: el login exige MFA; el backend rechaza JWT inválido/expirado/aud "
     "incorrecto; la firma con TOTP correcto marca signed, la incorrecta responde 401 y N fallos 423; un "
     "médico sin cédula verificada no puede firmar (403); y el RBAC impide accesos cruzados.")
para("Los escenarios de negocio se describen en Gherkin, legibles por todo el equipo, y se ejecutan con "
     "Cucumber contra la API real; por ejemplo, la validación HITL:")
code('''Característica: Validación clínica (HITL)
  Escenario: El médico autoriza un prediagnóstico
    Dado que existe un estudio prediagnosticado como "MI"
    Cuando el médico envía la acción "authorize"
    Entonces el estudio queda "validado" con clase final "MI"
    Y la decisión se registra en la bitácora de auditoría''')

h2("7.18 Despliegue del backend")
para("El backend se empaqueta como imagen Docker y se despliega en **Azure App Service**, con al menos "
     "dos réplicas tras el balanceador para evitar un punto único de fallo y con autoescalado por carga. "
     "El despliegue forma parte del pipeline de CI/CD (GitHub Actions) y está condicionado (gated): sólo "
     "se promueve tras pruebas en verde. La configuración y los secretos provienen de Key Vault vía "
     "Managed Identity.")
table(
    ["Aspecto de despliegue", "Configuración"],
    [
        ["Plataforma", "Azure App Service (contenedor Docker)"],
        ["Réplicas", "≥ 2, con autoescalado por CPU / cola HTTP"],
        ["Secretos", "Key Vault vía Managed Identity (cero en el repo)"],
        ["Pipeline", "GitHub Actions: lint + pruebas + build + deploy gated"],
        ["Salud", "/health con sonda a la IA para el balanceador"],
    ],
    widths=[3.6, 7.4],
)

h2("7.19 Validación de entrada con zod")
para("Cada cuerpo de petición se valida con un esquema **zod** antes de tocar la lógica de negocio, lo "
     "que rechaza datos malformados con un 422 y un detalle por campo. Por ejemplo, la validación HITL y "
     "la receta declaran sus esquemas de forma explícita:")
code('''const validateSchema = z.object({
  action: z.enum(["authorize", "deny", "correct"]),
  corrected_class: z.enum(["MI", "HB", "PMI", "Normal"]).optional(),
  note: z.string().optional(),
});
const itemSchema = z.object({
  medication_key: z.string(), dose: z.string(), frequency: z.string(),
  route: z.string(), duration: z.string(),
});
const prescriptionSchema = z.object({
  patient_id: z.string(), study_id: z.string().nullable().optional(),
  general_instructions: z.string().optional(), items: z.array(itemSchema).min(1),
});''')
para("La validación por esquema es una defensa de primera línea contra entradas inválidas o maliciosas "
     "(parte de los controles OWASP): ningún dato llega a la base de datos ni a la IA sin haber sido "
     "verificado en forma y tipo.")

h2("7.20 CORS, cabeceras y anti-abuso")
para("El backend habilita CORS de forma controlada para permitir el consumo desde el frontend web y la "
     "app móvil, y aplica cabeceras de seguridad (HSTS, política de no exponer detalles internos en los "
     "errores). Contra el abuso, se aplica **rate limiting** y protección de fuerza bruta en los puntos "
     "sensibles —login, verificación TOTP y firma— de modo que un atacante no pueda probar credenciales o "
     "códigos de forma masiva. El límite de tamaño de la imagen (15 MB) y del cuerpo JSON (2 MB) acota "
     "además el riesgo de agotamiento de recursos.")

h2("7.21 Paginación y convenciones de la API")
para("Las respuestas del backend siguen convenciones uniformes: JSON en UTF-8, marcas de tiempo en "
     "formato ISO-8601 con zona, identificadores UUID, y códigos HTTP con significado preciso. Los "
     "listados que pueden crecer (estudios de un paciente, entradas de auditoría) se ordenan por fecha "
     "descendente y se paginan, evitando devolver conjuntos ilimitados. Los recursos se nombran en plural "
     "y las acciones no-CRUD se expresan como subrecursos (por ejemplo, /studies/{id}/validate).")

h2("7.22 Observabilidad y salud")
para("El backend expone /health, que informa su estado y la conectividad con la IA, para que la "
     "orquestación de la nube pueda decidir si una réplica está lista para recibir tráfico. En "
     "producción, los logs, métricas y trazas se centralizan en Application Insights; se vigilan la tasa "
     "de errores, la latencia de las rutas y el tiempo de las llamadas a la IA. La bitácora de auditoría "
     "aporta, además, una traza funcional del ciclo de vida de cada estudio y receta.")

para("El endpoint de salud combina el estado propio con la sonda a la IA, de modo que el balanceador "
     "sólo enrute tráfico a réplicas realmente operativas:")
code('''app.get("/health", async (_req, res) => {
  res.json({ status: "ok", ia_connected: await iaHealth() });
});''')

h2("7.23 Migraciones y persistencia en producción")
para("En producción, la interfaz de almacenamiento se implementa con **PostgreSQL** mediante migraciones "
     "que materializan el esquema congelado (docs/db/schema.sql). Las entidades de negocio usan UUID como "
     "clave primaria y las claves foráneas fijan la integridad referencial; por ejemplo, la tabla de "
     "estudios se ancla al paciente y arrastra su borrado:")
code('''CREATE TABLE studies (
    id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id     UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    image_blob_url TEXT NOT NULL,
    status         study_status NOT NULL DEFAULT 'procesando',
    created_at     TIMESTAMPTZ  NOT NULL DEFAULT now()
);
CREATE INDEX idx_studies_patient ON studies(patient_id, created_at DESC);''')
para("La equivalencia por contrato garantiza que este cambio de persistencia (de memoria a PostgreSQL) "
     "sea transparente para los clientes: mismas rutas, mismas formas de respuesta, "
     "mismas reglas.")

h2("7.24 Ejemplo de flujo completo")
para("El siguiente ejemplo ilustra el ciclo de un estudio contra el backend, desde el login hasta la "
     "validación, tal como lo ejercitan las pruebas de extremo a extremo:")
code('''# 1) Login -> token
curl -s -X POST $API/api/auth/login -H "Content-Type: application/json" \\
  -d '{"email":"diego@cardiodetect.local","password":"CardioDetect2026!"}'

# 2) Subir un ECG (dispara la IA) -> estudio prediagnosticado
curl -s -X POST $API/api/studies -H "Authorization: Bearer $TOKEN" \\
  -F "patient_id=$PID" -F "image=@ecg.jpg"

# 3) Validar (HITL)
curl -s -X POST $API/api/studies/$SID/validate -H "Authorization: Bearer $TOKEN" \\
  -H "Content-Type: application/json" -d '{"action":"authorize"}' ''')

h2("7.25 Estado de implementación")
para("El backend está implementado en **Node/Express/TypeScript**, implementa el contrato OpenAPI y se "
     "verificó de extremo a extremo con la IA real: subir un ECG desde la web → backend → IA → "
     "prediagnóstico (por ejemplo, MI 0.92) → validación HITL. Cuenta con pruebas TDD (Vitest/supertest) "
     "y BDD (Cucumber/Gherkin) y con un entorno local por docker-compose. **Pendiente para producción:** "
     "sustituir el almacén en memoria por PostgreSQL y persistir la imagen del ECG en Blob Storage.")

h2("7.26 Ruta a producción")
para("El camino a producción del backend actual consiste en endurecerlo, no en reescribirlo: aplicar "
     "las **migraciones del esquema** sobre PostgreSQL, **persistir las imágenes** en Blob Storage con "
     "acceso firmado, sustituir el login propio por la **validación del JWT de Entra**, añadir los "
     "módulos de enrolamiento y validación del **TOTP de firma**, el **gate de cédula** y la verificación "
     "por administrador, e incorporar límites de tasa y cabeceras de seguridad. Los cambios que esto "
     "implica sobre los contratos congelados (sustituir la contraseña de firma por signature_totp, añadir "
     "el rol admin y el 423) se gestionan por control de cambios antes de aplicarse.")

# =====================================================================
# 8. MODELO DE IA
# =====================================================================
page_break()
h1(8, "Modelo de Inteligencia Artificial")
para("El módulo de inteligencia artificial convierte la fotografía de un ECG impreso en papel en un "
     "prediagnóstico, acompañado de su confianza por clase y de la localización de las anomalías que lo "
     "sustentan. Conviene fijar desde el inicio el límite de lo que hace: el modelo no diagnostica, emite "
     "una sugerencia que el médico revisa y resuelve. Lo que sigue describe cómo se obtiene la señal a "
     "partir de la imagen, cómo se transforma en variables medibles, cómo se clasifica y con qué "
     "evidencia se validan los resultados.")

h2("8.1 Alcance y objetivo")
para("El objetivo del modelo es clasificar un ECG de 12 derivaciones en **cuatro clases** clínicas y "
     "señalar, sobre la propia imagen, las regiones anómalas que explican la predicción. Las cuatro "
     "clases son:")
table(
    ["Clase", "Significado"],
    [
        ["**MI**", "Infarto de miocardio (Myocardial Infarction)"],
        ["**HB**", "Latidos anormales (abnormal Heartbeat)"],
        ["**PMI**", "Historial de infarto (Prior / history of MI)"],
        ["**Normal**", "Sin hallazgos patológicos"],
    ],
    widths=[2, 9],
)
para("El diseño antepuso tres cualidades. La seguridad clínica, que impide emitir un diagnóstico "
     "automático y obliga a rechazar las imágenes que no son electrocardiogramas. La interpretabilidad, "
     "que permite explicar por qué se predice una clase. Y el bajo costo de cómputo, con inferencia en "
     "CPU por debajo de los cinco segundos por imagen que fija el RNF-05.")

h2("8.2 Las dos partes de la IA")
para("El módulo se divide en dos partes con prioridades distintas. La primera es el escaneo del "
     "documento: recortar y enderezar la fotografía del ECG detectando los bordes del papel, tal como "
     "haría un escáner. Se aplica sobre todo en la aplicación móvil al tomar la foto, con el escáner de "
     "documentos del propio dispositivo y OpenCV como respaldo, y su importancia crece cuando entran "
     "fotografías reales de teléfono.")
para("La segunda parte es el pipeline del modelo, que va de la señal extraída a las características, la "
     "clasificación con XGBoost y el servicio de predicción. Es la ruta crítica del proyecto, porque el "
     "contrato de predicción desbloquea al backend y a la web, y es el objeto de este capítulo.")

h2("8.3 Datos")
para("El modelo se entrena con el **ECG Images Dataset of Cardiac Patients** (Khan & Hussain, 2021, "
     "Mendeley), un conjunto de imágenes de ECG impresos con layout fijo **3×4 + ritmo** (25 mm/s, 10 "
     "mm/mV). La distribución por clase es la siguiente:")
table(
    ["Clase", "Imágenes"],
    [
        ["Normal", "285"],
        ["MI (Infarto)", "239"],
        ["HB (Latidos anormales)", "233"],
        ["PMI (Historial de infarto)", "172"],
        ["**Total**", "**≈ 929**"],
    ],
    widths=[5, 3],
)
image("nb-dataset.png", 12.0, "Distribución del dataset por clase (929 imágenes; ligero desbalance a favor de Normal).")
image("ia-input.jpg", 14.0, "Entrada del modelo: fotografía de un ECG impreso (ejemplo de clase MI del dataset).")

h2("8.4 Visión general del pipeline")
para("El pipeline transforma la imagen en un prediagnóstico a través de una cadena de etapas bien "
     "definidas. Cada etapa tiene una responsabilidad única y se puede probar de forma aislada:")
table(
    ["Etapa", "Entrada → Salida", "Herramientas"],
    [
        ["1. Extracción por capas", "Imagen → coordenadas de píxel de cada derivación", "OpenCV, NumPy"],
        ["2. Calibración física", "Píxeles → mV y segundos", "Pulso patrón / rejilla"],
        ["3. Distribución de la señal", "Señal larga: 13 derivaciones × 500 muestras", "—"],
        ["4. Extracción de features", "Señal → ~299 variables por imagen", "neurokit2, SciPy"],
        ["5. Clasificación", "Features → clase + confianza (4 clases)", "XGBoost"],
        ["6. Localización de anomalías", "Features → regiones (z-score, bbox)", "baseline Normal"],
        ["7. Compuerta de validez", "Señal → ¿es un ECG? (si no, 422)", "signal_quality"],
    ],
    widths=[3.0, 5.0, 3.0],
)

h2("8.5 Obtención de la señal: extracción por capas")
para("La primera y más delicada tarea es **recuperar la señal** (la curva del ECG) desde una imagen de "
     "papel cuadriculado con doce derivaciones dispuestas en rejilla. Esto se resuelve con un analizador "
     "**por capas** (ecg_layered_analyzer), donde cada capa detecta un elemento y prepara la siguiente:")
table(
    ["Capa", "Qué detecta"],
    [
        ["Capa 1", "Carga de la imagen del ECG"],
        ["Capa 2", "Cuadriculado (bounding box del área de trazos)"],
        ["Capa 3", "Líneas horizontales de referencia (baselines)"],
        ["Capa 4", "Divisores de fila (puntos medios entre baselines)"],
        ["Capa 5", "Bordes verticales de las 4 filas"],
        ["Capa 6", "Las 12 derivaciones estándar (layout 3×4) + fila de ritmo"],
        ["Capa 7", "Divisores verticales (columnas)"],
        ["Capa 8", "Identificación de la derivación de la fila Extra (ritmo)"],
        ["Capa 9", "Extracción de los píxeles de la señal (centroide oscuro por columna)"],
    ],
    widths=[1.6, 9.4],
)
image("ia-capas.jpg", 15.5, "Extracción por capas: detección del cuadriculado, baselines, filas, columnas y derivaciones sobre la imagen.")
para("El resultado de esta fase es, para cada derivación, la trayectoria de la curva en **coordenadas de "
     "píxel** (x, y). Todavía no hay unidades físicas: eso lo aporta la calibración.")

h2("8.6 Calibración física")
para("Un ECG estándar se imprime con dos escalas internacionales: **velocidad de papel de 25 mm/s** "
     "(eje horizontal, tiempo) y **10 mm/mV** (eje vertical, voltaje). Para fijar la escala, el trazo "
     "incluye un **pulso de calibración** con forma de torre de 10 mm de alto × 5 mm de ancho, que "
     "equivale exactamente a **1 mV × 200 ms**. El módulo de calibración (ecg_physical) detecta ese pulso "
     "y calcula los factores de conversión de píxel a milivoltios y de píxel a segundos; si no lo "
     "encuentra, recurre a la rejilla como respaldo (calibration.ok = false).")
image("ia-calibracion.jpg", 4.2, "Pulso de calibración (1 mV × 200 ms) usado para convertir píxeles a unidades físicas.")
para("Con estos factores, la trayectoria en píxeles se convierte en una señal en **milivoltios frente al "
     "tiempo en segundos**, idéntica en unidades a la que leería un cardiólogo sobre el papel. Esta "
     "conversión es la que da sentido clínico a features como la amplitud de la onda R o el desnivel del "
     "segmento ST.")

h2("8.7 Distribución de la señal")
para("Tras la calibración, la señal se organiza en un formato **largo** y homogéneo: **13 derivaciones** "
     "(las 12 estándar —I, II, III, aVR, aVL, aVF, V1–V6— más la fila de ritmo “Extra”) × **500 "
     "muestras** por derivación, con sus valores de voltaje (mV), tiempo (s) y coordenadas de píxel. "
     "Cada punto de la curva es una fila; el conjunto del dataset consolidado abarca las ~929 imágenes "
     "en este mismo formato, lo que permite tratarlas de forma uniforme.")
image("ia-waveforms.jpg", 15.5, "Señal reconstruida por derivación tras la extracción y calibración.")

h2("8.8 Extracción de features")
para("El clasificador no trabaja sobre la curva cruda, sino sobre un vector de variables que la resume. "
     "El extractor convierte cada imagen, con sus 13 derivaciones, en una sola fila de unas 299 "
     "características que pertenecen a dos familias.")
para("Las **características estadísticas** se calculan siempre y describen cada derivación por su "
     "media, desviación, rango, amplitud pico a pico y energía, entre otras. Las **características "
     "clínicas** se calculan cuando la señal lo permite y recogen la frecuencia cardiaca, el intervalo "
     "RR, las amplitudes de las ondas R, S y T y el desnivel del segmento ST; todas se apoyan en la "
     "detección de los picos R para segmentar los latidos.")
para("Cuando una derivación no permite calcular una feature clínica (por ejemplo, por baja calidad), el "
     "valor queda como NaN, que **XGBoost maneja de forma nativa** sin imputación. Además de la matriz de "
     "features, esta fase genera un **baseline** con la media y desviación de cada feature para la clase "
     "Normal, que alimentará al localizador de anomalías.")
para("El análisis exploratorio confirma que varias características clínicas separan las clases de forma "
     "visible, como el desnivel del segmento ST en V2 o la amplitud de la onda T en V5. Ese resultado "
     "respalda la elección de trabajar con características clínicas en lugar de píxeles crudos.")
image("nb-features.png", 16.0, "Distribución por clase de features clínicas clave (ST en V2, FC en II, amplitud R y onda T).")
para("Una proyección PCA en dos dimensiones muestra que, incluso reduciendo drásticamente la "
     "dimensionalidad, las clases forman agrupaciones distinguibles en el espacio de features:")
image("nb-pca.png", 11.0, "Proyección PCA (2D) del espacio de features: las clases se agrupan de forma separable.")

h2("8.9 Clasificación con XGBoost")
para("El clasificador es un **XGBoost** (gradient boosting sobre árboles) de cuatro clases. Recibe el "
     "vector de features de la imagen y produce una **probabilidad por clase**; la clase predicha es el "
     "argmax de esas probabilidades, y las cuatro probabilidades (que suman ≈ 1.0) se devuelven como la "
     "**confianza** del contrato. El modelo de producción se entrena con **pesos balanceados** "
     "(class-weight balanced) para priorizar el recall clínico, especialmente el del infarto (MI).")
code('''proba = self.model.predict_proba(X)[0]        # [P(MI), P(HB), P(PMI), P(Normal)]
idx   = int(np.argmax(proba))                  # clase predicha = mayor probabilidad
predicted_class = self.classes[idx]
confidence = { c: float(p) for c, p in zip(self.classes, proba) }''')

h2("8.10 Localización de anomalías")
para("La explicabilidad exige señalar dónde están las señales anómalas y no sólo qué clase se predice. "
     "El localizador compara las características clínicas de la imagen con la línea base de la población "
     "normal mediante una puntuación z: cuando una característica vigilada —amplitud R, onda T, complejo "
     "QRS o desnivel ST— se desvía por encima del umbral, queda marcada como anomalía en su derivación. "
     "Cada anomalía lleva una etiqueta legible, su puntuación z y el recuadro de la celda correspondiente "
     "sobre la imagen, que la web dibuja encima del trazo.")
code('''{ "lead": "aVR", "label": "Desnivel ST", "z": -7.73, "bbox": [400, 0, 400, 276] }''')
image("ia-mi-overlay.jpg", 15.5, "Localización de anomalías sobre un ECG de clase MI (regiones marcadas por z-score).")

h2("8.11 Compuerta de validez de la señal")
para("La seguridad clínica exige no emitir prediagnóstico cuando la imagen no es un electrocardiograma, "
     "sea una foto en blanco, ruido o un documento cualquiera. La compuerta de validez evalúa la señal "
     "extraída con umbrales calibrados sobre datos reales y decide si se trata de un ECG plausible antes "
     "de clasificar.")
table(
    ["Criterio", "Regla"],
    [
        ["Derivación válida", "Amplitud pico a pico ∈ [0.15, 8] mV"],
        ["¿Es un ECG?", "≥ 6 derivaciones válidas y mediana de PTP ≥ 0.30 mV"],
        ["Casos reales", "n_valid 12–13, mediana PTP 0.68–1.84 mV → aceptados"],
        ["Casos no-ECG", "planos (n_valid = 0) o ruido (PTP 0.19 mV) → rechazados"],
    ],
    widths=[3, 8],
)
para("Si la señal no supera la compuerta, el servicio responde **422 signal_not_detected** con las "
     "causas (few_valid_leads, low_signal_amplitude, no_leads_extracted), en lugar de devolver una "
     "predicción sin fundamento.")

h2("8.12 El contrato de predicción")
para("La salida del modelo se entrega con un contrato estable que el backend persiste y la web "
     "interpreta.")
code('''{
  "model_version": "1.0.0",
  "predicted_class": "MI",
  "confidence": { "MI": 0.594, "HB": 0.313, "Normal": 0.082, "PMI": 0.011 },
  "anomalies": [
    { "lead": "aVR", "label": "Desnivel ST", "z": -7.73, "bbox": [400, 0, 400, 276] }
  ],
  "calibration": { "mm_per_s": 25, "mm_per_mV": 10, "ok": true },
  "quality": { "is_ecg": true, "score": 1.0, "n_valid_leads": 13, "median_ptp_mV": 1.16, "reasons": [] },
  "processing_ms": 322.6
}''')

h2("8.13 Cómo se realiza un diagnóstico, paso a paso")
para("Reuniendo todo lo anterior, el recorrido de una imagen hasta el prediagnóstico atraviesa nueve "
     "pasos. El servicio recibe la imagen del ECG, que en el móvil llega ya recortada y enderezada por el "
     "escáner de documento. El analizador por capas detecta el cuadriculado, las filas, las columnas y "
     "las trece derivaciones, y extrae la trayectoria de cada trazo en píxeles. A continuación localiza "
     "el pulso de calibración y calcula los factores de conversión a milivoltios y a segundos, con los "
     "que la señal pasa a unidades físicas organizada en trece derivaciones de quinientas muestras.")
para("La compuerta de validez comprueba entonces que la señal sea un electrocardiograma plausible y, si "
     "no lo es, responde 422. Superada esa comprobación se calculan las 299 características que resumen "
     "la imagen en una fila, XGBoost produce la probabilidad de cada clase y la mayor constituye el "
     "prediagnóstico. El localizador marca las anomalías por puntuación z con su etiqueta y su recuadro, "
     "y el servicio devuelve el contrato completo, que el backend persiste y el médico revisa.")

h2("8.14 Entrenamiento y evaluación")
para("El clasificador se entrenó con una partición estratificada por imagen y se evaluó con "
     "validación cruzada. Esas cifras resultaron infladas: el 27 de septiembre se encontró que el "
     "conjunto de datos repite archivos, de modo que sus 927 imágenes son 490 electrocardiogramas "
     "distintos y los 239 infartos son 30 archivos copiados hasta ocho veces. La partición por imagen "
     "ponía copias de la prueba en el entrenamiento. La tabla presenta la evaluación con cada "
     "electrocardiograma una sola vez, en validación cruzada repetida 5 × 5, con la cifra anterior "
     "como referencia.")
table(
    ["Métrica", "Valor"],
    [
        ["Exactitud (CV 5 × 5, ECG distintos)", "0.903 ± 0.019"],
        ["F1-macro (CV 5 × 5)", "0.842"],
        ["Exactitud fuera de pliegue (IC 95 %)", "0.904 (0.875 a 0.927)"],
        ["Recall MI (infarto)", "0.60 (0.41 a 0.77)"],
        ["Recall Normal", "0.95"],
        ["Recall PMI", "0.81"],
        ["Recall HB", "0.95"],
        ["Exactitud publicada antes (partición por imagen)", "0.949 a 0.978"],
    ],
    widths=[6, 3],
)
image("rep-confusion-sinfuga.png", 9.5, "Matriz de confusión fuera de pliegue sobre 490 electrocardiogramas distintos.")
para("Sin copias, los errores se concentran en el latido anormal como clase de destino, y el infarto "
     "sí tiene falsos negativos: de 30 infartos distintos se reconocieron 18. Priorizar el recall fue "
     "una decisión clínica, registrada en ADR-005: es preferible una falsa alarma a dejar pasar un "
     "infarto. Los pesos balanceados no bastan con tan pocos casos; con un umbral de 0.2 para la "
     "clase MI la sensibilidad subiría a 0.83, cifra que falta confirmar con validación anidada.")

h2("8.15 Análisis de validez")
para("Unas métricas tan altas obligan a una pregunta incómoda: ¿aprende el modelo cardiología real o un "
     "atajo del conjunto de datos? La cuestión se investigó de forma empírica con experimentos de "
     "control, entrenando el clasificador con subconjuntos de características.")
table(
    ["Configuración", "Exactitud (CV)", "Interpretación"],
    [
        ["Sólo calibración", "0.333", "≈ azar (0.25): el atajo NO está en la adquisición"],
        ["Sólo nivel absoluto (52 características)", "0.771", "Ambiguo; prescindible"],
        ["Sólo morfología (247)", "0.906", "≈ modelo completo: señal diagnóstica genuina"],
        ["Modelo completo (299)", "0.903", "Referencia"],
    ],
    widths=[3.6, 2.4, 5.0],
)
image("nb-validez.png", 13.0, "Prueba de control con el modelo de junio, antes de quitar las copias; la tabla trae las cifras sin copias.")
para("De los experimentos se siguen dos conclusiones. Existe señal diagnóstica real, porque la "
     "morfología por sí sola iguala al modelo completo, y una prueba de permutación de etiquetas da "
     "p = 0.02. Y las dos configuraciones rinden igual, así que la selección de características se "
     "decidirá en el reentrenamiento; el modelo desplegado, el 1.2.0, usa las 299. Queda documentado, "
     "aun así, que el conjunto de datos es demasiado "
     "limpio comparado con las fotografías reales y que la prueba definitiva será la validación externa, "
     "registrada como riesgo R-05.")

h2("8.16 Interpretabilidad del modelo")
para("La práctica clínica exige poder explicar por qué el modelo predice una clase. Además del "
     "localizador de anomalías por puntuación z descrito en 8.10, se analizó la importancia global de las "
     "características con valores de Shapley, que atribuyen a cada variable su contribución media a la "
     "salida del modelo, desglosada por clase.")
image("nb-shap.png", 11.5, "Importancia global de features (SHAP), desglosada por clase.")
para("Entre las características más influyentes aparecen magnitudes con significado cardiológico —la "
     "amplitud de la onda T, el desnivel del segmento ST, la amplitud del complejo QRS, la frecuencia "
     "cardiaca y la variabilidad del ritmo— y no artefactos de adquisición. Poder auditar qué mira el "
     "modelo es una de las razones de peso para preferir un modelo de árboles a una red profunda.")

h2("8.17 Comparación con otras familias de modelos")
para("XGBoost se comparó con otras cinco familias sobre las mismas características y con idéntica "
     "validación cruzada: Random Forest, regresión logística, máquinas de vectores de soporte, "
     "perceptrón multicapa y k vecinos más cercanos. La comparación midió la exactitud y también el "
     "costo, en tiempo de entrenamiento, latencia de inferencia y tamaño del modelo.")
image("nb-mlcomp.png", 16.0, "Comparación de modelos de ML: exactitud por familia (izq.) y exactitud frente a costo de inferencia (der.).")
para("Random Forest alcanza una exactitud apenas superior, 0.977 frente a 0.974, pero con una latencia "
     "de inferencia bastante mayor. XGBoost se sitúa en el mejor punto de equilibrio entre exactitud y "
     "costo, que es justamente el criterio que imponen el RNF-05 y el escalado a cero. Frente al "
     "aprendizaje profundo, el clásico necesita menos datos, corre en CPU sin GPU y resulta "
     "interpretable. El aprendizaje profundo queda como trabajo futuro condicionado y, de aplicarse, "
     "sería una red convolucional unidimensional sobre la señal, no sobre los píxeles.")

h2("8.18 Robustez")
para("Para estimar la resistencia del extractor a imágenes imperfectas se sometió el pipeline a ocho "
     "tipos de degradación en cuatro severidades cada uno —iluminación, rotación, ruido y desenfoque, "
     "entre otras— con un arnés de pruebas reproducible. También se probó con electrocardiogramas reales "
     "de baja calidad descargados de repositorios abiertos, midiendo su calidad frente a la de las "
     "imágenes del conjunto de entrenamiento.")
image("nb-quality-web.png", 16.0, "Evaluación objetiva de calidad: ECG reales de la web frente a las imágenes del dataset.")
para("Sobre esas imágenes difíciles se aplica el preprocesamiento robusto, que recorta el documento, "
     "corrige su inclinación y realza el contraste antes de intentar la extracción.")
image("nb-preproc.png", 16.0, "Etapas del preprocesamiento robusto: recorte del documento, enderezado y realce de contraste.")
para("Cuando no se detecta la disposición fija de tres filas por cuatro columnas, entra en juego un "
     "extractor genérico independiente del layout, que recupera el trazo mediante el centroide de los "
     "píxeles oscuros de cada columna con una cobertura de entre el 95 % y el 100 % en las imágenes de "
     "prueba.")
image("nb-extractor.png", 15.0, "Extractor de traza genérico (layout-agnóstico) sobre ECG reales de baja calidad.")
para("Conviene dejar constancia de un límite: la fidelidad física, es decir los milivoltios calibrados "
     "sobre las doce derivaciones, depende de la disposición del ECG. En otros formatos el pipeline "
     "recurre al extractor de respaldo y pierde esa calibración. La robustez completa exige el escáner de "
     "documento y la detección automática de layout, ambos trabajo futuro.")

h2("8.19 Servicio y despliegue")
para("El modelo se sirve como microservicio de FastAPI con dos endpoints: uno de salud, que informa si "
     "el modelo está cargado, y otro de predicción, que recibe la imagen y devuelve el contrato. No "
     "persiste nada, porque el almacenamiento corresponde al backend. Se empaqueta en Docker y se "
     "despliega en Azure Container Apps con una réplica fija, se autentica con su clave de servicio por "
     "la red interna y cumple el presupuesto de latencia: con el lector de fotos actual tarda unos 3.1 "
     "segundos por imagen, por debajo de los cinco segundos del RNF-05. La versión del modelo viaja en cada respuesta y se "
     "persiste para dejar trazabilidad y permitir pruebas de no regresión.")

h2("8.20 Limitaciones y validación externa")
para("El modelo es un prototipo académico, no revisado por especialistas ni certificado como "
     "dispositivo médico. Su limitación conocida más importante es la brecha de dominio: el conjunto de "
     "entrenamiento es bastante más limpio que una fotografía tomada con teléfono. La diferencia de "
     "nitidez entre una imagen del conjunto de datos y una foto real alcanza un orden de magnitud.")
image("nb-domaingap.png", 16.0, "Brecha de dominio: imagen del dataset (limpia) frente a una fotografía real de menor calidad.")
para("Esa diferencia se traslada a la señal extraída: el trazo recuperado de la foto real resulta más "
     "ruidoso y menos fiel que el del conjunto de datos, lo que explica por qué las métricas de "
     "laboratorio no pueden extrapolarse sin más al uso real.")
image("nb-signal-gap.png", 14.0, "Señal extraída (derivación II) de ambas imágenes superpuesta: el efecto de la brecha de dominio.")
para("La ruta de validación externa quedó documentada en dos pasos. El primero es validar con "
     "fotografías reales tomadas con teléfono, apoyándose en el escáner de documento, lo que cierra el "
     "riesgo R-05. El segundo es contrastar el modelo con PTB-XL, un conjunto de señal cruda que "
     "constituye otra modalidad de dato. Ambas validaciones son condición para elevar la confianza en las "
     "métricas antes de cualquier uso que exceda el ámbito académico.")

# =====================================================================
# 9. FRONTEND (DESARROLLO)
# =====================================================================
page_break()
h1(9, "Frontend")
para("El frontend es la plataforma web del médico, la superficie donde el prediagnóstico se convierte en "
     "una decisión clínica. Los apartados siguientes describen cómo está construido: su tecnología, su "
     "estructura, el sistema de diseño, el enrutamiento, las pantallas, los componentes y las pruebas, "
     "con la justificación de cada decisión. Las figuras corresponden a los diseños de referencia que el "
     "código implementa.")

h2("9.1 Objetivos y alcance")
para("El frontend persigue tres objetivos. Pone la validación humana en el centro, dejando claro en la "
     "propia pantalla que la IA sugiere y el médico decide. Ofrece explicabilidad, mostrando dónde y por "
     "qué se predice una clase y no sólo cuál. Y mantiene una experiencia consistente, con cada pantalla "
     "resuelta también en sus estados de carga, error y vacío. Su alcance abarca el acceso, el triaje, la "
     "gestión de pacientes y expedientes, el estudio con su validación y la emisión de recetas.")

h2("9.2 Tecnología y justificación")
para("El frontend se construyó con React, Vite y TypeScript, y con un conjunto de dependencias "
     "deliberadamente mínimo. Prescindir de bibliotecas pesadas de estado o de componentes fue una "
     "decisión consciente: para el tamaño de este proyecto restan control y amplían la superficie a "
     "mantener sin un beneficio claro.")
table(
    ["Tecnología", "Rol", "Justificación"],
    [
        ["React 18", "Biblioteca de UI", "Modelo de componentes idóneo para la interfaz rica del HITL"],
        ["Vite", "Build y dev server", "Arranque y recarga en caliente rápidos; build optimizado"],
        ["TypeScript", "Lenguaje", "Tipos alineados con el contrato; menos errores en integración"],
        ["react-router-dom", "Enrutamiento SPA", "Rutas declarativas y protección de rutas por sesión"],
        ["Vitest + Testing Library", "Pruebas", "Pruebas de componentes centradas en el usuario (TDD)"],
        ["Sin lib. de estado/UI", "—", "Menos dependencias, más control; estado local con hooks"],
    ],
    widths=[2.6, 2.6, 5.8],
)

h2("9.3 Estructura del proyecto")
para("El código se organiza por responsabilidad, separando el arranque, el enrutamiento, el estado de "
     "sesión, el cliente HTTP, el tema visual, los componentes reutilizables y las páginas:")
table(
    ["Archivo", "Responsabilidad"],
    [
        ["main.tsx", "Arranque: monta Router y el proveedor de autenticación"],
        ["App.tsx", "Enrutamiento y rutas protegidas"],
        ["auth.tsx", "Contexto de sesión (usuario, login, logout)"],
        ["api.ts", "Cliente HTTP tipado (token + manejo de errores)"],
        ["theme.css", "Design tokens y clases de UI (extraídos del diseño)"],
        ["components/Layout.tsx", "Marco de la app: barra lateral + cabecera"],
        ["components/ClassBadge.tsx", "Etiqueta de clase de ECG (MI/HB/PMI/Normal)"],
        ["components/SignalChart.tsx", "Mini-gráfica SVG de una señal (mV vs s)"],
        ["pages/*.tsx", "Login, Dashboard, Patients, Record, Study"],
    ],
    widths=[3.4, 7.6],
)

h2("9.4 Sistema de diseño en código")
para("Los design tokens —colores, radios, sombras y tipografía— se extrajeron de los diseños SVG y "
     "viven en theme.css como variables CSS, lo que mantiene la fidelidad con el maquetado y la "
     "consistencia en toda la aplicación. El color codifica gravedad clínica: rojo para el infarto y las "
     "urgencias, verde para lo normal y ámbar para los casos intermedios.")
code(''':root {
  --navy: #14233A;  --blue: #2F6BED;  --green: #16A34A;
  --red: #E5484D;   --amber: #F59E0B; --bg: #F3F6FB;
  --radius: 12px;   --shadow: 0 2px 8px rgba(20,35,58,0.06);
}
.badge-MI     { background: var(--red-soft);   color: var(--red); }
.badge-Normal { background: var(--green-soft); color: var(--green); }''')
para("Sobre estos tokens se definen clases reutilizables (.card, .btn, .input, .badge, .alert) que dan un "
     "lenguaje visual uniforme sin necesidad de una librería de componentes externa.")

h2("9.5 Arranque y composición")
para("El punto de entrada compone la aplicación envolviéndola en el enrutador y el proveedor de "
     "autenticación, de modo que cualquier pantalla pueda leer la sesión y navegar:")
code('''ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <App />
      </AuthProvider>
    </BrowserRouter>
  </React.StrictMode>,
);''')

h2("9.6 Enrutamiento y rutas protegidas")
para("El enrutamiento es declarativo. Un componente Protected envuelve las rutas privadas: si la sesión "
     "aún carga muestra un indicador, si no hay usuario redirige a /login, y si hay usuario renderiza la "
     "pantalla dentro del Layout. Así, ninguna vista clínica es accesible sin sesión:")
code('''function Protected({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <div>Cargando…</div>;
  if (!user)  return <Navigate to="/login" replace />;
  return <Layout>{children}</Layout>;
}
// Rutas
<Route path="/login" element={<Login />} />
<Route path="/" element={<Protected><Dashboard /></Protected>} />
<Route path="/pacientes/:id" element={<Protected><Record /></Protected>} />
<Route path="/estudios/:id"  element={<Protected><Study /></Protected>} />''')

h2("9.7 Marco de la aplicación (Layout)")
para("Todas las pantallas privadas comparten un Layout con barra lateral de navegación (Panel, "
     "Pacientes) y una cabecera con el nombre del médico y el botón de salir. La navegación resalta la "
     "sección activa, dando orientación constante:")
image("fe-dashboard.png", 16.0, "Panel/triaje del médico: KPIs y pacientes recientes (diseño de referencia).")

h2("9.8 Acceso (Login)")
para("La pantalla de login es la puerta de entrada. Presenta el propósito del producto a la izquierda y "
     "el formulario a la derecha. El formulario usa validación nativa del navegador (campos required, "
     "type=email), deshabilita el botón mientras envía, y muestra un mensaje de error accesible "
     "(role=\"alert\") ante credenciales inválidas:")
image("fe-login.png", 15.5, "Acceso del especialista (01-login).")
code('''async function submit(e) {
  e.preventDefault();
  setError(""); setBusy(true);
  try {
    await login(email, password);
    nav("/");
  } catch (err) {
    setError(err.status === 401 ? "Correo o contraseña incorrectos."
                                : "No se pudo iniciar sesión.");
  } finally { setBusy(false); }
}''')

h2("9.9 Panel (Dashboard)")
para("El panel resume la actividad clínica con tarjetas de indicadores (pacientes, casos con hallazgo "
     "MI, estudios recientes) y una tabla de pacientes recientes con su último resultado, etiquetado por "
     "color con el componente ClassBadge. Al montar, obtiene los datos del backend y muestra un estado de "
     "carga mientras llegan:")
code('''useEffect(() => {
  api.patients().then((r) => setPatients(r.data)).finally(() => setLoading(false));
}, []);
const withMI = patients.filter((p) => p.last_result === "MI").length;''')

h2("9.10 Pacientes (búsqueda)")
para("La lista de pacientes incorpora una **búsqueda con antirrebote (debounce)**: al teclear no se "
     "dispara una petición por cada tecla, sino que se espera una breve pausa antes de consultar, lo que "
     "reduce la carga sobre el backend y suaviza la experiencia. Si no hay coincidencias, muestra un "
     "estado vacío explícito:")
image("fe-pacientes.png", 16.0, "Lista de pacientes con búsqueda (03-pacientes).")
code('''useEffect(() => {
  setLoading(true);
  const t = setTimeout(() => {
    api.patients(search).then((r) => setPatients(r.data)).finally(() => setLoading(false));
  }, 200);                 // debounce de 200 ms
  return () => clearTimeout(t);
}, [search]);''')

h2("9.11 Expediente y subida de ECG")
para("El expediente muestra la ficha del paciente (datos, antecedentes, alergias) y su historial de "
     "estudios, y permite **subir un nuevo ECG**. La subida usa un input de archivo oculto disparado por "
     "un botón; al seleccionar la imagen se envía al backend (que orquesta la IA) y, al crearse el "
     "estudio, se navega a su detalle. El botón refleja el estado (\"Analizando con IA…\") mientras "
     "procesa:")
image("fe-expediente.png", 16.0, "Expediente del paciente con historial y subida de ECG (04-expediente).")
code('''async function upload(file: File) {
  setUploading(true); setError("");
  try {
    const study = await api.createStudy(id!, file);
    nav(`/estudios/${study.id}`);
  } catch (e) {
    setError(e.message ?? "No se pudo procesar el estudio.");
  } finally { setUploading(false); }
}''')

h2("9.12 Estudio: HITL y explicabilidad")
para("La pantalla de estudio es la más rica del producto. Muestra el trazado del ECG con los recuadros "
     "de anomalía superpuestos, situados a partir de las coordenadas que devuelve la IA y escalados al "
     "tamaño con que se dibuja la imagen; junto a ellos aparecen el prediagnóstico con sus barras de "
     "confianza por clase y los tres controles de decisión del médico.")
image("fe-estudio.png", 16.0, "Estudio con IA: trazado, anomalías, confianza por clase y validación HITL (05-estudio-ia).")
para("Los recuadros de anomalía se dibujan de forma relativa al tamaño real de la imagen, por lo que se "
     "mantienen alineados aunque la imagen se escale en pantalla:")
code('''{imgSize && anomalies.map((a, i) => a.bbox && (
  <div key={i} style={{
    position: "absolute",
    left:   `${(a.bbox[0] / imgSize.w) * 100}%`,
    top:    `${(a.bbox[1] / imgSize.h) * 100}%`,
    width:  `${(a.bbox[2] / imgSize.w) * 100}%`,
    height: `${(a.bbox[3] / imgSize.h) * 100}%`,
    border: `2px solid var(--red)`,
  }}>{a.lead} · {a.label}</div>
))}''')
para("Bajo la imagen, un panel de análisis descompone el hallazgo en cuatro bloques: qué es anómalo y "
     "en qué derivación, cuánto se aleja de lo normal según la puntuación z con su umbral marcado, las "
     "señales digitalizadas de las derivaciones afectadas junto a la derivación II de referencia, y una "
     "explicación del patrón paso a paso. La decisión del médico se registra y la interfaz pasa al estado "
     "validado.")

h2("9.13 Componentes reutilizables")
para("La interfaz se apoya en componentes pequeños y reutilizables. ClassBadge traduce la clase técnica "
     "a una etiqueta legible con su color. SignalChart dibuja una mini-gráfica SVG de una señal, en "
     "milivoltios frente a segundos, sin dependencias externas: normaliza los valores al área de dibujo y "
     "traza la línea base en cero.")
code('''export function ClassBadge({ cls }) {
  const LABELS = { MI: "Infarto (MI)", HB: "Latido anormal",
                   PMI: "Historial MI", Normal: "Normal" };
  return <span className={`badge badge-${cls}`}>{LABELS[cls] ?? cls}</span>;
}''')

h2("9.14 Los cuatro estados en el frontend")
para("Cada pantalla resuelve sus cuatro estados, fiel al maquetado. El estado de carga aparece mientras "
     "llega la respuesta, por ejemplo mientras la IA analiza el ECG. El estado vacío orienta al usuario "
     "cuando todavía no hay datos. El estado de error explica qué ocurrió y cómo recuperarse, en lugar de "
     "mostrar un mensaje genérico.")
image("fe-analizando.png", 13.0, "Estado de carga: la IA analizando el ECG (18-estudio-ia-analizando).")
image("fe-vacio.png", 13.0, "Estado vacío: panel sin estudios recientes (20-dashboard-vacio).")
image("fe-login-error.png", 13.0, "Estado de error: credenciales inválidas en el acceso (08-login-error).")

h2("9.15 Recetas y firma")
para("El flujo de recetas está diseñado y su cliente de API implementado, tanto la creación contra el "
     "catálogo oficial como la firma con la segunda credencial. La receta se compone únicamente con "
     "claves del Cuadro Básico, sin texto libre, según exige la NOM-024, y la firma se realiza en un "
     "diálogo de confirmación que pide esa credencial.")
image("fe-receta.png", 16.0, "Emisión de receta estructurada contra el catálogo (06-receta).")
image("fe-firma.png", 15.5, "Modal de firma electrónica de la receta (07-firma-modal).")

h2("9.16 Cliente de API y manejo de errores")
para("La comunicación con el backend se centraliza en un cliente tipado que adjunta el token, serializa "
     "el cuerpo y traduce los errores HTTP a una excepción con su código, de modo que cada pantalla "
     "reaccione de forma específica y distinga, por ejemplo, un 401 de un 422. El capítulo de integración "
     "lo detalla; basta señalar aquí que el frontend nunca habla directamente con la IA ni con la base de "
     "datos, sólo con la API.")

h2("9.17 Accesibilidad y experiencia")
para("Los campos del formulario llevan su etiqueta asociada y un tipo semántico, y los mensajes de "
     "error se anuncian a los lectores de pantalla mediante el rol correspondiente. La gravedad clínica "
     "nunca depende sólo del color: siempre va acompañada de texto. Los botones cambian de estado "
     "mientras se envía una petición, con lo que se evitan los envíos dobles y se comunica el progreso. "
     "Las dos tareas frecuentes del médico, revisar y decidir, quedan a pocos pasos desde el triaje.")

h2("9.18 Rendimiento")
para("Vite produce una construcción optimizada y ofrece recarga en caliente durante el desarrollo. "
     "Mantener el estado en el propio componente, sin un almacén global pesado, y usar componentes "
     "ligeros conserva el paquete pequeño y el renderizado ágil. La búsqueda con antirrebote y la carga "
     "de datos bajo demanda evitan trabajo innecesario en el cliente y en el servidor.")

h2("9.19 Pruebas del frontend")
para("El frontend se prueba con Vitest y Testing Library, centrando las comprobaciones en el "
     "comportamiento que observa el usuario y no en los detalles internos. La suite del acceso, por "
     "ejemplo, verifica que el formulario se muestra, que al enviarlo se pasan las credenciales y que un "
     "401 produce un mensaje de error.")
code('''it("muestra error si las credenciales son inválidas", async () => {
  loginMock.mockRejectedValueOnce({ status: 401 });
  renderLogin();
  await userEvent.type(screen.getByLabelText(/correo/i), "x@y.z");
  await userEvent.type(screen.getByLabelText(/contraseña/i), "mala");
  await userEvent.click(screen.getByRole("button", { name: /ingresar/i }));
  expect(await screen.findByRole("alert")).toHaveTextContent(/incorrectos/i);
});''')

h2("9.20 Estado de implementación y trabajo futuro")
para("Están implementadas en React las pantallas de acceso, panel, pacientes, expediente —con la subida "
     "del ECG— y estudio, esta última con la validación médica, el resaltado de anomalías, la confianza "
     "por clase y el panel de análisis con las señales. El flujo de recetas y firma está diseñado y su "
     "cliente de API listo; implementarlo en la interfaz es el siguiente paso. Quedan también detalles "
     "del diseño de referencia, como la ampliación del trazado o la vista de factores de contribución, "
     "que se incorporarán de forma incremental sin alterar la arquitectura del frontend.")

# =====================================================================
# 10. INTEGRACION (DESARROLLO)
# =====================================================================
page_break()
h1(10, "Integración")
para("La integración convierte cuatro componentes independientes —web, móvil, backend e IA— en un "
     "sistema. En CardioDetect se apoya en contratos explícitos congelados antes de programar, de manera "
     "que cada componente pudo desarrollarse y probarse por separado y encajar al conectarse. Los "
     "apartados siguientes recorren los contratos, el cliente de API del frontend, el proxy de "
     "desarrollo, la conexión del backend con la IA y con los datos, el flujo de extremo a extremo, el "
     "tratamiento de errores entre fronteras y la integración continua.")

h2("10.1 Integración por contratos")
para("El criterio rector fue integrar contra contratos y no contra implementaciones. Mientras un "
     "componente no estuvo listo, los demás trabajaron contra un contrato simulable que fijaba las formas "
     "exactas de petición y respuesta. Eso desacopló los calendarios de los tres integrantes e hizo que "
     "la integración final fuese una verificación en lugar de una sorpresa.")
image("diag-integracion.png", 16.6, "Mapa de integración: los clientes sólo hablan con la API; la API orquesta datos e IA por contratos.")

h2("10.2 Los tres contratos")
para("Tres contratos sostienen toda la integración del sistema, cada uno con su artefacto y su "
     "consumidor.")
table(
    ["Contrato", "Entre", "Artefacto"],
    [
        ["API REST", "clientes ↔ backend", "docs/api/openapi.yaml (OpenAPI 3.0.3, JWT)"],
        ["Microservicio de IA", "backend ↔ IA", "docs/api/ia-openapi.yaml + ia-service.md (/predict)"],
        ["Modelo de datos", "backend ↔ BD", "docs/db/schema.sql + ERD.md"],
    ],
    widths=[2.6, 3.0, 5.4],
)

h2("10.3 Integración frontend ↔ backend")
para("El frontend integra con el backend mediante un cliente HTTP tipado que centraliza tres "
     "responsabilidades: adjuntar el token de sesión, serializar el cuerpo en JSON o multipart y traducir "
     "los errores HTTP a una excepción con su código, para que cada pantalla reaccione de forma "
     "específica. El cliente usa rutas relativas bajo el prefijo /api.")
code('''async function req<T>(method, path, body?, isForm = false): Promise<T> {
  const headers = {};
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;
  let payload;
  if (isForm) payload = body;                        // FormData (subida de ECG)
  else if (body !== undefined) { headers["Content-Type"] = "application/json";
                                 payload = JSON.stringify(body); }
  const res = await fetch(`/api${path}`, { method, headers, body: payload });
  if (res.status === 204) return undefined as T;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new ApiError(res.status, data.message ?? "Error de red");
  return data as T;
}''')
para("Cada operación del dominio es un método del cliente —login, patients, study, createStudy, "
     "validate, createPrescription y signPrescription, entre otros—, con lo que la integración queda en "
     "un solo lugar y tipada de extremo a extremo.")

h2("10.4 El proxy de desarrollo")
para("Durante el desarrollo el frontend y el backend escuchan en puertos distintos, y por tanto son "
     "orígenes distintos, lo que normalmente provocaría problemas de intercambio entre orígenes. En vez "
     "de relajar la seguridad se recurrió al proxy de Vite: las rutas de la API y de las muestras se "
     "reenvían al backend, de modo que para el navegador todo procede del mismo origen.")
code('''// vite.config.ts
server: {
  port: 5173,
  proxy: {
    "/api":     { target: "http://localhost:4000", changeOrigin: true },
    "/samples": { target: "http://localhost:4000", changeOrigin: true },
  },
}''')

h2("10.5 Integración backend ↔ IA")
para("El backend integra con el microservicio de IA mediante un cliente dedicado que reenvía la imagen "
     "en una petición multipart, adjunta la clave de servicio cuando está configurada y distingue dos "
     "situaciones que conviene no confundir: un fallo de red, que devuelve 503 porque la IA resulta "
     "inalcanzable, y un rechazo del propio servicio, como el 422 de una imagen no válida.")
code('''export async function predictEcg(buffer, filename, contentType): Promise<IaResult> {
  const form = new FormData();
  form.append("image", new Blob([new Uint8Array(buffer)], { type: contentType }), filename);
  const headers = {};
  if (config.iaServiceKey) headers["X-Service-Key"] = config.iaServiceKey;
  let res;
  try {
    res = await fetch(`${config.iaUrl}/predict`, { method: "POST", body: form, headers });
  } catch (e) {
    return { ok: false, status: 503, error: "ia_unreachable",
             message: `No se pudo contactar al servicio de IA en ${config.iaUrl}` };
  }
  const body = await res.json().catch(() => ({}));
  if (!res.ok) return { ok: false, status: res.status,
                        error: body.error ?? "ia_error", message: body.message };
  return { ok: true, prediction: { /* model_version, predicted_class, confidence, anomalies */ } };
}''')
para("La IA se localiza por la variable de entorno IA_URL, que permite apuntar al servicio local, al de "
     "docker-compose o al de la nube sin tocar el código.")

h2("10.6 Integración backend ↔ datos")
para("El backend es el único componente que integra con la capa de datos: PostgreSQL para el modelo "
     "relacional, Blob Storage para las imágenes —de las que la base guarda sólo la referencia— y Key "
     "Vault para los secretos, incluidas la clave de servicio de la IA y las cadenas de conexión, al que "
     "accede con una identidad administrada. Esa centralización es además una decisión de seguridad: no "
     "existen rutas directas de los clientes ni de la IA hacia los datos.")

h2("10.7 Flujo de integración extremo a extremo")
para("La integración completa se ejercita en el flujo de validación médica: un cliente sube el ECG, el "
     "backend lo almacena y llama a la IA, persiste la predicción y el médico decide. Cada salto cruza "
     "una frontera de integración distinta.")
image("diag-flujo-hitl.png", 16.6, "Secuencia de integración: de la captura a la validación médica.")
para("El recorrido cruza cinco fronteras. El cliente envía el estudio a la API en una petición "
     "autenticada, y la API guarda la imagen en el almacenamiento de objetos. Después llama al "
     "microservicio de IA con su clave de servicio y persiste la predicción en PostgreSQL. Por último, el "
     "médico envía su decisión a la API desde el frontend.")

h2("10.8 Manejo de errores a través de fronteras")
para("Una integración robusta define qué ocurre cuando algo falla en cada frontera. Los códigos se "
     "propagan conservando su significado, de manera que un error nacido en un componente llega al "
     "usuario convertido en un mensaje sobre el que puede actuar.")
table(
    ["Origen", "Código", "Qué ve el usuario"],
    [
        ["IA: imagen no es ECG", "422", "Pantalla “imagen no válida como ECG”"],
        ["IA: inaccesible", "503", "“No se pudo procesar”; el estudio queda reintentar­able"],
        ["Backend: sin sesión/expirada", "401", "Redirección a login"],
        ["Backend: sin permiso (RBAC)", "403", "Acceso denegado al recurso"],
        ["Backend: validación", "422", "Detalle del campo inválido en el formulario"],
    ],
    widths=[3.4, 1.6, 6.0],
)

h2("10.9 Salud y descubrimiento")
para("La integración se auto­diagnostica: el backend expone /health e incluye la conectividad con la IA "
     "(ia_connected), sondeando su /health. Así, tanto el desarrollador como el orquestador de la nube "
     "saben de un vistazo si la cadena de integración está completa:")
code('''app.get("/health", async (_req, res) => {
  res.json({ status: "ok", ia_connected: await iaHealth() });
});
export async function iaHealth(): Promise<boolean> {
  try { const res = await fetch(`${config.iaUrl}/health`); return res.ok; }
  catch { return false; }
}''')

h2("10.10 Entorno local integrado (Docker Compose)")
para("El sistema completo se integra en local con docker-compose, que levanta los tres servicios y los "
     "conecta entre sí: la IA en su puerto, el backend apuntando a ella por el nombre del servicio y el "
     "frontend sobre el backend. El orden de arranque se controla con una dependencia declarada y una "
     "comprobación de salud de la IA, de modo que el backend no arranca hasta que aquélla responde.")
code('''services:
  ia:
    build: { context: ../ai }
    ports: ["8000:8000"]
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
  backend:
    environment: [ "IA_URL=http://ia:8000", "PORT=4000" ]
    depends_on: { ia: { condition: service_healthy } }
  frontend:
    ports: ["5173:80"]
    depends_on: [ backend ]''')

h2("10.11 Integración continua (CI)")
para("La integración se verifica automáticamente en GitHub Actions. Cada componente tiene su propio "
     "trabajo de pruebas y otro trabajo confirma que las imágenes de contenedor se construyen; el "
     "despliegue a Azure queda condicionado.")
table(
    ["Job", "Qué verifica"],
    [
        ["ia", "pytest (TDD) del pipeline y el contrato /predict"],
        ["backend", "typecheck + Vitest (TDD) + Cucumber (BDD)"],
        ["frontend", "typecheck + Vitest + build"],
        ["mobile", "typecheck + Jest"],
        ["docker-build", "Construcción de imágenes backend y frontend"],
        ["deploy", "Despliegue a Azure (gated; requiere credenciales)"],
    ],
    widths=[2.4, 8.6],
)
para("Que cada Pull Request ejecute todos esos trabajos evita que un cambio en un componente rompa en "
     "silencio su integración con los demás.")

h2("10.12 Contratos ejecutables y simulaciones")
para("Al ser legibles por máquina, los contratos pueden servirse como simulaciones que devuelven "
     "respuestas realistas. El frontend se integró así contra la API antes de que el backend existiera, y "
     "el backend validó su cliente de IA contra el contrato de predicción antes de desplegar el modelo. "
     "La integración se probó de forma incremental en lugar de dejarla para el final.")

h2("10.13 Integración de la aplicación móvil")
para("La aplicación del paciente se integra con el mismo backend y el mismo contrato que la web, y "
     "reutiliza por tanto la infraestructura ya construida. Para ello el backend incorpora el rol de "
     "paciente y rutas orientadas al propio usuario, como subir un estudio sin indicar el identificador "
     "del paciente, tomándolo del expediente vinculado. El móvil tampoco habla con la IA ni con la base "
     "de datos: se comunica sólo con la API.")

h2("10.14 Resultado integrado")
para("La integración quedó verificada de extremo a extremo: subir un ECG desde la web produce una "
     "llamada real a la IA y un prediagnóstico persistido que el médico valida. La pantalla de estudio "
     "muestra ese resultado —imagen, clase, confianza y anomalías procedentes de la IA— dentro de la "
     "interfaz del frontend.")
image("fe-estudio.png", 16.0, "Resultado integrado: la salida de la IA renderizada en el frontend, lista para validación.")

h2("10.15 Seguridad de la integración")
para("Cada frontera tiene su propio control. Los clientes hablan con la API siempre sobre HTTPS y con "
     "token, y la sesión viaja en ese token y no en cookies de servidor. La API llama a la IA por la red "
     "interna con su clave de servicio, y la IA no se expone a Internet. Los secretos y las cadenas de "
     "conexión residen en Key Vault, accesibles con identidad administrada, y el repositorio no contiene "
     "ninguno. Las imágenes se sirven a través del backend o con enlaces firmados de corta duración, "
     "nunca con URL públicas permanentes.")

h2("10.16 Versionado y evolución")
para("La integración evoluciona sin romper a los consumidores gracias al versionado explícito: la "
     "versión de la API y la del modelo, ésta persistida en cada predicción, viajan en las respuestas. "
     "Los cambios sobre los contratos congelados pasan por el control de cambios, de modo que un ajuste "
     "se comunica y se versiona antes de afectar a quien integra. Con esa disciplina el sistema puede "
     "sustituir piezas —llevar la persistencia de memoria a PostgreSQL, o cambiar el backend por otra "
     "implementación— sin alterar la integración.")

# =====================================================================
# 11. AUTENTICACION (DESARROLLO)
# =====================================================================
page_break()
h1(11, "Autenticación")
para("La autenticación determina quién entra al sistema y qué puede hacer, y es por tanto su base de "
     "confianza. En un producto clínico que maneja datos sensibles y emite recetas, una contraseña "
     "resulta insuficiente. CardioDetect adopta un grado de seguridad reforzado, orientado a la NOM-024, "
     "con autenticación en dos niveles: el inicio de sesión con múltiple factor y una autenticación "
     "reforzada e independiente para firmar recetas. Los apartados siguientes desarrollan el modelo de "
     "identidad, el flujo de acceso, la gestión de la sesión, la firma reforzada, la verificación de la "
     "cédula profesional y el estado de su implementación.")

h2("11.1 Grado de seguridad y decisiones")
para("El equipo definió el modelo de autenticación como un conjunto de decisiones explícitas.")
table(
    ["#", "Tema", "Decisión"],
    [
        ["1", "Identidad / MFA (login)", "Híbrido: login delegado a Azure Entra External ID con MFA "
         "obligatoria (TOTP) para médico y paciente"],
        ["2", "Firma de receta (NOM-024)", "TOTP de firma dedicado: el médico re-ingresa un código "
         "(step-up) de un autenticador exclusivo para firmar"],
        ["3", "Cédula profesional", "Verificación manual por administrador; sólo cédulas verificadas "
         "pueden firmar"],
        ["4", "Grado global", "Reforzado (orientado a NOM-024)"],
    ],
    widths=[0.7, 3.0, 7.3],
)
image("diag-seguridad.png", 16.6, "Modelo de autenticación y firma: login (A), firma reforzada (B) y verificación de cédula (C).")

h2("11.2 Modelo de identidad (Azure Entra External ID)")
para("La identidad se delega a **Azure Entra External ID** (CIAM) para ambos roles. Delegar el login a "
     "un proveedor de identidad especializado es una decisión deliberada: evita que el proyecto "
     "custodie y opere contraseñas, y hereda controles maduros (MFA, políticas, detección de riesgo). El "
     "backend **no gestiona el login**; confía en el proveedor y valida el token que emite.")

h2("11.3 MFA obligatoria")
para("El segundo factor es obligatorio para el médico y para el paciente, mediante una aplicación "
     "autenticadora que genera códigos temporales conforme al estándar abierto RFC 6238. Exigírselo "
     "también al paciente fue una decisión consciente: se asume la fricción adicional a cambio de "
     "proteger datos clínicos, y el primer acceso incluye una guía de enrolamiento. El estándar es "
     "abierto, así que no hay contratación ni costo asociados.")

h2("11.4 Protocolo OIDC / OAuth 2.0")
para("El flujo de acceso emplea OpenID Connect sobre OAuth 2.0, con código de autorización y PKCE desde "
     "la web y el móvil. Con PKCE el cliente es público y nunca maneja la contraseña contra el backend. "
     "Éste recibe el token de acceso emitido por el proveedor y lo valida: comprueba la firma contra el "
     "conjunto de claves públicas del tenant, verifica el emisor, la audiencia y la expiración, y extrae "
     "el rol de las reclamaciones del token.")
para("El reparto de papeles queda claro. El cliente obtiene el token mediante el flujo estándar. El "
     "backend lo valida y no emite tokens de acceso propios. La sesión se apoya en un token de vida "
     "corta, el proveedor gestiona su renovación y el cierre de sesión la invalida.")

h2("11.5 Roles y autorización")
para("La autorización distingue tres roles: paciente, médico y administrador, obtenidos de las "
     "reclamaciones del proveedor de identidad o del perfil del backend. El acceso se resuelve por rol y "
     "por propiedad del recurso, con aislamiento a través de doctor_id: un médico ve sólo a sus pacientes "
     "y un paciente sólo lo suyo. El rol de administrador gobierna la verificación de cédulas.")

h2("11.6 Implementación de referencia del acceso")
para("Para poder ejecutar y verificar el sistema sin el tenant del proveedor de identidad, el backend "
     "implementa un acceso propio de estructura equivalente: valida las credenciales y emite un token de "
     "acceso corto y otro de refresco largo, ambos firmados y con el rol y el tipo de token. Esa "
     "implementación reproduce la mecánica que en producción realiza el proveedor.")
code('''export function signAccess(user: User): string {
  return jwt.sign({ sub: user.id, role: user.role, type: "access" },
    config.jwtSecret, { expiresIn: config.accessTtlSec });   // 15 min
}
export function verify(token: string): TokenPayload {
  return jwt.verify(token, config.jwtSecret) as TokenPayload;
}''')
para("Las contraseñas no se guardan nunca en claro: se derivan con scrypt y una sal aleatoria por "
     "usuario, y se comparan en tiempo constante para no filtrar información por la duración de la "
     "comparación.")
code('''export function hashPassword(plain: string): string {
  const salt = randomBytes(16).toString("hex");
  const derived = scryptSync(plain, salt, 64).toString("hex");
  return `${salt}:${derived}`;
}
export function verifyPassword(plain, stored): boolean {
  const [salt, hash] = stored.split(":");
  const derived = scryptSync(plain, salt, 64);
  return timingSafeEqual(Buffer.from(hash, "hex"), derived);
}''')
para("La ruta de acceso valida las credenciales, registra el intento en la bitácora tanto si tuvo éxito "
     "como si falló, y devuelve los tokens junto con el perfil público del usuario, sin credenciales.")
code('''authRouter.post("/auth/login", (req, res) => {
  const { email, password } = parsed.data;
  const user = store.users.find((u) => u.email.toLowerCase() === email.toLowerCase());
  if (!user || !verifyPassword(password, user.passwordHash)) {
    store.log(email, "login_failed", "auth");
    return res.status(401).json({ message: "Correo o contraseña incorrectos." });
  }
  store.log(user.email, "login", "auth");
  res.json({ access_token: signAccess(user), refresh_token: signRefresh(user),
    token_type: "Bearer", expires_in: config.accessTtlSec, user: publicUser(user) });
});''')

h2("11.7 Middleware de sesión y control de acceso")
para("La sesión se comprueba de forma transversal con dos middlewares. El primero valida el token, "
     "rechaza un token de refresco usado como token de acceso y carga al usuario; el segundo restringe "
     "una ruta al rol médico. Ambos fallan de forma segura, con 401 o 403, ante tokens ausentes, "
     "inválidos o del tipo equivocado.")
code('''export function requireAuth(req, res, next) {
  const header = req.header("authorization") ?? "";
  const token = header.startsWith("Bearer ") ? header.slice(7) : null;
  if (!token) return res.status(401).json({ message: "No autenticado." });
  try {
    const payload = verify(token);
    if (payload.type !== "access") throw new Error("wrong token type");
    const user = store.users.find((u) => u.id === payload.sub);
    if (!user) return res.status(401).json({ message: "Usuario no encontrado." });
    req.user = user; next();
  } catch { return res.status(401).json({ message: "Token inválido o expirado." }); }
}''')

h2("11.8 Ciclo de vida de la sesión")
para("El token de acceso dura quince minutos por defecto, para limitar el daño si llegara a filtrarse, "
     "y el de refresco siete días, con los que se renueva el acceso sin volver a pedir credenciales. "
     "Cuando el primero expira, el cliente llama a la ruta de refresco; el cierre de sesión termina la "
     "sesión activa.")
code('''authRouter.post("/auth/refresh", (req, res) => {
  const payload = verify(req.body.refresh_token);
  if (payload.type !== "refresh") return res.status(401).json({ message: "Tipo inválido." });
  const user = store.users.find((u) => u.id === payload.sub);
  res.json({ access_token: signAccess(user), refresh_token: signRefresh(user),
    token_type: "Bearer", expires_in: config.accessTtlSec, user: publicUser(user) });
});
authRouter.post("/auth/logout", (_req, res) => res.status(204).send());''')

h2("11.9 Autenticación en el frontend")
para("En el cliente, un contexto de autenticación mantiene al usuario y expone las operaciones de "
     "entrada y salida. Al arrancar, si hay un token guardado, recupera el perfil del usuario; el token "
     "se conserva en el almacenamiento local del navegador y se adjunta a cada petición. Las rutas "
     "privadas se envuelven en un componente que redirige al acceso cuando no hay sesión, según se "
     "describió en el capítulo de frontend.")
code('''export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  useEffect(() => {
    if (!getToken()) { setLoading(false); return; }
    api.me().then(setUser).catch(() => setToken(null)).finally(() => setLoading(false));
  }, []);
  async function login(email, password) {
    const res = await api.login(email, password);
    setToken(res.access_token); setUser(res.user);
  }
  function logout() { setToken(null); setUser(null); }
  return <Ctx.Provider value={{ user, login, logout }}>{children}</Ctx.Provider>;
}''')
image("fe-login.png", 15.5, "Pantalla de acceso del especialista (login).")

h2("11.10 Firma de recetas: autenticación reforzada")
para("Firmar una receta exige un segundo factor dedicado, distinto del que protege el inicio de sesión, "
     "para conseguir la máxima separación entre factores: un código temporal de firma que el médico "
     "registra como una entrada independiente en su aplicación autenticadora. Al firmar vuelve a "
     "introducirlo y el backend lo valida con una ventana de tolerancia y protección contra reutilización, "
     "comprueba que la cédula esté verificada y aplica un bloqueo temporal tras varios intentos fallidos. "
     "El no repudio se consigue ligando la firma al médico, su cédula, el hash del contenido y la marca "
     "temporal dentro de la bitácora de sólo inserción.")
image("fe-firma.png", 15.5, "Modal de firma electrónica con autenticación reforzada (07-firma-modal).")
para("El código temporal de firma se implementa con una biblioteca estándar, sin credenciales externas. "
     "Su secreto se guarda cifrado en Key Vault, nunca en claro.")
code('''import { authenticator } from "otplib";
// Enrolamiento (una vez): el médico escanea el QR
const secret = authenticator.generateSecret();          // guardar CIFRADO (Key Vault)
const uri = authenticator.keyuri(medico.email, "CardioDetect (Firma)", secret);
// Al firmar (POST /prescriptions/{id}/sign):
const ok = authenticator.verify({ token: req.body.signature_totp, secret });
// ok -> registrar firma (doctor + cédula + hash receta + timestamp) en audit_log''')

h2("11.11 Verificación de cédula profesional")
para("La cédula profesional se verifica manualmente. El médico la captura al darse de alta y queda "
     "pendiente; un usuario con rol de administrador la consulta en el Registro Nacional de "
     "Profesionistas y la marca como verificada, dejando constancia de quién lo hizo y cuándo. La regla "
     "es estricta: sólo los médicos con la cédula verificada pueden firmar recetas, aunque puedan usar "
     "antes el resto de la plataforma. Toda verificación queda en la bitácora.")

h2("11.12 Protección frente al abuso")
para("Los puntos sensibles de la autenticación —el acceso, la verificación del código temporal y la "
     "firma— están protegidos con límites de tasa y con defensas contra la fuerza bruta, de modo que "
     "nadie pueda probar credenciales o códigos de forma masiva. Tras varios intentos fallidos de firma, "
     "la cuenta se bloquea temporalmente. Son controles recogidos en las recomendaciones de OWASP.")

h2("11.13 Cifrado y secretos")
para("En tránsito se emplea TLS 1.2 o superior en todos los extremos, con HSTS. Las claves de cifrado, "
     "los secretos de los códigos temporales de firma, la clave de servicio de la IA y las cadenas de "
     "conexión residen en Key Vault y se recuperan mediante una identidad administrada. El repositorio no "
     "guarda ningún secreto, sólo el archivo de ejemplo; las credenciales del entorno de demostración son "
     "locales y se sustituyen por variables de entorno.")

h2("11.14 Auditoría de la autenticación")
para("Cada evento relevante queda registrado en la bitácora inmutable: los accesos, los intentos "
     "fallidos, los cambios en el segundo factor, la verificación de la cédula y la firma de recetas. Con "
     "ese registro puede reconstruirse quién intentó o realizó cada acción sensible. En la interfaz, un "
     "intento fallido produce un mensaje claro y accesible que no revela si el error estuvo en el correo "
     "o en la contraseña.")
image("fe-login-error.png", 14.0, "Estado de error de autenticación: credenciales inválidas (08-login-error).")

h2("11.15 Impacto en la arquitectura")
para("El modelo de autenticación incorpora un componente lógico nuevo, el tenant del proveedor de "
     "identidad, y un tercer rol, el de administrador. El backend deja de emitir tokens de acceso y pasa "
     "a validarlos, y suma los módulos de enrolamiento y validación del código de firma, la comprobación "
     "de la cédula y su verificación por un administrador. Los clientes integran el flujo estándar de "
     "OpenID Connect.")

h2("11.16 Pruebas de autenticación")
para("La autenticación está cubierta por pruebas específicas. El acceso exige el segundo factor y no "
     "emite sesión sin él. El backend rechaza los tokens inválidos, expirados o con una audiencia "
     "incorrecta. Una firma con el código correcto marca la receta como firmada, una incorrecta responde "
     "401 y varios fallos consecutivos provocan el bloqueo temporal. Un médico sin cédula verificada no "
     "puede firmar. Y un escaneo en la integración continua comprueba que no haya secretos en el "
     "repositorio.")
code('''it("muestra error si las credenciales son inválidas", async () => {
  loginMock.mockRejectedValueOnce({ status: 401 });
  renderLogin();
  await userEvent.click(screen.getByRole("button", { name: /ingresar/i }));
  expect(await screen.findByRole("alert")).toHaveTextContent(/incorrectos/i);
});''')

h2("11.17 Estado de implementación y ruta")
para("El backend implementa hoy un acceso propio con token firmado y contraseñas derivadas con scrypt, "
     "control de acceso para paciente y médico, renovación de sesión y firma con segunda credencial, todo "
     "verificado con pruebas. La ruta a producción sustituye ese acceso por el flujo delegado con segundo "
     "factor, cambia la contraseña de firma por un código temporal y añade el rol de administrador, la "
     "comprobación de la cédula y el bloqueo por intentos. Estos cambios afectan a los contratos "
     "congelados, así que pasan por el control de cambios antes de aplicarse.")

# =====================================================================
# 12. CRUD (DESARROLLO)
# =====================================================================
page_break()
h1(12, "CRUD")
para("Crear, leer, actualizar y borrar son las cuatro operaciones básicas sobre los datos. En "
     "CardioDetect adoptan un carácter clínico que las aparta del patrón habitual: buena parte de las "
     "entidades son inmutables o admiten sólo inserciones, las actualizaciones se modelan como "
     "transiciones de estado con su trazabilidad, y el borrado está restringido a propósito para "
     "preservar la integridad del expediente y la auditoría. Los apartados siguientes describen cómo se "
     "implementa cada operación a través de las tres capas del sistema.")

h2("12.1 Entidades y matriz de operaciones")
para("La matriz siguiente resume qué operaciones existen sobre cada entidad y cuáles se omiten a "
     "propósito. La ausencia de una operación es tan deliberada como su presencia.")
table(
    ["Entidad", "Crear", "Leer", "Actualizar", "Borrar"],
    [
        ["patients", "Alta", "Lista / detalle", "Ficha", "— (cascada BD)"],
        ["studies", "POST /studies", "GET /studies/{id}", "Estado (vía validación)", "— (cascada BD)"],
        ["predictions", "La IA (1–1)", "Dentro del estudio", "— (inmutable)", "— (cascada)"],
        ["validations", "POST …/validate", "Dentro del estudio", "— (append)", "—"],
        ["prescriptions", "POST /prescriptions", "GET …/prescriptions", "Firma (draft→signed)", "—"],
        ["medications", "Semilla / admin", "GET /medications", "—", "—"],
        ["notes", "POST (append)", "En el expediente", "—", "—"],
        ["audit_log", "Append", "Consulta (admin)", "— (inmutable)", "— (inmutable)"],
    ],
    widths=[2.2, 2.6, 2.6, 2.6, 2.0],
)
image("diag-erd.png", 16.6, "Entidades sobre las que operan las acciones CRUD (diagrama entidad-relación).")

h2("12.2 El borrado restringido y la integridad clínica")
para("En un sistema clínico no se borra un estudio, una predicción ni una validación: hacerlo "
     "destruiría la historia del paciente y rompería la auditoría que exige la normativa. Por eso el "
     "diseño renuncia al borrado como operación de usuario y lo sustituye por transiciones de estado —un "
     "estudio pasa a validado en lugar de eliminarse— y por la bitácora de sólo inserción. El borrado "
     "físico aparece únicamente en la base de datos como integridad referencial en cascada: al eliminar "
     "un usuario o un paciente, sus registros dependientes se limpian de forma consistente, y no como "
     "parte de la operativa clínica diaria.")
code('''CREATE TABLE studies (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,   -- integridad
    status     study_status NOT NULL DEFAULT 'procesando',
    ...
);
-- audit_log: sólo INSERT; nunca UPDATE ni DELETE (append-only)''')

h2("12.3 CRUD por capas")
para("Cada operación CRUD atraviesa tres capas con responsabilidades separadas: el **frontend** invoca un "
     "método del cliente tipado (api.ts); la **API** aplica autenticación, RBAC y validación en la ruta "
     "del dominio; y la **persistencia** (store en memoria en la demo; PostgreSQL en producción) ejecuta "
     "la lectura o escritura. Ninguna capa salta a otra: el frontend nunca toca la base de datos, ni la "
     "IA la persistencia.")

h2("12.4 Leer — listados")
para("La lectura de listados alimenta el triaje y la gestión de pacientes. La lista incorpora búsqueda "
     "con antirrebote, para no lanzar una consulta con cada tecla, y resuelve el estado vacío cuando no "
     "hay coincidencias.")
image("fe-pacientes.png", 16.0, "Leer: lista de pacientes con búsqueda (03-pacientes).")
code('''// frontend: cliente tipado
patients: (search = "") => req("GET", `/patients?search=${encodeURIComponent(search)}`),
// backend: sólo los pacientes del médico (RBAC)
patientsRouter.get("/patients", requireAuth, requireDoctor, (req, res) => {
  res.json(store.patientsOf(req.user!.id));
});''')
para("En producción, la consulta se apoya en índices por doctor_id y fecha, sirviendo el triaje sin "
     "escaneos completos de tabla.")

h2("12.5 Leer — detalle")
para("La lectura de detalle abre el expediente, con su ficha, antecedentes, alergias e historial de "
     "estudios, y el estudio en sí, con su predicción y su validación. El acceso se comprueba en cada "
     "lectura: sólo el médico responsable o el propio paciente pueden leer un estudio.")
image("fe-expediente.png", 16.0, "Leer: expediente del paciente con su historial (04-expediente).")
code('''// backend: lectura de un estudio con control de acceso
studiesRouter.get("/studies/:id", requireAuth, (req, res) => {
  const s = store.studies.find((x) => x.id === req.params.id);
  if (!s) return res.status(404).json({ message: "Estudio no encontrado." });
  const patient = store.patients.find((p) => p.id === s.patient_id);
  const isDoctor = req.user!.role === "doctor" && patient?.doctor_id === req.user!.id;
  const isOwner  = req.user!.role === "patient" && patient?.user_id === req.user!.id;
  if (!isDoctor && !isOwner) return res.status(403).json({ message: "Sin acceso." });
  res.json(s);
});''')

h2("12.6 Crear — estudio")
para("La creación más importante es la de un estudio, es decir la subida de la imagen del ECG. Por "
     "dentro es una operación compuesta —crea el registro, almacena el binario y dispara la inferencia—, "
     "pero para el usuario es un solo acto. El cliente envía la petición multipart, el backend resuelve a "
     "qué paciente corresponde según los permisos, crea el estudio y persiste la predicción.")
code('''// frontend: crear estudio (multipart)
createStudy: (patientId, file) => {
  const fd = new FormData();
  fd.append("patient_id", patientId);
  fd.append("image", file);
  return req("POST", "/studies", fd, true);
},''')
para("El estudio nace en estado de procesamiento y pasa a prediagnosticado, o a no procesado si la "
     "inferencia falla, y la transición queda registrada en la bitácora. La creación se diseñó para no "
     "duplicar registros ante un reintento.")

h2("12.7 Crear — receta")
para("Crear una receta produce un borrador compuesto únicamente con claves del catálogo oficial, sin "
     "texto libre, tal como exige la NOM-024. El backend rechaza cualquier clave de medicamento que no "
     "exista en el Cuadro Básico.")
image("fe-receta.png", 16.0, "Crear: receta estructurada contra el catálogo (06-receta).")
code('''const invalid = data.items.filter(
  (it) => !store.medications.some((m) => m.key === it.medication_key));
if (invalid.length)
  return res.status(422).json({ message: "Claves de medicamento no válidas." });
const rx = { id: randomUUID(), doctor_id: req.user!.id, patient_id: data.patient_id,
  items: data.items, status: "draft", signed_at: null, created_at: new Date().toISOString() };
store.prescriptions.push(rx);''')

h2("12.8 Crear — nota clínica")
para("Las notas clínicas del expediente sólo admiten inserción: se crean, pero no se editan ni se "
     "borran, y guardan automáticamente el médico que las escribe, la fecha y la hora. El historial de "
     "anotaciones resulta así trazable y no repudiable, y cada creación queda reflejada en la auditoría.")

h2("12.9 Actualizar — validación del estudio")
para("La actualización central del sistema es la validación de un estudio, es decir la decisión del "
     "médico de autorizar, denegar o corregir, que lleva el estado a validado. La predicción del modelo "
     "no se sobrescribe: permanece inmutable junto con la versión que la produjo, y lo que ocurre es que "
     "se añade la validación y se actualiza el estado.")
image("fe-estudio.png", 16.0, "Actualizar: validación HITL que transiciona el estado del estudio (05-estudio-ia).")
code('''const finalClass =
  action === "correct" ? corrected_class! :
  action === "deny"    ? "Normal" : predicted;
s.validation = { id: randomUUID(), doctor_id: req.user!.id, action,
  final_class: finalClass, note, validated_at: new Date().toISOString() };
s.status = "validado";
store.log(req.user!.email, `validate:${action}`, `study:${s.id}`);''')

h2("12.10 Actualizar — firma de receta")
para("La otra actualización relevante es la firma de una receta: su estado pasa de borrador a firmada y "
     "se sella el momento en que ocurre. El contenido no se modifica al firmar; el cambio es de estado y "
     "queda ligado al médico y a la bitácora. En el modelo de seguridad, la firma exige además el segundo "
     "factor descrito en el capítulo de autenticación.")
code('''rx.status = "signed";
rx.signed_at = new Date().toISOString();
store.log(req.user!.email, "prescription_signed", `rx:${rx.id}`);''')

h2("12.11 Persistencia: memoria (demo) → PostgreSQL")
para("Las operaciones se apoyan en una interfaz de almacenamiento. La demostración usa una "
     "implementación en memoria, sembrada con datos de ejemplo, y en producción se sustituye por "
     "PostgreSQL con el mismo esquema, sin tocar la lógica de las rutas. Las lecturas de listado y de "
     "detalle se traducen a consultas indexadas.")
code('''-- Leer: últimos estudios de un paciente (expediente / triaje)
SELECT s.id, s.status, s.created_at, p.predicted_class
FROM studies s
LEFT JOIN predictions p ON p.study_id = s.id
WHERE s.patient_id = $1
ORDER BY s.created_at DESC
LIMIT 20;''')

h2("12.12 Consistencia y estados")
para("En lugar de admitir actualizaciones libres, las entidades siguen máquinas de estado "
     "deterministas. Un estudio recorre el camino de procesando a prediagnosticado y de ahí a validado, "
     "con la desviación a no procesado cuando la inferencia falla, desde donde puede reintentarse; una "
     "receta va de borrador a firmada. Cada transición es una operación acotada y registrada en la "
     "auditoría, lo que impide estados intermedios inválidos.")
table(
    ["Entidad", "Estados", "Transición"],
    [
        ["studies", "procesando · prediagnosticado · validado · no_procesado", "creación → IA → validación"],
        ["prescriptions", "draft · signed", "creación → firma (TOTP)"],
    ],
    widths=[2.4, 5.6, 3.0],
)

h2("12.13 Control de acceso en cada operación")
para("Toda operación comprueba los permisos por rol y por propiedad del recurso. La matriz siguiente "
     "resume quién puede realizar cada acción.")
table(
    ["Operación", "Paciente", "Médico"],
    [
        ["Leer pacientes / expediente", "Sólo el propio", "Sólo sus pacientes"],
        ["Crear estudio", "Sí (su expediente)", "Sí (sus pacientes)"],
        ["Leer estudio", "Sólo el propio", "Sólo de sus pacientes"],
        ["Actualizar (validar)", "No", "Sí (HITL)"],
        ["Crear / firmar receta", "No", "Sí (cédula verificada)"],
    ],
    widths=[4.4, 3.3, 3.3],
)

h2("12.14 Reflejo en la interfaz")
para("Tras una escritura, el frontend recarga el recurso afectado para mostrar su estado real en lugar "
     "de darlo por supuesto: después de validar, por ejemplo, el estudio se vuelve a cargar y aparece "
     "como validado. Las lecturas resuelven sus estados de carga, vacío y error, con lo que la "
     "experiencia sigue siendo predecible aunque una operación tarde o falle.")

h2("12.15 Idempotencia y errores")
para("Las lecturas son idempotentes por naturaleza. Entre las escrituras, la creación de estudios evita "
     "duplicados ante un reintento, y los errores se propagan con su código para que la interfaz "
     "reaccione: un 422 por una clave de medicamento inválida se muestra junto al campo, y un 503 por IA "
     "inalcanzable deja el estudio listo para reintentar. Ese tratamiento consistente vuelve seguras las "
     "operaciones repetidas.")

h2("12.16 Estado de implementación")
para("Están implementadas y verificadas las lecturas de pacientes, expediente y estudio, la creación de "
     "estudios con su orquestación de la IA y la actualización por validación médica. La creación de "
     "recetas y su firma existen en el backend y en su cliente; completar su interfaz y añadir las notas "
     "clínicas son los siguientes pasos. El borrado permanece fuera del alcance de usuario, de forma "
     "coherente con la integridad clínica y la auditoría.")

# =====================================================================
# 13. VALIDACIONES (DESARROLLO)
# =====================================================================
page_break()
h1(13, "Validaciones")
para("Las validaciones protegen al sistema de datos incorrectos, incompletos o malintencionados. En "
     "CardioDetect no se concentran en un solo punto: actúan en cinco capas —interfaz, API, reglas de "
     "negocio, base de datos y modelo de IA— siguiendo el principio de defensa en profundidad. Los "
     "apartados siguientes recorren qué se valida en cada capa, con qué herramienta, qué se responde ante "
     "un fallo y por qué esa repetición aparente resulta deliberada.")

h2("13.1 Validar en profundidad")
para("Una misma regla puede comprobarse varias veces a lo largo del recorrido de un dato. Que la edad "
     "de un paciente sea plausible, por ejemplo, se valida en el formulario, en el esquema de la API y en "
     "una restricción de la base de datos. Esa redundancia es intencionada, porque cada capa protege "
     "frente a un vector distinto: la validación de la interfaz mejora la experiencia pero se evita con "
     "sólo llamar a la API directamente, la de la API protege la lógica de negocio y la de la base de "
     "datos garantiza la integridad incluso ante un error de programación en las capas superiores.")
para("La regla práctica del proyecto se resume así: la interfaz valida para ayudar, el servidor valida "
     "para proteger y la base de datos valida para garantizar. Ninguna capa da por hecho que la anterior "
     "ya hizo el trabajo.")

h2("13.2 Mapa de validaciones por capa")
table(
    ["Capa", "Qué valida", "Herramienta", "Respuesta ante fallo"],
    [
        ["Interfaz (web)", "Formato de campos, obligatoriedad, estados", "HTML5 + React", "Mensaje junto al campo"],
        ["API", "Forma y tipos de la petición; límites de carga", "zod · multer", "422 / 413 con detalle"],
        ["Negocio", "Reglas del dominio (catálogo, RBAC, coherencia)", "Lógica de las rutas", "422 / 403"],
        ["Base de datos", "Integridad: enums, CHECK, UNIQUE, FK", "PostgreSQL", "Error de restricción"],
        ["Modelo de IA", "¿La imagen es un ECG plausible?", "signal_quality", "422 signal_not_detected"],
    ],
    widths=[2.2, 4.0, 2.4, 2.8],
)
para("El diagrama del ciclo de vida de una petición, en el apartado 7.2, sitúa la validación de la API "
     "en el cuarto paso: después de autenticar y autorizar, y antes de ejecutar la lógica de dominio. El "
     "orden es intencionado, porque no tiene sentido invertir esfuerzo en validar el cuerpo de una "
     "petición que ni siquiera está autorizada.")

h2("13.3 Validación en la interfaz")
para("El frontend valida para guiar al usuario y evitar viajes inútiles al servidor. Se apoya en la "
     "validación nativa del navegador, deshabilita los botones mientras una operación está en curso —lo "
     "que evita los envíos duplicados— y muestra los errores con el rol de alerta, de modo que un lector "
     "de pantalla los anuncie.")
code('''<input id="email" className="input" type="email" required
       placeholder="doctor@hospital.mx"
       value={email} onChange={(e) => setEmail(e.target.value)} />
<button className="btn btn-primary" disabled={busy} type="submit">
  {busy ? "Ingresando…" : "Ingresar al panel"}
</button>
{error && <div className="alert alert-error" role="alert">{error}</div>}''')
para("Los mensajes se redactan para que el usuario pueda actuar sobre ellos sin filtrar información "
     "sensible: ante unas credenciales incorrectas no se revela si el fallo estuvo en el correo o en la "
     "contraseña, lo que impide enumerar cuentas válidas.")
image("fe-login-error.png", 14.5, "Validación en la interfaz: error de credenciales, claro y sin revelar qué campo falló.")

h2("13.4 Validación de entrada en la API")
para("Toda petición con cuerpo se valida contra un esquema de zod antes de tocar la lógica de negocio. "
     "El esquema declara tipos, campos obligatorios y enumeraciones permitidas; una petición que no encaja "
     "se rechaza con 422 y el detalle campo por campo, sin llegar nunca a la base de datos ni a la IA.")
code('''const loginSchema = z.object({
  email: z.string().email(),
  password: z.string().min(1),
});
const validateSchema = z.object({
  action: z.enum(["authorize", "deny", "correct"]),
  corrected_class: z.enum(["MI", "HB", "PMI", "Normal"]).optional(),
  note: z.string().optional(),
});
const prescriptionSchema = z.object({
  patient_id: z.string(),
  items: z.array(itemSchema).min(1),      // al menos un medicamento
});

const parsed = validateSchema.safeParse(req.body);
if (!parsed.success)
  return res.status(422).json({ message: "Datos inválidos.",
    errors: parsed.error.flatten().fieldErrors });''')
para("Declarar el esquema aparte de la lógica aporta algo más: documenta el contrato de entrada y se "
     "mantiene alineado con la especificación OpenAPI.")

h2("13.5 Límites de carga")
para("Las validaciones de tamaño protegen frente al agotamiento de recursos. La subida de imágenes está "
     "limitada a 15 MB en el middleware de multipart y el cuerpo JSON a 2 MB. Rebasar cualquiera de los "
     "dos produce un 413 antes de procesar el contenido.")
code('''const upload = multer({ storage: multer.memoryStorage(),
                        limits: { fileSize: 15 * 1024 * 1024 } });   // 15 MB
app.use(express.json({ limit: "2mb" }));''')
para("También se comprueba que el archivo esté presente: una petición de estudio sin imagen se rechaza "
     "de inmediato, y un formato no soportado produce un 415.")

h2("13.6 Validación de reglas de negocio")
para("Por encima de la forma de los datos están las reglas del dominio, que expresan qué es válido en "
     "el contexto clínico. Cuatro destacan sobre las demás. El catálogo de medicamentos es cerrado: cada "
     "ítem de una receta debe referenciar una clave existente del Cuadro Básico y no se admite texto "
     "libre. La decisión clínica debe ser coherente: si la acción es corregir, la clase corregida resulta "
     "obligatoria.")
para("El acceso al recurso también se comprueba: el paciente indicado debe existir y estar vinculado al "
     "médico que realiza la operación, y en caso contrario se rechaza. Por último, sólo un médico con la "
     "cédula verificada puede firmar recetas.")
code('''// Catálogo cerrado: ninguna clave inventada entra en una receta
const invalid = data.items.filter(
  (it) => !store.medications.some((m) => m.key === it.medication_key));
if (invalid.length)
  return res.status(422).json({ message: "Claves de medicamento no válidas.",
    errors: { items: invalid.map((i) => `Clave desconocida: ${i.medication_key}`) } });

// Coherencia de la decisión clínica
if (action === "correct" && !corrected_class)
  return res.status(422).json({ message: "corrected_class es requerido al corregir." });''')
image("fe-receta-error.png", 15.5, "Validación de negocio: la receta señala los datos inválidos antes de permitir su emisión (13-receta-error).")

h2("13.7 Validación en la base de datos")
para("La base de datos es la última línea de defensa y la única capa que preserva la integridad aunque "
     "falle una superior. El esquema declara tipos enumerados para los dominios cerrados, restricciones "
     "de rango, unicidad para lo que no puede repetirse y claves foráneas para la coherencia "
     "referencial.")
code('''CREATE TYPE ecg_class AS ENUM ('MI', 'HB', 'PMI', 'Normal');   -- dominio cerrado

CREATE TABLE patients (
    id            UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    doctor_id     UUID REFERENCES doctors(id) ON DELETE SET NULL,
    record_number TEXT NOT NULL UNIQUE,                      -- no duplicados
    age           INT  CHECK (age >= 0 AND age < 150),       -- rango plausible
    sex           CHAR(1) CHECK (sex IN ('M', 'F'))
);
-- email CITEXT UNIQUE: unicidad insensible a mayúsculas''')
para("Esas restricciones convierten una regla de negocio en una garantía estructural: ninguna vía, ni un "
     "error de programación ni una migración de datos, puede introducir un estudio con una clase "
     "inexistente o un expediente duplicado.")

h2("13.8 Validación de la señal")
para("La validación más específica del proyecto es la que decide si una imagen contiene realmente un "
     "electrocardiograma. Antes de clasificar, el microservicio evalúa la señal extraída con umbrales "
     "calibrados comparando datos reales con entradas que no son ECG; si no supera la compuerta responde "
     "422 con las causas, en lugar de emitir un prediagnóstico sin fundamento. Se trata de una validación "
     "de seguridad clínica y no sólo de formato.")
table(
    ["Criterio", "Umbral", "Motivo"],
    [
        ["Derivación válida", "PTP ∈ [0.15, 8] mV", "Descarta trazos planos o saturados"],
        ["¿Es un ECG?", "≥ 6 derivaciones válidas", "Un ECG real aporta 12–13"],
        ["Amplitud global", "mediana PTP ≥ 0.30 mV", "Separa señal real de ruido (0.19 mV)"],
    ],
    widths=[3.0, 3.2, 4.8],
)
para("El resultado se comunica con una pantalla propia que explica las causas probables y ofrece una "
     "salida, ya sea reprocesar la imagen o pedir una fotografía nueva. El mensaje central es que sin "
     "señal válida no se ejecuta el clasificador, de modo que no llega a existir un prediagnóstico que "
     "validar.")
image("fe-estudio-error.png", 16.0, "Validación de la señal: respuesta 422 del microservicio traducida a una pantalla accionable (12-estudio-ia-error).")

h2("13.9 Validación de autenticación y firma")
para("El acceso y la firma tienen sus propias validaciones, descritas en el capítulo de autenticación y "
     "resumidas aquí. El token se valida en cada petición: su firma, su tipo, su expiración y, en el "
     "modelo objetivo, también su emisor y su audiencia. Firmar una receta exige un código temporal "
     "válido, con ventana de tolerancia y protección contra reutilización, además de la cédula "
     "verificada. Tras varios intentos fallidos se aplica un bloqueo temporal para frenar la fuerza "
     "bruta.")
image("fe-firma-error.png", 15.5, "Validación de la firma: código incorrecto, con aviso de bloqueo tras intentos fallidos (14-firma-error).")

h2("13.10 Validación del contrato")
para("Los contratos también se validan. Al ser legibles por máquina, tanto el de la API como el del "
     "microservicio de IA permiten generar simulaciones y ejecutar pruebas de contrato: si una "
     "implementación deja de ajustarse a la forma acordada, las pruebas lo detectan antes de que el "
     "cambio alcance a otro componente. El contrato de la IA fija, por ejemplo, que la clase predicha sea "
     "la de mayor confianza y que las cuatro clases sumen aproximadamente uno.")

h2("13.11 Respuestas de error uniformes")
para("Una validación sólo sirve si comunica bien el problema. El sistema mantiene cuerpos de error "
     "uniformes y códigos con significado, de manera que la interfaz pueda situar el error en el campo "
     "correcto o mostrar la pantalla adecuada.")
code('''// 422 — validación de datos del backend (detalle por campo)
{ "message": "Datos inválidos.", "errors": { "action": ["Invalid enum value"] } }

// 422 — compuerta de validez de la IA (causas)
{ "error": "signal_not_detected",
  "message": "La imagen no parece ser un ECG válido.",
  "detail": "few_valid_leads, low_signal_amplitude" }''')

h2("13.12 Las validaciones como pruebas")
para("Cada regla de validación relevante tiene su prueba automatizada, para que no se degrade con el "
     "tiempo. Las suites cubren el acceso con credenciales inválidas, la validación con una acción no "
     "permitida, la receta con una clave de medicamento inexistente, la imagen en blanco o con ruido que "
     "la compuerta rechaza y el acceso a un recurso ajeno. En el módulo de IA, la compuerta cuenta con "
     "pruebas unitarias propias además de las del servicio.")
code('''# Casos reproducibles de la compuerta de validez (pytest)
def test_blanco_no_es_ecg():      # imagen en blanco  -> 422
def test_ruido_no_es_ecg():       # ruido aleatorio   -> 422
def test_ecg_real_es_valido():    # ECG del dataset   -> 200 con quality''')

h2("13.13 Validación y seguridad")
para("La validación de entrada es además un control de seguridad de primer orden entre los que recoge "
     "OWASP: previene la inyección, limita el tamaño de las cargas y restringe los valores admitidos a "
     "dominios cerrados. Al rechazar pronto lo que no encaja, reduce la superficie de ataque y evita que "
     "datos no confiables alcancen la base de datos, el almacenamiento o el modelo.")

h2("13.14 Resumen de validaciones críticas")
para("La tabla siguiente reúne las validaciones cuyo incumplimiento detiene una operación, indicando "
     "en qué capa actúa cada una y qué respuesta recibe el cliente.")
table(
    ["Validación", "Dónde", "Consecuencia si falla"],
    [
        ["Formato de credenciales", "Interfaz + API (zod)", "422 / 401 sin enumerar cuentas"],
        ["Tamaño de imagen (≤ 15 MB)", "API (multer)", "413 payload_too_large"],
        ["Clave de medicamento en catálogo", "Negocio", "422 — no se emite la receta"],
        ["Clase corregida al corregir", "Negocio", "422 — decisión incoherente rechazada"],
        ["Pertenencia del paciente (RBAC)", "Negocio", "403 — acceso denegado"],
        ["Rango de edad / sexo", "Base de datos (CHECK)", "Error de restricción"],
        ["¿La imagen es un ECG?", "Modelo de IA", "422 — no se clasifica"],
        ["TOTP de firma + cédula", "Autenticación", "401 / 403 / 423"],
    ],
    widths=[3.6, 3.0, 4.4],
)

h2("13.15 Estado y trabajo futuro")
para("Están implementadas y probadas las validaciones de la interfaz, las de esquema en la API, las "
     "reglas de negocio sobre el catálogo, la coherencia de la decisión clínica y el control de acceso, "
     "los límites de carga y la compuerta de validez de la señal. Las restricciones de la base de datos "
     "están declaradas en el esquema de referencia y se aplicarán con las migraciones de producción.")
para("Queda como trabajo futuro reforzar la detección de entradas no válidas más sutiles, como las "
     "imágenes que son documentos pero no electrocardiogramas de doce derivaciones, mediante la "
     "detección automática de la disposición del trazado; y sustituir en el contrato la contraseña de "
     "firma por el código temporal dedicado.")

# =====================================================================
# 14. REFERENCIAS
# =====================================================================
page_break()
h1(14, "Referencias (contratos del proyecto)")
bullets([
    "docs/api/openapi.yaml — contrato de la API REST.",
    "docs/api/ia-service.md · docs/api/ia-openapi.yaml — contrato del microservicio de IA.",
    "docs/db/ERD.md · docs/db/schema.sql — modelo de datos.",
    "docs/SEGURIDAD.md — modelo de seguridad y autenticación (Entra External ID, MFA, firma TOTP, NOM-024).",
    "web/frontend/src/auth.tsx · web/backend/src/auth/ · middleware/auth.ts — autenticación (código).",
    "shared/design-tokens/tokens.json — sistema de diseño.",
    "web/frontend/ — plataforma web (React + Vite + TS): api.ts, auth.tsx, pages/, components/.",
    "web/frontend/vite.config.ts — proxy de desarrollo (/api → backend).",
    "web/docker-compose.yml — entorno local integrado (IA + backend + frontend).",
    ".github/workflows/ci.yml — integración continua (jobs por componente + docker + deploy gated).",
    "web/diseno-figma/*.svg — diseños de las pantallas (fuente de las figuras del capítulo Frontend).",
    "ai/ — pipeline del modelo (ecg_layered_analyzer, ecg_physical, build_features, train_model, "
    "predict, serve, signal_quality).",
    "ai/notebooks/CardioDetect_Modelo_IA.ipynb — memoria técnica del modelo (validez, comparativas).",
    "docs/PLAN_DESARROLLO.md — plan ejecutable y workstreams.",
])

# =====================================================================
out = os.path.join(HERE, "cardiodetect_documento.docx")
try:
    doc.save(out)
except PermissionError:
    # El .docx principal está abierto/bloqueado (p. ej. en Word). Guardar aparte.
    out = os.path.join(HERE, "cardiodetect_documento_NUEVO.docx")
    doc.save(out)
    print("AVISO: el .docx principal estaba bloqueado (¿abierto en Word?). Guardado como:")
print("DOCX escrito:", out)
print("Figuras:", _fig[0], "· Tablas:", _tbl[0])
