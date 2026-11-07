# -*- coding: utf-8 -*-
"""Seccion 28 — Acciones de la Matriz Diagnostica (v2.10, 25/10/2026).

Reune las acciones que fijo la matriz diagnostica del 13/09/2026 (matriz-diagnostica/contenido.py),
partidas en sus partes, con el lugar del Charter donde se atienden y su estado. Tambien contiene
los productos que completaron las acciones que dependian solo de este documento. Los datos estan
en listas para que el mismo contenido se pueda llevar al Charter en Google Docs.
"""
from charter_lib import caption, h1, h2, h3, para, table
from seccion25 import INICIAL

FECHA_ESTADO = "25 de octubre"

# Estados de una accion. El orden es el del resumen de la seccion 28.1.
CUMPLIDA = "Cumplida"
NUEVA = "Cumplida en esta versión"
PARCIAL = "Parcial"
EN_CURSO = "En curso"
PENDIENTE = "Pendiente"
DIFERIDA = "Diferida"

# clave, elemento (solo en la primera parte), accion, donde se atiende, estado
ACCIONES = [
    ("1.1", "Propósito y contexto",
     "Incorporar a la sección 5 las fuentes verificadas: OMS (2021), INEGI (2024) y Cook et al. "
     "(2020).",
     "Sección 5.1 y referencias de la sección 29.2.", CUMPLIDA),
    ("1.2", "",
     "Reformular el problema sobre los ejes confirmados y reportar la proporción que no percibe "
     "el cuello de botella.",
     "Sección 5.5: tres ejes confirmados y la demora como hipótesis, que percibe el 50.0 % y "
     "niega el 30.8 %.", CUMPLIDA),
    ("1.3", "",
     "Medir el tiempo de interpretación de un ECG en al menos una institución (SC-13).",
     "Indicador I-1 (sección 7.2), medido en la validación con el aplicativo (SC-19).",
     EN_CURSO),
    ("2.1", "Justificación",
     "Resolver SC-07 con los asesores: ampliar las clases con otro conjunto de datos o acotar la "
     "justificación a las cuatro actuales.",
     "Sección 7.1: justificación acotada a las cuatro clases y alteraciones de frecuencia y QRS "
     "señaladas por medición. SC-07 en la sección 19.3.4.",
     PARCIAL + ": falta la decisión de los asesores"),
    ("2.2", "",
     "Incorporar el modo de verificación posterior a la lectura (SC-08).",
     "Registro de decisiones, sección 19.3.4.", PENDIENTE + ": decide el equipo"),
    ("2.3", "",
     "Contrastar la justificación con un cardiólogo en ejercicio (SC-12).",
     "Plan de involucramiento, acción I-07 (sección 25.3).",
     EN_CURSO + ": invitado a la validación"),
    ("3.1", "Necesidad de negocio e impacto",
     "Definir dos o tres indicadores de impacto y medirlos en la ventana de pruebas.",
     "Sección 7.2: cinco indicadores, I-1 a I-5, con cálculo, meta y fuente. I-5 ya está "
     "calculado en las secciones 24 y 26.",
     EN_CURSO + ": I-1 a I-4 se miden en la validación"),
    ("3.2", "",
     "Entrevistar a un responsable institucional (SC-10 y SC-13).",
     "Plan de involucramiento, acción I-08 (sección 25.3).",
     DIFERIDA + " a después de la presentación"),
    ("3.3", "",
     "Evaluar el expediente compartido para la interconsulta (SC-01).",
     "Pacientes compartidos entre médicos desde el 17 de septiembre y transferencia de "
     "pacientes (SC-25); secciones 17.1 y 19.3.5.",
     CUMPLIDA + "; falta que los asesores la ratifiquen"),
    ("4.1", "Alineación estratégica",
     "Vincular el proyecto con la meta 3.4 de los ODS y con el programa sectorial de salud "
     "vigente.",
     "Secciones 9.4 a 9.6: metas 3.4 y 9.5 y Programa Sectorial de Salud 2025-2030.", CUMPLIDA),
    ("4.2", "",
     "Llevar la NOM-024-SSA3-2012 al Documento Técnico y a la memoria.",
     "El Documento Técnico y el reporte de titulación, que sustituyó al borrador de la memoria, "
     "citan la norma de 2012.", CUMPLIDA),
    ("4.3", "",
     "Decidir si se integra la firma electrónica avanzada o se mantiene como limitación "
     "declarada.",
     "Limitación declarada en la sección 11.1 y en RNF-02 (sección 13.2).", CUMPLIDA),
    ("5.1", "Alcance y objetivos",
     "Reescribir los objetivos específicos en formato SMART y enlazar cada uno con un OKR.",
     "Sección 28.3.1: meta, fecha límite y OKR de cada objetivo.", NUEVA),
    ("5.2", "",
     "Formular la pregunta de investigación y los supuestos.",
     "Sección 12.3: pregunta e hipótesis H1 a H4. Supuestos en las secciones 12.4 y 18.1.",
     CUMPLIDA),
    ("5.3", "",
     "Registrar las ampliaciones de alcance como solicitudes de cambio retroactivas.",
     "Sección 19.3.5: SC-21 a SC-28.", CUMPLIDA + "; falta que los asesores las aprueben"),
    ("6.1", "Requerimientos y entregables",
     "Construir la matriz que une cada requerimiento con su caso de prueba y su evidencia.",
     "Sección 28.3.2 y matriz de trazabilidad del Documento de Pruebas (sección 9.1).",
     CUMPLIDA),
    ("6.2", "",
     "Agregar criterios de aceptación a cada RF y RNF y dar de alta los requerimientos nuevos.",
     "Sección 28.3.2: criterios de los 23 requerimientos y ocho requerimientos nuevos.", NUEVA),
    ("6.3", "",
     "Terminar el manual de usuario y el protocolo de pruebas antes de la ventana de "
     "evaluación.",
     "Manual con capturas reales (Documento de Enmaquetado, capítulo 17) y protocolo en el "
     "Documento de Pruebas 1.2.",
     CUMPLIDA + "; la evidencia con usuarios está en curso"),
    ("7.1", "Costos, cronograma y presupuesto",
     "Elaborar el presupuesto por rubro y un diagrama de Gantt con fechas, parciales, ventana de "
     "pruebas y entrega de la memoria.",
     "Secciones 25.6, 25.7, 26.10 y 26.11.", CUMPLIDA),
    ("7.2", "",
     "Reconstruir el esfuerzo real con el historial del repositorio y compararlo con lo "
     "planeado.",
     "Sección 25.6: fases planeadas frente a las reales. Las horas, en la sección 28.4.",
     PARCIAL + ": no hay registro de horas"),
    ("7.3", "",
     "Calcular cuánto dura el crédito de Azure al ritmo de gasto actual.",
     "Sección 26.4: alcanza hasta finales de noviembre.", CUMPLIDA),
    ("8.1", "Supuestos, limitaciones y riesgos",
     "Agregar a la matriz de riesgos responsable, disparador, estado y fecha de revisión, y "
     "revisarla en cada revisión de sprint.",
     "Sección 28.3.3.", NUEVA),
    ("8.2", "",
     "Dar de alta los riesgos nuevos: vigencia de la norma citada, crédito de la nube y "
     "concentración de tareas en una persona.",
     "R-03 actualizado y R-14 y R-15 nuevos en la sección 18.3.", NUEVA),
    ("8.3", "",
     "Planear la prueba con fotografías reales dentro de la ventana de evaluación.",
     "Hito de cierre de la validación (sección 27.2) y R-05.", EN_CURSO),
    ("9.1", "Metodología",
     "Construir la matriz de congruencia y revisarla con los asesores del proyecto.",
     "Sección 12.4. La revisión de los asesores va con la firma de la hoja de aprobación.",
     PARCIAL + ": falta la revisión de los asesores"),
    ("9.2", "",
     "Validar los instrumentos por juicio de expertos y pilotaje antes de reaplicarlos.",
     "Sección 12.4: limitación declarada, con las referencias de la sección 29.9. Ningún "
     "instrumento se reaplicó.", DIFERIDA + " a después de la presentación"),
    ("9.3", "",
     "Unificar tipo, enfoque y alcance del estudio en todos los documentos.",
     "Sección 12.4, igual al reporte de titulación.", CUMPLIDA),
    ("9.4", "",
     "Anexar la evidencia de la aplicación de Scrum.",
     "Rondas con su bitácora en docs/cambios y despliegues de la sección 14.1.",
     PARCIAL + ": no hay tablero ni actas de retrospectiva"),
    ("10.1", "Arquitectura",
     "Registrar ADR-008 (Azure Container Apps) y ADR-009 (verificación en dos pasos).",
     "Sección 15.2.2.", CUMPLIDA),
    ("10.2", "",
     "Agregar un diagrama de despliegue con los recursos reales.",
     "Sección 28.3.4, como tabla de recursos.", NUEVA),
    ("10.3", "",
     "Diseñar el acceso compartido y la exportación antes de decidir SC-01 y SC-02.",
     "Acceso compartido en operación (SC-01 y SC-25). La exportación a PDF y JSON (SC-02) no "
     "tiene diseño.", PARCIAL + ": falta SC-02"),
    ("11.1", "Roles y responsabilidades",
     "Listar las actividades críticas hasta la entrega final y asignar a cada una responsable y "
     "suplente.", "Sección 25.5.", CUMPLIDA),
    ("11.2", "",
     "Repartir entre los tres integrantes la conducción del trabajo de campo y la redacción de "
     "la memoria.",
     "Sección 25.5: la validación, a cargo de Roman Cruz; la memoria, por componente.",
     CUMPLIDA),
    ("12.1", "Comunicación y cambios",
     "Llevar las solicitudes de cambio a una sesión con los asesores y dejar cada una "
     "aceptada, rechazada o diferida.",
     "Sección 19.3.4: decisiones del Project Manager y de los componentes registradas. La "
     "sesión de octubre no decidió las mayores.", PARCIAL + ": faltan ocho de los asesores"),
    ("12.2", "",
     "Registrar las solicitudes retroactivas.", "Sección 19.3.5.", CUMPLIDA),
    ("12.3", "",
     "Adoptar un formato de minuta con acuerdos, responsable y fecha.", "Sección 19.2.4.",
     CUMPLIDA),
    ("13.1", "Interesados",
     "Elaborar el registro de interesados y la matriz de poder e interés.",
     "Secciones 25.1 y 25.2.", CUMPLIDA),
    ("13.2", "",
     "Definir cómo se involucra a cada grupo y agendar las entrevistas SC-12 y SC-13.",
     "Sección 25.3. SC-12 se atiende en la validación y SC-13 quedó diferida.", CUMPLIDA),
    ("14.1", "RACI",
     "Construir la matriz RACI con los entregables de la sección 16 y los participantes del "
     "proyecto.", "Sección 25.4.", CUMPLIDA),
    ("14.2", "",
     "Verificar que cada fila tenga un solo aprobador.", "Sección 25.4.", CUMPLIDA),
    ("15.1", "Project Charter",
     "Emitir una versión con las secciones 11, 12.2, 17 y 18 alineadas al sistema desplegado.",
     "Versiones 2.5 a 2.10 (sección 19.3.3). Esta versión corrige el objetivo de la sección "
     "12.2 que prometía entrevistar a especialistas.", CUMPLIDA),
    ("15.2", "",
     "Añadir patrocinador, hitos, presupuesto y criterios de éxito.",
     "Secciones 27.1, 27.2, 26.10 y 27.4.", CUMPLIDA),
    ("15.3", "",
     "Cerrar con una hoja de aprobación firmada por el equipo y los asesores.",
     "Sección 27.7: la hoja existe y no tiene firmas.", PENDIENTE + ": firmas"),
    ("16.1", "Bibliografía",
     "Sustituir la ley abrogada y verificar la vigencia de todas las fuentes normativas.",
     "Ley de Infraestructura de la Calidad, NOM-024-SSA3-2012 y Programa Sectorial verificados "
     "en el DOF (sección 29.1). La Ley General de Salud y el Cuadro Básico siguen sin fecha.",
     PARCIAL),
    ("16.2", "",
     "Integrar una bibliografía única en APA 7 para el Charter y la memoria, con fecha y URL de "
     "consulta.",
     "El reporte de titulación tiene su propia lista en APA 7.",
     PENDIENTE + ": con la memoria del 13 de noviembre"),
    ("16.3", "",
     "Añadir referencias de metodología de la investigación y de validación de instrumentos.",
     "Sección 29.9, citadas en la sección 12.4.", NUEVA),
]

