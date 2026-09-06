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
para("El enmaquetado —el maquetado de la interfaz de usuario— fue la **primera línea de trabajo** del "
     "proyecto. La decisión de comenzar por aquí no es cosmética: en un sistema de soporte clínico, la "
     "interfaz es el lugar donde el conocimiento de la IA se convierte en una decisión médica, y por tanto "
     "debe diseñarse con el mismo rigor que la base de datos o los contratos de integración. Antes de "
     "escribir una sola línea de código de producción, el equipo diseñó **todas** las pantallas del "
     "producto en formato vectorial (SVG, a partir de bocetos en Figma), estableciendo un **contrato "
     "visual** que el equipo de frontend implementa después con fidelidad.")
para("Este capítulo describe el alcance del enmaquetado, el enfoque metodológico de **diseño primero**, "
     "el sistema de diseño que garantiza la consistencia entre plataformas, el inventario de pantallas y "
     "sus estados, y la trazabilidad que conecta cada diseño con su implementación en código.")

h2("1.1 Objetivos y alcance")
para("El enmaquetado persigue cuatro objetivos concretos, cada uno con impacto directo en la calidad del "
     "producto final:")
bullets([
    "**Fijar la experiencia antes de programar.** Diseñar cada flujo por completo —incluidos los caminos "
    "de error— evita improvisar la interfaz durante el desarrollo, donde los cambios son más caros.",
    "**Servir de contrato entre diseño y frontend.** Los archivos SVG son la referencia exacta de "
    "espaciados, colores y jerarquía visual que el código debe reproducir.",
    "**Anticipar los estados difíciles.** Cada pantalla se diseña también en sus versiones de error, "
    "carga y vacío, de modo que la aplicación nunca quede “sin diseño” ante una falla o ausencia de datos.",
    "**Poner el flujo clínico en el centro.** El recorrido Human-in-the-Loop (HITL) —el médico revisa el "
    "prediagnóstico de la IA y decide— es el eje del diseño de la plataforma web.",
])
para("El alcance cubre las **dos superficies** del sistema, cada una orientada a un rol distinto:")
bullets([
    "**Plataforma web (médico):** 22 pantallas. Es la herramienta de trabajo clínico: triaje, expediente, "
    "estudio con IA, validación HITL y emisión de recetas.",
    "**App móvil (paciente):** 25 pantallas. Es el punto de contacto del paciente: captura y subida del "
    "ECG, seguimiento del estudio y consulta de recetas.",
])

h2("1.2 Enfoque “diseño primero”")
para("El principio de **diseño primero** (design-first) invierte el orden habitual en el que la interfaz "
     "se improvisa mientras se programa. En CardioDetect, el diseño precede y guía a la implementación, y "
     "el proceso siguió una secuencia clara: (1) definición de los flujos de usuario por rol; (2) boceto "
     "de baja fidelidad para acordar estructura y navegación; (3) diseño de alta fidelidad en vectorial "
     "con el sistema de diseño aplicado; (4) diseño explícito de los cuatro estados de cada pantalla; y "
     "(5) exportación a SVG como artefacto versionado en el repositorio. Sólo entonces el frontend "
     "comienza la implementación, tomando el SVG como fuente de verdad.")
para("La ventaja de este enfoque es doble: reduce el retrabajo —las decisiones visuales se toman una vez, "
     "en el medio más barato de modificar— y **habilita el trabajo en paralelo**, ya que el frontend "
     "puede avanzar contra el diseño mientras el backend y la IA se construyen contra sus propios contratos.")

h2("1.3 Sistema de diseño (design tokens)")
para("Para garantizar consistencia entre web y móvil, la paleta, la tipografía, los radios y los "
     "espaciados se centralizaron en un archivo único de **design tokens** (shared/design-tokens/"
     "tokens.json), del que se deriva el tema de la web (theme.css) y el del móvil. Un token es una "
     "variable con significado semántico —por ejemplo, “color de urgencia” en lugar de un rojo "
     "hexadecimal suelto—, lo que permite cambiar la identidad visual en un solo lugar y mantener el "
     "mismo lenguaje en ambas plataformas. En un producto clínico el color no es decorativo: codifica "
     "gravedad (rojo = infarto/urgente, verde = normal, ámbar = intermedio), y por eso se gestiona de "
     "forma centralizada y disciplinada.")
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
para("Además del color y la tipografía, los tokens fijan una **escala de espaciado** consistente (que "
     "evita márgenes arbitrarios), radios de esquina y sombras. El resultado es que dos pantallas "
     "diseñadas por personas distintas, o una pantalla web y su equivalente móvil, comparten el mismo "
     "ritmo visual sin necesidad de coordinación manual.")

h2("1.4 Los cuatro estados de cada pantalla")
para("Una de las decisiones de mayor impacto en la robustez percibida del producto fue diseñar **cada "
     "pantalla en sus cuatro estados**, no sólo en su estado ideal. La mayoría de los defectos de "
     "experiencia aparecen precisamente cuando algo no va como se esperaba, y diseñarlos por adelantado "
     "elimina la ambigüedad para quien programa.")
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
para("El estado de **carga** es especialmente relevante en la pantalla de estudio, donde la inferencia de "
     "la IA puede tardar unos segundos; y el estado de **error** conecta directamente con la respuesta "
     "422 del microservicio de IA (“la imagen no parece ser un ECG”), que tiene su propia pantalla "
     "diseñada en lugar de un mensaje genérico.")

h2("1.5 Arquitectura de información y navegación")
para("La navegación se diseñó por rol, con recorridos cortos hacia las tareas frecuentes. El médico "
     "entra al triaje (dashboard), profundiza en un paciente y su expediente, abre un estudio para "
     "revisar el prediagnóstico y, si procede, emite una receta. El paciente sigue un recorrido lineal: "
     "capturar el ECG, subirlo, seguir su estado y consultar resultados y recetas. El mapa completo se "
     "resume en el siguiente diagrama:")
image("diag-navegacion.png", 16.6, "Flujo de navegación del enmaquetado (web y móvil).")

h2("1.6 Inventario de pantallas")
para("El inventario agrupa las pantallas por dominio funcional. La siguiente tabla resume los grupos "
     "principales de cada plataforma:")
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
para("A continuación se muestran ejemplos reales del enmaquetado, exportados de los diseños SVG del "
     "repositorio. Ilustran el estado normal de los flujos más importantes:")
image("screen-web-dashboard.png", 15.5, "Web — Dashboard/triaje del médico (02-dashboard).")
image("screen-web-estudio.png", 15.5, "Web — Estudio con IA y validación HITL: imagen del ECG, confianza por clase y anomalías (05-estudio-ia).")
image("screen-mobile-subirecg.png", 6.6, "Móvil — Captura y subida de ECG por el paciente (04-subir-ecg).")
para("El recorrido del paciente en el móvil es lineal y de baja carga cognitiva: una pantalla de inicio "
     "que resume su estado, el listado de sus estudios, sus recetas, y los estados intermedios (por "
     "ejemplo, mientras la IA analiza el ECG recién subido):")
image("mob-inicio.png", 5.6, "Móvil — Inicio del paciente (03-inicio).")
image("mob-estudios.png", 5.6, "Móvil — Mis estudios (05-mis-estudios).")
image("mob-recetas.png", 5.6, "Móvil — Recetas del paciente (06-recetas).")
image("mob-analizando.png", 5.6, "Móvil — Estado de análisis en curso tras subir el ECG (22-subir-ecg-analizando).")

h2("1.8 El flujo HITL en el diseño")
para("La pantalla de estudio es el corazón del producto y concentra el mayor esfuerzo de diseño. En ella "
     "conviven la imagen del ECG, el prediagnóstico de la IA con su **confianza por clase**, la "
     "**explicabilidad** (recuadros de anomalías sobre la imagen y barras de z-score) y los controles de "
     "decisión del médico: autorizar, denegar o corregir. El diseño deja explícito que la IA **sugiere** "
     "y el médico **decide**, reforzando visualmente que ninguna predicción se convierte en diagnóstico "
     "sin validación humana.")

h2("1.9 Accesibilidad y usabilidad clínica")
bullets([
    "**Contraste y legibilidad:** los colores semánticos se eligieron buscando contraste suficiente para "
    "lectura rápida en entornos clínicos.",
    "**Color con respaldo textual:** la gravedad nunca se comunica sólo por color; siempre se acompaña de "
    "una etiqueta (p. ej. “Infarto”, “Normal”), para no depender de la percepción cromática.",
    "**Jerarquía clara:** la información crítica (clase predicha, confianza) domina la pantalla; los "
    "detalles quedan en segundo plano hasta que se solicitan.",
    "**Recorridos cortos:** las tareas frecuentes (revisar y decidir) se alcanzan en pocos pasos desde el "
    "triaje.",
])

h2("1.10 Del enmaquetado al código")
bullets([
    "El frontend web (React) implementa las pantallas diseñadas: Login, Dashboard, Pacientes, Expediente "
    "y Estudio (HITL).",
    "El tema visual (theme.css) se extrajo directamente de los tokens, manteniendo fidelidad con el diseño.",
    "Los estados de error, carga y vacío ya estaban diseñados, por lo que el código los cubre sin ambigüedad.",
    "En la pantalla de estudio, el enmaquetado se enriqueció con explicabilidad: recuadros de anomalías "
    "sobre la imagen (bbox), barras de z-score y mini-gráficas de las derivaciones.",
])

h2("1.11 Trazabilidad diseño → implementación")
para("Cada pantalla de código tiene un diseño de origen identificable (por ejemplo, la pantalla de error "
     "de estudio mapea al diseño 12-estudio-ia-error.svg, referenciado incluso desde el contrato de la "
     "IA). Esta trazabilidad permite verificar que la implementación respeta el diseño y facilita el "
     "mantenimiento: un cambio de diseño se localiza en su SVG y se propaga al componente correspondiente. "
     "Los design tokens cierran el círculo, ya que un ajuste de identidad visual se hace una sola vez en "
     "el archivo de tokens y se refleja de forma coherente en ambas plataformas.")

# =====================================================================
# 2. INGENIERIA
# =====================================================================
page_break()
h1(2, "Ingeniería")
para("La ingeniería del proyecto describe **cómo trabaja el equipo** para construir CardioDetect: la "
     "metodología, los principios que gobiernan las decisiones técnicas, la organización por líneas de "
     "trabajo, la estrategia de pruebas y calidad, el flujo de integración continua y la gestión de "
     "riesgos. El hilo conductor es uno solo: **congelar los contratos de integración antes de programar** "
     "para que tres personas puedan avanzar en paralelo sin bloquearse entre sí.")

h2("2.1 Metodología")
para("El proyecto se organiza con **Scrum**, en sprints de dos semanas. Cada sprint parte de un objetivo "
     "de incremento (una porción de valor demostrable), se planifica en tareas, se ejecuta con reuniones "
     "breves de sincronización y termina con una revisión del incremento y una retrospectiva. El equipo "
     "es pequeño (tres integrantes), por lo que la ceremonia se mantiene ligera y el énfasis está en el "
     "producto funcionando y en la integración temprana.")
para("El **Sprint 0** tuvo un papel especial: en lugar de producir funcionalidad, produjo los "
     "**contratos**. Congelar el esquema de base de datos, el contrato OpenAPI de la API y el contrato "
     "del microservicio de IA antes de programar es la decisión metodológica que hace viable el trabajo "
     "en paralelo del resto de los sprints.")

h2("2.2 Principios de ingeniería")
bullets([
    "**Contratos primero.** Se congelan el esquema de BD, el contrato de la API (OpenAPI) y el contrato "
    "del microservicio de IA (/predict). Mientras un componente no está listo, los demás trabajan contra "
    "**mocks** que respetan el mismo contrato.",
    "**Vertical slices sobre capas.** Se prioriza un flujo completo de punta a punta (subir ECG → inferir "
    "→ validar → recetar) antes que “terminar” cada capa por separado; así el valor se demuestra pronto y "
    "los riesgos de integración aparecen temprano.",
    "**HITL es el corazón.** La validación médica y su trazabilidad (auditoría) son un requisito de "
    "primera clase, no un añadido posterior.",
    "**Cumplimiento desde el día 1.** NOM-024, RBAC, cifrado ≥128 bits y HTTPS se diseñan al inicio, no "
    "se “parchean” al final.",
    "**Cada PR prueba lo suyo.** Nada se integra a master sin pruebas ni CI en verde.",
])

h2("2.3 Equipo y líneas de trabajo")
para("El trabajo se reparte en tres líneas (workstreams) con responsables claros, cada una alineada con "
     "un componente del sistema y con su propio contrato de integración:")
table(
    ["Integrante", "Workstream primario", "Componente"],
    [
        ["Diego Elizalde (PM)", "Módulo de IA + coordinación y documentación", "ai/"],
        ["Diego Baca", "Backend, API y BD + Seguridad", "backend/"],
        ["Román Cruz", "Frontend web (React) + móvil (Kotlin)", "web/ , mobile/"],
    ],
    widths=[3, 6, 2.5],
)
para("Esta separación funciona porque las interfaces entre líneas están fijadas por contrato: el frontend "
     "consume la API por OpenAPI, el backend consume la IA por el contrato /predict, y todos comparten el "
     "esquema de datos. Un cambio en una línea que afecte a un contrato se gestiona por control de cambios "
     "y se comunica al resto.")

h2("2.4 Gestión por contratos (Sprint 0)")
para("Los contratos congelados son tres, y constituyen la columna vertebral de la integración:")
table(
    ["Contrato", "Artefacto", "Congela"],
    [
        ["API REST", "docs/api/openapi.yaml", "Rutas, JWT/RBAC, formas de petición y respuesta"],
        ["Microservicio de IA", "docs/api/ia-openapi.yaml + ia-service.md", "Entrada/salida de /predict, códigos de error"],
        ["Modelo de datos", "docs/db/schema.sql + ERD.md", "Entidades, relaciones, reglas de integridad"],
    ],
    widths=[2.6, 4.4, 5],
)
para("Al ser **machine-readable**, los contratos OpenAPI pueden servirse como **mocks** (por ejemplo con "
     "Prism), de modo que el frontend prueba contra respuestas realistas antes de que el backend exista, "
     "y el backend valida su cliente de IA contra el contrato antes de que la IA esté desplegada.")

h2("2.5 Requerimientos no funcionales clave")
para("Los requerimientos no funcionales (RNF) expresan las cualidades del sistema —seguridad, "
     "rendimiento, cumplimiento— y condicionan la arquitectura desde el inicio:")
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
para("La calidad se sostiene con una **pirámide de pruebas**: una base amplia de pruebas unitarias "
     "rápidas, una capa intermedia de pruebas de integración y de comportamiento (BDD), y una cima "
     "reducida de pruebas de extremo a extremo. El proyecto combina **TDD** (desarrollo guiado por "
     "pruebas, escribiendo la prueba antes que el código) con **BDD** (especificación por comportamiento "
     "en lenguaje Gherkin, legible por todo el equipo).")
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
para("El módulo de IA, por ejemplo, mantiene una suite de más de 80 pruebas (pytest) que cubren la "
     "extracción de señal, las features, el contrato /predict y la compuerta de validez; el backend de "
     "referencia cubre sus rutas con Vitest/supertest y escenarios Cucumber.")
image("diag-pruebas-ci.png", 16.6, "Pirámide de pruebas y pipeline de CI/CD: de las pruebas unitarias al despliegue gated.")

h2("2.7 Flujo de trabajo y calidad")
bullets([
    "**Git flow:** rama por tarea desde master (feat/, fix/, docs/); nunca push directo; todo entra por "
    "Pull Request.",
    "**Regla de PR:** CI en verde + una revisión de otro integrante.",
    "**Definition of Done:** cumple criterios de aceptación, pruebas en verde, respeta contratos y "
    "diseños, sin secretos en el código, documentación actualizada.",
    "**Commits descriptivos** en español y trazables a la tarea; el historial cuenta la evolución del "
    "proyecto.",
])

h2("2.8 Integración y despliegue continuos (CI/CD)")
para("La automatización vive en **GitHub Actions**. Cada Pull Request dispara un pipeline por componente "
     "que corre lint y pruebas; sólo si todo está en verde puede integrarse. El despliegue a Azure está "
     "**condicionado (gated)**: se construye la imagen Docker y se promueve de forma controlada.")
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
     "del sistema son:")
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
para("Las decisiones técnicas relevantes se documentan como **ADR** (Architecture Decision Records), que "
     "registran el contexto, la decisión y sus consecuencias. Entre ellas: el contrato único de API con "
     "backend intercambiable (ADR-006), el prototipo móvil en React Native/Expo (ADR-007), la prioridad "
     "de recall en el modelo de IA (ADR-005) y la elección de ML clásico frente a Deep Learning por costo "
     "de cómputo (ADR-001). Los ADR hacen que las decisiones sean auditables y reversibles con criterio.")
