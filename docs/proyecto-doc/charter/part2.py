# -*- coding: utf-8 -*-
"""Descripcion, negocio, impacto, alineacion, alcance, limites, objetivos, requerimientos."""
import os
import sys

from charter_lib import (bullets, caption, h1, h2, h3, note, para, table)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "costos"))
import modelo as M  # noqa: E402


def build(doc):
    _descripcion(doc)
    _necesidad(doc)
    _impacto(doc)
    _alineacion(doc)
    _alcance(doc)
    _limites(doc)
    _objetivos(doc)
    _requerimientos(doc)


def _descripcion(doc):
    h1(doc, "6. Descripción General del Proyecto")
    para(doc,
         "CardioDetect consiste en el diseño, desarrollo e implementación de una plataforma "
         "de software integral basada en una arquitectura cliente-servidor, orientada a "
         "proporcionar soporte clínico avanzado en el área de cardiología. El sistema "
         "facilita la evaluación diagnóstica y el seguimiento de electrocardiogramas a partir "
         "de imágenes fotográficas capturadas desde dispositivos móviles, integrando como "
         "núcleo analítico un pipeline híbrido por capas combinado con un clasificador "
         "supervisado. Todo el ecosistema opera bajo el paradigma de validación humana "
         "(Human-in-the-Loop), asegurando que la tecnología potencie la capacidad resolutiva "
         "del médico sin reemplazar su juicio clínico.")
    para(doc,
         "La plataforma se compone de cuatro módulos interconectados de forma segura:")

    h2(doc, "6.1 Aplicación móvil para pacientes")
    para(doc,
         "Constituye la interfaz orientada al usuario final. Su función principal es "
         "democratizar el acceso al triaje cardiológico permitiendo al paciente registrar su "
         "perfil y capturar o subir fotografías de sus estudios de ECG impresos en papel. "
         "Asimismo, actúa como canal digital centralizado donde el paciente recibe y "
         "visualiza sus recetas médicas electrónicas, consultando el nombre del fármaco, las "
         "dosis exactas, la frecuencia, la vía de administración y las indicaciones "
         "complementarias dictadas por su especialista. La aplicación se limita a la captura y "
         "carga de la imagen: todo el procesamiento ocurre en el servidor, lo que garantiza "
         "consistencia y permite actualizar el modelo sin republicar la aplicación.")
    para(doc,
         "La aplicación se construyó con **React Native y Expo (TypeScript)** y se distribuye "
         "como APK de Android; la versión 1.4.0 está publicada en el repositorio. La foto se "
         "toma con un escáner de documentos que detecta y recorta la hoja. Además, el paciente "
         "solicita citas, escribe a su médico y recibe avisos. No ve el prediagnóstico de la "
         "IA: recibe el resultado cuando el médico lo valida y, si el estudio parece de riesgo "
         "alto, un aviso a pantalla completa con las precauciones que debe tomar. La versión "
         "nativa en Kotlin, prevista originalmente, quedó como trabajo posterior (secciones 15 "
         "y 17).")

    h2(doc, "6.2 Plataforma web para médicos y flujo de recetas (NOM-024-SSA3-2012)")
    para(doc,
         "Diseñada como una Single Page Application en React, esta interfaz funciona como el "
         "panel de control clínico y administrativo del especialista. A través de ella el "
         "cardiólogo gestiona sus expedientes y visualiza tanto la imagen original del ECG "
         "enviada por el paciente como la predicción generada por el modelo, con las regiones "
         "anómalas resaltadas. El módulo incorpora un motor de prescripción que permite emitir "
         "recetas médicas electrónicas tomando como referencia la NOM-024-SSA3-2012. El sistema "
         "exige una firma electrónica simple, que es una segunda contraseña exclusiva para "
         "firmar documentos, y obliga al llenado estructurado de la receta mediante catálogos "
         "oficiales de medicamentos, dosis y vías de administración, evitando el texto libre. "
         "La norma pide firma electrónica avanzada del profesional de la salud (numeral "
         "6.6.2), que el prototipo académico no implementa.")
    para(doc,
         "Además del flujo de validación y de recetas, la plataforma tiene un panel con la "
         "cola de estudios ordenada por riesgo, alertas en tiempo real cuando llega un estudio "
         "de riesgo alto, calendario de citas, mensajes con el paciente, un expediente con "
         "notas y archivos, la transferencia y el acceso compartido de pacientes entre médicos, "
         "y un panel de administración desde el que se da de alta al personal médico.")

    h2(doc, "6.3 Módulo de inteligencia artificial (lector y clasificador en Python)")
    para(doc,
         "El componente analítico sustituye a las redes convolucionales monolíticas y a las "
         "arquitecturas Transformer de gran escala —descartadas en una iteración previa por su "
         "costo computacional y su baja interpretabilidad— por un lector de fotografías con "
         "visión por computadora clásica, seguido de un clasificador supervisado. Desde el 24 "
         "de septiembre el servicio usa un lector nuevo, que reemplazó al pipeline de nueve "
         "capas construido en junio. Opera de la siguiente manera:")
    bullets(doc, [
        "**Cuadrícula.** Busca el papel milimétrico por autocorrelación de bloques de la "
        "imagen. Si no lo encuentra, rechaza la foto; así se descartan rostros, capturas de "
        "pantalla y otras imágenes que no son un electrocardiograma.",
        "**Filas de trazo y formato.** Sigue cada fila de trazo con programación dinámica "
        "(algoritmo de Viterbi) y reconoce el formato por el número de filas: 3×4 con hasta "
        "tres tiras de ritmo o 6×2 con hasta dos. Una fila partida por un doblez toma los "
        "extremos de la fila completa más cercana; si ninguna está completa, pide otra foto.",
        "**Calibración física.** Mide la ganancia con el pulso de calibración, que puede "
        "imprimirse a 10, 5, 20 o 2.5 mm/mV, y convierte el trazo a milivoltios y segundos "
        "sin depender del tamaño ni de la resolución de la imagen. El electrocardiógrafo del "
        "hospital donde se tomaron las fotografías reales imprime a 2.5 mm/mV.",
        "**Mediciones.** Calcula frecuencia cardiaca, PR, QRS, QT, QTc y los ejes P, QRS y T, "
        "los mismos valores que un electrocardiógrafo imprime en el encabezado del reporte.",
        "**Características clínicas.** Con NeuroKit2 extrae 23 características por cada una "
        "de las 13 señales (12 derivaciones y la tira de ritmo), 299 en total: frecuencia, "
        "variabilidad RR, intervalos, amplitudes, desnivel del segmento ST y entropía, entre "
        "otras.",
        "**Compuertas de validez.** En cada paso el servicio revisa la entrada y, cuando algo "
        "no cuadra, responde con el motivo en lugar de una predicción: sin cuadrícula, filas "
        "cortadas, formato desconocido, menos de 12 derivaciones, sin latidos medibles o "
        "amplitud fuera de rango fisiológico.",
        "**Clasificador supervisado.** Un modelo XGBoost entrenado con pesos balanceados por "
        "clase devuelve la clasificación preliminar en cuatro categorías —Infarto de "
        "Miocardio, Latidos Anormales, Historial de Infarto y Normal— y la confianza de cada "
        "una. El modelo desplegado es la versión 1.2.0.",
        "**Localizador de anomalías.** En cada una de las 12 derivaciones compara cuatro "
        "medidas (desnivel ST y amplitudes de R, T y QRS) con la media y la desviación "
        "estándar de la población normal del conjunto de datos. Cuando una medida se aleja "
        "tres desviaciones o más, la reporta con su valor y el recuadro de la derivación "
        "sobre la foto original, para que el médico vea dónde mirar.",
    ])
    para(doc,
         "Gracias a este enfoque, el médico recibe un prediagnóstico claro, explicable y "
         "trazable que debe evaluar, autorizar o corregir antes de emitir una decisión "
         "clínica definitiva.")

    h2(doc, "6.4 Backend, infraestructura en la nube y ciberseguridad")
    para(doc,
         "Toda la orquestación de la plataforma —lógica de negocio, interconexión con la base "
         "de datos relacional y comunicación entre las interfaces móvil, web e IA— está "
         "centralizada en una **API REST desarrollada en Node.js con Express y TypeScript**, "
         "que implementa el contrato OpenAPI congelado del proyecto. El microservicio de IA se "
         "expone como un endpoint HTTP independiente construido con FastAPI y se comunica con "
         "el backend mediante peticiones autenticadas. La persistencia se realiza en "
         "PostgreSQL y las imágenes de ECG se almacenan en Blob Storage, fuera de la base de "
         "datos, recuperables únicamente mediante enlaces firmados de vigencia corta ligados al "
         "estudio correspondiente. Los tres servicios corren en Azure Container Apps, en la "
         "región México Central; el de IA no tiene acceso público y sólo lo alcanza el "
         "backend por la red interna del entorno.")
    para(doc,
         "Dado que el sistema maneja datos personales sensibles e intercambia recetas "
         "médicas, se adopta una arquitectura de seguridad desde el diseño: control de acceso "
         "basado en roles, autenticación mediante tokens JWT con verificación en dos pasos, "
         "restricción explícita de "
         "orígenes permitidos, validación estricta de entradas y una verificación de "
         "configuración que impide arrancar en producción con secretos de desarrollo o "
         "credenciales de demostración. Toda transmisión de datos incorpora cifrado simétrico "
         "con longitudes de llave de al menos 128 bits. Es una decisión de diseño del proyecto: "
         "la NOM-024-SSA3-2012 exige mecanismos de cifrado para el intercambio de información, "
         "pero no fija la longitud de la llave.")