# prioridad, accion de la matriz, elementos, estado al 25 de octubre
PRIORIDADES = [
    ("1", "Cerrar el diseño de investigación con los asesores: pregunta, supuestos, variables y "
          "matriz de congruencia. Validar y pilotear los instrumentos antes de reaplicarlos.",
     "5 y 9",
     "Avanzada. Pregunta, hipótesis, tipo de estudio y matriz de congruencia en las secciones "
     "12.3 y 12.4; objetivos con meta y fecha en la sección 28.3.1. La validación de los "
     "instrumentos por expertos queda como limitación declarada."),
    ("2", "Terminar la actualización normativa: NOM-024-SSA3-2012 en el Documento Técnico y en la "
          "memoria, sustitución de la ley abrogada y decisión sobre la firma electrónica "
          "avanzada.", "4, 6 y 16",
     "Cumplida. El Charter, el Documento Técnico y el reporte de titulación citan la norma de "
     "2012, la ley abrogada se sustituyó y la firma avanzada quedó como limitación. Faltan las "
     "fechas de la Ley General de Salud y del Cuadro Básico."),
    ("3", "Completar la gestión formal: presupuesto, cronograma con fechas, registro de "
          "interesados, matriz RACI, responsables de las actividades críticas y hoja de "
          "aprobación.", "7, 11, 13, 14 y 15",
     "Avanzada. Todo está en las secciones 25 a 27, con el seguimiento de riesgos de la "
     "sección 28.3.3. Falta que se firme la hoja de aprobación."),
    ("4", "Decidir con los asesores las solicitudes de cambio, empezando por SC-07 y SC-01, y "
          "registrar los cambios ya implementados.", "2, 3, 5 y 12",
     "Parcial. La sesión de octubre no tomó decisiones. Están registradas las decisiones del "
     "Project Manager y de los componentes y los cambios retroactivos (secciones 19.3.4 y "
     "19.3.5)."),
    ("5", "Preparar la ventana de pruebas: protocolo, matriz de trazabilidad, indicadores de "
          "impacto y prueba con fotografías reales (R-05).", "3, 6, 8 y 10",
     "En curso. El protocolo, la trazabilidad, los criterios de aceptación y los indicadores "
     "están listos (Documento de Pruebas y secciones 7.2 y 28.3.2). La validación cierra el 30 "
     "de octubre."),
]

