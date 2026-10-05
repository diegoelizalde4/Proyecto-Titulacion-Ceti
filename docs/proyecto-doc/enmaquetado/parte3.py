# -*- coding: utf-8 -*-
"""PARTE III — Calidad: pruebas, seguridad, usabilidad y corrección de errores."""
from docxlib import parte, h1, h2, para, bullets, numbered, code, image, table, flujo, page_break

import cifras


def build():
    parte("III", "Calidad del sistema",
          "La calidad reúne lo que se hizo para confiar en el sistema: las pruebas que comprueban "
          "que funciona, los controles que protegen los datos clínicos, las decisiones que lo "
          "vuelven fácil de usar y el registro de los errores que aparecieron y cómo se "
          "corrigieron.")
    _pruebas()
    page_break()
    _seguridad()
    page_break()
    _usabilidad()
    page_break()
    _correccion()


# =====================================================================
def _pruebas():
    h1(11, "Pruebas")

    h2("¿Qué son?")
    para("Las pruebas comprueban que el sistema hace lo que se espera y avisan cuando un cambio "
         "rompe algo que antes funcionaba. El proyecto las organizó en una pirámide: muchas "
         "pruebas pequeñas y rápidas en la base, pocas y lentas en la cima. El detalle completo "
         "está en el Documento de Pruebas de Software; esta sección resume lo esencial.")
    image("diag-pruebas-ci.png", 16.6, "Pirámide de pruebas y flujo de integración continua.")

    h2("11.1 Qué se prueba en cada nivel")
    para("Cada componente usa la herramienta propia de su lenguaje, pero todos se ejecutan juntos "
         "en el mismo flujo de integración continua.")
    table(
        ["Nivel", "Herramienta", "Qué verifica"],
        [
            ["Unitario", "pytest, Vitest y Jest", "Lógica aislada: extracción de la señal, "
             "cálculo del código del autenticador, esquemas de validación, pantallas"],
            ["Integración", "supertest y TestClient", "Rutas de la API contra PostgreSQL, "
             "Blob Storage y el servicio de IA real"],
            ["Contrato", "Vitest y Newman", "Que cada respuesta coincida con docs/api/openapi.yaml"],
            ["Comportamiento", "Cucumber", "Escenarios de negocio en lenguaje natural"],
            ["Extremo a extremo", "Playwright", "El flujo del médico en un navegador real"],
            ["Humo", "humo.ps1", "Que el sistema desplegado responde y no expone lo que no debe"],
        ],
        widths=[2.4, 3.4, 6.2],
    )

    h2("11.2 Un escenario de negocio")
    para("Los escenarios se escriben en un lenguaje que el equipo entero puede leer, y se ejecutan "
         "contra la API real.")
    code('''Característica: Validación clínica (HITL)
  Escenario: El médico autoriza un prediagnóstico
    Dado que existe un estudio prediagnosticado como "MI"
    Cuando el médico envía la acción "authorize"
    Entonces el estudio queda "validado" con clase final "MI"
    Y la decisión se registra en la bitácora de auditoría''')

    h2("11.3 Resultados")
    para(cifras.PRUEBAS_INTRO)
    table(["Componente", "Pruebas", "Resultado"], cifras.PRUEBAS_FILAS, widths=[5.4, 2.6, 3.6])
    para(cifras.PRUEBAS_NOTA)

    h2("11.4 Pruebas del sistema desplegado")
    para("Las suites automáticas corren en la computadora de desarrollo. Para el sistema publicado "
         "en Azure se usaron otras tres comprobaciones. La prueba de humo revisa en segundos que "
         "cada servicio responde, que la IA está conectada y que las rutas protegidas rechazan a "
         "quien no tiene sesión. La colección de Postman, ejecutada con Newman, recorre 34 "
         "peticiones con 49 aserciones sobre la API. Y un script de punta a punta recorre el "
         "sistema como lo haría un navegador, desde el acceso del médico hasta la reserva de una "
         "cita por el paciente.")
    table(
        ["Comprobación", "Resultado"],
        [
            ["Humo tras cada despliegue", "Servicios arriba, IA conectada, 401 sin sesión"],
            ["Análisis de un ECG del conjunto de datos", "Entre 0.3 y 0.9 s por imagen; p95 de "
             "534 ms en 150 imágenes, contra un límite de 5 s"],
            ["Punta a punta en Azure sin segundo factor", "Aprobada el 12 de septiembre"],
            ["Punta a punta con segundo factor", "Pendiente del código del autenticador del "
             "médico titular"],
            ["App en un teléfono real", "Escaneo y subida de un ECG impreso contra Azure, "
             "Galaxy M35 con Android 16"],
        ],
        widths=[5.6, 6.0],
    )

    h2("11.5 Integración continua")
    para("El archivo .github/workflows/ci.yml define ocho trabajos: pruebas de cada componente, "
         "construcción de las imágenes de contenedor y una prueba de humo del servicio de IA con "
         "el modelo cargado. Al implementar las pruebas del 17 de septiembre se descubrió que ese "
         "archivo tenía un error de sintaxis desde su creación en julio. El flujo nunca se había "
         "ejecutado. Se corrigió y se validó su sintaxis; falta la primera ejecución en GitHub.")

    h2("11.6 Lo que falta probar")
    para("Tres preguntas siguen sin respuesta. No se sabe si el modelo conserva su desempeño con "
         "fotografías tomadas con un celular en consulta, porque se evaluó con las imágenes del "
         "conjunto de datos. No se sabe cómo responde el sistema con varios usuarios a la vez, "
         "porque no hubo prueba de carga. Y no se sabe si los médicos lo aceptan, porque las "
         "pruebas de aceptación con usuarios están diseñadas, con 14 casos, pero no se han "
         "aplicado. La distribución de la app a otros teléfonos, descrita en la sección 15.6, es "
         "el primer paso para responder la tercera.")


