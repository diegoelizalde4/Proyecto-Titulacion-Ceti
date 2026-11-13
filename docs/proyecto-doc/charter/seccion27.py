# -*- coding: utf-8 -*-
"""Seccion 27 — Hitos, criterios de exito y aprobacion del proyecto (v2.9, 20/10/2026).

Recoge los componentes de un acta de constitucion que el Charter no tenia y que si aparecen en
otro Project Charter de Ingenieria en Desarrollo de Software del CETI (plantel Colomos, septiembre
de 2026): autorizacion, hitos con evidencia, EDT, criterios de exito, contingencia, cierre y hoja
de aprobacion. Las iniciales de los responsables son las de la seccion 25.
"""
from docx.enum.table import WD_ROW_HEIGHT_RULE
from docx.shared import Cm

from charter_lib import caption, h1, h2, page_break, para, table
from seccion25 import INICIAL


def build(doc):
    h1(doc, "27. Hitos, Criterios de Éxito y Aprobación del Proyecto")
    para(doc,
         "En octubre de 2026 el equipo comparó este documento con otro Project Charter de la "
         "carrera de Ingeniería en Desarrollo de Software del CETI, elaborado en septiembre de "
         "2026 en el plantel Colomos. Aquel organiza la planeación en hitos con evidencia de "
         "cumplimiento, desglose del trabajo, criterios de éxito, plan de contingencia y "
         "sostenibilidad al cierre, y este documento no tenía esos apartados. Esta sección los "
         "incorpora junto con la autorización del proyecto y la hoja de aprobación, que la "
         "matriz diagnóstica señalaba como faltantes.")
    _autorizacion(doc)
    _hitos(doc)
    _edt(doc)
    _criterios(doc)
    _contingencia(doc)
    _cierre(doc)
    _aprobacion(doc)


# --------------------------------------------------------------------------
def _autorizacion(doc):
    h2(doc, "27.1 Autorización y patrocinio")
    para(doc,
         "El proyecto no tiene patrocinador externo. Lo financia el equipo, y el desembolso y "
         "el costo de oportunidad están en la sección 26. La autorización académica corresponde "
         "a los asesores del proyecto, que aprueban los documentos, y al comité de titulación, "
         "que aprueba la presentación (matriz RACI, sección 25.4). El Project Manager, Diego "
         "Alejandro Elizalde Ortiz, prioriza el backlog, decide los cambios que la sección "
         "19.3.2 le asigna y representa al equipo ante los asesores.")


# --------------------------------------------------------------------------
HITOS = [
    ("Charter 1.0 como anteproyecto", "5 de marzo",
     "Documento 1.0 entregado", "Alcanzado"),
    ("Sistema desplegado en Azure", "Octubre y noviembre (fase F7)",
     "Prueba de humo de los tres servicios en Azure",
     "Alcanzado el 12 de septiembre"),
    ("Versión vigente del lector y del modelo en producción", "—",
     "IA v4 con el modelo 1.2.0 desplegada", "Alcanzado el 24 de septiembre"),
    ("Evaluación del modelo sin fuga", "—", "Validación cruzada con 490 ECG distintos "
                                           "(sección 17.3)", "Alcanzado el 27 de septiembre"),
    ("Integración continua en verde", "—", "Los ocho trabajos en verde en GitHub Actions",
     "Alcanzado el 5 de octubre"),
    ("Decisión de las solicitudes de cambio", "9 de octubre",
     "Minuta con la decisión de cada solicitud", "No alcanzado: sesión sin decisiones"),
    ("Charter firmado", "9 de octubre", "Hoja de la sección 27.7 firmada",
     "Pendiente: la hoja existe desde la v2.9, sin firmas"),
    ("Cierre de la validación con el aplicativo", "30 de octubre",
     "Registro de sesiones, mediciones de I-1 a I-4 y fotografías reales (R-05)",
     "En curso, sin mediciones"),
    ("Despliegue final", "6 de noviembre", "Versión etiquetada y prueba de humo; después "
                                           "sólo se corrigen defectos", "Pendiente"),
    ("Memoria entregada a los asesores", "13 de noviembre",
     "Reporte de titulación con los resultados de la validación", "Pendiente"),
    ("Presentación del proyecto", "18 de noviembre", "Demostración ante el comité",
     "Pendiente"),
]


