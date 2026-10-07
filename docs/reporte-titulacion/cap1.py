# -*- coding: utf-8 -*-
"""Capítulo I. Contextualización de la problemática.

Las cifras de costos salen de docs/proyecto-doc/costos/modelo.py (las mismas del Project Charter).
"""
import os
import sys

from doclib import h1, h2, h3, lista, p, tabla

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proyecto-doc",
                                "costos"))
import modelo as M  # noqa: E402


def build(doc):
    h1(doc, "Capítulo I. Contextualización de la problemática")
    planteamiento(doc)
    objetivos(doc)
    hipotesis(doc)
    viabilidad(doc)


def planteamiento(doc):
    h2(doc, "1.1 Planteamiento del problema")
    p(doc, "La situación que dio origen al proyecto se observó en la práctica clínica cotidiana. "
      "A un paciente se le toma un electrocardiograma en una clínica o en un servicio de "
      "urgencias; el equipo imprime la hoja y el trazado espera a que un médico lo lea. Si el "
      "médico que lo recibe no tiene práctica en electrocardiografía, o si hay muchos estudios "
      "en espera, la lectura se retrasa o se equivoca. El paciente, por su parte, sale con "
      "indicaciones en papel que con frecuencia olvida o extravía.")
    p(doc, "El equipo contrastó esa percepción con quienes la viven. En enero y septiembre de "
      "2026 aplicó una encuesta a 26 médicos (encuesta A). La mitad (50.0 %) respondió que la "
      "lectura manual de un ECG de rutina le resta tiempo de atención directa con el paciente. El "
      "61.5 % no usa ningún software para los expedientes de sus pacientes cardiológicos. El "
      "69.2 % dijo recibir siempre o con frecuencia a pacientes que olvidaron su historial o "
      "sus estudios previos, y el 57.7 % señaló la falta de apego al tratamiento como causa "
      "principal de recaídas. Un médico en formación en cardiología, entrevistado el 8 de "
      "septiembre de 2026, declaró interpretar entre 10 y 30 estudios por semana, todos recibidos "
      "en papel.")
    p(doc, "El problema tiene tres dimensiones. La **primera es diagnóstica**: la lectura depende "
      "de la experiencia del médico y los especialistas son pocos. La precisión mediana de la "
      "interpretación es de 54 % y ni los cardiólogos pasan de 75 % (Cook et al., 2020). La "
      "**segunda es tecnológica**: los electrocardiógrafos de muchas clínicas sólo imprimen, y "
      "las herramientas de análisis automático que se integran a un expediente necesitan la "
      "señal digital del equipo. La **tercera es de seguimiento**: una vez fuera del consultorio "
      "el paciente no tiene un canal digital para sus estudios, sus recetas y sus citas.")
    p(doc, "De ahí se formuló la pregunta que guió el desarrollo: ¿es posible construir un "
      "sistema que, a partir de la fotografía de un electrocardiograma impreso, reconstruya la "
      "señal, proponga un prediagnóstico que el médico pueda entender y verificar, y lo integre "
      "a un expediente y a un canal con el paciente, con un costo que una institución pueda "
      "pagar y sin sustituir el juicio del médico?")
    p(doc, "Al empezar el proyecto el equipo supuso que el problema principal era la demora. Las "
      "entrevistas mostraron que también pesa el error de interpretación: en la encuesta C, tres "
      "de seis médicos eligieron el error como el problema que la herramienta resuelve mejor, y "
      "dos la demora. Ambas propuestas de valor se conservaron: la cola de riesgo ataca la "
      "demora y la explicación de cada propuesta ataca el error.")


