# -*- coding: utf-8 -*-
"""Modelo de costos de CardioDetect: una sola fuente para las cifras de gastos de todos los documentos.

Lo usan el Project Charter (secciones 24 y 26), el Reporte de titulación (sección 1.4) y el
Enmaquetado (sección 15.7). Cada cifra sale de un dato medido o de un supuesto declarado aquí, con su
fuente. Para actualizar: volver a descargar el detalle de uso de Azure a `datos/azure_uso_diario.csv`
(ver README.md) y correr `python modelo.py`, que imprime el resumen para revisarlo.

Convenciones: montos en dólares (USD) o pesos (MXN) según el nombre; un mes de nube = 730 horas
(2 628 000 s), como en la lista de precios de Azure; tipo de cambio fijo y declarado.
"""
import csv
import datetime as dt
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(AQUI, "datos")

# --------------------------------------------------------------------------
# Supuestos generales
# --------------------------------------------------------------------------
TIPO_CAMBIO = 18.5            # MXN por USD, supuesto fijo del proyecto (Charter, sección 24.1)
IVA = 0.16
CORTE = dt.date(2026, 10, 4)  # último día completo del detalle de uso descargado
DESPLIEGUE = dt.date(2026, 9, 12)
PRESENTACION = dt.date(2026, 11, 18)
CREDITO_USD = 100.0           # Azure for Students (Microsoft, 2026a)
SEG_MES = 730 * 3600          # 2 628 000 s
DIAS_MES = 730 / 24           # 30.4167
ESTABLE = (dt.date(2026, 9, 15), dt.date(2026, 9, 30))  # días con el sistema completo y estable

# --------------------------------------------------------------------------
# Precios de lista de Azure, región México Central (Retail Prices API, consulta del 5/10/2026)
# --------------------------------------------------------------------------
P = {
    "vcpu_activo": 0.000026,     # USD por vCPU-segundo, Container Apps consumo
    "vcpu_reposo": 0.000003,
    "mem_activo": 0.000003,      # USD por GiB-segundo
    "mem_reposo": 0.000003,
    "peticiones_millon": 0.44,
    "acr_basic_dia": 0.1666,     # Container Registry Basic, incluye 10 GB
    "pg_b1ms_hora": 0.0187,      # PostgreSQL flexible, B1ms (1 vCore, 2 GiB)
    "pg_b2s_hora": 0.0748,
    "pg_gb_mes": 0.1265,         # almacenamiento aprovisionado
    "pg_respaldo_gb_mes": 0.1045,  # sólo lo que exceda el 100 % del almacenamiento aprovisionado
    "blob_gb_mes": 0.02288,      # Blob Storage Hot LRS
    "blob_escritura_10k": 0.055,
    "blob_lectura_10k": 0.0044,
    "logs_gb": 2.53,             # Log Analytics, después de 5 GB gratis al mes
    "salida_gb": 0.08,           # transferencia a internet, después de 100 GB gratis al mes
}
# Concesión gratuita mensual de Container Apps por suscripción (Microsoft Learn, facturación de ACA)
GRATIS_VCPU_S = 180_000
GRATIS_GIB_S = 360_000
GRATIS_PETICIONES = 2_000_000

# Configuración desplegada (az containerapp show, 5/10/2026)
APPS = [
    # nombre, vCPU, GiB, réplicas mín., réplicas máx., descripción
    ("ca-cardio-ia", 1.0, 2.0, 1, 1, "Servicio de IA (FastAPI), ingreso interno"),
    ("ca-cardio-back", 0.5, 1.0, 1, 1, "Backend (Node/Express), ingreso público"),
    ("ca-cardio-front", 0.25, 0.5, 0, 2, "Frontend (nginx), ingreso público, escala a cero"),
]
PG = {"sku": "B1ms (Burstable, 1 vCore, 2 GiB)", "version": "16", "almacenamiento_gb": 32,
      "iops": 120, "respaldo_dias": 7, "usado_gb": 4.42, "respaldo_usado_gb": 4.77}
BLOB = {"sku": "StorageV2, Standard LRS, nivel Hot", "usado_mb": 40.6, "blobs": 112}
ACR = {"sku": "Basic", "usado_gb": 2.43, "incluido_gb": 10}