para("Cada ADR sigue una plantilla breve: título, estado (propuesto/aceptado/reemplazado), contexto, "
     "decisión y consecuencias. Registrar las decisiones evita re-litigar acuerdos ya tomados y permite "
     "que un integrante nuevo entienda por qué el sistema es como es, no sólo cómo es.")

h2("2.11 Cronograma por sprints")
para("El trabajo se organizó en sprints de dos semanas, partiendo del Sprint 0 de contratos y avanzando "
     "por cortes verticales de valor. El siguiente cronograma resume los hitos principales:")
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
bullets([
    "**GitHub** como repositorio central (monorepo), con Pull Requests, revisiones e issues.",
    "**Tablero del proyecto** para visualizar el backlog y el avance por sprint.",
    "**GitHub Actions** para CI/CD; los estados de las comprobaciones son visibles en cada PR.",
    "**Documentación en el repositorio** (docs/): contratos, plan de desarrollo, ADR y modelo de "
    "seguridad, versionados junto al código.",
])
para("Mantener la documentación junto al código —y no en una herramienta aparte— asegura que evolucione "
     "con el proyecto y que cada cambio de contrato pase por el mismo control de revisión que el código.")

h2("2.13 Métricas de calidad")
para("La calidad se mide de forma objetiva: cobertura de pruebas por componente, número de pruebas en "
     "verde (por ejemplo, la suite del módulo de IA supera las 80 pruebas), estado del pipeline de CI y "
     "ausencia de secretos y de dependencias con vulnerabilidades conocidas (auditoría automática). Estas "
     "métricas son condición de integración: una prueba en rojo o un descenso de cobertura bloquean el "
     "merge, de modo que la calidad no se degrada de forma silenciosa a lo largo del tiempo.")

h2("2.14 Modelo de ramificación")
para("El repositorio sigue un modelo simple y disciplinado: la rama master siempre está en verde y "
     "desplegable; cada tarea se desarrolla en una rama corta con prefijo según su naturaleza, y se "
     "integra por Pull Request. Nunca se hace push directo a master.")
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
para("Los requisitos se enlazan con su implementación y su prueba: cada requerimiento no funcional (por "
     "ejemplo, RNF-05 de latencia) tiene una prueba que lo verifica (latencia < 5 s en la suite de la "
     "IA), y cada contrato tiene escenarios que lo ejercitan. Esta trazabilidad —de requisito a código y "
     "a prueba— permite demostrar el cumplimiento de forma objetiva y detectar regresiones cuando un "
     "cambio rompe una garantía previamente acordada. El resultado es un proceso en el que la calidad y "
     "el cumplimiento son verificables, no declarativos.")

h2("2.16 Roles y responsabilidades")
para("Aunque el equipo es pequeño y cada integrante lidera una línea, ciertas responsabilidades son "
     "compartidas para evitar puntos únicos de conocimiento. La siguiente matriz resume quién es "
     "responsable (R) y quién apoya o revisa (A) en las áreas transversales:")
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
para("CardioDetect es un **sistema distribuido** compuesto por cuatro componentes desplegables de forma "
     "independiente que se comunican exclusivamente a través de **contratos explícitos**: OpenAPI 3.0.3 "
     "para la API REST y un contrato propio (POST /predict) para el microservicio de IA. Esta separación "
     "permite que los tres integrantes del equipo desarrollen, prueben y desplieguen su componente en "
     "paralelo, y que cada pieza escale y evolucione sin arrastrar a las demás. Los clientes —la app móvil "
     "del paciente y la plataforma web del médico— nunca acceden directamente a la base de datos ni al "
     "modelo de IA: sólo conversan con la API REST, que actúa como **orquestador central** y como única "
     "frontera de confianza del sistema.")
para("El diseño responde a tres fuerzas dominantes del dominio clínico. La primera es la **seguridad del "
     "paciente**, que exige que ninguna predicción automática se convierta en diagnóstico sin la "
     "validación de un médico (Human-in-the-Loop). La segunda es la **trazabilidad**, que obliga a "
     "registrar de forma inmutable cada decisión relevante para poder reconstruir qué recomendó la IA, "
     "quién la revisó y qué se resolvió. La tercera es el **cumplimiento normativo** "
     "(NOM-024-SSA3-2010), que condiciona el manejo, cifrado y firma de la información clínica. La "
     "arquitectura descrita a continuación está construida alrededor de estas tres fuerzas.")
para("Este capítulo debe leerse teniendo presente que CardioDetect es, en su etapa actual, un "
     "**prototipo académico** y no un dispositivo médico certificado. Varias decisiones de infraestructura "
     "—el nivel de aislamiento, el dimensionamiento de instancias y el objetivo de disponibilidad— se "
     "toman con criterio de prototipo, buscando un equilibrio entre costo, simplicidad y realismo, y se "
     "acompañan de la **ruta de migración** hacia un entorno productivo de mayor exigencia.")
image("diag-arquitectura.png", 16.6, "Vista general de la arquitectura y su despliegue en Azure.")

h2("3.1 Principios de arquitectura")
para("Las decisiones estructurales del sistema se derivan de un conjunto reducido de principios que se "
     "aplican de forma transversal a los cuatro componentes:")
bullets([
    "**Contratos primero (contract-first).** El esquema de base de datos, el contrato OpenAPI de la API "
    "y el contrato del microservicio de IA se congelan en el Sprint 0 y se tratan como la única fuente de "
    "verdad de la integración. Mientras un componente no esté listo, los demás trabajan contra mocks que "
    "respetan el mismo contrato, lo que desbloquea el desarrollo paralelo.",
    "**Separación de responsabilidades y bajo acoplamiento.** Cada componente tiene una responsabilidad "
    "única y sólo se comunica con los demás a través de interfaces versionadas; no hay dependencias "
    "ocultas ni acceso directo a la base de datos de otro componente.",
    "**Microservicio de IA sin estado (stateless).** El servicio de inferencia no guarda nada entre "
    "peticiones: recibe una imagen y devuelve un JSON. Esta propiedad es la que habilita el escalado "
    "horizontal y el escalado a cero.",
    "**Human-in-the-Loop como invariante.** La IA nunca emite un diagnóstico por sí sola; su salida es "
    "siempre un prediagnóstico sujeto a validación médica. La compuerta de validez (respuesta 422 cuando "
    "la imagen no es un ECG plausible) evita que entre “basura” al flujo clínico.",
    "**Cloud-native / doce factores.** Configuración por entorno, procesos efímeros e intercambiables, "
    "logs tratados como flujo de eventos y paridad entre desarrollo y producción gracias a los contenedores.",
    "**Defensa en profundidad.** TLS en tránsito, autenticación JWT y autorización RBAC en la API, "
    "cifrado en reposo de datos sensibles, secretos en Key Vault y una red interna privada para el "
    "microservicio de IA, que no se expone a Internet.",
    "**Trazabilidad y auditoría append-only.** Las acciones críticas (inicio de sesión, validación HITL, "
    "creación y firma de recetas) se registran en una bitácora inmutable que sólo admite inserciones.",
    "**Idempotencia y tolerancia a fallos.** Las llamadas entre componentes usan timeouts y reintentos "
    "controlados, y el sistema degrada de forma predecible cuando una dependencia no está disponible.",
])

h2("3.2 Vista de componentes")
para("El sistema se descompone en cinco piezas lógicas: dos clientes, el orquestador central, el "
     "microservicio de inteligencia y la capa de datos e infraestructura.")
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
bullets([
    "**App móvil (paciente).** Punto de entrada del ciudadano al sistema. Su alcance es deliberadamente "
    "acotado: capturar una fotografía de calidad del ECG impreso, subirla y consultar el estado del "
    "estudio y las recetas emitidas. No expone información de otros pacientes ni funciones clínicas.",
    "**Plataforma web (médico).** Es la superficie donde ocurre el trabajo clínico: revisar el "
    "prediagnóstico de la IA con su explicabilidad (confianza por clase, recuadros de anomalías, "
    "z-scores), decidir (autorizar / denegar / corregir) y, cuando procede, emitir una receta "
    "estructurada conforme a NOM-024.",
    "**Backend / API REST.** Concentra toda la lógica de negocio y de seguridad. Es el único componente "
    "con el que hablan los clientes y el único que puede leer y escribir en la base de datos, invocar al "
    "microservicio de IA o acceder al almacenamiento de imágenes. Actúa como mediador entre piezas que, "
    "por diseño, no se conocen entre sí.",
    "**Microservicio de IA.** Componente especializado y con uso intensivo de CPU, aislado del resto para "
    "poder escalar de forma independiente. Es sin estado: recibe una imagen por multipart y devuelve "
    "clase, confianza por clase, anomalías y un indicador de calidad, o un 422 si la imagen no es un ECG "
    "válido.",
    "**Datos e infraestructura.** PostgreSQL guarda el modelo relacional (expedientes, estudios, "
    "predicciones, validaciones, recetas y auditoría); Blob Storage guarda los binarios pesados (las "
    "imágenes de ECG), separados de la base relacional; Key Vault custodia secretos y claves de cifrado.",
])

h2("3.3 Vista lógica en capas")
para("Aunque físicamente el sistema es un conjunto de servicios, lógicamente puede leerse como una pila "
     "de capas con responsabilidades bien delimitadas; una petición del cliente atraviesa estas capas de "
     "arriba hacia abajo:")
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
para("El flujo Human-in-the-Loop es el caso de uso central del sistema y ejercita a todos los "
     "componentes. Su recorrido, paso a paso, es el siguiente:")
bullets([
    "**1) Captura.** El paciente (desde la app) o el médico (desde la web) sube la fotografía del ECG a "
    "la API mediante una petición autenticada con JWT.",
    "**2) Persistencia del binario.** El backend valida el archivo (tipo y tamaño ≤ 15 MB), lo almacena "
    "en Blob Storage y crea el registro del estudio en PostgreSQL con estado inicial.",
    "**3) Inferencia.** El backend invoca al microservicio de IA (POST /predict) por la red interna, "
    "autenticándose con una clave de servicio (X-Service-Key). El servicio ejecuta el pipeline por capas "
    "y devuelve clase, confianza por clase, anomalías y calidad —o un 422 si la imagen no es un ECG "
    "plausible.",
    "**4) Registro de la predicción.** El backend persiste el resultado en la tabla de predicciones, "
    "incluyendo la versión del modelo (model_version) para trazabilidad.",
    "**5) Revisión médica.** El médico visualiza el estudio en la web con su explicabilidad y decide: "
    "**autorizar**, **denegar** o **corregir** la clase.",
    "**6) Auditoría.** La decisión, con el médico, la fecha y la hora, se escribe en la bitácora "
    "append-only; ninguna acción clínica queda sin registro.",
    "**7) Receta (opcional).** Si procede, el médico emite una receta estructurada contra el catálogo "
    "oficial y la firma con una segunda credencial (firma electrónica simple, NOM-024).",
])

h2("3.5 Estilo y patrones arquitectónicos")
para("La arquitectura combina varios patrones bien establecidos, elegidos por su ajuste a las fuerzas del "
     "dominio:")
bullets([
    "**Orquestación mediante API central (mediator).** El backend coordina a piezas que no se conocen "
    "entre sí, reduciendo el acoplamiento y concentrando la seguridad en un solo punto.",
    "**REST/JSON sobre HTTPS con JWT.** Interfaz uniforme, sencilla de consumir por web y móvil y fácil "
    "de mockear durante el desarrollo paralelo.",
    "**Microservicio especializado y stateless para la IA.** Aísla una carga intensiva en CPU y de "
    "dependencias particulares (XGBoost, neurokit2) para escalarla —y costearla— de forma independiente.",
    "**Almacén de objetos separado de la base relacional.** Los binarios pesados viven en Blob Storage y "
    "la base de datos sólo guarda la URL, lo que mantiene la BD ligera y barata de respaldar.",
    "**Registro de eventos append-only (audit log).** La bitácora inmutable funciona como fuente de "
    "verdad de “qué pasó” y sostiene los requisitos de trazabilidad y cumplimiento.",
    "**Compuerta de validez (guard).** La respuesta 422 ante señales no-ECG es un patrón de "
    "“fallar-rápido” que protege la seguridad clínica antes de que un dato inválido avance.",
])

h2("3.6 Distribución de instancias y balanceo de carga")
para("Los componentes con estado ligero o nulo (API y microservicio de IA) se despliegan como **múltiples "
     "instancias (réplicas)** detrás de un balanceador de carga, de modo que no exista un único punto de "
     "fallo y que el tráfico se reparta de forma uniforme. En AWS este rol lo cumpliría **Elastic Load "
     "Balancing (ELB)**; en Azure —la nube elegida para CardioDetect— se cubre con la combinación de "
     "**Azure Application Gateway** (balanceo de capa 7 con WAF) para el tráfico HTTP de la API, y "
     "**Azure Load Balancer** (capa 4) para el reparto interno; para una eventual distribución global se "
     "añadiría **Azure Front Door**. El balanceador realiza sondas de salud (health probes) y retira "
     "automáticamente de la rotación cualquier instancia que deje de responder.")
para("Dado que la API es prácticamente sin estado (la sesión vive en el JWT) y el microservicio de IA es "
     "totalmente stateless, **no se requiere afinidad de sesión** (sticky sessions): cualquier réplica "
     "puede atender cualquier petición, lo que simplifica el balanceo y maximiza el aprovechamiento de las "
     "instancias.")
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
para("Como los componentes de cómputo son sin estado, la estrategia de escalado es **horizontal**: ante "
     "más carga se añaden réplicas, no máquinas más grandes. El dimensionamiento se rige por el patrón de "
     "uso esperado de un entorno clínico, con un perfil diurno marcado, y se define en tres regímenes:")
bullets([
    "**Franja nocturna (19:00–07:00): escala mínima.** Fuera del horario de atención se reduce la "
    "capacidad al mínimo (por ejemplo, una sola réplica de la API y el microservicio de IA escalado a "
    "cero), para minimizar el costo cuando prácticamente no hay tráfico.",
    "**Franja diurna (07:00–19:00): escala promedio.** Durante el horario de atención se mantiene una "
    "capacidad base dimensionada a la demanda media prevista, de modo que las peticiones se atiendan sin "
    "esperas ni arranques en frío perceptibles.",
    "**Picos: elasticidad reactiva.** Ante repuntes de demanda por encima de la media, las reglas de "
    "autoescalado añaden réplicas automáticamente en función de métricas (uso de CPU, longitud de la cola "
    "HTTP o número de peticiones concurrentes); es aquí donde **la nube absorbe el pico** sin "
    "intervención manual, y libera esas réplicas cuando la demanda vuelve a la normalidad.",
])
para("El microservicio de IA aprovecha el **escalado a cero** (scale-to-zero) de Azure Container Apps: "
     "cuando no hay estudios que procesar no consume cómputo. Además, las cargas de IA que son "
     "intrínsecamente **dirigidas por eventos** —la localización de anomalías y la IA que revisa errores— "
     "pueden implementarse como **Azure Functions** (el equivalente a AWS Lambda): funciones que se "
     "disparan por un evento (por ejemplo, la llegada de una nueva imagen a Blob Storage), se ejecutan de "
     "forma efímera y se cobran por ejecución, sin necesidad de mantener un servidor encendido.")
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
para("El dimensionamiento de capacidad parte del presupuesto de latencia y del volumen esperado de "
     "estudios. El requisito no funcional RNF-05 fija la **latencia de inferencia por debajo de 5 s por "
     "imagen en CPU**, lo que gobierna el tamaño y el número de réplicas del microservicio de IA. Los "
     "siguientes objetivos se plantean con criterio de prototipo y son el punto de partida para "
     "afinamiento con datos reales de uso:")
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
para("Como prototipo, CardioDetect se plantea un objetivo de disponibilidad de **99.9 % (tres nueves)**, "
     "equivalente a un máximo aproximado de **43 minutos de indisponibilidad al mes**. Este objetivo es "
     "razonable apoyándose en servicios administrados de Azure (que ofrecen sus propios acuerdos de nivel "
     "de servicio) y en el despliegue de la API con más de una réplica, de modo que ninguna instancia sea "
     "un punto único de fallo. En una eventual etapa productiva, este objetivo se elevaría con "
     "redundancia entre zonas de disponibilidad y respaldos con recuperación ante desastres.")