def _necesidad(doc):
    h1(doc, "7. Necesidad de Negocio")
    para(doc,
         "La necesidad principal es optimizar la eficiencia operativa en el flujo de "
         "diagnóstico y seguimiento cardiológico. Actualmente, clínicas y especialistas "
         "enfrentan cuellos de botella por el tiempo invertido en la revisión manual de "
         "electrocardiogramas rutinarios, lo que retrasa la identificación de afecciones "
         "críticas e impacta negativamente la capacidad de atención integral.")
    para(doc,
         "Para superarlo se requiere una solución tecnológica que funcione como sistema de "
         "triaje inteligente: una plataforma que, mediante un pipeline híbrido por capas "
         "combinado con un clasificador supervisado eficiente, filtre y resalte visualmente "
         "los casos con posibles anomalías graves. Proveer al especialista un prediagnóstico "
         "automatizado y altamente interpretable le permite priorizar los casos de mayor "
         "riesgo y reducir los tiempos de respuesta.")
    para(doc,
         "Simultáneamente, el negocio necesita modernizar la entrega de planes de tratamiento "
         "a través de un canal móvil directo. Existe una necesidad crítica de digitalizar y "
         "centralizar la emisión y recepción de recetas médicas electrónicas, permitiendo que "
         "el médico las genere desde su portal web y el paciente las consulte de forma segura "
         "en su teléfono. Para que esta transición sea comercial y legalmente viable, el "
         "sistema debe cumplir la NOM-024-SSA3-2012, que exige firma electrónica avanzada del "
         "profesional de la salud, uso de catálogos fundamentales como el Cuadro Básico y "
         "Catálogo de Medicamentos, y mecanismos de cifrado para el intercambio de "
         "información.")
    medico = (M.costo_por_estudio(130)[0], M.costo_por_estudio(108)[1])
    hospital = M.costo_por_estudio(1000)
    para(doc,
         "El valor económico se calculó en la sección 24 con el gasto real de la "
         "infraestructura. Si un solo médico absorbe todo el costo, cada estudio cuesta de %d a "
         "%d pesos; en un hospital que procese 1 000 estudios al mes baja a entre %d y %d pesos, "
         "menos del 1 %% de lo que cuesta un ECG. De ahí la propuesta de vender por hospital y "
         "no por médico (SC-20). Ese modelo no se ha contrastado con quien decide la compra en "
         "un hospital (SC-13), y ese contraste queda para después de la presentación."
         % (round(medico[0]), round(medico[1]), round(hospital[0]), round(hospital[1])))

    h2(doc, "7.1 Justificación contrastada con el trabajo de campo")
    para(doc,
         "Las dos entrevistas y las tres encuestas de las secciones 20 a 23 respaldaron unas "
         "partes de la propuesta y cuestionaron otras. La tabla registra ambas cosas para cada "
         "elemento y cómo quedó en el proyecto.")
    table(doc,
          ["Elemento de la propuesta", "Lo respalda", "Lo cuestiona", "Cómo queda"],
          [
              ["Entrada por fotografía del ECG impreso",
               "C2 (sección 21). El lector leyó 14 de 18 hojas reales de un hospital y rechazó "
               "las otras cuatro en lugar de leerlas mal.",
               "R4: la médica jubilada preferiría la señal digital del equipo (sección 22).",
               "Se mantiene. La señal digital queda como SC-15."],
              ["Cola de estudios ordenada por riesgo",
               "R1: triaje en paralelo en urgencias (sección 22). En la encuesta C, dos de seis "
               "eligieron la demora.",
               "D2 y G3: el médico en formación la usaría después de su propia lectura "
               "(sección 21).",
               "Se mantiene (SC-09). El desacuerdo sigue abierto y el modo de verificación "
               "posterior (SC-08) sigue en propuesta."],
              ["Cuatro clases diagnósticas",
               "El estudio mide frecuencia, QRS y QTc, y la cola marca riesgo alto con 130 lpm "
               "o más, 40 lpm o menos, o QTc de 500 ms o más, y riesgo medio con QRS de 120 ms "
               "o más.",
               "C1 y G2: el informante pidió taquiarritmias, bradiarritmias y alteraciones de "
               "la conducción.",
               "Se acota a las cuatro clases. Las alteraciones de frecuencia y de QRS se "
               "señalan por medición, sin nombrar el ritmo. La ampliación (SC-07) espera a los "
               "asesores."],
              ["Respuesta en menos de 5 s",
               "D3 (sección 21). El lector tarda 3.1 s de media por fotografía.", "—",
               "Respaldado (RNF-05)."],
              ["Validación médica obligatoria",
               "D6 (sección 21), R5 (sección 22). El 56.0 % validaría la propuesta de la IA.",
               "El 19.2 % no confiaría en un prediagnóstico automatizado (R-09).",
               "Respaldado; R-09 sigue vigente."],
              ["Explicación del prediagnóstico",
               "El 69.2 % valora el resaltado de anomalías y cinco de seis lo piden en la "
               "encuesta C (F4).",
               "R5: la IA no explica por qué decide.",
               "Parcial (SC-17): se muestran las mediciones por derivación."],
          ],
          widths=[3.2, 4.5, 4.0, 4.2], size=8.5)
    caption(doc, "Tabla 104. Justificación de la propuesta frente a la evidencia de campo.")
    para(doc,
         "La justificación que resiste el contraste es más estrecha que la de la versión "
         "inicial. CardioDetect apoya la lectura del ECG impreso en cuatro clases, señala por "
         "medición las alteraciones de frecuencia y de conducción, y no deja que una predicción "
         "entre al expediente sin la validación del médico. La evidencia todavía no sostiene que "
         "reduzca el tiempo de atención; eso lo mide el indicador I-1. La parte clínica descansa "
         "en dos entrevistas y en encuestas no probabilísticas, y el contraste con un "
         "cardiólogo en ejercicio (SC-12) se busca en la validación con el aplicativo.")

    h2(doc, "7.2 Indicadores de impacto")
    para(doc,
         "Cinco indicadores miden si el sistema cambia algo en la práctica. Los cuatro primeros "
         "se calculan con datos de la validación con el aplicativo y de la base de datos del "
         "sistema; el quinto, con el gasto real de Azure.")
    table(doc,
          ["Clave", "Indicador", "Cálculo", "Meta", "Fuente y momento"],
          [
              ["I-1", "Tiempo de lectura de un ECG",
               "Mediana de segundos por estudio de cada médico evaluador, con y sin el "
               "prediagnóstico, sobre estudios distintos en cada condición",
               "Menor con el prediagnóstico que sin él",
               "Cronómetro en las sesiones del 19 al 30 de octubre (SC-19)"],
              ["I-2", "Concordancia entre el médico y la IA",
               "Estudios que el médico autoriza sin corregir entre estudios validados",
               "0.85 o más, la exactitud mínima de la sección 14.3",
               "Tabla de validaciones, al cierre de la validación"],
              ["I-3", "Priorización de los casos graves",
               "Estudios que el médico confirma como infarto y que la cola había marcado en "
               "riesgo alto, entre los confirmados como infarto",
               "0.95 o más",
               "Clase final validada y riesgo recalculado con la regla de la cola"],
              ["I-4", "Tiempo hasta la validación",
               "Mediana de horas entre la carga del estudio y su validación, por nivel de "
               "riesgo", "Menor en riesgo alto que en riesgo bajo",
               "Marcas de tiempo de la base de datos"],
              ["I-5", "Costo por estudio",
               "Gasto mensual de Azure entre estudios procesados en el mes",
               "Menos de 3 pesos con 1 000 estudios al mes (1 % del cobro de un ECG)",
               "Secciones 24 y 26, cada mes"],
          ],
          widths=[1.2, 2.9, 5.0, 3.2, 3.6], size=8.5)
    caption(doc, "Tabla 105. Indicadores de impacto del proyecto.")
    para(doc,
         "No existe línea base del proceso en papel: nadie registró cuánto tardaban la lectura "
         "ni la validación antes del sistema. Por eso I-1 compara a los mismos médicos con y sin "
         "prediagnóstico dentro de la sesión, en lugar de compararlos con un dato histórico. "
         "Con la sensibilidad actual para infarto (0.60), lo esperable es que I-3 quede debajo "
         "de la meta, aunque las mediciones de frecuencia y de QTc pueden subir a riesgo alto "
         "estudios en los que la IA no ve infarto. La ventana de validación está en curso y "
         "todavía no produce mediciones. Un indicador con pocos casos se reportará como no "
         "evaluable, y uno que no mejore se reportará tal cual.")


