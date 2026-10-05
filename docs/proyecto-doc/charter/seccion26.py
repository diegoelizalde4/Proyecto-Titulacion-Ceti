# -*- coding: utf-8 -*-
"""Seccion 26 — Gastos del proyecto (v2.8, 05/10/2026).

Todas las cifras salen de docs/proyecto-doc/costos/modelo.py, que lee el detalle de uso de Azure
(datos/azure_uso_diario.csv) y declara cada supuesto con su fuente. No escribir cifras a mano aqui.
"""
import os
import sys

from charter_lib import _shade, caption, h1, h2, note, para, table

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "costos"))
import modelo as M  # noqa: E402


def mxn(x, dec=0):
    s = "{:,.{d}f}".format(abs(x), d=dec).replace(",", " ")
    return ("−$" if x < 0 else "$") + s


def usd(x, dec=2):
    return "{:,.{d}f}".format(x, d=dec).replace(",", " ")


def num(x, dec=0):
    return "{:,.{d}f}".format(x, d=dec).replace(",", " ")


def fecha(d):
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
             "septiembre", "octubre", "noviembre", "diciembre"]
    return "%d de %s" % (d.day, meses[d.month - 1])


def build(doc):
    h1(doc, "26. Gastos del Proyecto")
    para(doc,
         "Esta sección detalla cuánto cuesta el proyecto desde enero hasta la presentación del 18 "
         "de noviembre de 2026, rubro por rubro. Separa tres cosas: lo que el equipo paga en "
         "efectivo, lo que otros aportan sin cobrar (el crédito de Azure y los equipos de los "
         "integrantes) y el valor del trabajo del equipo, que no se paga pero es el costo "
         "principal. El gasto de la nube es real: sale del detalle de uso que Azure registra por "
         "día, recurso y medidor, descargado el 5 de octubre. Los datos crudos y el programa que "
         "hace las cuentas están en la carpeta docs/proyecto-doc/costos del repositorio, de modo "
         "que cada cifra de esta sección se puede recalcular.")
    _criterios(doc)
    _nube_real(doc)
    _nube_semanal(doc)
    _credito(doc)
    _software(doc)
    _equipo(doc)
    _indirectos(doc)
    _personal(doc)
    _campo(doc)
    _consolidado(doc)
    _calendario(doc)
    _control(doc)


# --------------------------------------------------------------------------
def _criterios(doc):
    h2(doc, "26.1 Criterios y fuentes")
    table(doc,
          ["Concepto", "Valor usado", "Fuente"],
          [["Periodo del presupuesto", "Del 12 de enero al 18 de noviembre de 2026",
            "Cronograma real (sección 25.6)"],
           ["Corte del gasto real de la nube", "4 de octubre de 2026, último día completo",
            "Detalle de uso de Azure, API de consumo"],
           ["Tipo de cambio", "%.1f pesos por dólar, fijo" % M.TIPO_CAMBIO,
            "Supuesto del proyecto (sección 24.1)"],
           ["Impuestos", "IVA de 16 % sobre los precios que se publican sin impuestos (Claude "
                         "Pro y electricidad)", "Precios de lista de cada proveedor"],
           ["Mes de nube", "730 horas (2 628 000 segundos)", "Convención de la lista de precios "
                                                             "de Azure"],
           ["Precios de Azure", "Región México Central, consulta del 5 de octubre de 2026",
            "Microsoft (2026b)"],
           ["Concesión gratuita de Container Apps", "180 000 vCPU-s y 360 000 GiB-s por mes y "
                                                     "suscripción", "Microsoft (2026c)"],
           ["Horas de trabajo", "%d horas por semana por integrante" % M.HORAS_SEMANA,
            "Supuesto declarado (sección 26.8)"],
           ["Valor de una hora de trabajo", "$%d" % M.TARIFA_MXN_HORA,
            "IMCO (2025), como se citó en MIT Sloan Management Review México (2025)"],
           ["Depreciación del equipo", "30 % anual para computadoras y 10 % para el teléfono",
            "Ley del Impuesto sobre la Renta, art. 34, fracc. VII y X, inciso e) (Cámara de "
            "Diputados, 2024)"],
           ["Valor de reposición de una estación de trabajo", mxn(M.LAPTOP_REF_MXN),
            "HP 255R G10 con Ryzen 5 y 16 GB, precio regular (HP, 2026)"],
           ["Valor del teléfono de pruebas", mxn(M.TELEFONO_MXN),
            "Samsung Galaxy M35 5G de 128 GB (Xataka México, 2024)"],
           ["Electricidad", "$%.3f por kWh más IVA" % M.KWH_MXN,
            "CFE, tarifa 1, consumo intermedio, junio de 2026 (UnoTV, 2026)"],
           ["Internet", "%s al mes" % mxn(M.INTERNET_MXN_MES),
            "Telmex Infinitum, sólo internet (El Imparcial, 2026)"],
           ["Suscripción de IA", "%d dólares al mes más IVA" % M.CLAUDE_USD_MES,
            "Claude Pro, pago mensual (Anthropic, 2026)"]],
          widths=[4.2, 5.4, 6.3], size=8.5)
    caption(doc, "Tabla 61. Criterios y fuentes del presupuesto.")
    para(doc,
         "Las cifras se redondean al presentarse, pero el cálculo usa los valores completos. Los "
         "precios en dólares se convierten con el tipo de cambio fijo; un tipo de cambio real "
         "distinto mueve el total en la misma proporción.")