para("La disponibilidad se sostiene además con **degradación controlada**: si el microservicio de IA no "
     "está disponible, la API sigue sirviendo el historial, los expedientes y las recetas ya emitidas, y "
     "el estudio queda en un estado “pendiente de inferencia” en lugar de fallar por completo; la "
     "inferencia se reintenta cuando el servicio vuelve.")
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
para("En su etapa de prototipo, el sistema utiliza un **aislamiento ligero**: los componentes se ejecutan "
     "como contenedores sobre plataformas administradas y multi-tenant de Azure (App Service y Container "
     "Apps), con aislamiento a nivel de proceso y de contenedor, y segmentación de red mediante una red "
     "virtual (VNet). Este nivel es adecuado para datos de prueba y uso académico, y prioriza la "
     "simplicidad operativa y el costo. Se documenta explícitamente porque la elección es consciente: al "
     "tratarse de un prototipo, se emplearon las tecnologías administradas disponibles en lugar de una "
     "infraestructura de aislamiento fuerte.")
para("La **ruta de endurecimiento** hacia un entorno clínico real consiste en migrar a instancias con "
     "**tenencia dedicada** —por ejemplo, un App Service Environment aislado o, en el extremo, servidores "
     "**bare metal**— para obtener aislamiento y seguridad altos, cumpliendo exigencias regulatorias de "
     "separación de cargas. La arquitectura no cambia: al estar contenerizada y basada en contratos, el "
     "mismo sistema puede reubicarse en infraestructura de mayor aislamiento sin reescritura.")
bullets([
    "**Controles actuales (prototipo):** red virtual con segmentación, microservicio de IA no expuesto a "
    "Internet (sólo alcanzable por la red interna), autenticación entre backend e IA con X-Service-Key, "
    "secretos y claves de cifrado en Key Vault, y grupos de seguridad de red (NSG).",
    "**Endurecimiento futuro:** endpoints privados (Private Link) para base de datos y almacenamiento, "
    "tenencia dedicada o bare metal, y aislamiento por zonas para separación fuerte de cargas.",
])

h2("3.11 Contenerización y despliegue con Docker")
para("Cada componente se empaqueta como una **imagen Docker** propia (con builds multi-etapa para "
     "reducir tamaño), lo que convierte el despliegue en la promoción de un artefacto inmutable y "
     "versionado. Docker es la pieza que hace realista el resto de la arquitectura: da **paridad entre "
     "desarrollo y producción**, permite **reproducir la nube en local** (docker-compose levanta la API, "
     "la IA y la base de datos con un solo comando) y habilita el **arranque rápido** que el autoescalado "
     "necesita para añadir réplicas en segundos.")
bullets([
    "**Reproducibilidad:** la misma imagen que se prueba en CI es la que corre en producción; se elimina "
    "el “en mi máquina funciona”.",
    "**Portabilidad:** las plataformas de Azure (App Service y Container Apps) consumen la imagen "
    "directamente desde un registro de contenedores, aprovechando la infraestructura de la nube sin atar "
    "el sistema a un proveedor.",
    "**Despliegue inmutable y reversible:** cada versión es una imagen etiquetada; un rollback es volver "
    "a la etiqueta anterior.",
    "**Eficiencia de escalado:** contenedores ligeros que arrancan rápido permiten el scale-to-zero y la "
    "elasticidad reactiva descritos antes.",
])

h2("3.12 Despliegue en Azure")
para("El mapeo de componentes a servicios administrados de Azure es el siguiente:")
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
bullets([
    "**Timeouts y reintentos:** las llamadas del backend a la IA usan tiempos de espera acotados y "
    "reintentos con retroceso (backoff) para picos transitorios.",
    "**Compuerta 422:** una imagen inválida se rechaza temprano, evitando propagar un prediagnóstico "
    "erróneo.",
    "**Degradación controlada:** si la IA no responde, el estudio queda pendiente y el resto del sistema "
    "sigue operando (ver §3.9).",
    "**Idempotencia:** la creación de estudios está diseñada para no duplicar registros ante reintentos.",
    "**Respaldos:** PostgreSQL con respaldos automáticos y Blob con almacenamiento redundante.",
])

h2("3.14 Observabilidad")
para("La operación del sistema se sostiene con **Application Insights**, que centraliza logs, métricas y "
     "trazas de los componentes. Se instrumentan especialmente la latencia de inferencia, la tasa de "
     "errores de la API y el consumo del presupuesto de disponibilidad (error budget), con alertas cuando "
     "cualquiera se acerca a su umbral. La bitácora de auditoría, aunque orientada a cumplimiento, aporta "
     "además una traza funcional completa del ciclo de vida de cada estudio.")

h2("3.15 Vista física y entornos")
para("Físicamente, el sistema se despliega en tres entornos con la misma definición de contenedores, lo "
     "que garantiza que lo que se prueba es lo que se libera:")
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
para("La selección tecnológica de CardioDetect obedece a tres criterios: **ajuste al problema** (cada "
     "herramienta resuelve bien su parte del dominio), **costo de operación** (favorecer cómputo barato y "
     "escalable en la nube) e **intercambiabilidad** (poder sustituir una pieza detrás de su contrato sin "
     "reescribir el resto). Este capítulo detalla el stack por componente y justifica las decisiones más "
     "relevantes.")

h2("4.1 Panorama general")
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
para("El módulo de IA se construye en **Python**, el ecosistema de referencia para visión por "
     "computadora y aprendizaje automático. La visión (detección del cuadriculado y de las derivaciones, "
     "extracción de la señal) se hace con **OpenCV** y **NumPy**; las features clínicas con **neurokit2** "
     "y **SciPy**; la clasificación con **XGBoost**; y el servicio HTTP con **FastAPI** servido por "
     "**Uvicorn**. El modelo se serializa como bundle (model.pkl) y, opcionalmente a futuro, se exporta a "
     "**ONNX** para inferencia portable.")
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
para("El backend se implementa en **Node.js + Express + TypeScript**, sobre PostgreSQL. La decisión se "
     "tomó en el Sprint 0 y quedó registrada como **ADR-006**. El plan inicial contemplaba Laravel (PHP); "
     "se optó por Node por cinco razones concretas:")
bullets([
    "**Disponibilidad del entorno.** El equipo no disponía de una cadena PHP/Composer operativa, y sí de "
    "Node. Elegir una tecnología que se puede ejecutar y verificar desde el primer día evitó construir a "
    "ciegas contra un entorno inexistente.",
    "**Un solo lenguaje en toda la superficie de aplicación.** El frontend web (React/TS), el prototipo "
    "móvil (Expo/TS) y el backend comparten **TypeScript**. En un equipo de tres personas, esto reduce el "
    "costo de cambio de contexto y permite **compartir los tipos del contrato** entre cliente y servidor.",
    "**Tipado de extremo a extremo.** Las mismas interfaces describen la API en ambos lados, de modo que "
    "un cambio de contrato rompe la compilación en lugar de fallar silenciosamente en ejecución.",
    "**Superficie de dependencias mínima y auditable.** express, jsonwebtoken, multer y zod; el hash de "
    "contraseñas usa la biblioteca estándar de Node (scrypt), sin dependencias criptográficas de "
    "terceros. Menos dependencias significa menos vulnerabilidades que vigilar.",
    "**Ajuste al patrón de despliegue.** Node 20 incorpora fetch, FormData y Blob nativos, lo que hace "
    "trivial el reenvío multipart de la imagen al microservicio de IA sin añadir un cliente HTTP; y su "
    "arranque rápido encaja con contenedores y autoescalado.",
])
para("**Contrapartida asumida.** Laravel habría aportado de serie ORM, migraciones, autenticación y "
     "validación. Con Node esas piezas se construyen o se añaden explícitamente (zod para validación, una "
     "capa de persistencia propia sobre PostgreSQL). Se acepta ese trabajo adicional a cambio de la "
     "homogeneidad de lenguaje y de un entorno ejecutable desde el inicio.")
para("**La decisión es reversible.** Como la integración es por contrato (OpenAPI), la elección no es una "
     "vía sin retorno: cualquier implementación que respete el mismo contrato —incluida una en Laravel— "
     "puede sustituir al backend sin tocar los clientes ni el microservicio de IA. El backend actual está "
     "verificado de extremo a extremo con la IA real y cubierto por pruebas TDD y BDD.")
para("Las dependencias del backend son deliberadamente pocas:")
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
para("La plataforma web se desarrolla con **React + Vite + TypeScript**. React aporta un modelo de "
     "componentes idóneo para la interfaz rica del flujo HITL; Vite ofrece un desarrollo rápido con "
     "recarga en caliente; y TypeScript da seguridad de tipos alineada con los tipos del contrato de la "
     "API. El tema visual se deriva de los design tokens y las pruebas combinan **Vitest** (unitario) y "
     "**Playwright** (extremo a extremo). En producción se sirve como estáticos tras Nginx en un contenedor.")

h2("4.5 Móvil")
para("La app del paciente tiene como objetivo **Kotlin + Jetpack Compose** (Android nativo), con "
     "**JUnit** y **Espresso** para pruebas. Para poder ejecutar y verificar un prototipo del paciente "
     "sin la cadena de herramientas de Android, se construyó además un prototipo en **React Native + "
     "Expo/TypeScript** (ADR-007) que consume el mismo backend. La captura de la foto del ECG se apoyará "
     "en un escáner de documento on-device (Android ML Kit Document Scanner) para recortar y enderezar la "
     "imagen antes de subirla.")

h2("4.6 Datos e infraestructura")
para("Los datos viven en **PostgreSQL** (modelo relacional de expedientes, estudios, predicciones, "
     "validaciones, recetas y auditoría); las imágenes en **Blob Storage**; y los secretos y claves de "
     "cifrado en **Key Vault**. Todo se despliega sobre **Microsoft Azure** (App Service, Container Apps, "
     "PostgreSQL Flexible Server, Blob, Key Vault), como se detalla en el capítulo de Arquitectura.")

h2("4.7 DevOps")
para("La automatización se apoya en **GitHub Actions** (CI/CD), **Docker** (empaquetado por componente) "
     "y **docker-compose** (entorno local que levanta API, IA y base de datos con un solo comando). El "
     "despliegue a Azure es gated. La contenerización es la pieza que da paridad entre desarrollo y "
     "producción y habilita el autoescalado.")

h2("4.8 Decisiones clave")
bullets([
    "**Backend en Node bajo contrato único (ADR-006):** se eligió Node/Express/TypeScript frente a "
    "Laravel por disponibilidad del entorno, homogeneidad de lenguaje con web y móvil, y tipado de "
    "extremo a extremo (§4.3). Al programar contra el contrato OpenAPI, la decisión es reversible sin "
    "tocar a los clientes.",
    "**IA stateless + scale-to-zero:** el microservicio no persiste nada y escala a cero para ahorrar costo.",
    "**ML clásico en CPU en lugar de Deep Learning:** menor consumo de cómputo, sin GPU, latencia "
    "acotada (RNF-05) e interpretabilidad (ADR-001).",
    "**ONNX a futuro:** exportar el clasificador para inferencia portable; el cuello de botella es la "
    "visión, no el árbol, por lo que la unidad desplegable sigue siendo el servicio Docker.",
    "**Design tokens compartidos:** una sola fuente de estilo para web y móvil.",
])

h2("4.9 ML clásico frente a Deep Learning")
para("La elección de XGBoost sobre features clínicas —en lugar de una red neuronal profunda sobre "
     "píxeles— se tomó por su relación exactitud/costo. Con un dataset moderado, el ML clásico alcanza "
     "exactitud comparable con una fracción del cómputo, corre en CPU (compatible con scale-to-zero) y "
     "ofrece interpretabilidad natural (importancia de features, z-scores). El Deep Learning queda como "
     "trabajo futuro condicionado (por ejemplo, una CNN 1D sobre la señal, no sobre los píxeles).")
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
para("El entorno de desarrollo se levanta con **Docker Compose**, que arranca la API, el microservicio "
     "de IA y la base de datos con un solo comando, reproduciendo la topología de producción en la "
     "máquina del desarrollador. Esto elimina la configuración manual y da paridad dev/prod: el backend "
     "encuentra a la IA por el nombre de servicio de la red interna (http://ia:8000):")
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
para("Toda la selección tecnológica se apoya en dos ideas que dan libertad futura. La primera es la "
     "**contenerización**: cada componente es una imagen Docker que corre igual en local, en CI y en la "
     "nube. La segunda es la **programación contra contratos**: el backend podría reimplementarse en "
     "otra tecnología, la persistencia pasar de memoria a PostgreSQL, y la IA exportarse a ONNX, sin que "
     "los clientes lo noten, "
     "porque las interfaces (OpenAPI, contrato /predict, esquema de datos) permanecen estables.")

h2("4.12 Criterios de selección")
para("Cada tecnología se eligió ponderando los mismos criterios, lo que da coherencia al stack:")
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
para("Las dependencias se fijan a versiones concretas para que las construcciones sean reproducibles: "
     "el mismo commit produce la misma imagen en cualquier máquina y en cualquier momento. Las "
     "actualizaciones se hacen de forma deliberada, con las pruebas como red de seguridad, y la CI "
     "**audita las dependencias** en busca de vulnerabilidades conocidas (CVE), bloqueando la "
     "integración si aparece una crítica. Este control es parte del cumplimiento OWASP y evita arrastrar "
     "riesgos de la cadena de suministro de software.")

h2("4.14 Pruebas por componente")
para("Cada componente trae su propia cadena de pruebas, alineada con su ecosistema, y todas se ejecutan "
     "en la CI:")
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
para("La homogeneidad conceptual (unitario + integración + comportamiento) con herramientas específicas "
     "por lenguaje permite mantener una calidad comparable en todo el sistema sin forzar una única "
     "tecnología de pruebas.")

h2("4.15 Costo de operación en la nube")
para("La elección tecnológica también optimiza el gasto de operación, un factor decisivo en un "
     "prototipo. Las decisiones que más impactan el costo son la IA en CPU (sin GPU), el escalado a cero "
     "del microservicio de IA cuando no hay tráfico, el uso de servicios administrados (que evitan operar "
     "servidores) y el escalado programado descrito en la arquitectura (capacidad mínima de noche, "
     "promedio de día, elasticidad en picos). El resultado es un sistema cuyo costo tiende a seguir el "
     "uso real, en lugar de mantener capacidad ociosa encendida.")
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
para("El stack deja abiertas varias líneas de evolución sin comprometer la arquitectura actual: la "
     "exportación del clasificador a **ONNX** para inferencia portable; el **escáner de documento "
     "on-device** en la app móvil para robustecer la captura de fotos reales; el endurecimiento del "
     "backend (persistencia PostgreSQL, MFA, límites de tasa); y la incorporación de **Azure Functions** "
     "para las cargas de IA dirigidas por eventos. Todas son sustituciones o adiciones que respetan los "
     "contratos congelados, por lo que pueden abordarse de forma incremental.")

# =====================================================================
# 5. BASE DE DATOS
# =====================================================================
page_break()
h1(5, "Base de datos")
para("El modelo de datos es un esquema **relacional en PostgreSQL**, congelado en el Sprint 0 y "
     "documentado como fuente de referencia en docs/db/schema.sql y docs/db/ERD.md. Las migraciones del "
     "backend implementan este modelo; el archivo SQL es referencia, no la fuente de verdad de "
     "producción. El diseño prioriza la integridad de los datos clínicos, la trazabilidad y el "
     "cumplimiento normativo por encima de la conveniencia de escritura.")

h2("5.1 Modelo y convenciones")
bullets([
    "**Claves primarias UUID** (gen_random_uuid, extensión pgcrypto) en las entidades de negocio, para "
    "**evitar la enumeración** de recursos por identificadores secuenciales.",
    "**Tipos enumerados (ENUM)** para los dominios cerrados (rol, clase de ECG, estado de estudio, acción "
    "de validación, estado de receta), lo que restringe los valores válidos a nivel de base de datos.",
    "**Marcas de tiempo con zona (TIMESTAMPTZ)** y valores por defecto now() en las entidades relevantes.",
    "**Campos JSONB** para estructuras flexibles (confianza por clase, anomalías, antecedentes, alergias, "
    "metadatos de auditoría), combinando lo relacional con lo semiestructurado donde aporta.",
    "**CITEXT** para el correo, de modo que la unicidad del email es insensible a mayúsculas/minúsculas.",
])