def _impacto(doc):
    h1(doc, "8. Impacto Social")
    para(doc,
         "El desarrollo e implementación de esta plataforma tiene un impacto directo en la "
         "salud pública, especialmente al contextualizarse en la realidad del sistema de salud "
         "de México y de gran parte de América Latina. Las enfermedades cardiovasculares "
         "continúan siendo la principal causa de muerte a nivel nacional y global, y los "
         "hospitales públicos y clínicas de especialidad operan con frecuencia bajo saturación "
         "crítica, con tiempos de espera que pueden alcanzar semanas para la interpretación de "
         "un electrocardiograma. Los principales ejes de impacto son los siguientes:")

    h2(doc, "8.1 Democratización del triaje especializado")
    para(doc,
         "A diferencia de las soluciones que requieren integración con costosos "
         "electrocardiógrafos digitales, esta plataforma elimina una barrera tecnológica y "
         "económica considerable. Al permitir que un paciente con un teléfono inteligente, o "
         "un médico general en una clínica rural, capture una fotografía de un ECG impreso en "
         "papel, se acerca la capacidad de prediagnóstico de alta especialidad a sectores "
         "vulnerables. La extracción de la señal a unidades físicas reales garantiza precisión "
         "y comparabilidad entre cualquier ECG procesado.")

    h2(doc, "8.2 Reducción de la mortalidad y mitigación de secuelas clínicas")
    para(doc,
         "En emergencias cardiológicas como el infarto agudo de miocardio, la premisa médica "
         "dicta que el tiempo es músculo: la ventana para actuar es reducida. Al priorizar "
         "visualmente en el panel del médico los casos que el modelo detecta con anomalías "
         "graves, se facilita una intervención temprana. Esto reduce la mortalidad y disminuye "
         "las secuelas incapacitantes, como la insuficiencia cardíaca, mejorando la calidad de "
         "vida del paciente y aliviando la carga financiera del sistema de salud público. Por "
         "esta razón el proyecto prioriza explícitamente la **sensibilidad** del modelo sobre "
         "su precisión: es preferible una revisión adicional a un infarto no detectado.")

    h2(doc, "8.3 Prevención de errores médicos mediante recetas electrónicas seguras")
    para(doc,
         "La mala caligrafía, las dosis ambiguas o la pérdida de indicaciones en papel son "
         "causas frecuentes de errores médicos y de falta de adherencia al tratamiento. Al "
         "integrar la emisión de recetas electrónicas bajo los lineamientos de la "
         "NOM-024-SSA3-2012, el sistema obliga al médico a utilizar catálogos oficiales, "
         "eliminando ambigüedades en nombres de fármacos, vías de administración y dosis, y "
         "protegiendo al paciente de reacciones adversas.")

    h2(doc, "8.4 Empoderamiento y cultura de prevención en el paciente")
    para(doc,
         "Históricamente existe una brecha de comunicación una vez que el paciente abandona el "
         "consultorio. Al proporcionarle una aplicación donde puede visualizar de forma "
         "permanente, clara y protegida sus planes de tratamiento y recetas digitales, el "
         "paciente deja de ser un sujeto pasivo. Este canal fomenta la alfabetización en "
         "salud, incrementa la adherencia a la medicación y promueve una cultura de cuidado "
         "continuo.")


