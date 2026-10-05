# -*- coding: utf-8 -*-
"""Secciones 8 (casos de prueba) y 9 (matriz de pruebas)."""
from doclib import caption, h1, h2, note, para, table

W = [1.3, 1.8, 5.3, 4.1, 1.6, 1.8]
HDR = ["ID", "Requisito", "Escenario y datos", "Resultado esperado", "Nivel", "Estado"]

# Nivel: U unitaria, I integracion, B BDD, H humo, S sistema
CASOS = {
    "Acceso y seguridad": [
        ["CP-01", "RF-W01", "Login con contraseña incorrecta", "401", "I",
         "Aprobado"],
        ["CP-02", "RF-W01", "Login con correo «no-email»", "422", "I", "Aprobado"],
        ["CP-03", "RNF-02", "Médico con contraseña correcta y sin autenticador configurado",
         "No entrega sesión; pide configurar el autenticador y luego el código", "I", "Aprobado"],
        ["CP-04", "RNF-02", "Secreto «12345678901234567890» en los tiempos 59, 1111111109 y "
         "1234567890 s", "287082, 081804 y 005924", "U", "Aprobado"],
        ["CP-05", "RNF-02", "Código TOTP con desfase de 1 y de 2 pasos", "Acepta 1 paso; "
         "rechaza 2", "U", "Aprobado"],
        ["CP-06", "RNF-02", "Seis códigos incorrectos seguidos", "Bloqueo tras el quinto",
         "I", "Aprobado"],
        ["CP-07", "RF-M01", "Paciente verifica en un teléfono y después entra desde otro",
         "El primero entra directo; el segundo pide código", "I", "Aprobado"],
        ["CP-08", "RNF-03", "Paciente pide GET /api/patients", "403", "I",
         "Aprobado"],
        ["CP-09", "RNF-03", "Paciente pide las notas clínicas de su expediente",
         "Acceso denegado", "I", "Aprobado"],
        ["CP-10", "RNF-03", "Un segundo médico intenta 13 operaciones sobre un paciente ajeno",
         "403, 404 o 422, sin datos del paciente", "I", "Aprobado"],
        ["CP-11", "RNF-04", "Arranque en producción con el JWT_SECRET de desarrollo",
         "El proceso no arranca", "U", "Aprobado"],
    ],
    "Pacientes y expediente": [
        ["CP-12", "Alta", "Médico da de alta a un paciente con ficha completa", "Expediente "
         "asignado; código de activación mostrado una sola vez", "I", "Aprobado"],
        ["CP-13", "Alta", "Alta con un correo que ya tiene cuenta", "Rechazo", "I", "Aprobado"],
        ["CP-14", "Activación", "Generar un segundo código de activación y usar el primero",
         "El primero ya no sirve", "I", "Aprobado"],
        ["CP-15", "Activación", "Código falso contra Azure", "401", "H", "Aprobado"],
        ["CP-16", "RF-W02", "Editar fecha de nacimiento; después poner una fecha futura",
         "Calcula la edad; rechaza la fecha futura", "I", "Aprobado"],
        ["CP-17", "Expediente", "Subir un PDF y descargarlo; subir un archivo con extensión "
         "PDF y contenido distinto", "Descarga con enlace firmado; el falso se rechaza", "I",
         "Aprobado"],
    ],
    "Estudios e inteligencia artificial": [
        ["CP-18", "RF-M03", "Subir un JPG a POST /api/studies con IA simulada",
         "201, estado «prediagnosticado», clase MI", "I", "Aprobado"],
        ["CP-19", "RF-M03", "Subir sin imagen", "422", "I", "Aprobado"],
        ["CP-20", "RF-M03", "Subir un formato no soportado", "415", "I", "Aprobado"],
        ["CP-21", "RF-W03", "Pedir la imagen sin token y con el token de otro estudio",
         "Rechazo en ambos", "I", "Aprobado"],
        ["CP-22", "RF-M03", "La IA falla durante la subida", "Imagen conservada; estudio "
         "reintentable", "I", "Aprobado"],
        ["CP-23", "RF-B01", "POST /predict con un ECG del conjunto de datos", "200 con clase, "
         "confianzas, anomalías y calibración", "I", "Aprobado"],
        ["CP-24", "RF-B02", "Anomalías de la respuesta anterior", "Cada una trae derivación, "
         "z y recuadro", "I", "Aprobado"],
        ["CP-25", "RF-B03", "POST /predict con imagen en blanco y con ruido", "422 con razón",
         "I", "Aprobado"],
        ["CP-26", "RF-B01", "Pipeline dos veces sobre las 4 imágenes de samples/",
         "Resultados idénticos", "I", "Aprobado"],
        ["CP-27", "RF-B01", "Trazo sintético con un pico hacia arriba", "Voltaje positivo y "
         "proporcional", "U", "Aprobado"],
        ["CP-28", "RF-B01", "Validación cruzada 5 × 5 sobre 490 ECG distintos", "Sensibilidad "
         "MI ≥ 0.95 (obtenida: 0.60; con copias daba 1.000)", "S", "**Fallido**"],
        ["CP-29", "RNF-05", "Extracción sobre 150 imágenes", "p95 < 5 s (obtenido: 534 ms)",
         "S", "Aprobado"],
        ["CP-30", "RF-B01", "12 imágenes rotadas 12°", "Calibración detectada", "S",
         "**Fallido**"],
        ["CP-31", "RF-M03", "App sube la foto cuando el fetch de Expo falla", "Usa "
         "XMLHttpRequest; envía FormData y token", "U", "Aprobado"],
    ],
    "Validación HITL y recetas": [
        ["CP-32", "RF-W04", "Autorizar un estudio prediagnosticado", "Estado «validado»; clase "
         "final igual a la predicha", "I, B", "Aprobado"],
        ["CP-33", "RF-W04", "Corregir sin indicar la clase corregida", "422", "I", "Aprobado"],
        ["CP-34", "RF-W04", "Corregir el prediagnóstico a «Normal»", "Estado «validado»; clase "
         "final Normal", "B", "Aprobado"],
        ["CP-35", "RF-W05", "Crear receta con medicamento del catálogo y firmarla",
         "«draft» y después «signed»", "B", "Aprobado"],
        ["CP-36", "RF-W05", "Firmar con contraseña de firma incorrecta y con la de acceso", "401; la "
         "receta sigue en «draft»", "I", "Aprobado"],
        ["CP-37", "RF-M04, M05", "La API entrega al paciente su receta firmada; la app la muestra",
         "Dosis, frecuencia, duración y dieta visibles", "I, U", "Aprobado"],
        ["CP-37b", "RF-M05", "La app muestra nombre del fármaco y vía de administración",
         "«Losartán» y «oral» visibles", "U", "**Fallido**"],
    ],
    "Citas e interfaz": [
        ["CP-38", "Citas", "Reservar un horario ya ocupado", "409", "I", "Aprobado"],
        ["CP-39", "Citas", "Guardar bloques de horario que se traslapan", "Rechazo", "I",
         "Aprobado"],
        ["CP-40", "RF-W01", "Web: primer acceso y acceso siguiente", "Muestra QR y clave; "
         "después pide el código", "U", "Aprobado"],
        ["CP-41", "Alta", "Web: el servidor rechaza campos de la ficha", "Cada error aparece "
         "junto a su campo", "U", "Aprobado"],
        ["CP-42", "Todos", "e2e-v2.ps1 con autenticador contra Azure", "11 pasos sin ERROR",
         "S", "Pendiente"],
        ["CP-47", "RF-W01, W04", "Playwright: primer acceso con autenticador, expediente y "
         "autorización", "«Estudio validado» persiste al recargar", "S", "Aprobado"],
    ],
    "Integraciones reales y contrato": [
        ["CP-43", "RF-B01", "Backend con el contenedor real de la IA sube dataset_MI_ejemplo.jpg",
         "201, clase MI, confianza de MI > 0.5", "I", "Aprobado"],
        ["CP-44", "RF-M03", "Servicio de IA caído durante la subida", "201 «no_procesado»; imagen "
         "descargable; /health indica IA desconectada", "I", "Aprobado"],
        ["CP-45", "RNF-05", "Servicio de IA que acepta la conexión y nunca responde",
         "Respuesta en menos de 10 s", "I", "**Fallido**"],
        ["CP-46", "RNF-04", "Almacén y archivos contra PostgreSQL 16 y Azurite", "28 y 10 "
         "comprobaciones iguales a memoria y disco", "I", "Aprobado"],
        ["CP-48", "RF-B03", "Respuestas de 13 operaciones contra docs/api/openapi.yaml",
         "Cumplen el esquema declarado", "I", "Aprobado"],
        ["CP-49", "RF-B03", "Colección de Postman con Newman contra el backend y la IA reales",
         "49 aserciones sin fallos", "I", "Aprobado"],
        ["CP-50", "RNF-02", "humo.ps1 en local: encabezado X-Powered-By", "Ausente", "H",
         "**Fallido**"],
    ],
}