h2("5.2 Diagrama entidad-relación")
image("diag-erd.png", 16.6, "Diagrama entidad-relación de CardioDetect.")

h2("5.3 Entidades principales")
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
para("Los dominios cerrados se modelan como ENUM de PostgreSQL, lo que evita valores inválidos y "
     "documenta el conjunto permitido en el propio esquema:")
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
bullets([
    "**RBAC (RNF-03):** un paciente solo ve lo suyo; un médico solo accede a sus pacientes (vía "
    "doctor_id).",
    "**Firma electrónica (NOM-024):** signature_password_hash es una segunda credencial, distinta de la "
    "de acceso, exigida para firmar recetas.",
    "**Recetas estructuradas:** los fármacos siempre referencian medications_catalog.key (sin texto "
    "libre), garantizando el uso del catálogo oficial.",
    "**Auditoría append-only:** registra login, validaciones HITL, creación/firma de recetas y accesos.",
    "**Cifrado (RNF-02):** campos sensibles cifrados a nivel de aplicación con clave ≥128 bits (Key "
    "Vault).",
    "**Integridad referencial:** las cascadas (CASCADE/SET NULL) mantienen la coherencia al eliminar "
    "usuarios o pacientes.",
])

h2("5.7 Integridad y RBAC en el modelo")
para("El control de acceso no es sólo lógica de aplicación: está anclado en el modelo. La columna "
     "patients.doctor_id materializa la relación médico–paciente que el backend usa para autorizar cada "
     "acceso; un médico sólo puede leer o escribir sobre estudios, validaciones y recetas de pacientes "
     "cuyo doctor_id coincide con su identidad. Restricciones CHECK adicionales validan rangos (por "
     "ejemplo, edad entre 0 y 150) y dominios (sexo M/F), reduciendo la posibilidad de datos inválidos.")

h2("5.8 Auditoría append-only")
para("La tabla audit_log es la fuente de verdad de “qué pasó”. Se diseña como **append-only**: sólo "
     "admite inserciones, nunca UPDATE ni DELETE, de modo que la traza sea inmutable. Cada entrada guarda "
     "el actor (actor_id), la acción (login, validate, sign_prescription, view_record…), la entidad "
     "afectada, la IP y metadatos en JSONB. Un índice por actor y fecha permite reconstruir la actividad "
     "de un usuario con eficiencia.")

h2("5.9 Cumplimiento NOM-024 en el modelo")
para("El esquema materializa los requisitos de la NOM-024-SSA3-2010 para recetas: los "
     "prescription_items referencian obligatoriamente una clave de medications_catalog (Cuadro Básico), "
     "evitando el texto libre; la firma se representa con el cambio de estado a signed y el signed_at; y "
     "la firma se liga al doctor y queda registrada en la bitácora. La segunda credencial de firma "
     "(signature_password_hash), separada de la de acceso, sostiene la firma electrónica simple.")

h2("5.10 Índices y rendimiento")
para("Los índices se colocan sobre los accesos frecuentes del dominio: idx_patients_doctor (pacientes "
     "de un médico), idx_studies_patient (estudios de un paciente por fecha descendente), "
     "idx_prescriptions_patient (recetas por paciente) e idx_audit_actor (actividad por usuario). Estos "
     "índices sostienen las consultas del triaje, el expediente y la auditoría sin escaneos completos de "
     "tabla.")

h2("5.11 Definición del esquema")
para("El esquema declara primero los tipos enumerados y luego las tablas. Los identificadores usan "
     "gen_random_uuid (extensión pgcrypto) y el correo es CITEXT único. Como muestra, la definición de "
     "usuarios y del perfil de paciente (que ancla el RBAC por doctor_id):")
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
para("El estado de un estudio (study_status) modela una pequeña máquina de estados que refleja el "
     "recorrido HITL. Las transiciones son deterministas y quedan registradas en la auditoría:")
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
para("Algunas estructuras son variables por naturaleza y se modelan como JSONB, combinando lo relacional "
     "con lo flexible sin renunciar a la integridad. La predicción guarda la confianza por clase y la "
     "lista de anomalías; el paciente, sus antecedentes y alergias:")
code('''-- predictions.confidence
{ "MI": 0.594, "HB": 0.313, "Normal": 0.082, "PMI": 0.011 }

-- predictions.anomalies
[ { "lead": "aVR", "label": "Desnivel ST", "z": -7.73, "bbox": [400,0,400,276] } ]

-- patients.background / patients.allergies
["Hipertensión", "Diabetes tipo 2"]     ["Penicilina"]''')
para("JSONB permite consultar e indexar dentro del documento cuando se necesita, evitando crear tablas "
     "auxiliares para estructuras que sólo se leen como un todo.")

h2("5.14 Migraciones, respaldos y recuperación")
para("En producción, el esquema se aplica mediante **migraciones** versionadas del backend, de modo que "
     "la evolución de la base de datos sea reproducible y revisable. La base corre sobre **PostgreSQL "
     "Flexible Server** con **respaldos automáticos** y cifrado en reposo del proveedor; las imágenes, en "
     "Blob Storage con almacenamiento redundante. La estrategia de recuperación contempla la restauración "
     "a un punto en el tiempo para la base de datos y, en la ruta productiva, respaldo geo-redundante "
     "para recuperación ante desastres.")

h2("5.15 Consultas representativas")
para("Las consultas del dominio se apoyan en los índices descritos. Dos ejemplos habituales —el triaje "
     "(estudios recientes de un paciente) y la revisión de auditoría de un usuario— se resuelven de forma "
     "eficiente:")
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
para("El modelo trata datos clínicos sensibles, por lo que la privacidad se diseña en la propia base. "
     "La información personal identificable y el contenido de las recetas se cifran a nivel de aplicación "
     "(≥128 bits) antes de persistirse, con las claves en Key Vault; PostgreSQL y Blob añaden cifrado en "
     "reposo del proveedor. El acceso está mediado siempre por el backend con RBAC, sin rutas directas a "
     "la base, y las imágenes de ECG nunca se exponen con URLs públicas permanentes. La bitácora "
     "append-only completa la trazabilidad de quién accede a qué y cuándo.")

# =====================================================================
# 6. API
# =====================================================================
page_break()
h1(6, "API")
para("La API REST es el **contrato público del sistema**: la única superficie con la que hablan los "
     "clientes web y móvil. Está especificada en **OpenAPI 3.0.3** (v0.1.0) y congelada en el Sprint 0, "
     "de modo que el frontend puede desarrollarse contra mocks antes de que el backend exista. Usa "
     "autenticación con **JWT (bearer)** y autorización por rol (**RBAC**), y orquesta a la base de "
     "datos y al microservicio de IA. Este capítulo describe sus principios de diseño, la autenticación, "
     "los endpoints, el contrato con la IA y el manejo de errores.")

h2("6.1 Principios de diseño")
bullets([
    "**Orientada a recursos (REST):** sustantivos en las rutas (/patients, /studies, /prescriptions) y "
    "verbos HTTP para las operaciones.",
    "**Contrato machine-readable:** OpenAPI permite generar mocks, validar peticiones y documentar de "
    "forma ejecutable.",
    "**Seguridad uniforme:** todas las rutas protegidas exigen un JWT válido; la autorización por rol se "
    "aplica de forma consistente.",
    "**Errores uniformes:** cuerpo homogéneo {message, errors?} para el backend y {error, message, "
    "detail?} para el servicio de IA, con códigos HTTP significativos.",
    "**Sin estado de sesión en el servidor:** la sesión vive en el token, lo que habilita el escalado "
    "horizontal.",
])

h2("6.2 Autenticación y autorización")
para("El acceso se obtiene con POST /auth/login, que devuelve un **access token** de vida corta y un "
     "**refresh token** de vida larga. El access token se envía en cada petición con la cabecera "
     "Authorization: Bearer. Cuando expira, POST /auth/refresh emite uno nuevo sin volver a pedir "
     "credenciales. La autorización distingue roles paciente y médico; ciertas rutas exigen rol médico "
     "(por ejemplo, la validación HITL o la creación de recetas).")
code('''// Respuesta de POST /auth/login
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "expires_in": 900,
  "user": { "id": "…", "role": "doctor", "full_name": "Dr. …", "email": "…" }
}''')
para("En el modelo objetivo de seguridad (ver capítulo de Backend), el login se delega a un proveedor de "
     "identidad (Azure Entra External ID) con MFA obligatoria, y el backend **valida** el token en lugar "
     "de emitirlo; el backend actual emite su propio JWT mientras no se integra el proveedor de identidad.")

image("diag-api.png", 16.6, "Mapa de la API: endpoints agrupados por dominio y códigos de respuesta con significado.")

h2("6.3 Endpoints principales")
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
para("La secuencia típica que ejercita la API de extremo a extremo es la siguiente: (1) el cliente "
     "autentica con POST /auth/login; (2) sube el ECG con POST /studies (multipart), lo que dispara la "
     "inferencia; (3) consulta el detalle con GET /studies/{id}, que incluye la predicción y sus "
     "anomalías; (4) el médico decide con POST /studies/{id}/validate (authorize/deny/correct); y (5) si "
     "procede, crea y firma una receta con POST /prescriptions y POST /prescriptions/{id}/sign. Cada paso "
     "relevante queda registrado en la bitácora de auditoría.")

h2("6.5 Contrato con el microservicio de IA")
para("El backend consume el microservicio por red interna con una clave de servicio (X-Service-Key). "
     "Endpoint principal: **POST /predict** (multipart con la imagen). Respuesta 200 (ejemplo abreviado):")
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
bullets([
    "predicted_class ∈ {MI, HB, PMI, Normal} y es el argmax de confidence (las 4 clases suman ≈ 1.0).",
    "**Compuerta de validez:** si la señal no es un ECG plausible, el servicio responde 422 en vez de "
    "emitir un prediagnóstico basura (seguridad clínica HITL).",
    "anomalies[].bbox = [x, y, w, h] en píxeles sobre la imagen recibida (el front la escala).",
    "model_version viaja en cada respuesta y se persiste en la tabla predictions para trazabilidad.",
])

h2("6.6 Manejo de errores")
para("El servicio de IA responde con un cuerpo uniforme {error, message, detail?}; el backend usa "
     "{message, errors?}. Los códigos HTTP tienen significado preciso, lo que permite a los clientes "
     "reaccionar de forma específica (por ejemplo, mostrar la pantalla de “imagen no válida” ante un "
     "422 de la IA):")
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
para("El backend valida cada petición antes de procesarla. Los cuerpos JSON se validan con esquemas "
     "**zod** (tipos, campos requeridos, enumeraciones), y la subida de imagen se limita a 15 MB en el "
     "middleware de multipart. Una validación fallida devuelve 422 con el detalle de los campos "
     "erróneos, evitando que datos malformados avancen hacia la base de datos o la IA.")

h2("6.8 Versionado y evolución del contrato")
para("El contrato es un artefacto vivo pero gobernado. La versión de la API (v0.1.0) y la versión del "
     "modelo de IA (model_version) viajan de forma explícita: la del modelo se persiste en cada "
     "predicción para trazabilidad y pruebas de no-regresión. Los cambios sobre los contratos congelados "
     "se gestionan por control de cambios, de modo que una modificación se comunica y versiona antes de "
     "romper a los consumidores.")

h2("6.9 Ejemplos de petición y respuesta")
para("La subida de un estudio se hace por multipart e incluye la imagen; la respuesta es el estudio "
     "creado con su predicción. El detalle posterior devuelve la predicción con anomalías para la vista "
     "HITL:")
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

para("La consulta del detalle de un estudio devuelve la predicción con su explicabilidad y, si ya "
     "existe, la validación del médico, de modo que la vista HITL tenga todo lo necesario en una sola "
     "petición:")
code('''# Detalle de un estudio
GET /api/studies/{id}      Authorization: Bearer <token>

# Respuesta 200 (abreviada)
{
  "id": "…", "status": "validado",
  "prediction": { "predicted_class": "MI", "confidence": { … }, "anomalies": [ … ] },
  "validation": { "action": "authorize", "final_class": "MI", "validated_at": "2026-09-03T…" }
}''')

h2("6.10 Convenciones")
bullets([
    "**Formato:** JSON en UTF-8; multipart sólo para la subida de imagen.",
    "**Fechas:** ISO-8601 con zona horaria (TIMESTAMPTZ en la base).",
    "**Identificadores:** UUID en las entidades de negocio (sin enumeración).",
    "**Rutas:** recursos en plural; acciones no-CRUD como subrecursos (/studies/{id}/validate).",
    "**Errores:** cuerpo uniforme con código HTTP significativo; detalle por campo en validaciones.",
])

h2("6.11 Seguridad de la API")
para("Toda la API viaja sobre **HTTPS** (TLS 1.2+). El acceso exige un **JWT** válido en cada petición "
     "protegida y aplica **RBAC** de forma consistente. El **CORS** se habilita de forma controlada para "
     "los orígenes del frontend web y la app móvil, y se aplica **rate limiting** en los puntos "
     "sensibles (login, verificación TOTP, firma) para frenar ataques de fuerza bruta. La superficie de "
     "la IA no es pública: sólo el backend la alcanza por la red interna con la clave de servicio.")

h2("6.12 Salud y disponibilidad")
para("La API expone un endpoint de salud (/health) que informa su estado y la conectividad con el "
     "microservicio de IA, para que el balanceador y la orquestación de la nube decidan si una réplica "
     "puede recibir tráfico. Combinado con el despliegue en varias réplicas, este mecanismo sostiene el "
     "objetivo de disponibilidad del sistema y permite la degradación controlada cuando la IA no está "
     "disponible.")

h2("6.13 Autorización por rol")
para("La autorización se resuelve por rol y por propiedad del recurso. La siguiente matriz resume el "
     "acceso a las operaciones principales:")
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
para("Los clientes pueden reintentar ante errores de red sin efectos indeseados: la creación de "
     "estudios está diseñada para no duplicar registros, y las operaciones de lectura son idempotentes "
     "por naturaleza. Ante un 503 (IA inaccesible), el cliente puede reintentar la subida más tarde; el "
     "estudio queda en un estado que permite completar la inferencia sin perder la imagen ya cargada. "
     "Esta previsibilidad ante fallos transitorios es parte del contrato implícito de la API.")

h2("6.15 Documentación viva y mocks")
para("El contrato OpenAPI no es sólo documentación: es un artefacto ejecutable. A partir de él se "
     "generan **mocks** (por ejemplo con Prism) que devuelven respuestas realistas, lo que permitió al "
     "frontend desarrollar y probar la interfaz antes de que el backend existiera, y al backend validar "
     "su cliente de IA contra el contrato /predict antes de desplegar la IA. Esta “documentación viva” "
     "mantiene alineados a los tres equipos y reduce los errores de integración: si el código y el "
     "contrato divergen, las pruebas de contrato lo detectan.")

h2("6.16 Ejemplo de cuerpo de error")
para("Los errores se devuelven con un cuerpo uniforme y un código HTTP significativo. Por ejemplo, "
     "cuando la compuerta de validez de la IA rechaza una imagen que no es un ECG, la respuesta 422 "
     "indica la causa para que la interfaz muestre la pantalla adecuada:")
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
para("El backend es el **orquestador central** de CardioDetect y la única frontera de confianza del "
     "sistema: es el único componente con el que hablan los clientes (web y móvil) y el único que puede "
     "leer y escribir en la base de datos, acceder al almacenamiento de imágenes o invocar al "
     "microservicio de IA. Concentra toda la lógica de negocio y de seguridad: autentica y autoriza, "
     "recibe y almacena las imágenes de ECG, coordina la inferencia, persiste los resultados, gestiona el "
     "flujo Human-in-the-Loop y la emisión de recetas, y registra la bitácora de auditoría.")
para("Este capítulo describe el backend en profundidad: sus responsabilidades, su estructura interna, "
     "los contratos que implementa, la autenticación y el control de acceso, cada uno de sus dominios de "
     "endpoints, sus conexiones con la IA, la base de datos y el almacenamiento, su modelo de seguridad "
     "completo (alineado con la NOM-024), su manejo de errores y auditoría, y su estado de "
     "implementación y ruta a producción. El backend está implementado en "
     "**Node.js + Express + TypeScript** sobre PostgreSQL —decisión justificada en §4.3 y registrada en "
     "ADR-006— e implementa el contrato OpenAPI congelado. Todo el código que se muestra en este "
     "capítulo es el del sistema real.")

