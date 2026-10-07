# -*- coding: utf-8 -*-
"""Capítulo IV. Resultados."""
from doclib import figura, h1, h2, h3, p, tabla


def build(doc):
    h1(doc, "Capítulo IV. Resultados")
    analisis(doc)
    puesta_en_marcha(doc)
    conclusiones(doc)


def analisis(doc):
    h2(doc, "4.1 Análisis de resultados")
    p(doc, "Los resultados se presentan en el orden de los objetivos: primero el modelo, después "
      "el lector de fotografías, las mediciones y el sistema completo. Al final se contrastan con "
      "las hipótesis y se discuten los problemas de método, las limitaciones y el trabajo futuro.")

    h3(doc, "4.1.1 Desempeño del modelo")
    p(doc, "El modelo 1.2.0 se evaluó dos veces. La evaluación original partió el conjunto de "
      "datos por imagen y dio una exactitud de 0.970 ± 0.010 en validación cruzada y de 0.968 en "
      "el conjunto de prueba, con los 48 infartos agudos de la prueba reconocidos. El 27 de "
      "septiembre una evaluación extendida encontró que el conjunto de datos repite archivos: "
      "las 927 imágenes son 490 electrocardiogramas distintos, y las 239 de infarto agudo son "
      "30 archivos copiados hasta ocho veces. Con la partición por imagen, 119 de las 186 "
      "imágenes de prueba tenían su copia exacta en el entrenamiento, y el modelo acertó todas "
      "esas. Las cifras que valen son las de la evaluación con cada electrocardiograma una sola "
      "vez.")
    tabla(doc, "Métricas del modelo 1.2.0 con y sin copias en la evaluación",
          ["Métrica", "Partición por imagen (con copias)", "ECG distintos (sin fuga)", "Meta"],
          [["Exactitud en validación cruzada", "0.970 ± 0.010", "0.903 ± 0.019", "≥ 0.85"],
           ["Exactitud en prueba o fuera de pliegue", "0.968", "0.904 (0.875 a 0.927)", ""],
           ["F1 macro", "0.965", "0.85", ""],
           ["ROC-AUC uno contra el resto", "0.999", "0.987", ""],
           ["Sensibilidad infarto agudo (MI)", "1.00", "0.60 (0.41 a 0.77)", "≥ 0.95"],
           ["Sensibilidad latido anormal (HB)", "0.91", "0.95", ""],
           ["Sensibilidad historial de infarto (PMI)", "0.94", "0.81", ""],
           ["Sensibilidad normal", "1.00", "0.95", ""]],
          [5.6, 3.9, 3.9, 3.1],
          nota="Con copias: validación cruzada de cinco particiones y prueba con 186 imágenes. "
               "Sin fuga: validación cruzada 5 × 5 y predicción fuera de pliegue sobre 490 "
               "electrocardiogramas distintos; intervalos de confianza al 95 %.")
    figura(doc, "rep-confusion-sinfuga.png", "Matriz de confusión del modelo sin fuga", 9.5,
           nota="Predicción fuera de pliegue sobre 490 electrocardiogramas distintos. Filas: "
                "clase real; columnas: clase predicha.")
    p(doc, "Sin fuga, los errores se concentran en el latido anormal como clase de destino: 13 "
      "historiales de infarto y 8 infartos agudos se clasificaron así. De los 30 infartos "
      "agudos, 18 se reconocieron y 2 se clasificaron como normales, que es el error que el "
      "ciclo DMAIC definió como crítico. Con tan pocos infartos distintos, el intervalo de la "
      "sensibilidad va de 0.41 a 0.77. Bajar el umbral de esa clase a 0.2 la subiría a 0.83 con "
      "seis falsos positivos, pero la cifra es optimista mientras el umbral no se fije con "
      "validación anidada. El modelo desplegado no se ha reentrenado.")
    p(doc, "Estas cifras se obtuvieron con imágenes de un solo hospital y un solo formato, así que "
      "describen el desempeño en ese dominio. La prueba con fotografías reales de otro equipo, que "
      "se analiza a continuación, es la que dice cuánto de ese desempeño sobrevive fuera de él.")

    h3(doc, "4.1.2 El lector frente a fotografías reales")
    p(doc, "Se probaron las 20 fotografías originales que los usuarios subieron desde la aplicación "
      "entre el 13 y el 23 de septiembre. Dos no eran electrocardiogramas: el retrato que motivó "
      "el cambio y una captura de pantalla de un video. Nueve eran imágenes del conjunto de datos "
      "(dos subidas como archivo y siete fotografiadas de la hoja o de la pantalla) y nueve, "
      "fotografías de hojas del electrocardiógrafo de un hospital.")
    tabla(doc, "Resultado del lector con las 20 fotografías reales",
          ["Grupo", "Fotos", "Resultado"],
          [["No son ECG (retrato y captura de video)", "2", "2 rechazadas por falta de papel "
                                                            "milimétrico"],
           ["Imágenes del conjunto de datos (archivo o fotografía)", "9", "7 leídas en 3 × 4 + 1; 1 rechazada "
                                                        "por filas partidas; 1 sin filas "
                                                        "reconocibles"],
           ["Hojas del hospital (3 × 4 + 3, 2.5 mm/mV y 10 mm/mV)", "9",
            "7 leídas en su formato (incluida la hoja doblada); en 2 se perdió una tira de "
            "ritmo; 2 rechazadas por filas cortadas"],
           ["**Total de hojas**", "**18**", "**14 leídas y 4 rechazadas con motivo**"]],
          [6.3, 1.5, 8.7])
    p(doc, "El pipeline por capas que estaba desplegado antes había aceptado el retrato como un "
      "electrocardiograma con prediagnóstico, y la primera versión del lector nuevo rechazaba "
      "como formato ambiguo cinco de las nueve hojas del hospital. Con la versión final ninguna "
      "imagen que no fuera ECG pasó y todas las hojas leídas salieron en su formato correcto. "
      "Las cuatro hojas rechazadas pidieron otra foto con un motivo que el paciente puede "
      "entender, en lugar de producir un prediagnóstico sobre derivaciones equivocadas.")
    figura(doc, "rep-sintetica-3x4-3.jpg", "Formato del hospital reproducido en una hoja "
           "sintética: 3 × 4 con tres tiras de ritmo a 2.5 mm/mV", 15.0,
           nota="Hoja generada por el banco de pruebas. El lector ubicó las seis filas, eligió "
                "3 × 4 + 3 por las marcas de cambio de derivación y midió la ganancia con el pulso.")
    tabla(doc, "Evolución del lector con las mismas 20 fotografías",
          ["Versión", "No-ECG aceptadas", "Hojas leídas", "Rechazadas", "Fallas del programa"],
          [["Pipeline por capas (desplegado hasta el 23 de septiembre)", "Al menos el retrato",
            "No se midió", "No se midió", "No se midió"],
           ["Primera versión del lector nuevo (23 de septiembre)", "0 de 2", "11 de 18",
            "6 (5 por formato ambiguo)", "1"],
           ["Versión desplegada (24 de septiembre)", "0 de 2", "14 de 18", "4, con motivo", "0"]],
          [5.4, 2.8, 2.8, 3.0, 2.5],
          nota="Para el pipeline por capas sólo se registró el caso del retrato, que es el que "
               "reportó el usuario; no se volvió a correr con todas las fotografías.")
    p(doc, "Entre la primera versión del lector nuevo y la desplegada hubo cuatro cambios, cada "
      "uno motivado por una fotografía concreta. La búsqueda del pulso se amplió a las cuatro "
      "ganancias y se midió en su propia línea base, lo que permitió reconocer los pulsos de "
      "2.5 mm. Las marcas impresas donde cambia la derivación resolvieron el formato de seis "
      "filas. Una fila partida pasó a tomar los extremos de la fila completa más cercana. Y se "
      "corrigió una falla que detenía el programa cuando una franja de la imagen no tenía "
      "trazo. Otros dos intentos, un umbral con histéresis y rechazar derivaciones con poco "
      "trazo, se probaron y se descartaron porque empeoraban la lectura de otras imágenes: el "
      "segundo rechazaba 4 de 120 imágenes limpias del conjunto de datos.")
    p(doc, "El banco de 120 hojas sintéticas fotografiadas (semilla 7) completó la prueba. El "
      "lector leyó 69 y en 65 eligió el formato correcto. La versión anterior leía 98, pero "
      "nombraba mal las derivaciones en 10; con la versión nueva ese error bajó a 4, a cambio de "
      "pedir otra foto más seguido. El equipo consideró mejor ese intercambio, porque un "
      "prediagnóstico sobre derivaciones cruzadas puede engañar al médico y una foto rechazada "
      "sólo le cuesta al paciente tomarla otra vez.")

    h3(doc, "4.1.3 Mediciones frente a lo impreso por el equipo")
    p(doc, "Nueve de las fotografías del hospital corresponden a cinco hojas que traen impresas "
      "las mediciones del electrocardiógrafo. La tabla compara esas mediciones con las que el "
      "sistema obtuvo de la fotografía.")
    tabla(doc, "Mediciones del sistema frente a las impresas por el electrocardiógrafo",
          ["Hoja", "Fotos leídas", "FC (lpm)", "QRS (ms)", "QT (ms)", "Eje QRS"],
          [["A (2.5 mm/mV)", "3 de 3", "81 → 81 a 82", "98 → 87 a 88", "372 → 321 a 362", "71° → 87°"],
           ["B", "2 de 2", "83 → 75 y 85", "84 → 87 y 88", "334 → 313 a 318", "78° → 71° y −106°"],
           ["C (doblada)", "1 de 1", "72 → 75", "84 → 88", "412 → 343", "44° → 37°"],
           ["D", "1 de 1", "93 → 90", "128 → 122", "366 → 354", "−36° → −39°"],
           ["E", "0 de 2", "", "", "", ""]],
          [2.7, 2.2, 2.6, 2.6, 3.2, 3.2],
          nota="Primer valor: impreso por el equipo; después de la flecha: medido por el sistema "
               "en cada fotografía.")
    p(doc, "La frecuencia quedó dentro de ±3 lpm en seis de las siete fotografías leídas; en una "
      "salió 8 lpm abajo. El QRS quedó dentro de ±11 ms en todas. El QT salió entre 10 y 69 ms "
      "más corto, con la mayor diferencia en la hoja doblada. La razón es de método: el equipo "
      "mide un QT global, del QRS más temprano a la T más tardía de las doce derivaciones "
      "superpuestas, y el sistema lo mide derivación por derivación. El eje del QRS coincidió "
      "dentro de 16° en cinco de seis casos; en una foto salió a −106°, un error que el panel no "
      "puede detectar solo. El PR y el eje P casi nunca se pudieron medir en estas hojas, porque "
      "a 2.5 mm/mV la onda P mide menos de un milímetro. Por todo esto el panel presenta las "
      "mediciones como apoyo y advierte que, si la hoja trae las del equipo, esas son más "
      "exactas.")
    p(doc, "En el banco sintético, donde la respuesta es exacta, la frecuencia tuvo un error "
      "mediano de 1.1 lpm (percentil 90 de 3.9), el QRS de 10 ms, el QT de 38 ms y el eje del QRS "
      "de 11°.")

    h3(doc, "4.1.4 Contraste con los objetivos y las hipótesis")
    tabla(doc, "Cumplimiento de los objetivos específicos",
          ["Objetivo", "Resultado", "Cumplido"],
          [["1. Lector de fotografías que rechace lo que no es ECG", "14 de 18 hojas reales leídas; "
                                                                   "2 de 2 no-ECG rechazadas", "Sí"],
           ["2. Clasificador con exactitud ≥ 0.85 y sensibilidad MI ≥ 0.95",
            "0.903 sin fuga; sensibilidad MI 0.60", "Parcial"],
           ["3. Mediciones comparables con las impresas", "FC y QRS cercanas; QT sistemáticamente "
                                                         "corto; PR poco disponible", "Parcial"],
           ["4. API REST con seguridad", "Autenticación en dos pasos, roles, bitácora; 222 pruebas",
            "Sí"],
           ["5. Panel web del médico", "Cola de riesgo, estudio, validación, expediente, citas, "
                                      "recetas y mensajes", "Sí"],
           ["6. Aplicación del paciente", "APK 1.4.0 para Android 7 o superior", "Sí"],
           ["7. Despliegue con inferencia < 5 s", "En Azure; 2.1 a 4.6 s por foto en la "
                                                 "computadora de desarrollo", "Sí"]],
          [5.8, 8.2, 2.5])
    p(doc, "Los objetivos y resultados clave que el equipo fijó al inicio permiten medir el "
      "avance con los mismos indicadores con que se planeó.")
    tabla(doc, "Objetivos y resultados clave al cierre",
          ["Objetivo", "Resultado clave", "Meta", "Resultado"],
          [["Clasificador confiable", "Exactitud en validación cruzada sin fuga", "≥ 0.85",
            "0.903"],
           ["Clasificador confiable", "Sensibilidad del infarto agudo", "≥ 0.95",
            "0.60 (no cumplido)"],
           ["Aprender señal clínica", "Morfología sola frente a modelo completo", "Diferencia ≤ 0.02",
            "0.906 frente a 0.903"],
           ["Costo de inferencia bajo", "Tiempo por fotografía en procesador común", "< 5 s",
            "2.1 a 4.6 s"],
           ["Trazabilidad clínica", "Flujo completo persistente tras reiniciar", "100 %",
            "Verificado con PostgreSQL"],
           ["Calidad del código", "Pruebas en integración continua", "Suite en verde",
            "512 pruebas en verde el 5 de octubre"],
           ["Pertinencia clínica", "Encuestas y entrevistas", "2 encuestas y 1 entrevista",
            "3 encuestas y 2 entrevistas"]],
          [3.8, 5.4, 3.2, 4.1])
    p(doc, "La **hipótesis H1** se confirmó en parte: la señal reconstruida permitió clasificar "
      "con exactitud de 0.903 evaluada sin copias, pero se perdieron 12 de 30 infartos agudos, "
      "y la sensibilidad de 0.60 queda lejos de la meta. La **hipótesis H2** se confirmó: sólo "
      "con rasgos de calibración el modelo quedó cerca del azar (0.333, con el pipeline por "
      "capas) y, ya sin copias, sólo con morfología rindió igual que el completo (0.906 frente a "
      "0.903). La "
      "**hipótesis H3** se confirmó en su primera parte (todas las imágenes que no son ECG se "
      "rechazaron) y en parte la segunda: se leyeron 14 de 18 hojas, y las cuatro restantes se "
      "rechazaron en lugar de leerse mal. La **hipótesis H4** se confirmó para la frecuencia y el "
      "QRS y se refutó para el QT con el método actual.")

    h3(doc, "4.1.5 Problemas metodológicos encontrados")
    p(doc, "Cinco problemas cambiaron el rumbo del trabajo y se registran porque dejan "
      "aprendizajes. El primero fue el desfase entre entrenamiento y servicio: el modelo de "
      "junio se evaluó con 0.97 de exactitud, pero en producción recibía rasgos calculados con "
      "otra versión del código y su exactitud real era de 0.81. Se detectó comparando rasgos "
      "de las mismas imágenes con los dos caminos, y desde la versión 1.2.0 el entrenamiento y "
      "la predicción usan exactamente el mismo lector. El segundo fue que el conjunto de datos "
      "no representaba las fotografías reales: todas sus hojas tienen el mismo formato y la "
      "misma ganancia. Sólo las fotografías subidas por los usuarios revelaron el formato 3 × 4 "
      "+ 3 y la ganancia de 2.5 mm/mV. El tercero fue que la integración continua nunca se "
      "había ejecutado hasta que el documento de pruebas lo detectó el 17 de septiembre. El "
      "cuarto fue un reactivo de la encuesta B publicado con una opción sin etiqueta, que dejó "
      "21 de 30 respuestas sin interpretación posible. El quinto, y el de mayor efecto, fue que "
      "el conjunto de datos repite archivos: dos probabilidades idénticas en imágenes distintas "
      "llevaron a comparar los archivos byte por byte, y el 27 de septiembre se encontró que la "
      "partición por imagen ponía copias de la prueba en el entrenamiento. La exactitud real "
      "bajó de 0.97 a 0.90 y la sensibilidad para el infarto agudo, de 1.00 a 0.60. La lección "
      "es partir siempre por paciente o por archivo, nunca por imagen.")

    h3(doc, "4.1.6 Implicaciones, limitaciones e investigaciones futuras")
    p(doc, "La implicación principal es que una fotografía tomada con un teléfono común basta "
      "para ofrecer al médico un prediagnóstico y mediciones útiles, siempre que el sistema se "
      "guíe por el papel y sepa rechazar lo que no puede leer. El proyecto también mostró que la "
      "exactitud en un conjunto de datos limpio no garantiza nada en la foto real, y que la "
      "prueba con datos de campo debe hacerse lo antes posible.")
    p(doc, "Las limitaciones son claras. El modelo reconoce cuatro clases, y el médico "
      "entrevistado pidió taquiarritmias, bradiarritmias y alteraciones de la conducción antes de "
      "un piloto. Todo el entrenamiento proviene de un solo hospital y sólo incluye 30 infartos "
      "agudos distintos, de ahí la sensibilidad de 0.60. La prueba con fotografías "
      "reales fue pequeña. La firma de recetas es simple y no avanzada. No se midió el tiempo "
      "que la herramienta ahorra al médico. Y el sistema no es un dispositivo médico certificado.")
    tabla(doc, "Investigaciones futuras propuestas",
          ["Línea", "Por qué", "Cómo"],
          [["Ampliar las clases diagnósticas", "Lo pidió el médico entrevistado; cuatro clases "
                                               "no bastan para un piloto", "Entrenar con PTB-XL u "
                                                                           "otro conjunto con "
                                                                           "arritmias etiquetadas"],
           ["Validación externa", "El conjunto de datos es de un solo hospital",
            "Evaluar con estudios de otros equipos y poblaciones"],
           ["Reentrenar sin fuga", "El modelo desplegado se entrenó con la partición por imagen",
            "Partir por archivo, entrenar sólo con morfología y fijar el umbral del infarto con "
            "validación anidada"],
           ["QT global", "El QT sale de 10 a 69 ms corto",
            "Superponer las derivaciones simultáneas y medir del QRS más temprano a la T más tardía"],
           ["Comprobación de Einthoven y Goldberger", "Detectaría derivaciones cruzadas que hoy "
                                                     "pasan", "Usarla como compuerta de rechazo"],
           ["Tiempo ahorrado", "Es el supuesto del análisis de costos", "Medir la lectura con y "
                                                                       "sin la herramienta"],
           ["Entrada de señal digital", "La médica entrevistada la preferiría a costo similar",
            "Aceptar archivos del electrocardiógrafo además de la foto"],
           ["Piloto en un hospital privado", "Nadie que decida la compra ha confirmado el interés",
            "Suscripción por hospital con bandas de volumen"]],
          [4.2, 5.8, 6.5])