# --------------------------------------------------------------------------
# Gasto real medido
# --------------------------------------------------------------------------
def _uso():
    with open(os.path.join(DATOS, "azure_uso_diario.csv"), encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    for r in filas:
        r["fecha"] = dt.date.fromisoformat(r["fecha"])
        for k in ("cantidad", "precio_unitario_usd", "costo_usd", "costo_lista_usd"):
            r[k] = float(r[k])
    return [r for r in filas if r["fecha"] <= CORTE]


USO = _uso()


def gasto_total(hasta=CORTE):
    return sum(r["costo_usd"] for r in USO if r["fecha"] <= hasta)


def gasto_diario():
    d = {}
    for r in USO:
        d[r["fecha"]] = d.get(r["fecha"], 0) + r["costo_usd"]
    return dict(sorted(d.items()))


def gasto_por_servicio():
    d = {}
    for r in USO:
        d[r["servicio"]] = d.get(r["servicio"], 0) + r["costo_usd"]
    return d


def gasto_por_recurso_y_medidor():
    """[(recurso, medidor, unidad, cantidad, precio, costo, costo_lista, días)]"""
    d = {}
    for r in USO:
        k = (r["recurso"], r["medidor"], r["unidad"])
        a = d.setdefault(k, [0.0, r["precio_unitario_usd"], 0.0, 0.0, set()])
        a[0] += r["cantidad"]
        a[2] += r["costo_usd"]
        a[3] += r["costo_lista_usd"]
        a[4].add(r["fecha"])
    return [(k[0], k[1], k[2], a[0], a[1], a[2], a[3], len(a[4])) for k, a in sorted(d.items())]


def diario_estable():
    d = gasto_diario()
    v = [x for f, x in d.items() if ESTABLE[0] <= f <= ESTABLE[1]]
    return sum(v) / len(v), min(v), max(v)


def valor_concesion(activo=False):
    """Valor de la concesión gratuita mensual de Container Apps. Con réplicas en reposo se consume
    a la tarifa de reposo; con actividad continua, a la de actividad."""
    pv = P["vcpu_activo"] if activo else P["vcpu_reposo"]
    pm = P["mem_activo"] if activo else P["mem_reposo"]
    return GRATIS_VCPU_S * pv + GRATIS_GIB_S * pm


def mensual_real():
    """Gasto mensual real proyectado: día estable por 30.42 días, menos la concesión del mes."""
    media, lo, hi = diario_estable()
    return media * DIAS_MES - valor_concesion(), lo * DIAS_MES - valor_concesion(), \
        hi * DIAS_MES - valor_concesion()


def proyeccion_credito():
    """Desde el día siguiente al corte, con el gasto diario estable medio y máximo; la concesión
    de Container Apps se repone el día 1 de cada mes. Devuelve, por escenario: fecha en que se
    agota el crédito, gasto acumulado y saldo el día de la presentación."""
    media, _, hi = diario_estable()
    out = {}
    for nombre, diario in (("media", media), ("alto", hi)):
        acum = gasto_total()
        dia = CORTE + dt.timedelta(days=1)
        en_presentacion = agotado = None
        while agotado is None or en_presentacion is None:
            acum += diario - (valor_concesion() if dia.day == 1 else 0)
            if dia == PRESENTACION:
                en_presentacion = acum
            if acum >= CREDITO_USD and agotado is None:
                agotado = dia
            dia += dt.timedelta(days=1)
        out[nombre] = {"diario": diario, "agotado": agotado, "gastado_presentacion": en_presentacion,
                       "saldo_presentacion": CREDITO_USD - en_presentacion}
    return out


# --------------------------------------------------------------------------
# Precio de lista mensual, sin los servicios gratuitos de la suscripción de estudiante
# --------------------------------------------------------------------------
def lista_mensual():
    """Filas (componente, configuración, cálculo, mínimo, máximo) en USD por mes de 730 h.
    Mínimo: réplicas en reposo con la actividad medida. Máximo: actividad continua."""
    dias_medidos = (CORTE - ESTABLE[0]).days + 1
    activo = {}
    for r in USO:
        if r["fecha"] >= ESTABLE[0] and "Active" in r["medidor"]:
            activo[r["recurso"]] = activo.get(r["recurso"], 0) + r["costo_usd"]
    filas = []
    for nombre, cpu, gib, mn, mx, desc in APPS:
        act = activo.get(nombre, 0) / dias_medidos * DIAS_MES
        if mn:
            minimo = mn * SEG_MES * (cpu * P["vcpu_reposo"] + gib * P["mem_reposo"]) + act
            calc = ("%d réplica: %.2f vCPU y %.1f GiB en reposo todo el mes, más la actividad "
                    "medida" % (mn, cpu, gib))
        else:
            minimo = act
            calc = "Sólo la actividad medida; sin tráfico se apaga"
        maximo = mx * SEG_MES * (cpu * P["vcpu_activo"] + gib * P["mem_activo"]) if mn else \
            SEG_MES * (cpu * P["vcpu_activo"] + gib * P["mem_activo"]) * 0.1
        filas.append([desc.split(" (")[0], "%s: %.2f vCPU, %.1f GiB, réplicas %d a %d"
                      % (nombre, cpu, gib, mn, mx), calc, minimo, maximo])
    filas[-1][4] = 2 * SEG_MES * (0.25 * P["vcpu_activo"] + 0.5 * P["mem_activo"]) * 0.1
    filas[-1][2] += "; máximo: dos réplicas activas el 10 % del mes"
    filas.append(["Concesión gratuita de Container Apps", "180 000 vCPU-s y 360 000 GiB-s al mes",
                  "Se consume en reposo (mínimo) o en actividad (máximo)",
                  -valor_concesion(False), -valor_concesion(True)])
    pg = 730 * P["pg_b1ms_hora"] + PG["almacenamiento_gb"] * P["pg_gb_mes"]
    filas.append(["Base de datos", "PostgreSQL flexible %s, %d GB" % (PG["sku"].split(" (")[0],
                  PG["almacenamiento_gb"]), "730 h × 0.0187 + 32 GB × 0.1265", pg, pg])
    acr = DIAS_MES * P["acr_basic_dia"]
    filas.append(["Registro de imágenes", "Container Registry Basic (10 GB incluidos; usa %.1f)"
                  % ACR["usado_gb"], "30.42 días × 0.1666", acr, acr])
    otros_min = (BLOB["usado_mb"] / 1024 * P["blob_gb_mes"]
                 + sum(r["costo_lista_usd"] for r in USO if r["servicio"] in ("Log Analytics", "Storage")
                       and r["fecha"] >= ESTABLE[0]) / dias_medidos * DIAS_MES)
    filas.append(["Almacenamiento, registros y red", "Blob Storage Hot LRS, Log Analytics y salida "
                  "a internet", "Volumen medido; holgura de 5 USD en el máximo", otros_min, 5.0])
    return filas


def lista_total():
    f = lista_mensual()
    return sum(x[3] for x in f), sum(x[4] for x in f)


# --------------------------------------------------------------------------
# Costo por estudio (Charter, sección 24)
# --------------------------------------------------------------------------
SEMANAS_MES = 4.33


def costo_por_estudio(estudios_mes):
    lo, hi = lista_total()
    return lo * TIPO_CAMBIO / estudios_mes, hi * TIPO_CAMBIO / estudios_mes


def costo_semanal_mxn():
    lo, hi = lista_total()
    return lo * TIPO_CAMBIO / SEMANAS_MES, hi * TIPO_CAMBIO / SEMANAS_MES


# --------------------------------------------------------------------------
# Software y servicios
# --------------------------------------------------------------------------
CLAUDE_USD_MES = 20.0          # Claude Pro, pago mensual (Anthropic, 2026); precios sin impuestos
CLAUDE_MESES = ["junio", "julio", "agosto", "septiembre", "octubre", "noviembre"]
# Primer uso registrado: commits del 6 de junio de 2026 con coautoría de Claude en el repositorio.


def claude_total():
    usd = CLAUDE_USD_MES * (1 + IVA) * len(CLAUDE_MESES)
    return usd, usd * TIPO_CAMBIO


ACTIONS_MIN_SEP = 124           # minutos facturables de GitHub Actions en septiembre (API de GitHub)
ACTIONS_MIN_GRATIS = 2000       # cuenta Free, repositorio privado

SOFTWARE = [
    # herramienta, uso en el proyecto, plan, costo mensual (texto), costo total MXN
    ("Claude Pro (Anthropic)", "Asistente de programación y redacción (Claude Code)",
     "Pro, pago mensual", "20 USD + IVA", None),
    ("GitHub", "Repositorio privado, releases del APK e integración continua",
     "Free; Actions con 2 000 min/mes", "0 (124 min usados en septiembre)", 0),
    ("Microsoft Azure", "Nube del sistema desplegado", "Azure for Students", "Ver nube", 0),
    ("Expo y EAS", "Herramientas de la app móvil", "Gratuito; el APK se compila en local",
     "0", 0),
    ("Google Forms y Google Drive", "Encuestas A, B y C; distribución del APK", "Gratuito", "0", 0),
    ("Docker Desktop", "Imágenes de contenedor y entorno local", "Personal (uso educativo)", "0", 0),
    ("Android Studio y JDK", "Compilación del APK", "Gratuito", "0", 0),
    ("Python, Node.js, PostgreSQL y bibliotecas", "Todo el código", "Licencias abiertas "
     "(MIT, BSD, Apache 2.0, PostgreSQL)", "0", 0),
    ("Microsoft Word", "Generación de los documentos .docx y PDF", "Licencia sin cargo para el "
     "equipo", "0", 0),
    ("Obsidian y NotebookLM", "Notas de la tesina y estudio de los documentos", "Gratuito", "0", 0),
]

NO_EJERCIDOS = [
    ("Publicación en Google Play", "25 USD, pago único (Google, s.f.)", 25 * TIPO_CAMBIO,
     "El APK se instala directo"),
    ("Cuenta de desarrollador de Apple", "99 USD al año", 99 * TIPO_CAMBIO,
     "No hay versión para iPhone"),
    ("Dominio propio", "Se usa el dominio que asigna Azure", 0, "El certificado HTTPS lo da Azure"),
    ("EAS Build en la nube (Expo)", "Plan gratuito con cola; se compiló en local", 0, ""),
]

# --------------------------------------------------------------------------
# Equipo (aportación en especie, valuada por depreciación de uso)
# --------------------------------------------------------------------------
LAPTOP_REF_MXN = 11_299  # HP 255R G10, Ryzen 5, 16 GB; precio regular en HP Tienda México, 5/10/2026
TELEFONO_MXN = 3_499     # Samsung Galaxy M35 5G, 128 GB (Xataka México, 2024)
TASA_COMPUTO = 0.30      # LISR, art. 34, fracc. VII
TASA_TELEFONO = 0.10     # LISR, art. 34, fracc. X, inciso e)
HORAS_USO_ANUAL = 40 * 52  # uso de referencia de un equipo: 40 h a la semana
HORAS_TELEFONO = 20        # pruebas de la app en el teléfono, 12 sep a 18 nov (supuesto)

# --------------------------------------------------------------------------
# Personal (costo de oportunidad) — supuesto del Charter, sección 26
# --------------------------------------------------------------------------
INTEGRANTES = ["Diego Alejandro Elizalde Ortiz", "Diego Baca Bravo", "Roman Armando Cruz Melendrez"]
HORAS_SEMANA = 15
TARIFA_MXN_HORA = 139    # 24 063 MXN al mes (IMCO, 2025) / (40 h × 52 / 12)
SUELDO_REF = 24_063
PERIODOS = [
    ("12 de enero al 5 de julio", "Planeación, diseño, IA y primera plataforma", 25),
    ("6 de julio al 30 de agosto", "Pausa con poca actividad registrada", 0),
    ("31 de agosto al 27 de septiembre", "Desarrollo, despliegue y documentos", 4),
    ("28 de septiembre al 18 de noviembre", "Validación con usuarios y cierre", 7),
]


def horas_por_integrante():
    return sum(s for _, _, s in PERIODOS) * HORAS_SEMANA


def personal_total():
    hp = horas_por_integrante() * len(INTEGRANTES)
    return hp, hp * TARIFA_MXN_HORA


def equipo():
    """Filas (equipo, a quién, valor de referencia, tasa, horas de uso, depreciación MXN)."""
    h = horas_por_integrante()
    por_hora = LAPTOP_REF_MXN * TASA_COMPUTO / HORAS_USO_ANUAL
    filas = [
        ("PC de escritorio: AMD Athlon 220GE, 16 GB de RAM, Radeon RX 6400",
         INTEGRANTES[0], LAPTOP_REF_MXN, TASA_COMPUTO, h, por_hora * h),
        ("Laptop de gama media (equipo de referencia)", INTEGRANTES[1], LAPTOP_REF_MXN,
         TASA_COMPUTO, h, por_hora * h),
        ("Laptop de gama media (equipo de referencia)", INTEGRANTES[2], LAPTOP_REF_MXN,
         TASA_COMPUTO, h, por_hora * h),
        ("Teléfono Samsung Galaxy M35 5G (pruebas de la app)", INTEGRANTES[0], TELEFONO_MXN,
         TASA_TELEFONO, HORAS_TELEFONO, TELEFONO_MXN * TASA_TELEFONO / HORAS_USO_ANUAL * HORAS_TELEFONO),
    ]
    return filas


# --------------------------------------------------------------------------
# Costos indirectos asignados: electricidad e internet
# --------------------------------------------------------------------------
KWH_MXN = 1.369          # CFE tarifa 1, consumo intermedio, junio de 2026, sin IVA (UnoTV, 2026)
POTENCIA_W = {INTEGRANTES[0]: 100, INTEGRANTES[1]: 45, INTEGRANTES[2]: 45}
INTERNET_MXN_MES = 349   # Telmex Infinitum, sólo internet (El Imparcial, 2026)
FRACCION_INTERNET = HORAS_SEMANA / 168


def electricidad():
    h = horas_por_integrante()
    filas = []
    for n in INTEGRANTES:
        kwh = POTENCIA_W[n] * h / 1000
        filas.append((n, POTENCIA_W[n], h, kwh, kwh * KWH_MXN * (1 + IVA)))
    return filas


def meses_activos():
    return sum(s for _, _, s in PERIODOS) * 7 / DIAS_MES


def internet():
    m = meses_activos()
    por_integrante = INTERNET_MXN_MES * FRACCION_INTERNET * m
    return m, por_integrante, por_integrante * len(INTEGRANTES)


# --------------------------------------------------------------------------
# Nube hasta la presentación y resumen
# --------------------------------------------------------------------------
def nube_hasta_presentacion():
    pc = proyeccion_credito()
    return pc["media"]["gastado_presentacion"], pc["alto"]["gastado_presentacion"]


def reserva_mxn():
    return round(mensual_real()[0]) * TIPO_CAMBIO


def resumen():
    """Rubros de costo en MXN hasta la presentación: (rubro, quién lo cubre, mínimo, máximo).
    El consumo de la nube es un costo aunque lo pague el crédito; la reserva va aparte."""
    n_lo, n_hi = nube_hasta_presentacion()
    _, claude = claude_total()
    eq = sum(f[5] for f in equipo())
    el = sum(f[4] for f in electricidad())
    _, _, it = internet()
    _, per = personal_total()
    return [
        ("Trabajo del equipo", "Costo de oportunidad del equipo", per, per),
        ("Suscripción Claude Pro", "Desembolso del equipo", claude, claude),
        ("Nube Azure (consumo)", "Crédito de Azure for Students", n_lo * TIPO_CAMBIO,
         n_hi * TIPO_CAMBIO),
        ("Depreciación del equipo", "Aportación en especie del equipo", eq, eq),
        ("Electricidad", "Desembolso del equipo", el, el),
        ("Internet (parte asignada)", "Desembolso del equipo", it, it),
        ("Otros servicios de software", "Planes gratuitos", 0, 0),
        ("Trabajo de campo", "Sin gasto", 0, 0),
    ]


def costo_total():
    r = resumen()
    return sum(x[2] for x in r), sum(x[3] for x in r)


def desembolso():
    """Lo que el equipo paga en efectivo: Claude, electricidad e internet (sin la reserva)."""
    _, claude = claude_total()
    el = sum(f[4] for f in electricidad())
    _, _, it = internet()
    return claude, el, it, claude + el + it


# Días de trabajo del equipo (sección 25.6): todo el periodo salvo la pausa de julio y agosto.
TRAMOS_ACTIVOS = [(dt.date(2026, 1, 12), dt.date(2026, 7, 5)), (dt.date(2026, 8, 31), PRESENTACION)]
MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre",
         "Octubre", "Noviembre"]