h2("7.1 Responsabilidades del backend")
bullets([
    "**Autenticación y autorización:** validar la identidad del usuario y aplicar control de acceso por "
    "rol (RBAC) en cada petición.",
    "**Gestión de estudios:** recibir la imagen del ECG, almacenarla y orquestar su inferencia.",
    "**Orquestación de la IA:** llamar al microservicio /predict, interpretar su respuesta (incluido el "
    "422 de imagen inválida) y persistir la predicción.",
    "**Flujo HITL:** registrar la decisión del médico (autorizar / denegar / corregir) y su trazabilidad.",
    "**Recetas (NOM-024):** crear recetas estructuradas contra el catálogo oficial y gestionar su firma "
    "electrónica.",
    "**Seguridad y cumplimiento:** cifrado de datos sensibles, gestión de secretos, y bitácora de "
    "auditoría inmutable.",
])

h2("7.2 Estructura interna y módulos")
para("El backend se organiza por responsabilidad, con una separación clara entre el ruteo por dominio, "
     "los servicios de integración, la persistencia, la autenticación y los middlewares transversales:")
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
para("El ensamblado de la aplicación monta los routers bajo el prefijo /api, habilita CORS y el parseo "
     "de JSON, y expone un endpoint de salud que además comprueba la conectividad con la IA:")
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

para("El punto de entrada del proceso arranca el servidor en el puerto configurado; el resto de la "
     "aplicación se compone a partir de createApp, lo que facilita las pruebas (se instancia la app sin "
     "abrir un puerto):")
code('''// server.ts
import { createApp } from "./app.js";
import { config } from "./config.js";
createApp().listen(config.port, () => {
  console.log(`CardioDetect backend escuchando en :${config.port}`);
});''')

h2("7.3 Configuración por entorno")
para("Toda la configuración sensible o dependiente del entorno se inyecta por **variables de entorno**, "
     "con valores por defecto sólo para desarrollo local. Esto sigue el principio de los doce factores y "
     "mantiene **cero secretos en el repositorio**: en producción los valores provienen de Azure Key "
     "Vault vía Managed Identity.")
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

para("La configuración se lee una sola vez al arranque y se expone como un objeto inmutable; el "
     "microservicio de IA se localiza por IA_URL (en docker-compose, el nombre de servicio http://ia:8000):")
code('''export const config = {
  port: Number(process.env.PORT ?? 4000),
  jwtSecret: process.env.JWT_SECRET ?? "dev-secret-cardiodetect-change-me",
  accessTtlSec: Number(process.env.ACCESS_TTL_SEC ?? 900),          // 15 min
  refreshTtlSec: Number(process.env.REFRESH_TTL_SEC ?? 60*60*24*7), // 7 días
  iaUrl: process.env.IA_URL ?? "http://localhost:8000",
  iaServiceKey: process.env.IA_SERVICE_KEY ?? "",
};''')

h2("7.4 Modelo de dominio y tipos")
para("El backend define los tipos del dominio en un único módulo, alineados con el contrato OpenAPI y "
     "con el esquema de la base de datos. Los tipos clave son User/UserAuth, Patient, Study, Prediction, "
     "Anomaly, Validation, Prescription y AuditEntry. Por ejemplo, un estudio referencia a su paciente, "
     "su estado, la predicción de la IA y la validación del médico:")
code('''export interface Study {
  id: string;
  patient_id: string;
  image_url: string;
  status: "procesando" | "prediagnosticado" | "validado" | "no_procesado";
  created_at: string;
  prediction?: Prediction | null;
  validation?: Validation | null;
}''')
para("La separación entre User (datos públicos) y UserAuth (que añade passwordHash y signatureHash) "
     "evita filtrar credenciales: las respuestas de la API sólo exponen el User público.")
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
bullets([
    "**Cifrado en tránsito:** TLS 1.2+ en todos los extremos, HSTS, y redirección de HTTP a HTTPS.",
    "**Cifrado de datos sensibles:** PII de pacientes y contenido de recetas cifrados a nivel de "
    "aplicación (≥128 bits; recomendado AES-256-GCM), con claves en Azure Key Vault. PostgreSQL y Blob "
    "con cifrado en reposo del proveedor.",
    "**Gestión de secretos:** Key Vault para claves de cifrado, secretos TOTP de firma, la X-Service-Key "
    "de la IA y las cadenas de conexión; acceso vía Managed Identity. **Cero secretos en el repositorio** "
    "(sólo .env.example).",
])

h2("7.15.6 Controles transversales (OWASP y anti-abuso)")
bullets([
    "**OWASP Top 10:** validación de entrada, prevención de inyección, control de acceso, cabeceras de "
    "seguridad y dependencias sin CVEs (auditoría en CI).",
    "**Anti-abuso:** rate limiting y protección de fuerza bruta en login, verificación TOTP y firma.",
    "**Superficie de la IA:** microservicio no expuesto públicamente + X-Service-Key; stateless.",
    "**Imágenes de ECG:** acceso vía backend o SAS de corta duración; sin URLs públicas permanentes.",
])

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
para("El módulo de Inteligencia Artificial es el componente que da sentido clínico a CardioDetect: "
     "convierte la **fotografía de un ECG impreso en papel** en un **prediagnóstico** con su confianza "
     "por clase y la localización de las anomalías que lo sustentan. Es importante subrayar, desde el "
     "inicio, que la IA **no diagnostica**: emite una sugerencia que el médico revisa y decide "
     "(Human-in-the-Loop). Este capítulo explica, paso a paso, cómo se obtiene la señal a partir de la "
     "imagen, cómo se transforma en variables medibles, cómo se clasifica y cómo se justifican y validan "
     "los resultados.")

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
para("El diseño prioriza tres cualidades: **seguridad clínica** (nunca emitir un diagnóstico automático; "
     "rechazar imágenes que no son ECG), **interpretabilidad** (poder explicar por qué se predice una "
     "clase) y **bajo costo de cómputo** (inferencia en CPU, por debajo de 5 s por imagen, RNF-05).")

h2("8.2 Las dos partes de la IA")
para("La IA se divide en dos partes con prioridades distintas:")
bullets([
    "**Parte 1 — Escaneo del documento.** Recortar y enderezar la foto del ECG en papel (al estilo de un "
    "escáner de documentos), detectando los bordes del papel. Se aplica sobre todo en la app móvil al "
    "tomar la foto (Android ML Kit Document Scanner on-device; respaldo en OpenCV). Cobra importancia con "
    "fotos reales de celular.",
    "**Parte 2 — Pipeline del modelo.** De la señal extraída a las features, la clasificación con XGBoost "
    "y el servicio /predict. Es la **ruta crítica**, porque desbloquea al backend y a la web a través del "
    "contrato /predict, y es el foco de este capítulo.",
])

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
para("El clasificador no opera sobre la curva cruda, sino sobre un **vector de variables (features)** "
     "que la resumen. El extractor (build_features) convierte cada imagen —sus 13 derivaciones— en una "
     "**única fila** de aproximadamente **299 features**, combinando dos familias:")
bullets([
    "**Features estadísticas** (siempre calculables, con NumPy/SciPy): media, desviación, rango, "
    "amplitud pico a pico, energía, etc., por derivación.",
    "**Features clínicas** (best-effort, con neurokit2/SciPy): frecuencia cardiaca (FC), intervalo RR, "
    "amplitudes de las ondas R, S y T, y desnivel del segmento ST. Se apoyan en la detección de los "
    "picos R para segmentar los latidos.",
])
para("Cuando una derivación no permite calcular una feature clínica (por ejemplo, por baja calidad), el "
     "valor queda como NaN, que **XGBoost maneja de forma nativa** sin imputación. Además de la matriz de "
     "features, esta fase genera un **baseline** con la media y desviación de cada feature para la clase "
     "Normal, que alimentará al localizador de anomalías.")
para("El análisis exploratorio confirma que varias features clínicas **separan las clases** de forma "
     "visible —por ejemplo el desnivel ST en V2 o la amplitud de la onda T en V5— lo que respalda la "
     "elección de features clínicas frente a píxeles crudos:")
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
para("Para dar **explicabilidad**, el modelo no sólo dice qué clase predice, sino **dónde** están las "
     "señales anómalas. El localizador compara las features clínicas de la imagen contra el baseline de "
     "la población Normal mediante un **z-score**: si una feature vigilada (amplitud R, onda T, complejo "
     "QRS, desnivel ST) se desvía más de un umbral (|z| ≥ 3 por defecto), se marca como anomalía en su "
     "derivación. Cada anomalía lleva una etiqueta legible, su z-score y el **bounding box** de la celda "
     "de esa derivación sobre la imagen, para que la web lo dibuje encima del trazo:")
code('''{ "lead": "aVR", "label": "Desnivel ST", "z": -7.73, "bbox": [400, 0, 400, 276] }''')
image("ia-mi-overlay.jpg", 15.5, "Localización de anomalías sobre un ECG de clase MI (regiones marcadas por z-score).")

h2("8.11 Compuerta de validez de la señal")
para("Un requisito de **seguridad clínica** es no emitir un prediagnóstico cuando la imagen no es un ECG "
     "(una foto en blanco, ruido o un documento cualquiera). La compuerta de validez (signal_quality) "
     "evalúa la señal extraída con umbrales **calibrados con datos reales** y decide si es un ECG "
     "plausible antes de clasificar:")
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

h2("8.12 El contrato /predict")
para("La salida del modelo se entrega con un contrato estable, que el backend persiste y la web "
     "interpreta:")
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
para("Reuniendo todo lo anterior, el recorrido completo de una imagen hasta el prediagnóstico es:")
bullets([
    "**1)** Se recibe la imagen del ECG (y, en móvil, se recorta/endereza con el escáner de documento).",
    "**2)** El analizador por capas detecta el cuadriculado, las filas, las columnas y las 12 "
    "derivaciones + ritmo, y extrae la trayectoria de cada trazo en píxeles.",
    "**3)** Se detecta el pulso de calibración y se calculan los factores píxel→mV y píxel→s.",
    "**4)** La señal se convierte a unidades físicas y se organiza en 13 derivaciones × 500 muestras.",
    "**5)** La compuerta de validez comprueba que la señal sea un ECG plausible; si no, responde 422.",
    "**6)** Se calculan ~299 features (estadísticas + clínicas) que resumen la imagen en una fila.",
    "**7)** XGBoost produce la probabilidad de cada clase; la mayor es el prediagnóstico.",
    "**8)** El localizador marca las anomalías por z-score con su etiqueta y su bbox.",
    "**9)** Se devuelve el contrato /predict; el backend lo persiste y el médico lo revisa (HITL).",
])

h2("8.14 Entrenamiento y evaluación")
para("El clasificador se entrena con un split estratificado y validación cruzada de 5 particiones. Las "
     "métricas obtenidas sobre el dataset son altas, y el recall por clase se estimó con una CV repetida "
     "(5×5 = 25 particiones) con intervalos de confianza:")
table(
    ["Métrica", "Valor"],
    [
        ["Exactitud (CV 5-fold)", "0.949 ± 0.023"],
        ["F1-macro (CV)", "0.944"],
        ["Exactitud (holdout)", "0.978"],
        ["Recall MI (infarto)", "1.000"],
        ["Recall Normal", "0.989"],
        ["Recall PMI", "0.965"],
        ["Recall HB", "0.921"],
    ],
    widths=[6, 3],
)
image("nb-confusion.png", 16.0, "Matriz de confusión sobre el conjunto de prueba y curvas ROC one-vs-rest por clase.")
para("La matriz de confusión muestra que los errores residuales se concentran entre HB y Normal/PMI, "
     "mientras que **MI no presenta falsos negativos**. Para estimar el recall con incertidumbre, se "
     "repitió la validación cruzada (5×5 = 25 particiones) y se calculó el intervalo de confianza al 95 %:")
image("nb-recall-cv.png", 12.0, "Recall (sensibilidad) por clase con IC95 % en CV repetida 5×5; MI resaltado.")
para("La **prioridad de recall** es una decisión clínica (ADR-005): es preferible una falsa alarma que "
     "dejar pasar un infarto. Por eso el modelo de producción usa pesos balanceados y un ajuste del "
     "umbral de MI que lleva su recall a 1.0.")

h2("8.15 Análisis de validez (shortcut learning)")
para("Métricas tan altas obligan a una pregunta honesta: ¿aprende el modelo cardiología real o un "
     "**atajo** del dataset? Se investigó empíricamente con experimentos de control, entrenando con "
     "subconjuntos de features:")
table(
    ["Configuración", "Exactitud (CV)", "Interpretación"],
    [
        ["Sólo calibración", "0.315", "≈ azar (0.25): el atajo NO está en la adquisición"],
        ["Sólo offset (nivel absoluto)", "0.919", "Ambiguo; prescindible"],
        ["Sólo morfología", "0.974", "≈ modelo completo (0.975): señal diagnóstica genuina"],
        ["Modelo completo", "0.975", "Referencia"],
    ],
    widths=[3.6, 2.4, 5.0],
)
image("nb-validez.png", 13.0, "Prueba de control: ¿de dónde viene la exactitud? Sólo-calibración cae al azar; sólo-morfología iguala al modelo completo.")
para("La conclusión es doble: hay **señal diagnóstica real** (la morfología sola casi iguala al modelo "
     "completo) y, por robustez, el **modelo de producción usa la configuración de morfología** —igual "
     "de exacta pero menos dependiente de peculiaridades de escaneo. Aun así, se documenta que el dataset "
     "es “demasiado limpio” frente a fotos reales, y que la prueba de fuego es la validación externa "
     "(riesgo R-05).")

h2("8.16 Interpretabilidad del modelo (SHAP)")
para("Un requisito clínico es poder explicar **por qué** el modelo predice una clase. Además del "
     "localizador de anomalías por z-score (§8.10), se analizó la importancia global de las features con "
     "**SHAP** (Shapley Additive Explanations), que atribuye a cada variable su contribución media a la "
     "salida del modelo, desglosada por clase:")
image("nb-shap.png", 11.5, "Importancia global de features (SHAP), desglosada por clase.")
para("El resultado es tranquilizador desde el punto de vista clínico: entre las features más influyentes "
     "aparecen magnitudes con **significado cardiológico** —amplitud de la onda T (V4_t_amp), desnivel "
     "del segmento ST (V4_st_level), amplitud del QRS, frecuencia cardiaca y variabilidad del ritmo— y no "
     "artefactos de adquisición. Esta interpretabilidad es una de las razones de peso para elegir un "
     "modelo de árboles frente a una red profunda: se puede auditar qué mira el modelo.")

h2("8.17 Por qué ML clásico y no Deep Learning")
para("Se comparó XGBoost contra otras cinco familias de ML (Random Forest, Regresión Logística, SVM-RBF, "
     "MLP y k-NN) sobre las mismas features y con la misma validación cruzada, midiendo no sólo la "
     "exactitud sino también el **costo**: tiempo de entrenamiento, latencia de inferencia y tamaño del "
     "modelo. Ésta es la evidencia que respalda la elección:")
image("nb-mlcomp.png", 16.0, "Comparación de modelos de ML: exactitud por familia (izq.) y exactitud frente a costo de inferencia (der.).")
para("Random Forest alcanza una exactitud marginalmente superior (0.977 frente a 0.974) pero con una "
     "**latencia de inferencia notablemente mayor**; XGBoost se sitúa en el mejor punto de equilibrio "
     "entre exactitud y costo, que es precisamente el criterio que impone el RNF-05 (< 5 s por imagen) y "
     "el escalado a cero. Frente al Deep Learning, el ML clásico requiere menos datos, corre en CPU sin "
     "GPU y es interpretable (§8.16 y §4.9). El Deep Learning queda como trabajo futuro condicionado, y "
     "de aplicarse sería una CNN 1D sobre la **señal**, no sobre los píxeles.")

h2("8.18 Robustez")
para("Para estimar la resistencia del extractor a imágenes imperfectas, se sometió el pipeline a "
     "**8 tipos de degradación × 4 severidades** (iluminación, rotación, ruido, desenfoque, etc.) con un "
     "arnés reproducible. También se probó con ECG reales de baja calidad descargados de repositorios "
     "abiertos, midiendo objetivamente su calidad frente a las imágenes del dataset:")
