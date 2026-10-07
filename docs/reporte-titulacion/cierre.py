# -*- coding: utf-8 -*-
"""Referencias, glosario y anexos."""
import unicodedata

from doclib import figura, h1, h2, p, referencias, tabla

REFERENCIAS = [
    "Anderson, D. J. (2010). *Kanban: Successful evolutionary change for your technology "
    "business*. Blue Hole Press.",
    "Bazett, H. C. (1920). An analysis of the time-relations of electrocardiograms. *Heart, 7*, "
    "353–370.",
    "Brown, T. (2008). Design thinking. *Harvard Business Review, 86*(6), 84–92.",
    "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. En *Proceedings "
    "of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* "
    "(pp. 785–794). Association for Computing Machinery. https://doi.org/10.1145/2939672.2939785",
    "Cook, D. A., Oh, S.-Y., & Pusic, M. V. (2020). Accuracy of physicians' electrocardiogram "
    "interpretations: A systematic review and meta-analysis. *JAMA Internal Medicine, 180*(11), "
    "1461–1470. https://doi.org/10.1001/jamainternmed.2020.3989",
    "Doctoralia. (s.f.). *¿Cuánto cuesta hacer un electrocardiograma?* [Preguntas y respuestas "
    "de médicos]. https://www.doctoralia.com.mx/preguntas-respuestas/cuanto-cuesta-hacer-un-electrocardiograma",
    "Drucker, P. F. (1954). *The practice of management*. Harper & Row.",
    "Fridericia, L. S. (1920). Die Systolendauer im Elektrokardiogramm bei normalen Menschen und "
    "bei Herzkranken. *Acta Medica Scandinavica, 53*, 469–486.",
    "Hannun, A. Y., Rajpurkar, P., Haghpanahi, M., Tison, G. H., Bourn, C., Turakhia, M. P., & "
    "Ng, A. Y. (2019). Cardiologist-level arrhythmia detection and classification in ambulatory "
    "electrocardiograms using a deep neural network. *Nature Medicine, 25*(1), 65–69. "
    "https://doi.org/10.1038/s41591-018-0268-3",
    "Herman, R., Meyers, H. P., Smith, S. W., Bertolone, D. T., Leone, A., Bermpeis, K., "
    "Viscusi, M. M., Belmonte, M., Demolder, A., Boza, V., Vavrik, B., Kresnakova, V., "
    "Iring, A., Martonak, M., Bahyl, J., Kisova, T., Schelfaut, D., Vanderheyden, M., "
    "Perl, L., … Barbato, E. (2024). International evaluation of an artificial "
    "intelligence–powered electrocardiogram model detecting acute coronary occlusion myocardial "
    "infarction. *European Heart Journal – Digital Health, 5*(2), 123–133. "
    "https://doi.org/10.1093/ehjdh/ztad074",
    "Hodges, M., Salerno, D., & Erlien, D. (1983). Bazett's QT correction reviewed: Evidence "
    "that a linear QT correction for heart rate is better [Resumen]. *Journal of the American "
    "College of Cardiology, 1*(2), 694.",
    "Instituto Nacional de Estadística y Geografía. (2024). *Estadísticas de defunciones "
    "registradas (EDR) 2023* [Comunicado de prensa]. INEGI. https://www.inegi.org.mx/",
    "Khan, A. H., & Hussain, M. (2021). *ECG images dataset of cardiac patients* (V2) "
    "[Conjunto de datos]. Mendeley Data. https://doi.org/10.17632/gwbz3fsgp8.2",
    "Khan, A. H., Hussain, M., & Malik, M. K. (2021). ECG images dataset of cardiac and COVID-19 "
    "patients. *Data in Brief, 34*, 106762. https://doi.org/10.1016/j.dib.2020.106762",
    "Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. "
    "En *Advances in Neural Information Processing Systems 30* (pp. 4765–4774). Curran Associates.",
    "Makowski, D., Pham, T., Lau, Z. J., Brammer, J. C., Lespinasse, F., Pham, H., Schölzel, C., "
    "& Chen, S. H. A. (2021). NeuroKit2: A Python toolbox for neurophysiological signal "
    "processing. *Behavior Research Methods, 53*(4), 1689–1696. "
    "https://doi.org/10.3758/s13428-020-01516-y",
    "Microsoft. (2026a). *About the Azure for Students program* [Azure Education Hub]. Microsoft "
    "Learn. https://learn.microsoft.com/en-us/azure/education-hub/azure-dev-tools-teaching/"
    "azure-students-program",
    "Microsoft. (2026b). *Azure Retail Prices API* [Precios de Container Apps, Azure Database for "
    "PostgreSQL, Container Registry, Blob Storage y Log Analytics, región México Central; "
    "consultado el 21 de septiembre y el 5 de octubre de 2026]. "
    "https://prices.azure.com/api/retail/prices",
    "Microsoft. (2026c). *Billing in Azure Container Apps*. Microsoft Learn. "
    "https://learn.microsoft.com/en-us/azure/container-apps/billing",
    "Anthropic. (2026). *Plans & pricing* [Precios de Claude; consultado el 5 de octubre de "
    "2026]. https://claude.com/pricing",
    "Cámara de Diputados del H. Congreso de la Unión. (2024). *Ley del Impuesto sobre la Renta* "
    "(última reforma publicada en el DOF el 1 de abril de 2024). "
    "https://www.diputados.gob.mx/LeyesBiblio/pdf/LISR.pdf",
    "El Imparcial. (2026, 7 de marzo). *Telmex aumenta velocidades de internet Infinitum en "
    "México sin subir precios: así cambian los paquetes de fibra óptica*. "
    "https://www.elimparcial.com/dinero/2026/03/07/telmex-aumenta-velocidades-de-internet-"
    "infinitum-en-mexico-sin-subir-precios-asi-cambian-los-paquetes-de-fibra-optica/",
    "HP. (2026). *Laptops con procesador AMD Ryzen 5* [Tienda HP México; consultado el 5 de "
    "octubre de 2026]. https://www.hp.com/mx-es/shop/laptops.html",
    "Instituto Mexicano para la Competitividad. (2025). *Compara Carreras 2025*. IMCO. "
    "https://imco.org.mx/wp-content/uploads/2025/11/Documento_Compara-Carreras-2025.pdf",
    "MIT Sloan Management Review México. (2025, 25 de noviembre). *Estas son las 10 carreras "
    "mejor pagadas de México en 2025*. https://www.mitsloanreview.mx/universitarios/"
    "estas-son-las-10-carreras-mejor-pagadas-de-mexico-en-2025/",
    "UnoTV. (2026, 10 de junio). *CFE confirma que las tarifas domésticas de junio de 2026 van de "
    "1 a 4 pesos por kWh según tu consumo registrado*. https://www.unotv.com/nacional/"
    "las-tarifas-domesticas-de-cfe-van-de-1-a-4-pesos-por-kwh-en-junio-de-2026/",
    "Xataka México. (2024, 13 de agosto). *Samsung Galaxy M35: triple cámara de 50 MP, 128 GB y "
    "un súper precio de solo 3,499 pesos en Amazon México*. https://www.xataka.com.mx/seleccion/"
    "samsung-galaxy-m35-triple-camara-50-mp-128-gb-super-precio-solo-3-499-pesos-amazon-mexico",
    "International Electrotechnical Commission. (2015). *IEC 62304:2006+AMD1:2015. Medical device "
    "software — Software life cycle processes*. IEC.",
    "International Organization for Standardization. (2015). *ISO 9001:2015. Quality management "
    "systems — Requirements*. ISO.",
    "International Organization for Standardization. (2016). *ISO 13485:2016. Medical devices — "
    "Quality management systems — Requirements for regulatory purposes*. ISO.",
    "International Organization for Standardization. (2019). *ISO 14971:2019. Medical devices — "
    "Application of risk management to medical devices*. ISO.",
    "International Organization for Standardization. (2021). *ISO/IEC/IEEE 29119-3:2021. "
    "Software and systems engineering — Software testing — Part 3: Test documentation*. ISO.",
    "International Organization for Standardization. (2022). *ISO/IEC 27001:2022. Information "
    "security, cybersecurity and privacy protection — Information security management systems — "
    "Requirements*. ISO.",
    "International Organization for Standardization. (2023). *ISO/IEC 25010:2023. Systems and "
    "software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — "
    "Product quality model*. ISO.",
    "Mosqueira-Rey, E., Hernández-Pereira, E., Alonso-Ríos, D., Bobes-Bascarán, J., & "
    "Fernández-Leal, Á. (2023). Human-in-the-loop machine learning: A state of the art. "
    "*Artificial Intelligence Review, 56*(4), 3005–3054. https://doi.org/10.1007/s10462-022-10246-w",
    "Otsu, N. (1979). A threshold selection method from gray-level histograms. *IEEE "
    "Transactions on Systems, Man, and Cybernetics, 9*(1), 62–66. "
    "https://doi.org/10.1109/TSMC.1979.4310076",
    "Pan, J., & Tompkins, W. J. (1985). A real-time QRS detection algorithm. *IEEE Transactions "
    "on Biomedical Engineering, BME-32*(3), 230–236. https://doi.org/10.1109/TBME.1985.325532",
    "Pande, P. S., Neuman, R. P., & Cavanagh, R. R. (2000). *The Six Sigma way: How GE, Motorola, "
    "and other top companies are honing their performance*. McGraw-Hill.",
    "Reyna, M. A., Deepanshi, Weigle, J., Koscova, Z., Campbell, K., Seyedi, S., Elola, A., "
    "Bahrami Rad, A., Shah, A. J., Bhatia, N. K., Clifford, G. D., & Sameni, R. (2024). "
    "Digitization and classification of ECG images: The George B. Moody PhysioNet Challenge "
    "2024. *Computing in Cardiology, 51*, 1–4. https://www.cinc.org/archives/2024/pdf/CinC2024-011.pdf",
    "Schwaber, K., & Sutherland, J. (2020). *The Scrum guide: The definitive guide to Scrum. The "
    "rules of the game*. Scrum.org.",
    "Secretaría de Salud. (2012, 30 de noviembre). Norma Oficial Mexicana NOM-024-SSA3-2012, "
    "Sistemas de información de registro electrónico para la salud. Intercambio de información "
    "en salud. *Diario Oficial de la Federación*. "
    "https://dof.gob.mx/nota_detalle.php?codigo=5280847&fecha=30/11/2012",
    "Viterbi, A. (1967). Error bounds for convolutional codes and an asymptotically optimum "
    "decoding algorithm. *IEEE Transactions on Information Theory, 13*(2), 260–269. "
    "https://doi.org/10.1109/TIT.1967.1054010",
    "World Health Organization. (2021, 11 de junio). *Cardiovascular diseases (CVDs)* [Hoja "
    "informativa]. https://www.who.int/news-room/fact-sheets/detail/cardiovascular-diseases-(cvds)",
    "World Heart Federation. (2023). *World heart report 2023: Confronting the world's number one "
    "killer*. https://world-heart-federation.org/",
]