def objetivos(doc):
    h2(doc, "1.2 Objetivos")
    h3(doc, "1.2.1 Objetivo general")
    p(doc, "Desarrollar e implantar en la nube un sistema de apoyo al diagnóstico cardiológico "
      "que lea la fotografía de un electrocardiograma impreso de doce derivaciones, reconstruya "
      "la señal en unidades físicas, mida los intervalos y ejes del estudio, proponga una de "
      "cuatro clases diagnósticas con su probabilidad y las zonas del trazado que la motivaron, "
      "y someta esa propuesta a la validación del médico antes de que llegue al paciente, "
      "integrado con el expediente, las recetas y un canal de comunicación entre ambos.")
    h3(doc, "1.2.2 Objetivos específicos")
    p(doc, "Los objetivos específicos se fijaron por componente y cada uno tiene una forma "
      "concreta de verificarse:")
    lista(doc, [
        "Construir un lector de fotografías que ubique el papel milimétrico, las filas de trazo, "
        "el formato de la hoja y el pulso de calibración, y que rechace las imágenes que no son "
        "un electrocardiograma. Verificación: fotografías reales y hojas sintéticas con "
        "respuesta conocida.",
        "Entrenar un clasificador XGBoost en cuatro clases (infarto agudo, latido anormal, "
        "historial de infarto y normal) con una exactitud de al menos 0.85 en validación cruzada "
        "y una sensibilidad de al menos 0.95 para el infarto agudo.",
        "Medir sobre la señal reconstruida la frecuencia ventricular, los intervalos PR, QRS y "
        "QT, el QTc y los ejes P, QRS y T, y compararlos con lo que imprime el electrocardiógrafo.",
        "Desarrollar una API REST con base de datos relacional que orqueste el flujo, guarde las "
        "imágenes y aplique control de acceso por rol y autenticación en dos pasos.",
        "Desarrollar un panel web para el médico con la cola de riesgo, el estudio con su "
        "explicación, la validación, el expediente, las citas, las recetas con firma y los "
        "mensajes.",
        "Desarrollar una aplicación Android para el paciente que capture el estudio con la "
        "cámara y muestre sus resultados validados, recetas y citas.",
        "Desplegar los componentes en Microsoft Azure con tiempo de respuesta de la inferencia "
        "menor a 5 segundos en procesador común.",
    ], numerada=True)


def hipotesis(doc):
    h2(doc, "1.3 Planteamiento para hipótesis o supuestos")
    p(doc, "El proyecto partió de cuatro hipótesis. Cada una se formuló de modo que un resultado "
      "del capítulo IV pudiera confirmarla o refutarla.")
    tabla(doc, "Hipótesis del proyecto y forma de contrastarlas",
          ["Clave", "Hipótesis", "Indicador y criterio"],
          [["H1", "La señal reconstruida de una fotografía conserva la información diagnóstica "
                  "necesaria para clasificar en cuatro clases.",
            "Exactitud en validación cruzada ≥ 0.85 y sensibilidad para infarto agudo ≥ 0.95."],
           ["H2", "El modelo aprende la morfología clínica del trazado y no rasgos del proceso de "
                  "adquisición (tamaño de la imagen, escala, márgenes).",
            "Un modelo entrenado sólo con rasgos de calibración rinde al azar; uno entrenado sólo "
            "con morfología rinde igual que el completo (diferencia ≤ 0.02)."],
           ["H3", "Guiarse por el papel milimétrico permite rechazar lo que no es un "
                  "electrocardiograma sin rechazar los estudios legítimos.",
            "Todas las imágenes que no son ECG rechazadas; la mayoría de las hojas reales leídas "
            "con las derivaciones en su lugar."],
           ["H4", "Las mediciones sobre la fotografía se acercan a las que imprime el equipo.",
            "Frecuencia dentro de ±5 lpm y QRS dentro de ±20 ms frente a lo impreso."]],
          [1.3, 7.2, 8.0])
    p(doc, "Además, el diseño descansó en supuestos que no se podían probar dentro del proyecto "
      "y que se registraron como tales. Se supuso que el médico está dispuesto a validar cada "
      "propuesta con su nombre, lo que apoyó el 56.0 % de la encuesta A. Se supuso que el "
      "paciente puede tomar una fotografía de calidad aceptable con un teléfono de gama media. Y "
      "se supuso que las cuatro clases del conjunto de datos son un punto de partida útil; esta "
      "última suposición la cuestionó el médico entrevistado, que pidió añadir taquiarritmias, "
      "bradiarritmias y alteraciones de la conducción antes de un piloto con pacientes.")


