# -*- coding: utf-8 -*-
"""Contenido de la Matriz diagnóstica de CardioDetect (actividad integradora, 1er parcial).

Fuentes: Project Charter v2.3, Documento Técnico, Necesidades del Proyecto, tesina y el
sistema desplegado al 13/09/2026. En los textos, **negrita** es marcado.
"""

FECHA = "13 de septiembre de 2026"

# Bloque de datos del equipo: (etiqueta, valor, etiqueta, valor)
DATOS = [
    ("Institución", "Centro de Enseñanza Técnica Industrial",
     "Carrera y grado", "Ingeniería en Desarrollo de Software, 8.º"),
    ("Proyecto", "**CardioDetect**: plataforma de clasificación de electrocardiogramas a partir "
                 "de fotografías, con validación del médico (Human-in-the-Loop)",
     "Actividad", "Actividad integradora del primer parcial (30 %)"),
    ("Integrantes", ["Diego Alejandro Elizalde Ortiz (Project Manager y módulo de IA)",
                     "Diego Baca Bravo (backend y seguridad)",
                     "Roman Armando Cruz Melendrez (plataforma web y aplicación móvil)"],
     "Asesores del proyecto", ["Aldo Maciel Ruiz Arévalo", "Jorge Luis Baca Bravo",
                               "Dayri Alejandra Cruz Melendrez"]),
    ("Fecha", [FECHA + " (diagnóstico)", "29 de septiembre de 2026 (primer avance)",
               "20 de octubre de 2026 (segundo avance)"],
     "Documento", "Matriz diagnóstica-CardioDetect"),
]

ESCALA = {1: "No existe", 2: "Incipiente", 3: "Parcial", 4: "Adecuado con ajustes",
          5: "Completo y verificado"}

LEYENDA = ("**Escala de valoración:** 1 = no existe · 2 = incipiente · 3 = parcial · "
           "4 = adecuado con ajustes menores · 5 = completo y verificado. La evidencia citada "
           "corresponde al Project Charter v2.4, al Documento Técnico, al documento de "
           "Necesidades del Proyecto, a la memoria recepcional y al sistema desplegado al "
           + FECHA + ". Las columnas de evidencia a acción conservan el diagnóstico de esa fecha; "
           "cada corte de seguimiento agrega una columna de avance con la valoración vigente.")