def _alineacion(doc):
    h1(doc, "9. Alineación Estratégica")
    para(doc,
         "El desarrollo de esta plataforma se alinea con las directrices de transformación "
         "digital del sector salud y con la adopción de tecnologías de la Industria 4.0 "
         "aplicadas a servicios médicos. El proyecto responde a las siguientes estrategias y "
         "tendencias nacionales y globales:")

    h2(doc, "9.1 Transformación digital en salud, telemedicina y cumplimiento normativo")
    para(doc,
         "El proyecto impulsa la transición de expedientes y seguimientos físicos hacia un "
         "ecosistema digital interoperable, proporcionando una aplicación móvil para el "
         "paciente y una plataforma web para el médico. De manera crucial, alinea sus "
         "operaciones con la política nacional de salud al integrar un motor de recetas "
         "electrónicas que toma como referencia la NOM-024-SSA3-2012: catálogos oficiales para "
         "evitar errores de prescripción, autenticación y autorización por roles, y cifrado para "
         "el intercambio seguro de datos personales. La firma electrónica avanzada que pide la "
         "norma queda fuera del prototipo (sección 11.1).")

    h2(doc, "9.2 Inteligencia artificial centrada en el humano")
    para(doc,
         "El sistema se alinea con la visión ética de la IA en la medicina moderna. En lugar "
         "de una arquitectura de gran escala, implementa un pipeline híbrido por capas que "
         "extrae la señal eléctrica en unidades físicas reales y la combina con un "
         "clasificador supervisado capaz de operar en CPU sin hardware especializado. Bajo el "
         "paradigma Human-in-the-Loop, la responsabilidad clínica y legal de la autorización o "
         "corrección permanece en manos del especialista humano.")

    h2(doc, "9.3 Arquitecturas escalables y cómputo en la nube")
    para(doc,
         "La separación de responsabilidades entre cliente móvil, cliente web, servidor de API "
         "y microservicio de IA, desplegada en su totalidad en Microsoft Azure, responde a la "
         "estrategia de crear sistemas seguros y elásticos. Los contenedores se cobran por "
         "segundo de uso y el frontend se apaga cuando no tiene tráfico; el backend y la IA "
         "corren con una réplica fija. Con esa configuración el gasto real de septiembre fue "
         "de unos 40 USD al mes (sección 26.2).")

    h2(doc, "9.4 Objetivos de Desarrollo Sostenible")
    para(doc,
         "El proyecto se vincula con dos metas de la Agenda 2030 (Organización de las Naciones "
         "Unidas, 2015). La **meta 3.4** pide reducir en un tercio, de aquí a 2030, la "
         "mortalidad prematura por enfermedades no transmisibles mediante su prevención y "
         "tratamiento; las enfermedades cardiovasculares son la primera de ellas, y CardioDetect "
         "apunta a que un infarto se lea antes y con menos errores. La **meta 9.5** pide "
         "aumentar la investigación científica y mejorar la capacidad tecnológica de los "
         "sectores industriales; el proyecto desarrolla en México un clasificador de ECG que "
         "corre en CPU, con código y evaluación documentados. Ninguna de las dos contribuciones "
         "está medida todavía: la sección 9.6 dice con qué indicador se mediría cada una.")

    h2(doc, "9.5 Programa Sectorial de Salud 2025-2030")
    para(doc,
         "El programa sectorial vigente se publicó en el Diario Oficial de la Federación el 4 de "
         "septiembre de 2025 (Secretaría de Salud, 2025) y fija seis objetivos. El proyecto toca "
         "tres de ellos. El objetivo 2 busca incrementar la capacidad resolutiva y la calidad de "
         "la atención, y su línea de acción 2.2.3 hace obligatorios en el sistema nacional de "
         "salud los protocolos para disminuir la mortalidad por infarto agudo de miocardio, "
         "entre otros padecimientos; el prediagnóstico y la alerta de riesgo alto apoyan esa "
         "detección temprana. El objetivo 3 incluye la estrategia 3.2, que impulsa la receta "
         "médica electrónica (línea 3.2.1), y el módulo de recetas del sistema sigue esa "
         "dirección. El objetivo 5 busca integrar y modernizar el sistema de salud: la línea "
         "5.3.2 promueve el expediente clínico electrónico y la estrategia 5.4 los esquemas de "
         "salud digital, con la telemedicina en la línea 5.4.1. El expediente con estudios, "
         "notas y recetas y la aplicación del paciente se inscriben ahí.")
    para(doc,
         "La alineación tiene un límite que conviene dejar escrito. El programa habla de "
         "instituciones públicas y de expediente unificado, y CardioDetect es un prototipo que "
         "no se integra con los sistemas de ninguna institución ni intercambia información con "
         "ellos (sección 11.2).")

    h2(doc, "9.6 Trazabilidad de la alineación")
    table(doc,
          ["Referencia", "Qué pide", "Dónde la atiende el proyecto", "Indicador",
           "Estado al 20 de octubre"],
          [
              ["ODS, meta 3.4", "Menos mortalidad prematura por enfermedades no "
                                "transmisibles",
               "Cola por riesgo y alerta de riesgo alto (sección 6.2)",
               "I-3 (priorización de casos graves)",
               "Sin medir; sensibilidad para infarto de 0.60"],
              ["ODS, meta 9.5", "Capacidad tecnológica y desarrollo nacional",
               "Clasificador propio que corre en CPU, con su evaluación documentada (sección "
               "17.3)",
               "O1 y O2 (sección 14.3)", "O2 cumplido; O1 cumplido en parte"],
              ["Programa sectorial, línea 2.2.3", "Protocolos contra la mortalidad por "
                                                  "infarto",
               "Prediagnóstico con validación médica y alerta de riesgo alto",
               "I-1 e I-4 (tiempos de lectura y de validación)",
               "En medición, del 19 al 30 de octubre"],
              ["Programa sectorial, línea 3.2.1", "Receta médica electrónica",
               "Recetas con catálogo y firma simple (sección 6.2)", "RF de recetas (sección 13)",
               "Implementado; sin firma avanzada"],
              ["Programa sectorial, líneas 5.3.2 y 5.4.1",
               "Expediente clínico electrónico y salud digital",
               "Expediente, aplicación del paciente, citas y mensajes",
               "Pruebas del flujo clínico (O4)", "Implementado; sin interoperabilidad"],
              ["NOM-024-SSA3-2012", "Firma electrónica avanzada y cifrado",
               "HTTPS, cifrado de 128 bits como decisión de diseño y firma simple con segunda "
               "contraseña",
               "RNF-02", "Firma avanzada fuera del prototipo (sección 11.1)"],
          ],
          widths=[2.8, 3.0, 4.0, 3.0, 3.1], size=8.5)
    caption(doc, "Tabla 106. Trazabilidad entre las referencias estratégicas y el proyecto.")