def viabilidad(doc):
    h2(doc, "1.4 Estudio de viabilidad del proyecto o prototipo")
    p(doc, "El estudio de viabilidad responde si el proyecto se podía llevar a cabo con éxito. "
      "Se organizó en los tres puntos que pide la guía: oportunidades y costos, límites y "
      "factores que lo afectan, y hoja de ruta. A los costos de operación se añadió el "
      "presupuesto completo del proyecto, con lo que efectivamente se gastó.")
    h3(doc, "1.4.1 Oportunidades, mercado y costos")
    p(doc, "El nicho que ninguna de las herramientas revisadas atiende es el de la clínica o el "
      "hospital que imprime sus electrocardiogramas y quiere que ese estudio entre a un "
      "expediente con una lectura de apoyo. El cliente natural es el hospital privado, que paga "
      "la herramienta y cobra el estudio al paciente. Un ECG cuesta en México entre 300 y 500 "
      "pesos (Doctoralia, s.f.). La vía para llegar a ese cliente es una suscripción por "
      "hospital, porque el costo del sistema es casi todo fijo.")
    p(doc, "El equipo calculó el costo mensual de la infraestructura que opera en Azure a precio "
      "de lista, es decir, sin los servicios gratuitos de la suscripción de estudiante, que un "
      "hospital no tendría. Usó la lista pública de precios de la región México Central "
      "(Microsoft, 2026b) y un tipo de cambio de %.1f pesos por dólar. El mínimo supone los "
      "contenedores en reposo con la actividad medida en septiembre; el máximo, actividad "
      "continua." % M.TIPO_CAMBIO)
    lo, hi = M.lista_total()
    filas = [[c, conf, _n(a, 2), _n(b, 2)] for c, conf, _, a, b in M.lista_mensual()]
    filas += [["**Total mensual**", "", "**%s**" % _n(lo, 2), "**%s**" % _n(hi, 2)],
              ["**Total en pesos**", "", "**%s**" % _n(lo * M.TIPO_CAMBIO),
               "**%s**" % _n(hi * M.TIPO_CAMBIO)]]
    tabla(doc, "Costo mensual de la infraestructura en Azure a precio de lista",
          ["Componente", "Configuración", "Mínimo (USD)", "Máximo (USD)"], filas,
          [4.0, 6.5, 3.0, 3.0],
          nota="Precios de Microsoft (2026b), región México Central, consultados el 5 de octubre "
               "de 2026. La concesión gratuita de Container Apps (Microsoft, 2026c) se consume a "
               "la tarifa de reposo en el mínimo y a la de actividad en el máximo.")
    sem = M.costo_semanal_mxn()
    p(doc, "El costo marginal de analizar un estudio es despreciable, porque un segundo de "
      "procesador activo cuesta 0.000026 dólares. Por eso el costo por estudio depende del "
      "volumen. Con el de un solo médico (entre 25 y 30 estudios por semana, el volumen que "
      "declaró el médico entrevistado) la herramienta costaría entre %s y %s pesos por semana, "
      "de %d a %d pesos por estudio. Con el de un hospital, el costo cae por debajo del 2 %% de "
      "lo que el hospital cobra por el estudio."
      % (_n(sem[0]), _n(sem[1]), round(M.costo_por_estudio(130)[0]),
         round(M.costo_por_estudio(108)[1])))
    filas = []
    for etiqueta, a, b in (("120 (un médico)", 130, 108), ("500", 500, 500),
                           ("1 000", 1000, 1000), ("2 000", 2000, 2000)):
        e = (M.costo_por_estudio(a)[0], M.costo_por_estudio(b)[1])
        filas.append([etiqueta, "%s a %s" % (_n(e[0], 1), _n(e[1], 1)),
                      "%s %% a %s %%" % (_n(100 * e[0] / 300, 1), _n(100 * e[1] / 300, 1))])
    tabla(doc, "Costo por estudio según el volumen mensual",
          ["Estudios al mes", "Costo por estudio (MXN)", "Parte de un cobro de 300 pesos"],
          filas, [4.5, 6.0, 6.0])
    p(doc, "La conclusión es que la herramienta no conviene a un médico que la pague de su "
      "bolsillo y sí a un hospital que concentre cientos de estudios al mes. Faltan en el "
      "cálculo el soporte, la alta disponibilidad, la certificación sanitaria y el margen "
      "comercial, y el tiempo que la herramienta ahorra al médico es un supuesto que el "
      "proyecto no midió.")

    presupuesto(doc)

    h3(doc, "1.4.3 Límites, capacidades y factores que afectan al proyecto")
    p(doc, "El equipo tenía tres integrantes con formación en desarrollo de software, sin "
      "formación clínica y sin acceso a un hospital para obtener datos propios. Esas "
      "condiciones fijaron los límites: el modelo se entrenaría con un conjunto de datos público, "
      "la validación clínica se haría con encuestas y entrevistas, y el sistema se presentaría "
      "como prototipo académico y no como dispositivo médico. La tabla siguiente resume los "
      "factores que podían afectar el resultado y lo que se hizo con cada uno.")
    tabla(doc, "Factores positivos y negativos y respuesta del equipo",
          ["Factor", "Efecto", "Respuesta"],
          [["Conjunto de datos público de 928 imágenes etiquetadas", "Positivo",
            "Permitió entrenar y evaluar sin datos de pacientes propios."],
           ["Las 928 imágenes son sólo 490 electrocardiogramas distintos (30 de infarto agudo)",
            "Negativo", "Evaluación repetida sin copias; la sensibilidad del infarto quedó como "
                        "el pendiente principal del modelo."],
           ["Servicios de nube con crédito para estudiantes", "Positivo",
            "Despliegue real en Azure sin inversión inicial."],
           ["Bibliotecas abiertas maduras (OpenCV, NeuroKit2, XGBoost, React)", "Positivo",
            "Menos código propio en lo que no era el aporte del proyecto."],
           ["Un solo hospital y un solo formato en el conjunto de datos", "Negativo",
            "Lector guiado por el papel, banco de hojas sintéticas y prueba con fotografías "
            "reales de otro equipo."],
           ["Sin formación clínica en el equipo", "Negativo",
            "Encuestas, dos entrevistas y validación humana obligatoria."],
           ["Norma NOM-024-SSA3-2012 exige firma electrónica avanzada", "Negativo",
            "Firma simple con segunda contraseña, declarada como limitación."],
           ["Un solo desarrollador programó la mayor parte del código", "Negativo",
            "Contratos primero, pruebas automatizadas e integración continua."]],
          [6.0, 2.3, 8.2])

    h3(doc, "1.4.4 Hoja de ruta")
    p(doc, "La hoja de ruta ordenó el trabajo por dependencias. Primero se fijaron los contratos, "
      "porque de ellos dependía que cada componente avanzara sin esperar a los demás. Después "
      "se construyó la inteligencia artificial, que era la ruta crítica, seguida de la API y "
      "del panel web. La aplicación móvil avanzó en paralelo cuando la API quedó estable. Al "
      "final se desplegó en Azure y se hicieron las pruebas con usuarios y con fotografías "
      "reales. El capítulo III detalla el cronograma con las fechas en que cada etapa se "
      "cumplió.")
    tabla(doc, "Hoja de ruta del proyecto",
          ["Etapa", "Qué se debía lograr", "Condición para avanzar"],
          [["1. Planeación", "Problema validado con médicos; alcance y requerimientos",
            "Encuesta A aplicada; Project Charter aprobado"],
           ["2. Contratos", "Esquema de datos, API REST (OpenAPI) y contrato de la IA congelados",
            "Contratos revisados por el equipo"],
           ["3. Inteligencia artificial", "Lectura de la imagen, características y clasificador",
            "Exactitud y sensibilidad por encima de la meta"],
           ["4. Backend y web", "Flujo completo: subir, predecir, validar, recetar",
            "Pruebas de integración en verde"],
           ["5. Aplicación móvil", "Captura con cámara, resultados, recetas y citas",
            "APK instalado en un teléfono real"],
           ["6. Despliegue", "Los cuatro componentes en Azure con base de datos y almacenamiento",
            "Verificación sin sesión y de punta a punta"],
           ["7. Validación", "Encuestas, entrevistas y fotografías reales",
            "Resultados documentados y cambios aplicados"]],
          [3.5, 7.5, 5.5])