def dias_activos_por_mes():
    d = {}
    for ini, fin in TRAMOS_ACTIVOS:
        x = ini
        while x <= fin:
            d[x.month] = d.get(x.month, 0) + 1
            x += dt.timedelta(days=1)
    return d


def nube_por_mes_usd():
    """Septiembre real; octubre real hasta el corte y proyectado; noviembre proyectado al 18."""
    media = proyeccion_credito()["media"]["diario"]
    d = gasto_diario()
    sep = sum(x for f, x in d.items() if f.month == 9)
    octubre = sum(x for f, x in d.items() if f.month == 10) + (31 - CORTE.day) * media
    noviembre = PRESENTACION.day * media - valor_concesion()
    return {9: sep, 10: octubre, 11: noviembre}


def calendario():
    """Filas por mes, en MXN: (mes, Claude, nube cubierta por el crédito, electricidad, internet,
    desembolso del mes, personal). Electricidad, internet y personal se reparten según los días
    de trabajo de cada mes."""
    claude_mes = CLAUDE_USD_MES * (1 + IVA) * TIPO_CAMBIO
    dias = dias_activos_por_mes()
    total_dias = sum(dias.values())
    el = sum(f[4] for f in electricidad())
    _, _, it = internet()
    _, per = personal_total()
    nube = nube_por_mes_usd()
    filas = []
    for i, nombre in enumerate(MESES, start=1):
        frac = dias.get(i, 0) / total_dias
        c = claude_mes if 6 <= i <= 11 else 0
        e, n = el * frac, it * frac
        filas.append((nombre, c, nube.get(i, 0) * TIPO_CAMBIO, e, n, c + e + n, per * frac))
    return filas