def _alcance(doc):
    h1(doc, "10. Alcance")
    para(doc,
         "El proyecto abarca el diseño, desarrollo, entrenamiento, integración y despliegue de "
         "una plataforma cliente-servidor orientada al soporte del diagnóstico cardiológico y "
         "a la gestión digital del paciente. El alcance funcional y tecnológico se define por "
         "los siguientes bloques:")

    h2(doc, "10.1 Pipeline de inteligencia artificial (Python)")
    bullets(doc, [
        "Construcción de un pipeline por capas para el procesamiento de imágenes de ECG que "
        "detecta el cuadriculado, las 12 derivaciones estándar y el pulso de calibración, "
        "convirtiendo la señal a unidades físicas (mV y segundos).",
        "Entrenamiento de un clasificador supervisado XGBoost sobre el conjunto de datos "
        "*ECG Images Dataset of Cardiac Patients*, con pesos balanceados por clase para "
        "priorizar la sensibilidad.",
        "Clasificación preliminar de fotografías de ECG en cuatro categorías exclusivas: "
        "Infarto de Miocardio, Latidos Anormales, Historial de Infarto de Miocardio y Normal.",
        "Módulo de localización de anomalías mediante puntuación z contra la población normal, "
        "con mapeo a coordenadas de píxel sobre la imagen original.",
        "Compuerta de validez de señal que rechaza entradas que no son electrocardiogramas.",
        "Empaquetado del modelo y del pipeline como microservicio HTTP en contenedor, con "
        "contrato OpenAPI propio y pruebas automatizadas.",
    ])

    h2(doc, "10.2 Aplicación móvil para pacientes")
    bullets(doc, [
        "Aplicación móvil construida con React Native y Expo, distribuida como APK de "
        "Android.",
        "Módulos para el registro del paciente y la captura fotográfica o carga de estudios de "
        "ECG en formatos de imagen estándar (JPG/PNG).",
        "Visualizador de recetas médicas electrónicas que permite al paciente consultar dietas, "
        "recomendaciones e instrucciones exactas de toma de medicamentos.",
    ])

    h2(doc, "10.3 Plataforma web para médicos")
    bullets(doc, [
        "Aplicación web responsiva (Single Page Application) en React orientada al especialista.",
        "Panel de control clínico para visualizar el historial de pacientes y desplegar el "
        "flujo de validación Human-in-the-Loop, permitiendo autorizar, denegar o corregir el "
        "prediagnóstico con registro de autor y fecha.",
        "Visualización de la imagen original del ECG con resaltado de las regiones anómalas "
        "detectadas por el modelo.",
        "Motor de prescripción para la emisión de recetas médicas electrónicas en apego a la "
        "normatividad oficial, asociando dietas, medicamentos y recomendaciones al expediente.",
    ])

    h2(doc, "10.4 Backend, infraestructura y seguridad")
    bullets(doc, [
        "API REST centralizada en Node.js/Express/TypeScript que orquesta la comunicación "
        "entre las aplicaciones cliente, la base de datos relacional y el microservicio de IA, "
        "implementando el contrato OpenAPI congelado.",
        "Persistencia en PostgreSQL con esquema versionado y siembra inicial de usuarios y "
        "catálogo de medicamentos.",
        "Almacenamiento de imágenes de ECG fuera de la base de datos, servido mediante enlaces "
        "firmados de vigencia corta ligados al estudio.",
        "Despliegue del ecosistema en Microsoft Azure: Container Apps para el microservicio "
        "de IA, el backend y el frontend, PostgreSQL Flexible Server, Blob Storage para las "
        "imágenes y secretos guardados en la configuración de los contenedores, fuera del "
        "repositorio.",
        "Cifrado simétrico con longitudes de llave de al menos 128 bits para la transmisión de "
        "datos personales y recetas electrónicas.",
        "Integración continua con ejecución automática de pruebas y construcción de imágenes "
        "de contenedor en cada cambio.",
    ])