# objetivo de la seccion 12.2, meta medible, fecha limite (plan de la seccion 25.6), OKR, estado
OBJETIVOS = [
    ("Diseñar y entrenar el pipeline de inteligencia artificial",
     "Exactitud de 0.85 o más en validación cruzada con ECG distintos (H1)",
     "30 de junio (fases F1 y F3)", "O1",
     "Cumplido: 0.903 ± 0.019 en la evaluación del 27 de septiembre"),
    ("Priorizar la sensibilidad clínica del modelo",
     "Sensibilidad para infarto de 0.95 o más con ECG distintos (H1, ADR-005)",
     "6 de noviembre (despliegue final)", "O1",
     "No cumplido: 0.60. El reentrenamiento sigue sin decidirse"),
    ("Validar la honestidad del modelo",
     "Con sólo rasgos de calibración, exactitud cercana al azar; con sólo morfología, 0.02 o "
     "menos por debajo del modelo completo (H2)",
     "30 de junio (fase F3)", "O2",
     "Cumplido: 0.333 y 0.906 frente a 0.903; p = 0.02"),
    ("Construir el backend centralizado",
     "Todas las operaciones conformes al contrato OpenAPI; carga, predicción, validación, receta "
     "y firma guardadas en la base de datos",
     "31 de mayo (fase F2)", "O4 y O5",
     "Cumplido con retraso: PostgreSQL el 6 de septiembre; CP-48 y CP-49 aprobados"),
    ("Desarrollar la aplicación móvil para pacientes",
     "RF-M01 a RF-M05 cumplidos según los criterios de la sección 28.3.2 y APK instalable en "
     "Android",
     "30 de septiembre (fase F5)", "O5",
     "Cumplido: APK 1.0 el 12 de septiembre y 1.4.0 el 24"),
    ("Desarrollar la plataforma web y el motor de prescripción",
     "RF-W01 a RF-W06 cumplidos según sus criterios; todos los médicos evaluadores firman una "
     "receta sin ayuda (CA-07)",
     "31 de agosto (fase F4)", "O4",
     "Cumplido en pruebas, un mes tarde. CA-07 se mide en la validación"),
    ("Implementar el flujo de validación diagnóstica (HITL)",
     "Ninguna predicción entra al expediente sin decisión del médico; frecuencia dentro de ±5 "
     "lpm y QRS dentro de ±20 ms frente a lo impreso (H4)",
     "31 de octubre (fase F6)", "O4",
     "Cumplido: CP-32 a CP-34; H4 confirmada para frecuencia y QRS"),
    ("Desplegar la infraestructura y asegurar la transmisión de datos",
     "Los tres servicios en Azure con HTTPS, la IA sin acceso público y respuesta de la IA "
     "menor a 5 s (RNF-05)",
     "Noviembre (fase F7)", "O3",
     "Cumplido el 12 de septiembre. Falta medir la latencia en Azure"),
    ("Recabar evidencia empírica de aceptación",
     "Al menos dos encuestas y una entrevista; validación con 3 a 5 médicos que mida I-1 a I-4",
     "30 de octubre (cierre de la validación)", "O6",
     "Parcial: tres encuestas y dos entrevistas. La validación está en curso"),
]

