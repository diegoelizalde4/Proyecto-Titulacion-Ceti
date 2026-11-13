# -*- coding: utf-8 -*-
"""Seccion 25 — Interesados, responsabilidades y cronograma (v2.6, 29/09/2026).

Atiende los tres elementos peor calificados de la matriz diagnostica del 13/09/2026: RACI (1),
interesados (2) y costos y cronograma (2). Los roles son los documentados en la seccion 19.1.
Desde la v2.8 el esfuerzo, el presupuesto y el credito de Azure estan en la seccion 26
(seccion26.py, con las cifras de docs/proyecto-doc/costos/modelo.py).
"""
from docx.shared import RGBColor

from charter_lib import _shade, caption, h1, h2, note, para, table

INICIAL = "DE: Diego Alejandro Elizalde Ortiz · DB: Diego Baca Bravo · RC: Roman Armando Cruz Melendrez"

BARRA = "9DC3E6"      # semana con trabajo planeado
HITO = "1F4E79"       # semana con hito (celda oscura con rombo blanco)


def build(doc):
    h1(doc, "25. Interesados, Responsabilidades y Cronograma")
    para(doc,
         "La matriz diagnóstica del proyecto, levantada el 13 de septiembre de 2026, calificó con "
         "1 la matriz de responsabilidades y con 2 la gestión de interesados y la de costos y "
         "cronograma, porque ninguna existía como documento. Esta sección reúne los artefactos "
         "de la guía PMBOK para interesados, responsabilidades y cronograma (Project Management "
         "Institute, 2021); los costos y el presupuesto están en la sección 26. "
         "Los roles son los de la sección 19.1. Las fechas parten del 29 de septiembre y terminan en la "
         "presentación del proyecto, fijada para el **18 de noviembre de 2026**.")
    _registro(doc)
    _poder_interes(doc)
    _involucramiento(doc)
    _raci(doc)
    _suplentes(doc)
    _plan_vs_real(doc)
    _gantt(doc)
    _control(doc)


# --------------------------------------------------------------------------
INTERESADOS = [
    # id, nombre, relacion, expectativa, poder, interes
    ("I-01", "Asesores del proyecto: Aldo Maciel Ruiz Arévalo, Jorge Luis Baca Bravo, Dayri "
             "Alejandra Cruz Melendrez y Blanca Ruth Sandoval Alvarez (revisión metodológica)",
     "Guían el trabajo, aprueban los cambios mayores (sección 19.3.2) y avalan la memoria",
     "Un proyecto defendible, con método y evidencia, entregado a tiempo", "Alto", "Alto"),
    ("I-02", "Comité de titulación",
     "Evalúa la memoria y la presentación del 18 de noviembre",
     "Resultados verificables y límites declarados con honestidad", "Alto", "Bajo"),
    ("I-03", "CETI: coordinación de la carrera y docentes del semestre",
     "Fija la guía de titulación y las fechas; evalúa las actividades de seguimiento",
     "Cumplimiento de la guía y de los entregables parciales", "Alto", "Bajo"),
    ("I-04", "Personal médico usuario (encuestas A, n = 26, y C, n = 6) y evaluadores de la "
             "ventana de pruebas",
     "Usuario final del panel web; valida cada propuesta de la IA",
     "Una herramienta confiable y explicable que se aprenda en menos de 30 minutos",
     "Bajo", "Alto"),
    ("I-05", "Médico en formación en cardiología entrevistado (sección 21)",
     "Informante clínico; su criterio originó SC-07 a SC-13",
     "Más clases diagnósticas y uso como verificación después de su lectura", "Bajo", "Alto"),
    ("I-06", "Médica jubilada entrevistada (sección 22)",
     "Informante con trayectoria en hospitales públicos y privados",
     "Triaje en paralelo en urgencias y un costo que le convenga al médico", "Bajo", "Alto"),
    ("I-07", "Cardiólogo en ejercicio (SC-12)",
     "Contraste clínico que falta; su juicio puede cambiar el alcance diagnóstico",
     "Sin definir: todavía no conoce el proyecto", "Alto", "Bajo"),
    ("I-08", "Responsable de compra de un hospital privado (SC-13 y SC-20)",
     "Decide si una institución adopta y paga el sistema",
     "Sin definir: el modelo de venta por hospital no se ha contrastado", "Alto", "Bajo"),
    ("I-09", "Pacientes (encuesta B, n = 30) y usuarios de la aplicación",
     "Suben su estudio y reciben resultados validados, recetas y citas",
     "Privacidad y acceso sencillo a su información", "Bajo", "Alto"),
    ("I-10", "Secretaría de Salud (NOM-024-SSA3-2012)",
     "Regula el registro electrónico para la salud y la firma de recetas",
     "Cumplimiento de la norma o limitaciones declaradas", "Alto", "Bajo"),
    ("I-11", "COFEPRIS",
     "Regula el software que funciona como dispositivo médico",
     "Que el sistema no se ofrezca para uso clínico sin registro sanitario", "Alto", "Bajo"),
    ("I-12", "Microsoft (Azure for Students)",
     "Proveedor de la nube; el crédito de la suscripción sostiene el sistema en línea",
     "Uso educativo dentro de los términos de la oferta", "Alto", "Bajo"),
    ("I-13", "Autores del conjunto de datos (Khan y Hussain, 2021)",
     "Origen de las imágenes con que se entrenó el modelo",
     "Atribución correcta del conjunto de datos", "Bajo", "Bajo"),
]


