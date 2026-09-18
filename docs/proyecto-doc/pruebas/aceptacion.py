# -*- coding: utf-8 -*-
"""Seccion 7 — Pruebas de usuario o aceptacion."""
from doclib import caption, h1, h2, h3, note, numbers, para, table


def build(doc):
    h1(doc, "7. Pruebas de usuario o aceptación")
    _situacion(doc)
    _estrategia(doc)
    _criterios(doc)
    _casos(doc)
    _registro(doc)


def _situacion(doc):
    h2(doc, "7.1 Situación actual")
    para(doc,
         "Una prueba de aceptación la ejecutan los usuarios finales, o quien los representa, para "
         "decidir si el sistema cumple lo que necesitan. Su diferencia con las pruebas anteriores "
         "está en quién juzga: el equipo verifica que el sistema hace lo especificado y el usuario "
         "valida que lo especificado resuelve su problema.")
    para(doc,
         "CardioDetect todavía no ha pasado por pruebas de aceptación. Ningún médico ni paciente "
         "ha usado el sistema desplegado para realizar tareas reales. Hubo dos motivos. El primero "
         "es de calendario: el plan de desarrollo sitúa las pruebas integrales en la fase F8, de "
         "noviembre a diciembre, y el flujo de acceso en dos pasos quedó listo apenas el 13 de "
         "septiembre. El segundo es de preparación: antes de citar a médicos hacía falta que el "
         "sistema estuviera en la nube y no sólo en la computadora de desarrollo.")
    para(doc,
         "Existen dos antecedentes que conviene distinguir de una prueba de aceptación. La "
         "encuesta A a 26 integrantes del personal médico midió la disposición a usar una "
         "herramienta así: el 57.7 % confiaría en un prediagnóstico de IA y el 69.2 % quiere que "
         "se marquen las zonas anómalas. Esa encuesta se respondió sin ver el sistema, así que "
         "mide una expectativa. El segundo antecedente es la prueba de la app en el teléfono del "
         "desarrollador, descrita en la sección 6.6. Ninguno de los dos sustituye la aceptación, "
         "pero ambos sirven para diseñarla: las respuestas de la encuesta se convirtieron en "
         "criterios de aceptación medibles.")


def _estrategia(doc):
    h2(doc, "7.2 Estrategia propuesta")
    h3(doc, "7.2.1 Tipo de prueba")
    para(doc,
         "Proponemos una prueba de aceptación de usuario (UAT) moderada, con tareas guiadas por "
         "escenario, del tipo alfa: se realiza en un entorno controlado, con el equipo presente y "
         "sobre el sistema desplegado en Azure. Una prueba beta, con médicos que usen el sistema "
         "por su cuenta durante semanas, queda fuera de alcance porque exigiría datos clínicos "
         "reales y un aviso de privacidad que el proyecto aún no tiene.")

    h3(doc, "7.2.2 Participantes")
    table(doc,
          ["Perfil", "Número", "Cómo se recluta", "Rol en la prueba"],
          [["Médico en formación en cardiología", "1", "La persona entrevistada para el "
            "Project Charter", "Casos del médico; juicio clínico sobre el prediagnóstico"],
           ["Médicos generales o especialistas", "4", "Participantes de la encuesta A que "
            "acepten ser contactados, y contactos de los asesores", "Casos del médico"],
           ["Pacientes o adultos de la población general", "5", "Participantes de la encuesta B "
            "y familiares, con al menos dos mayores de 50 años", "Casos del paciente en la app"]],
          widths=[4.0, 1.6, 5.3, 5.0], size=9)
    caption(doc, "Tabla 19. Participantes propuestos para la prueba de aceptación.")
    para(doc,
         "Cinco participantes por perfil es la cifra que Nielsen y Landauer (1993) asocian con la "
         "detección de la mayoría de los problemas de uso en una prueba cualitativa. La incluimos "
         "como mínimo razonable para un proyecto académico, sabiendo que no permite generalizar "
         "estadísticamente.")

    h3(doc, "7.2.3 Entorno y datos")
    para(doc,
         "Las sesiones se harán sobre la versión desplegada en Azure. Cada participante recibirá "
         "una cuenta de prueba y configurará su propio autenticador, de modo que el segundo factor "
         "se pruebe tal como lo vivirá un usuario. No se usarán datos de pacientes reales. Los "
         "expedientes serán ficticios y los electrocardiogramas saldrán del conjunto de datos de "
         "Khan y Hussain, impresos en papel para que los pacientes los fotografíen. Se "
         "seleccionarán de antemano ECG de las cuatro clases y al menos uno que el modelo "
         "clasifique mal, para observar si el médico detecta el error.")

    h3(doc, "7.2.4 Procedimiento")
    numbers(doc, [
        "Consentimiento informado por escrito, que explica que el sistema es un prototipo "
        "académico sin validez diagnóstica.",
        "Capacitación de 20 minutos con un video corto y una demostración. El límite viene del "
        "reactivo 14 de la encuesta A: el 69.2 % de los médicos no invertiría más de 30 minutos.",
        "Ejecución de los casos de la sección 7.4 sin ayuda. El moderador sólo interviene si el "
        "participante queda bloqueado más de tres minutos, y lo registra.",
        "Protocolo de pensar en voz alta durante las tareas, grabando la pantalla con permiso.",
        "Cuestionario SUS de 10 reactivos y cuestionario breve de confianza en el prediagnóstico.",
        "Entrevista de cierre de 10 minutos: qué cambiaría, qué no usaría y si lo recomendaría.",
    ])

    h3(doc, "7.2.5 Instrumentos y métricas")
    table(doc,
          ["Métrica", "Instrumento", "Cómo se calcula"],
          [["Tasa de éxito por tarea", "Hoja de observación", "Tareas completadas sin ayuda / "
            "tareas intentadas"],
           ["Tiempo por tarea", "Grabación de pantalla", "Del inicio de la tarea a su resultado "
            "visible"],
           ["Errores", "Hoja de observación", "Acciones que desvían de la ruta o que el "
            "participante corrige"],
           ["Usabilidad percibida", "System Usability Scale (Brooke, 1996)", "Puntaje de 0 a 100"],
           ["Confianza en la IA", "Cinco reactivos Likert propios", "Media por reactivo"],
           ["Defectos", "Bitácora de defectos", "Conteo por severidad: crítica, mayor, menor"]],
          widths=[3.8, 4.8, 7.3], size=9)
    caption(doc, "Tabla 20. Métricas de la prueba de aceptación.")
    note(doc,
         "El cuestionario de confianza es un instrumento propio y no está validado. Antes de "
         "aplicarlo conviene someterlo a juicio de expertos y a una prueba piloto con dos personas, "
         "como piden las necesidades N-M12 y N-M13 del documento de Necesidades. En la encuesta B un "
         "reactivo sin prueba piloto dejó inservibles 21 de 30 respuestas.")


