# -*- coding: utf-8 -*-
"""Descripcion, negocio, impacto, alineacion, alcance, limites, objetivos, requerimientos."""
from charter_lib import (bullets, caption, h1, h2, h3, note, para, table)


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
    para(doc,
         "Al satisfacer estas necesidades se disminuye el riesgo de abandono clínico por parte "
         "del paciente al ofrecerle mayor claridad en sus indicaciones. En última instancia, "
         "la plataforma posiciona a la práctica médica como un servicio ágil, seguro e "
         "innovador, otorgándole una ventaja tecnológica y operativa en un mercado de salud "
         "altamente competitivo.")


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
         "El proyecto contribuye al **ODS 3 (Salud y Bienestar)** al desarrollar herramientas "
         "que aceleran el triaje, promueven diagnósticos oportunos y ayudan a reducir la "
         "mortalidad por enfermedades no transmisibles; y al **ODS 9 (Industria, Innovación e "
         "Infraestructura)** al fomentar el desarrollo de software nacional aplicando "
         "aprendizaje automático para modernizar la infraestructura tecnológica del sector "
         "salud.")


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
    para(doc, "Para alcanzar el objetivo general se establecen las siguientes metas técnicas "
              "e iterativas:")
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
        "usuarios y entrevistar a médicos especialistas que interpreten electrocardiogramas en "
        "su práctica, para sustentar los requerimientos y evaluar la pertinencia clínica de la "
        "solución (secciones 20 a 24).",
    ])


def _requerimientos(doc):
    h1(doc, "13. Requerimientos del Sistema")

    h2(doc, "13.1 Requerimientos funcionales")
    para(doc,
         "Los requerimientos funcionales detallan las acciones específicas que el sistema debe "
         "permitir a los usuarios a través de sus distintas interfaces y módulos.")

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
