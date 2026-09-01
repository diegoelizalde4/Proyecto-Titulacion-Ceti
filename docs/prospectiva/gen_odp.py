#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera una presentacion ODF (.fodp -> .odp) de analisis prospectivo:
"IA en el diagnostico cardiologico por ECG" — Proyecto CardioDetect.
Sin dependencias externas: construye XML ODF plano y se convierte con soffice.
"""
from xml.sax.saxutils import escape

# ---- Geometria (cm) ----  Diapositiva 4:3 = 25.4 x 19.05
PW, PH = 25.4, 19.05
TITLE_BOX = (1.4, 0.9, 22.6, 2.4)      # x, y, w, h
BODY_BOX  = (1.6, 3.7, 22.2, 14.6)
ACCENT    = (1.5, 3.15, 6.0, 0.12)     # barra decorativa bajo el titulo

TEAL = "#0B4F6C"
ACCENT_C = "#0E7C86"
DARK = "#1A1A1A"
GRAY = "#3A3A3A"

def esc(s):
    return escape(str(s))

# ---------- Automatic styles ----------
AUTO_STYLES = f"""
 <office:automatic-styles>
  <style:page-layout style:name="PL">
   <style:page-layout-properties fo:page-width="{PW}cm" fo:page-height="{PH}cm"
     style:print-orientation="landscape"/>
  </style:page-layout>
  <style:style style:name="dp1" style:family="drawing-page">
   <style:drawing-page-properties draw:fill="solid" draw:fill-color="#FFFFFF"
     presentation:background-visible="true" presentation:background-objects-visible="true"/>
  </style:style>
  <style:style style:name="grFrame" style:family="graphic">
   <style:graphic-properties draw:fill="none" draw:stroke="none"
     style:vertical-align="top" fo:padding="0cm"/>
  </style:style>
  <style:style style:name="grFrameMid" style:family="graphic">
   <style:graphic-properties draw:fill="none" draw:stroke="none"
     style:vertical-align="middle" fo:padding="0cm"/>
  </style:style>
  <style:style style:name="grAccent" style:family="graphic">
   <style:graphic-properties draw:fill="solid" draw:fill-color="{ACCENT_C}" draw:stroke="none"/>
  </style:style>
  <!-- Paragraph styles -->
  <style:style style:name="pTitle" style:family="paragraph">
   <style:paragraph-properties fo:text-align="start"/>
   <style:text-properties fo:font-size="26pt" fo:font-weight="bold" fo:color="{TEAL}"/>
  </style:style>
  <style:style style:name="pTitleCover" style:family="paragraph">
   <style:paragraph-properties fo:text-align="center"/>
   <style:text-properties fo:font-size="32pt" fo:font-weight="bold" fo:color="{TEAL}"/>
  </style:style>
  <style:style style:name="pSub" style:family="paragraph">
   <style:paragraph-properties fo:text-align="center" fo:margin-top="0.4cm"/>
   <style:text-properties fo:font-size="18pt" fo:color="{GRAY}" fo:font-style="italic"/>
  </style:style>
  <style:style style:name="pMeta" style:family="paragraph">
   <style:paragraph-properties fo:text-align="center" fo:margin-top="0.15cm"/>
   <style:text-properties fo:font-size="14pt" fo:color="{GRAY}"/>
  </style:style>
  <style:style style:name="pH" style:family="paragraph">
   <style:paragraph-properties fo:margin-top="0.3cm" fo:margin-bottom="0.1cm"/>
   <style:text-properties fo:font-size="17pt" fo:font-weight="bold" fo:color="{TEAL}"/>
  </style:style>
  <style:style style:name="pB0" style:family="paragraph">
   <style:paragraph-properties fo:margin-bottom="0.16cm" fo:margin-left="0.2cm"/>
   <style:text-properties fo:font-size="16pt" fo:color="{DARK}"/>
  </style:style>
  <style:style style:name="pB1" style:family="paragraph">
   <style:paragraph-properties fo:margin-bottom="0.1cm" fo:margin-left="1.2cm"/>
   <style:text-properties fo:font-size="14pt" fo:color="{GRAY}"/>
  </style:style>
 </office:automatic-styles>
"""

MASTER = """
 <office:master-styles>
  <style:master-page style:name="Default" style:page-layout-name="PL" draw:style-name="dp1"/>
 </office:master-styles>
