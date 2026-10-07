# -*- coding: utf-8 -*-
"""Capítulo II. Marco teórico."""
from doclib import figura, h1, h2, h3, p, tabla


def build(doc):
    h1(doc, "Capítulo II. Marco teórico")
    estado_del_arte(doc)
    teoria(doc)
    tecnologias(doc)


def estado_del_arte(doc):
    h2(doc, "2.1 Estado del arte del proyecto o prototipo")
    p(doc, "La revisión se ordenó con las cuatro preguntas que propone la guía: quién hizo cada "
      "estudio, cuándo publicó sus resultados, qué hizo y dónde. Se revisaron los trabajos "
      "académicos que marcaron el campo y las dos soluciones comerciales más cercanas a "
      "CardioDetect.")
    tabla(doc, "Trabajos y soluciones revisados",
          ["Quién", "Cuándo", "Qué", "Dónde"],
          [["Hannun et al.", "2019", "Red neuronal profunda que clasifica 12 ritmos en ECG de una "
                                    "derivación con desempeño comparable al de cardiólogos "
                                    "(91 232 registros)", "Stanford e iRhythm, Estados Unidos"],
           ["Khan, Hussain y Malik", "2021", "Conjunto de imágenes de ECG de 12 derivaciones "
                                            "etiquetadas en infarto, latido anormal, historial "
                                            "de infarto y normal", "Instituto de Cardiología Ch. "
                                            "Pervaiz Elahi, Multán, Pakistán"],
           ["Herman et al. (PMcardio)", "2024", "Modelo que detecta el infarto por oclusión en "
                                               "fotografías de ECG; AUC de 0.94 contra angiografía",
            "Evaluación internacional; empresa Powerful Medical, Eslovaquia"],
           ["Reyna et al. (PhysioNet)", "2024", "Reto internacional de digitalización y "
                                               "clasificación de imágenes de ECG; generador de "
                                               "imágenes sintéticas ECG-Image-Kit",
            "Computing in Cardiology; organizado desde Emory University, Estados Unidos"],
           ["Idoven (Willem)", "2018 a la fecha", "Plataforma en la nube que analiza señales de "
                                                  "ECG digitales y se integra a expedientes",
            "Madrid, España"],
           ["Cook, Oh y Pusic", "2020", "Revisión sistemática de la precisión con que los "
                                       "médicos interpretan el ECG", "Mayo Clinic, Estados Unidos"]],
          [3.3, 1.8, 7.2, 4.2])
    p(doc, "**La inteligencia artificial en el ECG.** El trabajo de Hannun et al. (2019), "
      "publicado en *Nature Medicine*, mostró que una red neuronal entrenada con 91 232 registros "
      "de una derivación clasifica doce clases de ritmo con un desempeño comparable al de "
      "cardiólogos. A partir de ahí la literatura siguió dos caminos. Uno trata la imagen o la "
      "señal de extremo a extremo con redes profundas, que tienen gran capacidad pero piden "
      "muchos datos, tarjetas gráficas y ofrecen poca explicación. El otro reconstruye primero "
      "la señal, extrae rasgos clínicos y los clasifica con un modelo más simple. CardioDetect "
      "sigue el segundo camino.")
    p(doc, "**La digitalización del papel.** Buena parte de los estudios que se toman en el mundo "
      "siguen impresos. El reto PhysioNet 2024 se dedicó a digitalizarlos, con el argumento de "
      "que los ECG en papel capturan la variedad de la enfermedad cardiovascular en distintas "
      "poblaciones y épocas, y que los algoritmos actuales no pueden aprender de ellos (Reyna et "
      "al., 2024). El reto publicó un generador de imágenes con arrugas, sombras, rotaciones y "
      "anotaciones, lo que muestra la dificultad central del problema: la foto real está lejos "
      "de la hoja limpia. Esa misma idea llevó al equipo a construir su propio banco de hojas "
      "sintéticas fotografiadas (sección 3.3).")
    p(doc, "**PMcardio.** Es una aplicación móvil que interpreta fotografías de ECG impresos. Su "
      "modelo *Queen of Hearts* detecta el infarto por oclusión, incluidos casos sin la "
      "elevación del segmento ST que exige el criterio clásico. En su evaluación internacional "
      "se entrenó con 18 616 ECG de 10 543 pacientes y alcanzó un AUC de 0.94, con sensibilidad "
      "de 81 % frente a 33 % de los criterios clásicos (Herman et al., 2024). Se usa como segunda "
      "opinión en el punto de atención y no gestiona expediente ni recetas.")
    p(doc, "**Idoven.** Su plataforma Willem ofrece cardiología como servicio en la nube, está "
      "certificada como dispositivo médico clase IIa en Europa y se integra con expedientes "
      "clínicos mediante APIs. Trabaja con señales digitales en formatos como HL7 o DICOM, así "
      "que deja fuera a las clínicas que sólo imprimen.")
    tabla(doc, "Posición de CardioDetect frente a las soluciones de referencia",
          ["Criterio", "PMcardio", "Idoven (Willem)", "CardioDetect"],
          [["Entrada", "Foto de ECG en papel", "Señal digital (HL7, DICOM)", "Foto de ECG en papel"],
           ["Despliegue", "Aplicación móvil", "Nube", "App del paciente y web del médico en la nube"],
           ["Explicación", "Limitada", "Moderada", "Zonas marcadas, mediciones y rasgos fuera de rango"],
           ["Gestión clínica", "Triaje", "Análisis y estratificación",
            "Expediente, citas, recetas y mensajes"],
           ["Decisión", "Resultado al usuario", "Resultado o apoyo",
            "Validación médica obligatoria"],
           ["Costo", "Suscripción", "Empresarial", "40 USD al mes medidos; 57 a 152 a precio de lista; sin GPU"]],
          [3.0, 3.8, 4.2, 5.5])
    p(doc, "La brecha que deja la revisión es la de una plataforma que parta de la fotografía, "
      "explique su propuesta, la integre al expediente y deje la decisión al médico, con un costo "
      "que una institución mexicana pueda pagar. El proyecto se propuso cubrirla en el nivel de "
      "prototipo.")