# clave, criterio de aceptacion, casos que lo verifican (Documento de Pruebas 1.2 y pruebas
# automatizadas del backend)
CRITERIOS = [
    ("RF-M01", "El paciente activa su cuenta con el código de su médico, entra con contraseña y "
               "código del autenticador y cierra sesión. Un teléfono nuevo pide el código.",
     "CP-07, CP-14, CP-15; UAT-P01"),
    ("RF-M02", "El paciente consulta sus datos y corrige teléfono, contacto de emergencia y "
               "alergias. No puede cambiar los datos que mantiene el médico.",
     "Prueba del backend «El paciente corrige sus datos desde la app»"),
    ("RF-M03", "Una foto JPG o PNG del ECG se sube desde la cámara o la galería, se conserva "
               "aunque la IA falle y aparece en el historial del paciente.",
     "CP-18 a CP-22, CP-31, CP-44; UAT-P02, UAT-P04"),
    ("RF-M04", "El paciente ve, sin poder editarlas, la dieta y las recomendaciones que registró "
               "su médico.", "CP-37; UAT-P05"),
    ("RF-M05", "La receta firmada muestra fármaco, dosis, frecuencia, vía y fechas de inicio y "
               "fin.", "CP-37, CP-37b; UAT-P05"),
    ("RF-W01", "El médico entra con contraseña y código TOTP. En el primer acceso configura el "
               "autenticador con el código QR.", "CP-01 a CP-03, CP-40, CP-47; UAT-M01"),
    ("RF-W02", "El médico ve sólo a sus pacientes y abre el expediente de cualquiera de ellos en "
               "menos de un minuto.", "CP-16; UAT-M02"),
    ("RF-W03", "Al abrir un estudio se ven la foto, las regiones marcadas, la clase y la confianza "
               "por clase. La imagen no se entrega sin un token válido del mismo estudio.",
     "CP-21, CP-47; UAT-M03"),
    ("RF-W04", "El médico autoriza, deniega o corrige. Corregir exige la clase final, y queda "
               "registrado quién validó y cuándo.", "CP-32 a CP-34, CP-47; UAT-M04, UAT-M05"),
    ("RF-W05", "La receta sólo admite fármacos del catálogo, o uno con nombre libre declarado, y "
               "pasa a firmada únicamente con la contraseña de firma.",
     "CP-35, CP-36; UAT-M06 (CA-07)"),
    ("RF-W06", "Cada carga, validación, receta e intento fallido de firma deja un registro con "
               "usuario y hora.", "Sin caso dedicado en el Documento de Pruebas"),
    ("RF-B01", "Devuelve una de las cuatro clases con la confianza de cada una, y la misma imagen "
               "da siempre el mismo resultado. Con ECG distintos, exactitud de 0.85 o más y "
               "sensibilidad para infarto de 0.95 o más.",
     "CP-23, CP-26 a CP-28, CP-30, CP-43"),
    ("RF-B02", "Cada anomalía trae su derivación, su puntaje z y un recuadro en coordenadas de la "
               "imagen original.", "CP-24; UAT-M03"),
    ("RF-B03", "Una imagen en blanco, con ruido o que no es un ECG recibe un error 422 con la "
               "razón y ninguna predicción.", "CP-25; UAT-P03"),
    ("RF-B04", "Las respuestas de la API cumplen el esquema del contrato OpenAPI.",
     "CP-48, CP-49"),
    ("RF-B05", "La imagen se guarda antes de llamar a la IA y sólo se descarga con un enlace "
               "firmado y vigente del mismo estudio.", "CP-17, CP-21, CP-22, CP-44"),
    ("RNF-01", "Cada componente usa la tecnología declarada.",
     "Revisión del repositorio y de los Dockerfile"),
    ("RNF-02", "Todo el tráfico va por HTTPS. El segundo factor acepta un paso de desfase y "
               "bloquea después del quinto código incorrecto. La firma pide una segunda contraseña.",
     "CP-03 a CP-06, CP-36, CP-50"),
    ("RNF-03", "Un paciente no lee datos de otro ni notas clínicas, y un médico no opera sobre "
               "pacientes que no tiene asignados.", "CP-08 a CP-10"),
    ("RNF-04", "Los servicios corren en Azure con base de datos administrada, almacenamiento de "
               "objetos y secretos fuera del repositorio, y la prueba de humo pasa.",
     "CP-11, CP-42, CP-46"),
    ("RNF-05", "La IA responde en menos de 5 s por fotografía, y si no responde el backend corta "
               "la espera con un error.", "CP-29, CP-45; CA-05"),
    ("RNF-06", "El backend no arranca en producción con secretos de desarrollo, credenciales de "
               "demostración u orígenes abiertos.", "CP-11"),
    ("RNF-07", "Ningún cambio se integra sin que las pruebas automatizadas pasen en integración "
               "continua.", "512 pruebas en verde el 5 de octubre (sección 14.3)"),
]