def _hitos(doc):
    h2(doc, "27.2 Hitos y evidencia de cumplimiento")
    para(doc,
         "Un hito se da por alcanzado cuando existe su evidencia, no cuando llega la fecha. Las "
         "fechas planeadas salen del plan original (sección 25.6) y del cronograma hasta la "
         "presentación (sección 25.7); todas son de 2026.")
    table(doc, ["Hito", "Fecha planeada", "Evidencia de cumplimiento", "Estado al 20 de octubre"],
          [list(h) for h in HITOS], widths=[4.0, 2.8, 5.3, 3.8], size=8.5)
    caption(doc, "Tabla 112. Hitos del proyecto y su evidencia.")
    para(doc,
         "Dos hitos de octubre no se cumplieron: la sesión con los asesores se hizo pero no "
         "decidió las solicitudes, y la hoja de aprobación sigue sin firmas. Ninguno de los dos "
         "está en la ruta crítica de la sección 25.7, que va de la validación a la memoria y a "
         "la presentación, pero ambos condicionan que el alcance que se presente esté aprobado.")


# --------------------------------------------------------------------------
EDT = [
    ("1. Gestión del proyecto", "Charter, cronograma, presupuesto, riesgos, control de cambios "
                                "y minutas", "Project Charter", "Todos", "DE"),
    ("2. Investigación de campo", "Encuestas A, B y C, dos entrevistas y validación con el "
                                  "aplicativo", "Instrumentos y resultados (sección 16.3)",
     "Recabar evidencia de aceptación", "DE; la validación, RC"),
    ("3. Módulo de IA", "Lector de fotografías, mediciones, clasificador y evaluación sin fuga",
     "Microservicio de IA, modelo y cuadernos (sección 16.1)",
     "Pipeline de IA, sensibilidad clínica y honestidad del modelo", "DE"),
    ("4. Backend y datos", "API REST, esquema, bitácora de auditoría y alertas",
     "Backend, esquema y documentación de la API", "Backend centralizado", "DB"),
    ("5. Plataforma web", "Panel y cola por riesgo, validación, recetas, expediente y citas",
     "Aplicación web (sección 16.1)", "Plataforma web y flujo de validación", "RC"),
    ("6. Aplicación móvil", "Captura del ECG, estudios, recetas, citas y mensajes",
     "APK de Android (sección 16.1)", "Aplicación móvil", "RC"),
    ("7. Infraestructura", "Container Apps, PostgreSQL, Blob Storage, integración continua y "
                           "scripts de despliegue", "Entornos de producción y local (sección "
                                                    "16.2)", "Infraestructura y cifrado", "DB"),
    ("8. Pruebas", "Pruebas automatizadas, casos de prueba y manual de usuario",
     "Protocolo y evidencia de pruebas", "Todos los de software", "DB y RC"),
    ("9. Titulación", "Reporte de titulación, documentos técnicos y presentación",
     "Memoria recepcional y presentación", "Todos", "Todos"),
]


def _edt(doc):
    h2(doc, "27.3 Estructura de desglose del trabajo")
    para(doc,
         "La estructura divide el proyecto en nueve paquetes. Cada uno indica el trabajo que "
         "contiene, el entregable de la sección 16 que produce, el objetivo específico de la "
         "sección 12.2 al que responde y quién lo ejecuta según la matriz RACI. Las fechas no "
         "están aquí: están en el cronograma de la sección 25.7.")
    table(doc, ["Paquete", "Trabajo", "Entregable", "Objetivo específico", "Ejecuta"],
          [list(e) for e in EDT], widths=[2.8, 4.4, 3.5, 3.5, 1.7], size=8.5)
    caption(doc, "Tabla 113. Estructura de desglose del trabajo.")
    para(doc, INICIAL + ".", align_justify=False)