# --------------------------------------------------------------------------
UNIDADES = {"1 Second": "vCPU-s", "1 GiB Second": "GiB-s", "1/Day": "días", "1 Hour": "h",
            "1 GB/Month": "GB-mes", "10K": "× 10 000 op.", "1 GB": "GB"}


def _nube_real(doc):
    h2(doc, "26.2 Gasto real de la nube por recurso y medidor")
    para(doc,
         "Azure cobra cada servicio por medidores: segundos de procesador, segundos de memoria, "
         "días de registro, horas de base de datos, gigabytes almacenados u operaciones. La tabla "
         "siguiente suma, del %s al %s, todo lo que la suscripción registró, incluidos los "
         "medidores gratuitos, que aparecen con costo cero."
         % (fecha(M.DESPLIEGUE), fecha(M.CORTE)))
    filas = []
    for rec, med, uni, cant, precio, costo, lista, dias in M.gasto_por_recurso_y_medidor():
        if costo == 0 and cant < 0.005:
            continue
        u = UNIDADES.get(uni, uni)
        if med.startswith("Standard Memory") or "GiB" in uni:
            u = "GiB-s"
        p = ("%.6f" % precio).rstrip("0").rstrip(".") if precio else "0"
        filas.append([rec, med, "%s %s" % (num(cant, 0 if cant >= 100 else 2), u),
                      p, usd(costo, 4 if costo < 0.01 and costo > 0 else 2)])
    filas.append(["**Total**", "", "", "", "**%s**" % usd(M.gasto_total())])
    t = table(doc, ["Recurso", "Medidor", "Cantidad", "Precio unitario (USD)", "Costo (USD)"],
              filas, widths=[3.4, 5.0, 3.3, 2.1, 2.1], size=7.5)
    caption(doc, "Tabla 62. Gasto real de Azure por recurso y medidor, del %s al %s de 2026. "
                 "GB-mes: gigabytes almacenados por la fracción del mes en que estuvieron."
            % (fecha(M.DESPLIEGUE), fecha(M.CORTE)))
    serv = M.gasto_por_servicio()
    total = M.gasto_total()
    ia = sum(r[5] for r in M.gasto_por_recurso_y_medidor() if r[0] == "ca-cardio-ia")
    back = sum(r[5] for r in M.gasto_por_recurso_y_medidor() if r[0] == "ca-cardio-back")
    act_ia = sum(r[3] for r in M.gasto_por_recurso_y_medidor()
                 if r[0] == "ca-cardio-ia" and r[1] == "Standard vCPU Active Usage")
    para(doc,
         "De los %s dólares, %s (%d %%) son de Container Apps: %s del servicio de IA y %s del "
         "backend. Casi todo es tarifa de reposo. La IA estuvo activa %s segundos de procesador "
         "en 23 días, unos %d minutos; el resto del tiempo esperó con su réplica encendida, que "
         "es lo que se paga para que responda al instante. El registro de imágenes cuesta una "
         "cuota fija de 0.1666 dólares diarios. La base de datos generó %s dólares por una hora "
         "facturada con la instancia B2s el 13 de septiembre, día en que se creó el servidor; "
         "desde entonces corre en B1ms con el medidor «B1MS Compute - Free», igual que su "
         "almacenamiento, el de Blob Storage y la transferencia a internet, que entran en los "
         "servicios gratuitos de la suscripción (Microsoft, 2026a). Log Analytics recibió menos "
         "de los 5 GB mensuales que no se cobran."
         % (usd(total), usd(serv["Azure Container Apps"]),
            round(100 * serv["Azure Container Apps"] / total), usd(ia), usd(back),
            num(act_ia), round(act_ia / 60), usd(serv["Azure Database for PostgreSQL"])))