def _criterios(doc):
    h2(doc, "7.3 Criterios de aceptación")
    para(doc,
         "El sistema se considerará aceptado si cumple todos los criterios obligatorios. Cada uno "
         "se liga a su origen, para que el umbral no sea arbitrario.")
    table(doc,
          ["ID", "Criterio", "Umbral", "Origen", "Tipo"],
          [["CA-01", "Tasa de éxito en el flujo HITL (casos UAT-M03 a UAT-M05)", "≥ 80 %",
            "RF-W03, RF-W04", "Obligatorio"],
           ["CA-02", "Tasa de éxito al subir un ECG desde la app (UAT-P02)", "≥ 80 %",
            "RF-M03", "Obligatorio"],
           ["CA-03", "Puntaje SUS medio de médicos y de pacientes", "≥ 68", "Promedio de "
            "referencia (Bangor et al., 2008)", "Obligatorio"],
           ["CA-04", "Defectos críticos abiertos", "0", "Riesgo clínico", "Obligatorio"],
           ["CA-05", "Tiempo entre subir el ECG y ver el prediagnóstico, medido en la sesión",
            "≤ 5 s", "RNF-05; entrevista, reactivo D3", "Obligatorio"],
           ["CA-06", "Médicos que detectan el ECG mal clasificado a propósito", "≥ 4 de 5",
            "Reactivo 16: autoridad del médico", "Obligatorio"],
           ["CA-07", "Firma de receta completada sin ayuda", "100 %", "RF-W05, NOM-024",
            "Obligatorio"],
           ["CA-08", "Participantes que recomendarían el sistema", "≥ 60 %", "Reactivo 3: 57.7 % "
            "confiaría", "Deseable"],
           ["CA-09", "Médicos que consideran útil el marcado de anomalías", "≥ 69 %",
            "Reactivo 4: 69.2 %", "Deseable"]],
          widths=[1.4, 5.7, 1.9, 4.4, 2.5], size=8.5)
    caption(doc, "Tabla 21. Criterios de aceptación.")
    para(doc,
         "Un defecto es crítico si puede llevar a una decisión clínica equivocada sin que el médico "
         "lo advierta, si expone datos de un paciente a otra persona o si impide completar el "
         "flujo HITL. CA-06 es el criterio más importante: el paradigma HITL sólo protege al "
         "paciente si el médico revisa de verdad el prediagnóstico en lugar de autorizarlo por "
         "costumbre.")


