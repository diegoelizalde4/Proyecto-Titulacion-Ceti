# -*- coding: utf-8 -*-
"""Capítulo III. Diseño y desarrollo del proyecto."""
from doclib import figura, h1, h2, h3, lista, p, tabla


def build(doc):
    h1(doc, "Capítulo III. Diseño y desarrollo del proyecto")
    observacion(doc)
    descripcion_general(doc)
    diseno_y_experimentacion(doc)
    pruebas(doc)


# ---------------------------------------------------------------------------
def observacion(doc):
    h2(doc, "3.1 Observación de fenómeno a resolver")
    p(doc, "El equipo recogió datos de cuatro fuentes para describir el fenómeno con evidencia y "
      "no sólo con la percepción inicial: encuestas a médicos y a población general, dos "
      "entrevistas a médicos, el conjunto de datos de entrenamiento y las fotografías que los "
      "usuarios subieron al sistema desplegado.")
    tabla(doc, "Fuentes de datos para observar el fenómeno",
          ["Instrumento", "Participantes", "Fecha", "Qué se buscó"],
          [["Encuesta A (cuestionario en línea, 16 reactivos)", "26 médicos",
            "19 de enero y 7 de septiembre de 2026", "Validar el problema y medir la aceptación "
                                                     "de un prediagnóstico con IA"],
           ["Encuesta B (4 reactivos)", "30 personas de la población general",
            "7 de septiembre de 2026", "Acceso del paciente a un teléfono con internet y manejo "
                                      "de indicaciones"],
           ["Encuesta C (exploratoria)", "6 médicos", "9 a 11 de septiembre de 2026",
            "Responsabilidad, explicabilidad y riesgos de la IA"],
           ["Entrevista estructurada (36 reactivos)", "Médico en formación en cardiología",
            "8 de septiembre de 2026", "Alcance clínico, punto de uso y viabilidad"],
           ["Entrevista abierta con demostración", "Médica jubilada con práctica pública y privada",
            "Septiembre de 2026", "Valoración del sistema funcionando y costo para el médico"],
           ["Conjunto de datos de Khan y Hussain (2021)", "928 imágenes de ECG de 12 derivaciones "
                                                         "(490 distintas)",
            "Publicado en 2021", "Entrenar y evaluar el modelo"],
           ["Fotografías subidas desde la aplicación", "20 fotografías originales",
            "13 a 23 de septiembre de 2026", "Probar el lector con fotos reales de celular"]],
          [4.5, 3.8, 3.4, 4.8],
          nota="Muestreo no probabilístico por conveniencia. Participación voluntaria y anónima; "
               "los instrumentos no recabaron datos que identifiquen a las personas.")
    h3(doc, "3.1.1 Lo que dijeron los médicos")
    p(doc, "La encuesta A confirmó dos de las tres dimensiones del problema. La brecha "
      "tecnológica quedó clara (el 61.5 % no usa software de expedientes) y también la "
      "fragmentación del seguimiento (el 69.2 % recibe pacientes sin su historial). La demora en "
      "la lectura se confirmó sólo a medias: la mitad dijo que le resta tiempo y el 30.8 % lo "
      "negó. Por eso el valor del sistema se planteó más en priorizar los casos críticos y en "
      "explicar la propuesta que en ahorrar minutos.")
    tabla(doc, "Resultados principales de la encuesta A (n = 26)",
          ["Reactivo", "Resultado"],
          [["No usa software para expedientes cardiológicos", "61.5 %"],
           ["La lectura manual del ECG le resta tiempo con el paciente", "50.0 %"],
           ["Recibe siempre o con frecuencia pacientes sin su historial", "69.2 %"],
           ["Confiaría en un prediagnóstico de IA (sí / tal vez / no)", "57.7 % / 23.1 % / 19.2 %"],
           ["Le sería útil que el sistema marque las zonas anómalas", "69.2 %"],
           ["Prefiere la predicción como probabilidad porcentual", "65.4 %"],
           ["Necesita compartir el expediente con otro colega", "92.3 %"],
           ["Dedicaría menos de 30 minutos a capacitarse", "69.2 %"]],
          [11.5, 5.0])
    p(doc, "Varios resultados cambiaron el diseño. Como la mayoría prefirió la probabilidad a la "
      "etiqueta, el estudio muestra la confianza de cada clase en porcentaje. Como el 92.3 % pidió "
      "interconsulta, se añadió la opción de compartir y de transferir un paciente a otro médico. "
      "Y como casi siete de cada diez no dedicarían más de media hora a capacitarse, las "
      "pantallas se diseñaron para entenderse sin manual.")
    p(doc, "Las dos entrevistas se contradijeron en un punto importante. El médico en formación "
      "usaría la herramienta después de su propia lectura, como verificación, y no la "
      "recomendaría en urgencias. La médica jubilada, en cambio, le vio más valor justo en "
      "urgencias, donde el programa podría ir analizando los estudios mientras el médico atiende "
      "a otro paciente. Las dos coincidieron en que la inteligencia artificial debe quedar bajo "
      "supervisión médica y en que el costo decide la adopción. De la segunda entrevista salió "
      "el análisis de costo por estudio del capítulo I; de la primera, la advertencia de que "
      "cuatro clases no bastan para un piloto clínico.")
    h3(doc, "3.1.2 El conjunto de datos")
    p(doc, "El conjunto de Khan y Hussain (2021) reúne imágenes de ECG de 12 derivaciones tomadas "
      "con equipos EDAN SERIES-3 en un hospital de cardiología de Pakistán, anonimizadas y "
      "etiquetadas por especialistas. Todas tienen el mismo formato: 3 × 4 con una tira de ritmo, "
      "cuadrícula rosa, 25 mm/s y 10 mm/mV. La carpeta trae 928 imágenes de electrocardiograma y "
      "el lector nuevo leyó 927; en la restante sólo encontró dos filas de trazo. El 27 de "
      "septiembre, al comparar las imágenes byte por byte, el equipo encontró que muchas son "
      "copias exactas de otras con distinto nombre: las 927 corresponden a 490 "
      "electrocardiogramas distintos. La tabla da las dos cuentas.")
    tabla(doc, "Imágenes leídas y electrocardiogramas distintos por clase",
          ["Clase", "Descripción", "Imágenes", "ECG distintos", "Parte de los distintos"],
          [["Normal", "Sin alteración", "284", "142", "29.0 %"],
           ["MI", "Infarto agudo de miocardio", "239", "30", "6.1 %"],
           ["HB", "Latido anormal", "232", "232", "47.3 %"],
           ["PMI", "Historial de infarto", "172", "86", "17.6 %"],
           ["**Total**", "", "**927**", "**490**", "**100 %**"]],
          [2.0, 5.3, 2.6, 3.0, 3.6],
          nota="Cada infarto agudo aparece hasta ocho veces; las imágenes normales y de historial "
               "de infarto, dos veces. Ningún archivo se repite en dos clases.")
    p(doc, "Contadas por imagen, las clases parecían casi equilibradas. Sin las copias, el infarto "
      "agudo, que es la clase más importante para el triaje, pasa de una cuarta parte de las "
      "imágenes al 6 % de los electrocardiogramas. Ese hallazgo cambió la forma de evaluar el "
      "modelo (sección 4.1.1).")
    h3(doc, "3.1.3 Las fotografías reales")
    p(doc, "La observación más reveladora llegó después del despliegue. Al revisar las 20 "
      "fotografías que se subieron desde la aplicación entre el 13 y el 23 de septiembre, el "
      "equipo encontró tres situaciones que el conjunto de datos no contenía. Una fotografía de "
      "la cara de una persona había salido como electrocardiograma, porque la versión anterior "
      "del lector partía cualquier imagen en doce recuadros fijos y tomó una ceja por trazo. Una "
      "hoja doblada había producido derivaciones corridas. Y el electrocardiógrafo de un "
      "hospital de la zona imprime en un formato distinto: 3 × 4 con tres tiras de ritmo y a "
      "2.5 mm/mV, cuatro veces menos ganancia que la del conjunto de datos. Esas fotografías "
      "traen impresas en el encabezado las mediciones del equipo, lo que permitió usarlas como "
      "referencia. Las fotos se guardaron fuera del repositorio porque contienen datos de "
      "pacientes, y en este reporte sólo se usan sus cifras.")


