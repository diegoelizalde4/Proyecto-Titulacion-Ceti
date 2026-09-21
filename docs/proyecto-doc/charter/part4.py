# -*- coding: utf-8 -*-
"""Entregables, estado actual, riesgos y organizacion del proyecto."""
from charter_lib import (bullets, caption, h1, h2, h3, note, numbers, para,
                         table)


def build(doc):
    _entregables(doc)
    _estado(doc)
    _riesgos(doc)
    _organizacion(doc)


def _entregables(doc):
    h1(doc, "16. Entregables del Proyecto")

    h2(doc, "16.1 Entregables de software")
    bullets(doc, [
        "**Aplicación móvil para pacientes.** Código fuente de la aplicación multiplataforma "
        "en React Native con Expo, con las interfaces de captura fotográfica de "
        "electrocardiogramas y el visor de tratamientos y recetas médicas electrónicas, más el "
        "paquete distribuible acordado para las pruebas.",
        "**Aplicación web para médicos.** Código fuente en React y los archivos compilados "
        "listos para producción: panel de control clínico, flujo de validación "
        "Human-in-the-Loop, visualizador de regiones anómalas sobre la imagen original y motor "
        "de prescripción con firma electrónica simple.",
        "**Servidor backend y API.** Repositorio en Node.js/Express/TypeScript con la lógica "
        "de negocio, el esquema y la siembra de la base de datos, la abstracción de "
        "almacenamiento de imágenes, la bitácora de auditoría y los endpoints de la API REST "
        "conformes al contrato OpenAPI.",
        "**Microservicio de inteligencia artificial.** Código fuente del pipeline por capas y "
        "del clasificador, servicio HTTP con los endpoints de predicción y de salud, "
        "definición de contenedor y modelo entrenado versionado junto con la línea base "
        "estadística de la clase Normal utilizada por el localizador de anomalías.",
        "**Cuadernos de análisis.** Cuadernos ejecutables que documentan la extracción de la "
        "señal, el entrenamiento, la evaluación, los experimentos de control de validez y la "
        "comparación entre familias de modelos.",
    ])

    h2(doc, "16.2 Entregables de infraestructura y datos")
    bullets(doc, [
        "**Esquema de base de datos relacional.** Definición versionada del esquema PostgreSQL "
        "con las tablas de usuarios, roles, expedientes, estudios, predicciones, validaciones, "
        "prescripciones, catálogo de medicamentos y bitácora de auditoría.",
        "**Entorno local reproducible.** Definición de composición de contenedores que levanta "
        "base de datos, backend, frontend y microservicio de IA con un solo comando.",
        "**Entorno de producción en la nube.** Configuración de los servicios desplegados en "
        "Microsoft Azure y documentación de los comandos exactos utilizados para el "
        "despliegue.",
        "**Pipeline de integración y entrega continua.** Flujo automatizado que ejecuta "
        "análisis estático y pruebas, construye las imágenes de contenedor y realiza la prueba "
        "de humo del servicio de IA.",
    ])

    h2(doc, "16.3 Entregables de documentación técnica y académica")
    bullets(doc, [
        "**Project Charter.** El presente documento, como acta de constitución y referencia de "
        "alcance del proyecto.",
        "**Documento recepcional (memoria del proyecto).** Documento académico formal con el "
        "planteamiento del problema, la justificación, la metodología, los resultados del "
        "pipeline y del clasificador, y el rigor normativo de las recetas electrónicas.",
        "**Arquitectura del sistema.** Diagramas de arquitectura de software, modelo "
        "entidad-relación, casos de uso y diagramas de secuencia de los flujos críticos.",
        "**Manual de usuario.** Guía operativa para pacientes y para médicos especialistas.",
        "**Documentación de la API.** Especificación OpenAPI de la API REST y del contrato del "
        "microservicio de inteligencia artificial.",
        "**Protocolo y evidencia de pruebas.** Casos de prueba, resultados esperados, plantilla "
        "de registro y evidencia recabada durante la ventana de evaluación con usuarios.",
        "**Instrumentos y resultados de la investigación de campo.** Cuestionarios aplicados a "
        "médicos y usuarios, guion de la entrevista al especialista y análisis de sus "
        "resultados (secciones 20 a 24).",
    ])


