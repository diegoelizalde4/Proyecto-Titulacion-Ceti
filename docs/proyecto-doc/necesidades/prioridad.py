# -*- coding: utf-8 -*-
"""Priorizacion, dependencias y cierre del documento de Necesidades."""
from doclib import caption, code, h1, h2, note, para, table


def build(doc):
    _bloqueantes(doc)
    _dependencias(doc)
    _cierre(doc)


# --------------------------------------------------------------------------
def _bloqueantes(doc):
    h1(doc, "12. Necesidades bloqueantes")
    para(doc,
         "Veinticuatro de las necesidades registradas impiden cerrar el trabajo: unas porque sin "
         "ellas no puede desplegarse el sistema ni ejecutarse la ventana de evaluación, y otras "
         "porque sin ellas el trabajo no se sostiene como investigación. Se reúnen aquí, "
         "ordenadas por el momento en que hay que resolverlas.")
    table(doc,
          ["Momento", "Necesidades bloqueantes"],
          [["**Primero de todo: cerrar el diseño de la investigación**",
            "**N-M04** pregunta de investigación · **N-M05** hipótesis o supuestos · "
            "**N-M06** operacionalización de variables · **N-M07** matriz de congruencia. "
            "Condicionan cómo se interpreta todo lo demás, incluida la evidencia ya recogida."],
           ["Antes de tocar la nube",
            "**N-F01** interfaz de recetas y firma · **N-M27** protocolo de pruebas · "
            "**N-M28** criterios de éxito · **N-M22** formato de consentimiento · "
            "**N-M25** advertencia a los participantes"],
           ["Para desplegar",
            "**N-I01** pasos de despliegue · **N-I02** recursos en la nube · "
            "**N-I03** almacenamiento de imágenes · **N-I04** secretos cargados · "
            "**N-E01** presupuesto de operación"],
           ["Para que la aplicación móvil llegue al evaluador",
            "**N-F09** cuenta y perfil de compilación · **N-F10** dirección del backend real · "
            "**N-F11** sesión persistente · **N-E02** cuenta para el paquete instalable"],
           ["Para que la evaluación produzca evidencia válida",
            "**N-D01** fotografías reales de teléfono · **N-D04** ECG reales seudonimizados · "
            "**N-M29** evaluadores reclutados con criterio · **N-A03** evidencia capturada"],
           ["Para cerrar la titulación",
            "**N-M33** capítulo de metodología terminado · **N-A01** documento recepcional"]],
          widths=[4.6, 11.3], size=9)
    caption(doc, "Tabla 18. Necesidades bloqueantes agrupadas por momento.")

    h2(doc, "12.1 La cadena crítica")
    para(doc,
         "Dos cadenas corren en paralelo y se encuentran en la ventana de pruebas. La técnica "
         "empieza en los pasos de despliegue: sin ellos no hay backend en la nube, sin backend en "
         "la nube la aplicación móvil no puede apuntar a ninguna dirección real ni generarse su "
         "paquete, y sin aplicación distribuida no hay evaluación completa. La metodológica "
         "empieza en la pregunta de investigación: sin ella no hay variables que operacionalizar, "
         "sin variables no hay criterios de éxito y sin criterios la evaluación produce "
         "impresiones en lugar de resultados.")
    code(doc,
         "  CADENA METODOLOGICA               CADENA TECNICA\n"
         "\n"
         "  N-M04 pregunta de                 N-I01 pasos de despliegue\n"
         "        investigacion                     |\n"
         "        |                                 +--> N-I02 recursos en Azure  --+\n"
         "        v                                 |                              |\n"
         "  N-M05 hipotesis / supuestos             +--> N-I03 almacenamiento      +-> backend\n"
         "        |                                 |                              |  desplegado\n"
         "        v                                 +--> N-I04 secretos cargados --+\n"
         "  N-M06 variables                                                         |\n"
         "        operacionalizadas                                                 v\n"
         "        |                                            N-F10 URL real en el movil\n"
         "        v                                                        |\n"
         "  N-M07 matriz de congruencia                                    v\n"
         "        |                                            N-F09 paquete instalable\n"
         "        v                                                        |\n"
         "  N-M28 criterios de exito                                       |\n"
         "        |                                                        |\n"
         "        +-------------------------+------------------------------+\n"
         "                                  v\n"
         "         N-M27 protocolo + N-M29 evaluadores + N-D04 ECG reales\n"
         "                                  |\n"
         "                                  v\n"
         "                    ventana de pruebas --> N-A03 evidencia\n")
    caption(doc, "Figura 1. Las dos cadenas de dependencias entre necesidades bloqueantes.")
    para(doc,
         "**N-F01**, la interfaz de recetas y firma, no aparece en ninguna de las dos porque no "
         "depende de nada: puede construirse desde hoy. Pero condiciona el alcance de la prueba, "
         "ya que la decisión del equipo fue ejercitar el flujo completo, firma incluida. Es, por "
         "tanto, la necesidad bloqueante que más conviene atacar primero, precisamente porque "
         "nada la detiene.")
    para(doc,
         "La cadena metodológica es más corta y más barata que la técnica, y sin embargo es la "
         "que hoy está sin empezar. Cerrarla no exige infraestructura ni presupuesto: exige "
         "sentarse con el asesor metodológico y tomar decisiones de diseño.")