def build(doc):
    _casos(doc)
    _matriz(doc)


def _casos(doc):
    h1(doc, "8. Casos de prueba")
    para(doc,
         "Un caso de prueba describe una condición concreta, los datos para provocarla y el "
         "resultado que debe observarse. Esta sección reúne 51 casos: los ejecutados, tomados de "
         "las suites automatizadas y de los reportes de validación, y los propuestos que cierran "
         "huecos de la matriz de la sección 9. Los casos de aceptación con usuarios están aparte, "
         "en la sección 7.4.")

    h2(doc, "8.1 Plantilla")
    para(doc,
         "La plantilla sigue los campos de especificación de casos de la norma ISO/IEC/IEEE "
         "29119-3. En el catálogo se condensa en una fila; el ejemplo siguiente muestra un caso "
         "con todos sus campos.")
    table(doc,
          ["Campo", "CP-32. Autorizar un prediagnóstico"],
          [["Objetivo", "Verificar que el médico puede autorizar la clase propuesta por la IA y "
            "que el sistema registra la decisión"],
           ["Requisito", "RF-W04 (validación HITL)"],
           ["Nivel", "Integración y BDD"],
           ["Precondiciones", "Médico con sesión iniciada; paciente asignado; servicio de IA "
            "simulado que devuelve MI con confianza 0.7"],
           ["Datos de entrada", "Imagen JPG; cuerpo {\"action\": \"authorize\"}"],
           ["Pasos", "1. POST /api/studies con la imagen. 2. Tomar el id devuelto. 3. POST "
            "/api/studies/{id}/validate con la acción authorize"],
           ["Resultado esperado", "Paso 1: 201 y estado «prediagnosticado». Paso 3: 200, acción "
            "authorize y clase final MI"],
           ["Resultado obtenido", "Igual al esperado (17 de septiembre de 2026)"],
           ["Estado", "Aprobado"],
           ["Evidencia", "web/backend/tests/studies.test.ts; escenario 1 de hitl.feature"]],
          widths=[3.4, 12.5], size=9)
    caption(doc, "Tabla 25. Caso de prueba con la plantilla completa.")

    h2(doc, "8.2 Catálogo")
    para(doc,
         "Niveles: U, unitaria; I, integración; B, BDD; H, humo; S, sistema. Los casos aprobados "
         "corresponden a la ejecución del 17 de septiembre de 2026 o a la fecha del reporte "
         "citado en las secciones 5 y 6.")
    n = 26
    for grupo, filas in CASOS.items():
        titulo = para(doc, "**" + grupo + "**", align_justify=False)
        titulo.paragraph_format.keep_with_next = True
        table(doc, HDR, filas, widths=W, size=8)
        caption(doc, "Tabla %d. Casos de prueba: %s." % (n, grupo[0].lower() + grupo[1:]))
        n += 1

    total = sum(len(f) for f in CASOS.values())
    estados = {}
    for filas in CASOS.values():
        for f in filas:
            e = f[5].replace("*", "")
            estados[e] = estados.get(e, 0) + 1
    assert total == 51, total
    para(doc,
         "De los %d casos, %d están aprobados, %d pendiente de ejecución y %d fallidos. Los "
         "fallidos son defectos reales y se conservan con ese estado: CP-28, la sensibilidad para "
         "infarto, que sin copias en la evaluación es de 0.60; CP-30, la calibración con "
         "rotación extrema; CP-37b, la app no muestra el nombre del fármaco ni la vía; CP-45, el "
         "backend espera sin límite a una IA colgada; y CP-50, el backend revela que usa Express. "
         "CP-37b, CP-45 y CP-50 los encontraron las pruebas implementadas el 17 de septiembre, y "
         "CP-28, la evaluación extendida del 27."
         % (total, estados["Aprobado"], estados["Pendiente"], estados["Fallido"]))