def teoria(doc):
    h2(doc, "2.2 Teoría fundamental")
    h3(doc, "2.2.1 El electrocardiograma de doce derivaciones")
    p(doc, "El electrocardiograma registra la actividad eléctrica del corazón con electrodos en "
      "la piel. Las seis derivaciones de los miembros (I, II, III, aVR, aVL y aVF) miran el corazón "
      "en el plano frontal y las seis precordiales (V1 a V6) en el horizontal. El equipo mide "
      "directamente I y II y calcula las otras cuatro de los miembros con las relaciones de "
      "Einthoven y Goldberger: III = II − I, y aVR + aVL + aVF = 0. Por eso esas seis derivaciones "
      "no son independientes. El proyecto implementó esa comprobación para detectar lecturas "
      "que cruzan derivaciones, aunque todavía no la usa para rechazar una foto (sección 4.1).")
    p(doc, "Cada latido deja una secuencia de ondas. La onda P corresponde a la despolarización "
      "de las aurículas; el complejo QRS, a la de los ventrículos; la onda T, a su repolarización. "
      "Entre ellas se miden intervalos: el PR va del inicio de la P al inicio del QRS, el QRS "
      "dura lo que la despolarización ventricular y el QT va del inicio del QRS al final de la T. "
      "El segmento ST, entre el final del QRS y el inicio de la T, se eleva o se deprime en el "
      "infarto agudo.")
    tabla(doc, "Mediciones del ECG y rango habitual en adultos",
          ["Medición", "Qué representa", "Rango habitual"],
          [["Frecuencia ventricular", "Latidos por minuto, por la mediana de los intervalos R-R",
            "60 a 100 lpm"],
           ["Intervalo PR", "Conducción de las aurículas a los ventrículos", "120 a 200 ms"],
           ["Duración del QRS", "Despolarización de los ventrículos", "60 a 110 ms"],
           ["QT corregido (QTc)", "Repolarización ajustada a la frecuencia", "350 a 460 ms"],
           ["Eje del QRS", "Dirección media de la despolarización en el plano frontal",
            "−30° a 90°"]],
          [4.0, 7.5, 5.0],
          nota="Rangos con los que el panel del médico marca un valor fuera de lo habitual. "
               "La interpretación de cada valor corresponde al médico.")
    p(doc, "El conjunto de datos con que se entrenó el modelo agrupa los estudios en cuatro "
      "clases. La tabla describe cada una y el tipo de hallazgo que se espera en el trazo. La "
      "etiqueta la pusieron los especialistas del hospital de origen; el modelo aprende a "
      "reproducirla, no a diagnosticar cada entidad por separado.")
    tabla(doc, "Clases diagnósticas del conjunto de datos",
          ["Clase", "Significado", "Hallazgos típicos en el ECG"],
          [["MI", "Infarto agudo de miocardio: el músculo cardiaco está perdiendo irrigación en "
                  "este momento", "Elevación o depresión del segmento ST, ondas T invertidas o "
                                  "picudas, en derivaciones que corresponden a una región del "
                                  "corazón"],
           ["PMI", "Historial de infarto: el paciente tuvo un infarto en el pasado",
            "Ondas Q patológicas y pérdida de la onda R, con el segmento ST ya sin elevación "
            "aguda"],
           ["HB", "Latido anormal: alteraciones del ritmo o de la conducción",
            "Latidos prematuros, intervalos R-R irregulares o complejos de forma distinta"],
           ["Normal", "Sin alteración", "Ritmo regular, intervalos y ejes dentro del rango "
                                        "habitual"]],
          [1.8, 6.2, 8.5],
          nota="Descripción general con fines de contexto. La interpretación clínica corresponde "
               "al médico.")
    p(doc, "La diferencia entre MI y PMI es la que más importa para el triaje: el primero es "
      "una urgencia y el segundo, una secuela. Por eso la meta de sensibilidad se fijó para el "
      "infarto agudo, y el panel pone al frente de la cola los estudios que el modelo clasifica "
      "así.")
    h3(doc, "2.2.2 El papel milimétrico como sistema de referencia")
    p(doc, "El ECG se imprime sobre papel con cuadrícula de 1 mm y líneas gruesas cada 5 mm. Con "
      "la velocidad estándar de 25 mm por segundo, un milímetro horizontal equivale a 40 ms; con "
      "la ganancia estándar de 10 mm por milivoltio, un milímetro vertical equivale a 0.1 mV. Al "
      "inicio de cada fila el equipo imprime un pulso de calibración de 1 mV. Algunos equipos "
      "usan otras ganancias: el electrocardiógrafo del hospital cuyas hojas se fotografiaron "
      "durante las pruebas imprime a 2.5 mm por milivoltio, de modo que el pulso mide 2.5 mm y "
      "no 10. Este sistema de referencia es lo que permite reconstruir la señal desde una "
      "imagen: si se sabe cuántos píxeles mide un milímetro, cada píxel del trazo se convierte en "
      "segundos y milivoltios.")
    p(doc, "La conversión es directa. Si en la imagen un milímetro mide p píxeles en "
      "horizontal, una columna x del trazo corresponde al tiempo t = x / (25 · p) segundos, "
      "contado desde el inicio de la fila. Si un milímetro mide q píxeles en vertical y la "
      "ganancia es G milímetros por milivoltio, un punto a y píxeles por encima de la línea "
      "base corresponde a V = y / (G · q) milivoltios. Con p = q = 7 píxeles por milímetro, "
      "que es la resolución típica de una fotografía de teléfono reducida a 2000 píxeles de "
      "lado, un píxel equivale a 5.7 ms y a 0.014 mV con la ganancia estándar. Con la ganancia "
      "de 2.5 mm/mV un píxel vale 0.057 mV, cuatro veces más, y por eso las ondas pequeñas, "
      "como la P, se pierden en el grosor del trazo.")
    tabla(doc, "Equivalencias de la cuadrícula del ECG",
          ["Elemento de la hoja", "Medida en papel", "Equivalencia física"],
          [["Cuadro pequeño (horizontal)", "1 mm", "40 ms a 25 mm/s"],
           ["Cuadro grande (horizontal)", "5 mm", "200 ms"],
           ["Cuadro pequeño (vertical)", "1 mm", "0.1 mV a 10 mm/mV; 0.4 mV a 2.5 mm/mV"],
           ["Pulso de calibración", "10 mm de alto (ganancia estándar)", "1 mV"],
           ["Fila completa", "250 mm", "10 s"],
           ["Derivación en formato 3 × 4", "62.5 mm", "2.5 s"],
           ["Derivación en formato 6 × 2", "125 mm", "5 s"]],
          [5.5, 5.0, 6.0])
    h3(doc, "2.2.3 Corrección del QT por la frecuencia")
    p(doc, "El QT se acorta cuando el corazón late más rápido, así que se compara corregido. Bazett "
      "(1920) propuso dividirlo entre la raíz cuadrada del intervalo R-R en segundos; Fridericia "
      "(1920), entre su raíz cúbica. Hodges et al. (1983) mostraron que una corrección lineal con "
      "la frecuencia se comporta mejor en frecuencias altas: QTc = QT + 1.75 × (FC − 60). El "
      "equipo del hospital usado en las pruebas imprime el QTc de Hodges, y CardioDetect reporta "
      "los tres.")
    h3(doc, "2.2.4 Procesamiento de la imagen y de la señal")
    p(doc, "Para encontrar la cuadrícula en una fotografía se aprovecha que es periódica: la "
      "autocorrelación de un bloque de la imagen tiene máximos en múltiplos del paso de las "
      "líneas, y el paso es el mismo en las dos direcciones. Para separar el trazo del papel se "
      "usa un umbral, que el método de Otsu (1979) elige de modo que las dos clases de píxeles "
      "queden lo más separadas posible. Para seguir el trazo a lo largo de una fila, donde "
      "puede haber huecos o cruces con la cuadrícula, se usa programación dinámica al estilo del "
      "algoritmo de Viterbi (1967): de todos los caminos posibles se elige el de menor costo, "
      "que aquí es el que menos salta entre una columna y la siguiente.")
    p(doc, "Sobre la señal, los complejos QRS se detectan por la energía de la pendiente, idea "
      "que viene del algoritmo de Pan y Tompkins (1985). La biblioteca NeuroKit2 (Makowski et al., "
      "2021) reúne rutinas validadas para limpiar la señal, ubicar las ondas y calcular "
      "intervalos, amplitudes y variabilidad. De cada derivación se obtienen así rasgos "
      "numéricos que describen su morfología.")
    h3(doc, "2.2.5 Aprendizaje supervisado con árboles potenciados")
    p(doc, "Un clasificador supervisado aprende a asignar una etiqueta a partir de ejemplos ya "
      "etiquetados. XGBoost (Chen y Guestrin, 2016) construye una secuencia de árboles de "
      "decisión en la que cada árbol corrige los errores de los anteriores (*gradient boosting*). "
      "Rinde muy bien con datos tabulares de tamaño moderado, se entrena en minutos y predice en "
      "milisegundos en un procesador común. Frente a una red profunda, pide menos datos y "
      "permite ver qué rasgos pesaron en la decisión. Como en medicina un falso negativo pesa más "
      "que un falso positivo, el entrenamiento usó pesos balanceados por clase para favorecer la "
      "sensibilidad de las clases menos representadas.")
    p(doc, "La calidad del modelo se midió con validación cruzada estratificada de cinco "
      "particiones repetida cinco veces sobre los electrocardiogramas distintos del conjunto de "
      "datos, de modo que una imagen y su copia nunca quedaran una para entrenar y la otra para "
      "probar (sección 4.1.1). Las métricas fueron la "
      "exactitud, el F1 macro (promedio de F1 de las cuatro clases), el área bajo la curva ROC y "
      "la sensibilidad por clase, que es la fracción de casos reales de una clase que el modelo "
      "reconoce.")
    p(doc, "Para una clase dada, un verdadero positivo (VP) es un estudio de esa clase que el "
      "modelo reconoce; un falso negativo (FN), uno de esa clase que el modelo asigna a otra; y "
      "un falso positivo (FP), uno de otra clase que el modelo asigna a esta. Con esas cuentas "
      "se definen las métricas de la tabla siguiente. En el contexto clínico la sensibilidad del "
      "infarto agudo es la más importante, porque un falso negativo significa que un infarto "
      "pasó como otra cosa.")
    tabla(doc, "Métricas de evaluación del modelo",
          ["Métrica", "Fórmula", "Qué responde"],
          [["Exactitud", "aciertos / total de estudios", "¿Qué fracción de los estudios clasificó "
                                                         "bien?"],
           ["Sensibilidad (recall)", "VP / (VP + FN)", "¿De los casos reales de la clase, cuántos "
                                                       "reconoció?"],
           ["Precisión", "VP / (VP + FP)", "¿De los que asignó a la clase, cuántos lo eran?"],
           ["F1", "2 · precisión · sensibilidad / (precisión + sensibilidad)",
            "Balance entre las dos anteriores"],
           ["F1 macro", "Promedio del F1 de las cuatro clases", "Desempeño sin favorecer a la "
                                                                "clase más numerosa"],
           ["AUC ROC", "Área bajo la curva de sensibilidad contra falsos positivos",
            "¿Qué tan bien separa una clase del resto, con cualquier umbral?"],
           ["Puntaje z", "(x − μ) / σ, con μ y σ de la clase Normal", "¿Qué tan lejos de lo normal "
                                                                     "está un rasgo?"]],
          [3.4, 6.6, 6.5])
    h3(doc, "2.2.6 Explicación de las predicciones y validación humana")
    p(doc, "Para que el médico pueda contrastar una propuesta, el sistema debe mostrarle de dónde "
      "sale. El marco SHAP de Lundberg y Lee (2017) asigna a cada rasgo una contribución a la "
      "predicción con base en los valores de Shapley. CardioDetect usa además una explicación "
      "más directa para el médico: compara cada rasgo con la población normal del conjunto de "
      "entrenamiento y marca en la imagen las derivaciones donde el rasgo se aleja más de tres "
      "desviaciones estándar.")
    p(doc, "El aprendizaje automático con humano en el ciclo (*Human-in-the-Loop*) integra a una "
      "persona experta en las decisiones del sistema. La revisión de Mosqueira-Rey et al. (2023) "
      "distingue esquemas en los que el sistema conserva el control y otros en los que el experto "
      "lo tiene. CardioDetect pertenece a los segundos: el modelo propone y el médico autoriza, "
      "rechaza o corrige, con su nombre registrado. La encuesta C recogió la misma exigencia: "
      "cinco de seis médicos preferirían una herramienta que explique su conclusión aunque sea "
      "algo menos exacta.")
    h3(doc, "2.2.7 Marco normativo")
    p(doc, "La NOM-024-SSA3-2012 regula los sistemas de información de registro electrónico para "
      "la salud y el intercambio de información entre ellos (Secretaría de Salud, 2012). Pide "
      "identificar al usuario, controlar el acceso, conservar la trazabilidad y proteger la "
      "confidencialidad. El proyecto aplicó esos principios con autenticación en dos pasos, "
      "control de acceso por rol, bitácora de auditoría y cifrado en tránsito. La norma pide "
      "firma electrónica avanzada para documentos como la receta; el prototipo usa una firma "
      "simple con segunda contraseña, y esa diferencia se declara como limitación.")
    h3(doc, "2.2.8 Normas de calidad de referencia")
    p(doc, "La calidad del proyecto se organizó tomando como referencia normas internacionales "
      "de la Organización Internacional de Normalización y de la Comisión Electrotécnica "
      "Internacional. Ninguna se certificó ni se auditó: se usaron como marco para decidir qué "
      "controlar y cómo documentarlo. ISO 9001 aportó el pensamiento basado en riesgos, la "
      "información documentada, el control de cambios y la acción correctiva (International "
      "Organization for Standardization [ISO], 2015). ISO/IEC 25010 dio el modelo de calidad "
      "del producto con el que se clasificaron y verificaron los requerimientos no funcionales "
      "(ISO, 2023). ISO/IEC/IEEE 29119-3 fijó los campos de la documentación de pruebas (ISO, "
      "2021), e ISO/IEC 27001 orientó los controles de seguridad (ISO, 2022). Las normas de "
      "dispositivos médicos, ISO 14971 para la gestión de riesgos (ISO, 2019), IEC 62304 para el "
      "ciclo de vida del software (International Electrotechnical Commission, 2015) e ISO 13485 "
      "para el sistema de calidad (ISO, 2016), marcan lo que faltaría para usar el sistema en la "
      "práctica clínica.")
    tabla(doc, "Normas ISO e IEC que el proyecto tomó como referencia",
          ["Norma", "Qué toma el proyecto", "Dónde se aplicó", "Grado"],
          [["ISO 9001:2015", "Riesgos (6.1), información documentada (7.5), diseño (8.3), "
                             "cambios (8.5.6), medición (9.1), acción correctiva (10.2)",
            "Matriz de riesgos, solicitudes de cambio, OKR, notas de cada ronda y registro de "
            "defectos", "Referencia"],
           ["ISO/IEC 25010:2023", "Nueve características de calidad del producto",
            "Requerimientos no funcionales y su evidencia (tabla siguiente)", "Referencia"],
           ["ISO/IEC/IEEE 29119-3:2021", "Especificación de casos, plan y reporte de pruebas",
            "Documento de Pruebas: 283 casos con matriz de trazabilidad", "Aplicada"],
           ["ISO/IEC 27001:2022", "Controles 5.15, 5.17, 8.5, 8.15, 8.24, 8.25 y 8.31 del "
                                  "anexo A", "Roles, segundo factor, bitácora, cifrado y "
                                             "entornos separados", "Referencia"],
           ["ISO 14971:2019", "Peligros clínicos, control y riesgo residual",
            "Falso negativo de infarto, compuertas de validez, validación humana y alerta de "
            "riesgo alto", "Parcial"],
           ["IEC 62304:2006+AMD1:2015", "Clases de seguridad del software y su ciclo de vida",
            "No se aplicó; la exige el registro como dispositivo médico", "Pendiente"],
           ["ISO 13485:2016", "Sistema de calidad de dispositivos médicos",
            "No se aplicó; condición de la certificación sanitaria", "Pendiente"]],
          [3.6, 5.0, 5.6, 2.3], tam=8.5)
    tabla(doc, "Características de ISO/IEC 25010:2023 y su evidencia en el proyecto",
          ["Característica", "Evidencia"],
          [["Adecuación funcional", "Pruebas por endpoint, de componentes y de punta a punta"],
           ["Eficiencia de desempeño", "3.1 s de media por fotografía (2.1 a 4.6 s), por debajo "
                                       "de los 5 s pedidos"],
           ["Compatibilidad", "Contrato OpenAPI compartido por la web, la app y el backend"],
           ["Capacidad de interacción", "Flujo de validación pensado para aprenderse en menos "
                                        "de 30 minutos"],
           ["Fiabilidad", "Compuertas de validez, persistencia en PostgreSQL y prueba de humo"],
           ["Seguridad", "Roles, segundo factor, secretos fuera del repositorio y bitácora"],
           ["Mantenibilidad", "512 pruebas automatizadas e integración continua"],
           ["Flexibilidad", "Contenedores y contratos: Laravel se cambió por Node sin tocar los "
                            "clientes"],
           ["Protección", "Validación humana obligatoria; el paciente no ve el prediagnóstico "
                          "sin revisión"]],
          [5.0, 11.5], tam=9)