# ---------------------------------------------------------------------------
def descripcion_general(doc):
    h2(doc, "3.2 Descripción general del proyecto o prototipo")
    p(doc, "CardioDetect tiene cuatro componentes que se comunican por contratos. El paciente "
      "fotografía su estudio con la aplicación; la API guarda la imagen y la envía al servicio "
      "de inteligencia artificial; el servicio devuelve la clase propuesta, su probabilidad, las "
      "zonas anómalas y las mediciones, o bien un rechazo con su motivo; el médico revisa el "
      "estudio en el panel web y decide. Sólo entonces el paciente ve el resultado. Mientras "
      "tanto el paciente no ve la propuesta de la IA; si el estudio es de riesgo alto, el médico "
      "recibe una alerta en tiempo real y el paciente, las precauciones que debe tomar.")
    figura(doc, "rep-diag-arquitectura.png", "Arquitectura de CardioDetect desplegada en Azure", 15.5,
           nota="Elaboración propia. Nombres de los recursos y versiones al 6 de octubre de 2026.")
    figura(doc, "rep-diag-flujo-hitl.png", "Flujo de validación con el médico en el ciclo", 15.5,
           nota="Elaboración propia.")
    p(doc, "El proyecto se desarrolló entre enero y octubre de 2026. La tabla siguiente "
      "resume el cronograma real, reconstruido con las fechas de los instrumentos y de los "
      "cambios registrados en el repositorio de código.")
    tabla(doc, "Cronograma de actividades",
          ["Periodo", "Actividad", "Entregable"],
          [["Enero de 2026", "Planteamiento del problema; primera tanda de la encuesta A (7 respuestas)",
            "Propuesta del proyecto"],
           ["Febrero y marzo de 2026", "Estado del arte, requerimientos y alcance",
            "Project Charter 1.0 (5 de marzo)"],
           ["Mayo de 2026", "Creación del repositorio y organización del trabajo", "Repositorio"],
           ["6 al 16 de junio", "Diseño de pantallas web y móvil (estados de error, carga y vacío); "
                                "plan de desarrollo, Sprint 0 y contratos de integración",
            "Diseños y contratos OpenAPI"],
           ["16 al 24 de junio", "Pipeline de IA por capas, arnés de degradaciones, entrenamiento "
                                 "y notebook técnico", "Modelo 1.0 y notebook"],
           ["3 de julio", "Compuerta de validez de señal; backend en Node y frontend en React con "
                          "pruebas y CI; prototipo móvil en Expo", "Plataforma integrada local"],
           ["1 al 8 de septiembre", "Modelo de seguridad; PostgreSQL e imagen persistida; captura "
                                    "con cámara; segunda tanda de encuestas y entrevistas",
            "Documento técnico y documento de pruebas"],
           ["12 y 13 de septiembre", "Despliegue en Azure; expediente, citas, recetas y Blob "
                                     "Storage; autenticación en dos pasos", "Sistema en la nube; APK 1.0"],
           ["18 de septiembre", "Panel de administración, mensajes, modelo 1.1.0, avisos al "
                                "paciente, cuadrícula de pantallas", "Versión desplegada; APK 1.2.0"],
           ["21 de septiembre", "Corrección de defectos, Project Charter 2.5, README",
            "Charter y enmaquetado"],
           ["23 y 24 de septiembre", "Eliminación de estudios, lector de fotos por papel "
                                     "milimétrico, mediciones, modelo 1.2.0, panel y bandeja nuevos",
            "Versión desplegada; APK 1.3.0; este reporte"],
           ["24 de septiembre (tarde)", "El paciente deja de ver el prediagnóstico de la IA; "
                                        "alertas de riesgo alto en tiempo real",
            "Versión desplegada; APK 1.4.0"],
           ["27 de septiembre", "Evaluación extendida del modelo: archivos repetidos en el conjunto "
                                "de datos; cifras sin fuga", "Documento del módulo de IA"],
           ["5 de octubre", "Gasto real de Azure, presupuesto detallado y normas de calidad; "
                            "documentos de visión artificial y de base de datos; integración "
                            "continua en verde", "Project Charter 2.8"],
           ["6 de octubre", "Diagramas y capturas de este reporte rehechos con el sistema "
                            "desplegado", "Este reporte actualizado"]],
          [3.3, 8.7, 4.5])
    p(doc, "Los meses de julio y agosto tuvieron poca actividad registrada: el equipo los dedicó "
      "a la documentación de titulación y el desarrollo se retomó en septiembre. La mayor parte "
      "del código se escribió en septiembre, cuando las decisiones de arquitectura ya estaban "
      "fijadas por los contratos de junio.")
    p(doc, "El equipo aplicó Scrum adaptado a su tamaño. La tabla muestra cómo se instanciaron "
      "sus roles, eventos y artefactos. En la práctica, uno de los integrantes escribió la mayor "
      "parte del código de los cuatro componentes y los otros dos se concentraron en el análisis, "
      "la documentación y la validación con usuarios; la división por componentes se conservó "
      "para los documentos de titulación. Esa realidad hizo que el trabajo se planeara como "
      "secuencial y que las pruebas automatizadas sustituyeran a la revisión cruzada de código.")
    tabla(doc, "Instanciación de Scrum en el proyecto",
          ["Elemento", "Cómo se aplicó"],
          [["Product Owner", "Diego Alejandro Elizalde Ortiz, responsable del backlog y de la "
                             "priorización"],
           ["Scrum Master", "Rol rotativo; facilitó las ceremonias y retiró impedimentos"],
           ["Equipo de desarrollo", "Los tres integrantes, organizados por flujo: IA, backend y "
                                    "seguridad, web y móvil"],
           ["Sprint", "Dos semanas, con entregables verificables definidos al inicio"],
           ["Eventos", "Planificación, seguimiento asíncrono, revisión con demostración para los "
                       "asesores y retrospectiva"],
           ["Artefactos", "Product Backlog, Sprint Backlog e incremento en GitHub"],
           ["Definición de terminado", "Código en el repositorio, pruebas automatizadas en verde, "
                                       "documentación y despliegue verificado"]],
          [4.2, 12.3])
    p(doc, "Los cambios de alcance se manejaron como solicitudes formales. Cada hallazgo de una "
      "encuesta o entrevista que pedía algo nuevo se registró con su origen, su tipo y quién debía "
      "aprobarlo. Así entraron la interconsulta entre médicos, el cálculo de costo por estudio y "
      "la explicación de cada predicción, y quedaron diferidas, con su justificación, la captura "
      "rápida para urgencias y la exportación a otros sistemas hospitalarios.")