GLOSARIO = [
    ("API REST", "Interfaz por la que los programas se comunican mediante peticiones HTTP a "
                 "recursos con nombre (pacientes, estudios, recetas)."),
    ("AUC (área bajo la curva ROC)", "Medida de qué tan bien un modelo separa una clase de las "
                                     "demás; 1 es separación perfecta y 0.5 es azar."),
    ("Autocorrelación", "Comparación de una señal consigo misma desplazada; en una imagen "
                        "periódica, como la cuadrícula, tiene máximos en múltiplos del periodo."),
    ("Blob Storage", "Servicio de Azure para guardar archivos (fotografías, documentos) fuera de "
                     "la base de datos."),
    ("Contenedor", "Paquete con un programa y todo lo que necesita para ejecutarse igual en "
                   "cualquier máquina (Docker)."),
    ("Derivación", "Cada una de las doce vistas del corazón que registra el electrocardiograma "
                   "(I, II, III, aVR, aVL, aVF, V1 a V6)."),
    ("Eje eléctrico", "Dirección media de una onda del ECG en el plano frontal, expresada en "
                      "grados."),
    ("Electrocardiograma (ECG)", "Registro de la actividad eléctrica del corazón."),
    ("F1 macro", "Promedio, entre las clases, de la media armónica de precisión y sensibilidad."),
    ("Fuga de datos", "Información del conjunto de prueba que llega al entrenamiento, por ejemplo "
                      "copias de la misma imagen en los dos; infla las métricas."),
    ("Ganancia", "Milímetros de papel que corresponden a un milivoltio; la estándar es 10 mm/mV."),
    ("Human-in-the-Loop (HITL)", "Esquema en el que una persona experta valida o corrige las "
                                 "decisiones de un sistema de inteligencia artificial."),
    ("Intervalo PR", "Tiempo del inicio de la onda P al inicio del QRS."),
    ("JWT", "Token firmado que identifica al usuario en cada petición durante su sesión."),
    ("Latido anormal (HB)", "Clase del conjunto de datos que agrupa alteraciones del ritmo o de la "
                            "conducción."),
    ("OpenAPI", "Formato estándar para describir una API REST; sirve de contrato entre equipos."),
    ("Pulso de calibración", "Rectángulo de 1 mV que el electrocardiógrafo imprime al inicio de "
                             "cada fila para indicar la ganancia."),
    ("QRS", "Complejo de ondas que corresponde a la despolarización de los ventrículos."),
    ("QT y QTc", "Intervalo del inicio del QRS al final de la T; el QTc es el QT corregido por la "
                 "frecuencia cardiaca."),
    ("RBAC", "Control de acceso basado en roles: lo que un usuario puede hacer depende de su rol."),
    ("Sensibilidad", "Fracción de los casos reales de una clase que el modelo reconoce."),
    ("Server-Sent Events (SSE)", "Conexión HTTP que el servidor deja abierta para enviar avisos "
                                 "al navegador en cuanto ocurren."),
    ("TOTP", "Contraseña de un solo uso basada en el tiempo (RFC 6238), como la que genera Google "
             "Authenticator."),
    ("Validación cruzada", "Evaluación que divide los datos en partes y entrena y prueba varias "
                           "veces, cada vez con una parte distinta como prueba."),
    ("XGBoost", "Biblioteca de aprendizaje automático que combina árboles de decisión en "
                "secuencia (gradient boosting)."),
]