def _registro(doc):
    h2(doc, "25.1 Registro de interesados")
    para(doc,
         "El registro reúne a las personas y organizaciones, fuera del equipo, que influyen en el "
         "proyecto o reciben su efecto. Antes aparecían dispersas en las secciones 11.1, 19.3.2 "
         "y 20 a 24. El poder se valoró por la capacidad de cambiar el alcance, la calificación "
         "o la continuidad del sistema en línea. El interés, por cuánto les afecta el resultado.")
    table(doc,
          ["ID", "Interesado", "Relación con el proyecto", "Expectativa principal", "Poder",
           "Interés"],
          [[i, n, r, e, p, s] for i, n, r, e, p, s in INTERESADOS],
          widths=[1.0, 3.8, 4.1, 3.9, 1.5, 1.6], size=8.5)
    caption(doc, "Tabla 54. Registro de interesados.")


def _poder_interes(doc):
    h2(doc, "25.2 Matriz de poder e interés")
    grupos = {}
    for i, n, _, _, p, s in INTERESADOS:
        grupos.setdefault((p, s), []).append(i)

    def celda(titulo, clave):
        return "**%s**: %s" % (titulo, ", ".join(grupos.get(clave, [])) or "ninguno")

    table(doc,
          ["", "Interés bajo", "Interés alto"],
          [["**Poder alto**", celda("Mantener satisfechos", ("Alto", "Bajo")),
            celda("Gestionar de cerca", ("Alto", "Alto"))],
           ["**Poder bajo**", celda("Monitorear", ("Bajo", "Bajo")),
            celda("Mantener informados", ("Bajo", "Alto"))]],
          widths=[2.3, 6.8, 6.8], size=9)
    caption(doc, "Tabla 55. Matriz de poder e interés.")
    para(doc,
         "Sólo los asesores quedaron en el cuadrante de gestión cercana. El cuadrante más "
         "expuesto es el de poder alto e interés bajo, con siete interesados. Dos de ellos, el "
         "cardiólogo en ejercicio y el responsable de compra de un hospital, nunca han sido "
         "contactados, y su opinión podría cambiar el alcance diagnóstico (SC-07) y el modelo "
         "de negocio (SC-20). El equipo no hará más entrevistas: al cardiólogo se le invitará a "
         "la validación con el aplicativo, y la consulta al responsable de compra queda como "
         "trabajo posterior a la presentación.")