# --------------------------------------------------------------------------
CRITERIOS = [
    ("Técnico", "Sistema completo en operación", "Los módulos de la sección 10 funcionan en "
                                                   "Azure", "Prueba de humo y sección 17.2",
     "Cumplido"),
    ("Técnico", "Pruebas automatizadas", "Suite en verde en integración continua",
     "512 pruebas (5 de octubre)", "Cumplido"),
    ("Técnico", "Tiempo de respuesta de la IA", "Menos de 5 s por fotografía (RNF-05)",
     "3.1 s de media", "Cumplido; falta medirlo en Azure"),
    ("Técnico", "Exactitud del modelo", "0.85 o más con ECG distintos (H1)", "0.903 ± 0.019",
     "Cumplido"),
    ("Técnico", "Sensibilidad para infarto", "0.95 o más (H1)", "0.60", "No cumplido"),
    ("Técnico", "Validación humana obligatoria", "Ninguna predicción entra al expediente sin "
                                                 "la decisión del médico",
     "Pruebas del flujo de validación", "Cumplido"),
    ("Impacto", "Indicadores de la sección 7.2", "I-1 a I-5 medidos y reportados, mejoren o "
                                                 "no", "Validación con el aplicativo y gasto "
                                                       "de Azure", "En curso"),
    ("Gestión", "Gasto dentro del crédito", "No pasar de 100 USD antes de la presentación",
     "26.60 USD al 4 de octubre (sección 26)", "En cumplimiento"),
    ("Gestión", "Alcance aprobado", "Charter firmado y solicitudes mayores resueltas",
     "Secciones 19.3.4 y 27.7", "Pendiente"),
    ("Gestión", "Entregables académicos", "Memoria y documentos entregados a los asesores el 13 "
                                          "de noviembre", "Sección 16.3", "Pendiente"),
]


def _criterios(doc):
    h2(doc, "27.4 Criterios de éxito")
    para(doc,
         "Los criterios separan tres dimensiones. Los técnicos dicen si el sistema hace lo que "
         "promete, los de impacto si cambia algo en la práctica y los de gestión si el proyecto "
         "se cerró con el alcance aprobado y dentro del presupuesto. Un criterio no cumplido se "
         "reporta como tal y no se redefine para que pase.")
    table(doc, ["Dimensión", "Criterio", "Umbral", "Evidencia", "Estado al 20 de octubre"],
          [list(c) for c in CRITERIOS], widths=[2.0, 3.4, 4.3, 3.6, 2.6], size=8.5)
    caption(doc, "Tabla 114. Criterios de éxito del proyecto.")
    para(doc,
         "Al 20 de octubre se cumplen cinco de los seis criterios técnicos. El que falta, la "
         "sensibilidad para infarto, es el punto débil declarado del proyecto y depende de "
         "conseguir más infartos distintos (sección 14.4). Los de impacto y de gestión se "
         "resuelven entre la validación con el aplicativo y la presentación.")


# --------------------------------------------------------------------------
CONTINGENCIAS = [
    ("El crédito de Azure no alcanza hasta la presentación",
     "La proyección semanal del saldo cae antes del 18 de noviembre",
     "Escalar a cero el backend y la IA fuera de las sesiones; si no basta, demostración en "
     "el entorno local", "DB"),
    ("Falla del sistema en Azure el día de la presentación",
     "La prueba de humo del 17 de noviembre falla",
     "Demostración en el entorno local con contenedores y video del flujo completo grabado "
     "antes", "DB"),
    ("Ningún cardiólogo en ejercicio participa en la validación",
     "Cierre de la validación el 30 de octubre",
     "Se reporta con los médicos que participaron y SC-12 queda como limitación declarada",
     "RC"),
    ("Mediciones insuficientes o no comparables",
     "Los casos no alcanzan para comparar las dos condiciones de I-1",
     "El indicador se reporta como no evaluable, sin completarlo con supuestos", "RC"),
    ("El reentrenamiento no mejora la sensibilidad o no termina a tiempo",
     "Despliegue final del 6 de noviembre",
     "Se presenta el modelo 1.2.0 con las cifras sin fuga y su limitación", "DE"),
    ("Un integrante deja de estar disponible",
     "Más de una semana sin avance en una actividad de la ruta crítica",
     "El suplente de la sección 25.5 toma la actividad", "DE"),
]


