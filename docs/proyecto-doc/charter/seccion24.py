# -*- coding: utf-8 -*-
"""Seccion 24 — Costo por estudio y rentabilidad para un hospital privado (atiende SC-14).
Precios: API publica de precios de Azure, region mexicocentral, consultada el 21/09/2026."""
from charter_lib import bullets, caption, h1, h2, h3, note, para, table


def build(doc):
    h1(doc, "24. Costo por Estudio y Rentabilidad para un Hospital Privado")
    _objetivo(doc)
    _infraestructura(doc)
    _por_medico(doc)
    _ingresos(doc)
    _hospital(doc)
    _exclusiones(doc)
    _conclusion(doc)


# --------------------------------------------------------------------------
def _objetivo(doc):
    h2(doc, "24.1 Objetivo y supuestos")
    para(doc,
         "La informante de la sección 22 pidió revisar si la herramienta le conviene "
         "económicamente al médico (R2), y esa petición quedó registrada como SC-14. Esta "
         "sección calcula el costo de operar el sistema por semana y por estudio, y lo compara "
         "con los ingresos aproximados del personal médico en México y con lo que un hospital "
         "privado cobra por un electrocardiograma. El mercado objetivo es el **hospital "
         "privado**, que paga la herramienta y factura el estudio al paciente.")
    para(doc,
         "El volumen de referencia es el del informante de la sección 21: entre **25 y 30 "
         "electrocardiogramas por semana**, de 108 a 130 al mes con 4.33 semanas por mes. Los "
         "precios de infraestructura se tomaron de la lista pública de Microsoft Azure para la "
         "región México Central, donde está desplegado el sistema, y se convirtieron con un "
         "tipo de cambio supuesto de **18.5 pesos por dólar**. Todas las cifras son "
         "aproximadas y se redondean.")


# --------------------------------------------------------------------------
def _infraestructura(doc):
    h2(doc, "24.2 Costo mensual de la infraestructura desplegada")
    para(doc,
         "El costo se calculó sobre la configuración que opera hoy en Azure. El servicio de "
         "contenedores cobra por segundo, con una tarifa baja mientras la réplica está en "
         "reposo y otra más alta mientras procesa. Por eso el cálculo da un intervalo: el "
         "extremo bajo supone que los contenedores pasan casi todo el mes en reposo, que es lo "
         "esperable con unos cientos de estudios al mes, y el alto supone actividad continua.")
    table(doc,
          ["Componente", "Configuración", "Mínimo (USD)", "Máximo (USD)"],
          [["Servicio de IA", "Contenedor de 1 vCPU y 2 GiB, una réplica fija", "23.65",
            "84.10"],
           ["Backend", "Contenedor de 0.5 vCPU y 1 GiB, una réplica fija", "11.83", "42.05"],
           ["Frontend", "Contenedor de 0.25 vCPU; se apaga sin tráfico", "0.50", "2.00"],
           ["Concesión gratuita mensual", "180 000 vCPU-s y 360 000 GiB-s por suscripción",
            "−5.76", "−5.76"],
           ["Base de datos", "PostgreSQL flexible B1ms con 32 GB", "17.70", "17.70"],
           ["Registro de imágenes", "Container Registry, nivel básico", "5.07", "5.07"],
           ["Almacenamiento y registros", "Blob Storage y Log Analytics (estimado)", "3.00",
            "5.00"],
           ["**Total mensual**", "", "**56**", "**150**"],
           ["**Total mensual en pesos**", "", "**$1 036**", "**$2 778**"]],
          widths=[3.6, 7.1, 2.6, 2.6], size=8.5)
    caption(doc, "Tabla 49. Costo mensual de la infraestructura en Azure (región México "
                 "Central).")
    para(doc,
         "El intervalo queda por encima de la estimación inicial de 40 a 85 dólares de la "
         "sección 4.3, que se hizo antes de fijar el tamaño de los contenedores y de añadir la "
         "base de datos administrada. El costo marginal de analizar un estudio es "
         "despreciable: el modelo tarda entre 0.3 y 0.9 segundos, y un segundo de CPU activa "
         "cuesta 0.000026 dólares. El gasto es casi todo fijo, y eso decide el resto del "
         "análisis.")