def _involucramiento(doc):
    h2(doc, "25.3 Plan de involucramiento")
    table(doc,
          ["ID", "Acción", "Responsable", "Frecuencia o fecha"],
          [["I-01", "Reunión con minuta de acuerdos; decisión de las solicitudes de cambio; firma "
                    "de la hoja de aprobación de este documento", "DE", "Quincenal; primera "
                                                                        "sesión antes del 9 de "
                                                                        "octubre"],
           ["I-02", "Entrega de la memoria con las cifras corregidas y los límites declarados; "
                    "demostración con el sistema en línea", "DE", "Entrega de la memoria y 18 de "
                                                                  "noviembre"],
           ["I-03", "Cumplir la guía de titulación y entregar las actividades de seguimiento, "
                    "como la matriz diagnóstica", "DE", "En cada corte parcial"],
           ["I-04", "Convocatoria de 3 a 5 médicos a la validación con el aplicativo, con "
                    "consentimiento escrito y aviso de uso académico", "RC",
            "Del 19 al 30 de octubre"],
           ["I-05", "Invitación a la validación con el aplicativo para que revise la versión "
                    "actual",
            "RC", "Del 19 al 30 de octubre"],
           ["I-06", "Demostración de la versión final y registro de sus observaciones", "DE",
            "Una vez, antes del 6 de noviembre"],
           ["I-07", "Invitación a la validación con el aplicativo, con demostración del "
                    "sistema", "RC", "Del 19 al 30 de octubre"],
           ["I-08", "Sin entrevista antes de la presentación; SC-13 y SC-20 quedan como trabajo "
                    "posterior", "DE", "Después del 18 de noviembre"],
           ["I-09", "Voluntarios que prueben la aplicación durante la ventana; aviso de "
                    "privacidad", "RC", "Del 19 al 30 de octubre"],
           ["I-10", "Revisar la vigencia de la NOM-024-SSA3-2012 y mantener declarada la firma "
                    "simple como limitación", "DB", "Una vez, antes de entregar la memoria"],
           ["I-11", "Declarar en la interfaz y en la memoria que el sistema es de uso académico "
                    "(SC-11)", "DB", "Una vez, antes de la ventana de pruebas"],
           ["I-12", "Consultar el saldo del crédito y el gasto de la suscripción", "DB",
            "Semanal"],
           ["I-13", "Citar el conjunto de datos en la memoria y en el repositorio", "DE",
            "Una vez"]],
          widths=[1.1, 8.7, 2.3, 3.8], size=8.5)
    caption(doc, "Tabla 56. Plan de involucramiento de los interesados.")
    para(doc, INICIAL + ".", align_justify=False)


# --------------------------------------------------------------------------
# Columnas: DE, DB, RC, Asesores, Comite, Medicos y pacientes evaluadores
RACI = [
    ("**Software (sección 16.1)**", None),
    ("Aplicación móvil del paciente", ["A", "C", "R", "I", "", "C"]),
    ("Plataforma web del médico", ["A", "C", "R", "I", "", "C"]),
    ("Backend y API REST", ["A", "R", "C", "I", "", ""]),
    ("Microservicio de IA y modelo entrenado", ["R/A", "C", "I", "C", "", ""]),
    ("Cuadernos de análisis del modelo", ["R/A", "", "", "C", "I", ""]),
    ("**Infraestructura y datos (sección 16.2)**", None),
    ("Esquema de la base de datos", ["C", "R/A", "C", "", "", ""]),
    ("Entorno local reproducible", ["C", "R/A", "C", "", "", ""]),
    ("Entorno de producción en Azure", ["A", "R", "C", "I", "", ""]),
    ("Integración continua", ["C", "R/A", "C", "", "", ""]),
    ("**Documentación (sección 16.3)**", None),
    ("Project Charter", ["R", "C", "C", "A", "I", ""]),
    ("Memoria recepcional", ["R", "R", "R", "A", "I", ""]),
    ("Arquitectura del sistema y ADR", ["A", "R", "C", "C", "", ""]),
    ("Manual de usuario", ["A", "C", "R", "", "", "C"]),
    ("Documentación de la API", ["C", "R/A", "C", "", "", ""]),
    ("Protocolo y evidencia de pruebas", ["A", "R", "R", "I", "", "C"]),
    ("Instrumentos y resultados de la investigación de campo", ["R", "C", "C", "A", "", "C"]),
    ("**Gestión del proyecto**", None),
    ("Solicitudes de cambio mayores y críticas", ["R", "C", "C", "A", "I", ""]),
    ("Matriz de riesgos y su revisión", ["R/A", "C", "C", "I", "", ""]),
    ("Cronograma, presupuesto y bitácora de horas", ["R", "C", "C", "A", "", ""]),
    ("Validación con el aplicativo", ["A", "C", "R", "C", "", "C"]),
    ("Presentación del 18 de noviembre", ["R", "R", "R", "C", "A", ""]),
]