image("nb-quality-web.png", 16.0, "Evaluación objetiva de calidad: ECG reales de la web frente a las imágenes del dataset.")
para("Sobre esas imágenes retadoras se aplica el **preprocesamiento robusto**, que recorta el documento, "
     "corrige la inclinación (deskew) y mejora el contraste antes de intentar la extracción:")
image("nb-preproc.png", 16.0, "Etapas del preprocesamiento robusto: recorte del documento, enderezado y realce de contraste.")
para("Cuando el layout fijo 3×4 del dataset no se detecta, entra en juego un **extractor genérico "
     "layout-agnóstico** que recupera la traza por el centroide de píxeles oscuros por columna, con una "
     "cobertura del 95–100 % en las imágenes de prueba:")
image("nb-extractor.png", 15.0, "Extractor de traza genérico (layout-agnóstico) sobre ECG reales de baja calidad.")
para("Se documenta de forma honesta que la fidelidad física (mV calibrados, 12 derivaciones) **depende "
     "del layout**: en otros formatos el pipeline cae al extractor de respaldo. La robustez total "
     "requiere el escáner de documento y la detección automática de layout (trabajo futuro).")

h2("8.19 Servicio y despliegue")
para("El modelo se sirve como microservicio **FastAPI** con dos endpoints: /health (sonda de salud con "
     "model_loaded) y /predict (recibe la imagen, devuelve el contrato). Es **stateless**: no persiste "
     "nada; el almacenamiento es responsabilidad del backend. Se empaqueta en **Docker** y se despliega "
     "en **Azure Container Apps con scale-to-zero**; se autentica con **X-Service-Key** por la red "
     "interna y cumple el presupuesto de latencia (medido ~300–870 ms por imagen, muy por debajo de los "
     "5 s del RNF-05). La versión del modelo (model_version) viaja en cada respuesta y se persiste para "
     "trazabilidad y pruebas de no-regresión.")

h2("8.20 Limitaciones y validación externa")
para("El modelo es un **prototipo académico**, no revisado por especialistas ni certificado como "
     "dispositivo médico. Su principal limitación conocida es la **brecha de dominio**: el dataset de "
     "entrenamiento es sensiblemente más limpio que una fotografía real de celular. La comparación es "
     "elocuente —una imagen del dataset frente a una foto real presenta un orden de magnitud de "
     "diferencia en nitidez—:")
image("nb-domaingap.png", 16.0, "Brecha de dominio: imagen del dataset (limpia) frente a una fotografía real de menor calidad.")
para("Esa diferencia se traslada a la señal extraída: la traza recuperada de la foto real es más ruidosa "
     "y menos fiel que la del dataset, lo que explica por qué las métricas de laboratorio no pueden "
     "extrapolarse sin más al uso real:")
image("nb-signal-gap.png", 14.0, "Señal extraída (derivación II) de ambas imágenes superpuesta: el efecto de la brecha de dominio.")
para("La ruta de validación externa está "
     "documentada: (1) validar con **fotos reales de celular** (R-05), apoyándose en el escáner de "
     "documento; y (2) contrastar con **PTB-XL** (señal cruda, otra modalidad). Estas validaciones son "
     "condición para elevar la confianza en las métricas antes de cualquier uso más allá del académico.")

# =====================================================================
# 9. FRONTEND (DESARROLLO)
# =====================================================================
page_break()
h1(9, "Frontend")
para("El frontend es la **plataforma web del médico**: la superficie donde el prediagnóstico de la IA se "
     "convierte en una decisión clínica. Este capítulo abre la línea de **Desarrollo** del documento y se "
     "centra en cómo está construido el frontend —su tecnología, estructura, sistema de diseño, "
     "enrutamiento, pantallas, componentes y pruebas— justificando cada decisión. Las figuras muestran "
     "los diseños de referencia (web/diseno-figma) que el código implementa con fidelidad.")

h2("9.1 Objetivos y alcance")
para("El frontend persigue tres objetivos: (1) poner el **flujo Human-in-the-Loop** en el centro, dejando "
     "visualmente claro que la IA sugiere y el médico decide; (2) ofrecer **explicabilidad**, mostrando no "
     "sólo la clase predicha sino dónde y por qué; y (3) mantener una **experiencia consistente y "
     "robusta**, con cada pantalla resuelta también en sus estados de carga, error y vacío. Su alcance "
     "cubre el acceso (login), el triaje (panel), la gestión de pacientes y expedientes, el estudio con "
     "validación HITL y la emisión de recetas.")

h2("9.2 Stack y justificación")
para("El frontend se construye con **React + Vite + TypeScript** y un conjunto **deliberadamente mínimo** "
     "de dependencias. La ausencia de librerías pesadas de estado o de componentes es una decisión "
     "consciente: para el tamaño del proyecto, reducen control y añaden superficie sin un beneficio claro.")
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
para("El tema visual no se improvisa: los **design tokens** (colores, radios, sombras, tipografía) se "
     "extrajeron directamente de los diseños SVG y viven en theme.css como variables CSS, garantizando "
     "fidelidad con el enmaquetado y consistencia en toda la app. El color codifica gravedad clínica "
     "(rojo = infarto/urgente, verde = normal, ámbar = intermedio):")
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
para("La pantalla de estudio es la más rica y el corazón del producto. Muestra el trazado del ECG con "
     "**recuadros de anomalías** superpuestos (posicionados a partir del bbox que devuelve la IA, "
     "escalado al tamaño renderizado), el prediagnóstico con **barras de confianza por clase**, y los "
     "controles de decisión del médico: autorizar, denegar o corregir la clase.")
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
para("Debajo, un **panel de análisis** explica el hallazgo en cuatro bloques: dónde y qué es anómalo, "
     "qué tan lejos de lo normal está (z-score con umbral marcado), las señales digitalizadas de las "
     "derivaciones anómalas (con la II de referencia) y una explicación paso a paso de cómo se reconoce "
     "el patrón. La decisión del médico se registra y la interfaz refleja el estado validado.")

h2("9.13 Componentes reutilizables")
para("La UI se apoya en componentes pequeños y reutilizables. ClassBadge traduce la clase técnica a una "
     "etiqueta legible con su color; SignalChart dibuja una **mini-gráfica SVG** de una señal (mV vs s) "
     "sin dependencias, normalizando los valores al área de dibujo y trazando la línea base en cero:")
code('''export function ClassBadge({ cls }) {
  const LABELS = { MI: "Infarto (MI)", HB: "Latido anormal",
                   PMI: "Historial MI", Normal: "Normal" };
  return <span className={`badge badge-${cls}`}>{LABELS[cls] ?? cls}</span>;
}''')

h2("9.14 Los cuatro estados en el frontend")
para("Fiel al enmaquetado, cada pantalla resuelve sus cuatro estados. El **estado de carga** aparece "
     "mientras llega la respuesta (por ejemplo, la IA analizando); el **estado vacío** guía cuando aún no "
     "hay datos; y el **estado de error** explica qué pasó y cómo recuperarse, en lugar de un mensaje "
     "genérico:")
image("fe-analizando.png", 13.0, "Estado de carga: la IA analizando el ECG (18-estudio-ia-analizando).")
image("fe-vacio.png", 13.0, "Estado vacío: panel sin estudios recientes (20-dashboard-vacio).")
image("fe-login-error.png", 13.0, "Estado de error: credenciales inválidas en el acceso (08-login-error).")

h2("9.15 Recetas y firma")
para("El flujo de recetas está diseñado y su cliente de API implementado (creación contra el catálogo "
     "oficial y firma con segunda credencial). La receta se compone sólo con claves del Cuadro Básico "
     "(sin texto libre, NOM-024) y la firma se realiza mediante un modal de confirmación que exige la "
     "credencial de firma:")
image("fe-receta.png", 16.0, "Emisión de receta estructurada contra el catálogo (06-receta).")
image("fe-firma.png", 15.5, "Modal de firma electrónica de la receta (07-firma-modal).")

h2("9.16 Cliente de API y manejo de errores")
para("La comunicación con el backend se centraliza en un **cliente tipado** (api.ts) que adjunta el "
     "token, serializa el cuerpo y traduce los errores HTTP a una excepción con su código, para que las "
     "pantallas reaccionen de forma específica (por ejemplo, distinguir un 401 de un 422). Esta "
     "integración se detalla en el capítulo de Integración; aquí basta señalar que el frontend nunca "
     "habla con la IA ni con la base de datos directamente, sólo con la API.")

h2("9.17 Accesibilidad y experiencia")
bullets([
    "**Etiquetas asociadas** (label/for) y campos con tipos semánticos (email, password).",
    "**Mensajes de error accesibles** con role=\"alert\" para lectores de pantalla.",
    "**Color con respaldo textual:** la gravedad siempre lleva etiqueta, no depende sólo del color.",
    "**Estados de botón** (deshabilitado, “enviando…”) que evitan envíos dobles y comunican progreso.",
    "**Recorridos cortos** hacia las tareas frecuentes (revisar y decidir) desde el triaje.",
])

h2("9.18 Rendimiento")
para("Vite produce un build optimizado y ofrece recarga en caliente durante el desarrollo. El uso de "
     "estado local con hooks (sin un store global pesado) y de componentes ligeros mantiene el bundle "
     "pequeño y el renderizado ágil. La búsqueda con debounce y la carga de datos bajo demanda por "
     "pantalla evitan trabajo innecesario tanto en el cliente como en el servidor.")

h2("9.19 Pruebas del frontend")
para("El frontend se prueba con **Vitest + Testing Library**, con enfoque en el comportamiento observable "
     "por el usuario (no en detalles internos). Por ejemplo, la suite del Login verifica que se muestra el "
     "formulario, que al enviar se pasan las credenciales y que un 401 produce un mensaje de error:")
code('''it("muestra error si las credenciales son inválidas", async () => {
  loginMock.mockRejectedValueOnce({ status: 401 });
  renderLogin();
  await userEvent.type(screen.getByLabelText(/correo/i), "x@y.z");
  await userEvent.type(screen.getByLabelText(/contraseña/i), "mala");
  await userEvent.click(screen.getByRole("button", { name: /ingresar/i }));
  expect(await screen.findByRole("alert")).toHaveTextContent(/incorrectos/i);
});''')

h2("9.20 Estado de implementación y trabajo futuro")
para("Están implementadas en React las pantallas de Login, Panel, Pacientes, Expediente (con subida de "
     "ECG) y Estudio (con HITL, overlay de anomalías, confianza y panel de análisis con señales). El "
     "flujo de recetas y firma está diseñado y su cliente de API listo; su implementación en la interfaz "
     "es el siguiente paso, junto con detalles del diseño de referencia (zoom del trazado, factores SHAP, "
     "más ítems de navegación) que se incorporarán de forma incremental sin cambiar la arquitectura del "
     "frontend.")

# =====================================================================
# 10. INTEGRACION (DESARROLLO)
# =====================================================================
page_break()
h1(10, "Integración")
para("La integración es lo que convierte cuatro componentes independientes —web, móvil, backend e IA— "
     "en un sistema. En CardioDetect la integración no se improvisa: se apoya en **contratos explícitos** "
     "congelados antes de programar, de modo que cada componente pueda desarrollarse y probarse por "
     "separado y, aun así, encajar cuando se conectan. Este capítulo describe cómo se integran las "
     "piezas: los contratos, el cliente de API del frontend, el proxy de desarrollo, la conexión del "
     "backend con la IA y los datos, el flujo extremo a extremo, el manejo de errores a través de las "
     "fronteras, el entorno local con Docker y la integración continua.")

h2("10.1 Integración por contratos")
para("El principio rector es **integrar contra contratos, no contra implementaciones**. Mientras un "
     "componente no está listo, los demás trabajan contra un contrato (mockeable) que fija exactamente "
     "las formas de petición y respuesta. Esto desacopla los calendarios de los tres integrantes y hace "
     "que la integración final sea una verificación, no una sorpresa.")
image("diag-integracion.png", 16.6, "Mapa de integración: los clientes sólo hablan con la API; la API orquesta datos e IA por contratos.")

h2("10.2 Los tres contratos")
para("Toda la integración del sistema se sostiene sobre tres contratos, cada uno con su artefacto y su "
     "consumidor:")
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
para("El frontend integra con el backend a través de un **cliente HTTP tipado** (api.ts) que centraliza "
     "tres responsabilidades: adjuntar el token de sesión (Bearer), serializar el cuerpo (JSON o "
     "multipart) y **traducir los errores HTTP** a una excepción con su código, para que las pantallas "
     "reaccionen de forma específica. El cliente usa rutas relativas bajo /api:")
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
para("Cada operación del dominio es un método del cliente (login, patients, study, createStudy, "
     "validate, createPrescription, signPrescription…), lo que mantiene la integración en un solo lugar "
     "y tipada de extremo a extremo.")

h2("10.4 El proxy de desarrollo (Vite)")
para("En desarrollo, el frontend (puerto 5173) y el backend (puerto 4000) son orígenes distintos, lo que "
     "normalmente dispararía problemas de **CORS**. En lugar de relajar la seguridad, se usa el **proxy "
     "de Vite**: las rutas /api y /samples se reenvían al backend, de modo que para el navegador todo "
     "proviene del mismo origen. Es una decisión de integración limpia que evita configurar CORS en el "
     "cliente:")
code('''// vite.config.ts
server: {
  port: 5173,
  proxy: {
    "/api":     { target: "http://localhost:4000", changeOrigin: true },
    "/samples": { target: "http://localhost:4000", changeOrigin: true },
  },
}''')

h2("10.5 Integración backend ↔ IA")
para("El backend integra con el microservicio de IA a través de un cliente dedicado (iaClient) que "
     "reenvía la imagen como **multipart** a POST /predict, adjunta la clave de servicio **X-Service-Key** "
     "cuando está configurada, y —crucialmente— **distingue un fallo de red (503, IA inaccesible) de un "
     "rechazo del servicio** (por ejemplo, 422 de imagen no válida):")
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
para("La IA se localiza por la variable de entorno IA_URL, lo que permite apuntar al servicio local, al "
     "de docker-compose (http://ia:8000) o al de la nube sin tocar el código.")

h2("10.6 Integración backend ↔ datos")
para("El backend es el único que integra con la capa de datos: **PostgreSQL** para el modelo relacional, "
     "**Blob Storage** para las imágenes (la base sólo guarda su URL) y **Key Vault** para los secretos "
     "(incluida la propia X-Service-Key de la IA y las cadenas de conexión), accedido mediante Managed "
     "Identity. Esta centralización es también una decisión de seguridad: no hay rutas directas de los "
     "clientes ni de la IA hacia los datos.")

h2("10.7 Flujo de integración extremo a extremo")
para("La integración completa se ejercita en el flujo HITL: un cliente sube el ECG, el backend lo "
     "almacena y llama a la IA, persiste la predicción y el médico decide. Cada salto cruza una frontera "
     "de integración distinta:")
image("diag-flujo-hitl.png", 16.6, "Secuencia de integración: de la captura a la validación médica.")
bullets([
    "**Cliente → API:** POST /studies (multipart, JWT) — frontend ↔ backend.",
    "**API → Blob:** almacenamiento de la imagen — backend ↔ datos.",
    "**API → IA:** POST /predict (X-Service-Key) — backend ↔ IA.",
    "**API → PostgreSQL:** persistencia de la predicción — backend ↔ datos.",
    "**Médico → API:** POST /studies/{id}/validate — frontend ↔ backend.",
])

h2("10.8 Manejo de errores a través de fronteras")
para("Una integración robusta define qué ocurre cuando algo falla en cada frontera. Los códigos se "
     "propagan con significado, de modo que el error nace en un componente y llega al usuario como un "
     "mensaje accionable:")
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
para("El sistema completo se integra en local con **docker-compose**, que levanta los tres servicios y "
     "los conecta: la IA en el puerto 8000, el backend apuntando a ella con IA_URL=http://ia:8000, y el "
     "frontend sobre el backend. El **orden de arranque** se controla con depends_on y un **healthcheck** "
     "de la IA, de modo que el backend no arranca hasta que la IA responde:")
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
para("La integración se verifica de forma automática en **GitHub Actions**. Cada componente tiene su "
     "trabajo de pruebas, y un trabajo de build de Docker confirma que las imágenes compilan; el "
     "despliegue a Azure queda condicionado (gated):")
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
para("Que cada Pull Request corra todos estos trabajos garantiza que un cambio en un componente no rompe "
     "silenciosamente su integración con los demás.")

