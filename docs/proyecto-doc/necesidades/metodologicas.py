# -*- coding: utf-8 -*-
"""Necesidades metodologicas del proyecto (seccion 3)."""
from doclib import caption, h1, h2, note, para, table

W = [1.6, 4.6, 5.4, 2.3, 2.0]
HDR = ["ID", "Necesidad", "Por qué se necesita", "Origen", "Prioridad"]


def build(doc):
    h1(doc, "3. Necesidades metodológicas")
    _intro(doc)
    _diseno(doc)
    _problema(doc)
    _muestra(doc)
    _instrumentos(doc)
    _procedimiento(doc)
    _etica(doc)
    _validacion(doc)
    _reproducibilidad(doc)
    _documentacion(doc)


# --------------------------------------------------------------------------
def _intro(doc):
    para(doc,
         "Esta es la sección central del documento. El proyecto tiene un desarrollo técnico "
         "avanzado y un aparato metodológico incompleto, y esa asimetría es la que hay que "
         "corregir. Conviene decirlo con precisión: el sistema funciona, está probado y sus "
         "métricas son reproducibles, pero **el trabajo no está aún planteado como una "
         "investigación**, sino como un desarrollo con evidencia de campo adjunta.")
    para(doc,
         "Lo que sí existe merece reconocerse. El capítulo 3 de la memoria declara el tipo, el "
         "enfoque y el alcance de la investigación, describe la metodología de desarrollo y la "
         "del módulo de inteligencia artificial mediante un proceso de ciencia de datos "
         "reconocido, fija las métricas de evaluación del modelo y dedica un apartado a las "
         "consideraciones éticas. El trabajo de campo ya se ejecutó: dos encuestas con 26 y 30 "
         "respuestas y una entrevista estructurada de 36 reactivos.")
    para(doc,
         "Lo que falta es el andamiaje que convierte esos materiales en un diseño de "
         "investigación defendible. Una revisión del repositorio y de la memoria confirma que **no "
         "están formuladas la pregunta de investigación, las hipótesis o supuestos, la "
         "operacionalización de las variables ni la matriz de congruencia**, y que **los "
         "instrumentos se aplicaron sin validación previa ni prueba piloto**. Las necesidades que "
         "siguen cubren esos huecos.")
    note(doc,
         "El costo de esas ausencias ya se materializó una vez. El reactivo 4 de la encuesta a "
         "población general se publicó con una opción sin etiquetar y 21 de 30 respuestas "
         "quedaron inservibles. Una prueba piloto de cinco personas lo habría detectado antes de "
         "aplicar el instrumento.")