def _raci(doc):
    h2(doc, "25.4 Matriz RACI")
    para(doc,
         "La matriz asigna a cada entregable de la sección 16, y a las actividades de gestión, "
         "quién lo ejecuta (R), quién responde por él y lo aprueba (A), a quién se consulta "
         "antes de decidir (C) y a quién se informa del resultado (I). Cada fila tiene un solo "
         "aprobador. Los incrementos de software los acepta el Product Owner, conforme a la "
         "definición de terminado de la sección 14.2. Los artefactos internos del backend los "
         "aprueba su responsable, porque sus cambios son de tipo menor según la sección 19.3.2. "
         "Los documentos académicos los aprueban los asesores, y la presentación, el comité de "
         "titulación.")
    filas = []
    for nombre, letras in RACI:
        if letras is None:
            filas.append([nombre, "", "", "", "", "", ""])
            continue
        assert sum("A" in x for x in letras) == 1, nombre   # un solo aprobador por fila
        filas.append([nombre] + [("**%s**" % x if "A" in x else x) for x in letras])
    t = table(doc,
              ["Entregable o actividad", "DE", "DB", "RC", "Asesores", "Comité",
               "Evaluadores"],
              filas, widths=[5.9, 1.3, 1.3, 1.3, 1.8, 1.6, 2.7], size=8.5)
    for fila, (nombre, letras) in zip(t.rows[1:], RACI):
        if letras is None:
            for c in fila.cells:
                _shade(c, "F2F5F8")
        else:
            for c in fila.cells[1:]:
                c.paragraphs[0].alignment = 1
    for c in t.rows[0].cells[1:]:
        c.paragraphs[0].alignment = 1
    caption(doc, "Tabla 57. Matriz RACI de CardioDetect.")
    n_a = sum(1 for _, l in RACI if l and "A" in l[0])
    n_r = sum(1 for _, l in RACI if l and "R" in l[0])
    para(doc,
         INICIAL + ". «Evaluadores» son los médicos y pacientes que participan en la "
         "validación con el aplicativo.", align_justify=False)
    para(doc,
         "La matriz confirma lo que señaló el diagnóstico: el Project Manager aprueba %d de las "
         "%d filas y ejecuta %d. La concentración viene de su doble papel de Product Owner y "
         "responsable del módulo de IA. En el microservicio de IA y en sus cuadernos es "
         "ejecutor y aprobador a la vez; para que nadie apruebe su propio trabajo sin revisión, "
         "la consulta a Diego Baca y a los asesores es obligatoria antes de aceptar un modelo "
         "nuevo. La tabla siguiente reparte las actividades críticas y les asigna suplente."
         % (n_a, sum(1 for _, l in RACI if l), n_r))


