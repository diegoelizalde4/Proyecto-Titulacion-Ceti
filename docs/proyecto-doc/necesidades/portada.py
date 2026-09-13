# -*- coding: utf-8 -*-
"""Portada, indice y proposito del documento de Necesidades."""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from doclib import (COVER_PNG, h1, h1_sin_indice, h2, note, page_break, para,
                    table, toc)

FECHA = "09 de septiembre de 2026"
VERSION = "Versión 1.0"


def build(doc):
    _portada(doc)
    _indice(doc)
    _proposito(doc)
    _necesidad_atendida(doc)


def _portada(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(COVER_PNG, width=Cm(8.0))

    def line(text, size, bold=False, space_after=6, color=None):
        q = doc.add_paragraph()
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = q.add_run(text)
        r.font.size = Pt(size)
        r.bold = bold
        if color:
            r.font.color.rgb = color
        q.paragraph_format.space_after = Pt(space_after)
        q.paragraph_format.line_spacing = 1.15
        return q

    line("", 6)
    line("Centro de Enseñanza Técnica Industrial", 12)
    line("Ingeniería en Desarrollo de Software", 12, space_after=18)

    line("CardioDetect", 26, bold=True, space_after=4)
    line("Necesidades del Proyecto", 20, bold=True, space_after=8)
    line("Necesidades metodológicas, técnicas y de recursos para completar el "
         "trabajo y sostenerlo como investigación", 12, space_after=22)

    line("Autores", 11, bold=True, space_after=2)
    line("Diego Alejandro Elizalde Ortiz", 11, space_after=2)
    line("Roman Armando Cruz Melendrez", 11, space_after=2)
    line("Diego Baca Bravo", 11, space_after=16)

    line("Asesores", 11, bold=True, space_after=2)
    line("Aldo Maciel Ruiz Arévalo", 11, space_after=2)
    line("Jorge Luis Baca Bravo", 11, space_after=2)
    line("Dayri Alejandra Cruz Melendrez", 11, space_after=16)

    line("Guadalajara, Jalisco, México", 11, space_after=2)
    line(FECHA + "  ·  " + VERSION, 11, space_after=2,
         color=RGBColor(0x66, 0x66, 0x66))
    page_break(doc)


def _indice(doc):
    h1_sin_indice(doc, "Índice")
    note(doc, "El índice se genera automáticamente a partir de los títulos del "
              "documento. Si se modifica el contenido, basta con hacer clic sobre la "
              "tabla y pulsar F9 para actualizar los números de página.")
    doc.add_paragraph()
    toc(doc)
    page_break(doc)


def _proposito(doc):
    h1(doc, "1. Propósito y alcance de este documento")
    para(doc,
         "Este documento reúne, en un solo lugar, **lo que CardioDetect necesita** para quedar "
         "terminado, sostenerse como investigación y presentarse ante el jurado. No describe lo "
         "que el sistema hace —eso corresponde al Documento Técnico— ni lo que el proyecto se "
         "comprometió a entregar, que consta en el Project Charter. Recoge los faltantes: el "
         "diseño de investigación por cerrar, el trabajo de software por hacer, los datos por "
         "conseguir, la infraestructura por contratar y el conocimiento del que el equipo aún no "
         "dispone.")
    para(doc,
         "El énfasis está puesto en las **necesidades metodológicas**, que ocupan la sección 3 y "
         "constituyen la parte más extensa del documento. La razón es que el proyecto tiene un "
         "desarrollo técnico avanzado y un aparato de investigación incompleto: el sistema "
         "funciona y está probado, pero el trabajo aún no está planteado como una investigación "
         "con pregunta, variables e instrumentos validados. Las necesidades de software se "
         "conservan íntegras en las secciones 4 a 11, porque siguen siendo reales y porque varias "
         "condicionan el calendario.")
    para(doc,
         "Cada necesidad lleva un identificador propio, la razón por la que existe y su origen. "
         "El origen importa: buena parte de estas necesidades no las inventó el equipo, sino que "
         "proceden de la auditoría de despliegue, de las encuestas aplicadas a médicos y usuarios "
         "o de la entrevista al médico en formación en cardiología. Señalarlo permite distinguir "
         "lo que el equipo cree que falta de lo que alguien externo pidió expresamente.")

    h2(doc, "1.1 Cómo leer los identificadores")
    table(doc,
          ["Prefijo", "Categoría", "Sección"],
          [["**N-M**", "**Necesidades metodológicas: diseño de la investigación, muestra, "
                       "instrumentos, análisis, ética y validación**", "**3**"],
           ["**N-F**", "Necesidades funcionales: software por construir", "4"],
           ["**N-IA**", "Necesidades del módulo de inteligencia artificial", "5"],
           ["**N-D**", "Necesidades de datos y de fuentes de evidencia", "6"],
           ["**N-I**", "Necesidades de infraestructura y despliegue", "7"],
           ["**N-S**", "Necesidades de seguridad y cumplimiento normativo", "8"],
           ["**N-E**", "Necesidades económicas", "9"],
           ["**N-C**", "Necesidades de conocimiento, asesoría y personas", "10"],
           ["**N-A**", "Necesidades académicas y de titulación", "11"]],
          widths=[2.2, 11.3, 2.4], size=9)
    caption_txt = ("Tabla 1. Categorías de necesidad empleadas en el documento.")
    from doclib import caption
    caption(doc, caption_txt)

    h2(doc, "1.2 Prioridades")
    para(doc,
         "Se emplean tres niveles. **Bloqueante** significa que sin esa necesidad resuelta no es "
         "posible desplegar el sistema ni ejecutar la ventana de pruebas con evaluadores. "
         "**Importante** designa lo que no impide desplegar pero degrada la evaluación o deja al "
         "proyecto en una posición difícil de defender. **Posterior** reúne lo que puede "
         "abordarse después de la entrega sin comprometerla.")

    h2(doc, "1.3 Fuentes")
    para(doc,
         "El contenido procede de cinco fuentes verificadas: la auditoría de despliegue "
         "(docs/CONTEXTO-DESPLIEGUE.md, con su revisión del módulo móvil del 8 de septiembre de "
         "2026), las trece solicitudes de cambio registradas en el Project Charter, la revisión "
         "del capítulo de metodología de la memoria recepcional, el estado real del código en el "
         "repositorio y el registro de decisiones de arquitectura. Cuando una necesidad proviene "
         "de evidencia de campo se indica el reactivo concreto que la originó.")
    note(doc,
         "Las carencias metodológicas de la sección 3 se determinaron por revisión directa del "
         "repositorio y de la memoria: se buscaron los términos propios de cada elemento "
         "—pregunta de investigación, hipótesis, operacionalización, muestreo, validación de "
         "instrumentos— y se registró como necesidad únicamente lo que no aparece en ningún "
         "documento del proyecto.")


def _necesidad_atendida(doc):
    h1(doc, "2. La necesidad que el proyecto atiende")
    para(doc,
         "Antes de enumerar lo que al proyecto le falta, conviene dejar sentado a qué necesidad "
         "responde, porque es el criterio con el que se prioriza todo lo demás. La sección 7 del "
         "Project Charter la desarrolla; aquí se resume con la evidencia de campo que ahora la "
         "respalda.")
    para(doc,
         "La interpretación de un electrocardiograma exige especialización, y el acceso a esa "
         "especialización está mal distribuido. El trabajo de campo confirmó dos de los tres ejes "
         "del planteamiento: el **61.5 %** del personal médico encuestado no utiliza ningún "
         "software para gestionar expedientes cardiológicos, y el **69.2 %** recibe siempre o con "
         "frecuencia pacientes que han olvidado su historial clínico o sus estudios previos. El "
         "tercer eje, el cuello de botella por la lectura manual, quedó confirmado sólo "
         "parcialmente: la mitad de la muestra lo percibe y un 30.8 % lo niega.")
    para(doc,
         "De ahí se derivan las tres necesidades de fondo que el sistema pretende cubrir y que "
         "ordenan la prioridad de las secciones siguientes.")
    table(doc,
          ["Necesidad de fondo", "Qué exige del sistema", "Evidencia"],
          [["Acortar el tiempo entre la toma del estudio y una lectura útil",
            "Prediagnóstico automático con latencia baja y priorización de casos graves",
            "B5 y D3 de la entrevista; 50 % en el reactivo 2 de la encuesta A"],
           ["Que el médico conserve la autoridad y quede constancia de su decisión",
            "Validación humana obligatoria y bitácora inalterable",
            "D6 de la entrevista; reactivo 16 de la encuesta A"],
           ["Que el paciente no pierda sus indicaciones ni su historial",
            "Expediente centralizado, receta electrónica y aplicación de consulta",
            "69.2 % en el reactivo 5 y 57.7 % en el reactivo 6 de la encuesta A"]],
          widths=[4.6, 6.3, 5.0], size=9)
    from doclib import caption
    caption(doc, "Tabla 2. Necesidades de fondo que el sistema pretende cubrir.")
    para(doc,
         "Todo lo que sigue se justifica en la medida en que sirve a una de esas tres. Una "
         "necesidad del proyecto que no pueda enlazarse con ninguna es candidata a descartarse.")