def _nube_semanal(doc):
    h2(doc, "26.3 Comportamiento del gasto por semana")
    obs = {
        0: "Despliegue el 12; la concesión gratuita del mes cubre los contenedores",
        1: "Se agota la concesión el 14; desde el 15, gasto estable",
        2: "Despliegues del 23 y 24 (más actividad de la IA)",
        3: "El 1 y el 2 de octubre la concesión del mes nuevo cubre los contenedores",
    }
    filas = []
    for i, (l, d, dias, g) in enumerate(M.gasto_semanal()):
        filas.append(["%s al %s" % (fecha(l), fecha(d)), str(dias), usd(g), usd(g / dias, 3),
                      obs.get(i, "")])
    media, lo, hi = M.diario_estable()
    table(doc, ["Semana", "Días con cargo", "Gasto (USD)", "Promedio diario", "Observación"],
          filas, widths=[4.2, 1.8, 1.9, 2.0, 6.0], size=8.5)
    caption(doc, "Tabla 63. Gasto de Azure por semana.")
    para(doc,
         "Con el sistema completo y estable, del 15 al 30 de septiembre, el gasto fue de %s a "
         "%s dólares diarios, con una media de %s. Container Apps no cobra los primeros 180 000 "
         "segundos de procesador ni los primeros 360 000 de memoria de cada mes. Como la IA y el "
         "backend pasan casi todo el tiempo en reposo, esa concesión se consume a la tarifa de "
         "reposo y vale %s dólares al mes, lo que cubre un día y medio de los dos contenedores. "
         "Por eso el gasto mensual real es de unos %s dólares: la media diaria por 30.4 días, "
         "menos la concesión. La versión 2.7 de este documento valuaba la concesión a la tarifa "
         "de actividad, en 5.76 dólares; la sección 24.2 ya usa el valor medido."
         % (usd(lo), usd(hi), usd(media, 3), usd(M.valor_concesion()), usd(M.mensual_real()[0])))


def _credito(doc):
    h2(doc, "26.4 Duración del crédito de Azure")
    pc = M.proyeccion_credito()
    para(doc,
         "Azure for Students otorga 100 dólares de crédito por 12 meses; cuando se agotan, la "
         "suscripción se cancela y los recursos dejan de estar disponibles, salvo que se cambie "
         "a pago por uso (Microsoft, 2026a). La suscripción no tenía consumo antes del despliegue "
         "del 12 de septiembre. La proyección parte del gasto al corte y supone que el gasto "
         "diario sigue igual, con la concesión de Container Apps repuesta el 1 de noviembre.")
    table(doc,
          ["Concepto", "Gasto diario medio", "Gasto diario alto"],
          [["Gasto diario supuesto", "%s USD" % usd(pc["media"]["diario"], 3),
            "%s USD" % usd(pc["alto"]["diario"], 3)],
           ["Gastado al %s" % fecha(M.CORTE), "%s USD" % usd(M.gasto_total()),
            "%s USD" % usd(M.gasto_total())],
           ["Saldo al %s" % fecha(M.CORTE), "%s USD" % usd(M.CREDITO_USD - M.gasto_total()),
            "%s USD" % usd(M.CREDITO_USD - M.gasto_total())],
           ["Gastado al 18 de noviembre", "%s USD" % usd(pc["media"]["gastado_presentacion"]),
            "%s USD" % usd(pc["alto"]["gastado_presentacion"])],
           ["Saldo el día de la presentación", "%s USD" % usd(pc["media"]["saldo_presentacion"]),
            "%s USD" % usd(pc["alto"]["saldo_presentacion"])],
           ["El crédito se agota", fecha(pc["media"]["agotado"]), fecha(pc["alto"]["agotado"])]],
          widths=[6.3, 4.8, 4.8], size=9)
    caption(doc, "Tabla 64. Proyección del crédito de Azure for Students.")
    m = pc["media"]["agotado"]
    a = pc["alto"]["agotado"]
    para(doc,
         "El crédito alcanza para la presentación, con un margen de %d a %d días. La validación "
         "con el aplicativo apenas mueve el gasto: un segundo de procesador activo cuesta "
         "0.000026 dólares, así que analizar una fotografía de 3 segundos cuesta menos de una "
         "diezmilésima de dólar. Lo que consume el crédito es tener los contenedores encendidos. "
         "Para que el sistema siga en línea después de que se agote el crédito, la suscripción "
         "tendría que pasar a pago por uso, con un costo de unos %s dólares al mes mientras la "
         "base de datos siga en el plan gratuito."
         % ((a - M.PRESENTACION).days, (m - M.PRESENTACION).days, usd(M.mensual_real()[0], 0)))


