# -*- coding: utf-8 -*-
"""Capítulo I. Contextualización de la problemática."""
from doclib import h1, h2, h3, lista, p, tabla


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
      "factores que lo afectan, y hoja de ruta.")
    h3(doc, "1.4.1 Oportunidades, mercado y costos")
    p(doc, "El nicho que ninguna de las herramientas revisadas atiende es el de la clínica o el "
      "hospital que imprime sus electrocardiogramas y quiere que ese estudio entre a un "
      "expediente con una lectura de apoyo. El cliente natural es el hospital privado, que paga "
      "la herramienta y cobra el estudio al paciente. Un ECG cuesta en México entre 300 y 500 "
      "pesos (Doctoralia, s.f.). La vía para llegar a ese cliente es una suscripción por "
      "hospital, porque el costo del sistema es casi todo fijo.")
    p(doc, "El equipo calculó el costo de la infraestructura que opera en Azure con la lista "
      "pública de precios de la región México Central (Microsoft, 2026) y un tipo de cambio de "
      "18.5 pesos por dólar. El intervalo va de un mes con los contenedores casi siempre en "
      "reposo a uno con actividad continua.")
    tabla(doc, "Costo mensual de la infraestructura desplegada en Azure",
          ["Componente", "Configuración", "Mínimo (USD)", "Máximo (USD)"],
          [["Servicio de IA", "Contenedor de 1 vCPU y 2 GiB, una réplica", "23.65", "84.10"],
           ["Backend", "Contenedor de 0.5 vCPU y 1 GiB, una réplica", "11.83", "42.05"],
           ["Frontend", "Contenedor de 0.25 vCPU; se apaga sin tráfico", "0.50", "2.00"],
           ["Concesión gratuita", "180 000 vCPU-s y 360 000 GiB-s al mes", "−5.76", "−5.76"],
           ["Base de datos", "PostgreSQL flexible B1ms, 32 GB", "17.70", "17.70"],
           ["Registro de imágenes", "Container Registry básico", "5.07", "5.07"],
           ["Almacenamiento y registros", "Blob Storage y Log Analytics (estimado)", "3.00", "5.00"],
           ["**Total mensual**", "", "**56**", "**150**"],
           ["**Total en pesos**", "", "**1 036**", "**2 778**"]],
          [4.0, 6.5, 3.0, 3.0],
          nota="Precios de Microsoft (2026), región México Central, consultados el 21 de "
               "septiembre de 2026.")
    p(doc, "El costo marginal de analizar un estudio es despreciable, porque un segundo de "
      "procesador activo cuesta 0.000026 dólares. Por eso el costo por estudio depende del "
      "volumen. Con el de un solo médico (entre 25 y 30 estudios por semana, el volumen que "
      "declaró el médico entrevistado) la herramienta costaría entre 8 y 26 pesos por estudio. "
      "Con el de un hospital, el costo cae por debajo del 2 % de lo que el hospital cobra por "
      "el estudio.")
    tabla(doc, "Costo por estudio según el volumen mensual",
          ["Estudios al mes", "Costo por estudio (MXN)", "Parte de un cobro de 300 pesos"],
          [["120 (un médico)", "8.0 a 25.7", "2.7 % a 8.6 %"],
           ["500", "2.1 a 5.6", "0.7 % a 1.9 %"],
           ["1 000", "1.0 a 2.8", "0.3 % a 0.9 %"],
           ["2 000", "0.5 a 1.4", "0.2 % a 0.5 %"]],
          [4.5, 6.0, 6.0])
    p(doc, "La conclusión es que la herramienta no conviene a un médico que la pague de su "
      "bolsillo y sí a un hospital que concentre cientos de estudios al mes. Faltan en el "
      "cálculo el soporte, la alta disponibilidad, la certificación sanitaria y el margen "
      "comercial, y el tiempo que la herramienta ahorra al médico es un supuesto que el "
      "proyecto no midió.")

    h3(doc, "1.4.2 Límites, capacidades y factores que afectan al proyecto")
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

    h3(doc, "1.4.3 Hoja de ruta")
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