def _orden(ref):
    """Orden alfabético APA: sin acentos ni mayúsculas."""
    return unicodedata.normalize("NFD", ref).encode("ascii", "ignore").decode().lower()


def build(doc):
    h1(doc, "Referencias")
    referencias(doc, sorted(REFERENCIAS, key=_orden))
    h1(doc, "Glosario de términos")
    tabla(doc, "Glosario", ["Término", "Definición"], [[f"**{t}**", d] for t, d in GLOSARIO],
          [4.5, 12.0])
    anexos(doc)


def anexos(doc):
    h1(doc, "Anexos")
    h2(doc, "Anexo A. Respuesta del servicio de inteligencia artificial")
    p(doc, "El servicio responde a POST /predict con un objeto JSON. La tabla describe sus "
      "campos; el contrato completo está en docs/api/ia-openapi.yaml y docs/api/ia-service.md "
      "del repositorio.")
    tabla(doc, "Campos de la respuesta de la IA",
          ["Campo", "Contenido"],
          [["model_version", "Versión del modelo (1.2.0); se guarda con cada predicción"],
           ["predicted_class", "Clase propuesta: MI, HB, PMI o Normal"],
           ["confidence", "Probabilidad de las cuatro clases; suman 1"],
           ["anomalies", "Hallazgos: derivación, descripción, z-score y recuadro en la foto"],
           ["measurements", "FC, RR, PR, QRS, QT, QTc (Bazett, Hodges, Fridericia) y ejes P, QRS y T; "
                            "null cuando no se pudo medir"],
           ["calibration", "25 mm/s, ganancia leída del pulso y escala en la imagen"],
           ["quality", "Derivaciones válidas, formato leído (por ejemplo 3x4+3) y notas del lector"],
           ["layout", "Esquinas y divisiones usadas, para que el médico las corrija (sólo 3 × 4 + 1)"],
           ["visuals", "Imágenes del procesamiento: derivaciones, cuadrícula, señales y calibración"],
           ["processing_ms", "Tiempo de procesamiento en milisegundos"]],
          [3.8, 12.7])
    h2(doc, "Anexo B. Motivos de rechazo de una fotografía")
    tabla(doc, "Motivos con los que la IA rechaza una imagen (respuesta 422)",
          ["Motivo", "Qué pasó", "Mensaje al usuario"],
          [["no_grid", "No hay papel milimétrico (una cara, un chat, un paisaje, un documento)",
            "La foto no muestra el papel milimétrico de un electrocardiograma"],
           ["no_traces", "Hay cuadrícula pero no filas de trazo", "No se encontraron las filas "
                                                                  "de trazo"],
           ["rows_irregular", "Las filas no están igual de espaciadas", "No se pudieron leer todas "
                                                                        "las filas"],
           ["rows_cut", "Ninguna fila se ve completa (sombra, dedo, pliegue u hoja cortada)",
            "Las filas de trazo no se ven completas"],
           ["layout_unknown", "Formato no soportado o ambiguo", "No se reconoce el formato de la "
                                                                "hoja"],
           ["leads_incomplete", "No se leyeron las 12 derivaciones", "No se pudieron leer las 12 "
                                                                     "derivaciones"],
           ["no_beats", "No se distinguen latidos", "No se distinguen latidos en el trazo"]],
          [3.2, 7.0, 6.3])
    h2(doc, "Anexo C. Resultado por fotografía real")
    p(doc, "Resultado del lector final con cada una de las 20 fotografías originales subidas "
      "desde la aplicación. Las fotografías no se incluyen porque contienen datos de pacientes.")
    filas = [
        ("1", "13 sep", "Imagen del conjunto de datos", "3 × 4 + 1", "10"),
        ("2", "13 sep", "Imagen del conjunto de datos", "3 × 4 + 1", "10"),
        ("3", "13 sep", "Foto de hoja del conjunto de datos", "3 × 4 + 1", "10"),
        ("4", "17 sep", "Foto de hoja del conjunto de datos", "3 × 4 + 1", "10"),
        ("5", "17 sep", "Foto de hoja del conjunto de datos", "Rechazada: sin filas", ""),
        ("6", "18 sep", "Foto de hoja del conjunto de datos", "Rechazada: filas cortadas", ""),
        ("7", "18 sep", "Foto de hoja del conjunto de datos", "3 × 4 + 1", "10"),
        ("8", "19 sep", "Foto de hoja del conjunto de datos", "3 × 4 + 1", "10"),
        ("9", "19 sep", "Foto de hoja del conjunto de datos", "3 × 4 + 1", "10"),
        ("10", "22 sep", "Foto de hoja del hospital (A)", "3 × 4 + 3", "2.5"),
        ("11", "22 sep", "Foto de hoja del hospital (E), con sombra", "Rechazada: filas cortadas", ""),
        ("12", "22 sep", "Foto de hoja del hospital (B)", "3 × 4 + 2", "10"),
        ("13", "22 sep", "Foto de hoja del hospital (B)", "3 × 4 + 3", "10"),
        ("14", "23 sep", "Foto de hoja del hospital (A)", "3 × 4 + 3", "2.5"),
        ("15", "23 sep", "Foto de hoja del hospital (C), doblada", "3 × 4 + 3", "10"),
        ("16", "23 sep", "Retrato de una persona", "Rechazada: sin papel milimétrico", ""),
        ("17", "23 sep", "Foto de hoja del hospital (A)", "3 × 4 + 3", "2.5"),
        ("18", "23 sep", "Foto de hoja del hospital (D)", "3 × 4 + 2", "10"),
        ("19", "23 sep", "Foto de hoja del hospital (E)", "Rechazada: filas cortadas", ""),
        ("20", "23 sep", "Captura de pantalla de un video", "Rechazada: sin papel milimétrico", ""),
    ]
    tabla(doc, "Resultado del lector con cada fotografía real",
          ["Nº", "Fecha", "Contenido", "Resultado", "mm/mV"], [list(f) for f in filas],
          [1.0, 1.8, 6.3, 5.4, 2.0])
    h2(doc, "Anexo D. Pantallas complementarias")
    figura(doc, "rep-lector-calibracion.jpg", "Calibración leída al inicio de la primera fila", 12.0,
           nota="El rectángulo rojo es el pulso de calibración de 1 mV que el lector encontró.")
    figura(doc, "rep-mob-estudios.png", "Estudios en la aplicación del paciente", 6.5,
           nota="Captura de la aplicación con datos de demostración. Cada estudio muestra en qué "
                "va o el diagnóstico del médico, nunca la clase propuesta por la IA.")
    figura(doc, "rep-mob-detalle.png", "Detalle de un estudio de riesgo alto antes de la "
           "validación", 6.5, nota="Captura de la aplicación con datos de demostración.")
    figura(doc, "rep-mob-recetas.png", "Recetas en la aplicación del paciente", 6.5,
           nota="Captura de la aplicación con datos de demostración.")
    h2(doc, "Anexo E. Instrumento y resultados de la encuesta A")
    p(doc, "Cuestionario en línea autoadministrado, aplicado a personal médico el 19 de enero "
      "(7 respuestas) y el 7 de septiembre de 2026 (19 respuestas). Participación voluntaria y "
      "anónima. Los porcentajes se calculan sobre las respuestas de cada reactivo.")
    tabla(doc, "Reactivos y respuestas de la encuesta A (n = 26)",
          ["Nº", "Reactivo", "Respuestas"],
          [["1", "¿Utiliza actualmente algún software digital para gestionar los expedientes de sus "
                 "pacientes cardiológicos?", "No 61.5 % · Sí 34.6 % · Tal vez 3.8 %"],
           ["2", "¿El tiempo invertido en la lectura manual de un ECG de rutina le resta tiempo de "
                 "atención directa con el paciente?", "Sí 50.0 % · No 30.8 % · Tal vez 19.2 %"],
           ["3", "¿Confiaría en un sistema de inteligencia artificial que le brinde una segunda "
                 "opinión o prediagnóstico sobre un ECG?", "Sí 57.7 % · Tal vez 23.1 % · No 19.2 %"],
           ["4", "¿Le resultaría útil que el sistema marque automáticamente las zonas del ECG donde "
                 "detecta anomalías?", "Sí 69.2 % · No 30.8 %"],
           ["5", "¿Con qué frecuencia recibe pacientes que han olvidado su historial clínico o "
                 "estudios previos?", "Siempre 34.6 % · Frecuentemente 34.6 % · A veces 23.1 % · "
                                      "Nunca 7.7 %"],
           ["6", "¿La falta de adherencia al tratamiento es una causa principal de recaídas en sus "
                 "pacientes?", "Sí 57.7 % · No 30.8 % · Tal vez 11.5 %"],
           ["7", "¿Considera indispensable que el sistema genere reportes en PDF?",
            "Sí 46.2 % · No 30.8 % · Tal vez 23.1 %"],
           ["8", "¿Qué tan importante es acceder a los datos de sus pacientes desde fuera del "
                 "consultorio?", "Indispensable 53.8 % · Regular 42.3 % · No indispensable 3.8 %"],
           ["9", "¿Prefiere visualizar los datos del paciente en tablas numéricas o en gráficos de "
                 "tendencia?", "Tablas 70.8 % · Gráficas 29.2 % (n = 24)"],
           ["10", "¿Estaría dispuesto a validar manualmente el diagnóstico sugerido por la IA?",
            "Sí 56.0 % · No 28.0 % · Tal vez 16.0 % (n = 25)"],
           ["11", "¿Utiliza alguna herramienta para calcular el riesgo cardiovascular?",
            "Sí 50.0 % · No 42.3 % · Tal vez 7.7 %"],
           ["12", "¿Cómo prefiere que el sistema le presente la predicción de riesgo?",
            "Probabilidad porcentual 65.4 % · Clasificación categórica 34.6 %"],
           ["13", "¿Es un requisito exportar los informes y el ECG analizado en PDF o JSON?",
            "Sí 65.4 % · No 23.1 % · Tal vez 11.5 %"],
           ["14", "¿Cuánto tiempo invertiría en capacitación para usar el software?",
            "Menos de 30 minutos 69.2 % · Entre 1 y 2 horas 30.8 %"],
           ["15", "¿Necesita compartir el expediente de un paciente con otro colega para una "
                  "interconsulta?", "Sí 92.3 % · No 7.7 %"],
           ["16", "¿Qué garantías necesitaría el modelo para que confiara en su interpretación? "
                  "(abierta)", "18 respuestas sustantivas; entre sus temas, que el médico "
                               "conserve la autoridad final"]],
          [1.0, 9.0, 6.5])
    h2(doc, "Anexo F. Repositorio y documentos del proyecto")
    p(doc, "El código, los contratos y la documentación están en el repositorio del proyecto, en "
      "GitHub (diegoelizalde4/Proyecto-Titulacion-Ceti). Los documentos que complementan este "
      "reporte son el Project Charter (versión 2.8), el documento de Enmaquetado, el documento de "
      "Pruebas de Software (versión 1.2), el análisis de necesidades, el documento del módulo de "
      "inteligencia artificial (docs/ia), con la evaluación sin fuga, y los documentos de estudio "
      "de arquitectura, despliegue, seguridad, frontend y backend, datos, visión artificial y "
      "base de datos "
      "(docs/estudio). El registro de cambios de cada versión está en docs/cambios/ y el "
      "cálculo de costos, en docs/proyecto-doc/costos/.")