def puesta_en_marcha(doc):
    h2(doc, "4.2 Aplicación del proyecto o puesta en marcha del prototipo")
    p(doc, "El prototipo opera integrado en Microsoft Azure, región México Central, desde el 12 "
      "de septiembre de 2026. La versión que describe este reporte se desplegó el 24 de "
      "septiembre con el servicio de IA en su versión 4 (modelo 1.2.0), el backend en su versión "
      "7 y el frontend en su versión 8; el 5 de octubre las tres seguían en ejecución. Esa "
      "última versión quitó al paciente el prediagnóstico de la IA, que ahora sólo ve el "
      "resultado validado, y añadió alertas de riesgo alto: al paciente le indica qué "
      "precauciones tomar y al médico le llega en tiempo real. El script de despliegue verificó "
      "cada componente: la IA quedó en ejecución y sana, el backend respondió que la IA estaba "
      "conectada, el frontend sirvió el código nuevo, y las rutas protegidas respondieron 401 "
      "sin sesión.")
    tabla(doc, "Recursos del prototipo en Azure",
          ["Recurso", "Servicio de Azure", "Configuración"],
          [["Servicio de IA", "Container Apps", "1 vCPU, 2 GiB; ingreso sólo interno; clave de "
                                                "servicio"],
           ["API REST", "Container Apps", "0.5 vCPU, 1 GiB; HTTPS; una réplica"],
           ["Panel web", "Container Apps", "nginx; se apaga sin tráfico (0 a 2 réplicas)"],
           ["Base de datos", "Database for PostgreSQL flexible", "B1ms, PostgreSQL 16"],
           ["Fotos y archivos", "Blob Storage", "Contenedor de ECG con borrado a 90 días; "
                                                "contenedor de expedientes"],
           ["Imágenes de Docker", "Container Registry", "Nivel básico"],
           ["Registros", "Log Analytics", "Registros de los contenedores"],
           ["Presupuesto", "Cost Management", "30 USD al mes con alertas al 50 y 90 %; el gasto "
                                              "real es de unos 40 USD (sección 1.4.2)"]],
          [3.6, 5.0, 7.9])
    p(doc, "La validación integrada se hizo en tres niveles. Las pruebas automatizadas "
      "comprobaron cada componente contra su contrato. La prueba de extremo a extremo recorrió "
      "en el navegador el flujo del médico: comprobar que la contraseña sola no abre el panel, "
      "configurar el autenticador, abrir el expediente y autorizar un prediagnóstico. Y en el "
      "teléfono de un "
      "integrante se verificó que el escaneo y la subida del estudio funcionan contra el "
      "backend desplegado. Las capturas de este reporte se tomaron con el sistema completo "
      "funcionando en local con datos de demostración, sin usar datos de pacientes.")
    figura(doc, "rep-pacientes.png", "Lista de pacientes con sus acciones", 15.5,
           nota="Captura del sistema con datos de demostración.")
    p(doc, "La seguridad se midió con las verificaciones del script de despliegue y con pruebas "
      "automatizadas: la contraseña sola nunca da sesión, un token de renovación inválido "
      "responde 401, las rutas de administración y de estudios responden 401 sin sesión, y el "
      "backend no arranca en producción con secretos de desarrollo. El servicio de IA no tiene "
      "dirección pública. Las fotos se sirven sólo con enlaces firmados de vigencia corta.")
    p(doc, "La escalabilidad descansa en la separación de componentes. El servicio de IA no "
      "guarda estado, así que se pueden añadir réplicas sin cambiar código. El frontend ya "
      "escala a cero y a dos réplicas. El backend corre con una réplica porque algunos "
      "contadores de seguridad (intentos fallidos) viven en memoria; para escalarlo habría que "
      "llevarlos a la base de datos. El análisis de costos mostró que el gasto es casi todo "
      "fijo, de modo que atender a más médicos baja el costo por estudio.")
    p(doc, "La aplicación del paciente se distribuye como archivo instalable para Android 7 o "
      "superior, en teléfonos de 32 y 64 bits. La versión 1.4.0 se publicó en el repositorio del "
      "proyecto el 24 de septiembre y se instala encima de la anterior sin perder la sesión, "
      "porque conserva el paquete y la firma.")