def _limites(doc):
    h1(doc, "11. Límites y Restricciones (Fuera de Alcance)")
    para(doc,
         "Para acotar el proyecto a un marco de desarrollo viable y asegurar el cumplimiento "
         "normativo, se establecen las siguientes limitaciones:")

    h2(doc, "11.1 Limitaciones clínicas y legales")
    bullets(doc, [
        "**Herramienta de soporte, no diagnóstico definitivo.** El sistema está diseñado "
        "estrictamente como herramienta de soporte informático bajo el esquema HITL. No "
        "sustituye el criterio humano, no cuenta con certificación como dispositivo médico por "
        "entidades regulatorias (COFEPRIS, FDA o marcado CE) y la responsabilidad legal del "
        "diagnóstico final recae enteramente en el médico especialista.",
        "**Restricciones en la emisión de recetas.** El sistema limita la creación de "
        "prescripciones a un formato estructurado. No se permite la emisión de recetas con "
        "texto libre: el médico está obligado a utilizar catálogos oficiales y a firmar la "
        "receta mediante firma electrónica simple. La NOM-024-SSA3-2012 exige firma "
        "electrónica avanzada del profesional de la salud (numeral 6.6.2); su integración "
        "queda fuera de esta fase, por lo que las recetas del prototipo no tienen validez "
        "legal.",
        "**Alcance patológico del modelo.** El clasificador no está entrenado para detectar "
        "anomalías fuera de las cuatro clases contempladas.",
        "**Sin validación clínica formal.** En esta fase no se realiza un estudio clínico con "
        "pacientes reales; la evaluación se apoya en el conjunto de datos disponible, en "
        "pruebas con evaluadores y en la retroalimentación de especialistas (secciones 20 a 24).",
    ])

    h2(doc, "11.2 Limitaciones tecnológicas y de datos")
    bullets(doc, [
        "**Formatos de entrada.** El pipeline procesa exclusivamente imágenes bidimensionales "
        "(JPG/PNG) de electrocardiogramas impresos en papel. Queda fuera del alcance el "
        "procesamiento de señales biomédicas crudas o formatos nativos de electrocardiógrafos "
        "digitales (XML, HL7, DICOM).",
        "**Calidad de imagen.** La precisión del prediagnóstico está condicionada a la calidad "
        "de la fotografía; imágenes con desenfoque extremo, mala iluminación o recortes de las "
        "derivaciones pueden generar resultados inexactos o ser rechazadas por la compuerta de "
        "validez.",
        "**Disposición del ECG.** El lector reconoce las disposiciones de 3 filas × 4 "
        "columnas, con hasta tres tiras de ritmo, y de 6 filas × 2 columnas, con hasta dos. "
        "Otras disposiciones, o una hoja con filas cortadas, se rechazan con un motivo "
        "explícito para que se tome otra foto.",
        "**Interoperabilidad externa.** El sistema opera de forma aislada con su propia base de "
        "datos. En esta fase no se desarrollan conexiones HL7 o FHIR hacia sistemas de "
        "información hospitalaria o expedientes clínicos electrónicos de terceros.",
    ])

    h2(doc, "11.3 Limitaciones funcionales de las interfaces")
    bullets(doc, [
        "**Aplicación móvil.** La aplicación del paciente se construyó con React Native y Expo "
        "y se distribuye como APK de Android (versión 1.4.0); no se publicó en tiendas ni se "
        "compiló para iOS. La compilación nativa en Kotlin queda como trabajo posterior. El "
        "módulo para médicos es exclusivamente web.",
        "**Seguimiento de medicación.** Desde una receta, la aplicación abre el reloj de "
        "Android para que el paciente cree una alarma, y avisa de novedades con notificaciones "
        "locales que consultan el servidor cada 15 minutos o más. No programa las tomas por sí "
        "sola ni registra su confirmación, y no hay avisos inmediatos con la aplicación cerrada "
        "porque no se usa un servicio de notificaciones push.",
        "**Autenticación.** El sistema usa autenticación propia con JWT, control de acceso por "
        "roles y verificación en dos pasos con códigos TOTP compatibles con Google "
        "Authenticator: el personal médico y el administrador la usan al entrar al panel web, y "
        "el paciente al entrar desde un teléfono nuevo. La identidad federada con un proveedor "
        "institucional queda fuera del alcance de esta fase.",
    ])


def _objetivos(doc):
    h1(doc, "12. Objetivos")

    h2(doc, "12.1 Objetivo general")
    para(doc,
         "Desarrollar e implementar un sistema de software integral con arquitectura "
         "cliente-servidor para el soporte clínico cardiológico, integrando un pipeline "
         "híbrido por capas combinado con un clasificador supervisado eficiente bajo el "
         "paradigma Human-in-the-Loop. El sistema procesará y clasificará fotografías de "
         "electrocardiogramas en cuatro categorías clínicas predefinidas, con la finalidad de "
         "optimizar los tiempos de triaje del médico especialista y centralizar el seguimiento "
         "digital del tratamiento del paciente, incluyendo la emisión y recepción de recetas "
         "médicas electrónicas tomando como referencia la NOM-024-SSA3-2012, garantizando accesibilidad, "
         "confidencialidad y escalabilidad en la nube.")

    h2(doc, "12.2 Objetivos específicos")
    para(doc, "Para alcanzar el objetivo general se establecieron las siguientes metas técnicas "
              "e iterativas. La sección 28.3.1 fija para cada una su meta medible, su fecha "
              "límite y el resultado clave con que se sigue:")
    bullets(doc, [
        "**Diseñar y entrenar el pipeline de inteligencia artificial.** Desarrollar el núcleo "
        "predictivo en Python implementando las capas de detección del cuadriculado, las 12 "
        "derivaciones y el pulso de calibración, junto con un clasificador supervisado "
        "XGBoost, utilizando el conjunto de datos *ECG Images Dataset of Cardiac Patients*, "
        "hasta lograr la clasificación en las cuatro categorías definidas.",
        "**Priorizar la sensibilidad clínica del modelo.** Ajustar el entrenamiento con pesos "
        "balanceados por clase y evaluación de umbrales para maximizar el recall de las clases "
        "críticas, dado que el costo del falso negativo supera al del falso positivo en un "
        "contexto de tamizaje.",
        "**Validar la honestidad del modelo.** Ejecutar experimentos de control que descarten "
        "que el desempeño provenga de atajos de adquisición del conjunto de datos en lugar de "
        "señal diagnóstica genuina.",
        "**Construir el backend centralizado.** Implementar una API REST y estructurar la base "
        "de datos relacional para gestionar de forma segura los perfiles de usuario, el "
        "almacenamiento de las imágenes médicas y la orquestación de los datos de las recetas "
        "electrónicas, respetando el contrato OpenAPI congelado.",
        "**Desarrollar la aplicación móvil para pacientes.** Programar la interfaz del "
        "paciente habilitando la gestión de su perfil, la captura y carga de fotografías de "
        "sus estudios y la consulta detallada de sus recetas, esquemas de medicación, dietas y "
        "recomendaciones.",
        "**Desarrollar la plataforma web para especialistas y el motor de prescripción.** "
        "Implementar la Single Page Application que proporcione al cardiólogo el panel de "
        "control clínico y el módulo de prescripción que obligue al uso de firma electrónica "
        "simple y a la selección de fármacos mediante catálogos oficiales.",
        "**Implementar el flujo de validación diagnóstica (HITL).** Orquestar la comunicación "
        "entre el microservicio de IA y la plataforma web para desplegar el análisis "
        "preliminar de forma interpretable, incluyendo el resaltado visual de regiones "
        "anómalas, y proporcionar los controles para autorizar, denegar o corregir la "
        "predicción.",
        "**Desplegar la infraestructura y asegurar la transmisión de datos.** Configurar y "
        "alojar todos los componentes en Microsoft Azure e implementar cifrado simétrico con "
        "longitudes de llave de al menos 128 bits para el intercambio de información personal "
        "y recetas.",
        "**Recabar evidencia empírica de aceptación.** Aplicar encuestas a médicos y a "
        "usuarios y entrevistar a médicos que interpreten electrocardiogramas en "
        "su práctica, para sustentar los requerimientos y evaluar la pertinencia clínica de la "
        "solución (secciones 20 a 24).",
    ])
    _investigacion(doc)