# clave, requerimiento, criterio de aceptacion, origen y pruebas
NUEVOS_RF = [
    ("RF-M06", "Verificación en dos pasos del paciente con Google Authenticator y dispositivos de "
               "confianza en la aplicación.",
     "El paciente configura el autenticador al activar su cuenta, y un teléfono marcado como de "
     "confianza no vuelve a pedir el código.", "SC-21. CP-07; UAT-P01"),
    ("RF-W07", "Alta del paciente por el médico con un código de activación de un solo uso.",
     "El código se muestra una sola vez, uno nuevo invalida al anterior y un correo con cuenta "
     "se rechaza.", "SC-23. CP-12 a CP-15, CP-41; UAT-M07"),
    ("RF-W08", "Citas con calendario y horario de atención, que el paciente puede pedir desde la "
               "aplicación.",
     "No se reserva un horario ocupado ni se guardan bloques que se traslapan, y una cita pedida "
     "y cancelada se refleja en la web y en la aplicación.",
     "SC-22. CP-38, CP-39; UAT-M08, UAT-P06"),
    ("RF-W09", "Expediente con notas, imágenes y archivos.",
     "Cada nota guarda autor y fecha, y un archivo cuya extensión no corresponde a su contenido "
     "se rechaza.", "SC-24. CP-17, CP-46"),
    ("RF-W10", "Panel de administración, pacientes compartidos y transferencia del paciente a otro "
               "médico titular.",
     "Sólo el administrador entra al panel, un médico con acceso compartido no puede transferir y, "
     "sin conservar acceso, el médico anterior deja de ver el expediente.",
     "SC-25. Pruebas del backend del panel de administración y de la transferencia"),
    ("RF-W11", "Mensajes entre paciente y médico, avisos y anuncios.",
     "Sólo el administrador publica anuncios, un anuncio para médicos no lo ve el paciente y el "
     "aviso de un ECG validado no revela el diagnóstico.",
     "SC-26. Pruebas del backend de mensajes, avisos y anuncios"),
    ("RF-W12", "Eliminación de estudios cargados por error.",
     "Pide el motivo, no elimina un estudio validado y ni el paciente ni un médico sin acceso "
     "pueden eliminar.", "SC-27. Pruebas del backend de eliminación de estudios"),
    ("RF-W13", "Alerta en tiempo real de los estudios de riesgo alto, sin mostrar al paciente el "
               "prediagnóstico de la IA.",
     "Un estudio con infarto de 60 % o más, frecuencia en zona de peligro o QTc de 500 ms o más "
     "alerta a los médicos con acceso, y el paciente no recibe la clase, las probabilidades ni "
     "las mediciones.", "SC-28. Pruebas del backend de alertas"),
]