# --------------------------------------------------------------------------
def _por_medico(doc):
    h2(doc, "24.3 Costo con el volumen de un solo médico")
    table(doc,
          ["Volumen semanal", "Estudios al mes", "Costo por semana", "Costo por estudio"],
          [["25 ECG", "108", "$239 a $642", "$9.6 a $25.7"],
           ["30 ECG", "130", "$239 a $642", "$8.0 a $21.4"]],
          widths=[3.6, 3.6, 4.3, 4.4], size=9)
    caption(doc, "Tabla 50. Costo de la herramienta si un solo médico absorbe toda la "
                 "infraestructura (pesos).")
    para(doc,
         "Si un solo médico absorbiera todo el costo, la herramienta le costaría entre 239 y "
         "642 pesos por semana, es decir, entre 8 y 26 pesos por estudio. Es el peor escenario "
         "posible, porque la infraestructura podría atender a muchos más médicos sin costar "
         "más.")


# --------------------------------------------------------------------------
def _ingresos(doc):
    h2(doc, "24.4 Comparación con los ingresos del personal médico")
    para(doc,
         "La comparación usa dos perfiles. El médico residente, como el informante de la "
         "sección 21, recibe una beca de entre 13 000 y 17 000 pesos mensuales en las "
         "instituciones públicas (Saludiario, 2025). El cardiólogo de hospital privado gana "
         "entre 35 000 y 80 000 pesos mensuales según un portal de orientación profesional "
         "(Dónde Estudiar, 2026); la cifra es orientativa, porque no procede de una fuente "
         "oficial y no incluye lo que el especialista cobra por procedimientos. Para obtener el "
         "valor de un minuto de trabajo se supusieron 80 horas semanales para el residente, "
         "por las guardias, y 40 para el cardiólogo.")
    table(doc,
          ["Perfil", "Ingreso por semana", "Costo semanal de la herramienta como parte del "
                                          "ingreso", "Minutos que debe ahorrar por estudio "
                                                     "para pagarse"],
          [["Médico residente", "$3 002 a $3 926", "6 % a 21 %", "10 a 41"],
           ["Cardiólogo de hospital privado", "$8 083 a $18 476", "1 % a 8 %", "1 a 8"]],
          widths=[3.8, 3.4, 4.4, 4.3], size=9)
    caption(doc, "Tabla 51. Costo de la herramienta frente al ingreso, con el volumen de un "
                 "solo médico.")
    para(doc,
         "La última columna es la prueba más exigente. Divide el costo por estudio entre lo "
         "que vale un minuto del médico: si la herramienta le ahorra menos minutos de los "
         "indicados, el tiempo liberado vale menos de lo que cuesta. Con un solo médico, el "
         "cardiólogo necesitaría ahorrar entre 1 y 8 minutos por estudio, y el residente entre "
         "10 y 41. La informante de la sección 22 leyó un trazado de un vistazo, y un "
         "especialista con práctica no tarda varios minutos en un estudio de rutina. **Con el "
         "volumen de un solo médico la herramienta no se paga con el tiempo que ahorra.**")
    para(doc,
         "La regla que planteó la informante era que una herramienta que cuesta 200 pesos a "
         "quien gana 300 al día, dos tercios de su ingreso, no es redituable. En el peor caso "
         "aquí calculado la herramienta cuesta el 21 % del ingreso de un residente y el 8 % "
         "del de un cardiólogo. Está lejos de su ejemplo, pero sigue siendo demasiado para "
         "que un médico la pague de su bolsillo.")