# ---------------------------------------------------------------------------
def diseno_y_experimentacion(doc):
    h2(doc, "3.3 Diseño y experimentación de las etapas del proyecto o prototipo")
    h3(doc, "3.3.1 Estrategia de la investigación")
    p(doc, "La investigación fue **aplicada**, porque buscó resolver un problema concreto con "
      "tecnología existente. En la parte técnica fue **experimental**: se variaron el lector de "
      "imágenes y el modelo y se midió su efecto sobre variables definidas. En la parte de campo "
      "fue **descriptiva y transversal**: las encuestas y entrevistas describieron la situación "
      "en un momento, sin intervenir. Inició en enero de 2026 con el planteamiento del problema. "
      "La versión del sistema que describe este reporte se desplegó el 24 de septiembre de 2026, "
      "y la evaluación del modelo sin copias y la documentación siguieron hasta el 5 de octubre.")
    p(doc, "La gestión combinó varios enfoques, cada uno donde aportaba más. Scrum organizó el "
      "desarrollo en iteraciones de dos semanas con un responsable del backlog (Schwaber y "
      "Sutherland, 2020). Kanban limitó el trabajo en curso de un equipo pequeño y ordenó la "
      "cola de estudios por validar (Anderson, 2010). Los objetivos y resultados clave, "
      "herederos de la administración por objetivos de Drucker (1954), fijaron las metas "
      "medibles del modelo y del sistema. Design Thinking guió el diseño de las pantallas desde "
      "la empatía con el médico (Brown, 2008). Y el ciclo DMAIC de Six Sigma se aplicó al "
      "modelo, donde un falso negativo es el defecto crítico (Pande et al., 2000).")
    p(doc, "El trabajo se hizo en Guadalajara, Jalisco. El desarrollo ocurrió en los equipos de "
      "cómputo personales de los integrantes; la ejecución, en la región México Central de "
      "Microsoft Azure; y las pruebas de campo, con médicos de hospitales públicos y privados de "
      "la zona que respondieron en línea o fueron entrevistados.")
    tabla(doc, "Recursos utilizados",
          ["Tipo", "Recurso", "Uso"],
          [["Materiales", "Conjunto de datos público de 928 imágenes (490 electrocardiogramas "
                          "distintos); bibliotecas de código abierto",
            "Entrenamiento y construcción del sistema"],
           ["Físicos", "Computadora de desarrollo con Windows 10 (procesador de 4 núcleos, sin "
                       "tarjeta gráfica dedicada); teléfono Samsung Galaxy M35 con Android 16",
            "Programar, entrenar y probar la aplicación"],
           ["Financieros", "Crédito de 100 USD de Azure for Students (gasto real de unos 40 USD al "
                           "mes); Claude Pro, 20 USD al mes más IVA (sección 1.4.2)",
            "Despliegue en la nube y asistente de programación"],
           ["Humanos", "Tres integrantes; cuatro asesores: Aldo Maciel Ruiz Arévalo, Jorge "
                       "Luis Baca Bravo, Dayri Alejandra Cruz Melendrez y, en la revisión "
                       "metodológica, Blanca Ruth Sandoval Alvarez; 62 personas encuestadas y "
                       "dos médicos entrevistados", "Desarrollo, asesoría y validación"]],
          [2.6, 8.4, 5.5])
    p(doc, "Las variables del experimento técnico se definieron así. La **variable "
      "independiente** fue la versión del sistema (lector y modelo). Las **variables "
      "dependientes** fueron la exactitud y la sensibilidad por clase del modelo, la fracción de "
      "hojas leídas con las derivaciones en su lugar, la fracción de imágenes que no son ECG "
      "correctamente rechazadas y la diferencia entre las mediciones del sistema y las impresas "
      "por el equipo. Se **controlaron** la partición de los datos (semilla fija y por "
      "electrocardiograma distinto), los hiperparámetros del modelo y el conjunto de fotografías "
      "de prueba, que fue el mismo para comparar versiones.")
    tabla(doc, "Variables e indicadores",
          ["Variable", "Definición operacional", "Instrumento"],
          [["Exactitud", "Estudios bien clasificados entre total", "Validación cruzada 5 × 5 sobre "
                                                                  "490 ECG distintos"],
           ["Sensibilidad por clase", "Casos de la clase reconocidos entre casos reales de la clase",
            "Predicción fuera de pliegue de la misma validación"],
           ["Hojas leídas", "Hojas con las 12 derivaciones en su lugar entre hojas fotografiadas",
            "Fotografías reales y 120 hojas sintéticas"],
           ["Rechazo de no-ECG", "Imágenes que no son ECG rechazadas entre imágenes que no son ECG",
            "Fotografías reales, retratos, paisajes, capturas y documentos"],
           ["Error de medición", "Diferencia absoluta con lo impreso por el equipo (lpm o ms)",
            "Hojas de hospital con mediciones impresas"],
           ["Latencia", "Tiempo de procesamiento de una fotografía", "Registro del servicio"]],
          [3.6, 7.2, 5.7])

    h3(doc, "3.3.2 Contratos primero")
    p(doc, "Antes de programar, el equipo congeló tres contratos: el esquema de la base de datos, "
      "la especificación OpenAPI de la API REST y el contrato del servicio de inteligencia "
      "artificial, con los códigos de error y el formato de la respuesta. Con los contratos "
      "estables, cada componente avanzó contra simulaciones de los demás. La decisión evitó la "
      "integración tardía, y cuando el backend cambió de Laravel a Node.js el contrato no se "
      "movió: la web y la aplicación siguieron funcionando sin cambios.")
    figura(doc, "rep-diag-erd.png", "Modelo de datos", 15.5,
           nota="Elaboración propia con web/backend/src/store/schema.sql. Las 19 tablas, agrupadas "
                "por dominio; las líneas marcan las relaciones principales y en las demás la llave "
                "foránea se indica con una flecha.")
    p(doc, "El esquema tiene 19 tablas. Las centrales son usuarios, pacientes, estudios, "
      "predicciones y validaciones; alrededor están las recetas y su catálogo de medicamentos, "
      "la bitácora de auditoría, las notas y archivos del expediente, el horario y las citas, "
      "los dispositivos de confianza, las categorías diagnósticas, la relación entre pacientes y "
      "médicos (para compartir), los avisos, los mensajes y los anuncios. El esquema se amplía de "
      "forma idempotente al arrancar el backend, de modo que cada versión nueva agrega sus "
      "columnas sin un paso manual de migración.")

    h3(doc, "3.3.3 Lectura de la fotografía")
    p(doc, "La lectura de la imagen fue la etapa con más experimentación. La primera versión "
      "(junio) trabajaba por capas: detectaba la cuadrícula rosa del conjunto de datos, partía la "
      "hoja en recuadros fijos del formato 3 × 4 y medía el pulso de calibración. Funcionaba con "
      "las imágenes del conjunto de datos, pero suponía que toda imagen tenía ese formato. En "
      "septiembre se agregó una capa que enderezaba fotografías de pantalla y, tras observar las "
      "fotografías reales (sección 3.1.3), el lector se rehízo por completo para guiarse por el "
      "papel milimétrico. El proceso actual tiene siete pasos.")
    lista(doc, [
        "**Cuadrícula.** Divide la imagen en bloques de 128 píxeles y busca en cada uno una "
        "retícula cuadrada por autocorrelación. Si menos de 12 bloques, o menos del 8 % de la "
        "imagen, tienen retícula, la foto se rechaza como «sin papel milimétrico».",
        "**Escala.** Estima cuántos píxeles mide un milímetro. Como un bloque puede medir una, "
        "dos, tres, cuatro o cinco líneas finas, decide con el ancho del papel y lo confirma con "
        "el largo de las filas, que abarcan 10 s (250 mm).",
        "**Tinta.** Separa el trazo del papel por contraste relativo al fondo, para que una sombra "
        "no convierta la cuadrícula en trazo, y quita las rectas largas: cuadrícula gruesa, "
        "pliegues y bordes.",
        "**Filas.** Sigue cada fila de izquierda a derecha con programación dinámica y descarta "
        "renglones de texto, filas fuera del papel y filas sin complejos QRS.",
        "**Formato.** Decide por el número de filas entre 3 × 4 con cero a tres tiras de ritmo y "
        "6 × 2 con cero a dos. Con seis filas decide por las marcas que el equipo imprime donde "
        "cambia la derivación y por la forma del latido; si no hay certeza, pide otra foto.",
        "**Calibración.** El tiempo sale del largo de las filas y de la cuadrícula; el voltaje, "
        "del pulso de calibración, que se busca con las ganancias de 10, 5, 20 y 2.5 mm/mV.",
        "**Derivaciones.** Cada fila se corta por tiempo (2.5 s por derivación en 3 × 4 y 5 s en "
        "6 × 2). Una fila partida por una sombra o un pliegue toma los extremos de la fila "
        "completa más cercana; si ninguna está completa, la foto se rechaza.",
    ], numerada=True)
    figura(doc, "rep-lector-overlay.jpg", "Derivaciones ubicadas por el lector en una imagen del "
           "conjunto de datos", 15.5,
           nota="Imagen del conjunto de datos público de Khan y Hussain (2021). Cada recuadro "
                "de color es una derivación y la línea verde es el trazo seguido.")
    p(doc, "Para experimentar con condiciones que el conjunto de datos no tenía, el equipo "
      "construyó un banco de hojas sintéticas. Un modelo de dipolo cardiaco genera doce "
      "derivaciones con frecuencia, intervalos y ejes conocidos; el programa las dibuja sobre "
      "papel milimétrico en formato 3 × 4 o 6 × 2, con cuatro estilos de cuadrícula y ganancias "
      "de 2.5 a 10 mm/mV, y luego simula la fotografía con perspectiva, iluminación desigual, "
      "desenfoque y, si se pide, una hoja doblada. Como se conoce la respuesta, cada versión del "
      "lector se pudo medir con 120 fotografías en unos diez minutos.")
    figura(doc, "rep-sintetica-doblada-lectura.jpg", "Lectura de una hoja sintética doblada a la "
           "mitad", 15.0,
           nota="Hoja generada por el banco de pruebas. Las dos mitades tienen perspectiva distinta "
                "y la marca del pliegue cruza todas las filas.")
    p(doc, "Cada cambio del lector se decidió con datos. Por ejemplo, el equipo probó un umbral "
      "con histéresis para recuperar los trazos verticales más claros que imprimen las "
      "impresoras térmicas. En las fotografías del hospital recuperó algunas espigas, pero bajó "
      "la lectura del conjunto sintético y cambió la ganancia detectada en una hoja real, así "
      "que se descartó. En cambio, medir la línea base del pulso en su propia posición, y no en "
      "el promedio de la fila, bastó para reconocer los pulsos de 2.5 mm.")

    h3(doc, "3.3.4 Mediciones del trazo")
    p(doc, "Sobre las derivaciones leídas se calcula lo que el equipo imprime en el encabezado. "
      "La frecuencia se obtiene por consenso: la mediana de los intervalos R-R de las 12 "
      "derivaciones, o la de la tira de ritmo si coincide con ella dentro de ±15 %. En cada "
      "derivación se promedian sus latidos alineados en la onda R, lo que borra el grosor del "
      "trazo y el ruido de la foto. En ese latido promedio el QRS empieza y termina donde la "
      "pendiente cae al 12 % de la máxima, y la T termina donde la onda vuelve al 20 % de su "
      "altura. El valor global es el percentil 75 de las derivaciones que coinciden con la "
      "mediana. Un QT imposible para la frecuencia no se reporta. Los ejes se calculan con la "
      "amplitud neta de cada onda en DI y aVF.")
    figura(doc, "rep-lector-senales.jpg", "Señal reconstruida de las doce derivaciones y la tira "
           "de ritmo", 15.5,
           nota="Misma imagen de la figura anterior, en milivoltios contra segundos.")

    h3(doc, "3.3.5 Modelo de clasificación")
    p(doc, "Cada derivación reconstruida se remuestrea a 500 puntos y de ella se extraen rasgos "
      "morfológicos y clínicos con NeuroKit2 y SciPy: frecuencia, intervalos, amplitudes de las "
      "ondas, desnivel del ST y medidas de variabilidad. Con las 12 derivaciones y la tira de "
      "ritmo resultan 299 rasgos por estudio. El clasificador es XGBoost con 400 árboles de "
      "profundidad 4, tasa de aprendizaje de 0.05 y pesos balanceados por clase.")
    p(doc, "El modelo pasó por tres versiones. La 1.0 (junio) se entrenó con el pipeline por "
      "capas. En septiembre el equipo encontró que el servicio calculaba los rasgos con código "
      "más nuevo que el del entrenamiento; con esa diferencia la exactitud real había bajado a "
      "0.81, y la versión 1.1.0 se reentrenó para corregirla. La 1.2.0 se entrenó con el "
      "conjunto de datos leído por el lector nuevo, el mismo que se usa en producción, para que "
      "el modelo vea al entrenar exactamente lo que verá al predecir.")
    p(doc, "Para contrastar la hipótesis H2 se hizo un experimento de control con el pipeline por "
      "capas: se entrenó un modelo sólo con los siete rasgos de calibración (píxeles por "
      "milímetro, escalas de tiempo y voltaje y medidas del pulso) y otro sólo con rasgos "
      "morfológicos. El primero obtuvo 0.333, cerca de adivinar entre cuatro clases (0.25); el "
      "segundo rindió igual que el modelo completo. Esas cifras tenían la fuga de los archivos "
      "repetidos, pero la fuga sólo podía inflar el resultado del control de calibración, no "
      "bajarlo, así que la conclusión se sostiene: el modelo aprende la forma del trazado y no "
      "el modo en que se digitalizó.")
    p(doc, "El 27 de septiembre la comparación se repitió sin fuga, con el lector de fotos y los "
      "490 electrocardiogramas distintos, entrenando un modelo con cada grupo de rasgos. La "
      "morfología sin el nivel absoluto de voltaje dio 0.906 y el modelo completo, 0.903. El "
      "nivel absoluto solo bajó a 0.771, cuando con la fuga había dado 0.925: parte de lo que "
      "parecía un atajo era memoria de copias. La tira de ritmo no aportó (0.907 sin ella) y el "
      "desnivel del ST, solo, reconoció más infartos que el modelo completo aunque su exactitud "
      "global es la más baja. El control de calibración no se pudo repetir, porque el lector "
      "nuevo no guarda esos parámetros como rasgos.")
    figura(doc, "rep-ablacion-sinfuga.png", "Exactitud del modelo entrenado con cada grupo de "
           "rasgos, sin fuga", 15.0,
           nota="Elaboración propia con ai/evaluate_model.py (27 de septiembre de 2026). Entre "
                "paréntesis, el número de rasgos de cada grupo; la barra oscura es el modelo "
                "desplegado. Las barras de error son una desviación estándar entre las 25 "
                "particiones.")
    p(doc, "Para explicar la predicción, el servicio compara cada rasgo con la media y la "
      "desviación de la clase Normal en el conjunto de entrenamiento. Los rasgos que se alejan "
      "tres o más desviaciones se reportan como hallazgos, con la derivación a la que "
      "pertenecen y su recuadro en la imagen original.")

    h3(doc, "3.3.6 API REST y seguridad")
    p(doc, "La API se escribió en Node.js con Express y TypeScript y valida cada entrada con "
      "esquemas Zod. Sus rutas se agrupan por dominio: autenticación, pacientes, estudios, "
      "recetas, medicamentos, mensajes, citas, perfil, avisos, anuncios y administración. "
      "Cuando recibe un estudio, primero guarda la imagen en Blob Storage y después llama a la "
      "IA; si la IA rechaza la foto, el estudio queda con el motivo en palabras para el médico "
      "y el paciente. Al paciente nunca le entrega la propuesta de la IA: sus rutas devuelven "
      "sólo en qué va el estudio y, después de la validación, el diagnóstico del médico.")
    p(doc, "La misma regla que ordena la cola del panel decide qué estudio es de riesgo alto: "
      "infarto agudo propuesto con 60 % o más de probabilidad, frecuencia de 130 lpm o más o de "
      "40 o menos, o QTc de 500 ms o más. Con un estudio así, la API avisa en el momento a los "
      "médicos con acceso al paciente por una conexión de Server-Sent Events que el panel "
      "mantiene abierta, y al paciente le devuelve las precauciones que debe tomar. Se eligió "
      "ese mecanismo porque el aviso sólo va del servidor al navegador y pasa por nginx y por el "
      "ingreso de Container Apps sin configuración especial.")
    tabla(doc, "Grupos de rutas de la API REST",
          ["Dominio", "Rutas principales", "Quién las usa"],
          [["Autenticación", "/auth/login, /auth/mfa/verify, /auth/refresh, /auth/activation",
            "Médico, paciente, administrador"],
           ["Pacientes", "/patients, /patients/:id, notas, archivos, compartir y transferir",
            "Médico"],
           ["Estudios", "/studies (subir), /studies/:id, validar, reanalizar, eliminar",
            "Médico; el paciente sólo sube y ve los validados"],
           ["Recetas", "/prescriptions, firma, /medications (catálogo)", "Médico; paciente en "
                                                                          "lectura"],
           ["Mensajes", "/patients/:id/messages, /messages/threads, /me/messages",
            "Médico y paciente"],
           ["Citas", "/doctor/schedule, /appointments, /me/appointment-slots", "Médico y paciente"],
           ["Panel y avisos", "/dashboard/overview, /notifications, /events (alertas en tiempo "
                              "real), /announcements/current", "Médico y paciente"],
           ["Administración", "/admin/doctors, /admin/studies, /admin/announcements, /admin/audit, "
                              "/categories", "Administrador"]],
          [3.2, 8.3, 5.0],
          nota="El contrato completo está en docs/api/openapi.yaml del repositorio.")
    p(doc, "La seguridad se diseñó por capas. El médico entra con contraseña y un código de seis "
      "dígitos de Google Authenticator (TOTP, RFC 6238), que el backend implementa sin "
      "dependencias externas; el secreto de cada usuario se guarda cifrado con AES-256-GCM. El "
      "paciente confirma el segundo paso sólo la primera vez en un teléfono nuevo. Las sesiones "
      "usan un token de acceso de 15 minutos y un token de renovación. Cinco códigos erróneos "
      "bloquean la cuenta 15 minutos. El control de acceso por rol impide que un paciente vea "
      "datos ajenos o que un médico abra expedientes que no le pertenecen. Cada acción clínica "
      "queda en la bitácora de auditoría. En producción, el backend se niega a arrancar si "
      "detecta secretos de desarrollo o credenciales de demostración.")
    figura(doc, "rep-diag-seguridad.png", "Capas de seguridad del sistema", 15.5,
           nota="Elaboración propia. La última franja es lo que el análisis de seguridad del 24 "
                "de septiembre dejó pendiente.")

    h3(doc, "3.3.7 Panel web del médico")
    p(doc, "El panel se construyó en React con Vite. Las pantallas se diseñaron antes en "
      "maquetas, con sus estados de carga, vacío y error. La pantalla de inicio es la cola de "
      "riesgo: los estudios sin validar, primero los de riesgo alto (infarto probable, "
      "frecuencia o QTc fuera de rango) y, dentro de cada nivel, los que llevan más tiempo "
      "esperando. A un lado están las citas del día, los mensajes sin leer y las recetas en "
      "borrador. La versión anterior mostraba estadísticas; se quitaron porque no respondían la "
      "pregunta que el médico se hace al abrir el sistema: qué atender primero.")
    tabla(doc, "Fases de Design Thinking aplicadas a las interfaces",
          ["Fase", "Aplicación en CardioDetect"],
          [["Empatizar", "Análisis del trabajo del médico: estudios en papel, poco tiempo por "
                         "estudio, pacientes sin su historial"],
           ["Definir", "El problema se definió como de priorización y confianza, no de sustitución "
                       "del diagnóstico"],
           ["Idear", "Alternativas para presentar la propuesta: zonas marcadas sobre la foto frente "
                     "a un reporte de texto"],
           ["Prototipar", "Maquetas de las pantallas críticas con sus estados de carga, vacío y "
                          "error antes de programar"],
           ["Evaluar", "Encuestas, entrevistas con demostración del sistema y las observaciones de "
                       "los usuarios, que llevaron al panel y la bandeja actuales"]],
          [3.0, 13.5])
    figura(doc, "rep-panel.png", "Panel del médico con la cola de riesgo", 15.5,
           nota="Captura del sistema con datos de demostración.")
    p(doc, "La pantalla del estudio muestra la foto con las derivaciones anómalas marcadas, la "
      "probabilidad de cada clase, las mediciones del trazo con los valores fuera de rango "
      "señalados y los controles para autorizar, rechazar o corregir. Abajo explica cada "
      "hallazgo con su valor medido frente al rango normal y muestra la señal de las "
      "derivaciones anómalas. Si la IA ubicó mal las derivaciones, el médico puede acomodarlas "
      "a mano y pedir otro análisis. Si la foto no debió subirse, puede eliminar el estudio "
      "indicando el motivo, siempre que no esté validado.")
    figura(doc, "rep-estudio-arriba.png", "Estudio con el prediagnóstico, las mediciones y la "
           "decisión clínica", 15.5,
           nota="Captura del sistema. Imagen del conjunto de datos público.")
    p(doc, "La lista de pacientes muestra el nombre, la edad, el último resultado y lo pendiente "
      "de cada uno, con los botones para abrir el expediente, subir un estudio, escribirle, "
      "darle cita o hacerle una receta. La bandeja de mensajes sigue el modelo de las "
      "aplicaciones de mensajería: los pacientes a la izquierda, con su último mensaje, y la "
      "conversación a la derecha.")
    figura(doc, "rep-mensajes.png", "Bandeja de mensajes con el paciente", 15.5,
           nota="Captura del sistema con datos de demostración.")
    p(doc, "Cuando llega un estudio de riesgo alto, el panel lo anuncia aunque el médico esté en "
      "otra pantalla: una alerta roja ocupa toda la ventana con el paciente, su expediente y "
      "los motivos, suena una alarma breve y parpadea el título de la pestaña. La alerta no se "
      "cierra con un clic afuera; el médico elige abrir el estudio o dejarlo para después, y "
      "cualquiera de las dos respuestas queda en la bitácora. Si hay varias, salen una por una, "
      "la más antigua primero.")
    figura(doc, "rep-alerta-medico.png", "Alerta de riesgo alto en el panel del médico", 15.5,
           nota="Captura del sistema con datos de demostración. La paciente subió desde la "
                "aplicación una imagen de infarto del conjunto de datos público.")
    p(doc, "El administrador entra al mismo panel con otro menú: da de alta a los médicos, revisa "
      "y elimina estudios subidos por error, publica anuncios para médicos y pacientes y "
      "consulta la bitácora de auditoría.")

    h3(doc, "3.3.8 Aplicación del paciente")
    p(doc, "La aplicación se construyó en React Native con Expo. El paciente activa su cuenta "
      "con el código que le entrega su médico, define su contraseña y su autenticador, y desde "
      "ahí escanea el estudio con el escáner de documentos de ML Kit, que detecta la hoja y la "
      "recorta. En la lista de estudios cada uno dice «En revisión», «Requiere atención», «Foto "
      "sin leer» o el diagnóstico que eligió el médico; la clase que propuso la IA nunca se le "
      "muestra. También consulta sus recetas, sus citas y sus mensajes. Los avisos llegan como "
      "notificaciones locales que una tarea en segundo plano consulta cada 15 minutos, lo que "
      "evitó depender de un servicio externo de mensajería. Si la IA no pudo leer la foto, la "
      "aplicación explica el motivo y cómo tomarla de nuevo.")
    figura(doc, "rep-mob-inicio.png", "Pantalla de inicio de la aplicación del paciente", 6.5,
           nota="Captura de la aplicación con datos de demostración.")
    p(doc, "Si el estudio que acaba de subir es de riesgo alto, la aplicación le dice a pantalla "
      "completa que podría ser grave, que su médico ya recibió un aviso urgente y que todavía no "
      "es un diagnóstico. Le da los síntomas por los que debe llamar al 911 o ir a urgencias, "
      "las precauciones mientras tanto y dos botones: llamar al 911 o escribir a su médico. La "
      "misma información queda en el detalle del estudio hasta que el médico lo valida, y el "
      "aviso del teléfono sale por un canal de máxima prioridad sin mencionar el diagnóstico, "
      "porque se ve en la pantalla bloqueada.")
    figura(doc, "rep-mob-alerta.png", "Alerta de riesgo alto en la aplicación del paciente", 6.5,
           nota="Captura de la aplicación con datos de demostración.")

    h3(doc, "3.3.9 Despliegue")
    p(doc, "Cada componente se empaqueta en una imagen de Docker. Como la suscripción de "
      "estudiante no permite construir imágenes en Azure, se construyen en local, se suben a "
      "Azure Container Registry y se despliegan en Azure Container Apps dentro de un entorno "
      "con perfiles de carga. La IA tiene ingreso sólo interno; el backend y el frontend, "
      "externo con HTTPS. La base de datos es Azure Database for PostgreSQL y las imágenes van a "
      "Blob Storage con una regla que borra los estudios a los 90 días. El despliegue de cada "
      "versión se automatizó en un script que sube las imágenes, actualiza primero la IA, espera "
      "a que esté sana, actualiza el backend y el frontend y verifica cada uno sin iniciar sesión. "
      "Los secretos viven en la configuración de cada Container App y las aplicaciones descargan "
      "sus imágenes y escriben en Blob Storage con identidad administrada, sin claves en el "
      "código.")

    h3(doc, "3.3.10 Gestión de riesgos")
    p(doc, "Los riesgos se registraron desde el Project Charter con su probabilidad, su impacto y "
      "una estrategia de mitigación, y se revisaron en cada entrega. La tabla muestra los "
      "principales y su estado al 6 de octubre de 2026.")
    tabla(doc, "Riesgos principales y su estado",
          ["Riesgo", "Impacto", "Mitigación aplicada", "Estado"],
          [["R-01 Conjunto de datos insuficiente o sesgado", "Alto",
            "Banco sintético, fotografías reales y lector guiado por el papel", "Materializado: un "
                                                                               "solo hospital y "
                                                                               "archivos repetidos"],
           ["R-02 Exactitud del modelo insuficiente", "Alto", "Pesos por clase y control "
                                                              "estadístico", "Parcial: "
                                                                             "sensibilidad MI 0.60"],
           ["R-03 Costo de la nube mayor al presupuesto", "Medio", "Frontend con escala a cero; "
                                                                   "presupuesto con alertas",
            "Vigilado: el crédito alcanza hasta fines de noviembre"],
           ["R-05 Fotos reales incompatibles con el pipeline", "Medio",
            "Lector nuevo probado con 20 fotos reales; rechazo con motivo", "Mitigado en parte"],
           ["R-06 Vulnerabilidad en la API", "Crítico", "Dos pasos, roles, tokens cortos, "
                                                        "revisión de configuración", "Mitigado"],
           ["R-09 Resistencia del médico", "Alto", "Validación obligatoria y explicación en "
                                                   "pantalla", "Abierto: 19.2 % no confiaría"],
           ["R-11 Despliegue manual no reproducible", "Alto", "Scripts de despliegue con "
                                                              "verificación", "Mitigado"],
           ["R-13 Uso de la salida como diagnóstico", "Crítico", "Nada llega al paciente sin "
                                                                 "validación; aviso en pantalla",
            "Mitigado"]],
          [5.0, 1.8, 6.2, 3.5])
    h3(doc, "3.3.11 Métodos de análisis y limitaciones del método")
    p(doc, "Los datos de las encuestas se analizaron con frecuencias absolutas y relativas por "
      "reactivo; con seis respuestas, la encuesta C se reporta en conteos. El modelo se evaluó "
      "primero con validación cruzada y un conjunto de prueba separados por imagen; al descubrir "
      "las copias, se evaluó otra vez con validación cruzada repetida sobre los "
      "electrocardiogramas distintos, que es la evaluación que se reporta, con intervalos de "
      "confianza al 95 %. El lector se evaluó con dos conjuntos: las fotografías reales, que dan realismo "
      "pero son pocas, y las hojas sintéticas, que dan cantidad y respuesta exacta pero son una "
      "simulación. Las mediciones se compararon con las impresas por el equipo, que son a su vez "
      "una estimación automática y no una medición manual de un cardiólogo.")
    p(doc, "El método tiene límites que el equipo declara. Las muestras de campo son pequeñas y "
      "por conveniencia, y no representan al gremio médico. Todo el entrenamiento proviene de un "
      "solo hospital y un solo formato. Las fotografías reales se tomaron en pocos días y con "
      "pocos teléfonos. Y ninguna prueba midió todavía cuánto tiempo ahorra la herramienta al "
      "médico.")