# id, responsable, disparador, estado al 25 de octubre
SEGUIMIENTO_RIESGOS = [
    ("R-01", "DE", "Una evaluación con ECG distintos baja una métrica ya publicada",
     "Materializado el 27 de septiembre. Falta reentrenar partiendo por archivo"),
    ("R-02", "DE", "Sensibilidad para infarto menor a 0.95 en la validación cruzada",
     "Activo: 0.60"),
    ("R-03", "DB", "El saldo del crédito no cubre el gasto previsto hasta el 18 de noviembre",
     "Vigilado cada lunes. El crédito alcanza hasta finales de noviembre"),
    ("R-04", "DB", "Una publicación del DOF modifica o sustituye la NOM-024-SSA3-2012",
     "Sin cambios. Se revisa antes de entregar la memoria"),
    ("R-05", "DE", "La exactitud con fotografías reales de la validación queda debajo de la del "
                   "conjunto de datos", "Abierto hasta medirlo en la validación"),
    ("R-06", "DB", "Un análisis de seguridad encuentra una brecha crítica o la bitácora muestra "
                   "un acceso indebido",
     "Vigilado: 28 brechas sin corregir, ninguna crítica"),
    ("R-07", "DE", "Más de una semana sin avance en una actividad de la ruta crítica",
     "Sin materializar. Hay suplente para cada actividad crítica"),
    ("R-08", "DE", "Un hito de la sección 27.2 pasa su fecha sin evidencia",
     "Materializado en dos hitos de octubre: la decisión de las solicitudes y la firma"),
    ("R-09", "RC", "En la validación un médico autoriza sin revisar o se niega a usar el "
                   "prediagnóstico", "Confirmado en las encuestas. Se mide en la validación"),
    ("R-10", "DB", "Azure o GitHub fallan más de un día, o cambian las condiciones de la "
                   "suscripción", "Sin materializar"),
    ("R-11", "DB", "Un despliegue no pasa la prueba de humo",
     "Mitigado. Falta la infraestructura declarada como código"),
    ("R-12", "RC", "La validación cierra sin el registro completo de las sesiones",
     "Parcialmente mitigado. La validación está en curso"),
    ("R-13", "DB", "Un usuario o un evaluador toma la predicción como diagnóstico",
     "Sin materializar. El paciente ya no ve el prediagnóstico (SC-28)"),
    ("R-14", "DE", "El Project Manager tiene dos actividades críticas con la misma fecha límite",
     "Activo: aprueba 11 de las 21 filas de la matriz RACI"),
    ("R-15", "DE", "Una norma o ley citada aparece abrogada, sustituida o reformada en el DOF",
     "Mitigado. Faltan las fechas de la Ley General de Salud y del Cuadro Básico"),
]

# recurso, servicio de Azure, configuracion, funcion
RECURSOS = [
    ("rg-cardiodetect", "Grupo de recursos", "México Central", "Agrupa todos los recursos del "
                                                               "proyecto"),
    ("cae-cardio", "Entorno de Container Apps", "Perfil de consumo y registros en Log Analytics",
     "Red común de los tres servicios"),
    ("ca-cardio-front", "Container App", "Ingreso externo con HTTPS; nginx con la web compilada "
                                         "(versión 8)",
     "Sirve la plataforma web y reenvía /api al backend"),
    ("ca-cardio-back", "Container App", "Ingreso externo con HTTPS; una réplica fija; identidad "
                                        "administrada (versión 7)",
     "API REST para la web y la aplicación móvil"),
    ("ca-cardio-ia", "Container App", "Ingreso sólo interno; modelo 1.2.0 (versión 4)",
     "Lector de fotografías y clasificador"),
    ("crcardiodetect2026", "Container Registry, nivel Basic", "Imágenes versionadas de los tres "
                                                              "servicios",
     "Origen de cada despliegue"),
    ("psql-cardiodetect", "PostgreSQL, servidor flexible B1ms", "Base cardiodetect con las "
                                                                "extensiones pgcrypto y citext",
     "Expedientes, estudios, validaciones, recetas y bitácora"),
    ("stcardiodetect2026", "Storage, Blob", "Contenedor ecg con regla de ciclo de vida de 90 días y "
                                            "contenedor expedientes",
     "Fotografías de los ECG y archivos del expediente"),
]


def conteo():
    """Acciones por estado, en el orden de la lista de estados."""
    orden = [CUMPLIDA, PARCIAL, EN_CURSO, PENDIENTE, DIFERIDA]
    n = dict.fromkeys(orden, 0)
    for a in ACCIONES:
        estado = CUMPLIDA if a[4] == NUEVA else a[4]
        n[next(e for e in orden if estado.startswith(e))] += 1
    return n