def _estado(doc):
    h1(doc, "17. Estado Actual del Proyecto y Cambios respecto a la Versión Inicial")
    para(doc,
         "Esta sección documenta de manera explícita las diferencias entre la versión inicial "
         "de este documento y la ejecución real del proyecto. Registrarlas es un requisito del "
         "proceso de control de cambios descrito en la sección 19.3 y evita que la "
         "documentación describa un sistema distinto del construido.")

    h2(doc, "17.1 Cambios respecto a la versión inicial")
    table(doc,
          ["Aspecto", "Versión inicial", "Versión vigente", "Motivo"],
          [
              ["Nombre del proyecto",
               "Sistema para clasificación de enfermedades cardiacas mediante imágenes de "
               "electrocardiogramas",
               "**CardioDetect**",
               "Identidad de producto consolidada y utilizada en toda la documentación y las "
               "interfaces."],
              ["Modelo de IA", "Arquitectura tipo Vision Transformer (MaxViT)",
               "Pipeline por capas con extracción a unidades físicas más clasificador XGBoost",
               "Menor costo computacional, inferencia en CPU y mayor interpretabilidad "
               "clínica (ADR-001)."],
              ["Backend", "Laravel (PHP)", "**Node.js + Express + TypeScript**",
               "El contrato OpenAPI es la fuente de verdad; la implementación en Node se pudo "
               "construir, ejecutar y verificar de extremo a extremo, y se confirmó como "
               "definitiva (ADR-006)."],
              ["Aplicación móvil", "Kotlin nativo para Android",
               "**React Native + Expo (TypeScript)**",
               "Permite ejecutar y verificar el prototipo sobre Android, iOS y web desde una "
               "sola base de código; la versión nativa queda como trabajo posterior (ADR-007)."],
              ["Formato del modelo", "Exportación a ONNX como unidad desplegable",
               "Modelo serializado dentro del **contenedor del microservicio**",
               "El cuello de botella es la visión por computadora, no el árbol de decisión; la "
               "exportación aportaba un beneficio marginal frente a su costo."],
              ["Configuración del modelo", "Conjunto completo de características",
               "Configuración de **morfología** con pesos balanceados por clase",
               "Igual exactitud y mayor robustez, además de eliminar la dependencia de "
               "variables asociadas a la adquisición de la imagen."],
              ["Persistencia", "No especificada en detalle",
               "**PostgreSQL** con esquema versionado e imágenes servidas por enlace firmado",
               "Sin persistencia no hay evidencia presentable ni continuidad del trabajo de "
               "los evaluadores."],
              ["Validación empírica", "No contemplada",
               "**Encuestas aplicadas** a personal médico (n = 26 y n = 6) y a población general "
               "(n = 30), **entrevista estructurada** a un médico en formación en cardiología y "
               "**entrevista abierta** a una médica jubilada con trayectoria clínica",
               "Sustentar los requerimientos y la pertinencia clínica con evidencia de campo. "
               "Los resultados generaron veinte solicitudes de cambio (secciones 20 a 24)."],
              ["Norma de referencia", "NOM-024-SSA3-2010", "**NOM-024-SSA3-2012**",
               "La NOM-024-SSA3-2010 quedó sin efectos al entrar en vigor la de 2012 (DOF, "
               "30/11/2012). La norma vigente pide firma electrónica avanzada y no fija longitud "
               "de llave de cifrado; la firma simple se declara como limitación (sección 11.1)."],
          ],
          widths=[2.6, 4.0, 4.4, 4.9], size=8.5)
    caption(doc, "Tabla 11. Cambios registrados respecto a la versión inicial del documento.")

    h2(doc, "17.2 Estado de avance por componente")
    table(doc,
          ["Componente", "Estado", "Evidencia"],
          [
              ["Módulo de inteligencia artificial",
               "**Completo y verificado**",
               "Pipeline de extracción, entrenamiento, evaluación y servicio HTTP en "
               "contenedor; 84 pruebas automatizadas; modelo versionado en el repositorio."],
              ["Backend (API REST)",
               "**Completo y verificado**",
               "Flujo clínico íntegro contra PostgreSQL real, con persistencia comprobada tras "
               "reinicio del proceso; 27 pruebas de integración y 3 escenarios de "
               "comportamiento."],
              ["Plataforma web",
               "**Parcial**",
               "Autenticación, panel, pacientes, expediente y flujo de validación operativos; "
               "pendiente la interfaz de emisión de recetas y el modal de firma."],
              ["Aplicación móvil",
               "**Prototipo funcional**",
               "Prototipo Expo verificado contra el backend; pendiente definir la vía de "
               "distribución para los evaluadores."],
              ["Infraestructura",
               "**Parcial**",
               "Definiciones de contenedor listas y entorno local reproducible; pendientes los "
               "pasos de despliegue documentados e infraestructura como código."],
              ["Seguridad",
               "**Parcial**",
               "Autenticación con tokens, control de acceso por roles, restricción de "
               "orígenes, verificación de configuración y enlaces firmados implementados; el "
               "modelo de identidad federada con segundo factor está diseñado pero no "
               "implementado."],
          ],
          widths=[3.6, 3.0, 9.3], size=9)
    caption(doc, "Tabla 12. Estado de avance por componente.")

    h2(doc, "17.3 Resultados de la evaluación del modelo")
    para(doc,
         "Las métricas obtenidas sobre el conjunto de datos de referencia se resumen a "
         "continuación. Deben leerse junto con la advertencia de validez de la sección 18.2.")
    table(doc,
          ["Métrica", "Resultado"],
          [
              ["Exactitud en validación cruzada de 5 particiones", "0.949 ± 0.023"],
              ["F1 macro en validación cruzada", "0.944"],
              ["Exactitud en el conjunto de prueba retenido", "0.978"],
              ["Recall macro del modelo de producción", "0.979"],
              ["Recall por clase (validación cruzada repetida 5×5)",
               "Infarto de Miocardio 1.000 · Normal 0.989 · Historial de Infarto 0.965 · "
               "Latidos Anormales 0.921"],
              ["Modelo entrenado solo con variables de calibración (control)",
               "0.315 (equivalente al azar: descarta el atajo de adquisición)"],
              ["Modelo entrenado solo con morfología frente al modelo completo",
               "0.974 frente a 0.975 (señal diagnóstica genuina)"],
              ["Latencia de inferencia por estudio en CPU",
               "0.3 a 0.9 segundos (requisito RNF-05: menor a 5 segundos)"],
          ],
          widths=[6.4, 9.5], size=9)
    caption(doc, "Tabla 13. Resultados de la evaluación del clasificador.")

    h2(doc, "17.4 Pendientes críticos antes del despliegue de pruebas")
    numbers(doc, [
        "**Interfaz de emisión de recetas y firma electrónica.** El backend está implementado "
        "y probado, y los diseños existen; falta la implementación de la pantalla y del modal "
        "de firma para poder ejercitar el flujo completo desde la interfaz.",
        "**Pasos de despliegue e infraestructura como código.** El despliegue es hoy manual y "
        "no reproducible; se requiere documentar los comandos exactos o automatizarlos.",
        "**Distribución de la aplicación móvil.** Debe decidirse la vía de entrega a los "
        "evaluadores y configurarse para apuntar al backend desplegado.",
        "**Protocolo de pruebas.** Definir casos, resultados esperados y plantilla de registro "
        "para que la evidencia sea presentable ante el jurado.",
        "**Resolución de las solicitudes de cambio.** El trabajo de campo está completo: dos "
        "encuestas (sección 20), una entrevista estructurada a un médico en formación en "
        "cardiología (sección 21) y una entrevista abierta a una médica jubilada con trayectoria "
        "en los sectores público y privado (sección 22), además de una encuesta exploratoria a "
        "seis médicos (sección 23) y el análisis de costo por estudio (sección 24). Quedan por "
        "resolver las **veinte solicitudes de cambio** que "
        "generaron, entre ellas la ampliación del alcance diagnóstico del clasificador (SC-07) y "
        "el contraste del modelo económico (SC-10).",
        "**Dos entrevistas de contraste.** El informante de la sección 21 es un médico que cursa "
        "la especialidad en cardiología y realiza el internado. Falta contrastar sus hallazgos "
        "clínicos con un cardiólogo en ejercicio (SC-12) y recoger la perspectiva de un "
        "responsable de decisión institucional sobre adopción y presupuesto (SC-13), terreno que "
        "la entrevista actual no pudo cubrir. La entrevista de la sección 22 aporta un contraste "
        "desde la práctica privada, pero no sustituye a ninguna de las dos.",
    ], num_id=3)