# --------------------------------------------------------------------------
def _software(doc):
    h2(doc, "26.5 Software y servicios")
    usd_cl, mxn_cl = M.claude_total()
    mes_cl = M.CLAUDE_USD_MES * (1 + M.IVA)
    filas = []
    for herr, uso, plan, costo_mes, total in M.SOFTWARE:
        if total is None:
            filas.append([herr, uso, plan, "%s USD (%s)" % (usd(mes_cl), mxn(mes_cl * M.TIPO_CAMBIO, 2)),
                          "%d (junio a noviembre)" % len(M.CLAUDE_MESES), mxn(mxn_cl, 2)])
        else:
            filas.append([herr, uso, plan, costo_mes, "—", mxn(total)])
    filas.append(["**Total**", "", "", "", "", "**%s**" % mxn(mxn_cl, 2)])
    table(doc, ["Herramienta", "Uso en el proyecto", "Plan", "Costo mensual", "Meses",
                "Total (MXN)"], filas, widths=[2.8, 3.9, 2.9, 2.6, 1.7, 2.0], size=7.5)
    caption(doc, "Tabla 65. Software y servicios usados en el proyecto.")
    para(doc,
         "El único servicio de pago es Claude Pro, el asistente con el que se programó y se "
         "redactó buena parte del proyecto. Cuesta %d dólares al mes más IVA, %s dólares, que con "
         "el tipo de cambio fijo son %s pesos. El primer uso registrado está en los commits del "
         "6 de junio de 2026, que llevan la coautoría del asistente, y se supone pago continuo "
         "hasta noviembre: seis cargos, %s dólares en total. Se carga completo al proyecto "
         "aunque la cuenta también se usó para otras tareas, así que la cifra es un techo; el "
         "cargo exacto se comprueba en el estado de cuenta. GitHub Actions usó %d minutos "
         "facturables en septiembre, de los %s que la cuenta gratuita incluye al mes para un "
         "repositorio privado."
         % (M.CLAUDE_USD_MES, usd(mes_cl), mxn(mes_cl * M.TIPO_CAMBIO, 2).lstrip("$"),
            usd(usd_cl), M.ACTIONS_MIN_SEP, num(M.ACTIONS_MIN_GRATIS)))
    table(doc, ["Concepto no ejercido", "Precio", "Monto evitado (MXN)", "Motivo"],
          [[a, b, mxn(c), d] for a, b, c, d in M.NO_EJERCIDOS],
          widths=[4.4, 4.4, 2.8, 4.3], size=8.5)
    caption(doc, "Tabla 66. Gastos que el proyecto pudo evitar.")


def _equipo(doc):
    h2(doc, "26.6 Equipo de cómputo")
    para(doc,
         "Cada integrante trabajó con su propio equipo, que existía antes del proyecto. Por eso no "
         "se carga su precio completo, sino el desgaste que corresponde a las horas de uso para "
         "el proyecto: el valor de reposición por la tasa anual de depreciación, repartido entre "
         "2 080 horas de uso al año (40 horas a la semana). Las tasas son las máximas que permite "
         "la Ley del Impuesto sobre la Renta y se usan aquí como medida de vida útil.")
    filas = []
    for eq, quien, valor, tasa, horas, dep in M.equipo():
        filas.append([eq, quien, mxn(valor), "%d %%" % round(tasa * 100), num(horas),
                      mxn(dep, 2)])
    filas.append(["**Total**", "", "", "", "", "**%s**" % mxn(sum(f[5] for f in M.equipo()), 2)])
    table(doc, ["Equipo", "Integrante", "Valor de reposición", "Tasa anual", "Horas de uso",
                "Depreciación (MXN)"], filas, widths=[4.6, 3.6, 2.0, 1.5, 1.6, 2.6], size=8)
    caption(doc, "Tabla 67. Depreciación del equipo por las horas de uso en el proyecto.")
    para(doc,
         "La estación de Diego Elizalde es una PC de escritorio con procesador AMD Athlon 220GE de "
         "dos núcleos, 16 GB de memoria y tarjeta Radeon RX 6400; en ella se entrenó el modelo y "
         "se midieron los 3.1 segundos por fotografía. Sus piezas son de distintos años, así que "
         "se valuó con el mismo precio de reposición que las laptops. El teléfono se usó para "
         "probar cada versión de la aplicación; se le asignaron %d horas de uso."
         % M.HORAS_TELEFONO)