# --------------------------------------------------------------------------
def _dependencias(doc):
    h1(doc, "13. Dependencias entre necesidades")
    para(doc,
         "Algunas necesidades no tienen sentido por separado. La tabla siguiente registra las "
         "dependencias que conviene tener presentes al planificar, porque resolver la segunda sin "
         "la primera produce trabajo perdido.")
    table(doc,
          ["Necesidad", "Depende de", "Motivo"],
          [["N-M06 operacionalización de variables", "N-M04 y N-M05 pregunta y supuestos",
            "No se puede operacionalizar lo que no se ha preguntado."],
           ["N-M07 matriz de congruencia", "N-M04, N-M05 y N-M06",
            "La matriz es precisamente el enlace entre esos elementos: sin ellos queda vacía."],
           ["N-M28 criterios de éxito", "N-M06 variables operacionalizadas",
            "Un criterio de éxito es un valor esperado de una variable definida."],
           ["N-M15 reporte de confiabilidad", "N-M14 escalas de varios ítems",
            "Con un solo reactivo por dimensión no hay coeficiente que calcular."],
           ["N-M17 reaplicación del reactivo 4", "N-M13 prueba piloto",
            "Repetir el error sería peor que el error original."],
           ["N-M26 instrumento estandarizado", "N-M04 pregunta de investigación",
            "La elección entre una escala de usabilidad y un modelo de aceptación depende de qué "
            "se quiera responder."],
           ["N-IA01 ampliar el alcance diagnóstico", "N-D03 conjunto etiquetado de arritmias",
            "Sin datos de esas entidades no hay nada que entrenar."],
           ["N-IA01 ampliar el alcance diagnóstico", "N-C02 conocimiento de etiquetado clínico",
            "Un conjunto de datos mal etiquetado produce un modelo peor que el actual."],
           ["N-F10 dirección real en el móvil", "N-I01 y N-I02 despliegue en la nube",
            "No se puede apuntar a un servidor que no existe."],
           ["N-F09 paquete instalable", "N-F10 dirección real",
            "Compilar antes obliga a recompilar."],
           ["N-A03 evidencia de la evaluación", "N-M27 protocolo y N-I03 almacenamiento",
            "Sin criterios de captura y sin persistencia de imágenes no queda rastro utilizable."],
           ["N-E03 contraste del modelo económico", "N-C05 interlocutor institucional",
            "La pregunta necesita a alguien que decida presupuestos."],
           ["N-S07 ruta de certificación", "N-C03 conocimiento regulatorio",
            "No puede documentarse un proceso que nadie del equipo conoce."],
           ["N-D01 fotografías reales", "N-IA02 escáner de documento",
            "No es estricta, pero sin recorte y enderezado automáticos las fotografías reales "
            "rendirán peor de lo que el sistema puede dar."]],
          widths=[4.8, 4.4, 6.7], size=9)
    caption(doc, "Tabla 19. Dependencias entre necesidades.")


