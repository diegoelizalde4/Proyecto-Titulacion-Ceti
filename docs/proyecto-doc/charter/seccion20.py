# -*- coding: utf-8 -*-
"""Seccion 20 — Resultados de las encuestas (datos reales)."""
from charter_lib import bullets, caption, h1, h2, h3, note, numbers, para, table


def build(doc):
    h1(doc, "20. Resultados de las Encuestas Aplicadas a Médicos y Usuarios")
    para(doc,
         "Se aplicaron dos cuestionarios independientes: uno dirigido a **personal médico** "
         "(26 respuestas) y otro dirigido a la **población general** en su papel de paciente o "
         "usuario final (30 respuestas). Esta sección presenta el diseño de los instrumentos, "
         "los resultados obtenidos, su interpretación, las limitaciones metodológicas y las "
         "consecuencias que se derivan para el proyecto.")

    _diseno(doc)
    _medicos(doc)
    _general(doc)
    _analisis(doc)
    _limitaciones(doc)
    _hallazgos(doc)


# --------------------------------------------------------------------------
def _diseno(doc):
    h2(doc, "20.1 Objetivo de los instrumentos")
    para(doc,
         "Las encuestas persiguen tres objetivos: (i) **sustentar empíricamente la "
         "problemática** descrita en la sección 5, contrastando con quienes la viven los "
         "supuestos sobre carga de trabajo, pérdida de historial clínico y manejo de "
         "indicaciones en papel; (ii) **medir la aceptación** de una herramienta de apoyo "
         "diagnóstico basada en inteligencia artificial bajo un esquema de validación humana; y "
         "(iii) **priorizar requerimientos**, identificando qué funcionalidades aportan más "
         "valor a cada perfil de usuario y cuáles no estaban contempladas en el alcance.")

    h2(doc, "20.2 Diseño metodológico")
    table(doc,
          ["Elemento", "Definición"],
          [
              ["Enfoque", "Cuantitativo, de tipo descriptivo y transversal."],
              ["Instrumentos", "Dos cuestionarios estructurados autoadministrados en "
                               "formulario en línea, con reactivos cerrados de opción "
                               "categórica (mayoritariamente **Sí / No / Tal vez**) y "
                               "reactivos abiertos opcionales."],
              ["Encuesta A — personal médico", "16 reactivos (15 cerrados y 1 abierto). "
                                               "**n = 26** respuestas."],
              ["Encuesta B — población general", "4 reactivos cerrados. **n = 30** "
                                                 "respuestas."],
              ["Muestreo", "No probabilístico por conveniencia."],
              ["Periodo de levantamiento", "Encuesta A: 19 de enero de 2026 (7 respuestas) y "
                                           "7 de septiembre de 2026 (19 respuestas). "
                                           "Encuesta B: 7 de septiembre de 2026."],
              ["Consideraciones éticas", "Participación voluntaria y anónima. Los formularios "
                                         "no recaban nombre, institución ni dato alguno que "
                                         "permita identificar a la persona, ni información "
                                         "clínica de terceros."],
              ["Tratamiento de los datos", "Análisis de frecuencias absolutas y relativas por "
                                           "reactivo. Los porcentajes se calculan sobre las "
                                           "respuestas efectivas de cada reactivo, por lo que "
                                           "la base puede variar cuando hubo omisiones."],
              ["Fuente de los datos", "Exportación en CSV de los formularios en línea, "
                                      "conservada como anexo del proyecto."],
          ],
          widths=[4.2, 11.7], size=9)
    caption(doc, "Tabla 19. Diseño metodológico de las encuestas.")