def _n(x, dec=0):
    return "{:,.{d}f}".format(x, d=dec).replace(",", " ")


def _m(x, dec=2):
    return ("−$" if x < 0 else "$") + _n(abs(x), dec)


def _f(d):
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
             "septiembre", "octubre", "noviembre", "diciembre"]
    return "%d de %s" % (d.day, meses[d.month - 1])


def presupuesto(doc):
    h3(doc, "1.4.2 Presupuesto y gastos del proyecto")
    p(doc, "El presupuesto cubre del 12 de enero al 18 de noviembre de 2026, día de la "
      "presentación. Separa lo que el equipo paga en efectivo, lo que otros aportan sin cobrar "
      "(el crédito de Azure y los equipos de los integrantes) y el valor del trabajo del equipo. "
      "El gasto de la nube es real: sale del detalle de uso que Azure registra por día, recurso "
      "y medidor, descargado el 5 de octubre. Los datos y el programa que hace las cuentas están "
      "en la carpeta docs/proyecto-doc/costos del repositorio, y el Project Charter (sección 26) "
      "trae el mismo cálculo con más tablas.")
    tabla(doc, "Criterios y fuentes del presupuesto",
          ["Concepto", "Valor usado", "Fuente"],
          [["Tipo de cambio", "%.1f pesos por dólar, fijo" % M.TIPO_CAMBIO, "Supuesto del proyecto"],
           ["Corte del gasto real", "4 de octubre de 2026", "Detalle de uso de Azure"],
           ["Precios de Azure", "México Central, 5 de octubre de 2026", "Microsoft (2026b)"],
           ["Horas de trabajo", "%d por semana por integrante, sin julio ni agosto" % M.HORAS_SEMANA,
            "Supuesto del equipo"],
           ["Valor de una hora", "$%d (24 063 pesos al mes entre 173.3 horas)" % M.TARIFA_MXN_HORA,
            "IMCO (2025), citado en MIT Sloan Management Review México (2025)"],
           ["Depreciación", "30 % anual (computadoras) y 10 % (teléfono)",
            "Ley del Impuesto sobre la Renta, art. 34 (Cámara de Diputados, 2024)"],
           ["Estación de trabajo", "$%s de valor de reposición" % _n(M.LAPTOP_REF_MXN),
            "HP 255R G10, Ryzen 5, 16 GB (HP, 2026)"],
           ["Teléfono de pruebas", "$%s" % _n(M.TELEFONO_MXN), "Galaxy M35 5G (Xataka México, 2024)"],
           ["Electricidad", "$%.3f por kWh más IVA" % M.KWH_MXN, "CFE, tarifa 1 (UnoTV, 2026)"],
           ["Internet", "$%d al mes" % M.INTERNET_MXN_MES, "Telmex Infinitum (El Imparcial, 2026)"],
           ["Claude Pro", "%d dólares al mes más IVA" % M.CLAUDE_USD_MES, "Anthropic (2026)"]],
          [3.6, 6.0, 6.9], tam=8.5)

    p(doc, "Del %s al %s la suscripción de Azure gastó %s dólares. La tabla los reparte "
      "por recurso; el detalle por medidor está en el Charter."
      % (_f(M.DESPLIEGUE), _f(M.CORTE), _n(M.gasto_total(), 2)))
    rec = {}
    for r, med, uni, cant, precio, costo, lista, dias in M.gasto_por_recurso_y_medidor():
        a = rec.setdefault(r, [0.0, []])
        a[0] += costo
        if costo > 0.005:
            a[1].append("%s %s" % (med.replace("Standard ", ""), _n(costo, 2)))
    desc = {"ca-cardio-ia": "Servicio de IA: 1 vCPU y 2 GiB, una réplica en reposo",
            "ca-cardio-back": "Backend: 0.5 vCPU y 1 GiB, una réplica en reposo",
            "ca-cardio-front": "Frontend: escala a cero; sólo actividad",
            "crcardiodetect2026": "Registro de imágenes, cuota diaria",
            "psql-cardiodetect": "PostgreSQL B1ms: medidor gratuito; una hora de B2s el 13 de "
                                 "septiembre",
            "stcardiodetect2026": "Blob Storage: almacenamiento gratuito; operaciones",
            "workspace-rgcardiodetectkhoz": "Log Analytics: menos de 5 GB gratuitos"}
    filas = [[r, desc.get(r, ""), _n(a[0], 4 if 0 < a[0] < 0.01 else 2)]
             for r, a in sorted(rec.items(), key=lambda x: -x[1][0])]
    filas.append(["**Total**", "", "**%s**" % _n(M.gasto_total(), 2)])
    tabla(doc, "Gasto real de Azure por recurso, del %s al %s de 2026" % (_f(M.DESPLIEGUE),
                                                                         _f(M.CORTE)),
          ["Recurso", "Qué se cobró", "Costo (USD)"], filas, [4.3, 9.4, 2.8], tam=8.5)
    media, lo_d, hi_d = M.diario_estable()
    pc = M.proyeccion_credito()
    p(doc, "Con el sistema estable el gasto fue de %s a %s dólares diarios. La concesión "
      "gratuita de Container Apps cubre cada mes un día y medio de los dos contenedores, así "
      "que el gasto mensual real es de unos %s dólares. El crédito de 100 dólares de Azure for "
      "Students (Microsoft, 2026a) alcanza hasta el %s o el %s, según el gasto diario: el día de "
      "la presentación quedarán entre %s y %s dólares."
      % (_n(lo_d, 2), _n(hi_d, 2), _n(M.mensual_real()[0]), _f(pc["alto"]["agotado"]),
         _f(pc["media"]["agotado"]), _n(pc["alto"]["saldo_presentacion"]),
         _n(pc["media"]["saldo_presentacion"])))

    usd_cl, mxn_cl = M.claude_total()
    p(doc, "El único servicio de software que se pagó es Claude Pro, el asistente con el que se "
      "programó y se redactó buena parte del proyecto: %d dólares al mes más IVA, de junio a "
      "noviembre, %s dólares (%s). GitHub, Expo, Google Forms, Docker, Android Studio, Python, "
      "Node.js y PostgreSQL se usaron en planes gratuitos o con licencias abiertas; GitHub "
      "Actions consumió %d de los %s minutos mensuales que incluye la cuenta gratuita. No se "
      "pagó la cuenta de Google Play (25 dólares) ni la de Apple (99 dólares al año), porque el "
      "APK se instala directo y no hay versión para iPhone."
      % (M.CLAUDE_USD_MES, _n(usd_cl, 2), _m(mxn_cl), M.ACTIONS_MIN_SEP, _n(M.ACTIONS_MIN_GRATIS)))

    p(doc, "Cada integrante trabajó con su propio equipo, así que se carga "
      "el desgaste que corresponde a las horas del proyecto. La electricidad se calculó con 100 W "
      "para la PC de escritorio y 45 W para cada laptop; del internet se asignó la parte de la "
      "semana que ocupan las horas del proyecto (15 de 168).")
    filas = []
    for eq, quien, valor, tasa, horas, dep in M.equipo():
        filas.append([eq, quien.split()[0] + " " + quien.split()[-2] if len(quien.split()) > 2
                      else quien, "%d %%" % round(tasa * 100), _n(horas), _m(dep)])
    eq_t = sum(f[5] for f in M.equipo())
    el_t = sum(f[4] for f in M.electricidad())
    meses, _, it_t = M.internet()
    filas.append(["Electricidad: %s kWh a $%.3f más IVA" % (_n(sum(f[3] for f in M.electricidad()), 1),
                                                           M.KWH_MXN), "Los tres", "", "", _m(el_t)])
    filas.append(["Internet: %.1f %% de $%d al mes durante %.1f meses"
                  % (100 * M.FRACCION_INTERNET, M.INTERNET_MXN_MES, meses), "Los tres", "", "",
                  _m(it_t)])
    tabla(doc, "Depreciación del equipo y costos indirectos",
          ["Concepto", "Integrante", "Tasa", "Horas", "Monto (MXN)"], filas,
          [7.2, 3.6, 1.5, 1.6, 2.6], tam=8.5)

    hp, per = M.personal_total()
    p(doc, "Con %d horas por semana por integrante durante %d semanas, "
      "el equipo aportó %s horas-persona, que a %d pesos la hora valen %s. Es costo de "
      "oportunidad: lo que el equipo dejó de ganar, no un pago. El trabajo de campo no generó "
      "gastos: las encuestas fueron en línea y las entrevistas no requirieron traslados."
      % (M.HORAS_SEMANA, sum(s for _, _, s in M.PERIODOS), _n(hp), M.TARIFA_MXN_HORA, _m(per, 0)))

    t_lo, t_hi = M.costo_total()
    res = M.reserva_mxn()
    filas = []
    for rubro, quien, a, b in M.resumen():
        monto = _m(a) if abs(a - b) < 0.5 else "%s a %s" % (_m(a), _m(b))
        filas.append([rubro, quien, monto, "%.2f %%" % (100 * a / t_lo) if a > 0 else "—"])
    filas.append(["**Costo total del proyecto**", "",
                  "**%s a %s**" % (_m(t_lo), _m(t_hi)), "**100 %**"])
    filas.append(["Reserva", "Un mes de nube a pago por uso", _m(res), "—"])
    filas.append(["**Presupuesto con reserva**", "",
                  "**%s a %s**" % (_m(t_lo + res), _m(t_hi + res)), ""])
    tabla(doc, "Presupuesto consolidado hasta la presentación",
          ["Rubro", "Quién lo cubre", "Monto (MXN)", "Parte"], filas, [4.4, 5.0, 4.8, 2.3],
          tam=8.5)
    cl, el, it, des = M.desembolso()
    p(doc, "El equipo desembolsa %s hasta la presentación: %s de Claude Pro, %s de electricidad y "
      "%s de internet, el %.1f %% del costo. La nube la cubre el crédito y el trabajo del equipo "
      "es el %.1f %%. El gasto en efectivo se reparte por mes así:"
      % (_m(des), _m(cl), _m(el), _m(it), 100 * des / t_lo, 100 * per / t_lo))
    filas, tot = [], [0.0] * 5
    for mes, c, nube, e, n, d, pr in M.calendario():
        filas.append([mes, _m(c), _m(nube), _m(e + n), _m(d)])
        for i, v in enumerate((c, nube, e + n, d)):
            tot[i] += v
    filas.append(["**Total**"] + ["**%s**" % _m(v) for v in tot[:4]])
    tabla(doc, "Calendario de gastos por mes, de enero a noviembre de 2026",
          ["Mes", "Claude Pro", "Nube (la cubre el crédito)", "Electricidad e internet",
           "Desembolso del mes"], filas, [3.0, 3.0, 3.8, 3.5, 3.2], tam=8.5,
          nota="La nube de octubre es real hasta el día 4 y proyectada después; la de noviembre "
               "llega al día 18.")