FILAS = [
    {"n": 1, "elemento": "Propósito y contexto",
     "evidencia": "Project Charter, sección 5 (Problemática). Encuestas de la sección 20 a personal médico "
                  "(n = 26) y a población general (n = 30). Entrevista a médico en formación en "
                  "cardiología (sección 21). Tesina, cap. 2 (OMS, 2021; INEGI, 2024).",
     "valor": 3,
     "hallazgo": "La encuesta confirmó dos de los tres ejes del problema: el 61.5 % del personal "
                 "médico no usa software para expedientes cardiológicos y el 69.2 % recibe "
                 "pacientes sin su historial. El cuello de botella por lectura manual quedó "
                 "confirmado a medias: lo percibe el 50 % y lo niega el 30.8 %. La sección 5 del Charter "
                 "no cita ninguna fuente y habla de esperas de semanas sin un dato que lo respalde.",
     "brecha": "Las cifras epidemiológicas verificadas están en la tesina y no en el Charter. "
               "Nadie ha medido cuánto tarda en interpretarse un ECG en el contexto local, que es "
               "el núcleo del problema declarado.",
     "accion": "Incorporar a la sección 5 las fuentes ya verificadas (OMS, 2021; INEGI, 2024; Cook et al., "
               "2020). Reformular el problema sobre los ejes confirmados y reportar la proporción "
               "que no percibe el cuello de botella. Obtener el tiempo de espera de interpretación "
               "en al menos una institución (SC-13)."},

    {"n": 2, "elemento": "Justificación",
     "evidencia": "Charter, secciones 6, 7 y 10. Entrevista, sección 21.7: reactivos C1, C2, D2, D3 y G2. "
                  "Solicitudes de cambio SC-07 y SC-08.",
     "valor": 3,
     "hallazgo": "La solución atiende bien la fragmentación del seguimiento con el expediente, la "
                 "receta electrónica y la app del paciente. El triaje automático, que es la "
                 "propuesta central, choca con dos respuestas del informante: considera "
                 "insuficientes las cuatro clases diagnósticas (C1, G2) y usaría el sistema para "
                 "verificar después de su propia lectura (D2). La entrada por fotografía (C2) y la "
                 "latencia menor a 5 s (D3) sí quedaron respaldadas.",
     "brecha": "Las cuatro clases no cubren taquiarritmias, bradiarritmias ni trastornos de la "
               "conducción. La justificación clínica descansa en un solo informante, que además "
               "está en formación.",
     "accion": "Resolver SC-07 con los asesores: ampliar las clases con otro conjunto de datos "
               "(por ejemplo PTB-XL) o acotar la justificación a las cuatro actuales. Incorporar "
               "el modo de verificación posterior a la lectura (SC-08). Contrastar con un "
               "cardiólogo en ejercicio (SC-12)."},

    {"n": 3, "elemento": "Necesidad de negocio/impacto",
     "evidencia": "Charter, sección 7 (Necesidad de negocio) y sección 8 (Impacto social). Encuesta A: el 92.3 % "
                  "necesita interconsulta. Entrevista, bloque E (E2, E3). Necesidades del "
                  "Proyecto, N-E01 a N-E04.",
     "valor": 3,
     "hallazgo": "El valor social está argumentado: triaje accesible con una fotografía, receta "
                 "electrónica que reduce errores y seguimiento del paciente. El valor económico no "
                 "se ha medido. La sección 7 habla de ventaja competitiva sin datos de mercado, y la única "
                 "señal de precio (menos de $1 000 MXN al mes) viene de un médico en formación que "
                 "no decide compras.",
     "brecha": "No hay indicadores de impacto cuantificados, como minutos ahorrados por estudio o "
               "casos graves priorizados. El modelo de sostenimiento no se contrastó con un "
               "responsable presupuestal. La interconsulta que pide el 92.3 % no está cubierta, "
               "porque RNF-03 liga el expediente a un solo médico.",
     "accion": "Definir dos o tres indicadores de impacto y medirlos en la ventana de pruebas, por "
               "ejemplo el tiempo de lectura con y sin prediagnóstico. Entrevistar a un "
               "responsable institucional (SC-10, SC-13). Evaluar el expediente compartido "
               "(SC-01)."},

    {"n": 4, "elemento": "Alineación estratégica",
     "evidencia": "Charter, sección 9: transformación digital en salud, NOM-024-SSA3-2012 (actualizada en "
                  "la v2.4), IA centrada en el humano, nube escalable, ODS 3 y ODS 9. OKR O1 a O6 "
                  "con metas (sección 14.5).",
     "valor": 3,
     "hallazgo": "La alineación está declarada en términos generales. Los ODS se citan sin meta "
                 "específica y ningún objetivo se vincula con un programa sectorial de salud "
                 "vigente ni con el perfil de egreso de la carrera. La norma de referencia estaba "
                 "desactualizada: la NOM-024-SSA3-2010 fue sustituida por la NOM-024-SSA3-2012 "
                 "(DOF, 30/11/2012). El Charter v2.4 ya cita la vigente; el Documento Técnico y la "
                 "tesina todavía no. Los OKR sí conectan los objetivos con métricas.",
     "brecha": "Falta la trazabilidad entre objetivo estratégico, objetivo del proyecto e "
               "indicador. La norma vigente exige firma electrónica avanzada del profesional de la "
               "salud (numeral 6.6.2) y el sistema usa firma electrónica simple.",
     "accion": "Vincular el proyecto con la meta 3.4 de los ODS y con el programa sectorial de "
               "salud vigente, citando el documento. Llevar la NOM-024-SSA3-2012 al Documento "
               "Técnico y a la tesina, y decidir si se integra la firma electrónica avanzada o se "
               "mantiene como limitación declarada."},

    {"n": 5, "elemento": "Alcance y objetivos",
     "evidencia": "Charter, sección 10 (Alcance), sección 11 (Fuera de alcance), sección 12 (un objetivo general y nueve "
                  "específicos) y sección 14.5 (OKR con metas numéricas).",
     "valor": 3,
     "hallazgo": "El alcance está bien delimitado y la sección 11 declara lo excluido. Los objetivos "
                 "específicos están redactados como actividades («Diseñar y entrenar», «Construir "
                 "el backend») sin indicador ni fecha, y sólo los OKR los vuelven medibles. El "
                 "objetivo general promete optimizar los tiempos de triaje y ningún indicador mide "
                 "ese tiempo. No existe pregunta de investigación.",
     "brecha": "El alcance real se movió sin solicitud de cambio: se implementaron la verificación "
               "en dos pasos, que la sección 11.3 excluía, y las citas con calendario, que no aparecen en "
               "el alcance. Las alarmas de medicación, también excluidas en la sección 11.3, ya se piden "
               "como mejora.",
     "accion": "Reescribir los objetivos específicos en formato SMART y enlazar cada uno con un "
               "OKR. Formular la pregunta de investigación y los supuestos (N-M04, N-M05). "
               "Registrar las ampliaciones de alcance como solicitudes de cambio retroactivas."},

    {"n": 6, "elemento": "Requerimientos y entregables",
     "evidencia": "Charter, sección 13: 16 requerimientos funcionales por módulo y 7 no funcionales, todos "
                  "con clave. Sección 16: entregables de software, infraestructura y documentación. "
                  "Contrato OpenAPI; 84 pruebas automatizadas en IA y 30 en backend.",
     "valor": 4,
     "hallazgo": "Los requerimientos tienen clave única y redacción verificable, y la API cuenta con "
                 "contrato formal. Buena parte se comprueba con pruebas automatizadas. Dos "
                 "entregables comprometidos en la sección 16.3 todavía no existen: el manual de usuario y "
                 "el protocolo de pruebas con su evidencia.",
     "brecha": "Ningún requerimiento tiene criterio de aceptación explícito y no hay matriz de "
               "trazabilidad hacia casos de prueba. Las funciones agregadas después (verificación "
               "en dos pasos, citas, alta de paciente con código) no tienen requerimiento "
               "registrado.",
     "accion": "Construir la matriz requerimiento, caso de prueba y evidencia. Agregar criterios de "
               "aceptación a cada RF y RNF y dar de alta los requerimientos nuevos. Terminar el "
               "manual de usuario y el protocolo de pruebas antes de la ventana de evaluación "
               "(N-A02, N-M27)."},

    {"n": 7, "elemento": "Costos, cronograma y presupuesto",
     "evidencia": "El Charter no tiene presupuesto; R-03 menciona uno sin cifra. El Documento "
                  "Técnico estima la nube en 40 a 85 USD al mes (sección 4.15) y presenta un cronograma de "
                  "Sprint 0 a Sprint 6 sin fechas (sección 2.11).",
     "valor": 2,
     "hallazgo": "No hay estimación de esfuerzo en horas-persona ni registro del esfuerzo real, de "
                 "modo que no se puede saber si lo estimado corresponde al trabajo hecho. El "
                 "cronograma por sprints no tiene fechas, hitos académicos ni ruta crítica. La "
                 "operación en la nube depende de una suscripción Azure for Students con crédito "
                 "limitado.",
     "brecha": "Faltan el presupuesto consolidado (personal, nube, cuentas de publicación móvil, "
               "dominio), el cronograma con fechas y la comparación entre lo planeado y lo real. "
               "Tampoco hay cronograma de la investigación (N-M36).",
     "accion": "Elaborar un presupuesto por rubro y un diagrama de Gantt con fechas que incluya los "
               "parciales, la ventana de pruebas y la entrega de la memoria. Reconstruir el "
               "esfuerzo real con el historial del repositorio y compararlo con lo planeado. "
               "Calcular cuánto dura el crédito de Azure al ritmo de gasto actual."},

    {"n": 8, "elemento": "Supuestos, limitaciones y riesgos",
     "evidencia": "Charter, sección 18: 8 supuestos, 6 limitaciones y matriz de 13 riesgos (R-01 a R-13) "
                  "con probabilidad, impacto y estrategia de mitigación.",
     "valor": 4,
     "hallazgo": "Los riesgos están identificados, valorados y tienen mitigación. R-09 se actualizó "
                 "con evidencia de las encuestas. La matriz no asigna responsable, disparador ni "
                 "fecha de revisión, y varias entradas quedaron atrás del proyecto: R-11 "
                 "(despliegue manual) ya tiene scripts en infra/azure y la limitación de "
                 "autenticación sin segundo factor ya se resolvió.",
     "brecha": "R-05 (fotografías reales tomadas con teléfono) sigue abierto y es el riesgo que más "
               "compromete la validez del modelo. Faltan riesgos nuevos: vigencia de la norma "
               "citada, agotamiento del crédito en la nube y concentración de tareas críticas en "
               "una sola persona.",
     "accion": "Agregar a la matriz las columnas de responsable, disparador, estado y fecha de "
               "revisión, y revisarla en cada sprint review. Dar de alta los riesgos nuevos. "
               "Planear la prueba con fotografías reales dentro de la ventana de evaluación."},

    {"n": 9, "elemento": "Metodología",
     "evidencia": "Charter, sección 14: matriz de enfoques y combinación de Scrum, Kanban, OKR, Design "
                  "Thinking y DMAIC. Tesina, cap. 3: investigación aplicada de tipo proyectual y "
                  "CRISP-DM para el modelo. Instrumentos: dos encuestas y una entrevista de 36 "
                  "reactivos.",
     "valor": 3,
     "hallazgo": "La metodología de desarrollo es congruente con el proyecto y está instanciada con "
                 "roles, eventos y Definition of Done. DMAIC y los experimentos de control dan "
                 "rigor al módulo de IA. La metodología de investigación está incompleta: no hay "
                 "pregunta, hipótesis, operacionalización de variables ni matriz de congruencia. "
                 "Los instrumentos se aplicaron sin juicio de expertos ni prueba piloto, y el "
                 "reactivo 4 de la encuesta B dejó 21 de 30 respuestas sin interpretación.",
     "brecha": "Los documentos no coinciden: la tesina declara alcance descriptivo-correlacional y "
               "el documento de Necesidades lo describe como descriptivo con enfoque mixto. No se "
               "anexa evidencia de la aplicación de Scrum (tablero, minutas, retrospectivas).",
     "accion": "Construir la matriz de congruencia (problema, pregunta, objetivos, variables, "
               "instrumentos) y revisarla con los asesores del proyecto. Validar los instrumentos por juicio de "
               "expertos y pilotaje antes de reaplicarlos. Unificar tipo, enfoque y alcance en "
               "todos los documentos y anexar la evidencia de los sprints."},

    {"n": 10, "elemento": "Arquitectura",
     "evidencia": "Charter, sección 15.2: arquitectura distribuida, 8 principios y 7 ADR. Sistema desplegado "
                  "en Azure Container Apps (México Central) con PostgreSQL Flexible Server y Blob "
                  "Storage. Latencia medida de 0.3 a 0.9 s contra un requisito de 5 s.",
     "valor": 4,
     "hallazgo": "La arquitectura cumple los requisitos actuales. Separa clientes, API y "
                 "microservicio de IA, se apoya en un contrato OpenAPI y está desplegada y en "
                 "operación. El aislamiento del modelo permite reentrenarlo o sustituirlo sin tocar "
                 "el resto. La documentación va detrás de lo construido: no hay ADR para Container "
                 "Apps ni para la verificación en dos pasos, y el diagrama no muestra el despliegue "
                 "real.",
     "brecha": "Los requisitos futuros que ya pidió el trabajo de campo no tienen diseño: "
               "expediente compartido para interconsulta (SC-01), exportación a PDF y JSON (SC-02) "
               "e interoperabilidad HL7/FHIR, excluida en la sección 11.2.",
     "accion": "Registrar ADR-008 (Azure Container Apps) y ADR-009 (verificación en dos pasos con "
               "TOTP). Agregar un diagrama de despliegue con los recursos reales. Diseñar en el "
               "modelo de datos y en la API el acceso compartido y la exportación antes de decidir "
               "SC-01 y SC-02."},

    {"n": 11, "elemento": "Roles y responsabilidades",
     "evidencia": "Charter, sección 19.1: tabla de roles de los tres integrantes y responsabilidades "
                  "compartidas. Sección 14.3: Product Owner y Scrum Master rotativo. Sección 19.2.3: matriz de "
                  "escalamiento.",
     "valor": 3,
     "hallazgo": "Cada componente de software tiene responsable. Las actividades críticas "
                 "transversales no lo tienen: protocolo y ventana de pruebas, trabajo de campo y "
                 "consentimiento, redacción de la memoria, despliegue en Azure y seguimiento de "
                 "riesgos. El Project Manager concentra la dirección, el backlog, el módulo de IA, "
                 "la evaluación de cambios y la comunicación con asesores, lo que contradice la "
                 "redundancia de roles que R-07 ofrece como mitigación.",
     "brecha": "No hay suplente designado por componente ni reparto escrito de las tareas "
               "académicas y de investigación.",
     "accion": "Listar las actividades críticas hasta la entrega final y asignar a cada una "
               "responsable y suplente. Repartir entre los tres integrantes la conducción del "
               "trabajo de campo y la redacción de capítulos."},

    {"n": 12, "elemento": "Comunicación y cambios",
     "evidencia": "Charter, sección 19.2: canales, rituales y frecuencias (reunión semanal, asesores cada "
                  "quince días). Sección 19.3: proceso de solicitud de cambio en cinco pasos y cuatro "
                  "niveles de aprobación. Historial de versiones v1.0 a v2.4. Solicitudes SC-01 a "
                  "SC-13.",
     "valor": 3,
     "hallazgo": "El mecanismo formal existe y sirvió para registrar los hallazgos del trabajo de "
                 "campo, pero no se ha usado para decidir: las 13 solicitudes siguen en estado de "
                 "propuesta, y cinco son de tipo mayor y requieren a los asesores. En paralelo "
                 "entraron cambios sin solicitud (verificación en dos pasos, citas, alta de "
                 "pacientes con código).",
     "brecha": "No hay minutas de las reuniones con asesores ni bitácora de decisiones que "
               "demuestre que el proceso se ejecuta.",
     "accion": "Llevar las 13 solicitudes a una sesión con asesores y dejar cada una aceptada, "
               "rechazada o diferida con su justificación. Registrar las solicitudes "
               "retroactivas. Adoptar un formato de minuta con acuerdos, responsable y fecha."},

    {"n": 13, "elemento": "Interesados",
     "evidencia": "No existe registro de interesados. Aparecen dispersos en el Charter: médicos y "
                  "población encuestados (sección 20), médico en formación entrevistado (sección 21), asesores y "
                  "comité de titulación (sección 19.3.2), Secretaría de Salud y COFEPRIS (sección 11.1) y "
                  "responsable institucional pendiente (SC-13).",
     "valor": 2,
     "hallazgo": "Los interesados se pueden reconstruir leyendo el documento, pero no están "
                 "reunidos en un solo lugar ni clasificados por poder e interés, y no hay "
                 "estrategia de involucramiento. Dos interesados de influencia alta siguen sin "
                 "alcanzarse: un cardiólogo en ejercicio y quien decide la adopción en una "
                 "institución de salud.",
     "brecha": "Faltan el registro de interesados, la matriz poder-interés y un plan de gestión "
               "con responsable y frecuencia de contacto.",
     "accion": "Elaborar el registro de interesados (rol, interés, influencia, expectativa) y la "
               "matriz poder-interés. Definir cómo se involucra a cada grupo y agendar las "
               "entrevistas SC-12 y SC-13."},

    {"n": 14, "elemento": "RACI",
     "evidencia": "No existe matriz RACI en ningún documento del proyecto. Hay información parcial "
                  "en los niveles de aprobación (sección 19.3.2) y en la matriz de escalamiento "
                  "(sección 19.2.3).",
     "valor": 1,
     "hallazgo": "No está escrito quién ejecuta, quién aprueba, a quién se consulta y a quién se "
                 "informa en cada entregable. Tampoco consta quién revisa el Project Charter o la "
                 "memoria antes de enviarlos a los asesores.",
     "brecha": "Falta la matriz completa. Sin ella las solicitudes de cambio no tienen un aprobador "
               "con nombre y los entregables compartidos quedan sin dueño.",
     "accion": "Construir la matriz RACI con los entregables de la sección 16 en las filas y, en las "
               "columnas, los tres integrantes, los asesores del proyecto, el comité de "
               "titulación y el médico colaborador. Verificar que cada fila tenga un "
               "solo aprobador (A)."},

    {"n": 15, "elemento": "Project Charter",
     "evidencia": "Project Charter CardioDetect v2.4 (13/09/2026): 22 secciones y 59 páginas, con "
                  "historial de versiones y control de cambios.",
     "valor": 3,
     "hallazgo": "El Charter es completo en contenido y se actualizó con la evidencia de campo, pero "
                 "no tiene hoja de aprobación: no figuran patrocinador ni firmas de los asesores. "
                 "Hay incongruencias con el sistema actual. La sección 17.2 da la web por parcial y la "
                 "receta con firma por pendiente, cuando ya funcionan; las secciones 11.3 y 18.2 dan por "
                 "no implementado el segundo factor; la sección 12.2 promete entrevistar a especialistas y "
                 "se entrevistó a un médico en formación.",
     "brecha": "Le faltan componentes propios de un acta de constitución: patrocinador, resumen de "
               "hitos con fechas, presupuesto resumido y criterios de éxito del proyecto.",
     "accion": "Emitir la versión 2.5 con las secciones 11, 12.2, 17 y 18 alineadas al sistema "
               "desplegado. Añadir patrocinador, hitos, presupuesto y criterios de éxito. Cerrar "
               "con una hoja de aprobación firmada por el equipo y los asesores."},

    {"n": 16, "elemento": "Bibliografía",
     "evidencia": "Charter, sección 22: 34 referencias en seis grupos. Tesina, cap. 2: 13 referencias en "
                  "APA 7 verificadas contra DOI. Tesina, cap. 10 (lista final): pendiente.",
     "valor": 3,
     "hallazgo": "Las fuentes técnicas son pertinentes (XGBoost, NeuroKit2, el conjunto de datos, "
                 "PMBOK, Scrum). De las 34 referencias del Charter, 14 no tienen fecha y 7 son "
                 "documentación de herramientas. La NOM-024-SSA3-2010 ya se sustituyó por la "
                 "NOM-024-SSA3-2012 en la v2.4, pero sigue citada la Ley Federal sobre Metrología y "
                 "Normalización, abrogada en 2020 por la Ley de Infraestructura de la Calidad.",
     "brecha": "El Charter no recoge la evidencia clínica que sí está en la tesina (OMS, INEGI, "
               "Cook et al.). No hay autores de metodología de la investigación, muestreo o "
               "validación de instrumentos, y la lista final de la memoria no existe.",
     "accion": "Sustituir la ley abrogada y verificar la vigencia de todas las fuentes "
               "normativas. Integrar una bibliografía única en APA 7 para el Charter y la memoria, "
               "con fecha y URL de consulta. Añadir referencias de metodología de la investigación "
               "y de validación de instrumentos."},
]