# =====================================================================
def _seguridad():
    h1(12, "Seguridad")

    h2("¿Qué es?")
    para("La seguridad de un sistema es el conjunto de controles que impiden que alguien vea, "
         "cambie o borre información sin derecho a hacerlo. En CardioDetect pesa más que en una "
         "aplicación común: guarda electrocardiogramas, diagnósticos y recetas, que son datos "
         "personales sensibles. El equipo tomó como referencia la NOM-024-SSA3-2012 y fijó el "
         "modelo en docs/SEGURIDAD.md.")

    h2("12.1 Amenazas consideradas")
    para("El diseño partió de las amenazas concretas que enfrenta el sistema y asignó un control "
         "a cada una.")
    table(
        ["Amenaza", "Control implementado"],
        [
            ["Robo o adivinación de la contraseña", "Segundo factor con app autenticadora y "
             "bloqueo tras cinco códigos incorrectos"],
            ["Un paciente o médico ve datos ajenos", "Autorización por recurso: cada consulta "
             "comprueba la relación con el paciente"],
            ["Token robado", "Acceso de 15 minutos; la renovación dura 7 días y todavía no se puede revocar"],
            ["Contraseñas filtradas de la base", "Derivación con scrypt y sal por usuario"],
            ["Secreto del autenticador filtrado", "Cifrado AES-256-GCM antes de guardarlo"],
            ["Imagen del ECG accesible por URL", "Enlaces firmados que vencen en 10 minutos"],
            ["Llamadas directas a la IA", "Servicio sin salida a internet y clave de servicio"],
            ["Despliegue con credenciales de prueba", "El backend se niega a arrancar en "
             "producción"],
            ["Acción sin responsable", "Bitácora de auditoría con autor, fecha y acción"],
        ],
        widths=[4.6, 7.0],
    )

    h2("12.2 Acceso en dos pasos")
    para("Desde el 13 de septiembre la contraseña sola ya no da acceso. Después de ella, el "
         "sistema pide el código de seis dígitos que genera Google Authenticator u otra app "
         "compatible. El código cambia cada 30 segundos y se calcula con el algoritmo TOTP del "
         "RFC 6238, implementado en el backend sin dependencias externas.")
    flujo([
        ("Correo y contraseña", "POST /api/auth/login"),
        ("Primera vez: código QR", "El usuario lo escanea con su app autenticadora"),
        ("Código de seis dígitos", "POST /api/auth/mfa/verify"),
        ("Sesión iniciada", "Token de acceso y token de renovación"),
    ], titulo="Inicio de sesión con segundo factor")
    para("El servidor acepta el código del intervalo actual y el de los intervalos vecinos, para "
         "tolerar relojes desfasados, pero no acepta dos veces el mismo código. Cinco códigos "
         "incorrectos bloquean la cuenta 15 minutos con la respuesta 429. El médico da el código "
         "en cada acceso a la web. Al paciente se le pide sólo en un teléfono nuevo: tras "
         "verificarlo, el teléfono recibe un token de confianza que guarda cifrado, y el servidor "
         "conserva únicamente su huella SHA-256.")

    h2("12.3 Alta y activación de pacientes")
    para("El médico da de alta al paciente desde la web. El sistema crea la cuenta sin contraseña "
         "y muestra una sola vez un código de activación que vence en siete días. El paciente lo "
         "escribe en la app, elige su contraseña y configura su autenticador. El código existe "
         "para que nadie active la cuenta de otra persona conociendo sólo su correo.")

    h2("12.4 Control de acceso por rol")
    para("El sistema tiene tres roles. El paciente sólo alcanza su propio expediente. El médico "
         "alcanza a los pacientes que tiene asignados, como médico principal o porque se los "
         "compartieron. El administrador crea cuentas de médicos, reparte pacientes y publica "
         "anuncios. No abre expedientes ni estudios, aunque la lista para repartir pacientes le "
         "muestra el último resultado de cada uno. La autorización se decide "
         "en el servidor para cada recurso: pedir el estudio de un paciente ajeno responde 403, "
         "aunque el usuario tenga una sesión válida.")

    h2("12.5 Protección de los datos")
    para("Las contraseñas se guardan como derivaciones scrypt con sal aleatoria y se comparan en "
         "tiempo constante. Los secretos de los autenticadores se cifran con AES-256-GCM y una "
         "clave que vive fuera del código. Toda la comunicación con Azure viaja cifrada con "
         "HTTPS. Las imágenes de los ECG no tienen una dirección pública: el backend entrega un "
         "enlace firmado que vence a los diez minutos, y el almacenamiento las borra "
         "automáticamente a los 90 días. El servicio de IA no tiene entrada desde internet; sólo "
         "el backend puede llamarlo, y además debe presentar una clave de servicio.")

    h2("12.6 Configuración segura al arrancar")
    para("Los valores por defecto del backend existen para que funcione en desarrollo sin "
         "configurar nada, y varios son inseguros si el servicio se publica. Por eso, en "
         "producción, el backend revisa su configuración al arrancar y se niega a iniciar si "
         "encuentra un problema.")
    code('''if (config.jwtSecret === DEV_JWT_SECRET)
  issues.push({ variable: "JWT_SECRET", problema: "usa el valor de desarrollo" });
if (config.corsOrigins.length === 0)
  issues.push({ variable: "CORS_ORIGINS", problema: "cualquier origen puede llamar" });
if (DEMO_PASSWORDS.includes(config.adminUser.password))
  issues.push({ variable: "ADMIN_PASSWORD", problema: "credencial de demostración" });''')
    para("Esta comprobación encontró su propio hueco el 18 de septiembre: la contraseña de "
         "demostración del administrador estaba en la lista, pero nadie la comparaba. En "
         "producción el sistema habría arrancado con una credencial publicada en la "
         "documentación. Se corrigió y quedó cubierto por una prueba.")

    h2("12.7 Bitácora de auditoría")
    para("Cada acción relevante se registra con su autor, fecha y hora: accesos, accesos "
         "fallidos, configuración del autenticador, activación de cuentas, altas de pacientes, "
         "validaciones de estudios y firmas de recetas. Los registros sólo se agregan; ninguna "
         "ruta de la API permite modificarlos o borrarlos.")

    h2("12.8 Controles pendientes")
    para("El modelo de seguridad incluye controles que el prototipo todavía no tiene, y conviene "
         "declararlos. La firma de recetas usa una contraseña de firma y no un código de "
         "autenticador, y la NOM-024 pide firma electrónica avanzada, que el proyecto declara "
         "como limitación. Cerrar sesión no invalida el token de renovación en el servidor, así "
         "que uno robado sirve hasta que vence. El paso de la contraseña no limita los intentos "
         "por dirección de origen. Las claves viven en los secretos de Azure Container Apps y no "
         "en Key Vault. Y el contador de bloqueo vive en memoria, válido sólo con una réplica del "
         "backend.")