def _investigacion(doc):
    h2(doc, "12.3 Pregunta de investigación e hipótesis")
    para(doc,
         "La pregunta que guió el desarrollo fue la misma que plantea el reporte de titulación: "
         "¿es posible construir un sistema que, a partir de la fotografía de un "
         "electrocardiograma impreso, reconstruya la señal, proponga un prediagnóstico que el "
         "médico pueda entender y verificar, y lo integre a un expediente y a un canal con el "
         "paciente, con un costo que una institución pueda pagar y sin sustituir el juicio del "
         "médico?")
    para(doc,
         "De ella salieron cuatro hipótesis, cada una con un indicador y un criterio fijados "
         "antes de medir:")
    table(doc,
          ["Clave", "Hipótesis", "Indicador y criterio"],
          [
              ["H1", "La señal reconstruida de una fotografía conserva la información "
                     "diagnóstica necesaria para clasificar en cuatro clases.",
               "Exactitud en validación cruzada de 0.85 o más y sensibilidad para infarto de "
               "0.95 o más."],
              ["H2", "El modelo aprende la morfología del trazo y no rasgos del proceso de "
                     "adquisición (tamaño de la imagen, escala, márgenes).",
               "Sólo con rasgos de calibración, el modelo rinde al azar; sólo con morfología, "
               "rinde igual que el completo (diferencia de 0.02 o menos)."],
              ["H3", "Guiarse por el papel milimétrico permite rechazar lo que no es un ECG sin "
                     "rechazar los estudios legítimos.",
               "Todas las imágenes que no son ECG, rechazadas; la mayoría de las hojas reales, "
               "leídas con las derivaciones en su lugar."],
              ["H4", "Las mediciones sobre la fotografía se acercan a las que imprime el equipo.",
               "Frecuencia dentro de ±5 lpm y QRS dentro de ±20 ms frente a lo impreso."],
          ],
          widths=[1.3, 7.2, 7.4], size=9)
    caption(doc, "Tabla 107. Hipótesis del proyecto.")

    h2(doc, "12.4 Tipo de estudio y matriz de congruencia")
    para(doc,
         "La investigación es **aplicada**, porque resuelve un problema concreto con tecnología "
         "existente. En la parte técnica es **experimental**: se varió la versión del sistema "
         "(lector y modelo) y se midió su efecto sobre la exactitud, la sensibilidad por clase, "
         "las hojas leídas, el rechazo de imágenes que no son ECG y el error de las mediciones, "
         "con la partición de los datos, los hiperparámetros y el conjunto de fotografías de "
         "prueba controlados. En la parte de campo es **descriptiva y transversal**: las "
         "encuestas y entrevistas describieron la situación en un momento, sin intervenir. El "
         "enfoque es mixto. Esta declaración es la misma en este documento y en el reporte de "
         "titulación, y sustituye las del borrador de la memoria (proyectual, "
         "descriptivo-correlacional), que no coincidían entre sí.")
    para(doc,
         "La matriz de congruencia enlaza cada objetivo específico de la sección 12.2 con la "
         "hipótesis o el supuesto que lo pone a prueba, el indicador, el instrumento y el "
         "resultado obtenido.")
    table(doc,
          ["Objetivo (sección 12.2)", "Hipótesis o supuesto", "Indicador", "Instrumento",
           "Resultado al 20 de octubre"],
          [
              ["Diseñar y entrenar el pipeline de IA", "H1",
               "Exactitud con ECG distintos", "Validación cruzada 5 × 5 sobre 490 ECG",
               "0.903 ± 0.019: cumplida"],
              ["Priorizar la sensibilidad clínica", "H1",
               "Sensibilidad para infarto", "La misma validación (CP-28)",
               "0.60: no cumplida"],
              ["Validar la honestidad del modelo", "H2",
               "Exactitud sólo con calibración y sólo con morfología",
               "Experimento de control y prueba de permutación",
               "0.333 y 0.906 frente a 0.903; p = 0.02: confirmada"],
              ["Diseñar y entrenar el pipeline de IA (lector)", "H3",
               "Rechazo de imágenes que no son ECG y hojas leídas",
               "18 hojas reales de un hospital e imágenes que no son ECG",
               "Todas rechazadas y 14 de 18 leídas: confirmada en parte"],
              ["Implementar el flujo de validación (HITL)", "H4",
               "Error de frecuencia y de QRS frente a lo impreso",
               "Hojas de hospital con mediciones impresas",
               "Confirmada para frecuencia y QRS; refutada para el QT"],
              ["Backend, web, móvil e infraestructura",
               "Supuesto: el sistema cumple los RF y RNF",
               "Requerimientos con caso de prueba ejecutado",
               "Documento de Pruebas e integración continua",
               "512 pruebas en verde (5 de octubre)"],
              ["Recabar evidencia de aceptación",
               "Supuesto: el médico acepta validar la propuesta de la IA",
               "Médicos dispuestos a validar", "Encuesta A, reactivo 10",
               "56.0 % sí y 28.0 % no: se sostiene en parte"],
              ["Recabar evidencia de aceptación",
               "Supuesto: el prediagnóstico reduce el tiempo de lectura",
               "I-1 (sección 7.2)", "Cronómetro en la validación con el aplicativo",
               "Pendiente: ventana del 19 al 30 de octubre"],
          ],
          widths=[3.4, 2.8, 3.3, 3.3, 3.1], size=8.5)
    caption(doc, "Tabla 108. Matriz de congruencia de la investigación.")
    para(doc,
         "Ningún instrumento de campo pasó por juicio de expertos ni por prueba piloto antes de "
         "aplicarse, y dos defectos lo muestran: el reactivo 4 de la encuesta B salió con una "
         "opción sin etiquetar (sección 20.4.1) y la encuesta C salta del bloque D al reactivo "
         "F4 (sección 23.4). Por eso sus resultados describen a quienes respondieron y no se "
         "generalizan. La revisión por expertos de los instrumentos queda como trabajo "
         "posterior a la presentación, con el juicio de expertos y la prueba piloto que "
         "proponen Escobar-Pérez y Cuervo-Martínez (2008) y Hernández-Sampieri y Mendoza "
         "(2018) para establecer la validez de contenido.")