# --------------------------------------------------------------------------
def _medicos(doc):
    h2(doc, "20.3 Encuesta A — Personal médico (n = 26)")
    para(doc,
         "Los resultados se agrupan en tres bloques temáticos: el contexto de la práctica "
         "clínica y la problemática, la aceptación del apoyo diagnóstico automatizado, y los "
         "requerimientos operativos y de presentación de la información.")

    h3(doc, "20.3.1 Contexto de la práctica clínica y validación de la problemática")
    table(doc,
          ["Reactivo", "Respuestas", "Base"],
          [
              ["1. ¿Utiliza actualmente algún software digital para gestionar los expedientes "
               "de sus pacientes cardiológicos?",
               "**No 61.5 %** (16) · Sí 34.6 % (9) · Tal vez 3.8 % (1)", "26"],
              ["2. ¿El tiempo invertido en la lectura manual de un ECG de rutina le resta "
               "tiempo de atención directa con el paciente?",
               "**Sí 50.0 %** (13) · No 30.8 % (8) · Tal vez 19.2 % (5)", "26"],
              ["5. ¿Con qué frecuencia recibe pacientes que han olvidado su historial clínico "
               "o estudios previos?",
               "Siempre 34.6 % (9) · Frecuentemente 34.6 % (9) · A veces 23.1 % (6) · Nunca "
               "7.7 % (2)", "26"],
              ["6. ¿La falta de adherencia al tratamiento es una causa principal de recaídas "
               "en sus pacientes?",
               "**Sí 57.7 %** (15) · No 30.8 % (8) · Tal vez 11.5 % (3)", "26"],
              ["11. ¿Utiliza alguna herramienta para calcular el riesgo cardiovascular de sus "
               "pacientes?",
               "Sí 50.0 % (13) · No 42.3 % (11) · Tal vez 7.7 % (2)", "26"],
          ],
          widths=[6.6, 7.6, 1.7], size=9)
    caption(doc, "Tabla 20. Contexto de la práctica clínica y problemática (encuesta A).")

    h3(doc, "20.3.2 Aceptación del apoyo diagnóstico automatizado")
    table(doc,
          ["Reactivo", "Respuestas", "Base"],
          [
              ["3. ¿Confiaría en un sistema de inteligencia artificial que le brinde una "
               "segunda opinión o prediagnóstico sobre un ECG?",
               "Sí 57.7 % (15) · Tal vez 23.1 % (6) · **No 19.2 %** (5)", "26"],
              ["4. ¿Le resultaría útil que el sistema marque automáticamente las zonas del ECG "
               "donde detecta anomalías?",
               "**Sí 69.2 %** (18) · No 30.8 % (8)", "26"],
              ["10. ¿Estaría dispuesto a validar manualmente el diagnóstico sugerido por la IA "
               "para que el sistema aprenda?",
               "Sí 56.0 % (14) · No 28.0 % (7) · Tal vez 16.0 % (4)", "25"],
              ["12. ¿Cómo prefiere que el sistema le presente la predicción de riesgo?",
               "**Probabilidad porcentual 65.4 %** (17) · Clasificación categórica 34.6 % (9)",
               "26"],
          ],
          widths=[6.6, 7.6, 1.7], size=9)
    caption(doc, "Tabla 21. Aceptación del apoyo diagnóstico automatizado (encuesta A).")

    h3(doc, "20.3.3 Requerimientos operativos y de presentación de la información")
    table(doc,
          ["Reactivo", "Respuestas", "Base"],
          [
              ["7. ¿Considera indispensable que el sistema genere reportes en PDF para "
               "imprimir o enviar por correo?",
               "Sí 46.2 % (12) · No 30.8 % (8) · Tal vez 23.1 % (6)", "26"],
              ["8. ¿Qué tan importante es acceder a los datos de sus pacientes desde fuera del "
               "consultorio?",
               "**Indispensable 53.8 %** (14) · Regular 42.3 % (11) · No indispensable 3.8 % "
               "(1)", "26"],
              ["9. ¿Prefiere visualizar los datos del paciente en tablas numéricas o en "
               "gráficos de tendencia?",
               "**Tablas numéricas 70.8 %** (17) · Gráficas 29.2 % (7)", "24"],
              ["13. ¿Es un requisito que el sistema permita exportar los informes y el ECG "
               "analizado en formatos estándar (PDF o JSON) para anexarlos a otros sistemas "
               "hospitalarios?",
               "**Sí 65.4 %** (17) · No 23.1 % (6) · Tal vez 11.5 % (3)", "26"],
              ["14. ¿Cuánto tiempo estaría dispuesto a invertir en capacitación para usar el "
               "software al 100 %?",
               "**Menos de 30 minutos 69.2 %** (18) · Entre 1 y 2 horas 30.8 % (8)", "26"],
              ["15. ¿Necesita que el sistema permita compartir el expediente de un paciente "
               "con otro colega cardiólogo para una interconsulta?",
               "**Sí 92.3 %** (24) · No 7.7 % (2)", "26"],
          ],
          widths=[6.6, 7.6, 1.7], size=9)
    caption(doc, "Tabla 22. Requerimientos operativos y de presentación (encuesta A).")

    h3(doc, "20.3.4 Reactivo abierto: garantías exigidas al modelo de inteligencia artificial")
    para(doc,
         "El reactivo 16 preguntó qué características o garantías de seguridad necesitaría el "
         "modelo para que el especialista confiara plenamente en su interpretación de un "
         "electrocardiograma. De las 26 personas participantes, **18 emitieron una respuesta "
         "sustantiva** (5 registraron un carácter de relleno y 3 la omitieron). Las respuestas "
         "se agruparon por tema y se contrastaron contra lo que el sistema ya implementa:")
    table(doc,
          ["Tema exigido", "Expresado por las personas participantes",
           "Estado en CardioDetect"],
          [
              ["**Autoridad final del médico**",
               "Que la IA nunca emita el diagnóstico final por sí sola; que la modificación y "
               "aceptación de la lectura pase por la mano del especialista; que quede "
               "clarísimo en pantalla que es una herramienta de apoyo, no un reemplazo.",
               "**Implementado.** Es el paradigma HITL: ninguna predicción entra al expediente "
               "sin autorización explícita (RF-W04)."],
              ["**Explicabilidad y localización de la anomalía**",
               "Señalar puntualmente las ondas o patrones; marcar con recuadros en qué "
               "derivación se vio la anomalía; transparencia en la decisión; mostrar niveles "
               "de confianza y los factores que alteraron el trazo.",
               "**Implementado.** Localizador de anomalías con recuadro por derivación y "
               "confianza por clase (RF-B02, RF-W03); importancia de características "
               "disponible en el análisis del modelo."],
              ["**Rechazo de imágenes de mala calidad**",
               "Que si la fotografía sale borrosa el sistema rechace la imagen en lugar de "
               "inventar un resultado.",
               "**Implementado.** Compuerta de validez de señal: devuelve un error explícito "
               "en vez de una predicción sin fundamento (RF-B03)."],
              ["**Sensibilidad ante el infarto**",
               "Que sea extremadamente sensible para detectar infartos; se prefiere una falsa "
               "alarma a que se escape un caso crítico.",
               "**Priorizado, sin alcanzarse.** Es la decisión ADR-005, pero con "
               "electrocardiogramas distintos la sensibilidad medida para Infarto de "
               "Miocardio es de 0.60 (sección 17.3)."],
              ["**Confidencialidad y cifrado**",
               "Seguridad y privacidad en el uso de los datos; que la información de los "
               "pacientes esté totalmente cifrada y nadie más pueda verla.",
               "**Parcial.** Cifrado en tránsito, control de acceso por roles e imágenes "
               "servidas por enlace firmado. El cifrado de campos clínicos sensibles en reposo "
               "está diseñado, no implementado."],
              ["**Bitácora inalterable**",
               "Que el sistema guarde un registro inalterable de qué se revisó y a qué hora se "
               "autorizó.",
               "**Implementado.** Bitácora de auditoría persistente que registra validaciones, "
               "recetas y firmas, incluidos los intentos fallidos (RF-W06)."],
              ["**Segundo factor para firmar**",
               "Que se solicite una segunda contraseña o código dinámico antes de firmar una "
               "receta basada en el estudio.",
               "**Parcial.** La firma electrónica simple con segunda contraseña está "
               "implementada. El código dinámico (TOTP) se pide al iniciar sesión en el panel "
               "web, pero no al firmar cada receta."],
              ["**Cumplimiento normativo**",
               "Que la plataforma cumpla con la NOM-024 de expedientes clínicos electrónicos.",
               "**En curso.** Es un requisito estructural del proyecto: firma electrónica "
               "simple, catálogos oficiales y llenado estructurado (RF-W05). La norma vigente, "
               "NOM-024-SSA3-2012, pide firma electrónica avanzada, que el prototipo no "
               "implementa (sección 11.1)."],
              ["**Umbral de exactitud**",
               "Que el modelo tenga al menos un 95 % de certeza.",
               "**No cumplido.** Con electrocardiogramas distintos la exactitud es de 0.903 "
               "(sección 17.3); el 0.978 que se reportaba antes incluía copias de las imágenes "
               "de prueba en el entrenamiento. Aún no se mide con fotografías reales."],
              ["**Actualización clínica del criterio**",
               "Que el diagnóstico se emita conforme a los manuales clínicos más recientes.",
               "**Fuera de alcance.** El clasificador aprende del conjunto de datos y se "
               "limita a cuatro clases; no codifica guías clínicas."],
          ],
          widths=[3.3, 6.6, 6.0], size=8.5)
    caption(doc, "Tabla 23. Garantías exigidas al modelo por el personal médico, contrastadas "
                 "contra el estado del sistema.")