def _indirectos(doc):
    h2(doc, "26.7 Costos indirectos: electricidad e internet")
    filas = []
    for n, w, h, kwh, costo in M.electricidad():
        filas.append([n, "%d W" % w, num(h), num(kwh, 1), mxn(costo, 2)])
    el = sum(f[4] for f in M.electricidad())
    filas.append(["**Total**", "", "", num(sum(f[3] for f in M.electricidad()), 1),
                  "**%s**" % mxn(el, 2)])
    table(doc, ["Integrante", "Potencia media", "Horas", "Energía (kWh)", "Costo con IVA (MXN)"],
          filas, widths=[5.5, 2.4, 2.0, 2.6, 3.4], size=8.5)
    caption(doc, "Tabla 68. Electricidad consumida por el equipo de cómputo.")
    para(doc,
         "La potencia media es un supuesto: 100 W para la PC de escritorio con su monitor, cuyo "
         "procesador tiene 35 W de diseño térmico y la tarjeta gráfica 53 W, y 45 W para una "
         "laptop de gama media. El kWh se cobró al precio del consumo intermedio de la tarifa 1, "
         "%s más IVA, porque las horas del proyecto se suman al consumo que el hogar ya tiene."
         % mxn(M.KWH_MXN, 3))
    meses, por_int, total = M.internet()
    table(doc, ["Concepto", "Valor"],
          [["Plan de referencia", "Telmex Infinitum, sólo internet: %s al mes"
            % mxn(M.INTERNET_MXN_MES)],
           ["Parte asignada al proyecto", "15 de 168 horas semanales: %.1f %%"
            % (100 * M.FRACCION_INTERNET)],
           ["Meses con trabajo", "%.2f (36 semanas)" % meses],
           ["Costo por integrante", mxn(por_int, 2)],
           ["**Total de los tres integrantes**", "**%s**" % mxn(total, 2)]],
          widths=[6.0, 9.9], size=9)
    caption(doc, "Tabla 69. Parte del servicio de internet asignada al proyecto.")
    para(doc,
         "El internet de cada integrante es un gasto fijo del hogar que existiría sin el "
         "proyecto. Se le asigna la parte de la semana que ocupan las horas del proyecto para "
         "que el presupuesto refleje el uso, no porque el proyecto haya contratado el servicio.")


def _personal(doc):
    h2(doc, "26.8 Trabajo del equipo")
    para(doc,
         "El equipo no registró sus horas, y el repositorio no sirve para reconstruirlas: los "
         "cambios se concentran en pocos días y agrupan trabajo de varias semanas. El esfuerzo "
         "se estimó con un supuesto declarado, que el equipo mantiene: **%d horas por semana por "
         "integrante**, sin contar julio y agosto. El valor de la hora sale del ingreso promedio "
         "de quienes egresan de desarrollo de software en México, %s pesos al mes (IMCO, 2025, "
         "como se citó en MIT Sloan Management Review México, 2025), entre 173.3 horas "
         "mensuales (40 horas a la semana por 52 semanas entre 12 meses): %.2f pesos, que se "
         "redondean a %d. No incluye cuotas patronales ni prestaciones, así que es un piso. Es "
         "costo de oportunidad: lo que el equipo dejó de ganar, no un pago."
         % (M.HORAS_SEMANA, num(M.SUELDO_REF), M.SUELDO_REF / (40 * 52 / 12),
            M.TARIFA_MXN_HORA))
    filas = []
    for periodo, act, sem in M.PERIODOS:
        h = sem * M.HORAS_SEMANA
        filas.append([periodo, act, str(sem), num(h), num(h * 3), mxn(h * 3 * M.TARIFA_MXN_HORA)])
    hp, total = M.personal_total()
    filas.append(["**Total**", "", "**%d**" % sum(s for _, _, s in M.PERIODOS),
                  "**%s**" % num(M.horas_por_integrante()), "**%s**" % num(hp),
                  "**%s**" % mxn(total)])
    table(doc, ["Periodo", "Actividad", "Semanas", "Horas por integrante", "Horas-persona",
                "Valor (MXN)"], filas, widths=[3.4, 4.3, 1.8, 2.1, 2.0, 2.3], size=8)
    caption(doc, "Tabla 70. Esfuerzo y valor del trabajo del equipo.")
    para(doc,
         "Cada integrante aporta %s horas, que valen %s. A partir de esta versión el equipo "
         "registra sus horas en una bitácora para comparar lo estimado con lo real (sección "
         "25.8)." % (num(M.horas_por_integrante()), mxn(M.horas_por_integrante() * M.TARIFA_MXN_HORA)))