h2("10.12 Contratos ejecutables y mocks")
para("Como los contratos son machine-readable (OpenAPI), pueden servirse como **mocks** (por ejemplo con "
     "Prism), devolviendo respuestas realistas. Esto permitió al frontend integrarse contra la API antes "
     "de que el backend existiera, y al backend validar su cliente de IA contra el contrato /predict "
     "antes de desplegar la IA. La integración así se prueba de forma incremental, no sólo al final.")

h2("10.13 Integración de la app móvil")
para("La app móvil del paciente se integra con **el mismo backend** y el mismo contrato OpenAPI que la "
     "web, reutilizando la infraestructura de integración. Para ello, el backend incorpora el rol "
     "**paciente** y rutas orientadas al propio usuario (por ejemplo, subir un estudio sin patient_id, "
     "usando su expediente vinculado). El móvil no habla con la IA ni con la base directamente: como la "
     "web, sólo con la API.")

h2("10.14 Resultado integrado")
para("La integración está **verificada de extremo a extremo**: subir un ECG desde la web produce una "
     "llamada real a la IA y un prediagnóstico persistido que el médico valida. La pantalla de estudio "
     "muestra el resultado integrado —imagen, clase, confianza y anomalías provenientes de la IA— dentro "
     "de la interfaz del frontend:")
image("fe-estudio.png", 16.0, "Resultado integrado: la salida de la IA renderizada en el frontend, lista para validación.")

h2("10.15 Seguridad de la integración")
bullets([
    "**Clientes → API:** siempre HTTPS + JWT; la sesión viaja en el token, no en cookies de servidor.",
    "**API → IA:** clave de servicio X-Service-Key por **red interna**; la IA no se expone a Internet.",
    "**API → datos:** secretos y cadenas de conexión en Key Vault (Managed Identity); nada en el repo.",
    "**Imágenes:** servidas por el backend o con SAS de corta duración, sin URLs públicas permanentes.",
])

h2("10.16 Versionado y evolución")
para("La integración evoluciona sin romper a los consumidores gracias al versionado explícito: la "
     "versión de la API y la del modelo de IA (model_version, persistida en cada predicción) viajan en "
     "las respuestas. Los cambios sobre los contratos congelados se gestionan por control de cambios, de "
     "modo que un ajuste se comunica y versiona antes de afectar a quien integra. Así, el sistema puede "
     "sustituir piezas —la persistencia de memoria a PostgreSQL, o el backend por otra implementación— "
     "manteniendo intacta la integración.")

# =====================================================================
# 11. AUTENTICACION (DESARROLLO)
# =====================================================================
page_break()
h1(11, "Autenticación")
para("La autenticación es la base de confianza del sistema: determina **quién** entra y **qué** puede "
     "hacer. En un producto clínico que maneja datos sensibles y emite recetas, no basta con una "
     "contraseña; por eso CardioDetect adopta un grado de seguridad **Reforzado (orientado a NOM-024)** "
     "con autenticación en **dos niveles**: el inicio de sesión con múltiple factor y una "
     "**autenticación reforzada** independiente para firmar recetas. Este capítulo justifica y detalla "
     "el modelo de identidad, el flujo de login, la gestión de sesión, la firma reforzada, la "
     "verificación de cédula y su implementación.")

h2("11.1 Grado de seguridad y decisiones")
para("El modelo de autenticación se definió con el equipo como un conjunto de decisiones explícitas:")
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
para("El segundo factor es **obligatorio para médico y paciente**, mediante una app autenticadora "
     "**TOTP** (Google Authenticator / Microsoft Authenticator), conforme al estándar abierto RFC 6238. "
     "Exigir MFA también al paciente es una decisión consciente: se asume la fricción adicional a cambio "
     "de proteger datos clínicos, e incluye guía de enrolamiento en el primer acceso. TOTP es un estándar "
     "abierto: no se contrata nada con Google ni tiene costo.")

h2("11.4 Protocolo OIDC / OAuth 2.0")
para("El flujo de login usa **OpenID Connect / OAuth 2.0** con **Authorization Code + PKCE** desde la web "
     "(React, MSAL) y el móvil (MSAL Android). Con PKCE, el cliente es público y **nunca maneja la "
     "contraseña contra el backend**. El backend recibe el **JWT de acceso** emitido por Entra y lo "
     "**valida**: verifica la firma con el **JWKS** del tenant, y comprueba el emisor (iss), la audiencia "
     "(aud) y la expiración, extrayendo el rol de los claims.")
bullets([
    "**Cliente:** obtiene el token vía el flujo OIDC (Authorization Code + PKCE).",
    "**Backend:** valida firma (JWKS), iss, aud y exp; no emite tokens de login.",
    "**Sesión:** access token de vida corta; el refresh lo gestiona Entra; el logout invalida la sesión.",
])

h2("11.5 Roles y autorización")
para("La autorización distingue tres roles —**patient**, **doctor** y **admin**— mapeados desde los "
     "claims de Entra o el perfil del backend. El acceso se resuelve por rol y por **propiedad del "
     "recurso**: aislamiento por doctor_id (un médico sólo ve a sus pacientes; un paciente sólo lo suyo) "
     "y autorización a nivel de recurso. El rol admin gobierna la verificación de cédulas.")

h2("11.6 Implementación de referencia (login)")
para("Para poder ejecutar y verificar el sistema sin el tenant de Entra, el backend "
     "implementa un login propio equivalente en estructura: valida credenciales y emite un **JWT de "
     "acceso** (corto) y uno de **refresco** (largo), ambos firmados y con el rol y el tipo de token. "
     "Esta implementación ilustra la mecánica que en producción realiza Entra:")
code('''export function signAccess(user: User): string {
  return jwt.sign({ sub: user.id, role: user.role, type: "access" },
    config.jwtSecret, { expiresIn: config.accessTtlSec });   // 15 min
}
export function verify(token: string): TokenPayload {
  return jwt.verify(token, config.jwtSecret) as TokenPayload;
}''')
para("Las contraseñas nunca se guardan en claro: se derivan con **scrypt** y una sal aleatoria por "
     "usuario, y se comparan en **tiempo constante** para evitar ataques de temporización:")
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
para("La ruta de login valida las credenciales, registra el intento (exitoso o fallido) en la bitácora y "
     "devuelve los tokens con el perfil público del usuario (sin credenciales):")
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

h2("11.7 Middleware de sesión y RBAC")
para("La sesión se aplica de forma transversal con middlewares: requireAuth valida el token (rechazando "
     "un refresh usado como access) y carga al usuario; requireDoctor restringe una ruta al rol médico. "
     "El control falla de forma segura (401/403) ante tokens ausentes, inválidos o de tipo incorrecto:")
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
para("El **access token** tiene vida corta (15 minutos por defecto) para limitar el daño si se filtra; el "
     "**refresh token** (7 días) permite renovar el acceso sin volver a introducir credenciales. Cuando "
     "el access expira, el cliente llama a /auth/refresh; el logout cierra la sesión:")
code('''authRouter.post("/auth/refresh", (req, res) => {
  const payload = verify(req.body.refresh_token);
  if (payload.type !== "refresh") return res.status(401).json({ message: "Tipo inválido." });
  const user = store.users.find((u) => u.id === payload.sub);
  res.json({ access_token: signAccess(user), refresh_token: signRefresh(user),
    token_type: "Bearer", expires_in: config.accessTtlSec, user: publicUser(user) });
});
authRouter.post("/auth/logout", (_req, res) => res.status(204).send());''')

h2("11.9 Autenticación en el frontend")
para("En el cliente, un **contexto de autenticación** (auth.tsx) mantiene el usuario y expone login y "
     "logout. Al iniciar, si hay token guardado, obtiene el perfil (GET /me); el token se conserva en "
     "localStorage y se adjunta a cada petición como Bearer. Las rutas privadas se envuelven en Protected, "
     "que redirige a /login sin sesión (ver el capítulo Frontend):")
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
para("Firmar una receta exige un **segundo factor dedicado y separado** del MFA de login (máxima "
     "separación de factores): un **TOTP de firma** que el médico registra como una entrada independiente "
     "en su app autenticadora. Al firmar, re-ingresa el código (step-up); el backend valida el TOTP "
     "(ventana ±1, anti-replay), comprueba que la **cédula esté verificada** y aplica **bloqueo temporal** "
     "tras varios intentos (423 Locked). El **no repudio** se logra ligando la firma a doctor + cédula + "
     "hash del contenido + timestamp en la bitácora append-only.")
image("fe-firma.png", 15.5, "Modal de firma electrónica con autenticación reforzada (07-firma-modal).")
para("El TOTP de firma se implementa con una librería estándar (RFC 6238), sin credenciales externas. El "
     "secreto se guarda **cifrado** (Key Vault), nunca en claro:")
code('''import { authenticator } from "otplib";
// Enrolamiento (una vez): el médico escanea el QR
const secret = authenticator.generateSecret();          // guardar CIFRADO (Key Vault)
const uri = authenticator.keyuri(medico.email, "CardioDetect (Firma)", secret);
// Al firmar (POST /prescriptions/{id}/sign):
const ok = authenticator.verify({ token: req.body.signature_totp, secret });
// ok -> registrar firma (doctor + cédula + hash receta + timestamp) en audit_log''')

h2("11.11 Verificación de cédula profesional")
para("La cédula profesional se verifica **manualmente por un administrador**: el médico la captura al "
     "darse de alta (estado pendiente), un usuario con rol admin la consulta en el Registro Nacional de "
     "Profesionistas / SEP y la marca verificada, registrando quién y cuándo. **Regla dura:** sólo los "
     "médicos con la cédula verificada pueden firmar recetas (pueden usar el resto de la plataforma "
     "antes). Toda verificación queda en la bitácora.")

h2("11.12 Anti-abuso")
para("Los puntos sensibles de autenticación —login, verificación TOTP y firma— están protegidos con "
     "**rate limiting** y protección de fuerza bruta, de modo que un atacante no pueda probar "
     "credenciales o códigos de forma masiva. Tras N intentos fallidos de firma, la cuenta se bloquea "
     "temporalmente (423 Locked). Estos controles forman parte del cumplimiento OWASP.")

h2("11.13 Cifrado y secretos")
bullets([
    "**En tránsito:** TLS 1.2+ en todos los extremos, con HSTS.",
    "**Secretos de autenticación:** claves de cifrado, **secretos TOTP de firma**, la X-Service-Key de la "
    "IA y las cadenas de conexión viven en **Key Vault**, accedidos vía Managed Identity.",
    "**Cero secretos en el repositorio** (sólo .env.example); los del entorno de demostración son "
    "credenciales locales cambiables por variables de entorno.",
])

h2("11.14 Auditoría de autenticación")
para("Cada evento de autenticación relevante se registra en la bitácora inmutable: **login** y "
     "**login fallido**, cambios de MFA (mfa_enrolled), verificación de cédula (license_verified) y firma "
     "de recetas (prescription_signed). Esto permite reconstruir quién intentó o realizó cada acción "
     "sensible. En la interfaz, un intento fallido produce un mensaje claro y accesible, sin revelar si "
     "el fallo fue del correo o de la contraseña:")
image("fe-login-error.png", 14.0, "Estado de error de autenticación: credenciales inválidas (08-login-error).")

h2("11.15 Impacto en la arquitectura")
para("El modelo de autenticación introduce un **componente lógico nuevo** —el tenant de Azure Entra "
     "External ID como proveedor de identidad— y el rol **admin**. El backend deja de emitir tokens de "
     "login y pasa a **validarlos**, y añade módulos de enrolamiento/validación del TOTP de firma, el "
     "gate de cédula y la verificación por administrador. Los clientes integran el flujo OIDC (MSAL).")

h2("11.16 Pruebas de autenticación")
para("La autenticación se cubre con pruebas específicas: el login exige MFA (no se emite sesión sin "
     "segundo factor); el backend rechaza JWT inválido, expirado o con aud incorrecto; la firma con TOTP "
     "correcto marca la receta firmada, la incorrecta responde 401 y N fallos 423; un médico sin cédula "
     "verificada no puede firmar (403); y no hay secretos en el repositorio (escaneo en CI). En el "
     "frontend, la suite del Login verifica el envío de credenciales y el mensaje de error ante un 401:")
code('''it("muestra error si las credenciales son inválidas", async () => {
  loginMock.mockRejectedValueOnce({ status: 401 });
  renderLogin();
  await userEvent.click(screen.getByRole("button", { name: /ingresar/i }));
  expect(await screen.findByRole("alert")).toHaveTextContent(/incorrectos/i);
});''')

h2("11.17 Estado de implementación y ruta")
para("El backend implementa hoy un login propio con JWT + scrypt, RBAC paciente/médico, "
     "refresh y firma con segunda credencial, todo verificado con pruebas. La **ruta a producción** "
     "sustituye el login propio por el flujo OIDC de **Entra con MFA**, cambia la contraseña de firma por "
     "**signature_totp**, y añade el rol admin, el gate de cédula y el 423. Estos cambios sobre los "
     "contratos congelados (openapi.yaml, schema.sql) se gestionan por control de cambios antes de "
     "aplicarse.")

# =====================================================================
# 12. CRUD (DESARROLLO)
# =====================================================================
page_break()
h1(12, "CRUD")
para("CRUD —crear, leer, actualizar y borrar (Create, Read, Update, Delete)— son las operaciones básicas "
     "sobre los datos. En CardioDetect, sin embargo, el CRUD tiene un carácter **clínico** que lo aparta "
     "del patrón habitual: muchas entidades son **inmutables o de sólo-inserción** (append-only), las "
     "actualizaciones se modelan como **transiciones de estado** con trazabilidad, y el **borrado está "
     "deliberadamente restringido** para preservar la integridad del expediente y la auditoría. Este "
     "capítulo describe y justifica cómo se implementa cada operación, a través de las tres capas "
     "(frontend → API → base de datos).")

h2("12.1 Entidades y matriz CRUD")
para("La siguiente matriz resume qué operaciones existen sobre cada entidad y cuáles se omiten a "
     "propósito. La ausencia de una operación es tan intencionada como su presencia:")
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

h2("12.2 La “D” restringida: borrado e integridad clínica")
para("En un sistema clínico no se **borra** un estudio, una predicción o una validación: hacerlo "
     "destruiría la historia del paciente y rompería la auditoría exigida por la normativa. Por eso el "
     "diseño evita el borrado como operación de usuario y lo sustituye por **estados** (por ejemplo, un "
     "estudio pasa a validado, no se elimina) y por **bitácora append-only**. El borrado físico sólo "
     "aparece a nivel de base de datos como **integridad referencial** en cascada: al eliminar un usuario "
     "o un paciente, sus registros dependientes se limpian de forma consistente, no como una acción "
     "clínica cotidiana:")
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
para("La lectura de listados alimenta el triaje y la gestión de pacientes. La lista de pacientes "
     "incorpora **búsqueda con antirrebote (debounce)** para no consultar en cada tecla, y resuelve el "
     "estado vacío cuando no hay coincidencias:")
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
para("La lectura de detalle abre el expediente (ficha, antecedentes, alergias e historial de estudios) y "
     "el estudio (predicción y validación). El acceso se verifica en cada lectura: sólo el médico "
     "responsable o el paciente dueño pueden leer un estudio:")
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
para("La creación más importante es la de un **estudio**: subir la imagen del ECG. Es una operación "
     "compuesta —crea el registro, almacena el binario y dispara la inferencia de la IA— pero para el "
     "usuario es un solo acto. El cliente envía multipart; el backend resuelve el paciente (RBAC), crea "
     "el estudio y persiste la predicción:")
code('''// frontend: crear estudio (multipart)
createStudy: (patientId, file) => {
  const fd = new FormData();
  fd.append("patient_id", patientId);
  fd.append("image", file);
  return req("POST", "/studies", fd, true);
},''')
para("El estudio nace en estado procesando y transita a prediagnosticado (o no_procesado si la IA falla), "
     "quedando registrado en la bitácora. La creación se diseñó para **no duplicar** registros ante "
     "reintentos.")

h2("12.7 Crear — receta")
para("La creación de una **receta** produce un borrador (draft) compuesto **sólo con claves del catálogo "
     "oficial** (sin texto libre, NOM-024). El backend rechaza cualquier clave de medicamento que no "
     "exista en el Cuadro Básico:")