def _requerimientos(doc):
    h1(doc, "13. Requerimientos del Sistema")

    h2(doc, "13.1 Requerimientos funcionales")
    para(doc,
         "Los requerimientos funcionales detallan las acciones específicas que el sistema debe "
         "permitir a los usuarios a través de sus distintas interfaces y módulos. Los criterios de "
         "aceptación de cada requerimiento y los requerimientos agregados en septiembre están en "
         "la sección 28.3.2.")

    h3(doc, "13.1.1 Módulo de aplicación móvil (pacientes)")
    table(doc,
          ["Clave", "Requerimiento"],
          [
              ["RF-M01", "**Autenticación.** El sistema debe permitir al paciente registrarse, "
                         "iniciar y cerrar sesión de manera segura."],
              ["RF-M02", "**Gestión de perfil.** El sistema debe permitir al paciente "
                         "visualizar y editar su información personal básica."],
              ["RF-M03", "**Carga de estudios.** El sistema debe proveer una interfaz para que "
                         "el paciente capture o suba desde su galería fotografías (JPG/PNG) de "
                         "sus electrocardiogramas."],
              ["RF-M04", "**Visualización de tratamiento.** El sistema debe mostrar al "
                         "paciente, en modo de solo lectura, las dietas y recomendaciones "
                         "asignadas por su médico."],
              ["RF-M05", "**Recepción de recetas electrónicas.** El sistema debe permitir al "
                         "paciente recibir y visualizar sus recetas digitales, mostrando "
                         "fármaco, dosis, frecuencia, vía de administración y fechas de inicio "
                         "y fin del tratamiento."],
          ],
          widths=[2.2, 13.7])

    h3(doc, "13.1.2 Módulo de plataforma web (médicos)")
    table(doc,
          ["Clave", "Requerimiento"],
          [
              ["RF-W01", "**Autenticación médica.** El sistema debe permitir al especialista "
                         "iniciar sesión en un panel administrativo seguro."],
              ["RF-W02", "**Gestión de pacientes.** El sistema debe mostrar el listado de "
                         "pacientes asignados al médico y permitir el acceso al expediente de "
                         "cada uno."],
              ["RF-W03", "**Visualización de estudios y prediagnóstico.** Al abrir un estudio, "
                         "el sistema debe desplegar la fotografía original del ECG con las "
                         "regiones anómalas resaltadas y, de forma contigua, la clase predicha "
                         "y la confianza por clase."],
              ["RF-W04", "**Validación HITL.** El sistema debe proporcionar los controles para "
                         "autorizar, denegar o corregir la clasificación emitida por el "
                         "modelo, registrando quién y cuándo validó el estudio."],
              ["RF-W05", "**Emisión de recetas electrónicas.** El sistema debe permitir "
                         "generar y emitir prescripciones digitales obligando a seleccionar "
                         "fármacos desde catálogos oficiales, validando el llenado "
                         "estructurado y exigiendo firma electrónica simple mediante una "
                         "segunda contraseña."],
              ["RF-W06", "**Bitácora de auditoría.** El sistema debe registrar de forma "
                         "persistente las acciones relevantes sobre estudios, validaciones y "
                         "recetas, incluidos los intentos fallidos de firma."],
          ],
          widths=[2.2, 13.7])

    h3(doc, "13.1.3 Módulo de backend e inteligencia artificial")
    table(doc,
          ["Clave", "Requerimiento"],
          [
              ["RF-B01", "**Clasificación multiclase.** El microservicio de IA debe procesar "
                         "la imagen del ECG y devolver una de cuatro clasificaciones posibles "
                         "—Infarto de Miocardio, Latidos Anormales, Historial de Infarto o "
                         "Normal— junto con un puntaje de confianza por clase."],
              ["RF-B02", "**Localización de anomalías.** El microservicio debe retornar las "
                         "regiones anómalas por derivación, mapeadas a coordenadas de píxel "
                         "sobre la imagen original."],
              ["RF-B03", "**Compuerta de validez de señal.** El microservicio debe rechazar "
                         "con un error explícito las imágenes en las que no se detecte un "
                         "electrocardiograma legible, en lugar de emitir una predicción."],
              ["RF-B04", "**API REST.** El backend debe procesar todas las peticiones a través "
                         "de endpoints seguros que comuniquen las interfaces cliente con la "
                         "base de datos y el microservicio de IA, conforme al contrato "
                         "OpenAPI."],
              ["RF-B05", "**Persistencia de la imagen.** El backend debe almacenar la imagen "
                         "del ECG antes de invocar a la IA y servirla mediante enlaces "
                         "firmados de vigencia corta ligados al estudio."],
          ],
          widths=[2.2, 13.7])

    h2(doc, "13.2 Requerimientos no funcionales")
    para(doc,
         "Los requerimientos no funcionales establecen los atributos de calidad, rendimiento y "
         "seguridad, así como las restricciones tecnológicas del ecosistema.")
    table(doc,
          ["Clave", "Requerimiento"],
          [
              ["RNF-01", "**Stack tecnológico.** El sistema debe construirse sobre la "
                         "arquitectura definida: React Native/Expo para el cliente móvil, "
                         "React para el cliente web, Node.js/Express/TypeScript para el "
                         "servidor de API y Python con FastAPI para el microservicio de "
                         "inteligencia artificial."],
              ["RNF-02", "**Seguridad, cifrado y firma electrónica.** Toda comunicación entre "
                         "clientes y servidor debe realizarse sobre HTTPS. La protección de "
                         "datos personales y la transmisión de recetas debe incorporar cifrado "
                         "simétrico con llaves de al menos 128 bits, como decisión de diseño "
                         "del proyecto. La autenticación médica debe contemplar doble "
                         "contraseña (identificación y firma electrónica simple). La "
                         "NOM-024-SSA3-2012 pide firma electrónica avanzada, que queda fuera "
                         "del prototipo."],
              ["RNF-03", "**Privacidad de datos.** El sistema debe implementar control de "
                         "acceso basado en roles: un paciente solo puede ver su propia "
                         "información y el médico solo los expedientes vinculados a su perfil."],
              ["RNF-04", "**Infraestructura y despliegue.** Todos los componentes deben "
                         "desplegarse en Microsoft Azure, con base de datos administrada, "
                         "contenedores para el backend y la IA, almacenamiento de objetos y "
                         "secretos fuera del repositorio."],
              ["RNF-05", "**Disponibilidad y rendimiento.** El tiempo de respuesta de la "
                         "inferencia, desde la recepción de la imagen hasta la devolución de "
                         "la clasificación, no debe exceder 5 segundos en CPU."],
              ["RNF-06", "**Configuración segura por entorno.** El sistema debe impedir el "
                         "arranque en producción si detecta secretos de desarrollo, "
                         "credenciales de demostración u orígenes no restringidos."],
              ["RNF-07", "**Calidad verificable.** Cada componente debe contar con pruebas "
                         "automatizadas ejecutadas en integración continua como condición para "
                         "integrar cambios."],
          ],
          widths=[2.2, 13.7])
    caption(doc, "Tabla 3. Requerimientos no funcionales del sistema.")