# --------------------------------------------------------------------------
def _diseno(doc):
    h2(doc, "3.1 Diseño de la investigación")
    para(doc,
         "El diseño está esbozado pero no cerrado. Falta sobre todo declarar de forma explícita "
         "que el trabajo combina tres fuentes de evidencia y por qué esa combinación es "
         "deliberada.")
    table(doc, HDR, [
        ["**N-M01**", "Declaración cerrada del tipo, enfoque y alcance de la investigación",
         "El capítulo 3 de la memoria ya la esboza como investigación aplicada, de tipo "
         "proyectual, con enfoque mixto y alcance descriptivo. Falta consolidarla y sostenerla "
         "con autores citados.", "§3.1 de la memoria", "Importante"],
        ["**N-M02**", "Declaración del diseño de triangulación",
         "El proyecto reúne tres fuentes: encuestas, entrevista estructurada y métricas técnicas "
         "del modelo. Hoy conviven sin que se declare que la convergencia entre ellas es parte "
         "del método. Declararlo convierte una coincidencia en un argumento.",
         "§20 y §21 del Charter", "Importante"],
        ["**N-M03**", "Justificación del diseño no experimental y transversal",
         "No hay grupo de control ni manipulación de variables, y los datos se recogieron en un "
         "solo momento. Conviene decirlo y justificarlo antes de que lo pregunte el jurado.",
         "Revisión del método", "Importante"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 3. Necesidades de diseño de la investigación.")


# --------------------------------------------------------------------------
def _problema(doc):
    h2(doc, "3.2 Problema, objetivos y variables")
    para(doc,
         "Es el hueco más serio de toda la categoría. El proyecto tiene objetivos —el Charter "
         "dedica su sección 12 a ellos— pero están redactados como objetivos de desarrollo: "
         "«diseñar y entrenar el pipeline», «construir el backend». Un asesor metodológico "
         "esperará además una pregunta de investigación, los supuestos que se ponen a prueba y "
         "las variables con las que se responde.")
    table(doc, HDR, [
        ["**N-M04**", "Pregunta o preguntas de investigación explícitas",
         "No existe ninguna formulada en el repositorio ni en la memoria. Sin pregunta, los "
         "resultados no responden a nada y el trabajo se lee como un informe de desarrollo.",
         "Revisión del método", "**Bloqueante**"],
        ["**N-M05**", "Hipótesis o supuestos de trabajo formulados",
         "El proyecto sostiene supuestos fuertes —que el prediagnóstico ahorra tiempo, que la "
         "validación humana es aceptada, que la fotografía basta como entrada— y ninguno está "
         "enunciado como proposición contrastable.", "Revisión del método", "**Bloqueante**"],
        ["**N-M06**", "Operacionalización de las variables",
         "Falta la tabla que para cada variable dé su definición conceptual, su definición "
         "operacional, sus indicadores y el instrumento que la mide. Es lo que permite afirmar "
         "que los datos recogidos miden lo que se dice que miden.", "Revisión del método",
         "**Bloqueante**"],
        ["**N-M07**", "Matriz de congruencia",
         "Es el instrumento que enlaza problema, objetivos, preguntas, variables e instrumentos "
         "en una sola vista. Suele ser requisito de revisión metodológica y hoy no existe.",
         "Revisión del método", "**Bloqueante**"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 4. Necesidades de planteamiento, objetivos y variables.")
    note(doc,
         "Estas cuatro necesidades se resuelven juntas o no se resuelven: la matriz de "
         "congruencia no puede construirse sin pregunta, y las variables no pueden operarse sin "
         "supuestos que las justifiquen. Conviene abordarlas como un solo bloque de trabajo con "
         "el asesor metodológico.")


# --------------------------------------------------------------------------
def _muestra(doc):
    h2(doc, "3.3 Población, muestra y muestreo")
    para(doc,
         "El trabajo de campo se ejecutó con muestreo por conveniencia y sin documentar los "
         "criterios que lo delimitan. La sección 20.6 del Project Charter ya declara estas "
         "limitaciones, lo cual es correcto, pero declarar una limitación no sustituye a "
         "justificar la decisión.")
    table(doc, HDR, [
        ["**N-M08**", "Definición de la población y criterios de inclusión y exclusión",
         "No está escrito quién podía responder cada encuesta ni quién quedaba fuera. Sin ese "
         "criterio no se puede saber a qué población describen los resultados.",
         "§20.6 del Charter", "Importante"],
        ["**N-M09**", "Justificación del tipo de muestreo y del tamaño de muestra",
         "El muestreo por conveniencia es admisible en un trabajo de este alcance, pero debe "
         "argumentarse y acompañarse de la advertencia de que los resultados no son "
         "generalizables.", "§20.6 del Charter", "Importante"],
        ["**N-M10**", "Caracterización del perfil de la muestra médica",
         "La encuesta A no preguntó especialidad, años de experiencia, tipo de institución ni "
         "volumen de estudios. Sin esos datos no puede segmentarse ni ponderarse ninguna "
         "respuesta.", "§20.6 del Charter", "Importante"],
        ["**N-M11**", "Delimitación espacial y temporal del estudio",
         "No consta en qué ámbito geográfico ni institucional se recogieron los datos, ni en qué "
         "periodo, más allá de las fechas de los formularios.", "Revisión del método",
         "Importante"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 5. Necesidades de población, muestra y muestreo.")


# --------------------------------------------------------------------------
def _instrumentos(doc):
    h2(doc, "3.4 Validez y confiabilidad de los instrumentos")
    para(doc,
         "Los tres instrumentos —dos encuestas y una entrevista estructurada— se diseñaron y se "
         "aplicaron sin ningún procedimiento de validación. Es la carencia metodológica con "
         "consecuencias más visibles, porque ya produjo un reactivo inservible y porque deja sin "
         "respaldo la afirmación de que los cuestionarios miden lo que dicen medir.")
    table(doc, HDR, [
        ["**N-M12**", "Validación de contenido por juicio de expertos",
         "Someter los instrumentos a la revisión de dos o tres jueces —clínico, metodológico y de "
         "la disciplina— antes de aplicarlos es el procedimiento estándar para sostener su "
         "validez.", "Revisión del método", "Importante"],
        ["**N-M13**", "Prueba piloto antes de la aplicación",
         "Habría detectado el reactivo mal publicado y las preguntas ambiguas. Es barata: entre "
         "cinco y diez personas del perfil objetivo.", "SC-06", "Importante"],
        ["**N-M14**", "Rediseño de los reactivos de opinión como escalas de varios ítems",
         "Los cuestionarios usan un solo reactivo por idea, lo que impide calcular cualquier "
         "coeficiente de confiabilidad. Agrupar tres o cuatro reactivos por dimensión permitiría "
         "medirla.", "Revisión del método", "Posterior"],
        ["**N-M15**", "Reporte de confiabilidad donde el instrumento lo permita",
         "Depende de N-M14: sin escalas de varios ítems no procede reportar un alfa de Cronbach, "
         "y conviene explicar esa imposibilidad en lugar de omitirla.", "Revisión del método",
         "Posterior"],
        ["**N-M16**", "Sustitución de la opción «Tal vez» en reactivos factuales",
         "Preguntas con respuesta objetiva, como disponer o no de un teléfono inteligente, "
         "ofrecieron esa opción y un 20 % de respuestas quedó sin interpretación clara.",
         "§20.6 del Charter", "Importante"],
        ["**N-M17**", "Corrección y reaplicación del reactivo 4 de la encuesta B",
         "Se publicó con una opción sin etiquetar; 21 de 30 respuestas son inservibles y el "
         "supuesto sobre el extravío de recetas quedó sin sustento.", "SC-06", "Importante"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 6. Necesidades de validez y confiabilidad de los instrumentos.")


# --------------------------------------------------------------------------
def _procedimiento(doc):
    h2(doc, "3.5 Procedimiento y análisis de datos")
    para(doc,
         "El análisis realizado es de frecuencias absolutas y relativas por reactivo, y para el "
         "tamaño de muestra disponible es la decisión correcta. Lo que falta es dejarla "
         "declarada y justificada, en lugar de que parezca la única que se supo hacer.")
    table(doc, HDR, [
        ["**N-M18**", "Protocolo de recolección documentado",
         "Debe constar cómo se distribuyeron los formularios, a quién, en qué momento y con qué "
         "instrucciones. Hoy sólo se conservan las fechas de respuesta.", "Revisión del método",
         "Importante"],
        ["**N-M19**", "Plan de análisis declarado y justificado",
         "Explicar por qué se emplean sólo frecuencias y por qué no procede estadística "
         "inferencial con muestras no probabilísticas de este tamaño.", "§20.2 del Charter",
         "Importante"],
        ["**N-M20**", "Procedimiento de contraste entre fuentes",
         "Las encuestas y la entrevista ya se contradicen en un punto —formato de presentación "
         "del resultado— y coinciden en otros. Hace falta un criterio escrito para resolver esas "
         "divergencias.", "§21.8 del Charter", "Importante"],
        ["**N-M21**", "Tratamiento documentado de las respuestas perdidas o inválidas",
         "Hay reactivos sin responder y uno anulado. La regla aplicada —calcular porcentajes "
         "sobre respuestas efectivas— debe quedar escrita.", "§20.2 del Charter", "Importante"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 7. Necesidades de procedimiento y análisis de datos.")


# --------------------------------------------------------------------------
def _etica(doc):
    h2(doc, "3.6 Ética de la investigación")
    para(doc,
         "El proyecto se ha conducido con criterios éticos razonables: participación voluntaria, "
         "anonimato, ausencia de datos de pacientes reales y advertencia expresa sobre la "
         "naturaleza del prototipo. Lo que falta es el soporte documental de esas prácticas.")
    table(doc, HDR, [
        ["**N-M22**", "Formato de consentimiento informado por escrito",
         "El consentimiento se obtuvo, pero no existe un formato firmado ni un texto normalizado "
         "que se conserve como anexo.", "§20.2 y §21.10 del Charter", "**Bloqueante**"],
        ["**N-M23**", "Aval del comité de ética o del asesor metodológico",
         "Un trabajo que recoge datos de personas suele requerir constancia de revisión ética, "
         "aunque los datos sean anónimos.", "Revisión del método", "Importante"],
        ["**N-M24**", "Política de resguardo y destrucción de los datos recabados",
         "Las respuestas están en archivos exportados sin política declarada de conservación ni "
         "de acceso.", "Revisión del método", "Importante"],
        ["**N-M25**", "Advertencia escrita a los participantes de la ventana de pruebas",
         "Debe constar que es un prototipo académico, que los expedientes son ficticios y que su "
         "salida no sirve para decidir sobre la salud de nadie.", "Decisión 1", "**Bloqueante**"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 8. Necesidades éticas de la investigación.")


# --------------------------------------------------------------------------
def _validacion(doc):
    h2(doc, "3.7 Validación del producto de software")
    para(doc,
         "La ventana de evaluación con tres a cinco evaluadores está decidida, pero no diseñada "
         "como estudio. Sin un instrumento reconocido y sin criterios de éxito fijados de "
         "antemano, producirá impresiones en lugar de resultados.")
    table(doc, HDR, [
        ["**N-M26**", "Instrumento estandarizado de usabilidad o aceptación tecnológica",
         "Aplicar una escala reconocida —de usabilidad del sistema, o un modelo de aceptación "
         "tecnológica— permite comparar los resultados con la literatura en lugar de reportar "
         "opiniones sueltas. Las encuestas ya rondan esas dimensiones sin nombrarlas.",
         "Revisión del método", "Importante"],
        ["**N-M27**", "Protocolo de pruebas con casos y plantilla de registro",
         "Sin casos definidos, resultado esperado y formato de captura, la evaluación no dejará "
         "evidencia presentable ante el jurado.", "P1-12", "**Bloqueante**"],
        ["**N-M28**", "Criterios de éxito fijados antes de la prueba",
         "Definir de antemano qué resultado se considerará satisfactorio evita que el criterio se "
         "acomode a lo que salga.", "Revisión del método", "**Bloqueante**"],
        ["**N-M29**", "Perfil, número y procedimiento de reclutamiento de los evaluadores",
         "La decisión fija entre tres y cinco personas y una ventana de una a dos semanas. Falta "
         "el criterio de selección y el registro de cómo se les convocó.", "Decisión 5",
         "**Bloqueante**"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 9. Necesidades de validación del producto.")


# --------------------------------------------------------------------------
def _reproducibilidad(doc):
    h2(doc, "3.8 Reproducibilidad y rigor del componente cuantitativo")
    para(doc,
         "Aquí el proyecto está mejor de lo que suele estarlo un trabajo de este nivel, y "
         "conviene explotarlo. La evaluación del modelo emplea validación cruzada repetida sobre "
         "veinticinco particiones, reporta intervalos de confianza por clase y ejecuta "
         "experimentos de control que descartan que el desempeño provenga de artefactos del "
         "conjunto de datos. Eso es método, no sólo ingeniería, y hoy está contado como si fuera "
         "una nota técnica.")
    table(doc, HDR, [
        ["**N-M30**", "Protocolo de evaluación del modelo documentado como método",
         "Particiones, semillas, número de repeticiones y criterio de selección del modelo deben "
         "quedar escritos de forma que un tercero reproduzca las cifras.",
         "§8.14 del Documento Técnico", "Importante"],
        ["**N-M31**", "Los experimentos de control presentados como diseño, no como anécdota",
         "El contraste entre el modelo de sólo calibración (0.333), el de sólo morfología (0.906) "
         "y el completo (0.903), repetido sin copias el 27 de septiembre, es un control "
         "metodológico bien planteado. Merece exponerse como tal.", "§8.15 del Documento Técnico", "Importante"],
        ["**N-M32**", "Declaración de amenazas a la validez",
         "La brecha de dominio entre el conjunto de datos y una fotografía real es una amenaza a "
         "la validez externa y está identificada. Falta enunciarla con ese nombre, junto a las de "
         "validez interna y de constructo.", "§8.20 del Documento Técnico", "Importante"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 10. Necesidades de reproducibilidad y rigor cuantitativo.")


# --------------------------------------------------------------------------
def _documentacion(doc):
    h2(doc, "3.9 Documentación metodológica")
    table(doc, HDR, [
        ["**N-M33**", "Capítulo de metodología de la memoria terminado",
         "El capítulo 3 cubre bien el método de desarrollo y el del módulo de inteligencia "
         "artificial, pero no el método de investigación: le faltan los apartados de las "
         "secciones 3.2 a 3.5 de este documento.", "§3 de la memoria", "**Bloqueante**"],
        ["**N-M34**", "Instrumentos completos como anexos",
         "Las dos encuestas y la entrevista deben aparecer íntegras en los anexos, con sus "
         "reactivos y opciones tal como se aplicaron.", "Revisión del método", "Importante"],
        ["**N-M35**", "Referencias metodológicas en formato APA verificadas",
         "El marco metodológico se apoya hoy en pocas fuentes citadas. Los autores de método —de "
         "investigación aplicada, de muestreo, de validación de instrumentos— deben estar "
         "referenciados.", "§10 de la memoria", "Importante"],
        ["**N-M36**", "Cronograma de la investigación por fases",
         "Existe un cronograma de desarrollo por sprints, pero no uno de la investigación: "
         "diseño, validación de instrumentos, recolección, análisis y redacción.",
         "§14.11 del Charter", "Importante"],
    ], widths=W, size=8.5)
    caption(doc, "Tabla 11. Necesidades de documentación metodológica.")