def resumen():
    n = conteo()
    nuevas = sum(1 for a in ACCIONES if a[4] == NUEVA)
    return ("De las %d acciones, %d están cumplidas, %d de ellas en esta versión; %d están "
            "cumplidas en parte, %d dependen de la validación con el aplicativo, %d esperan una "
            "decisión o una firma y %d quedaron diferidas para después de la presentación."
            % (len(ACCIONES), n[CUMPLIDA], nuevas, n[PARCIAL], n[EN_CURSO], n[PENDIENTE],
               n[DIFERIDA]))


# Textos de la seccion, en el orden en que aparecen. Se comparten con la copia en Google Docs.
INTRO = (
    "La matriz diagnóstica del proyecto, levantada el 13 de septiembre de 2026, evaluó dieciséis "
    "elementos y fijó para cada uno una acción, casi siempre con dos o tres partes, además de "
    "cinco acciones prioritarias. En los cortes de seguimiento del 29 de septiembre y del 20 de "
    "octubre la valoración media subió de 2.9 a 4.0, en una escala de 1 a 5. Esta sección "
    "registra cada acción con el lugar de este documento donde se atiende y su estado.")
P_REGISTRO = (
    "Cada acción lleva el número del elemento de la matriz y el de su parte. El estado es el del "
    "25 de octubre de 2026. Una acción está cumplida cuando su producto existe en este documento "
    "o en otro entregable del proyecto, y en curso cuando depende de la validación con el "
    "aplicativo, que cierra el 30 de octubre. Las pendientes esperan una decisión o una firma, y "
    "las diferidas son las que el equipo dejó registradas para después de la presentación.")
P_REGISTRO_2 = (
    "Las acciones pendientes y parciales se concentran en dos dependencias. Las solicitudes de "
    "cambio mayores, la ratificación de las retroactivas, la revisión de la matriz de "
    "congruencia y la firma de la hoja de aprobación esperan a los asesores. Las mediciones de "
    "impacto, la prueba con fotografías reales y el contraste con un cardiólogo en ejercicio "
    "esperan al cierre de la validación.")
P_PRIORIDADES = (
    "La matriz ordenó cinco acciones por prioridad. La segunda está cumplida y la cuarta es la "
    "más atrasada, porque depende de decisiones que no corresponden al equipo.")
P_PRODUCTOS = (
    "Seis acciones dependían sólo de este documento y seguían abiertas en el corte del 20 de "
    "octubre: la 5.1, la 6.2, la 8.1, la 8.2, la 10.2 y la 16.3. Esta versión las completa. "
    "Los riesgos nuevos de la acción 8.2 son R-14 y R-15 de la sección 18.3, y las referencias "
    "de la acción 16.3 están en la sección 29.9; el resto de los productos está en esta sección.")
P_OBJETIVOS = (
    "Los objetivos de la sección 12.2 están redactados como actividades. Cada uno tiene ahora una "
    "meta medible, la fecha en que debía cumplirse según el plan de la sección 25.6 y el "
    "resultado clave de la sección 14.3 con que se sigue.")
P_OBJETIVOS_2 = (
    "Siete de los nueve objetivos están cumplidos. El de sensibilidad clínica es el único que no "
    "alcanza su meta, y el de evidencia de aceptación depende de la validación en curso. El "
    "backend y la plataforma web se terminaron después de la fecha del plan, por el cambio de "
    "Laravel a Node (ADR-006) y porque el código se concentró en septiembre.")
P_CRITERIOS = (
    "Cada requerimiento de la sección 13 tiene un criterio que dice cuándo se da por cumplido y "
    "los casos que lo verifican. Los casos CP y UAT son los del Documento de Pruebas, versión 1.2 "
    "del 5 de octubre: los CP son pruebas ejecutadas y los UAT, casos de aceptación que se "
    "aplican en la validación con el aplicativo.")
P_CRITERIOS_2 = (
    "Las funciones que se agregaron entre el 12 y el 24 de septiembre no tenían requerimiento. Se "
    "dan de alta con las claves siguientes, ligadas a la solicitud retroactiva que las registró "
    "en la sección 19.3.5. Sus pruebas automatizadas están en la carpeta web/backend/tests del "
    "repositorio.")
P_RIESGOS = (
    "La matriz de la sección 18.3 tenía probabilidad, impacto y mitigación, pero no decía quién "
    "vigila cada riesgo ni qué hecho lo activa. El Project Manager responde por la matriz "
    "completa, como indica la matriz RACI, y cada riesgo lo sigue el responsable del componente "
    "o de la actividad de la sección 25.5 a la que pertenece.")
P_RIESGOS_2 = (
    "La matriz se revisa en cada revisión de sprint y, hasta la presentación, en tres fechas "
    "fijas: el 30 de octubre, al cerrar la validación; el 6 de noviembre, con el despliegue "
    "final; y el 13 de noviembre, al entregar la memoria. Cada revisión actualiza el estado y "
    "queda en la minuta de la sesión (sección 19.2.4).")
P_RECURSOS = (
    "La figura 1 muestra la arquitectura lógica. La vista de despliegue se presenta como tabla, "
    "con los recursos que existen en la suscripción de Azure for Students, todos en la región "
    "México Central.")