def _campo(doc):
    h2(doc, "26.9 Trabajo de campo")
    table(doc, ["Actividad", "Medio", "Costo (MXN)"],
          [["Encuesta A a personal médico (n = 26)", "Google Forms, en línea", "$0"],
           ["Encuesta B a población general (n = 30)", "Google Forms, en línea", "$0"],
           ["Encuesta C a personal médico (n = 6)", "Google Forms, en línea", "$0"],
           ["Entrevista estructurada (sección 21)", "Sin traslado ni pago al informante", "$0"],
           ["Entrevista abierta (sección 22)", "Sin traslado ni pago a la informante", "$0"],
           ["Fotografías reales de electrocardiogramas", "Tomadas con la aplicación en el "
                                                        "hospital, sin costo adicional", "$0"],
           ["Validación con el aplicativo (19 al 30 de octubre)", "Cuentas en el sistema "
                                                                  "desplegado; su gasto ya "
                                                                  "está en la nube", "$0"]],
          widths=[6.5, 6.9, 2.5], size=8.5)
    caption(doc, "Tabla 71. Costo del trabajo de campo.")
    para(doc,
         "El trabajo de campo no generó gastos: las encuestas se aplicaron en línea, las "
         "entrevistas no requirieron traslados ni pagos, y no hubo impresiones ni papelería.")


# --------------------------------------------------------------------------
def _monto(lo, hi):
    return mxn(lo, 2) if abs(lo - hi) < 0.5 else "%s a %s" % (mxn(lo, 2), mxn(hi, 2))


def _consolidado(doc):
    h2(doc, "26.10 Presupuesto consolidado")
    rubros = M.resumen()
    t_lo, t_hi = M.costo_total()
    res = M.reserva_mxn()
    filas = []
    for rubro, quien, lo, hi in rubros:
        filas.append([rubro, quien, _monto(lo, hi),
                      "%.2f %%" % (100 * lo / t_lo) if lo > 0 else "—"])
    filas.append(["**Costo total del proyecto**", "", "**%s**" % _monto(t_lo, t_hi), "**100 %**"])
    filas.append(["Reserva para la nube", "Un mes de pago por uso", mxn(res, 2), "—"])
    filas.append(["**Presupuesto total con reserva**", "", "**%s**" % _monto(t_lo + res, t_hi + res),
                  ""])
    table(doc, ["Rubro", "Quién lo cubre", "Monto (MXN)", "Parte del costo"], filas,
          widths=[4.5, 4.6, 4.4, 2.4], size=8.5)
    caption(doc, "Tabla 72. Presupuesto consolidado hasta la presentación.")
    cl, el, it, des = M.desembolso()
    eq = sum(f[5] for f in M.equipo())
    n_lo, n_hi = M.nube_hasta_presentacion()
    _, per = M.personal_total()
    table(doc, ["Quién lo cubre", "Incluye", "Monto (MXN)", "Parte del costo"],
          [["El equipo, en efectivo", "Claude Pro, electricidad e internet", mxn(des, 2),
            "%.2f %%" % (100 * des / t_lo)],
           ["Microsoft, con el crédito de Azure for Students", "Consumo de la nube",
            _monto(n_lo * M.TIPO_CAMBIO, n_hi * M.TIPO_CAMBIO),
            "%.2f %%" % (100 * n_lo * M.TIPO_CAMBIO / t_lo)],
           ["El equipo, en especie", "Desgaste del equipo de cómputo", mxn(eq, 2),
            "%.2f %%" % (100 * eq / t_lo)],
           ["El equipo, con su tiempo", "Trabajo valuado como costo de oportunidad", mxn(per, 2),
            "%.2f %%" % (100 * per / t_lo)]],
          widths=[4.6, 5.0, 4.0, 2.3], size=9)
    caption(doc, "Tabla 73. El costo del proyecto según quién lo cubre.")
    para(doc,
         "El proyecto cuesta %s pesos hasta la presentación, y el equipo desembolsa %s: %s de "
         "Claude Pro, %s de electricidad y %s de internet. La nube no le cuesta nada mientras "
         "dure el crédito. El trabajo del equipo es el %.1f %% del costo; el gasto en efectivo, "
         "el %.1f %%. Si el crédito se agotara antes o el sistema debiera seguir en línea, la "
         "reserva cubre un mes de pago por uso."
         % (_monto(t_lo, t_hi).replace("$", ""), mxn(des, 2), mxn(cl, 2), mxn(el, 2), mxn(it, 2),
            100 * per / t_lo, 100 * des / t_lo))


