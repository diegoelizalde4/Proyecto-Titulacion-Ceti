# -*- coding: utf-8 -*-
"""Seccion 23 — Encuesta C, exploratoria, a personal medico (n = 6).
Datos en datos-encuestas/encuesta-C-medicos.csv."""
from charter_lib import caption, h1, h2, h3, note, para, table


def build(doc):
    h1(doc, "23. Encuesta Exploratoria a Personal Médico (Encuesta C)")
    _objetivo(doc)
    _perfil(doc)
    _resultados(doc)
    _limitaciones(doc)
    _hallazgos(doc)
    _decision(doc)


# --------------------------------------------------------------------------
def _objetivo(doc):
    h2(doc, "23.1 Objetivo y aplicación")
    para(doc,
         "Entre el 9 y el 11 de septiembre de 2026 se aplicó un tercer cuestionario, en "
         "formulario en línea, a personal médico. Sus reactivos cubren temas que la encuesta A "
         "de la sección 20 no preguntó: la postura general ante la inteligencia artificial, "
         "quién debe responder por un error del sistema, qué tan novedosa resulta la propuesta, "
         "qué riesgos trae su generalización y si el médico prefiere una herramienta que "
         "explique su conclusión aunque sea algo menos exacta.")
    para(doc,
         "Respondieron **seis personas**. Con ese tamaño cada respuesta equivale a casi 17 "
         "puntos porcentuales, por lo que los resultados se reportan en conteos («4 de 6») y no "
         "en porcentajes. Los reactivos de escala van de 1, el valor más bajo, a 5, el más "
         "alto; en los que valoran una afirmación, 4 y 5 cuentan como acuerdo.")


# --------------------------------------------------------------------------
def _perfil(doc):
    h2(doc, "23.2 Perfil de quienes respondieron")
    table(doc,
          ["Reactivo", "Respuestas"],
          [["A1. Área de ejercicio",
            "Medicina general o familiar: 4 · Urgencias o medicina crítica: 1 · Especialidad "
            "quirúrgica: 1"],
           ["A2. Grado académico", "Licenciatura en medicina: 6"],
           ["A3. Institución (admite varias)",
            "Hospital público: 4 · Universidad o centro de investigación: 2 · Hospital "
            "privado: 1 · Consultorio propio: 1"],
           ["A4. Años de ejercicio", "Menos de 5 años: 6"],
           ["A5. Frecuencia con que solicita o interpreta ECG",
            "Ocasionalmente: 3 · Con frecuencia: 2 · Nunca: 1"]],
          widths=[5.6, 10.3], size=9)
    caption(doc, "Tabla 44. Perfil de quienes respondieron la encuesta C (n = 6).")
    para(doc,
         "El grupo es homogéneo: médicos jóvenes, con licenciatura y menos de cinco años de "
         "ejercicio, en su mayoría de medicina general y del sector público. Sólo dos "
         "interpretan electrocardiogramas con frecuencia y uno declara no hacerlo nunca.")


# --------------------------------------------------------------------------
def _resultados(doc):
    h2(doc, "23.3 Resultados")

    h3(doc, "23.3.1 Postura ante la inteligencia artificial")
    table(doc,
          ["Reactivo", "Respuestas"],
          [["B1. Qué tanto ha oído hablar de la IA en medicina",
            "Bastante, sigue el tema: 3 · La usa o la ha usado: 1 · Poco: 1 · Nada: 1"],
           ["B2. Uso de herramientas con IA (admite varias)",
            "Búsqueda bibliográfica: 4 · Redactar notas o documentación: 2 · Apoyo "
            "diagnóstico: 1 · Nunca: 1"],
           ["B3. Postura general",
            "Favorable, pero con reserva: 5 · Entusiasta: 1"],
           ["B4. «Confiaría en un resultado de IA siempre que un médico deba validarlo»",
            "5: 2 · 4: 2 · 3: 2 (4 de 6 de acuerdo; mediana 4)"],
           ["B5. Sobre quién recae la responsabilidad si una herramienta validada por un "
            "médico se equivoca",
            "Responsabilidad compartida: 5 · El médico que la validó: 1"]],
          widths=[6.4, 9.5], size=9)
    caption(doc, "Tabla 45. Encuesta C, bloque B: postura ante la inteligencia artificial.")

    h3(doc, "23.3.2 Valoración de la propuesta")
    table(doc,
          ["Reactivo", "Respuestas"],
          [["C1. Utilidad de la propuesta",
            "5: 2 · 4: 4 (6 de 6 con 4 o más; mediana 4)"],
           ["C2. A quién beneficiaría más",
            "A todos por igual: 3 · A la institución: 1 · Al médico: 1 · Al paciente: 1"],
           ["C3. Qué problema resuelve mejor",
            "El error de interpretación: 3 · La demora en la interpretación: 2 · La falta de "
            "especialistas: 1"],
           ["C4. Novedad frente a lo que ya existe",
            "5: 1 · 4: 4 · 3: 1 (5 de 6 con 4 o más)"],
           ["C5. La recomendaría a un colega",
            "Probablemente sí: 5 · Sí: 1"],
           ["C6. «Tiene más valor en México que donde hay más especialistas»",
            "5: 1 · 4: 2 · 3: 3 (3 de 6 de acuerdo)"]],
          widths=[6.4, 9.5], size=9)
    caption(doc, "Tabla 46. Encuesta C, bloque C: valoración de la propuesta.")

    h3(doc, "23.3.3 Riesgos, formación y explicabilidad")
    table(doc,
          ["Reactivo", "Respuestas"],
          [["D1. Mayor riesgo de que estas herramientas se generalicen",
            "Errores que pasen desapercibidos: 3 · Pérdida de habilidad clínica del médico: 2 "
            "· Uso indebido de los datos de los pacientes: 1"],
           ["D2. Efecto en la relación médico-paciente",
            "Depende de cómo se use: 5 · No la cambiaría: 1"],
           ["D3. Cómo debe cambiar la formación médica",
            "Ambas cosas: 3 · Incorporar formación en datos y tecnología: 2 · Enseñar a "
            "interpretar y auditar resultados de IA: 1"],
           ["F4. «Prefiero una herramienta que explique por qué llegó a su conclusión, aunque "
            "sea algo menos exacta»",
            "5: 2 · 4: 3 · 3: 1 (5 de 6 de acuerdo)"]],
          widths=[6.4, 9.5], size=9)
    caption(doc, "Tabla 47. Encuesta C, bloques D y F: riesgos, formación y explicabilidad.")


