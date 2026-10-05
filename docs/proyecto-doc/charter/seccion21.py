# -*- coding: utf-8 -*-
"""Seccion 21 — Entrevista estructurada al medico especialista (aplicada)."""
from charter_lib import bullets, caption, h1, h2, h3, note, para, table

PEND = "—"

# Nº | Pregunta | Opciones | Respuesta
W = [0.9, 5.2, 6.6, 3.2]
HDR = ["Nº", "Pregunta", "Opciones de respuesta", "Respuesta"]

LIKERT = ("1 Totalmente en desacuerdo · 2 En desacuerdo · 3 Neutral · "
          "4 De acuerdo · 5 Totalmente de acuerdo")


def build(doc):
    h1(doc, "21. Entrevista a Médico en Formación en Cardiología")
    _objetivo(doc)
    _ficha(doc)
    _diseno(doc)
    _cuestionario(doc)
    _alcance(doc)
    _sintesis(doc)
    _hallazgos(doc)
    _tensiones(doc)
    _solicitudes(doc)
    _etica(doc)


# --------------------------------------------------------------------------
def _objetivo(doc):
    h2(doc, "21.1 Objetivo de la entrevista")
    para(doc,
         "La entrevista busca obtener, de una fuente con autoridad clínica, la validación o la "
         "refutación de los supuestos que sostienen el proyecto. Interesa saber si existe un "
         "cuello de botella real en la interpretación de electrocardiogramas, si un "
         "prediagnóstico automatizado con validación humana aporta valor al flujo de trabajo del "
         "especialista y si la forma en que el sistema presenta la información resulta "
         "clínicamente interpretable sin inducir a error.")
    para(doc,
         "A esos objetivos se añaden tres más, orientados al futuro de la solución: conocer la "
         "percepción del especialista sobre el estado de la inteligencia artificial en su propia "
         "disciplina, medir la viabilidad que atribuye al proyecto como herramienta de trabajo y "
         "como producto adoptable por una institución, y recoger su proyección sobre el papel "
         "que tendrá esta tecnología en los próximos años. Complementariamente se identifican "
         "objeciones, riesgos y requerimientos que el equipo de desarrollo no haya anticipado.")


# --------------------------------------------------------------------------
def _ficha(doc):
    h2(doc, "21.2 Ficha técnica de la entrevista")
    table(doc,
          ["Dato", "Registro"],
          [["Nombre del informante",
            "Reservado a petición del informante (véase 21.10)"],
           ["Formación",
            "**Médico en formación: cursa la especialidad en cardiología y realiza actualmente "
            "el internado** (véase el alcance en 21.5)"],
           ["Cédula profesional", "No registrada"],
           ["Institución o centro de adscripción", "Hospital público"],
           ["Años de experiencia", "Menos de 5"],
           ["Volumen de ECG interpretados", "De 10 a 30 por semana"],
           ["Fecha", "08 de septiembre de 2026"],
           ["Modalidad", "Cuestionario estructurado autoadministrado"],
           ["Entrevistador", "Diego Alejandro Elizalde Ortiz"],
           ["Registro", "Respuestas escritas del informante"],
           ["Reactivos respondidos", "35 de 36 (sin respuesta: E5)"],
           ["Consentimiento informado", "Otorgado"]],
          widths=[5.6, 10.3], size=9)
    caption(doc, "Tabla 27. Ficha técnica de la entrevista.")


# --------------------------------------------------------------------------
def _diseno(doc):
    h2(doc, "21.3 Diseño del instrumento")
    para(doc,
         "Se aplicó una **entrevista estructurada de opción múltiple**. Frente al guion abierto "
         "que se emplea habitualmente con informantes expertos, se optó por reactivos cerrados "
         "por tres razones. La primera es la comparabilidad: una respuesta elegida entre opciones "
         "predefinidas puede tabularse y contrastarse con los resultados de las encuestas de la "
         "sección 20, mientras que una respuesta abierta no. La segunda es el tiempo del "
         "especialista, el recurso más escaso de todo el proyecto. La tercera es evitar el sesgo "
         "del entrevistador, ya que las opciones se leen tal como están escritas.")
    para(doc,
         "El instrumento consta de **36 reactivos** repartidos en siete bloques: 33 cerrados y "
         "sólo 3 abiertos, situados al final para recoger lo que las opciones no pudieran "
         "capturar. Ocho de los reactivos cerrados emplean una escala de valoración de cinco "
         "puntos y el resto son de opción múltiple con respuesta única, salvo donde se indica que "
         "admiten varias. Los reactivos con escala usan la siguiente correspondencia: **" +
         LIKERT + "**.")


