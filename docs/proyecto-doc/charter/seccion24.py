# -*- coding: utf-8 -*-
"""Seccion 24 — Costo por estudio y rentabilidad para un hospital privado (atiende SC-14).

Desde la v2.8 las cifras salen de docs/proyecto-doc/costos/modelo.py: precios de lista de Azure
(region mexicocentral, consultados el 05/10/2026) y uso medido en el detalle de Azure.
"""
import os
import sys

from charter_lib import bullets, caption, h1, h2, h3, note, para, table

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "costos"))
import modelo as M  # noqa: E402

RESIDENTE = (13_000, 17_000, 80)      # beca mensual mínima, máxima y horas por semana
CARDIOLOGO = (35_000, 80_000, 40)
COBRO_ECG = 300


def _n(x, dec=0):
    return "{:,.{d}f}".format(x, d=dec).replace(",", " ")


def _rango(lo, hi, dec=0, pre="$", suf=""):
    return "%s%s a %s%s%s" % (pre, _n(lo, dec), pre, _n(hi, dec), suf)


def _minuto(perfil):
    """Valor de un minuto de trabajo (MXN): mínimo y máximo."""
    lo, hi, h = perfil
    return lo / (h * M.SEMANAS_MES * 60), hi / (h * M.SEMANAS_MES * 60)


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
         "región México Central, donde está desplegado el sistema (Microsoft, 2026b), y se "
         "convirtieron con un tipo de cambio supuesto de **%.1f pesos por dólar**. Todas las "
         "cifras son aproximadas y se redondean." % M.TIPO_CAMBIO)


# --------------------------------------------------------------------------
def _infraestructura(doc):
    h2(doc, "24.2 Costo mensual de la infraestructura desplegada")
    para(doc,
         "El costo se calculó sobre la configuración que opera hoy en Azure y a precio de lista, "
         "es decir, sin los servicios gratuitos de la suscripción de estudiante, que un hospital "
         "no tendría. El servicio de contenedores cobra por segundo, con una tarifa baja "
         "mientras la réplica está en reposo y otra más alta mientras procesa. Por eso el "
         "cálculo da un intervalo: el mínimo supone las réplicas en reposo con la actividad que "
         "se midió en septiembre, y el máximo supone actividad continua.")
    filas = [[c, conf, calc, _n(lo, 2), _n(hi, 2)] for c, conf, calc, lo, hi in M.lista_mensual()]
    lo, hi = M.lista_total()
    filas.append(["**Total mensual**", "", "", "**%s**" % _n(lo, 2), "**%s**" % _n(hi, 2)])
    filas.append(["**Total mensual en pesos**", "", "", "**$%s**" % _n(lo * M.TIPO_CAMBIO),
                  "**$%s**" % _n(hi * M.TIPO_CAMBIO)])
    table(doc, ["Componente", "Configuración", "Cálculo", "Mínimo (USD)", "Máximo (USD)"],
          filas, widths=[2.9, 4.4, 4.8, 1.9, 1.9], size=7.5)
    caption(doc, "Tabla 49. Costo mensual de la infraestructura en Azure a precio de lista "
                 "(región México Central).")
    para(doc,
         "La concesión gratuita de Container Apps vale %s dólares en el mínimo y %s en el "
         "máximo, porque se consume a la tarifa con la que corren los contenedores: en reposo, "
         "a 0.000003 dólares por segundo de procesador; en actividad, a 0.000026. La versión 2.7 "
         "la restaba a la tarifa de actividad en los dos extremos. El intervalo queda por encima "
         "de la estimación inicial de 40 a 85 dólares de la sección 4.3, que se hizo antes de "
         "fijar el tamaño de los contenedores y de añadir la base de datos administrada. El "
         "costo marginal de analizar un estudio es despreciable: la IA tarda unos 3 segundos "
         "por fotografía, y un segundo de procesador activo cuesta 0.000026 dólares. El gasto es "
         "casi todo fijo, y eso decide el resto del análisis."
         % (_n(M.valor_concesion(), 2), _n(M.valor_concesion(True), 2)))
    serv = M.gasto_por_servicio()
    para(doc,
         "El gasto real confirmó el mínimo. Del 12 de septiembre al 4 de octubre la suscripción "
         "gastó %s dólares: %s en Container Apps, %s en Container Registry, %s en PostgreSQL y "
         "menos de un centavo en almacenamiento (detalle en la sección 26.2). El gasto mensual "
         "real es de unos %s dólares, %s menos que el mínimo de la tabla, porque la base de "
         "datos entra en los servicios gratuitos que incluye la suscripción de estudiante "
         "(Microsoft, 2026a). Un hospital pagaría la base de datos, así que para el análisis "
         "comercial que sigue vale el intervalo de la tabla."
         % (_n(M.gasto_total(), 2), _n(serv["Azure Container Apps"], 2),
            _n(serv["Container Registry"], 2), _n(serv["Azure Database for PostgreSQL"], 2),
            _n(M.mensual_real()[0]), _n(lo - M.mensual_real()[0])))