# =====================================================================
def _usabilidad():
    h1(13, "Usabilidad")

    h2("¿Qué es?")
    para("La usabilidad mide qué tan fácil es usar un sistema para lograr lo que el usuario "
         "necesita, sin errores y sin frustración. En una herramienta clínica tiene un peso "
         "adicional: un médico con poco tiempo no va a leer un manual, y una pantalla confusa "
         "puede terminar en una decisión equivocada.")

    h2("13.1 Principios aplicados")
    para("El diseño siguió cuatro principios. El primero fue diseñar cada pantalla en sus cuatro "
         "estados, normal, cargando, vacío y error, para que la interfaz no se rompa justo cuando "
         "algo sale mal. El segundo fue hablar en el lenguaje del médico: clases diagnósticas, "
         "derivaciones y nombres de fármacos del catálogo oficial, no códigos internos. El "
         "tercero fue que cada acción diera una respuesta visible, con avisos y diálogos propios "
         "en lugar de los cuadros del navegador. El cuarto fue que la IA muestre dónde está la "
         "anomalía y no sólo cuál es, con un recuadro sobre la derivación.")

    h2("13.2 Lo que pidieron los usuarios")
    para("Las encuestas y entrevistas del Project Charter dejaron requisitos de usabilidad "
         "concretos. Estos son los que llegaron a la interfaz.")
    table(
        ["Hallazgo", "Fuente", "Cómo se atendió"],
        [
            ["69 % no dedicaría más de 30 minutos a capacitarse", "Encuesta A, n = 26",
             "Flujos cortos y un manual de usuario de consulta rápida (sección 17)"],
            ["El recuadro sobre la anomalía es útil", "Entrevista, D4",
             "Visor de la derivación señalada en el estudio"],
            ["La respuesta debe llegar en menos de 5 s", "Entrevista, D3",
             "El análisis tarda menos de un segundo"],
            ["Prefieren la probabilidad porcentual", "Encuesta A, 65 %",
             "El estudio muestra la confianza por clase"],
            ["Prefieren una herramienta que explique su resultado", "Encuesta C, 5 de 6",
             "Pendiente: solicitud de cambio SC-17"],
        ],
        widths=[4.8, 2.6, 4.6],
    )

    h2("13.3 Correcciones que salieron del uso")
    para("Varios problemas de usabilidad no aparecieron en el diseño sino al usar el sistema en "
         "un teléfono real. El teclado tapaba el campo de contraseña y después el de mensajes; "
         "se ajustó la pantalla para que el campo quede visible. Cerrar la app obligaba a "
         "escribir contraseña y código otra vez; ahora la sesión se recuerda siete días y se "
         "renueva sola. Elegir la foto del ECG desde la galería daba imágenes torcidas y con "
         "fondo; se sustituyó por un escáner que detecta la hoja y la recorta. En la web, la "
         "sesión vencía a los 15 minutos y dejaba páginas en blanco; ahora se renueva en segundo "
         "plano y, si no puede, regresa al acceso con un aviso.")

    h2("13.4 Accesibilidad")
    para("Los controles de la app declaran su función y su etiqueta para los lectores de "
         "pantalla, por ejemplo la barra inferior, que anuncia cada pestaña y cuál está "
         "seleccionada. La barra respeta la zona de gestos de Android y sus botones miden 60 "
         "píxeles de alto, por encima del mínimo recomendado para tocarlos con el dedo.")

    h2("13.5 Lo que falta medir")
    para("La usabilidad se juzgó con encuestas sobre la propuesta y con el uso del propio equipo. "
         "Falta una prueba con usuarios reales que mida el tiempo para completar cada tarea, los "
         "errores cometidos y la satisfacción con un cuestionario estandarizado como el SUS. Es "
         "parte de las pruebas de aceptación pendientes de la sección 11.6.")