# --------------------------------------------------------------------------
def _cuestionario(doc):
    h2(doc, "21.4 Cuestionario y respuestas obtenidas")
    para(doc,
         "Las tablas siguientes reproducen el instrumento completo con la respuesta registrada en "
         "cada reactivo.")

    # ---------------- BLOQUE A ----------------
    h3(doc, "21.4.1 Bloque A — Perfil profesional")
    table(doc, HDR, [
        ["A1", "¿Cuál es su especialidad o subespecialidad principal?",
         "a) Cardiología clínica · b) Cardiología intervencionista · c) Electrofisiología · "
         "d) Imagen cardiovascular · e) Urgencias o medicina crítica · f) Otra",
         "**f) Otra: medicina interna**"],
        ["A2", "¿Cuántos años de experiencia tiene ejerciendo la cardiología?",
         "a) Menos de 5 · b) De 5 a 10 · c) De 11 a 20 · d) Más de 20",
         "**a) Menos de 5**"],
        ["A3", "¿En qué tipo de institución ejerce actualmente? (admite varias)",
         "a) Hospital público · b) Hospital privado · c) Consultorio propio · "
         "d) Hospital universitario o de enseñanza · e) Clínica de primer nivel",
         "**a) Hospital público**"],
        ["A4", "¿Cuántos electrocardiogramas interpreta en una semana promedio?",
         "a) Menos de 10 · b) De 10 a 30 · c) De 31 a 60 · d) Más de 60",
         "**b) De 10 a 30**"],
        ["A5", "¿En qué formato recibe habitualmente los electrocardiogramas? (admite varias)",
         "a) Papel impreso · b) Fotografía o PDF · c) Señal digital del electrocardiógrafo · "
         "d) Desde el expediente clínico electrónico",
         "**a) Papel impreso**"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 28. Bloque A — Perfil profesional del informante.")

    # ---------------- BLOQUE B ----------------
    h3(doc, "21.4.2 Bloque B — La inteligencia artificial en la cardiología")
    table(doc, HDR, [
        ["B1", "¿Qué tanto ha oído hablar del uso de inteligencia artificial en cardiología?",
         "a) Nada · b) Poco, de forma general · c) Bastante, sigo el tema · "
         "d) He usado o uso alguna herramienta",
         "**b) Poco, de forma general**"],
        ["B2", "¿Ha utilizado alguna herramienta con inteligencia artificial en su práctica "
               "clínica?",
         "a) No, nunca · b) Sí, de interpretación de ECG · c) Sí, de imagen cardiovascular · "
         "d) Sí, de otro tipo · e) Sólo en demostraciones",
         "**d) Sí, de otro tipo**"],
        ["B3", "¿Qué tan extendido cree que estará el apoyo diagnóstico con inteligencia "
               "artificial en la cardiología mexicana dentro de cinco años?",
         "a) Marginal, casi sin uso · b) Sólo en algunos centros privados · "
         "c) En la mayoría de hospitales de tercer nivel · d) Generalizado en todos los niveles",
         "**d) Generalizado en todos los niveles**"],
        ["B4", "¿Cuál considera el **principal obstáculo** para su adopción en México?",
         "a) Falta de confianza clínica · b) Costo · c) Ausencia de regulación y certificación · "
         "d) Resistencia del personal médico · e) Infraestructura tecnológica insuficiente · "
         "f) Incertidumbre sobre la responsabilidad legal",
         "**b) Costo**"],
        ["B5", "¿Cuál sería el **mayor beneficio** de una herramienta de este tipo?",
         "a) Reducir el tiempo hasta el diagnóstico · b) Priorizar los casos críticos · "
         "c) Disminuir errores de interpretación · d) Apoyar a médicos no especialistas · "
         "e) Estandarizar criterios entre profesionales",
         "**a) Reducir el tiempo hasta el diagnóstico**"],
        ["B6", "¿En qué escenario resultaría más útil una IA que lea electrocardiogramas?",
         "a) Servicio de urgencias · b) Primer nivel sin cardiólogo · c) Consulta externa · "
         "d) Telemedicina o zonas rurales · e) Tamizaje poblacional",
         "**a) Servicio de urgencias**"],
        ["B7", "Valore: «La inteligencia artificial aplicada al ECG ya está lo bastante madura "
               "para usarse hoy como herramienta de apoyo».", LIKERT,
         "**4 — De acuerdo**"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 29. Bloque B — Percepción sobre la inteligencia artificial en la "
                 "disciplina.")

    # ---------------- BLOQUE C ----------------
    h3(doc, "21.4.3 Bloque C — Viabilidad del proyecto")
    table(doc, HDR, [
        ["C1", "El sistema clasifica en cuatro categorías: infarto, latidos anormales, historial "
               "de infarto y normal. ¿Le parece un alcance útil?",
         "a) Insuficiente para ser útil · b) Útil sólo como tamizaje inicial · "
         "c) Adecuado para el propósito · d) Debería ampliarse a arritmias específicas",
         "**a) Insuficiente para ser útil**"],
        ["C2", "El sistema parte de una **fotografía** del ECG impreso en papel. ¿Qué opina de "
               "esa decisión?",
         "a) Poco fiable, preferiría señal digital · b) Aceptable si la foto es de buena calidad "
         "· c) Buena decisión, el papel es lo que hay en la práctica · d) Indiferente",
         "**b) Aceptable si la foto es de buena calidad**"],
        ["C3", "Valore: «Es preferible una sensibilidad del 100 % para infarto, aunque genere "
               "algunas falsas alarmas, que lo contrario».", LIKERT,
         "**2 — En desacuerdo**"],
        ["C4", "¿Qué exactitud mínima le pediría al modelo para considerarlo usable?",
         "a) No lo usaría por debajo del 80 % · b) Del 80 % al 89 % · c) Del 90 % al 94 % · "
         "d) 95 % o más · e) La exactitud global no basta: exijo sensibilidad por clase",
         "**c) Del 90 % al 94 %**"],
        ["C5", "¿Qué tan viable ve el proyecto más allá del ámbito académico?",
         "a) Inviable · b) Viable sólo como ejercicio académico · "
         "c) Viable como piloto en una institución · d) Viable como producto comercial",
         "**d) Viable como producto comercial**"],
        ["C6", "¿Cuál es el **riesgo principal** que identifica en la herramienta?",
         "a) Falsos negativos · b) Que el médico se apoye en exceso en ella · "
         "c) Mala calidad de las fotografías · d) Protección de los datos del paciente · "
         "e) Responsabilidad legal ante un error · f) Falta de certificación sanitaria",
         "**a) Falsos negativos**"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 30. Bloque C — Viabilidad del proyecto.")

    # ---------------- BLOQUE D ----------------
    h3(doc, "21.4.4 Bloque D — Uso en su práctica clínica")
    table(doc, HDR, [
        ["D1", "Si dispusiera de esta herramienta mañana, ¿la usaría?",
         "a) No la usaría · b) Sólo para probarla · c) Sí, en casos seleccionados · "
         "d) Sí, de forma rutinaria",
         "**c) Sí, en casos seleccionados**"],
        ["D2", "¿En qué momento de su flujo de trabajo le resultaría más útil?",
         "a) Antes de abrir el estudio, para priorizar · b) Mientras lo interpreto, como segunda "
         "opinión · c) Después de mi lectura, como verificación · d) No la integraría",
         "**c) Después de mi lectura, como verificación**"],
        ["D3", "¿Cuál es el tiempo máximo de respuesta que aceptaría por estudio?",
         "a) Menos de 5 segundos · b) Entre 5 y 30 segundos · c) Hasta 2 minutos · "
         "d) No importa si el resultado llega de forma asíncrona",
         "**a) Menos de 5 segundos**"],
        ["D4", "El sistema resalta con un recuadro la derivación donde detecta la anomalía. "
               "¿Cómo valora esa función?",
         "a) Imprescindible · b) Útil · c) Indiferente · d) Distractora",
         "**b) Útil**"],
        ["D5", "¿Cómo prefiere que se le presente el resultado?",
         "a) Probabilidad porcentual por clase · b) Categoría de riesgo (alto, medio, bajo) · "
         "c) Ambas a la vez · d) Sólo el señalamiento de la anomalía, sin conclusión",
         "**b) Categoría de riesgo**"],
        ["D6", "Valore: «Estaría dispuesto a autorizar, denegar o corregir cada predicción, "
               "sabiendo que mi decisión queda registrada con mi nombre y la hora».", LIKERT,
         "**4 — De acuerdo**"],
        ["D7", "¿Cuánto tiempo dedicaría a capacitarse para usar el sistema con soltura?",
         "a) Menos de 30 minutos · b) De 1 a 2 horas · c) Media jornada · "
         "d) El que haga falta",
         "**a) Menos de 30 minutos**"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 31. Bloque D — Uso en la práctica clínica del informante.")

    # ---------------- BLOQUE E ----------------
    h3(doc, "21.4.5 Bloque E — Adopción institucional")
    table(doc, HDR, [
        ["E1", "En su institución, ¿quién decidiría la adopción de una herramienta así?",
         "a) Jefatura de cardiología · b) Dirección médica · c) Área de sistemas · "
         "d) Comité de calidad · e) Departamento de compras · f) Decisión colegiada",
         "**a) Jefatura de cardiología**"],
        ["E2", "¿Qué haría falta para que su institución la adoptara? (admite varias)",
         "a) Certificación sanitaria (COFEPRIS) · b) Validación con datos de la propia "
         "institución · c) Integración con el expediente electrónico · d) Presupuesto asignado · "
         "e) Aval del comité de ética · f) Capacitación del personal",
         "**a) Certificación sanitaria (COFEPRIS)**"],
        ["E3", "¿Qué costo mensual por institución le parecería razonable?",
         "a) Menos de $1 000 MXN · b) De $1 000 a $5 000 · c) De $5 000 a $20 000 · "
         "d) Más de $20 000 · e) No sabría estimarlo",
         "**a) Menos de $1 000 MXN**"],
        ["E4", "Valore: «Que la receta electrónica con firma se emita dentro del mismo sistema, "
               "con catálogo oficial de medicamentos, aportaría valor real».", LIKERT,
         "**4 — De acuerdo**"],
        ["E5", "El 92 % del personal médico encuestado pidió poder compartir el expediente con "
               "un colega para interconsulta. ¿Cómo lo valora?",
         "a) Imprescindible · b) Útil · c) Indiferente · d) Problemático por confidencialidad",
         "*Sin respuesta*"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 32. Bloque E — Condiciones para la adopción institucional.")

    # ---------------- BLOQUE F ----------------
    h3(doc, "21.4.6 Bloque F — Proyecciones")
    table(doc, HDR, [
        ["F1", "Dentro de cinco años, ¿qué papel tendrá la inteligencia artificial en la lectura "
               "del electrocardiograma?",
         "a) Ninguno relevante · b) Apoyo rutinario bajo supervisión médica · "
         "c) Lectura autónoma en los casos simples · d) Sustituirá la lectura inicial",
         "**b) Apoyo rutinario bajo supervisión médica**"],
        ["F2", "¿Cree que esta tecnología cambiará la formación del cardiólogo?",
         "a) No la cambiará · b) Sí: deberá aprender a supervisar y auditar la IA · "
         "c) Sí, la cambiará profundamente · d) No lo sé",
         "**b) Sí: deberá aprender a supervisar y auditar la IA**"],
        ["F3", "¿Recomendaría continuar el desarrollo de este proyecto?",
         "a) No lo recomendaría · b) Sí, con cambios mayores · c) Sí, con ajustes menores · "
         "d) Sí, tal como está planteado",
         "**c) Sí, con ajustes menores**"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 33. Bloque F — Proyecciones de la tecnología y recomendación final.")

    # ---------------- BLOQUE G ----------------
    h3(doc, "21.4.7 Bloque G — Preguntas abiertas")
    table(doc,
          ["Nº", "Pregunta", "Respuesta textual"],
          [["G1", "¿Qué le haría desconfiar de la herramienta hasta el punto de dejar de usarla?",
            "«Interpretación errónea.»"],
           ["G2", "¿Qué funcionalidad añadiría o corregiría antes de llevarla a un piloto con "
                  "pacientes reales?",
            "«Taquiarritmias, bradiarritmias, alteraciones de conducción.»"],
           ["G3", "¿Bajo qué condiciones no recomendaría su uso?",
            "«Atención de urgencias.»"]],
          widths=[0.9, 7.0, 8.0], size=9)
    caption(doc, "Tabla 34. Bloque G — Reactivos abiertos.")


# --------------------------------------------------------------------------
def _alcance(doc):
    h2(doc, "21.5 Alcance de la evidencia obtenida")
    para(doc,
         "El informante es un **médico en formación**: cursa la especialidad en cardiología y "
         "realiza actualmente el internado. Su práctica transcurre en un hospital público (A3), "
         "donde interpreta entre 10 y 30 electrocardiogramas por semana (A4), recibidos en papel "
         "impreso (A5), y acumula menos de cinco años de ejercicio (A2). Este apartado precisa "
         "ese perfil porque cada bloque del cuestionario resiste un peso distinto.")
    para(doc,
         "Los bloques **C, D y G**, que se refieren al criterio clínico y al uso del sistema, son "
         "los que mejor sostiene. El informante se está formando específicamente en cardiología e "
         "interpreta electrocardiogramas a diario, de modo que su valoración sobre qué entidades "
         "debería reconocer el clasificador (C1, G2), sobre el umbral de exactitud exigible (C4) "
         "y sobre cómo integraría la herramienta en su jornada (D1 a D7) responde a un criterio "
         "formado y a una práctica real. Se suma que **su situación coincide con el usuario que "
         "el proyecto dice querer apoyar**: un médico no especialista, en el sector público, que "
         "lee un volumen considerable de trazados sobre papel, es decir, el escenario de primer "
         "contacto de la sección 8.1.")
    para(doc,
         "Los bloques **B y E** deben leerse con reserva, por motivos distintos. En el bloque B, "
         "el propio informante declara conocer **poco el estado de la inteligencia artificial en "
         "cardiología** (B1), por lo que su pronóstico a cinco años (B3) es una impresión y no "
         "una previsión informada. En el bloque E, las preguntas indagan sobre decisiones de "
         "compra, requisitos regulatorios y presupuesto institucional, terreno al que un médico "
         "en formación no tiene acceso: sus respuestas sobre quién decide la adopción (E1), qué "
         "haría falta para adoptarla (E2) y cuánto costaría de forma razonable (E3) **no "
         "constituyen evidencia sobre el comportamiento de la institución**, sino la percepción "
         "de un profesional que aún no participa en esas decisiones.")
    para(doc,
         "A ello se añade que se trata de **un solo informante**. El conjunto describe, por "
         "tanto, un criterio clínico cualificado y en formación, no la posición del gremio "
         "cardiológico ni la de las instituciones de salud.")
    note(doc,
         "Por ese motivo la sección se titula «Entrevista a Médico en Formación en Cardiología». "
         "Los hallazgos clínicos que siguen se presentan con esa procedencia; los relativos a la "
         "adopción institucional quedan explícitamente marcados como pendientes de verificar con "
         "un responsable de decisión (SC-12 y SC-13).")


# --------------------------------------------------------------------------
def _sintesis(doc):
    h2(doc, "21.6 Síntesis de las respuestas")
    table(doc,
          ["Bloque", "Síntesis"],
          [["A. Perfil profesional",
            "Médico en formación —cursa la especialidad en cardiología y realiza el internado— "
            "en hospital público, con menos de cinco años de ejercicio, que interpreta de 10 a 30 "
            "electrocardiogramas semanales recibidos en papel."],
           ["B. La IA en la cardiología",
            "Conocimiento general del tema y experiencia previa con inteligencia artificial de "
            "otro tipo. Prevé que en cinco años estará generalizada en todos los niveles de "
            "atención y está de acuerdo con que ya es lo bastante madura para usarse como apoyo. "
            "Señala el **costo** como principal obstáculo, la **reducción del tiempo hasta el "
            "diagnóstico** como mayor beneficio y **urgencias** como el escenario de mayor "
            "utilidad."],
           ["C. Viabilidad del proyecto",
            "Considera el alcance de cuatro clases **insuficiente para ser útil**, aunque juzga "
            "aceptable la entrada fotográfica si la calidad es buena. Fija el umbral de exactitud "
            "entre 90 % y 94 %, identifica los **falsos negativos** como riesgo principal y, aun "
            "así, ve el proyecto **viable como producto comercial**. Se manifiesta en desacuerdo "
            "con sacrificar precisión para alcanzar sensibilidad del 100 %."],
           ["D. Uso en su práctica clínica",
            "Lo usaría en casos seleccionados y **después de su propia lectura, como "
            "verificación**. Exige respuesta en menos de cinco segundos, valora el resaltado de "
            "anomalías como útil, prefiere el resultado como **categoría de riesgo** y acepta "
            "validar cada predicción con su nombre registrado. No dedicaría más de 30 minutos a "
            "capacitarse."],
           ["E. Adopción institucional",
            "A su juicio la decisión correspondería a la jefatura de cardiología y la condición "
            "indispensable sería la **certificación sanitaria**; sitúa el costo mensual razonable "
            "por debajo de $1 000 MXN. Coincide en que la receta electrónica con firma aportaría "
            "valor. No respondió sobre la interconsulta. *Bloque de valor limitado: véase 21.5.*"],
           ["F. Proyecciones",
            "En cinco años ve la inteligencia artificial como apoyo rutinario bajo supervisión "
            "médica, con impacto en la formación del cardiólogo, que deberá aprender a "
            "supervisarla y auditarla. Recomienda continuar el proyecto **con ajustes menores**."],
           ["G. Reactivos abiertos",
            "Lo que le haría abandonar la herramienta es la **interpretación errónea**. Antes de "
            "un piloto añadiría **taquiarritmias, bradiarritmias y alteraciones de la "
            "conducción**. No la recomendaría en **atención de urgencias**."]],
          widths=[3.4, 12.5], size=9)
    caption(doc, "Tabla 35. Síntesis de la entrevista por bloque.")


# --------------------------------------------------------------------------
def _hallazgos(doc):
    h2(doc, "21.7 Hallazgos clave")
    para(doc,
         "La entrevista no valida el proyecto en su forma actual. Confirma la pertinencia del "
         "problema y la disposición a usar la herramienta, pero refuta dos decisiones de diseño y "
         "deja abiertas dos cuestiones que el instrumento no pudo resolver.")

    h3(doc, "21.7.1 El alcance diagnóstico es insuficiente")
    para(doc,
         "Es el hallazgo de mayor consecuencia y procede del bloque que el informante sostiene "
         "con más solidez, por estar formándose precisamente en cardiología. Califica las cuatro "
         "clases del modelo como **insuficientes para ser útiles** (C1) y, al preguntársele qué "
         "añadiría antes de un piloto, responde sin ambigüedad: **taquiarritmias, bradiarritmias "
         "y alteraciones de la conducción** (G2). Son precisamente las entidades que la sección "
         "11.1 excluye del alcance y que la sección 18.2 reconoce como limitación.")
    para(doc,
         "La objeción no apunta al enfoque del sistema, sino a la cobertura clínica del "
         "clasificador: un modelo que no distingue una fibrilación auricular de un bloqueo "
         "auriculoventricular deja fuera buena parte de lo que un médico busca en un "
         "electrocardiograma. Conviene subrayar que las tres familias señaladas no son un "
         "añadido incremental sobre las cuatro clases actuales; exigen un conjunto de datos "
         "distinto y un reentrenamiento completo del modelo.")

    h3(doc, "21.7.2 El punto de uso previsto no coincide con el declarado")
    para(doc,
         "El proyecto se justifica en las secciones 5.3 y 7 como una herramienta de **triaje "
         "previo**: filtra y prioriza los estudios antes de que el médico los abra. El informante "
         "declara que la usaría **después de su propia lectura, como verificación** (D2). Es un "
         "uso legítimo y valioso —una segunda opinión que reduce el error—, pero desplaza la "
         "propuesta de valor: en verificación el sistema no ahorra tiempo de lectura, que es "
         "justamente el beneficio que él mismo identifica como el mayor de la tecnología (B5)."
         )

    h3(doc, "21.7.3 El modelo económico sigue sin validar")
    para(doc,
         "El informante señala el **costo** como principal obstáculo para la adopción (B4) y "
         "sitúa el precio mensual razonable **por debajo de $1 000 MXN por institución** (E3). "
         "Confrontada con el costo de infraestructura calculado en la sección 24 —entre $1 059 y "
         "$2 819 MXN mensuales a precio de lista—, esa cifra no cubriría ni la operación de una sola instalación. Sin embargo, **la respuesta no puede sostener esa conclusión**: procede de "
         "un médico en formación sin participación en las decisiones presupuestales de su "
         "institución (véase 21.5).")
    para(doc,
         "El hallazgo real, por tanto, no es que el precio sea inviable, sino que **el modelo "
         "económico del proyecto no ha sido contrastado con nadie que decida presupuestos**. La "
         "cifra de E3 queda registrada como una señal a verificar, no como un dato de mercado.")

    h3(doc, "21.7.4 La certificación sanitaria aparece como condición de entrada")
    para(doc,
         "Preguntado por lo que haría falta para que su institución adoptara la herramienta, "
         "responde **certificación sanitaria de COFEPRIS** (E2), requisito que la sección 11.1 "
         "excluye explícitamente del alcance del proyecto. La respuesta tiene el mismo límite que "
         "la anterior: la emite alguien ajeno a los procesos de adquisición. Su valor está en que "
         "coincide con lo que el propio documento ya asume —el salto del prototipo académico al "
         "uso clínico real tiene una barrera regulatoria previa a cualquier consideración "
         "técnica—, y en que conviene documentar esa ruta antes de plantear un despliegue.")

    h3(doc, "21.7.5 Lo que sí queda respaldado")
    para(doc,
         "Cuatro decisiones del proyecto salen confirmadas. La **entrada fotográfica** se juzga "
         "aceptable cuando la calidad es buena (C2), lo que valida la apuesta por el papel "
         "impreso frente a la señal digital. La **latencia exigida**, menos de cinco segundos "
         "(D3), la cumple el sistema con holgura, ya que mide entre 0.3 y 0.9 segundos. La "
         "**validación humana registrada** cuenta con su acuerdo explícito (D6), lo que sostiene "
         "el paradigma central de la plataforma. Y la **receta electrónica con firma** se "
         "considera de valor real (E4). A ello se suma que el informante ve el proyecto viable "
         "como producto comercial (C5) y recomienda continuarlo (F3).")


# --------------------------------------------------------------------------
def _tensiones(doc):
    h2(doc, "21.8 Tensiones detectadas en las respuestas")
    para(doc,
         "Tres pares de respuestas apuntan en direcciones distintas. Se registran sin resolverlas, "
         "porque señalan cuestiones que conviene aclarar en una entrevista posterior antes de "
         "tomar decisiones de diseño sobre ellas.")
    table(doc,
          ["Tensión", "Respuestas implicadas", "Lectura posible"],
          [["Riesgo del falso negativo frente a rechazo de la sensibilidad máxima",
            "C6 identifica los **falsos negativos** como riesgo principal, pero C3 se manifiesta "
            "**en desacuerdo** con preferir sensibilidad del 100 % a costa de falsas alarmas.",
            "Podría estar rechazando el exceso de falsas alarmas en un servicio saturado más que "
            "la prioridad de la sensibilidad en sí. Coincide con G3, donde desaconseja la "
            "herramienta en urgencias."],
           ["Alcance insuficiente frente a ajustes menores",
            "C1 califica el alcance de **insuficiente para ser útil** y G2 pide tres familias "
            "diagnósticas nuevas, pero F3 recomienda continuar **con ajustes menores**.",
            "Ampliar el clasificador a arritmias y trastornos de conducción no es un ajuste "
            "menor: exige otro conjunto de datos y un reentrenamiento completo. Es probable que "
            "la valoración «menores» se refiera al producto y no al modelo."],
           ["Urgencias como mejor escenario y a la vez como contraindicación",
            "B6 señala **urgencias** como el escenario de mayor utilidad, mientras que G3 indica "
            "que **no recomendaría su uso en atención de urgencias**.",
            "La lectura más coherente es que reconoce el valor potencial en urgencias, pero no "
            "con el alcance diagnóstico actual: en ese servicio se necesitan justamente las "
            "arritmias que el modelo no cubre."]],
          widths=[3.6, 6.3, 6.0], size=8.5)
    caption(doc, "Tabla 36. Tensiones entre respuestas del informante.")


# --------------------------------------------------------------------------
def _solicitudes(doc):
    h2(doc, "21.9 Solicitudes de cambio derivadas de la entrevista")
    para(doc,
         "Conforme al proceso de la sección 19.3, los requerimientos que exceden el alcance "
         "vigente se registran como solicitudes formales y no se incorporan sin aprobación. La "
         "numeración continúa la de la tabla 26, correspondiente a las encuestas.")
    table(doc,
          ["ID", "Solicitud", "Origen", "Tipo", "Aprobación requerida", "Estado"],
          [["SC-07", "Ampliar el alcance diagnóstico del clasificador a taquiarritmias, "
                     "bradiarritmias y alteraciones de la conducción.",
            "C1, G2", "Mayor", "Asesores académicos", "**Propuesta**"],
           ["SC-08", "Incorporar un modo de verificación posterior a la lectura del médico, "
                     "además del triaje previo que el sistema ofrece hoy.",
            "D2", "Medio", "Acuerdo del equipo", "**Propuesta**"],
           ["SC-09", "Mostrar el resultado también como categoría de riesgo, junto a la "
                     "probabilidad porcentual pedida en la encuesta (SC-03).",
            "D5", "Menor", "Responsable del componente",
            "**Implementada:** la cola del panel clasifica cada estudio en riesgo alto, medio o "
            "bajo"],
           ["SC-10", "Contrastar el modelo de sostenimiento económico con un responsable "
                     "presupuestal, dado que la señal de precio de E3 no procede de quien decide.",
            "B4, E3", "Mayor", "Asesores académicos", "**Propuesta**"],
           ["SC-11", "Documentar la ruta de certificación sanitaria como condición previa a "
                     "cualquier despliegue institucional.",
            "E2", "Mayor", "Asesores académicos", "**Propuesta**"],
           ["SC-12", "Contrastar los hallazgos clínicos con un cardiólogo en ejercicio, en "
                     "particular las respuestas C1 y C3.",
            "Sección 21.5", "Menor", "Project Manager", "**Propuesta**"],
           ["SC-13", "Entrevistar a un responsable de decisión institucional (jefatura, "
                     "dirección médica o compras) sobre adopción, requisitos y presupuesto.",
            "Sección 21.5, bloque E", "Menor", "Project Manager", "**Propuesta**"]],
          widths=[1.2, 5.6, 1.5, 1.4, 3.2, 3.0], size=8.5)
    caption(doc, "Tabla 37. Solicitudes de cambio derivadas de la entrevista.")

    h2(doc, "21.9.1 Impacto en el documento")
    table(doc,
          ["Hallazgo", "Sección afectada", "Consecuencia"],
          [["Alcance de cuatro clases insuficiente (C1, G2)",
            "Secciones 10.1, 11.1, 18.2",
            "La limitación ya está documentada; la entrevista la eleva de restricción asumida a "
            "objeción clínica expresa."],
           ["Uso como verificación y no como triaje (D2)",
            "Secciones 5.3, 7, 13.1.2",
            "La propuesta de valor debe admitir ambos puntos de uso; afecta al diseño de la "
            "pantalla de estudio."],
           ["Señal de precio por debajo del costo (E3)",
            "Secciones 4.3, 7, 24",
            "Evidencia débil por el perfil del informante. El hallazgo utilizable es que el "
            "modelo económico no se ha contrastado con quien decide presupuestos."],
           ["Certificación sanitaria exigida (E2)",
            "Sección 11.1",
            "Coincide con la barrera regulatoria que el documento ya asume; conviene documentar "
            "la ruta de certificación."],
           ["Latencia, validación registrada y receta electrónica respaldadas (D3, D6, E4)",
            "Sección 13.2 (RNF-05), sección 13.1.2 (RF-W04, RF-W05)",
            "Los requerimientos correspondientes quedan confirmados por evidencia de campo."]],
          widths=[4.6, 3.3, 8.0], size=8.5)
    caption(doc, "Tabla 38. Trazabilidad de los hallazgos de la entrevista hacia el documento.")


# --------------------------------------------------------------------------
def _etica(doc):
    h2(doc, "21.10 Consideraciones éticas")
    bullets(doc, [
        "La participación fue voluntaria y el informante otorgó su consentimiento antes de "
        "responder.",
        "El informante pidió que su nombre no apareciera en el documento, por lo que se identifica "
        "únicamente por especialidad, años de experiencia y tipo de institución.",
        "Durante la aplicación no se mostraron ni se comentaron datos de pacientes reales "
        "identificables.",
        "Se dejó constancia expresa de que el sistema es un prototipo académico sin certificación "
        "como dispositivo médico y de que su salida no debe emplearse para decidir sobre la salud "
        "de ninguna persona.",
    ])