def _riesgos(doc):
    h1(doc, "18. Supuestos, Limitaciones y Riesgos")

    h2(doc, "18.1 Supuestos")
    para(doc, "Se asumen las siguientes condiciones para el desarrollo y el despliegue:")
    bullets(doc, [
        "**Disponibilidad del conjunto de datos.** El conjunto *ECG Images Dataset of Cardiac "
        "Patients* seguirá disponible públicamente durante toda la fase de desarrollo y "
        "entrenamiento.",
        "**Calidad mínima de la imagen del usuario.** Las fotografías subidas por los pacientes "
        "tendrán al menos resolución VGA, iluminación adecuada y enfoque suficiente para que "
        "el pipeline detecte el cuadriculado y las derivaciones; en caso contrario, la "
        "compuerta de validez las rechazará explícitamente.",
        "**Acceso a internet.** Tanto pacientes como médicos disponen de conexión estable; la "
        "aplicación móvil no contempla modo sin conexión.",
        "**Estandarización del ECG.** Los electrocardiogramas procesados cumplen el estándar "
        "internacional de 25 mm/s y 10 mm/mV con pulso de calibración estándar.",
        "**Disponibilidad de los servicios en la nube.** Los servicios de Microsoft Azure "
        "utilizados permanecerán disponibles bajo su acuerdo de nivel de servicio.",
        "**Alcance de la validación clínica.** No se realizará un estudio clínico formal con "
        "pacientes reales en esta fase; la validación se apoya en el conjunto de datos, en las "
        "pruebas con evaluadores y en la retroalimentación de especialistas.",
        "**Licenciamiento del software.** Las dependencias utilizadas mantendrán licencias "
        "permisivas durante el proyecto.",
        "**Disponibilidad del catálogo oficial de medicamentos.** El Cuadro Básico estará "
        "disponible en formato digital procesable durante el desarrollo.",
    ])

    h2(doc, "18.2 Limitaciones")
    para(doc,
         "Las limitaciones principales se describen en la sección 11. Se sintetizan aquí las "
         "más relevantes, junto con la advertencia de validez del modelo:")
    bullets(doc, [
        "**Advertencia de validez.** Las métricas del modelo provienen de un conjunto de datos "
        "homogéneo y de alta calidad de digitalización. Los experimentos de control descartan "
        "que el desempeño provenga de artefactos de calibración, pero **el modelo aún no ha "
        "sido validado con fotografías reales tomadas con teléfono móvil ni con una fuente de "
        "datos externa**. Las cifras deben interpretarse como el techo del desempeño en "
        "condiciones favorables, no como el desempeño esperado en campo.",
        "**Pipeline optimizado para la disposición 3×4.** Disposiciones alternativas recurren a "
        "un extractor genérico que recupera el trazo pero no garantiza calibración física.",
        "**Solo cuatro clases diagnósticas.** El clasificador no detecta arritmias específicas "
        "más allá de las cuatro categorías del conjunto de datos utilizado.",
        "**Sin certificación regulatoria.** El sistema no cuenta con certificación de ninguna "
        "entidad regulatoria; es una herramienta de soporte académico bajo HITL, sin valor "
        "diagnóstico legal autónomo.",
        "**Procesamiento asíncrono.** El tiempo de inferencia hace al sistema adecuado para "
        "triaje asíncrono, no para monitoreo continuo en tiempo real.",
        "**Autenticación avanzada no implementada.** El modelo de identidad federada con "
        "segundo factor está documentado y diseñado, pero debe presentarse como diseño y no "
        "como implementación.",
    ])

    h2(doc, "18.3 Riesgos y estrategias de mitigación")
    table(doc,
          ["ID", "Riesgo", "Prob.", "Impacto", "Estrategia de mitigación"],
          [
              ["R-01", "Calidad del conjunto de datos insuficiente o sesgada", "Media", "Alto",
               "Aumento de datos con degradaciones controladas; validación de la distribución "
               "de clases; auditoría de las imágenes con extracción fallida."],
              ["R-02", "Exactitud del modelo insuficiente", "Baja", "Alto",
               "**Mitigado.** El clasificador supera el umbral definido; se conserva la opción "
               "de ensamble y el análisis de importancia de características para refinar el "
               "modelo."],
              ["R-03", "Costo de la nube superior al presupuesto", "Baja", "Medio",
               "Contenedores con escalado a cero; monitoreo diario del gasto; plan de "
               "migración a una instancia única si se requiere reducción agresiva."],
              ["R-04", "Cambio en la NOM-024-SSA3-2012 durante el desarrollo", "Baja", "Alto",
               "Modularización del motor de prescripción para que los cambios normativos "
               "requieran ajustes localizados; seguimiento de publicaciones oficiales."],
              ["R-05", "Incompatibilidad de imágenes reales de teléfono con el pipeline",
               "Alta", "Medio",
               "**Parcialmente mitigado.** Capas de preprocesamiento robusto y extractor "
               "genérico de trazo; compuerta de validez que evita predicciones sin fundamento. "
               "**Permanece abierto** hasta validar con fotografías reales durante la ventana "
               "de pruebas."],
              ["R-06", "Vulnerabilidad de seguridad en la API", "Baja", "Crítico",
               "Tokens de expiración corta, control de acceso por roles, restricción de "
               "orígenes, verificación de configuración de producción y revisión de seguridad "
               "antes del despliegue."],
              ["R-07", "Pérdida de un integrante del equipo", "Baja", "Alto",
               "Documentación exhaustiva, decisiones registradas como ADR, repositorio "
               "accesible a todo el equipo y redundancia de roles."],
              ["R-08", "Retraso en los entregables de un sprint", "Media", "Medio",
               "Sprints de dos semanas con entregables verificables; definición de un producto "
               "mínimo por componente; iteración incremental."],
              ["R-09", "Resistencia del médico a usar la herramienta", "Media", "Alto",
               "**Confirmado empíricamente:** el 19.2 % del personal médico encuestado no "
               "confiaría en un prediagnóstico automatizado y el 28 % no validaría su "
               "sugerencia (sección 20.5.2). Mitigación: diseño centrado en el especialista, énfasis "
               "explícito en pantalla en que la IA es apoyo y no reemplazo, explicabilidad "
               "mediante el resaltado de anomalías (valorado por el 69.2 %) y capacitación de "
               "menos de 30 minutos."],
              ["R-10", "Dependencia de servicios externos", "Baja", "Medio",
               "Copias locales del conjunto de datos y respaldos; procedimientos de migración "
               "documentados."],
              ["R-11", "Despliegue manual no reproducible", "Media", "Alto",
               "Documentar los comandos exactos del despliegue e incorporar infraestructura "
               "como código; prueba de humo obligatoria tras cada despliegue."],
              ["R-12", "Evidencia de pruebas insuficiente para la defensa", "Media", "Alto",
               "Persistencia obligatoria de todo el flujo clínico; protocolo de pruebas con "
               "plantilla de registro; bitácora de auditoría persistente."],
              ["R-13", "Uso indebido de la salida del sistema como diagnóstico",
               "Baja", "Crítico",
               "Aviso explícito en la interfaz y por escrito a los evaluadores; validación "
               "humana obligatoria antes de que cualquier predicción forme parte del "
               "expediente."],
          ],
          widths=[1.1, 3.9, 1.5, 1.5, 7.9], size=8.5)
    caption(doc, "Tabla 14. Matriz de riesgos del proyecto.")