# --------------------------------------------------------------------------
def _general(doc):
    h2(doc, "20.4 Encuesta B — Población general (n = 30)")
    para(doc,
         "El segundo instrumento se dirigió a la población general en su papel de paciente o "
         "usuario final, para verificar los supuestos de acceso tecnológico y de manejo de las "
         "indicaciones médicas.")
    table(doc,
          ["Reactivo", "Respuestas", "Base"],
          [
              ["1. ¿Cuenta actualmente con un teléfono inteligente con acceso a internet "
               "permanente?",
               "**Sí 66.7 %** (20) · Tal vez 20.0 % (6) · No 13.3 % (4)", "30"],
              ["2. ¿Le resulta complicado recordar los horarios exactos de todos sus "
               "medicamentos?",
               "Sí 43.3 % (13) · No 36.7 % (11) · Tal vez 20.0 % (6)", "30"],
              ["3. ¿Le gustaría recibir una notificación en su celular cada vez que le toque "
               "tomar una pastilla?",
               "Sí 43.3 % (13) · No 30.0 % (9) · Tal vez 26.7 % (8)", "30"],
              ["4. ¿Suele perder o maltratar las recetas médicas y dietas que le entregan en "
               "papel?",
               "*Opción 1* 70.0 % (21) · Sí 16.7 % (5) · No 13.3 % (4) — **reactivo no "
               "interpretable**", "30"],
          ],
          widths=[6.6, 7.6, 1.7], size=9)
    caption(doc, "Tabla 24. Resultados de la encuesta a la población general.")

    h3(doc, "20.4.1 Incidencia detectada en el reactivo 4")
    note(doc,
         "El reactivo 4 se publicó con una de sus opciones sin etiquetar, por lo que 21 de las "
         "30 respuestas quedaron registradas literalmente como «Opción 1». No es posible saber "
         "qué quiso responder esa mayoría, de modo que el reactivo **no se interpreta ni se "
         "utiliza como evidencia**. El supuesto que pretendía verificar —el extravío de "
         "recetas en papel— queda sin sustento empírico y debe volver a preguntarse con las "
         "opciones correctamente etiquetadas.")