def _casos(doc):
    h2(doc, "7.4 Casos de aceptación")
    para(doc,
         "Los casos se redactaron con la estructura Dado, Cuando, Entonces, la misma de los "
         "escenarios BDD de la sección 4.5. Así, un caso que se valide en la sesión con usuarios "
         "puede automatizarse después como escenario de Cucumber.")
    h3(doc, "7.4.1 Portal del médico")
    table(doc,
          ["ID", "Requisito", "Escenario (Dado / Cuando / Entonces)", "Acepta si"],
          [["UAT-M01", "RF-W01", "Dado un médico con cuenta nueva, cuando entra por primera vez, "
            "entonces configura Google Authenticator con el QR y accede", "Lo logra sin ayuda en "
            "menos de 5 min"],
           ["UAT-M02", "RF-W02", "Dada la lista de pacientes, cuando busca a «María López», "
            "entonces abre su expediente", "Menos de 1 min"],
           ["UAT-M03", "RF-W03", "Dado un estudio prediagnosticado, cuando lo abre, entonces "
            "identifica la clase, la confianza y la derivación marcada", "Explica en voz alta las "
            "tres cosas"],
           ["UAT-M04", "RF-W04", "Dado un ECG de infarto bien clasificado, cuando está de "
            "acuerdo, entonces lo autoriza y el estudio queda validado", "Estado «validado» con su "
            "nombre y hora"],
           ["UAT-M05", "RF-W04", "Dado un ECG que el modelo clasificó mal, cuando lo revisa, "
            "entonces corrige la clase", "Detecta el error y registra la clase correcta"],
           ["UAT-M06", "RF-W05", "Dado un paciente validado, cuando emite una receta con un "
            "medicamento del catálogo, entonces la firma con su contraseña de firma", "Receta en "
            "estado firmado"],
           ["UAT-M07", "Alta de paciente", "Dado un paciente sin cuenta, cuando lo da de alta, "
            "entonces obtiene el código de activación para entregárselo", "Código visible y "
            "entendido como de un solo uso"],
           ["UAT-M08", "Agenda", "Dada su agenda semanal, cuando cambia el horario del jueves, "
            "entonces ve las citas y el nuevo horario", "Cambio guardado"]],
          widths=[1.7, 2.1, 8.1, 4.0], size=8.5)
    caption(doc, "Tabla 22. Casos de aceptación del portal del médico.")
    h3(doc, "7.4.2 App del paciente")
    table(doc,
          ["ID", "Requisito", "Escenario (Dado / Cuando / Entonces)", "Acepta si"],
          [["UAT-P01", "RF-M01", "Dado el código que le entregó su médico, cuando instala la "
            "app, entonces activa su cuenta con contraseña y autenticador", "Lo logra en menos "
            "de 7 min"],
           ["UAT-P02", "RF-M03", "Dado un ECG impreso, cuando lo escanea con la cámara, "
            "entonces lo sube y ve el estudio como recibido", "Subida confirmada"],
           ["UAT-P03", "Compuerta de calidad", "Dada una foto movida o de otro documento, cuando "
            "la sube, entonces entiende el mensaje y repite la foto", "Repite sin ayuda"],
           ["UAT-P04", "RF-M03", "Dado un estudio validado por el médico, cuando abre su "
            "historial, entonces ve el resultado", "Encuentra el estudio"],
           ["UAT-P05", "RF-M05", "Dada una receta firmada, cuando la abre, entonces lee "
            "fármaco, dosis, frecuencia, vía y fechas", "Responde bien cinco preguntas sobre "
            "la receta"],
           ["UAT-P06", "Citas", "Dado un día con horarios libres, cuando pide una cita y "
            "después la cancela, entonces ambas acciones se reflejan", "Cita confirmada y luego "
            "cancelada"]],
          widths=[1.7, 2.1, 8.1, 4.0], size=8.5)
    caption(doc, "Tabla 23. Casos de aceptación de la app del paciente.")


def _registro(doc):
    h2(doc, "7.5 Registro de resultados y decisión")
    para(doc,
         "Cada sesión generará una hoja con el identificador del participante, sin nombre; el "
         "resultado de cada caso (aprobado, aprobado con ayuda o fallido); el tiempo; las "
         "observaciones y los defectos encontrados. Los defectos se registrarán como incidencias "
         "en GitHub con la etiqueta «uat» y su severidad.")
    table(doc,
          ["Decisión", "Condición", "Consecuencia"],
          [["Aceptado", "Cumple los siete criterios obligatorios", "Se congela la versión para "
            "la defensa"],
           ["Aceptado con observaciones", "Cumple los obligatorios salvo CA-03 o CA-05, sin "
            "defectos críticos", "Se corrigen los defectos mayores y se repiten los casos "
            "afectados con dos participantes"],
           ["Rechazado", "Hay defectos críticos o falla CA-01, CA-02, CA-06 o CA-07", "Se "
            "corrige y se repite la prueba completa"]],
          widths=[3.4, 6.5, 6.0], size=9)
    caption(doc, "Tabla 24. Reglas de decisión de la prueba de aceptación.", label="decision")
    para(doc,
         "La firma de conformidad la darán el asesor técnico y, si acepta, el médico en formación "
         "en cardiología, que es quien mejor representa al usuario clínico del sistema.")