P_RECURSOS_2 = (
    "Las imágenes de contenedor se construyen en el equipo de desarrollo y se suben al registro, "
    "porque la suscripción no permite construirlas en Azure. Los secretos están en la "
    "configuración de cada contenedor y no en el repositorio (ADR-008).")
P_ABIERTAS = (
    "Dos acciones documentales siguen abiertas por falta de datos. El esfuerzo real (7.2) no se "
    "puede reconstruir: la bitácora de horas de la sección 25.8 no se llevó, y el historial del "
    "repositorio no mide horas, porque sus 71 cambios salen de una sola cuenta y se registraron "
    "en 17 días, del 1 de mayo al 7 de octubre. La evidencia de Scrum (9.4) se limita a las bitácoras de cada ronda en "
    "docs/cambios y a los despliegues, sin tablero ni actas de retrospectiva.")
P_ABIERTAS_2 = (
    "La bibliografía única (16.2) se integrará con la memoria que se entrega el 13 de noviembre, "
    "junto con las fechas que faltan en la Ley General de Salud y en el Cuadro Básico (16.1). La "
    "exportación a PDF y JSON (10.3) y el modo de verificación posterior a la lectura (2.2) "
    "dependen de que el equipo decida SC-02 y SC-08. La consulta a un responsable institucional "
    "(3.2) y la validación de los instrumentos por expertos (9.2) quedaron para después de la "
    "presentación.")


def build(doc):
    h1(doc, "28. Acciones de la Matriz Diagnóstica")
    para(doc, INTRO)

    h2(doc, "28.1 Registro de las acciones")
    para(doc, P_REGISTRO)
    table(doc, ["Clave", "Elemento", "Acción determinada en la matriz", "Dónde se atiende",
                "Estado al " + FECHA_ESTADO],
          [list(a) for a in ACCIONES], widths=[1.3, 2.3, 5.3, 4.6, 2.4], size=8)
    caption(doc, "Tabla 117. Acciones de la matriz diagnóstica y su estado.")
    para(doc, resumen() + " " + P_REGISTRO_2)

    h2(doc, "28.2 Acciones prioritarias")
    para(doc, P_PRIORIDADES)
    table(doc, ["Prioridad", "Acción", "Elementos", "Estado al " + FECHA_ESTADO],
          [list(p) for p in PRIORIDADES], widths=[1.9, 5.9, 1.9, 6.2], size=8.5)
    caption(doc, "Tabla 118. Acciones prioritarias de la matriz diagnóstica.")

    h2(doc, "28.3 Productos agregados en esta versión")
    para(doc, P_PRODUCTOS)

    h3(doc, "28.3.1 Objetivos específicos con meta y fecha")
    para(doc, P_OBJETIVOS)
    table(doc, ["Objetivo (sección 12.2)", "Meta medible", "Fecha límite", "OKR",
                "Estado al " + FECHA_ESTADO],
          [list(o) for o in OBJETIVOS], widths=[3.2, 5.0, 2.5, 1.3, 3.9], size=8.5)
    caption(doc, "Tabla 119. Objetivos específicos con meta, fecha y resultado clave.")
    para(doc, P_OBJETIVOS_2)

    h3(doc, "28.3.2 Criterios de aceptación de los requerimientos")
    para(doc, P_CRITERIOS)
    table(doc, ["Clave", "Criterio de aceptación", "Casos que lo verifican"],
          [list(c) for c in CRITERIOS], widths=[1.6, 9.6, 4.7], size=8.5)
    caption(doc, "Tabla 120. Criterios de aceptación de los requerimientos.")
    para(doc, P_CRITERIOS_2)
    table(doc, ["Clave", "Requerimiento", "Criterio de aceptación", "Origen y pruebas"],
          [list(r) for r in NUEVOS_RF], widths=[1.6, 4.4, 6.0, 3.9], size=8.5)
    caption(doc, "Tabla 121. Requerimientos agregados y sus criterios de aceptación.")

    h3(doc, "28.3.3 Seguimiento de los riesgos")
    para(doc, P_RIESGOS)
    table(doc, ["ID", "Responsable", "Disparador", "Estado al " + FECHA_ESTADO],
          [list(r) for r in SEGUIMIENTO_RIESGOS], widths=[1.2, 2.4, 6.2, 6.1], size=8.5)
    caption(doc, "Tabla 122. Responsable, disparador y estado de cada riesgo.")
    para(doc, INICIAL + ".", align_justify=False)
    para(doc, P_RIESGOS_2)

    h3(doc, "28.3.4 Recursos desplegados en Azure")
    para(doc, P_RECURSOS)
    table(doc, ["Recurso", "Servicio de Azure", "Configuración", "Función"],
          [list(r) for r in RECURSOS], widths=[3.3, 3.4, 5.1, 4.1], size=8.5)
    caption(doc, "Tabla 123. Recursos de CardioDetect desplegados en Azure.")
    para(doc, P_RECURSOS_2)

    h2(doc, "28.4 Acciones que siguen abiertas")
    para(doc, P_ABIERTAS)
    para(doc, P_ABIERTAS_2)