# Acciones priorizadas: (prioridad, acción, elementos que atiende)
PRIORIDADES = [
    ("1", "Cerrar el diseño de investigación con los asesores del proyecto: pregunta, supuestos, "
          "variables y matriz de congruencia. Validar y pilotear los instrumentos antes de "
          "reaplicarlos.", "5, 9"),
    ("2", "Terminar la actualización normativa: llevar la NOM-024-SSA3-2012 al Documento Técnico y "
          "a la tesina, sustituir la ley abrogada y decidir sobre la firma electrónica avanzada.",
     "4, 6, 16"),
    ("3", "Completar la gestión formal del proyecto: presupuesto, cronograma con fechas, registro "
          "de interesados, matriz RACI y responsables de las actividades críticas. Integrarlo en el "
          "Charter v2.5 con hoja de aprobación.", "7, 11, 13, 14, 15"),
    ("4", "Decidir con los asesores las 13 solicitudes de cambio, empezando por SC-07 (alcance "
          "diagnóstico) y SC-01 (interconsulta), y registrar los cambios ya implementados.",
     "2, 3, 5, 12"),
    ("5", "Preparar la ventana de pruebas: protocolo, matriz de trazabilidad, indicadores de "
          "impacto y prueba con fotografías reales (R-05).", "3, 6, 8, 10"),
]
