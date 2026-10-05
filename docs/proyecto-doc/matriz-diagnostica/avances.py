# -*- coding: utf-8 -*-
"""Seguimiento de la Matriz diagnóstica de CardioDetect.

El diagnóstico del 13/09/2026 (contenido.py) no se reescribe. Cada corte de seguimiento agrega
una entrada a AVANCES, y build.py la convierte en una columna nueva de la matriz y otra de la
tabla de prioridades. filas: n -> (valoración vigente, texto del avance).
"""

AVANCES = [
    {"titulo": "Avance al 29 de septiembre de 2026",
     "fecha": "29 de septiembre de 2026",
     "pendientes": (
         "Los tres elementos críticos se atendieron con la sección 25 del Project Charter 2.6. "
         "Para la presentación del 18 de noviembre pesan cuatro pendientes: la decisión de las "
         "solicitudes de cambio con los asesores, la validación con el aplicativo, la "
         "evaluación del modelo sin fuga y el crédito de Azure, que se agota antes de esa "
         "fecha."),
     "filas": {
         1: (3, "El reporte de titulación del 24 de septiembre planteó el problema con los datos "
                "de la encuesta A y con Cook et al. (2020). La sección 5 del Charter todavía no "
                "cita fuentes. El tiempo de interpretación sigue sin medirse: quedó registrado "
                "como SC-19 y se medirá en la validación con el aplicativo, del 19 al 30 de octubre."),
         2: (3, "La segunda entrevista (Charter, sección 22) respaldó el triaje en paralelo en "
                "urgencias, lo contrario de la verificación posterior que prefirió el primer "
                "informante; el desacuerdo quedó abierto. En la encuesta C (n = 6), tres médicos "
                "eligieron el error de interpretación como el problema que la herramienta "
                "resuelve mejor y dos la demora. Las cuatro clases no se ampliaron y SC-07 sigue "
                "sin decisión."),
         3: (3, "El Charter 2.5 calculó el costo por estudio (sección 24): de 8 a 26 pesos si lo "
                "paga un solo médico y de 1 a 3 pesos con 1 000 estudios al mes, de donde salió "
                "la propuesta de vender por hospital (SC-20). El sistema ya comparte pacientes "
                "entre médicos, lo que atiende la interconsulta (SC-01). Siguen sin medirse los "
                "indicadores de impacto, y el modelo de venta no se contrastará con quien decide "
                "la compra antes de la presentación: queda como trabajo posterior."),
         4: (3, "El reporte de titulación y el Charter citan la NOM-024-SSA3-2012; el Documento "
                "Técnico conserva dos menciones a la norma de 2010. La firma electrónica "
                "avanzada sigue como limitación declarada. El proyecto todavía no se vincula con "
                "la meta 3.4 de los ODS ni con el programa sectorial de salud."),
         5: (4, "El reporte de titulación formuló la pregunta de investigación, siete objetivos "
                "específicos con su forma de verificación y cuatro hipótesis con indicador y "
                "criterio (H1 a H4). Los objetivos aún no tienen fecha ni se enlazan con los OKR. "
                "La evaluación del modelo sin fuga del 27 de septiembre obliga a contrastar de "
                "nuevo H1: la sensibilidad para infarto bajó a 0.60 y el criterio es 0.95."),
         6: (4, "El Documento de Pruebas (17 de septiembre) reunió 51 casos, la matriz de "
                "trazabilidad entre requisitos y niveles de prueba y 283 pruebas automatizadas en "
                "verde. La integración continua pasó completa por primera vez el 21 de "
                "septiembre. El manual de usuario se escribió con capturas reales (documento de "
                "enmaquetado, capítulo 17). Faltan criterios de aceptación por requerimiento y la "
                "evidencia con usuarios."),
         7: (4, "El Charter 2.6 (sección 25) incorporó el cronograma planeado frente al real, "
                "un cronograma semanal con cinco hitos hasta la presentación del 18 de noviembre, "
                "la estimación del esfuerzo (1 620 horas-persona con un supuesto declarado de 15 "
                "horas por semana) y un presupuesto por rubro: $225 180 de personal como costo de "
                "oportunidad y de $473 a $4 684 de desembolso. El cálculo mostró que el crédito "
                "de Azure (100 USD) se agota entre el 2 de octubre y el 5 de noviembre, antes de "
                "la presentación. Faltan el registro de horas reales y el saldo real del "
                "crédito."),
         8: (4, "R-03 pasó a probabilidad alta por el agotamiento del crédito de Azure, y la "
                "mitigación de R-07 ya tiene suplentes por actividad. El 27 de septiembre "
                "apareció un riesgo que la matriz aún no registra: el conjunto de datos repite "
                "imágenes (927 archivos, 490 distintos) y las métricas publicadas tenían fuga; "
                "sin ella, la exactitud es 0.90 y la sensibilidad para infarto 0.60. La matriz "
                "sigue sin responsable, disparador ni fecha de revisión."),
         9: (3, "El reporte de titulación declaró la estrategia (aplicada; experimental en la "
                "parte técnica, descriptiva y transversal en la de campo) y definió las variables "
                "independiente, dependientes y controladas. Se aplicó la encuesta C (n = 6), cuyo "
                "instrumento salta del bloque D al reactivo F4 sin renumerar. Siguen pendientes "
                "la matriz de congruencia, el juicio de expertos y un tipo de estudio único en "
                "todos los documentos."),
         10: (4, "Hubo tres despliegues más sobre la misma arquitectura (hasta la IA v4, el "
                 "backend v7 y el frontend v8) sin cambios de diseño, y el sistema ya comparte "
                 "pacientes entre médicos (SC-01). ADR-008 y ADR-009 siguen sin registrarse y la "
                 "exportación a PDF y JSON (SC-02) sigue en propuesta."),
         11: (4, "El Charter 2.6 asignó responsable, suplente y fecha límite a las once "
                 "actividades críticas hasta la presentación (sección 25.5). Diego Baca quedó a "
                 "cargo de la operación del sistema y de prepararlo para la validación, y Roman "
                 "Cruz de la validación con el aplicativo; la memoria se reparte por componente. El "
                 "Project Manager conserva la aprobación de los incrementos como Product Owner."),
         12: (3, "Las solicitudes pasaron de 13 a 20 y ninguna tiene decisión de los asesores: 18 "
                 "siguen en propuesta, SC-14 quedó calculada y SC-16 diferida. Algunas, como la "
                 "interconsulta, se implementaron sin esa decisión. Los cambios hechos quedaron "
                 "descritos en once bitácoras del repositorio (del 13 al 24 de septiembre). La "
                 "sesión con asesores quedó programada antes del 9 de octubre. Siguen sin "
                 "minutas."),
         13: (4, "El Charter 2.6 incorporó el registro de 13 interesados con relación, "
                 "expectativa, poder e interés, la matriz de poder e interés y un plan de "
                 "involucramiento con responsable y frecuencia (secciones 25.1 a 25.3). Siete "
                 "quedaron en el cuadrante de poder alto e interés bajo. No quedan entrevistas: al "
                 "cardiólogo en ejercicio se le invitará a la validación con el aplicativo, y la "
                 "consulta al responsable de compra de un hospital queda para después de la "
                 "presentación."),
         14: (4, "El Charter 2.6 incorporó la matriz RACI (sección 25.4): 21 entregables y "
                 "actividades en las filas y, en las columnas, los tres integrantes, los "
                 "asesores, el comité de titulación y los evaluadores. Cada fila tiene un solo "
                 "aprobador; el Project Manager aprueba 11 de las 21. Falta que los tres "
                 "integrantes y los asesores la validen."),
         15: (4, "Se emitieron la versión 2.5 (21 de septiembre: segunda entrevista, encuesta C "
                 "y costo por estudio) y la 2.6 (29 de septiembre: interesados, RACI, cronograma "
                 "y presupuesto). La 2.6 también alineó con el sistema desplegado las secciones "
                 "11.3, 17.2, 17.4 y 18.2, que daban por pendientes la web, el despliegue y el "
                 "segundo factor. Faltan la hoja de aprobación firmada, el patrocinador y los "
                 "criterios de éxito."),
         16: (4, "El Charter 2.6 sustituyó la Ley Federal sobre Metrología y Normalización por la "
                 "Ley de Infraestructura de la Calidad (DOF, 1 de julio de 2020) y añadió las "
                 "fuentes del presupuesto. El reporte de titulación ya tiene su lista final en "
                 "APA 7, con citas verificadas. Faltan referencias de metodología y de validación "
                 "de instrumentos, y una bibliografía única para el Charter y la memoria."),
     },
     "prioridades": [
         "**Parcial.** El reporte de titulación formuló la pregunta, cuatro hipótesis con "
         "indicador y las variables. Faltan la matriz de congruencia y la validación de los "
         "instrumentos.",
         "**Parcial.** El Charter 2.6 sustituyó la ley abrogada y el reporte cita la norma de "
         "2012. El Documento Técnico sigue con la de 2010; la firma avanzada queda como "
         "limitación.",
         "**Avanzada.** El Charter 2.6 incorporó presupuesto, cronograma con fechas, "
         "interesados, RACI y suplentes (sección 25). Falta la hoja de aprobación firmada.",
         "**Sin avance.** Las solicitudes subieron a 20 y ninguna tiene decisión de los "
         "asesores. La sesión quedó programada antes del 9 de octubre.",
         "**Parcial.** Ya existen 51 casos y la matriz de trazabilidad. La validación con el "
         "aplicativo quedó programada del 19 al 30 de octubre.",
     ]},
]