# --------------------------------------------------------------------------
def _analisis(doc):
    h2(doc, "20.5 Análisis e interpretación de los resultados")

    h3(doc, "20.5.1 La problemática se confirma, pero de forma desigual")
    para(doc,
         "Los datos respaldan con claridad dos de los tres ejes de la problemática planteada en "
         "la sección 5. La **brecha tecnológica** queda confirmada: el 61.5 % del personal "
         "médico encuestado no utiliza ningún software para gestionar expedientes "
         "cardiológicos, lo que sitúa al proyecto en un terreno todavía sin digitalizar. La "
         "**fragmentación del seguimiento** también se confirma con contundencia: el 69.2 % "
         "recibe siempre o frecuentemente pacientes que han olvidado su historial clínico o sus "
         "estudios previos, y el 57.7 % atribuye a la falta de adherencia al tratamiento un "
         "papel principal en las recaídas.")
    para(doc,
         "El **cuello de botella por la lectura manual del ECG**, en cambio, se confirma solo "
         "parcialmente: la mitad de las personas encuestadas (50.0 %) considera que le resta "
         "tiempo de atención directa, mientras que un 30.8 % lo niega. La lectura honesta es "
         "que el problema es real para la mitad de la muestra, no universal. Esto no invalida "
         "la propuesta, pero sí obliga a matizar el discurso: el valor del sistema no puede "
         "sostenerse únicamente en el ahorro de tiempo de interpretación.")

    h3(doc, "20.5.2 La aceptación de la IA es mayoritaria pero no unánime")
    para(doc,
         "El 57.7 % confiaría en un prediagnóstico automatizado y un 23.1 % lo haría "
         "condicionalmente, pero **un 19.2 % lo rechaza de entrada**. De forma coherente, el "
         "28 % no está dispuesto a validar manualmente la sugerencia del modelo. Estos dos "
         "datos confirman el riesgo R-09 (resistencia del médico a usar la herramienta) como un "
         "riesgo vigente y no meramente teórico, y refuerzan la decisión de diseñar el sistema "
         "de modo que el especialista conserve siempre la autoridad: el reactivo abierto "
         "muestra que la desconfianza no es hacia la utilidad de la herramienta, sino hacia la "
         "posibilidad de que sustituya el criterio clínico.")
    para(doc,
         "El resultado más favorable del bloque es el del **resaltado de anomalías**: al 69.2 % "
         "le resultaría útil que el sistema marque automáticamente las zonas del ECG donde "
         "detecta una alteración. La explicabilidad, más que la exactitud, es el factor que "
         "abre la puerta a la aceptación.")

    h3(doc, "20.5.3 Dos hallazgos que corrigen el diseño previsto")
    para(doc,
         "Dos resultados contradicen supuestos que el equipo había dado por buenos:")
    bullets(doc, [
        "**Presentación del riesgo.** El 65.4 % prefiere una **probabilidad porcentual** frente "
        "al 34.6 % que prefiere una clasificación categórica. El sistema ya calcula la "
        "confianza por clase, de modo que el ajuste es de presentación en la interfaz, no de "
        "modelo: la cifra debe mostrarse de forma explícita y no traducirse únicamente a una "
        "etiqueta de riesgo.",
        "**Tablas frente a gráficas.** El 70.8 % prefiere visualizar los datos del paciente en "
        "**tablas numéricas** antes que en gráficos de tendencia. Conviene no confundir este "
        "resultado con el anterior: el especialista quiere la anomalía señalada sobre el "
        "trazado del ECG (69.2 %), pero prefiere los datos del expediente en formato tabular. "
        "El diseño del panel debe priorizar la tabla y tratar la gráfica de tendencia como "
        "complemento.",
    ])

    h3(doc, "20.5.4 Requerimientos no contemplados en el alcance")
    para(doc,
         "Tres resultados apuntan a funcionalidades que el Project Charter no contempla o "
         "excluye explícitamente:")
    bullets(doc, [
        "**Interconsulta entre especialistas (92.3 %).** Es el reactivo con mayor consenso de "
        "toda la encuesta: 24 de 26 personas necesitan poder compartir el expediente de un "
        "paciente con otro colega cardiólogo. El modelo de acceso vigente (RNF-03) vincula cada "
        "expediente a un único médico, por lo que la funcionalidad no existe.",
        "**Exportación en formatos estándar (65.4 %).** Dos tercios consideran requisito poder "
        "exportar el informe y el ECG analizado en PDF o JSON para anexarlos a otros sistemas "
        "hospitalarios. La sección 11.2 excluye explícitamente la interoperabilidad externa del "
        "alcance actual.",
        "**Notificaciones de medicación (43.3 % de la población general).** Un 43.3 % desearía "
        "recibir un aviso en el teléfono a la hora de tomar el medicamento, y un 26.7 % "
        "adicional lo consideraría. La sección 11.3 excluye expresamente el seguimiento activo "
        "de la medicación: la aplicación es solo un visor.",
    ])
    para(doc,
         "Ninguna de estas funcionalidades se incorpora por decisión unilateral: se registran "
         "como solicitudes formales de cambio conforme al proceso de la sección 19.3 y se "
         "presentan en la tabla 26.")

    h3(doc, "20.5.5 Restricción de usabilidad")
    para(doc,
         "El 69.2 % no dedicaría más de 30 minutos a capacitarse para usar el sistema al 100 %. "
         "Esto constituye una restricción de diseño dura: la plataforma debe ser autoexplicativa "
         "y el flujo de validación debe poder aprenderse en una sola sesión corta. Se suma a "
         "ello que el 53.8 % considera indispensable el acceso desde fuera del consultorio, lo "
         "que confirma la decisión arquitectónica de una aplicación web accesible desde "
         "cualquier navegador en lugar de software instalado en el equipo del consultorio.")

    h3(doc, "20.5.6 Acceso tecnológico del paciente")
    para(doc,
         "El supuesto de acceso a internet de la sección 18.1 se cumple solo de forma parcial: "
         "el 66.7 % de la población general declara contar con un teléfono inteligente con "
         "acceso permanente a internet, pero un 13.3 % afirma no tenerlo y un 20 % responde "
         "«tal vez», lo que sugiere una conexión intermitente. En consecuencia, la vía móvil no "
         "puede ser el único camino de entrada al sistema: debe conservarse la posibilidad de "
         "que el estudio sea cargado por el personal de la clínica en nombre del paciente.")