def tecnologias(doc):
    h2(doc, "2.3 Tecnologías aplicadas")
    p(doc, "La selección de tecnologías siguió tres criterios: que el equipo pudiera mantenerlas, "
      "que corrieran sin hardware especializado y que tuvieran documentación y comunidad. El "
      "cambio más importante respecto al plan inicial fue abandonar Laravel y Kotlin: el backend "
      "se escribió en Node.js con TypeScript y la aplicación en React Native, de modo que la web "
      "y el móvil comparten lenguaje y tipos con la API.")
    tabla(doc, "Tecnologías usadas por componente",
          ["Componente", "Tecnologías", "Para qué"],
          [["Inteligencia artificial", "Python 3.12, OpenCV, NumPy, SciPy, NeuroKit2, XGBoost, "
                                       "FastAPI", "Leer la foto, medir, clasificar y servir la "
                                                  "predicción"],
           ["API REST", "Node.js 20, Express, TypeScript, Zod, PostgreSQL 16, Server-Sent Events",
            "Orquestar el flujo, validar entradas, guardar datos y avisar en tiempo real"],
           ["Panel web", "React 18, Vite, TypeScript, React Router; nginx", "Interfaz del médico y "
                                                                            "del administrador"],
           ["Aplicación móvil", "React Native 0.86, Expo SDK 57, ML Kit Document Scanner, "
                                "notificaciones locales", "Captura del estudio, avisos y consulta "
                                                          "del paciente"],
           ["Almacenamiento", "Azure Blob Storage", "Fotos de ECG y archivos del expediente"],
           ["Infraestructura", "Docker, Azure Container Apps, Azure Container Registry, "
                               "Azure Database for PostgreSQL", "Ejecutar los servicios en la nube"],
           ["Calidad", "pytest, Vitest, Testing Library, Jest, Cucumber, Playwright, Newman, "
                       "GitHub Actions", "Pruebas automatizadas e integración continua"],
           ["Seguridad", "TOTP (RFC 6238), JWT, scrypt, AES-256-GCM", "Autenticación en dos "
                                                                     "pasos, sesiones y cifrado"]],
          [3.6, 7.4, 5.5])
    figura(doc, "rep-diag-stack.png", "Pila tecnológica de CardioDetect", 15.5,
           nota="Elaboración propia. Versiones del sistema desplegado el 24 de septiembre de 2026.")
    p(doc, "La inteligencia artificial se separó en un servicio propio porque sus dependencias "
      "(OpenCV, NeuroKit2, XGBoost) y su consumo de memoria son distintos de los de la API, y "
      "porque así puede escalar por separado. El servicio sólo es alcanzable desde la red "
      "interna de Azure y exige una clave de servicio. La base de datos es PostgreSQL por su "
      "soporte de tipos JSON, sus restricciones y su oferta administrada en Azure. Las imágenes "
      "no se guardan en la base de datos sino en Blob Storage, y se sirven con enlaces firmados "
      "de vigencia corta.")