def _matriz(doc):
    h1(doc, "9. Matriz de pruebas")
    para(doc,
         "La matriz de trazabilidad cruza cada requisito con los niveles de prueba que lo cubren. "
         "Sirve para dos cosas: demostrar que cada requisito tiene al menos una prueba y encontrar "
         "los que no la tienen. Los requisitos son los del documento maestro del proyecto; las "
         "funciones añadidas después, como el alta de pacientes y las citas, se listan al final "
         "con su nombre.")

    h2(doc, "9.1 Trazabilidad de requisitos")
    para(doc,
         "Claves: ✔ ejecutada con resultado aprobado; ✘ ejecutada con al menos un defecto "
         "encontrado; P propuesta; — sin prueba en ese nivel.")
    table(doc,
          ["Requisito", "U", "I", "H", "S", "UAT", "Casos", "Cobertura"],
          [["RF-M01 Autenticación del paciente", "✔", "✔", "✔", "P", "P01", "CP-07, 14, 15",
            "Completa"],
           ["RF-M02 Perfil del paciente", "—", "✔", "—", "—", "—", "—", "**Parcial**: sólo "
            "lectura"],
           ["RF-M03 Carga de estudios", "✔", "✔", "—", "✔", "P02, P03", "CP-18 a 22, 31, 44",
            "Completa"],
           ["RF-M04 Dietas y recomendaciones", "✔", "✔", "—", "—", "P05", "CP-37", "Completa"],
           ["RF-M05 Recetas en la app", "✘", "✔", "—", "P", "P05", "CP-37, 37b", "**Parcial, con "
            "defecto**"],
           ["RF-W01 Autenticación médica", "✔", "✔", "✔", "✔", "M01", "CP-01 a 03, 40, 47",
            "Completa"],
           ["RF-W02 Gestión de pacientes", "✔", "✔", "—", "P", "M02", "CP-16", "Completa"],
           ["RF-W03 Estudio e IA en pantalla", "✔", "✔", "—", "✔", "M03", "CP-21, 47", "Completa"],
           ["RF-W04 Validación HITL", "—", "✔", "—", "✔", "M04, M05", "CP-32 a 34, 47",
            "Completa"],
           ["RF-W05 Receta electrónica", "✔", "✔", "—", "—", "M06", "CP-35, 36", "Parcial: firma "
            "sin prueba de interfaz"],
           ["RF-B01 Clasificación multiclase", "✔", "✔", "✔", "✘", "—", "CP-23, 26 a 30, 43",
            "Completa, con defecto"],
           ["RF-B02 Localización de anomalías", "✔", "✔", "—", "—", "M03", "CP-24", "Completa"],
           ["RF-B03 API RESTful y contrato", "✔", "✔", "✔", "P", "P03", "CP-25, 48, 49",
            "Completa"],
           ["RNF-02 Seguridad y segundo factor", "✔", "✔", "✘", "✔", "M01", "CP-03 a 06, 50",
            "Completa, con defecto"],
           ["RNF-03 Control de acceso por rol", "—", "✔", "✔", "P", "—", "CP-08 a 10",
            "Completa en local"],
           ["RNF-04 Despliegue en Azure", "✔", "✔", "✔", "P", "—", "CP-11, 42, 46", "Parcial"],
           ["RNF-05 Rendimiento < 5 s", "—", "✘", "—", "✔", "—", "CP-29, 45", "**Parcial, con "
            "defecto**"],
           ["Alta y activación de pacientes", "✔", "✔", "✔", "P", "M07, P01", "CP-12 a 15, 41",
            "Completa"],
           ["Citas y agenda", "✔", "✔", "—", "P", "M08, P06", "CP-38, 39", "Completa"],
           ["Expediente: notas y archivos", "✔", "✔", "—", "P", "—", "CP-17, 46", "Completa"]],
          widths=[4.3, 0.8, 0.8, 0.8, 0.8, 1.9, 3.1, 3.4], size=8)
    caption(doc, "Tabla 31. Matriz de trazabilidad entre requisitos y niveles de prueba.")
    note(doc,
         "La columna S incluye las pruebas de Playwright (sección 6.4), la validación del modelo "
         "y la verificación en el teléfono. La columna I incluye la colección de Postman.")

    h2(doc, "9.2 Lo que muestra la matriz")
    para(doc,
         "Quince de los veinte renglones tienen cobertura completa, contra once en la versión "
         "1.0. Los cambios vinieron de las pruebas implementadas el 17 de septiembre: RF-M04 pasó "
         "de no tener ninguna prueba a estar cubierto en la API y en la pantalla; RF-W03 y "
         "RF-B02 ganaron pruebas de sistema o unitarias; y RNF-03 quedó probado entre dos médicos.")
    para(doc,
         "Cuatro renglones llevan la marca de defecto, y ése es el resultado más útil de la "
         "matriz. RF-M05: la app no muestra el nombre del fármaco ni la vía. RNF-05: el backend "
         "espera sin límite a una IA colgada. RNF-02: el servidor revela que usa Express. RF-B01: "
         "la calibración falla con rotaciones de 12°. Ninguno impide el flujo principal, pero los "
         "dos primeros deberían corregirse antes de la prueba de aceptación, porque un médico o "
         "un paciente los notaría.")
    para(doc,
         "Siguen dos huecos de fondo. RF-M02 pide que el paciente edite su perfil, y esa función "
         "no está programada: debe implementarse o registrarse como solicitud de cambio. La "
         "columna UAT sigue vacía de resultados, porque ningún usuario ha probado el sistema.")