def _organizacion(doc):
    h1(doc, "19. Organización del Proyecto")

    h2(doc, "19.1 Roles y responsabilidades")
    para(doc,
         "El equipo está conformado por tres integrantes, con asignación clara de "
         "responsabilidades para garantizar especialización y trabajo en paralelo:")
    table(doc,
          ["Integrante", "Rol principal", "Responsabilidades"],
          [
              ["Diego Alejandro Elizalde Ortiz",
               "Project Manager y módulo de inteligencia artificial",
               "Coordinación general, gestión del backlog y de los sprints. Diseño, "
               "implementación y entrenamiento del pipeline por capas y del clasificador. "
               "Evaluación del modelo, experimentos de control de validez y compuerta de "
               "validez de señal. Documentación técnica del módulo de IA y comunicación con "
               "los asesores."],
              ["Diego Baca Bravo",
               "Backend y seguridad",
               "Diseño e implementación de la API REST, modelado y versionado del esquema "
               "PostgreSQL, integración con el microservicio de IA. Autenticación, control de "
               "acceso por roles, cifrado y gestión de secretos. Despliegue del backend y "
               "cumplimiento de la NOM-024-SSA3-2012 a nivel servidor."],
              ["Roman Armando Cruz Melendrez",
               "Frontend web y móvil",
               "Diseño e implementación de la aplicación móvil del paciente y de la plataforma "
               "web del especialista: panel clínico, visualización de estudios con anomalías "
               "resaltadas y motor de prescripción. Integración con la API REST y coordinación "
               "de los diseños de interfaz."],
          ],
          widths=[3.4, 3.2, 9.3], size=9)
    caption(doc, "Tabla 15. Roles y responsabilidades del equipo.")
    para(doc, "**Responsabilidades compartidas:**")
    bullets(doc, [
        "Revisión cruzada de Pull Requests: cada integrante revisa el código de los otros dos "
        "al menos una vez por sprint.",
        "Mantenimiento del contrato de la API: quien define un endpoint lo documenta, y los "
        "consumidores retroalimentan antes de congelarlo.",
        "Pruebas de integración de extremo a extremo del flujo completo.",
        "Presentaciones académicas y entregables documentales.",
    ])

    h2(doc, "19.2 Plan de comunicación")
    h3(doc, "19.2.1 Canales de comunicación")
    table(doc,
          ["Canal", "Propósito", "Frecuencia"],
          [
              ["Servidor de Discord del equipo",
               "Comunicación diaria asíncrona, con hilos por componente.", "Continua"],
              ["Grupo de mensajería instantánea",
               "Notificaciones urgentes y coordinación rápida.", "Bajo demanda"],
              ["Reunión semanal sincrónica",
               "Planificación de sprint, demostraciones y retrospectivas.", "Semanal"],
              ["Reunión con asesores",
               "Presentación de avances y retroalimentación académica.", "Quincenal"],
              ["Issues y discusiones del repositorio",
               "Seguimiento de defectos y discusiones técnicas asíncronas.", "Continua"],
              ["Correo institucional",
               "Comunicación formal con asesores y formalización de entregables.",
               "Cuando aplique"],
          ],
          widths=[4.6, 8.3, 3.0], size=9)

    h3(doc, "19.2.2 Rituales de comunicación")
    bullets(doc, [
        "**Daily asíncrono.** Cada integrante publica diariamente qué hizo, qué hará y qué lo "
        "bloquea.",
        "**Sincronización semanal.** Agenda fija: revisión de avances, planificación de la "
        "semana e identificación de riesgos.",
        "**Sprint Review.** Cada dos semanas se demuestran los entregables del sprint, con "
        "grabación disponible para los asesores.",
        "**Retrospectiva.** Tras la revisión, identificación de qué funcionó, qué no y qué "
        "acciones de mejora se adoptan.",
        "**Revisión de código inmediata.** Los Pull Requests se revisan en menos de 24 horas "
        "hábiles.",
        "**Reuniones con asesores.** Quincenales, con presentación formal de avances y minuta "
        "de acuerdos.",
    ])

    h3(doc, "19.2.3 Matriz de escalamiento")
    table(doc,
          ["Tipo de incidencia", "Primer respondedor", "Escalamiento"],
          [
              ["Defecto crítico en producción", "Responsable del componente",
               "Project Manager → asesor técnico"],
              ["Decisión técnica no consensuada", "Equipo en la sincronización semanal",
               "Asesor técnico"],
              ["Cambio de alcance", "Project Manager", "Asesores académicos"],
              ["Bloqueo externo (nube, datos, servicios)", "Responsable del componente",
               "Project Manager"],
              ["Incidente que afecte datos de personas", "Responsable de seguridad",
               "Project Manager → asesores académicos"],
          ],
          widths=[5.2, 5.3, 5.4], size=9)
    caption(doc, "Tabla 16. Matriz de escalamiento.")

    h2(doc, "19.3 Control de cambios")
    para(doc,
         "Los cambios sobre el alcance, la arquitectura o los entregables se gestionan mediante "
         "un proceso formal para preservar la trazabilidad y evitar la expansión no "
         "controlada del alcance.")

    h3(doc, "19.3.1 Proceso de solicitud de cambio")
    numbers(doc, [
        "**Identificación.** Cualquier integrante o asesor puede proponer un cambio mediante "
        "una incidencia etiquetada como solicitud de cambio en el repositorio.",
        "**Evaluación.** El Project Manager evalúa el impacto en alcance funcional, cronograma, "
        "costo y riesgo técnico, normativo o de seguridad.",
        "**Decisión.** En la siguiente sincronización semanal se discute y se resuelve: "
        "aceptado (se incorpora al backlog con prioridad asignada), rechazado (se documenta la "
        "justificación) o diferido (se incorpora al backlog de un sprint futuro).",
        "**Documentación.** Todo cambio aceptado se refleja en el backlog, en el documento de "
        "arquitectura cuando aplique, en un ADR si modifica una decisión técnica previa y en "
        "este Project Charter.",
        "**Comunicación.** Los cambios mayores se comunican formalmente a los asesores en la "
        "siguiente reunión.",
    ], num_id=4)

    h3(doc, "19.3.2 Tipos de cambio y niveles de aprobación")
    table(doc,
          ["Tipo de cambio", "Ejemplo", "Aprobación requerida"],
          [
              ["Menor", "Refactorización de un módulo, ajuste de interfaz.",
               "Responsable del componente"],
              ["Medio", "Nuevo endpoint, cambio en el esquema de la base de datos.",
               "Acuerdo del equipo en la sincronización semanal"],
              ["Mayor", "Cambio de tecnología, ampliación de alcance.", "Asesores académicos"],
              ["Crítico", "Cambio que afecta entregables finales o el cronograma.",
               "Asesores académicos y comité de titulación"],
          ],
          widths=[3.0, 7.6, 5.3], size=9)
    caption(doc, "Tabla 17. Tipos de cambio y niveles de aprobación.")

    h3(doc, "19.3.3 Versionado y trazabilidad")
    bullets(doc, [
        "**Versionado semántico.** Cada componente sigue el esquema mayor.menor.parche.",
        "**Etiquetas en el control de versiones.** Cada entrega se etiqueta con notas de "
        "cambios.",
        "**Registros de decisiones de arquitectura.** Toda decisión técnica significativa se "
        "documenta en formato ADR, incluidas las que revierten decisiones previas.",
        "**Registro de cambios normativos.** Si la NOM-024-SSA3-2012 se actualiza durante el "
        "proyecto, se registra el cambio y su impacto en un documento dedicado.",
        "**Historial de versiones de este documento.** Se mantiene en la tabla siguiente.",
    ])
    table(doc,
          ["Versión", "Fecha", "Descripción del cambio", "Responsable"],
          [
              ["1.0", "05/03/2026", "Versión inicial del acta de constitución del proyecto.",
               "Equipo CardioDetect"],
              ["2.0", "07/09/2026",
               "Actualización integral: adopción del nombre CardioDetect; incorporación del "
               "índice y reordenamiento de resumen y abstract; nueva sección de metodología "
               "administrativa; actualización del stack tecnológico, de las métricas del "
               "modelo y de la matriz de riesgos; nuevas secciones de estado del proyecto, "
               "resultados de encuestas y entrevista al especialista.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.1", "07/09/2026",
               "Incorporación de los resultados de las dos encuestas aplicadas (sección 20): "
               "frecuencias por reactivo, análisis del reactivo abierto sobre garantías de "
               "seguridad, limitaciones de los instrumentos y seis solicitudes de cambio "
               "derivadas. Actualización de R-09 con evidencia empírica y del OKR O6.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.2", "08/09/2026",
               "Rediseño del instrumento de la entrevista al cardiólogo (sección 21): se sustituye el "
               "guion semiestructurado abierto por un cuestionario estructurado de 36 reactivos "
               "—33 cerrados y 3 abiertos— en siete bloques, con reactivos sobre el estado de la "
               "inteligencia artificial en la disciplina, la viabilidad del proyecto, la "
               "adopción institucional y las proyecciones a cinco años.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.3", "09/09/2026",
               "Incorporación de las respuestas de la entrevista (sección 21), con la síntesis por "
               "bloque, los hallazgos, las tensiones detectadas y siete solicitudes de cambio "
               "nuevas (SC-07 a SC-13). Se precisa el perfil del informante —médico que cursa la "
               "especialidad en cardiología y realiza el internado— y se acota, en consecuencia, "
               "el peso atribuible a cada bloque del cuestionario.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.5", "21/09/2026",
               "Incorporación de una segunda entrevista (sección 22), abierta, a una médica "
               "jubilada con trayectoria en hospitales públicos y privados. Se registran sus "
               "respuestas, el contraste con la entrevista de la sección 21, la propuesta de "
               "captura rápida para urgencias (diferida) y cuatro solicitudes de cambio nuevas "
               "(SC-14 a SC-17). Se añaden la encuesta exploratoria C a personal médico (sección 23, "
               "n = 6) y el análisis de costo por estudio para un hospital privado (sección "
               "24), con las solicitudes SC-18 a SC-20. La estimación de costo de la sección "
               "4.3 se corrige a 56–150 USD mensuales. Las referencias pasan a la sección 25.",
               "Diego Alejandro Elizalde Ortiz"],
              ["2.4", "13/09/2026",
               "Actualización de la norma de referencia a la NOM-024-SSA3-2012 (DOF, "
               "30/11/2012), que dejó sin efectos a la NOM-024-SSA3-2010. Se corrigen las "
               "afirmaciones de cumplimiento: la norma vigente exige firma electrónica avanzada y "
               "no fija longitud de llave, por lo que la firma simple se declara como limitación "
               "(sección 11.1) y el cifrado de 128 bits como decisión de diseño (RNF-02).",
               "Diego Alejandro Elizalde Ortiz"],
          ],
          widths=[1.6, 2.2, 8.6, 3.5], size=9)
    caption(doc, "Tabla 18. Historial de versiones del Project Charter.")