# =====================================================================
def _correccion():
    h1(14, "Corrección de errores")

    h2("¿Qué es?")
    para("La corrección de errores es el proceso de encontrar un defecto, entender su causa, "
         "arreglarlo y comprobar que no regresa. Un defecto corregido sin una prueba que lo "
         "reproduzca puede volver en el siguiente cambio sin que nadie lo note.")

    h2("14.1 Cómo se trabajó")
    para("El equipo siguió el mismo recorrido con cada defecto.")
    flujo([
        ("Detectar", "Una prueba, el despliegue o el uso en el teléfono"),
        ("Reproducir", "Una prueba automática que falla por el defecto"),
        ("Encontrar la causa", "No sólo el síntoma"),
        ("Corregir", "El cambio mínimo que hace pasar la prueba"),
        ("Registrar", "docs/cambios/ con fecha, causa y solución"),
    ], titulo="Recorrido de un defecto")
    para("Cuando un defecto se documenta pero no se corrige en ese momento, la prueba queda "
         "marcada como fallo esperado. En Vitest se escribe it.fails y en Jest test.failing. La "
         "suite sigue en verde, pero el día que alguien corrija el defecto la prueba avisa que "
         "debe convertirse en una prueba normal.")

    h2("14.2 Registro de defectos")
    table(
        ["Defecto", "Cómo se encontró", "Causa y corrección", "Estado"],
        [
            ["El flujo de integración continua nunca corrió", "Al escribir pruebas nuevas",
             "YAML inválido desde julio; se corrigió la sintaxis", "Corregido"],
            ["La imagen de la IA no arrancaba", "Prueba de humo en CI",
             "Dependencia mal instalada; se añadió la comprobación de arranque", "Corregido"],
            ["El modelo perdía exactitud en producción", "Comparar características",
             "Modelo de junio con características nuevas; reentrenado como 1.1.0", "Corregido"],
            ["La app no podía subir el ECG", "Uso en el teléfono",
             "El fetch de Expo no acepta archivos; se usó XMLHttpRequest", "Corregido"],
            ["La web en Azure respondía 426", "Primer despliegue",
             "nginx hablaba HTTP/1.0 con el backend; se fijó HTTP/1.1", "Corregido"],
            ["El backend no arrancaba en Azure", "Revisión en estado Activating",
             "PostgreSQL de Azure bloqueaba pgcrypto; se autorizó la extensión", "Corregido"],
            ["Contraseña del administrador sin revisar", "Revisión de configCheck",
             "La lista existía pero no se comparaba; se añadió con su prueba", "Corregido"],
            ["Páginas en blanco a los 15 minutos", "Uso de la web",
             "El token no se renovaba; renovación automática", "Corregido"],
            ["Derivaciones recorridas una fila", "Foto de una pantalla",
             "El encabezado contaba como fila; capa 2 que ubica la cuadrícula", "Corregido"],
            ["Recetas en la app sin fármaco ni vía", "Prueba de pantalla",
             "Faltaban campos en la vista; se agregaron", "Corregido"],
            ["Contrato OpenAPI ambiguo", "Prueba de contrato",
             "oneOf sin discriminar en el login; versión 0.2.1", "Corregido"],
            ["La llamada a la IA no tenía tiempo límite", "Prueba de integración",
             "fetch sin plazo; AbortSignal.timeout de 20 s", "Corregido"],
            ["Encabezado X-Powered-By expuesto", "Prueba de humo",
             "Express lo envía por omisión; app.disable", "Corregido"],
        ],
        widths=[3.6, 2.8, 4.4, 1.6],
    )

    h2("14.3 Un caso a fondo: el desfase del modelo")
    para("El defecto más grave no producía ningún mensaje de error. El 17 de septiembre, al "
         "revisar resultados, el equipo notó que el modelo clasificaba peor de lo que decían sus "
         "métricas. La causa fue un desfase entre entrenamiento y servicio: el modelo guardado "
         "en junio se había entrenado con características calculadas por una versión anterior "
         "del código, y en producción recibía las calculadas por la versión actual.")
    table(
        ["Medición", "Exactitud", "Sensibilidad para infarto"],
        [
            ["Modelo de junio con sus características", "0.978", "1.000"],
            ["Modelo de junio con las características actuales", "0.806", "0.812"],
            ["Modelo 1.1.0 reentrenado", "0.968", "1.000"],
        ],
        widths=[6.0, 2.6, 3.0],
    )
    para("Uno de cada cinco infartos habría pasado como otra clase sin que nada lo advirtiera. "
         "Se reentrenó el modelo con el código actual y se añadió ai/compare_features.py, que "
         "mide la diferencia entre las características de entrenamiento y las de servicio. La "
         "lección quedó escrita: cada cambio en la extracción de la señal obliga a reentrenar.")

    h2("14.4 Los dos últimos defectos")
    para("El 21 de septiembre se corrigieron los dos defectos que seguían abiertos. Si el "
         "servicio de IA deja de responder, el backend corta la espera a los 20 segundos, "
         "configurables con IA_TIMEOUT_MS, y marca el estudio como no procesado sin perder la "
         "foto. Y el servidor ya no envía el encabezado X-Powered-By. La prueba que documentaba "
         "el primero con it.fails pasó a ser una prueba normal, y el segundo tiene una prueba "
         "nueva. Las correcciones están en docs/cambios/ y se desplegaron en Azure el 24 de "
         "septiembre.")

    h2("14.5 El conjunto de datos repetía archivos")
    para("El 27 de septiembre, al ampliar la evaluación del modelo, dos imágenes distintas "
         "dieron probabilidades idénticas. Al comparar los archivos byte por byte se encontró que "
         "el conjunto de datos repite archivos: sus 927 imágenes son 490 electrocardiogramas "
         "distintos, y los 239 infartos son 30 archivos copiados hasta ocho veces. La partición "
         "se hacía por imagen, así que 119 de las 186 imágenes de prueba tenían su copia en el "
         "entrenamiento.")
    table(
        ["Evaluación", "Exactitud", "Sensibilidad para infarto"],
        [
            ["Partición por imagen (con copias)", "0.968", "1.000"],
            ["Electrocardiogramas distintos, validación cruzada 5 × 5", "0.903", "0.60"],
        ],
        widths=[6.0, 2.6, 3.0],
    )
    para("El defecto no estaba en el código del sistema sino en el método de evaluación. Se "
         "corrigieron las cifras en los documentos y quedó la regla de partir siempre por "
         "archivo o por paciente. El modelo desplegado no cambió; su reentrenamiento está "
         "pendiente de decisión.")

    h2("14.6 Normas de calidad de referencia")
    para("La calidad del proyecto se organizó tomando como referencia normas internacionales. "
         "Ninguna se certificó ni se auditó: se usaron para decidir qué controlar y cómo "
         "documentarlo. La sección 15.3 del Project Charter detalla la relación de cada "
         "requerimiento con el modelo de calidad de ISO/IEC 25010.")
    table(
        ["Norma", "Para qué se usó", "Grado"],
        [
            ["ISO 9001:2015, gestión de la calidad", "Riesgos, información documentada, control "
             "de cambios, medición y acción correctiva (este capítulo)", "Referencia"],
            ["ISO/IEC 25010:2023, calidad del producto", "Clasificar y verificar los "
             "requerimientos no funcionales", "Referencia"],
            ["ISO/IEC/IEEE 29119-3:2021, documentación de pruebas", "Plantilla de casos y "
             "reportes del Documento de Pruebas (capítulo 11)", "Aplicada"],
            ["ISO/IEC 27001:2022, seguridad de la información", "Controles de acceso, "
             "autenticación, registro y criptografía (capítulo 12)", "Referencia"],
            ["ISO 14971:2019, riesgos de dispositivos médicos", "Falso negativo como defecto "
             "crítico, compuertas de validez y validación humana", "Parcial"],
            ["IEC 62304 e ISO 13485, software y calidad de dispositivos médicos", "No se "
             "aplicaron; las exige la certificación sanitaria", "Pendiente"],
        ],
        widths=[5.2, 7.0, 2.0],
    )