# --------------------------------------------------------------------------
def _cierre(doc):
    h1(doc, "14. Cierre")
    para(doc,
         "El documento registra **noventa necesidades**: veinticuatro bloqueantes, cincuenta y "
         "tres importantes y trece posteriores. Su reparto dice algo sobre el momento del "
         "proyecto.")
    table(doc,
          ["Categoría", "Bloqueantes", "Importantes", "Posteriores", "Total"],
          [["**Metodológicas (N-M)**", "**10**", "**24**", "**2**", "**36**"],
           ["Funcionales (N-F)", "4", "8", "5", "17"],
           ["Inteligencia artificial (N-IA)", "0", "2", "2", "4"],
           ["Datos y fuentes de evidencia (N-D)", "2", "4", "0", "6"],
           ["Infraestructura (N-I)", "4", "2", "1", "7"],
           ["Seguridad (N-S)", "0", "6", "1", "7"],
           ["Económicas (N-E)", "2", "1", "1", "4"],
           ["Conocimiento y personas (N-C)", "0", "4", "1", "5"],
           ["Académicas (N-A)", "2", "2", "0", "4"],
           ["**Total**", "**24**", "**53**", "**13**", "**90**"]],
          widths=[5.5, 2.6, 2.6, 2.6, 2.6], size=9)
    caption(doc, "Tabla 20. Distribución de necesidades por categoría y prioridad.")

    h2(doc, "14.1 Lectura del reparto")
    para(doc,
         "**La categoría metodológica concentra por sí sola cuarenta por ciento de las "
         "necesidades y diez de las veinticuatro bloqueantes.** No es un accidente de la "
         "clasificación: refleja que el "
         "proyecto se construyó como desarrollo de software y que el aparato de investigación se "
         "fue armando después, a partir de la evidencia que ya se tenía. Corregirlo es el trabajo "
         "principal que queda por delante y es, además, el más barato: no requiere "
         "infraestructura, presupuesto ni código.")
    para(doc,
         "En el lado técnico la lectura es la contraria. Ninguna necesidad bloqueante corresponde "
         "al módulo de inteligencia artificial, que es el componente más maduro y el que da "
         "identidad al proyecto; las que bloquean se concentran en infraestructura y en el tramo "
         "final de la interfaz. Dicho de otro modo: **lo que falta no es que el sistema funcione, "
         "sino que pueda ponerse en manos de alguien, medirse con criterio y dejar constancia de "
         "ello**.")
    para(doc,
         "Queda una excepción que no encaja en ninguna de las dos lecturas: N-IA01. No bloquea la "
         "entrega académica, pero recoge la única objeción clínica de fondo que el trabajo de "
         "campo produjo, la de que las cuatro clases actuales resultan insuficientes para el uso "
         "real. Resolverla excede el calendario de titulación; ignorarla sin dejar constancia "
         "debilitaría la defensa del proyecto ante cualquiera que conozca la práctica "
         "cardiológica.")
    h2(doc, "14.2 Estado al 6 de noviembre de 2026")
    para(doc,
         "Las tablas anteriores describen el proyecto cuando se escribió este documento, antes del "
         "despliegue en Azure. Desde entonces se atendió casi toda la cadena técnica y la parte de "
         "diseño de la cadena metodológica. Lo que queda abierto depende de la validación con el "
         "aplicativo y de una decisión de los asesores.")
    table(doc,
          ["Necesidad", "Estado", "Evidencia"],
          [["N-I01 a N-I04: pasos de despliegue, recursos, almacenamiento y secretos", "Atendidas",
            "Sistema en Azure Container Apps desde el 12 de septiembre; última versión el 24"],
           ["N-F10 y N-F09: dirección real en la app y paquete instalable", "Atendidas",
            "APK 1.4.0 del 24 de septiembre apuntando al backend de Azure"],
           ["N-F01: interfaz de recetas y firma", "Atendida",
            "Recetas con catálogo, borrador y firma en la web desde el 12 de septiembre"],
           ["N-M04 y N-M05: pregunta de investigación e hipótesis", "Atendidas",
            "Reporte de titulación del 24 de septiembre; Charter 2.9, sección 12.3"],
           ["N-M06: variables operacionalizadas", "Atendida",
            "Indicadores I-1 a I-5 con definición operacional, Charter 2.9, sección 7.2"],
           ["N-M07 y N-M28: matriz de congruencia y criterios de éxito", "Atendidas",
            "Charter 2.9, secciones 12.4 y 27"],
           ["N-M27, N-M29 y N-D04: protocolo, evaluadores y ECG reales", "En curso",
            "Ventana de validación del 19 al 30 de octubre; resultados no registrados en el "
            "repositorio al 6 de noviembre"],
           ["N-A03: evidencia para la titulación", "Pendiente",
            "Depende de la fila anterior; la memoria se entrega a los asesores el 13 de noviembre"],
           ["N-IA01: ampliar las clases diagnósticas", "Sin decisión",
            "Solicitud de cambio SC-07, abierta con los asesores"]],
          widths=[5.6, 2.0, 8.3], size=8.5)
    caption(doc, "Tabla 21. Estado de las necesidades de las dos cadenas críticas al 6 de "
                 "noviembre de 2026.")
    note(doc,
         "Este documento se actualiza cuando se resuelve una necesidad o cuando el trabajo de "
         "campo produce una nueva. Las solicitudes de cambio que lo alimentan viven en las "
         "secciones 20 y 21 del Project Charter, y su resolución se gestiona por el proceso de "
         "control de cambios de la sección 19.3.")