# --------------------------------------------------------------------------
def _limitaciones(doc):
    h2(doc, "23.4 Limitaciones")
    para(doc,
         "Seis respuestas no permiten generalizar. La muestra se obtuvo por conveniencia y es "
         "homogénea, de modo que no representa a cardiólogos, a médicos con más experiencia ni "
         "al sector privado, que es el mercado al que se dirige la sección 24. Uno de los seis "
         "no interpreta electrocardiogramas, así que su valoración de la utilidad descansa en "
         "la descripción del sistema y no en su práctica.")
    para(doc,
         "El instrumento presenta dos defectos. La numeración salta del bloque D al reactivo "
         "F4, sin bloque E ni reactivos F1 a F3, lo que indica que se retiraron preguntas "
         "antes de aplicarlo sin renumerar las restantes. Y una respuesta es incongruente: "
         "quien dice no haber oído «nada» sobre IA en medicina (B1) declara haber usado una "
         "herramienta de apoyo diagnóstico con IA (B2). La respuesta se conserva tal como se "
         "registró. Tampoco puede descartarse que alguna de estas personas haya respondido "
         "también la encuesta A.")


# --------------------------------------------------------------------------
def _hallazgos(doc):
    h2(doc, "23.5 Hallazgos")
    para(doc,
         "El resultado más claro es la preferencia por la **explicabilidad**: cinco de seis "
         "aceptarían algo menos de exactitud a cambio de que la herramienta explique su "
         "conclusión (F4). Coincide con lo que dijo la informante de la sección 22, para quien "
         "una máquina no respalda su diagnóstico como lo hace un médico que puede decir el "
         "porqué (R5). Son dos fuentes independientes que apuntan a la solicitud SC-17.")
    para(doc,
         "El segundo es la **responsabilidad compartida**. Cinco de seis consideran que un "
         "error de una herramienta validada por un médico no recae sólo en el médico (B5). La "
         "plataforma registra a quien valida cada predicción, pero el Project Charter no "
         "declara cómo se reparte la responsabilidad entre el médico, la institución y quien "
         "desarrolla el sistema. Esa falta se registra como SC-18.")
    para(doc,
         "La valoración de la propuesta es buena pero poco comprometida. Los seis la juzgan "
         "útil (C1), aunque cinco de seis la recomendarían sólo «probablemente» (C5). La "
         "confianza depende de la validación humana y dos de seis quedan en neutral (B4), en "
         "línea con el riesgo R-09. El riesgo más citado son los errores que pasen "
         "desapercibidos (D1), el mismo que el informante de la sección 21 señaló como "
         "principal (C6).")
    para(doc,
         "Por último, tres de seis ven la herramienta como un medio para reducir el error de "
         "interpretación y dos para reducir la demora (C3). Con este tamaño la diferencia es de "
         "una persona y no permite decidir entre las dos propuestas de valor que discuten las "
         "secciones 21 y 22.")


# --------------------------------------------------------------------------
def _decision(doc):
    h2(doc, "23.6 Por qué se incluye")
    para(doc,
         "El equipo decidió incluir la encuesta con peso exploratorio. Sus reactivos sobre "
         "responsabilidad y explicabilidad no los cubre ningún otro instrumento del proyecto, "
         "y el de explicabilidad coincide con una fuente independiente. Omitirla habría "
         "significado descartar evidencia de campo que ya se recogió. Sus resultados se usan "
         "sólo como apoyo cuando coinciden con otra fuente, y ninguna decisión de diseño "
         "descansa únicamente en ellos.")
    table(doc,
          ["ID", "Solicitud", "Origen", "Tipo", "Aprobación requerida", "Estado"],
          [["SC-18", "Declarar en los términos de uso cómo se reparte la responsabilidad "
                     "ante un error entre el médico que valida, la institución y el equipo "
                     "que desarrolla el sistema.",
            "B5", "Menor", "Asesores académicos", "**Propuesta**"]],
          widths=[1.2, 5.6, 1.5, 1.4, 3.2, 3.0], size=8.5)
    caption(doc, "Tabla 48. Solicitud de cambio derivada de la encuesta C.")
    note(doc,
         "La encuesta C refuerza la solicitud SC-17 (explicación de la predicción), que ya "
         "había surgido de la entrevista de la sección 22.")