# --------------------------------------------------------------------------
def _hospital(doc):
    h2(doc, "24.5 El escenario del hospital privado")
    para(doc,
         "En un hospital privado el médico no paga la herramienta. La paga el hospital, que "
         "reparte el costo fijo entre todos los estudios de sus médicos y cobra cada "
         "electrocardiograma al paciente. Un estudio aislado cuesta entre 300 y 500 pesos en "
         "México, según cardiólogos que respondieron en un portal médico (Doctoralia, s.f.); "
         "la comparación usa el extremo bajo, 300 pesos.")
    table(doc,
          ["Estudios al mes en el hospital", "Costo por estudio", "Parte del cobro de "
                                                                  "300 pesos",
           "Minutos que el cardiólogo debe ahorrar"],
          [["120 (un médico)", "$8.0 a $25.7", "2.7 % a 8.6 %", "1 a 8"],
           ["500", "$2.1 a $5.6", "0.7 % a 1.9 %", "0.3 a 1.7"],
           ["1 000", "$1.0 a $2.8", "0.3 % a 0.9 %", "0.1 a 0.8"],
           ["2 000", "$0.5 a $1.4", "0.2 % a 0.5 %", "0.1 a 0.4"]],
          widths=[4.0, 3.4, 4.0, 4.5], size=9)
    caption(doc, "Tabla 52. Costo por estudio según el volumen mensual del hospital.")
    para(doc,
         "Con 1 000 estudios al mes, el volumen de un servicio con varios médicos, el costo "
         "baja a entre 1 y 3 pesos por estudio, menos del 1 % de lo que el hospital cobra por "
         "él. Al cardiólogo le bastaría ahorrar entre 8 y 49 segundos por trazado para que el "
         "tiempo liberado cubra el costo. En ese escenario la herramienta sí es redituable. "
         "Como una sola instalación puede atender a varios hospitales, el costo por estudio "
         "bajaría aún más si el sistema se ofrece como servicio compartido.")


# --------------------------------------------------------------------------
def _exclusiones(doc):
    h2(doc, "24.6 Lo que el cálculo no incluye")
    para(doc,
         "Las cifras anteriores son el piso del costo y no un precio de venta. Faltan varios "
         "conceptos que un producto comercial tendría que cubrir:")
    bullets(doc, [
        "el soporte, el mantenimiento y el desarrollo continuo, que en un producto real "
        "superan con amplitud el costo de la nube;",
        "la alta disponibilidad: hoy el backend y la IA corren con una sola réplica, y un "
        "hospital exigiría al menos dos;",
        "la certificación sanitaria (SC-11) y la firma electrónica avanzada que pide la "
        "NOM-024-SSA3-2012;",
        "los impuestos, el margen de ganancia y las variaciones del tipo de cambio;",
        "el tiempo real que la herramienta ahorra, que el proyecto no ha medido.",
    ])


# --------------------------------------------------------------------------
def _conclusion(doc):
    h2(doc, "24.7 Conclusión")
    para(doc,
         "Vendida a un médico individual con 25 a 30 estudios por semana, la herramienta no es "
         "redituable: cuesta entre 8 y 26 pesos por estudio y tendría que ahorrarle minutos "
         "que un médico con experiencia no gasta en un trazado de rutina. Vendida a un "
         "hospital privado que concentre unos cientos o miles de estudios al mes, el costo "
         "por estudio cae por debajo del 2 % de lo que el hospital cobra, y basta con ahorrar "
         "segundos para cubrirlo. La objeción de la informante de la sección 22 se responde "
         "cambiando quién paga: el modelo de negocio tiene que venderse por hospital y por "
         "volumen, no por médico.")
    para(doc,
         "Esta conclusión tiene dos puntos débiles. El tiempo que ahorra la herramienta es un "
         "supuesto, y ningún responsable de un hospital privado ha confirmado que pagaría por "
         "ella (SC-13). Ambos se registran como pendientes.")
    table(doc,
          ["ID", "Solicitud", "Origen", "Tipo", "Aprobación requerida", "Estado"],
          [["SC-19", "Medir el tiempo de lectura de un electrocardiograma con y sin la "
                     "herramienta, en médicos de distinta experiencia.",
            "Sección 24.4", "Menor", "Project Manager", "**Propuesta**"],
           ["SC-20", "Plantear el modelo comercial como suscripción por hospital con bandas "
                     "de volumen, y validarlo con un responsable de hospital privado junto con "
                     "SC-13.",
            "Sección 24.5", "Mayor", "Asesores académicos", "**Propuesta**"]],
          widths=[1.2, 5.6, 1.5, 1.4, 3.2, 3.0], size=8.5)
    caption(doc, "Tabla 53. Solicitudes de cambio derivadas del análisis de costos.")
    note(doc,
         "Con este análisis la solicitud SC-14 queda atendida en su parte de cálculo. Sigue "
         "abierta la validación del resultado con quien decide la compra.")