def _suplentes(doc):
    h2(doc, "25.5 Responsables y suplentes de las actividades críticas")
    table(doc,
          ["Actividad crítica hasta la presentación", "Responsable", "Suplente",
           "Fecha límite"],
          [["Decisión de las 20 solicitudes de cambio con los asesores", "DE", "DB",
            "9 de octubre"],
           ["Hoja de aprobación de este documento, firmada", "DE", "RC", "9 de octubre"],
           ["Decisión del reentrenamiento y corrección de las cifras del modelo en los demás "
            "documentos", "DE", "DB", "16 de octubre"],
           ["Protocolo de la validación y formato de consentimiento", "RC", "DE",
            "16 de octubre"],
           ["Cuentas de evaluadores y prueba de humo en Azure", "DB", "DE", "16 de octubre"],
           ["Validación con el aplicativo (ventana de pruebas)", "RC", "DB", "30 de octubre"],
           ["Corrección de defectos y despliegue final", "DB", "DE", "6 de noviembre"],
           ["Vigilancia del crédito de Azure", "DB", "DE", "Semanal"],
           ["Memoria recepcional con los resultados de la ventana", "DE", "RC",
            "13 de noviembre"],
           ["Sistema en línea y cuentas de demostración el día de la presentación", "DB", "RC",
            "18 de noviembre"],
           ["Presentación y demostración", "DE", "DB", "18 de noviembre"]],
          widths=[8.4, 2.6, 2.0, 2.9], size=8.5)
    caption(doc, "Tabla 58. Responsables y suplentes de las actividades críticas.")
    para(doc,
         "Con esta asignación Diego Baca se encarga de la operación del sistema y de dejarlo "
         "listo para la validación, y Roman Cruz conduce la validación con el aplicativo, que "
         "antes no tenía responsable. No quedan entrevistas por hacer: el trabajo de campo que "
         "resta es esa validación. El suplente conoce el estado de la actividad y la toma si el responsable "
         "no puede cumplir la fecha. La redacción de la memoria se reparte por componente: cada "
         "integrante escribe los resultados de su parte.")


# --------------------------------------------------------------------------
def _plan_vs_real(doc):
    h2(doc, "25.6 Cronograma planeado y real")
    para(doc,
         "El plan original dividió el año en nueve fases mensuales, de marzo a diciembre. La "
         "ejecución real se reconstruyó con las fechas de los instrumentos, de los documentos y "
         "de los cambios registrados en el repositorio.")
    table(doc,
          ["Fase", "Planeado", "Real", "Desviación"],
          [["F0 Investigación y planeación", "Marzo", "Enero a marzo; Charter 1.0 el 5 de marzo",
            "Empezó dos meses antes"],
           ["F1 Pipeline de IA", "Abril", "Junio: pipeline por capas y arnés de calibración "
                                          "(6 y 16 de junio)", "Dos meses de atraso"],
           ["F2 Backend y base de datos", "Mayo", "Backend en Node el 3 de julio; PostgreSQL el "
                                                  "6 de septiembre", "De dos a cuatro meses de "
                                                                     "atraso"],
           ["F3 Modelo y características", "Junio", "Del 16 al 24 de junio", "A tiempo"],
           ["F4 Plataforma web y validación", "Julio y agosto", "Primera versión el 3 de julio; "
                                                                "completa del 12 al 18 de "
                                                                "septiembre", "Un mes de "
                                                                              "atraso"],
           ["F5 Aplicación móvil", "Agosto y septiembre", "Prototipo el 3 de julio; APK 1.0 el "
                                                          "12 de septiembre", "A tiempo"],
           ["F6 Integración y recetas", "Septiembre y octubre", "12 y 13 de septiembre",
            "Terminó antes"],
           ["F7 Despliegue y seguridad", "Octubre y noviembre", "Azure el 12 de septiembre; "
                                                                "análisis de seguridad el 24",
            "Un mes de adelanto"],
           ["F8 Pruebas, documentación y titulación", "Noviembre y diciembre",
            "Documentos del 17 al 24 de septiembre; pruebas con usuarios pendientes",
            "Se recorta: la presentación es el 18 de noviembre"]],
          widths=[4.0, 2.9, 5.6, 3.4], size=8.5)
    caption(doc, "Tabla 59. Cronograma planeado frente al real.")
    para(doc,
         "El proyecto no siguió el orden previsto. La IA y el despliegue se adelantaron, y el "
         "backend se retrasó por el cambio de Laravel a Node (ADR-006) y por la pausa de julio "
         "y agosto, meses que el equipo dedicó a la documentación. Casi todo el código se "
         "escribió en septiembre. La fase F8 perdió un mes: el plan la situaba entre noviembre "
         "y diciembre, y la presentación quedó fijada para el 18 de noviembre.")