# ---------------------------------------------------------------------------
def pruebas(doc):
    h2(doc, "3.4 Pruebas del proyecto")
    p(doc, "Las pruebas siguieron una pirámide: muchas pruebas unitarias rápidas, un grupo de "
      "pruebas de integración contra la base de datos y el almacenamiento reales en contenedores, "
      "y pocas pruebas de extremo a extremo en el navegador. Todas corren en GitHub Actions en "
      "cada cambio, con ocho trabajos que incluyen la construcción de las imágenes de Docker.")
    tabla(doc, "Pruebas automatizadas por componente (5 de octubre de 2026)",
          ["Componente", "Herramienta", "Pruebas", "Qué cubren"],
          [["Inteligencia artificial", "pytest", "150", "Lector de fotos, mediciones, modelo, "
                                                      "servicio y contrato"],
           ["API REST", "Vitest y Supertest", "222", "Rutas, permisos, flujo clínico, "
                                                   "seguridad y persistencia"],
           ["Panel web", "Vitest y Testing Library", "69", "Pantallas, formularios y estados"],
           ["Aplicación móvil", "Jest", "71", "Pantallas, sesión y subida del estudio"],
           ["**Total**", "", "**512**", ""]],
          [3.6, 4.2, 2.0, 6.7],
          nota="Además hay escenarios BDD con Cucumber contra PostgreSQL 16 y Azurite, pruebas de "
               "extremo a extremo con Playwright y una colección de Postman ejecutada con Newman.")
    figura(doc, "rep-diag-pruebas-ci.png", "Pirámide de pruebas e integración continua", 15.5,
           nota="Elaboración propia con .github/workflows/ci.yml y los conteos del 5 de octubre "
                "de 2026.")
    p(doc, "La guía pide comparar el prototipo con los requerimientos solicitados. La tabla "
      "siguiente recorre los requerimientos del Project Charter y dice cómo se verificó cada "
      "uno. Un requerimiento se da por cumplido cuando hay una prueba automatizada o una "
      "verificación documentada que lo demuestra.")
    tabla(doc, "Cumplimiento de los requerimientos",
          ["Clave", "Requerimiento", "Estado", "Evidencia"],
          [["RF-M01", "Autenticación del paciente", "Cumplido",
            "Activación con código, contraseña y autenticador; pruebas de la app y del backend"],
           ["RF-M02", "Gestión de perfil", "Cumplido", "Edición de teléfono, contacto y alergias"],
           ["RF-M03", "Carga de estudios con cámara o galería", "Cumplido",
            "Escáner ML Kit; subida verificada en el teléfono"],
           ["RF-M04", "Ver dietas y recomendaciones", "Parcial",
            "Las indicaciones viajan en la receta; no hay módulo de dietas aparte"],
           ["RF-M05", "Recibir recetas electrónicas", "Cumplido", "Detalle de receta en la app"],
           ["RF-W01", "Autenticación médica", "Cumplido", "Contraseña y TOTP; bloqueo tras 5 fallos"],
           ["RF-W02", "Gestión de pacientes", "Cumplido", "Lista con acciones; compartir y transferir"],
           ["RF-W03", "Estudio con zonas marcadas y confianza", "Cumplido",
            "Pantalla del estudio; contrato de la IA"],
           ["RF-W04", "Validación HITL con quién y cuándo", "Cumplido",
            "Autorizar, rechazar o corregir; bitácora"],
           ["RF-W05", "Recetas con catálogo y firma", "Cumplido con limitación",
            "Cuadro Básico y firma simple con segunda contraseña (no avanzada)"],
           ["RF-W06", "Bitácora de auditoría", "Cumplido", "Registro de acciones y firmas fallidas"],
           ["RF-B01", "Clasificación en cuatro clases con confianza", "Cumplido",
            "Modelo 1.2.0; pruebas del servicio"],
           ["RF-B02", "Localización de anomalías", "Cumplido", "Recuadros en coordenadas de la foto"],
           ["RF-B03", "Rechazo de lo que no es ECG", "Cumplido", "Motivo en el 422; fotos reales"],
           ["RF-B04", "API REST conforme a OpenAPI", "Cumplido", "Pruebas de contrato"],
           ["RF-B05", "Imagen persistida y enlace firmado", "Cumplido", "Blob Storage"],
           ["RNF-01", "Pila tecnológica definida", "Cumplido", "Sección 2.3"],
           ["RNF-02", "HTTPS, cifrado de 128 bits o más y firma", "Cumplido",
            "TLS en Azure; AES-256-GCM para secretos"],
           ["RNF-03", "Control de acceso por rol", "Cumplido", "Pruebas de permisos"],
           ["RNF-04", "Todo en Azure con secretos centralizados", "Parcial",
            "Secretos de Container Apps, sin Key Vault"],
           ["RNF-05", "Inferencia en menos de 5 s en CPU", "Cumplido",
            "3.1 s de media por foto (2.1 a 4.6 s) con el lector nuevo, en la computadora de "
            "desarrollo"],
           ["RNF-06", "Arranque seguro por entorno", "Cumplido", "Revisión de configuración"],
           ["RNF-07", "Pruebas en integración continua", "Cumplido", "GitHub Actions, 8 trabajos"]],
          [1.8, 5.0, 2.5, 7.2])
    p(doc, "De 23 requerimientos, 20 se cumplieron, uno con la limitación de la firma, y dos "
      "quedaron parciales. Las pruebas también encontraron defectos que se corrigieron: el "
      "documento de pruebas del 17 de septiembre registró cinco, entre ellos que la integración "
      "continua nunca se había ejecutado y que la llamada a la IA no tenía tiempo límite. La "
      "prueba más útil del proyecto fue la de las fotografías reales, que se describe en el "
      "capítulo IV.")