image("fe-receta.png", 16.0, "Crear: receta estructurada contra el catálogo (06-receta).")
code('''const invalid = data.items.filter(
  (it) => !store.medications.some((m) => m.key === it.medication_key));
if (invalid.length)
  return res.status(422).json({ message: "Claves de medicamento no válidas." });
const rx = { id: randomUUID(), doctor_id: req.user!.id, patient_id: data.patient_id,
  items: data.items, status: "draft", signed_at: null, created_at: new Date().toISOString() };
store.prescriptions.push(rx);''')

h2("12.8 Crear — nota clínica")
para("Las **notas clínicas** del expediente son de **sólo-inserción**: se crean, no se editan ni "
     "borran, y guardan de forma automática el médico autor, la fecha y la hora. Así, el historial de "
     "anotaciones es trazable y no repudiable, y su creación queda además reflejada en la auditoría.")

h2("12.9 Actualizar — validación HITL")
para("La actualización central del sistema es la **validación** de un estudio: la decisión del médico "
     "(autorizar, denegar o corregir) que **transiciona el estado** del estudio a validado. No se "
     "sobrescribe la predicción de la IA —que permanece inmutable con su versión de modelo— sino que se "
     "añade la validación y se actualiza el estado:")
image("fe-estudio.png", 16.0, "Actualizar: validación HITL que transiciona el estado del estudio (05-estudio-ia).")
code('''const finalClass =
  action === "correct" ? corrected_class! :
  action === "deny"    ? "Normal" : predicted;
s.validation = { id: randomUUID(), doctor_id: req.user!.id, action,
  final_class: finalClass, note, validated_at: new Date().toISOString() };
s.status = "validado";
store.log(req.user!.email, `validate:${action}`, `study:${s.id}`);''')

h2("12.10 Actualizar — firma de receta")
para("La otra actualización relevante es la **firma** de una receta: su estado pasa de draft a signed y "
     "se sella el momento (signed_at). No se modifica el contenido al firmar; el cambio es de estado y "
     "queda ligado al médico y a la bitácora. En el modelo de seguridad, la firma exige el segundo factor "
     "(TOTP) descrito en el capítulo de Autenticación:")
code('''rx.status = "signed";
rx.signed_at = new Date().toISOString();
store.log(req.user!.email, "prescription_signed", `rx:${rx.id}`);''')

h2("12.11 Persistencia: memoria (demo) → PostgreSQL")
para("Las operaciones CRUD se apoyan en una **interfaz de almacenamiento** (store). La demostración usa "
     "una implementación en memoria, sembrada con datos de ejemplo; en producción se sustituye por "
     "**PostgreSQL** implementando el mismo esquema, sin cambiar la lógica de las rutas. Las lecturas de "
     "listados y detalle se traducen a consultas indexadas:")
code('''-- Leer: últimos estudios de un paciente (expediente / triaje)
SELECT s.id, s.status, s.created_at, p.predicted_class
FROM studies s
LEFT JOIN predictions p ON p.study_id = s.id
WHERE s.patient_id = $1
ORDER BY s.created_at DESC
LIMIT 20;''')

h2("12.12 Consistencia y estados")
para("En lugar de actualizaciones libres, las entidades siguen **máquinas de estado** deterministas que "
     "garantizan consistencia. El estudio transita procesando → prediagnosticado → validado (o "
     "no_procesado ante fallo, reintentable); la receta, draft → signed. Cada transición es una "
     "operación acotada, registrada en la auditoría, lo que evita estados intermedios inválidos.")
table(
    ["Entidad", "Estados", "Transición"],
    [
        ["studies", "procesando · prediagnosticado · validado · no_procesado", "creación → IA → validación"],
        ["prescriptions", "draft · signed", "creación → firma (TOTP)"],
    ],
    widths=[2.4, 5.6, 3.0],
)

h2("12.13 RBAC en cada operación")
para("Toda operación CRUD comprueba permisos por rol y por propiedad del recurso. La siguiente matriz "
     "resume quién puede realizar cada acción:")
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
para("Tras una escritura, el frontend **recarga** el recurso afectado para mostrar el estado real (por "
     "ejemplo, tras validar, el estudio se vuelve a cargar y aparece como validado), en lugar de asumir "
     "el resultado. Las lecturas resuelven sus estados de carga, vacío y error, de modo que la "
     "experiencia es predecible incluso cuando una operación tarda o falla.")

h2("12.15 Idempotencia y errores")
para("Las lecturas son idempotentes por naturaleza. En las escrituras, la creación de estudios evita "
     "duplicados ante reintentos, y los errores se propagan con su código para que la interfaz reaccione "
     "(por ejemplo, un 422 de clave de medicamento inválida se muestra junto al campo, y un 503 de IA "
     "inaccesible deja el estudio reintentable). Este manejo consistente hace que las operaciones sean "
     "seguras de reintentar.")

h2("12.16 Estado de implementación")
para("Están implementadas y verificadas las operaciones de lectura (pacientes, expediente, estudio), la "
     "creación de estudios con orquestación de la IA y la actualización por validación HITL. La creación "
     "de recetas y su firma están implementadas en el backend y su cliente; su interfaz completa y las "
     "notas clínicas son el siguiente paso. El borrado permanece intencionadamente fuera del alcance de "
     "usuario, coherente con la integridad clínica y la auditoría.")

# =====================================================================
# 13. VALIDACIONES (DESARROLLO)
# =====================================================================
page_break()
h1(13, "Validaciones")
para("Las validaciones son el mecanismo por el que el sistema se protege de datos incorrectos, "
     "incompletos o malintencionados. En CardioDetect no se concentran en un único punto: se aplican en "
     "**cinco capas** —interfaz, API, reglas de negocio, base de datos y modelo de IA— siguiendo el "
     "principio de **defensa en profundidad**. Este capítulo describe qué se valida en cada capa, con qué "
     "herramienta, qué se responde ante un fallo y por qué esa repetición aparente es deliberada.")

h2("13.1 Principio: validar en profundidad")
para("Una misma regla puede comprobarse varias veces a lo largo del recorrido de un dato. Por ejemplo, "
     "que la edad de un paciente sea plausible se valida en el formulario, en el esquema de la API y en "
     "una restricción CHECK de la base de datos. Esta redundancia **no es un descuido**: cada capa "
     "protege frente a un vector distinto. La validación de la interfaz mejora la experiencia pero es "
     "trivialmente evitable (basta con llamar a la API directamente); la de la API protege la lógica de "
     "negocio; y la de la base de datos es la última garantía de integridad, incluso ante un error de "
     "programación en las capas superiores.")
para("La regla práctica que sigue el proyecto es: **la interfaz valida para ayudar, el servidor valida "
     "para proteger, y la base de datos valida para garantizar**. Ninguna capa confía en que la anterior "
     "ya haya hecho el trabajo.")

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
para("El diagrama del ciclo de vida de una petición (§7.2) sitúa la validación de la API como el cuarto "
     "paso: después de autenticar y autorizar, y antes de ejecutar la lógica de dominio. Ese orden es "
     "intencionado: no se gasta esfuerzo validando el cuerpo de una petición que ni siquiera está "
     "autorizada.")

h2("13.3 Validación en la interfaz")
para("El frontend valida para **guiar al usuario y evitar viajes inútiles al servidor**. Usa la "
     "validación nativa del navegador (campos required, type=\"email\"), deshabilita los botones mientras "
     "una operación está en curso —evitando envíos duplicados— y muestra los errores de forma accesible "
     "con role=\"alert\", de modo que un lector de pantalla los anuncie:")
code('''<input id="email" className="input" type="email" required
       placeholder="doctor@hospital.mx"
       value={email} onChange={(e) => setEmail(e.target.value)} />
<button className="btn btn-primary" disabled={busy} type="submit">
  {busy ? "Ingresando…" : "Ingresar al panel"}
</button>
{error && <div className="alert alert-error" role="alert">{error}</div>}''')
para("Los mensajes se redactan para ser accionables y **sin filtrar información sensible**: ante "
     "credenciales incorrectas no se revela si el fallo fue del correo o de la contraseña, lo que evitaría "
     "enumerar cuentas válidas:")
image("fe-login-error.png", 14.5, "Validación en la interfaz: error de credenciales, claro y sin revelar qué campo falló.")

h2("13.4 Validación de entrada en la API")
para("Toda petición con cuerpo se valida contra un **esquema zod** antes de tocar la lógica de negocio. "
     "El esquema declara tipos, campos obligatorios y enumeraciones permitidas; una petición que no "
     "encaja se rechaza con 422 y el detalle por campo, sin llegar nunca a la base de datos ni a la IA:")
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
para("Declarar el esquema por separado de la lógica tiene una ventaja añadida: el esquema **documenta** "
     "el contrato de entrada y se mantiene alineado con el OpenAPI.")

h2("13.5 Límites de carga")
para("Las validaciones de tamaño protegen frente al agotamiento de recursos. La subida de imágenes se "
     "limita a **15 MB** en el middleware de multipart, y el cuerpo JSON a 2 MB. Superar el límite "
     "produce un 413 antes de procesar el contenido:")
code('''const upload = multer({ storage: multer.memoryStorage(),
                        limits: { fileSize: 15 * 1024 * 1024 } });   // 15 MB
app.use(express.json({ limit: "2mb" }));''')
para("Además se comprueba la presencia del archivo: una petición de estudio sin imagen se rechaza de "
     "inmediato, y un tipo de archivo no soportado produce un 415.")

h2("13.6 Validación de reglas de negocio")
para("Por encima de la forma de los datos están las **reglas del dominio**, que expresan lo que es válido "
     "en el contexto clínico. Las más relevantes son:")
bullets([
    "**Catálogo cerrado de medicamentos:** cada ítem de una receta debe referenciar una clave existente "
    "del Cuadro Básico; no se admite texto libre (NOM-024).",
    "**Coherencia de la validación HITL:** si la acción es corregir, la clase corregida es obligatoria.",
    "**Acceso al recurso (RBAC):** el paciente indicado debe existir y pertenecer al médico que realiza "
    "la operación; en caso contrario se rechaza.",
    "**Gate de cédula:** sólo un médico con la cédula verificada puede firmar recetas.",
])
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
para("La base de datos es la **última línea de defensa**, y la única que garantiza la integridad aunque "
     "una capa superior falle. El esquema declara tipos enumerados para los dominios cerrados, "
     "restricciones CHECK para los rangos, UNIQUE para lo que no puede repetirse y claves foráneas para "
     "la coherencia referencial:")
code('''CREATE TYPE ecg_class AS ENUM ('MI', 'HB', 'PMI', 'Normal');   -- dominio cerrado

CREATE TABLE patients (
    id            UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    doctor_id     UUID REFERENCES doctors(id) ON DELETE SET NULL,
    record_number TEXT NOT NULL UNIQUE,                      -- no duplicados
    age           INT  CHECK (age >= 0 AND age < 150),       -- rango plausible
    sex           CHAR(1) CHECK (sex IN ('M', 'F'))
);
-- email CITEXT UNIQUE: unicidad insensible a mayúsculas''')
para("Estas restricciones convierten una regla de negocio en una **garantía estructural**: no existe "
     "ruta —ni un error de programación, ni una migración de datos— que pueda introducir un estudio con "
     "una clase inexistente o un expediente duplicado.")

h2("13.8 Validación de la señal (compuerta de la IA)")
para("La validación más específica del proyecto es la que decide si una imagen **es realmente un ECG**. "
     "Antes de clasificar, el microservicio evalúa la señal extraída con umbrales calibrados sobre datos "
     "reales frente a no-ECG; si no supera la compuerta, responde **422 signal_not_detected** con las "
     "causas, en lugar de emitir un prediagnóstico sin fundamento. Es una validación de **seguridad "
     "clínica**, no sólo de formato:")
table(
    ["Criterio", "Umbral", "Motivo"],
    [
        ["Derivación válida", "PTP ∈ [0.15, 8] mV", "Descarta trazos planos o saturados"],
        ["¿Es un ECG?", "≥ 6 derivaciones válidas", "Un ECG real aporta 12–13"],
        ["Amplitud global", "mediana PTP ≥ 0.30 mV", "Separa señal real de ruido (0.19 mV)"],
    ],
    widths=[3.0, 3.2, 4.8],
)
para("El resultado se comunica al usuario con una pantalla propia que explica las causas probables y "
     "ofrece una salida (reprocesar o solicitar una nueva foto). Obsérvese el mensaje clave: **sin señal "
     "válida no se ejecuta el clasificador**, por lo que no hay prediagnóstico que validar:")
image("fe-estudio-error.png", 16.0, "Validación de la señal: respuesta 422 del microservicio traducida a una pantalla accionable (12-estudio-ia-error).")

h2("13.9 Validación de autenticación y firma")
para("El acceso y la firma tienen sus propias validaciones, descritas en el capítulo de Autenticación y "
     "resumidas aquí por completitud: el token se valida en cada petición (firma, tipo, expiración y, en "
     "el modelo objetivo, emisor y audiencia); la firma de una receta exige un **código TOTP** válido "
     "(ventana ±1, anti-replay) más la cédula verificada; y tras varios intentos fallidos se aplica un "
     "**bloqueo temporal (423)** para frenar la fuerza bruta:")
image("fe-firma-error.png", 15.5, "Validación de la firma: código incorrecto, con aviso de bloqueo tras intentos fallidos (14-firma-error).")

h2("13.10 Validación del contrato")
para("Los contratos también se validan. Al ser **machine-readable** (OpenAPI 3.0.3), el contrato de la "
     "API y el del microservicio de IA permiten generar mocks y ejecutar **pruebas de contrato**: si la "
     "implementación deja de ajustarse a la forma acordada, las pruebas lo detectan antes de que el "
     "cambio llegue a otro componente. El contrato de la IA fija, por ejemplo, que predicted_class debe "
     "ser el argmax de confidence y que las cuatro clases suman ≈ 1.0.")

h2("13.11 Respuestas de error uniformes")
para("Una validación sólo es útil si comunica bien el problema. El sistema mantiene cuerpos de error "
     "uniformes y códigos con significado, de modo que la interfaz pueda ubicar el error en el campo "
     "correcto o mostrar la pantalla adecuada:")
code('''// 422 — validación de datos del backend (detalle por campo)
{ "message": "Datos inválidos.", "errors": { "action": ["Invalid enum value"] } }

// 422 — compuerta de validez de la IA (causas)
{ "error": "signal_not_detected",
  "message": "La imagen no parece ser un ECG válido.",
  "detail": "few_valid_leads, low_signal_amplitude" }''')

h2("13.12 Las validaciones como pruebas")
para("Cada regla de validación relevante tiene su prueba automatizada, de modo que no se degrade con el "
     "tiempo. Las suites cubren, entre otros casos: login con credenciales inválidas (401), validación "
     "HITL con acción no permitida (422), receta con clave de medicamento inexistente (422), imagen en "
     "blanco o con ruido rechazada por la compuerta (422) y acceso a un recurso ajeno (403). En el "
     "módulo de IA, la compuerta cuenta con pruebas unitarias específicas además de las de servicio:")
code('''# Casos reproducibles de la compuerta de validez (pytest)
def test_blanco_no_es_ecg():      # imagen en blanco  -> 422
def test_ruido_no_es_ecg():       # ruido aleatorio   -> 422
def test_ecg_real_es_valido():    # ECG del dataset   -> 200 con quality''')

h2("13.13 Validación y seguridad")
para("La validación de entrada es además un control de seguridad de primer orden dentro del OWASP Top "
     "10: previene inyección, limita el tamaño de las cargas y restringe los valores admitidos a "
     "dominios cerrados (enumeraciones y catálogos). Al rechazar temprano lo que no encaja, se reduce la "
     "superficie de ataque y se evita que datos no confiables alcancen la base de datos, el "
     "almacenamiento o el modelo de IA.")

h2("13.14 Resumen de validaciones críticas")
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
para("Están implementadas y probadas las validaciones de interfaz, las de esquema en la API (zod), las "
     "reglas de negocio (catálogo, coherencia HITL, RBAC), los límites de carga y la compuerta de validez "
     "de la señal. Las restricciones de base de datos están declaradas en el esquema de referencia y se "
     "aplicarán con las migraciones de producción. Queda como trabajo futuro reforzar la detección de "
     "entradas no válidas más sutiles —imágenes que son documentos pero no ECG de 12 derivaciones— "
     "mediante la detección automática de layout, y sustituir la contraseña de firma por el TOTP "
     "dedicado en el contrato.")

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