def _contingencia(doc):
    h2(doc, "27.5 Plan de contingencia")
    para(doc,
         "La matriz de riesgos de la sección 18.3 dice cómo prevenir cada riesgo. El plan de "
         "contingencia dice qué hacer si uno ocurre en las semanas que faltan para la "
         "presentación.")
    table(doc, ["Situación", "Disparador", "Respuesta", "Resp."],
          [list(c) for c in CONTINGENCIAS], widths=[4.2, 4.2, 6.2, 1.3], size=8.5)
    caption(doc, "Tabla 115. Plan de contingencia hasta la presentación.")


# --------------------------------------------------------------------------
def _cierre(doc):
    h2(doc, "27.6 Sostenibilidad y cierre")
    para(doc,
         "Después del 18 de noviembre el sistema sigue en línea mientras dure el crédito de "
         "Azure for Students, que se agota entre el 25 y el 29 de noviembre (sección 26.4). "
         "Mantenerlo con pago por uso costaría unos 41 USD al mes con el consumo de septiembre, "
         "y la decisión es de los asesores (R-03). Si se apaga, el código, los Dockerfile y los "
         "scripts de la carpeta infra/azure permiten desplegarlo de nuevo en otra suscripción.")
    para(doc,
         "La entrega final comprende el repositorio con su historial, los contratos de la API y "
         "del servicio de IA, el entorno local reproducible, el modelo con sus cuadernos de "
         "evaluación, los manuales y los documentos del proyecto. Los secretos y la clave de "
         "firma de la aplicación no están en el repositorio y quedan bajo resguardo del "
         "Project Manager. Las fotografías de ECG se borran solas a los 90 días por una regla "
         "de ciclo de vida del almacenamiento; el destino de las cuentas y los datos de los "
         "evaluadores se decide con los asesores al cierre.")
    para(doc,
         "Quedan como trabajo posterior la ampliación del alcance diagnóstico (SC-07), la ruta "
         "de certificación sanitaria (SC-11), el contraste del modelo de venta con un hospital "
         "(SC-13 y SC-20), la firma electrónica avanzada y el reentrenamiento con más infartos "
         "distintos.")


# --------------------------------------------------------------------------
FIRMANTES = [
    ("Diego Alejandro Elizalde Ortiz", "Project Manager y módulo de IA"),
    ("Diego Baca Bravo", "Backend y seguridad"),
    ("Roman Armando Cruz Melendrez", "Plataforma web y aplicación móvil"),
    ("Aldo Maciel Ruiz Arévalo", "Asesoría del proyecto"),
    ("Jorge Luis Baca Bravo", "Asesoría del proyecto"),
    ("Dayri Alejandra Cruz Melendrez", "Asesoría del proyecto"),
    ("Blanca Ruth Sandoval Alvarez", "Asesoría del proyecto (revisión metodológica)"),
]


def _aprobacion(doc):
    page_break(doc)
    h2(doc, "27.7 Hoja de aprobación")
    para(doc,
         "Con su firma, los integrantes del equipo y los asesores aprueban el alcance, los "
         "objetivos, el presupuesto y los criterios de éxito de la versión 2.11 de este "
         "documento.")
    t = table(doc, ["Nombre", "Papel en el proyecto", "Firma", "Fecha"],
              [[n, p, "", ""] for n, p in FIRMANTES], widths=[5.0, 4.6, 4.0, 2.3], size=9)
    for fila in t.rows[1:]:
        fila.height = Cm(1.4)
        fila.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    caption(doc, "Tabla 116. Hoja de aprobación del Project Charter.")