# --------------------------------------------------------------------------
def _limitaciones(doc):
    h2(doc, "20.6 Limitaciones de los instrumentos")
    para(doc,
         "Los resultados anteriores deben leerse considerando las siguientes limitaciones, que "
         "se declaran de forma explícita para no atribuirles una fuerza probatoria que no "
         "tienen:")
    bullets(doc, [
        "**Muestreo no probabilístico y de tamaño reducido.** Con 26 y 30 respuestas obtenidas "
        "por conveniencia, los resultados describen a las personas encuestadas pero **no son "
        "generalizables** a la población médica ni a la población general del país.",
        "**Ausencia de caracterización de la muestra médica.** El instrumento no preguntó "
        "especialidad, años de experiencia, tipo de institución ni volumen de estudios "
        "interpretados, por lo que no es posible saber qué proporción de las personas "
        "encuestadas son efectivamente cardiólogas ni segmentar los resultados por perfil.",
        "**Opción «Tal vez» en reactivos factuales.** Preguntas que admiten una respuesta "
        "objetiva —como disponer o no de un teléfono inteligente— ofrecieron la opción «Tal "
        "vez», lo que introduce ambigüedad: un 20 % de respuestas queda sin interpretación "
        "clara.",
        "**Un reactivo inutilizable.** El reactivo 4 de la encuesta B quedó anulado por una "
        "opción sin etiquetar (sección 20.4.1).",
        "**Levantamiento en dos momentos.** La encuesta A recogió 7 respuestas en enero y 19 en "
        "septiembre de 2026. No se detectaron diferencias de criterio entre ambos momentos, "
        "pero la muestra no es estrictamente simultánea.",
        "**Sin medición de consistencia interna.** El instrumento no emplea escalas "
        "multi-reactivo, por lo que no procede calcular coeficientes de fiabilidad; el análisis "
        "se limita a frecuencias.",
    ])
    note(doc,
         "Recomendación para la memoria recepcional: ampliar la encuesta A incorporando "
         "reactivos de perfil profesional y sustituyendo «Tal vez» por una escala de Likert de "
         "cinco puntos en los reactivos de opinión permitiría segmentar los resultados y "
         "reportar medidas de tendencia central, además de frecuencias.")