GANTT_SEMANAS = ["28/9", "5/10", "12/10", "19/10", "26/10", "2/11", "9/11", "16/11"]
GANTT = [
    # actividad, responsable, semanas con trabajo, semana del hito (o None)
    ("Charter 2.7 y hoja de aprobación firmada", "DE", [0, 1], 1),
    ("Sesión con asesores: decisión de las solicitudes de cambio", "DE", [1], 1),
    ("Cifras del modelo corregidas en los documentos y decisión del reentrenamiento", "DE",
     [0, 1, 2], None),
    ("Protocolo de la validación y consentimiento", "RC", [1, 2], None),
    ("Cuentas de evaluadores y prueba de humo en Azure", "DB", [1, 2], None),
    ("Validación con el aplicativo: tareas reales, fotografías reales (R-05) y tiempo de "
     "lectura (SC-19)", "RC", [3, 4], 4),
    ("Corrección de defectos y despliegue final", "DB", [4, 5], 5),
    ("Manual de usuario actualizado", "RC", [4, 5], None),
    ("Memoria recepcional con resultados", "Todos", [4, 5, 6], 6),
    ("Presentación: diapositivas, demostración y ensayo", "Todos", [6, 7], 7),
    ("Vigilancia del crédito de Azure", "DB", list(range(8)), None),
    ("Bitácora de horas y revisión de riesgos", "DE", list(range(8)), None),
]


def _gantt(doc):
    h2(doc, "25.7 Cronograma hasta la presentación del 18 de noviembre")
    para(doc,
         "El cronograma cubre las ocho semanas que faltan. Cada columna es una semana y se "
         "identifica por su lunes. Las celdas claras marcan trabajo planeado y el rombo marca "
         "un hito.")
    filas = []
    for act, resp, semanas, hito in GANTT:
        filas.append([act, resp] + ["◆" if s == hito else "" for s in range(8)])
    t = table(doc, ["Actividad", "Resp."] + GANTT_SEMANAS, filas,
              widths=[5.0, 1.3] + [1.2] * 8, size=7.5)
    for fila, (_, _, semanas, hito) in zip(t.rows[1:], GANTT):
        for s in range(8):
            c = fila.cells[2 + s]
            c.paragraphs[0].alignment = 1
            if s == hito:
                _shade(c, HITO)
                for r in c.paragraphs[0].runs:
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            elif s in semanas:
                _shade(c, BARRA)
    for c in t.rows[0].cells[2:]:
        c.paragraphs[0].alignment = 1
    caption(doc, "Tabla 60. Cronograma del 28 de septiembre al 18 de noviembre de 2026.")
    para(doc,
         "Los hitos son cinco: el 9 de octubre, las decisiones con los asesores; el 30 de "
         "octubre, el cierre de la validación con el aplicativo; el 6 de noviembre, el despliegue final, "
         "después del cual sólo se corrigen defectos; el 13 de noviembre, la memoria entregada "
         "a los asesores; y el 18 de noviembre, la presentación. La ruta crítica va del "
         "protocolo a la validación, de ahí a la memoria y a la presentación, y no tiene "
         "holgura: una semana de retraso en la validación empuja la memoria a la semana de "
         "la presentación. El 16 de noviembre es día de descanso obligatorio por ser el tercer "
         "lunes del mes, así que el ensayo general queda el 17.")


# --------------------------------------------------------------------------
def _control(doc):
    h2(doc, "25.8 Control del avance")
    para(doc,
         "Cada integrante anota sus horas en una bitácora del repositorio con cinco datos: "
         "fecha, integrante, actividad del cronograma, horas y evidencia. En la reunión "
         "quincenal con los asesores se comparan tres indicadores: actividades terminadas "
         "frente a planeadas, horas reales frente a estimadas y saldo del crédito de Azure. "
         "Un retraso de más de una semana en la ruta crítica se escala según la matriz de la "
         "sección 19.2.3, y cualquier cambio de fecha de un hito se trata como solicitud de "
         "cambio crítica, que requiere a los asesores y al comité (sección 19.3.2).")
    note(doc,
         "Esta sección y la 26 atienden los elementos 7, 11, 13 y 14 de la matriz diagnóstica. "
         "Quedan "
         "pendientes la aprobación de la matriz RACI por los tres integrantes y los asesores, "
         "la invitación del cardiólogo en ejercicio (I-07) a la validación y la comparación entre horas estimadas "
         "y reales, que sólo será posible cuando la bitácora acumule datos.")