def conclusiones(doc):
    h2(doc, "4.3 Conclusiones")
    p(doc, "El proyecto cumplió su objetivo general en el nivel de prototipo. CardioDetect lee la "
      "fotografía de un electrocardiograma impreso, reconstruye las doce derivaciones, mide la "
      "frecuencia, los intervalos y los ejes, propone una de cuatro clases con sus razones y "
      "deja la decisión al médico, dentro de un sistema con expediente, citas, recetas, mensajes "
      "y una aplicación para el paciente, desplegado en la nube.")
    p(doc, "Evaluado con cada electrocardiograma una sola vez, el modelo alcanzó una exactitud "
      "de 0.903, pero reconoce sólo seis de cada diez infartos agudos, porque el conjunto de "
      "datos tiene 30 infartos distintos. Esa sensibilidad es el pendiente principal del modelo "
      "y la razón por la que la validación del médico es obligatoria. El experimento de control "
      "demostró que aprende la forma del trazado y no el modo de digitalizarlo. El lector guiado por el papel rechazó todas las "
      "imágenes que no eran electrocardiogramas y leyó 14 de 18 hojas reales, incluida una "
      "doblada y un formato distinto al del entrenamiento. La frecuencia y el QRS medidos en la "
      "foto se acercaron a los del equipo; el QT todavía no.")
    p(doc, "El aprendizaje más importante fue de método. Una exactitud alta en un conjunto de "
      "datos limpio no dice cómo se comportará el sistema con una foto real: el retrato que salió "
      "como electrocardiograma y las hojas del hospital que el lector no conocía sólo aparecieron "
      "cuando los usuarios subieron sus propias fotografías. Probar pronto con datos de campo, "
      "medir cada cambio con un banco de respuesta conocida y preferir el rechazo a la lectura "
      "equivocada fueron las decisiones que más mejoraron el resultado.")
    p(doc, "El proyecto también aportó a la formación del equipo. Integró cuatro tecnologías "
      "distintas bajo contratos comunes, llevó un modelo de aprendizaje automático a producción, "
      "aplicó seguridad por capas en un dominio sensible y contrastó cada supuesto con médicos. "
      "Los médicos consultados coincidieron en que la herramienta es útil siempre que el médico "
      "conserve la última palabra, que es el principio sobre el que se diseñó.")
    p(doc, "Lo que falta para que CardioDetect salga del ámbito académico está identificado: más "
      "clases diagnósticas, validación con datos de otros hospitales, un QT global, firma "
      "electrónica avanzada, la certificación sanitaria y un piloto con una institución que "
      "confirme el modelo de costos. El prototipo deja resuelta la parte más difícil de "
      "ingeniería, que es convertir una fotografía en una señal confiable y decir con claridad "
      "cuándo no lo es.")