"""

def frame(x, y, w, h, style, name, paras):
    body = "".join(paras)
    return (f'<draw:frame draw:style-name="{style}" draw:layer="layout" '
            f'draw:name="{esc(name)}" svg:x="{x}cm" svg:y="{y}cm" '
            f'svg:width="{w}cm" svg:height="{h}cm">'
            f'<draw:text-box>{body}</draw:text-box></draw:frame>')

def rect(x, y, w, h, style, name):
    return (f'<draw:rect draw:style-name="{style}" draw:layer="layout" '
            f'draw:name="{esc(name)}" svg:x="{x}cm" svg:y="{y}cm" '
            f'svg:width="{w}cm" svg:height="{h}cm"/>')

def p(style, text):
    return f'<text:p text:style-name="{style}">{text}</text:p>'

def body_paras(items):
    """items: lista de (kind, text). kind: 'h' header, 0 bullet, 1 subbullet, 't' texto plano."""
    out = []
    for kind, text in items:
        t = esc(text)
        if kind == 'h':
            out.append(p("pH", t))
        elif kind == 0:
            out.append(p("pB0", "•  " + t))
        elif kind == 1:
            out.append(p("pB1", "–  " + t))
        else:
            out.append(p("pB0", t))
    return out

def content_slide(n, title, items):
    parts = [
        frame(*TITLE_BOX, "grFrame", f"t{n}", [p("pTitle", esc(title))]),
        rect(*ACCENT, "grAccent", f"acc{n}"),
        frame(*BODY_BOX, "grFrame", f"b{n}", body_paras(items)),
    ]
    return (f'<draw:page draw:name="page{n}" draw:master-page-name="Default" '
            f'draw:style-name="dp1">' + "".join(parts) + '</draw:page>')

def cover_slide(n, title, subtitle, meta_lines):
    tf = frame(1.6, 5.2, 22.2, 4.0, "grFrameMid", "cvt", [p("pTitleCover", esc(title))])
    sf = frame(1.6, 9.4, 22.2, 1.6, "grFrame", "cvs", [p("pSub", esc(subtitle))])
    mf = frame(1.6, 12.2, 22.2, 4.0, "grFrame", "cvm",
               [p("pMeta", esc(m)) for m in meta_lines])
    acc = rect(9.7, 11.6, 6.0, 0.14, "grAccent", "cvacc")
    return (f'<draw:page draw:name="page{n}" draw:master-page-name="Default" '
            f'draw:style-name="dp1">' + tf + sf + acc + mf + '</draw:page>')

# ======================= CONTENIDO =======================
slides = []

slides.append(cover_slide(1,
    "Análisis Prospectivo: Inteligencia Artificial en el Diagnóstico Cardiológico por ECG",
    "Prospectiva estratégica de una tecnología emergente en salud",
    [
        "Proyecto CardioDetect — Titulación en Ingeniería en Desarrollo de Software",
        "Diego A. Elizalde Ortiz · Diego Baca Bravo · Román A. Cruz Meléndrez",
        "CETI — Guadalajara, México · Septiembre 2026",
    ]))

slides.append(("Agenda", [
    (0, "Objetivo, alcance y pregunta prospectiva"),
    (0, "Métodos prospectivos utilizados"),
    (0, "Panorama actual de la tecnología (línea base)"),
    (0, "Tendencias identificadas (tecnológicas, regulatorias, económicas y sociales)"),
    (0, "Variables clave (MICMAC) y escenarios de futuro"),
    (0, "Escenario apuesta y visión 2036"),
    (0, "Recomendaciones estratégicas y hoja de ruta"),
    (0, "Conclusiones"),
]))

slides.append(("Objetivo y alcance", [
    ('h', "Objetivo"),
    (0, "Anticipar la evolución (horizonte 2026–2036) de la IA para diagnóstico cardiológico a partir de imágenes / fotografías de ECG en papel, y derivar recomendaciones estratégicas."),
    ('h', "Alcance"),
    (0, "Tecnología: clasificación de ECG por IA bajo el paradigma Human-in-the-Loop (HITL)."),
    (0, "Geografía: foco México / Latinoamérica con referencia al estado del arte global."),
    (0, "Horizonte temporal: 10 años (corto, medio y largo plazo)."),
    ('h', "Pregunta prospectiva"),
    (0, "¿Cómo se adoptará la IA de apoyo al diagnóstico cardiológico por ECG y qué condiciones determinan su futuro?"),
]))

slides.append(("Métodos prospectivos utilizados", [
    (0, "Vigilancia tecnológica y análisis de tendencias — literatura científica, patentes, mercado y regulación."),
    (0, "Análisis PESTEL — factores Políticos, Económicos, Sociales, Tecnológicos, Ecológicos y Legales."),
    (0, "Consulta a expertos (Delphi simplificado) — juicio de especialistas clínicos y técnicos."),
    (0, "Análisis estructural MICMAC — identifica variables motrices vs. dependientes (método de Godet)."),
    (0, "Método de escenarios (ejes de Peter Schwartz) — matriz 2×2 sobre las incertidumbres críticas."),
    (0, "Backcasting — desde la visión deseada 2036 se reconstruyen los hitos hacia el presente."),
]))

slides.append(("Cómo se aplicaron los métodos", [
    ('h', "Fase 1 — Exploración"),
    (0, "Vigilancia + PESTEL para mapear el sistema y sus factores de cambio."),
    ('h', "Fase 2 — Análisis estructural"),
    (0, "MICMAC clasifica ~12 variables por motricidad y dependencia; se aíslan las 2 más críticas."),
    ('h', "Fase 3 — Construcción de futuros"),
    (0, "Con las 2 incertidumbres críticas se arma la matriz de escenarios (4 futuros contrastados)."),
    ('h', "Fase 4 — Estrategia"),
    (0, "Se elige el escenario apuesta y, por backcasting, se derivan recomendaciones y hoja de ruta."),
]))

slides.append(("Panorama actual (línea base)", [
    (0, "El ECG sigue siendo la prueba cardíaca de primera línea: cientos de millones de estudios al año."),
    (0, "Escasez global de cardiólogos y brecha de acceso en zonas rurales y de primer nivel de atención."),
    (0, "La IA-ECG ya es realidad clínica: algoritmos autorizados (p. ej. detección de fibrilación auricular y disfunción ventricular)."),
    (0, "Mercado de IA en cardiología en crecimiento sostenido de dos dígitos (CAGR)."),
    (0, "Frontera emergente: digitalizar el ECG en papel desde una foto (image-to-signal), clave en entornos de bajos recursos."),
    (0, "Posicionamiento de CardioDetect: clasificación desde fotografía de ECG impreso + HITL + localización de anomalías."),
]))

slides.append(("Tendencias tecnológicas", [
    (0, "Modelos fundacionales y multimodales para señales biomédicas (ECG + texto + imagen)."),
    (0, "Digitalización de ECG en papel (visión por computadora) como habilitador en clínicas sin equipo digital."),
    (0, "Edge AI / inferencia on-device en smartphones y wearables (bajo costo, sin conectividad permanente)."),
    (0, "IA explicable (XAI): mapas de saliencia y localización de anomalías que justifican el prediagnóstico."),
    (0, "Datos sintéticos y aprendizaje federado para entrenar sin exponer datos clínicos sensibles."),
    (0, "MLOps clínico: monitoreo de deriva de dominio y reentrenamiento continuo."),
]))

slides.append(("Tendencias regulatorias, económicas y sociales", [
    ('h', "Regulatorias / legales"),
    (0, "SaMD (FDA), EU AI Act (IA de alto riesgo en salud), COFEPRIS y NOM-024-SSA3-2010; marcos de «IA de confianza»."),
    ('h', "Económicas"),
    (0, "Inversión healthtech, modelos SaaS / pago por uso; reembolso por aseguradoras aún incipiente."),
    ('h', "Sociales"),
    (0, "Telemedicina consolidada tras la pandemia; confianza médico-paciente y alfabetización digital como condición de adopción."),
    ('h', "Barreras transversales"),
    (0, "Validación clínica, responsabilidad legal, sesgos del dataset e interoperabilidad (HL7 / FHIR / DICOM)."),
]))

slides.append(("Síntesis: impulsores vs. frenos", [
    ('h', "Impulsores (drivers)"),
    (0, "Escasez de especialistas y presión por eficiencia clínica."),
    (0, "Madurez del deep learning y abaratamiento del cómputo."),
    (0, "Políticas de salud digital y telemedicina."),
    ('h', "Frenos (barreras)"),
    (0, "Incertidumbre regulatoria y de responsabilidad legal."),
    (0, "Falta de evidencia clínica local y de interoperabilidad."),
    (0, "Desconfianza y brecha de datos (dominio, sesgos)."),
]))

slides.append(("Variables clave (análisis MICMAC)", [
    ('h', "Variables motrices (alta influencia)"),
    (0, "Marco regulatorio y de responsabilidad."),
    (0, "Confianza y adopción clínica."),
    (0, "Calidad y disponibilidad de datos locales."),
    (0, "Financiamiento y modelos de reembolso."),
    ('h', "Variables de enlace"),
    (0, "Interoperabilidad (FHIR) y evidencia clínica publicada."),
    ('h', "Incertidumbres críticas seleccionadas para los escenarios"),
    (0, "Eje 1: Madurez regulatoria (restrictiva ↔ habilitadora)."),
    (0, "Eje 2: Adopción / confianza clínica (baja ↔ alta)."),
]))

slides.append(("Escenarios de futuro (matriz 2×2)", [
    ('h', "A — «Cardiología aumentada»  (regulación habilitadora + adopción alta)"),
    (0, "IA-ECG con HITL integrada al flujo clínico; triaje estándar en primer nivel.  ★ Escenario apuesta."),
    ('h', "B — «Islas de innovación»  (restrictiva + adopción alta)"),
    (0, "Buena tecnología pero confinada a hospitales privados y proyectos piloto."),
    ('h', "C — «Promesa aplazada»  (habilitadora + adopción baja)"),
    (0, "El marco lo permite, pero falta evidencia y confianza: adopción lenta."),
    ('h', "D — «Invierno regulatorio»  (restrictiva + adopción baja)"),
    (0, "Trabas legales y desconfianza; estancamiento e importación de soluciones externas."),
]))

slides.append(("Escenario apuesta y visión 2036", [
    ('h', "Escenario elegido: A — «Cardiología aumentada»"),
    (0, "Deseable y alcanzable con esfuerzo coordinado de sector salud, academia e industria."),
    ('h', "Visión 2036"),
    (0, "La IA-ECG bajo HITL es un estándar de triaje cardiológico en el primer nivel de atención en México, reduciendo tiempos y ampliando el acceso."),
    ('h', "Backcasting — hitos hacia la visión"),
    (0, "2028: prototipo validado clínicamente con dataset local."),
    (0, "2032: certificación e integración al expediente clínico electrónico."),
    (0, "2036: despliegue regional y modelos multimodales."),
]))

slides.append(("Recomendaciones estratégicas", [
    ('h', "Para el proyecto CardioDetect"),
    (0, "Validación clínica temprana con hospitales aliados (evidencia > marketing)."),
    (0, "Cumplimiento NOM-024 / COFEPRIS y privacidad «desde el diseño»."),
    (0, "Interoperabilidad FHIR y XAI + HITL como diferenciadores de confianza."),
    (0, "Construir dataset local para reducir la brecha de dominio y los sesgos."),
    ('h', "Para el ecosistema y actores"),
    (0, "Impulsar sandboxes regulatorios y guías de IA clínica."),
    (0, "Alianzas hospital-academia y formación médica en IA."),
    (0, "Esquemas de reembolso que incentiven la adopción."),
]))

slides.append(("Hoja de ruta (horizonte temporal)", [
    ('h', "Corto plazo — 2026–2028"),
    (0, "Prototipo validado, dataset local, piloto clínico controlado, cumplimiento base."),
    ('h', "Medio plazo — 2029–2032"),
    (0, "Certificación regulatoria, integración a expedientes, escalado a más centros."),
    ('h', "Largo plazo — 2033–2036"),
    (0, "Estándar de triaje, modelos multimodales, expansión a Latinoamérica."),
]))

slides.append(("Conclusiones", [
    (0, "La IA-ECG es una tecnología emergente de alto impacto para cerrar la brecha de acceso cardiológico."),
    (0, "Su futuro depende más de la regulación y la confianza clínica que de la propia técnica."),
    (0, "El paradigma Human-in-the-Loop mitiga riesgos legales/éticos y acelera la adopción."),
    (0, "CardioDetect está bien posicionado si prioriza evidencia clínica, cumplimiento e interoperabilidad."),
    (0, "El escenario apuesta «Cardiología aumentada» es alcanzable con estrategia y alianzas."),
]))

slides.append(("Metodología y referencias", [
    ('h', "Métodos de prospectiva"),
    (0, "Godet — análisis estructural / MICMAC.  Schwartz — planeación por escenarios."),
    (0, "Delphi (consulta a expertos).  PESTEL.  Backcasting."),
    ('h', "Fuentes principales"),
    (0, "Literatura científica de IA aplicada a ECG y cardiología."),
    (0, "Marcos regulatorios: FDA (SaMD), EU AI Act, COFEPRIS, NOM-024-SSA3-2010."),
    (0, "Dataset: ECG Images of Cardiac Patients — Khan & Hussain (2021), Mendeley Data."),
]))

# --- render ---
pages = [slides[0]]  # cover ya renderizado
for i, s in enumerate(slides[1:], start=2):
    title, items = s
    pages.append(content_slide(i, title, items))

DOC = (
 '<?xml version="1.0" encoding="UTF-8"?>\n'
 '<office:document '
 'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
 'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
 'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
 'xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" '
 'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
 'xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" '
 'xmlns:presentation="urn:oasis:names:tc:opendocument:xmlns:presentation:1.0" '
 'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
 'office:version="1.2" '
 'office:mimetype="application/vnd.oasis.opendocument.presentation">'
 + AUTO_STYLES + MASTER +
 '<office:body><office:presentation>'
 + "".join(pages) +
 '</office:presentation></office:body></office:document>'
)

with open("prospectiva_ia_ecg.fodp", "w", encoding="utf-8") as f:
    f.write(DOC)
print("FODP escrito:", len(pages), "diapositivas")