def gasto_semanal():
    """[(lunes, domingo, días con cargo, gasto USD)] por semana de lunes a domingo."""
    sem = {}
    for f, x in gasto_diario().items():
        lunes = f - dt.timedelta(days=f.weekday())
        a = sem.setdefault(lunes, [0, 0.0])
        a[0] += 1
        a[1] += x
    return [(l, l + dt.timedelta(days=6), a[0], a[1]) for l, a in sorted(sem.items())]


def reporte():
    """Imprime todas las cifras para revisarlas."""
    print("Gasto real al corte (%s): %.2f USD" % (CORTE, gasto_total()))
    for k, v in sorted(gasto_por_servicio().items(), key=lambda x: -x[1]):
        print("  %-32s %8.4f" % (k, v))
    m, lo, hi = diario_estable()
    print("Diario estable: media %.3f, mín %.3f, máx %.3f" % (m, lo, hi))
    print("Concesión ACA: reposo %.2f, actividad %.2f" % (valor_concesion(), valor_concesion(True)))
    print("Mensual real: %.2f (%.2f a %.2f)" % mensual_real())
    for k, v in proyeccion_credito().items():
        print("Crédito %s: diario %.3f agotado %s gastado al 18-nov %.2f saldo %.2f"
              % (k, v["diario"], v["agotado"], v["gastado_presentacion"], v["saldo_presentacion"]))
    print("Precio de lista mensual:")
    for f in lista_mensual():
        print("  %-36s %8.2f %8.2f" % (f[0], f[3], f[4]))
    print("  total %.2f a %.2f USD" % lista_total())
    print("Semana (MXN): %.0f a %.0f" % costo_semanal_mxn())
    for v in (108, 120, 130, 500, 1000, 2000):
        print("  %4d estudios/mes: %.2f a %.2f MXN por estudio" % ((v,) + costo_por_estudio(v)))
    print("Claude: %.2f USD = %.2f MXN" % claude_total())
    for f in equipo():
        print("Equipo: %-55s %6d h %8.2f" % (f[0][:55], f[4], f[5]))
    for f in electricidad():
        print("Luz: %-32s %3d W %4d h %6.1f kWh %7.2f" % f)
    print("Internet: %.2f meses, %.2f por integrante, %.2f total" % internet())
    print("Personal: %d h-p, %.0f MXN" % personal_total())
    print("Nube hasta presentación: %.2f a %.2f USD" % nube_hasta_presentacion())
    print("Reserva: %.0f MXN" % reserva_mxn())
    for r in resumen():
        print("  %-30s %-34s %12.2f %12.2f" % r)
    print("  COSTO TOTAL %.2f a %.2f; con reserva %.2f a %.2f"
          % (costo_total() + tuple(x + reserva_mxn() for x in costo_total())))
    print("Desembolso: Claude %.2f, luz %.2f, internet %.2f, total %.2f" % desembolso())
    for c in calendario():
        print("  %-10s claude %7.2f nube %7.2f luz %6.2f internet %6.2f desembolso %7.2f personal %9.2f" % c)
    for s in gasto_semanal():
        print("  semana %s a %s: %d días, %.2f USD" % s)


if __name__ == "__main__":
    reporte()