# --------------------------------------------------------------------------
def _por_medico(doc):
    h2(doc, "24.3 Costo con el volumen de un solo médico")
    sem = M.costo_semanal_mxn()
    filas = []
    for ecg, mes in ((25, 108), (30, 130)):
        filas.append(["%d ECG" % ecg, str(mes), _rango(*sem), _rango(*M.costo_por_estudio(mes), 1)])
    table(doc, ["Volumen semanal", "Estudios al mes", "Costo por semana", "Costo por estudio"],
          filas, widths=[3.6, 3.6, 4.3, 4.4], size=9)
    caption(doc, "Tabla 50. Costo de la herramienta si un solo médico absorbe toda la "
                 "infraestructura (pesos).")
    lo_e = M.costo_por_estudio(130)[0]
    hi_e = M.costo_por_estudio(108)[1]
    para(doc,
         "Si un solo médico absorbiera todo el costo, la herramienta le costaría entre %s y %s "
         "pesos por semana, es decir, entre %d y %d pesos por estudio. Es el peor escenario "
         "posible, porque la infraestructura podría atender a muchos más médicos sin costar "
         "más." % (_n(sem[0]), _n(sem[1]), round(lo_e), round(hi_e)))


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
    sem = M.costo_semanal_mxn()
    lo_e, hi_e = M.costo_por_estudio(130)[0], M.costo_por_estudio(108)[1]
    filas, ext = [], {}
    for nombre, p in (("Médico residente", RESIDENTE), ("Cardiólogo de hospital privado",
                                                         CARDIOLOGO)):
        ing = (p[0] / M.SEMANAS_MES, p[1] / M.SEMANAS_MES)
        parte = (100 * sem[0] / ing[1], 100 * sem[1] / ing[0])
        mlo, mhi = _minuto(p)
        minutos = (lo_e / mhi, hi_e / mlo)
        ext[nombre] = (parte, minutos)
        filas.append([nombre, _rango(*ing), _rango(*parte, pre="", suf=" %"),
                      _rango(*minutos, pre="")])
    table(doc,
          ["Perfil", "Ingreso por semana", "Costo semanal de la herramienta como parte del "
                                          "ingreso", "Minutos que debe ahorrar por estudio "
                                                     "para pagarse"],
          filas, widths=[3.8, 3.4, 4.4, 4.3], size=9)
    caption(doc, "Tabla 51. Costo de la herramienta frente al ingreso, con el volumen de un "
                 "solo médico.")
    r, c = ext["Médico residente"], ext["Cardiólogo de hospital privado"]
    para(doc,
         "La última columna es la prueba más exigente. Divide el costo por estudio entre lo "
         "que vale un minuto del médico: si la herramienta le ahorra menos minutos de los "
         "indicados, el tiempo liberado vale menos de lo que cuesta. Con un solo médico, el "
         "cardiólogo necesitaría ahorrar entre %d y %d minutos por estudio, y el residente entre "
         "%d y %d. La informante de la sección 22 leyó un trazado de un vistazo, y un "
         "especialista con práctica no tarda varios minutos en un estudio de rutina. **Con el "
         "volumen de un solo médico la herramienta no se paga con el tiempo que ahorra.**"
         % (round(c[1][0]), round(c[1][1]), round(r[1][0]), round(r[1][1])))
    para(doc,
         "La regla que planteó la informante era que una herramienta que cuesta 200 pesos a "
         "quien gana 300 al día, dos tercios de su ingreso, no es redituable. En el peor caso "
         "aquí calculado la herramienta cuesta el %d %% del ingreso de un residente y el %d %% "
         "del de un cardiólogo. Está lejos de su ejemplo, pero sigue siendo demasiado para "
         "que un médico la pague de su bolsillo." % (round(r[0][1]), round(c[0][1])))


# --------------------------------------------------------------------------
def _hospital(doc):
    h2(doc, "24.5 El escenario del hospital privado")
    para(doc,
         "En un hospital privado el médico no paga la herramienta. La paga el hospital, que "
         "reparte el costo fijo entre todos los estudios de sus médicos y cobra cada "
         "electrocardiograma al paciente. Un estudio aislado cuesta entre 300 y 500 pesos en "
         "México, según cardiólogos que respondieron en un portal médico (Doctoralia, s.f.); "
         "la comparación usa el extremo bajo, 300 pesos.")
    mlo, mhi = _minuto(CARDIOLOGO)
    filas = []
    for etiqueta, vol_lo, vol_hi in (("120 (un médico)", 130, 108), ("500", 500, 500),
                                     ("1 000", 1000, 1000), ("2 000", 2000, 2000)):
        e = (M.costo_por_estudio(vol_lo)[0], M.costo_por_estudio(vol_hi)[1])
        filas.append([etiqueta, _rango(*e, 1), _rango(100 * e[0] / COBRO_ECG,
                                                       100 * e[1] / COBRO_ECG, 1, "", " %"),
                      _rango(e[0] / mhi, e[1] / mlo, 1, "")])
    table(doc,
          ["Estudios al mes en el hospital", "Costo por estudio", "Parte del cobro de "
                                                                  "300 pesos",
           "Minutos que el cardiólogo debe ahorrar"],
          filas, widths=[4.0, 3.4, 4.0, 4.5], size=9)
    caption(doc, "Tabla 52. Costo por estudio según el volumen mensual del hospital.")
    e = M.costo_por_estudio(1000)
    para(doc,
         "Con 1 000 estudios al mes, el volumen de un servicio con varios médicos, el costo "
         "baja a entre %d y %d pesos por estudio, menos del 1 %% de lo que el hospital cobra por "
         "él. Al cardiólogo le bastaría ahorrar entre %d y %d segundos por trazado para que el "
         "tiempo liberado cubra el costo. En ese escenario la herramienta sí es redituable. "
         "Como una sola instalación puede atender a varios hospitales, el costo por estudio "
         "bajaría aún más si el sistema se ofrece como servicio compartido."
         % (round(e[0]), round(e[1]), round(60 * e[0] / mhi), round(60 * e[1] / mlo)))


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