def _calendario(doc):
    h2(doc, "26.11 Calendario de gastos por mes")
    filas, tot = [], [0.0] * 6
    for mes, cl, nube, el, it, des, per in M.calendario():
        filas.append([mes, mxn(cl, 2), mxn(nube, 2), mxn(el, 2), mxn(it, 2), mxn(des, 2),
                      mxn(per, 0)])
        for i, v in enumerate((cl, nube, el, it, des, per)):
            tot[i] += v
    filas.append(["**Total**"] + ["**%s**" % mxn(v, 2 if i < 5 else 0) for i, v in enumerate(tot)])
    table(doc, ["Mes", "Claude Pro", "Nube (la cubre el crédito)", "Electricidad", "Internet",
                "Desembolso del mes", "Trabajo del equipo"], filas,
          widths=[2.1, 2.0, 2.5, 2.0, 1.9, 2.3, 3.1], size=7.5)
    caption(doc, "Tabla 74. Calendario de gastos por mes, de enero a noviembre de 2026.")
    para(doc,
         "La nube de septiembre es real, la de octubre es real hasta el día 4 y proyectada "
         "después, y la de noviembre llega hasta el día 18. La electricidad, el internet y el "
         "trabajo se reparten según los días de trabajo de cada mes; julio y agosto casi no "
         "tienen, por la pausa del proyecto, pero en esos meses sí se pagó Claude Pro.")


def _control(doc):
    h2(doc, "26.12 Control del gasto")
    media = M.proyeccion_credito()["media"]["diario"]
    octubre = sum(x for f, x in M.gasto_diario().items() if f.month == 10)
    dia_90 = M.CORTE.day + int((0.9 * 30 - octubre) // media) + 1
    para(doc,
         "Azure tiene configurado el presupuesto «presupuesto-cardiodetect», de 30 dólares al "
         "mes, con alertas al 50 y al 90 %% y al 100 %% del gasto previsto. El gasto real, de "
         "unos %s dólares al mes, lo rebasa: en octubre llegará al 90 %% hacia el día %d y la "
         "alerta dejará de servir como aviso. Se propone subirlo a 45 dólares, para que avise "
         "sólo si el gasto se sale de lo normal. Diego Baca, responsable de la vigilancia del "
         "crédito (sección 25.5), registra cada lunes el saldo del portal de patrocinios de "
         "Azure, y al cierre de cada mes se descarga el detalle de uso a la carpeta de datos de "
         "costos para recalcular esta sección."
         % (usd(M.mensual_real()[0], 0), dia_90))
    note(doc,
         "Esta sección sustituye a las secciones 25.8, 25.9 y 25.10 de la versión 2.7. Las "
         "cifras de la nube cambian poco: el gasto mensual real baja de 41 a 40 dólares al "
         "descontar la concesión de Container Apps, y el crédito alcanza hasta el %s o el %s. "
         "Lo que se agrega es la suscripción de Claude Pro, la depreciación del equipo, la "
         "electricidad, el internet y el calendario mensual."
         % (fecha(M.proyeccion_credito()["alto"]["agotado"]),
            fecha(M.proyeccion_credito()["media"]["agotado"])))