# --------------------------------------------------------------------------
def _hallazgos(doc):
    h2(doc, "20.7 Hallazgos y su impacto en el proyecto")
    table(doc,
          ["Hallazgo", "Consecuencia para el proyecto", "Sección afectada"],
          [
              ["61.5 % del personal médico no usa software de expedientes.",
               "Confirma la oportunidad y obliga a minimizar la fricción de adopción: el "
               "sistema no compite con otro software, pero tampoco puede apoyarse en hábitos "
               "digitales previos.", "Secciones 5.3, 7"],
              ["Solo el 50 % percibe que la lectura manual del ECG le resta tiempo.",
               "Se matiza el argumento del ahorro de tiempo como propuesta de valor "
               "principal; el énfasis se traslada a la priorización de casos críticos y a la "
               "trazabilidad.", "Secciones 5.1, 7"],
              ["69.2 % recibe pacientes sin su historial clínico.",
               "Refuerza la centralización del expediente y la consulta del historial desde la "
               "aplicación del paciente.", "Secciones 5.2, 8.4"],
              ["19.2 % no confiaría en la IA y 28 % no validaría su sugerencia.",
               "El riesgo R-09 se mantiene vigente. Se refuerza la comunicación del esquema "
               "HITL en la propia interfaz.", "Sección 18.3 (R-09)"],
              ["69.2 % considera útil el resaltado automático de anomalías.",
               "Valida RF-B02 y RF-W03 como funcionalidad de alto valor percibido.",
               "Secciones 13.1.2, 13.1.3"],
              ["65.4 % prefiere la predicción como probabilidad porcentual.",
               "**Ajuste de interfaz:** mostrar la confianza numérica por clase de forma "
               "explícita, no solo una etiqueta categórica de riesgo.", "Sección 13.1.2 (RF-W03)"],
              ["70.8 % prefiere tablas numéricas sobre gráficas de tendencia.",
               "**Ajuste de interfaz:** la tabla es la vista primaria del expediente; la "
               "gráfica pasa a complemento.", "Sección 13.1.2 (RF-W02)"],
              ["92.3 % necesita compartir el expediente para interconsulta.",
               "**Solicitud de cambio:** el modelo de acceso vincula el expediente a un solo "
               "médico. Requiere un mecanismo de acceso compartido auditado.", "Secciones 11, 13.2 "
               "(RNF-03)"],
              ["65.4 % requiere exportar informes en PDF o JSON.",
               "**Solicitud de cambio:** la interoperabilidad externa está hoy fuera de "
               "alcance.", "Sección 11.2"],
              ["43.3 % de la población general desea notificaciones de medicación.",
               "**Solicitud de cambio:** el seguimiento activo de la medicación está hoy fuera "
               "de alcance.", "Sección 11.3"],
              ["69.2 % no dedicaría más de 30 minutos a capacitarse.",
               "Restricción de usabilidad: el flujo de validación debe aprenderse en una sola "
               "sesión corta.", "Secciones 13.2, 14.1"],
              ["13.3 % de la población general no dispone de teléfono inteligente.",
               "El supuesto de acceso se cumple parcialmente: debe conservarse una vía de "
               "carga del estudio asistida por la clínica.", "Sección 18.1"],
              ["El reactivo 4 de la encuesta B quedó anulado.",
               "El extravío de recetas en papel queda sin sustento empírico; debe volver a "
               "preguntarse.", "Secciones 5.2, 20.4.1"],
          ],
          widths=[5.0, 8.0, 2.9], size=8.5)
    caption(doc, "Tabla 25. Trazabilidad de los hallazgos de las encuestas hacia el proyecto.")

    h2(doc, "20.8 Solicitudes de cambio derivadas de las encuestas")
    para(doc,
         "Conforme al proceso de control de cambios de la sección 19.3, las funcionalidades "
         "demandadas que exceden el alcance vigente se registran como solicitudes formales. "
         "SC-01, SC-03 y parte de SC-05 se implementaron en septiembre a pedido del Product "
         "Owner, antes de esa aprobación; quedan pendientes de que los asesores las ratifiquen "
         "(sección 17.4).")
    table(doc,
          ["ID", "Solicitud", "Tipo", "Aprobación requerida", "Estado"],
          [
              ["SC-01", "Acceso compartido al expediente para interconsulta entre "
                        "especialistas, con registro en la bitácora de auditoría.",
               "Mayor", "Asesores académicos",
               "**Implementada** el 17 de septiembre, con transferencia y bitácora; falta su "
               "aprobación"],
              ["SC-02", "Exportación del informe y del ECG analizado en PDF y JSON.",
               "Medio", "Acuerdo del equipo", "**Propuesta**"],
              ["SC-03", "Presentación de la confianza del modelo como probabilidad porcentual "
                        "explícita en la pantalla del estudio.",
               "Menor", "Responsable del componente",
               "**Implementada:** el estudio muestra la confianza de cada clase en porcentaje"],
              ["SC-04", "Vista tabular como presentación primaria de los datos del expediente.",
               "Menor", "Responsable del componente", "**Propuesta**"],
              ["SC-05", "Notificaciones de recordatorio de medicación en la aplicación del "
                        "paciente.",
               "Mayor", "Asesores académicos",
               "**Parcial:** alarma en el reloj de Android desde la receta y avisos locales; "
               "sin recordatorio programado de cada toma (sección 11.3)"],
              ["SC-06", "Reaplicación del reactivo 4 de la encuesta B con las opciones "
                        "correctamente etiquetadas.",
               "Menor", "Project Manager", "**Propuesta**"],
          ],
          widths=[1.4, 6.4, 1.7, 3.4, 3.0], size=8.5)
    caption(doc, "Tabla 26. Solicitudes de cambio derivadas de los resultados de las encuestas.")
