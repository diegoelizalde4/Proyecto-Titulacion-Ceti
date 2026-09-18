# -*- coding: utf-8 -*-
"""Seccion 4 — Pruebas de integracion."""
from doclib import caption, code, h1, h2, note, para, table


def build(doc):
    h1(doc, "4. Pruebas de integración")
    para(doc,
         "Una prueba de integración comprueba que dos o más unidades funcionan juntas a través de "
         "su interfaz real. En CardioDetect las interfaces críticas son seis: la API REST que "
         "consumen la web y la app, el contrato HTTP entre el backend y el servicio de IA, "
         "PostgreSQL, Azure Blob Storage, el pipeline de visión que alimenta al clasificador y el "
         "contrato OpenAPI que comparten los clientes. Hay 151 pruebas automatizadas de "
         "integración y 3 escenarios BDD, además de la colección de Postman de la sección 10.2.")
    _api(doc)
    _ia(doc)
    _persistencia(doc)
    _contrato(doc)
    _bdd(doc)
    _resumen(doc)


def _api(doc):
    h2(doc, "4.1 API REST del backend")
    para(doc,
         "Las pruebas de la API crean la aplicación Express completa con createApp() y le envían "
         "peticiones HTTP con Supertest, sin abrir un puerto. Cada petición recorre el enrutador, "
         "la autenticación JWT, el control de acceso por rol, la validación con Zod, el servicio y "
         "el almacenamiento. En la mayoría se sustituye el cliente del servicio de IA, por la "
         "razón expuesta en la sección 2.2; la sección 4.2 describe las que usan la IA real.")
    table(doc,
          ["Archivo", "Pruebas", "Integración que verifica"],
          [["expediente.test.ts", "14", "Edición de la ficha con cálculo de edad; notas con autor "
            "y fecha automáticos; el paciente no puede leer notas; subida de PDF y descarga con "
            "enlace firmado; rechazo de archivos cuyo contenido no coincide con su tipo; perfil y "
            "foto del médico"],
           ["rbacMedicos.test.ts", "14", "Un segundo médico no ve pacientes ajenos en su lista y "
            "recibe 403, 404 o 422 en 13 operaciones sobre un paciente ajeno: expediente, ficha, "
            "notas, archivos, recetas, código de activación, estudio, validación, firma, receta "
            "nueva, cita y subida de ECG. El médico titular conserva el acceso a los mismos "
            "recursos"],
           ["citas.test.ts", "9", "El paciente ve días con disponibilidad, reserva un hueco y la "
            "cita queda confirmada; no se reserva un horario ocupado o fuera de agenda; el médico "
            "la ve en su calendario; bloques traslapados rechazados; cancelación"],
           ["altaPaciente.test.ts", "7", "El médico da de alta al paciente y recibe el código de "
            "activación una sola vez; correo repetido rechazado; sólo el médico da de alta; el "
            "paciente activa su cuenta; un código nuevo invalida el anterior"],
           ["auth.test.ts", "6", "401 con credenciales incorrectas, 422 con correo inválido; la "
            "contraseña sola no da sesión; /me exige token; teléfono de confianza; bloqueo tras "
            "cinco códigos incorrectos"],
           ["recetas.test.ts", "6", "Clave fuera del catálogo y receta vacía rechazadas; firma con "
            "contraseña incorrecta o con la de acceso da 401 y la receta sigue en borrador; el "
            "paciente no receta; el paciente ve su receta firmada con dieta e instrucciones"],
           ["patient.test.ts", "5", "El paciente ve su expediente y sus estudios, sube su ECG y "
            "**no** puede listar los pacientes del médico"],
           ["studyImage.test.ts", "5", "La imagen se sirve con enlace firmado; sin token o con el "
            "de otro estudio no se descarga; 415 con formato no soportado; la imagen se conserva "
            "aunque la IA falle"],
           ["studies.test.ts", "4", "Subida, llamada a la IA y persistencia de la predicción; 422 "
            "sin imagen; validación HITL; la corrección exige clase corregida"]],
          widths=[3.3, 1.5, 11.1], size=8.5)
    caption(doc, "Tabla 9. Pruebas de integración de la API.")
    para(doc,
         "Varias de estas pruebas son negativas: comprueban que el sistema rechaza algo. Las "
         "incluimos a propósito: en un expediente clínico, entregar datos a quien no debe verlos "
         "es más grave que dejar de responder. La versión 1.0 dejaba como propuesta la prueba "
         "entre dos médicos (CP-10), porque el almacén de pruebas trae un solo médico. La "
         "implementamos agregando un segundo médico en memoria. Pasó en las 13 operaciones, y "
         "cada prueba verifica además que el cuerpo de la respuesta no contiene el nombre de la "
         "paciente. Para descartar que los rechazos vinieran de identificadores inexistentes, la "
         "última prueba abre los mismos recursos con el médico titular y recibe 200.")
    code(doc,
         'it.each(casos)("no puede %s de un paciente ajeno", async (_nombre, peticion) => {\n'
         '  const res = await peticion().set("Authorization", `Bearer ${tokenB}`);\n'
         '  expect([403, 404]).toContain(res.status);\n'
         '  expect(JSON.stringify(res.body)).not.toContain("María");\n'
         '});')
    caption(doc, "Figura 3. Prueba parametrizada de control de acceso entre médicos "
                 "(web/backend/tests/rbacMedicos.test.ts).")


def _ia(doc):
    h2(doc, "4.2 Pipeline de visión y servicio de IA")
    para(doc,
         "En el módulo de IA hay 24 pruebas de integración. Las 16 de test_pipeline.py ejecutan el "
         "pipeline completo sobre cuatro imágenes reales de ai/samples: dos del conjunto de datos "
         "y dos fotografías tomadas con celular. Sobre cada imagen verifican que detecta la "
         "cuadrícula, los cinco bloques y las 13 celdas; que la señal extraída es utilizable; que "
         "dos ejecuciones dan el mismo resultado; y que la matriz de inferencia tiene 500 muestras "
         "por derivación. Las 7 de test_serve.py prueban el servicio FastAPI contra el contrato "
         "docs/api/ia-openapi.yaml con el modelo entrenado real, incluidos los rechazos 415 y 422 "
         "de imágenes que no son ECG.")
    para(doc,
         "Del lado del backend, iaIntegracion.test.ts prueba la orquestación sin dobles. Para la "
         "IA real arrancamos en Docker la misma imagen desplegada en Azure. Para la IA caída y la "
         "IA colgada, la prueba levanta servidores HTTP locales: uno en un puerto sin nadie "
         "escuchando y otro que acepta la conexión y nunca responde.")
    table(doc,
          ["ID", "Escenario", "Resultado esperado", "Obtenido"],
          [["IP-01", "Subir dataset_MI_ejemplo.jpg con el contenedor real de la IA", "201, clase "
            "MI, confianza de MI mayor que 0.5; /health con IA conectada", "Aprobado; 534 ms"],
           ["IP-02", "IA caída durante la subida", "201 con estado «no_procesado», imagen "
            "descargable, /health con IA desconectada, nunca 500", "Aprobado"],
           ["IP-03", "IA que acepta la conexión y no responde", "Respuesta en menos de 10 s",
            "**Fallido**: la petición sigue esperando"]],
          widths=[1.5, 5.4, 5.6, 3.4], size=8.5)
    caption(doc, "Tabla 10. Integración del backend con el servicio de IA.")
    para(doc,
         "IP-03 encontró un defecto. El cliente del servicio de IA (iaClient.ts) llama a fetch sin "
         "tiempo límite, así que si la IA se cuelga, la petición del médico o del paciente espera "
         "indefinidamente sin recibir un mensaje de error. En Azure el riesgo es "
         "concreto: un contenedor que arranca desde cero tarda unos 20 segundos en cargar el "
         "modelo. La corrección es pasar un AbortSignal.timeout a fetch; el valor debe tolerar ese "
         "arranque. La prueba quedó marcada con it.fails y empezará a fallar, a propósito, cuando "
         "el defecto se corrija.")


def _persistencia(doc):
    h2(doc, "4.3 PostgreSQL y Blob Storage")
    para(doc,
         "Las suites de la API usan el almacén en memoria y el disco local, que implementan las "
         "mismas interfaces que PostgresStore y AzureBlobStorage. Esa elección acelera las "
         "pruebas, pero deja sin probar las consultas SQL y las llamadas al servicio de "
         "almacenamiento. La versión 1.0 documentaba 27 comprobaciones contra PostgreSQL hechas "
         "con un script que no quedó en el repositorio.")
    para(doc,
         "Las sustituimos por dos pruebas de contrato versionadas. storeContract.test.ts ejecuta "
         "14 comprobaciones sobre MemoryStore y, si existe TEST_DATABASE_URL, las mismas 14 sobre "
         "PostgresStore con un esquema recién creado. storage.test.ts hace lo mismo con 5 "
         "comprobaciones sobre el disco y sobre Azure Blob Storage emulado con Azurite. Correr las "
         "mismas aserciones contra ambas implementaciones garantiza que lo que prueban las demás "
         "suites en memoria vale también en producción.")
    table(doc,
          ["Prueba", "Comprobaciones", "Qué cubre", "Resultado"],
          [["storeContract.test.ts", "14 × 2", "Siembra; correo sin distinguir mayúsculas; alta "
            "con expediente consecutivo; ficha parcial; activación única; código TOTP no "
            "reutilizable; teléfonos de confianza; notas ordenadas; estudio con predicción y "
            "validación; receta y firma; horario; citas sin choque; bitácora",
            "28 aprobadas (memoria y PostgreSQL 16)"],
           ["storage.test.ts", "5 × 2", "Archivo idéntico byte a byte; contenedor por tipo; "
            "borrado; clave inexistente; claves con recorrido de rutas rechazadas",
            "10 aprobadas (disco y Azurite)"]],
          widths=[3.4, 2.2, 7.0, 3.3], size=8.5)
    caption(doc, "Tabla 11. Pruebas de contrato de la persistencia.")
    para(doc,
         "Para usar Azurite hizo falta un cambio pequeño en el código: el constructor de "
         "AzureBlobStorage fijaba la URL de la cuenta y la identidad administrada, y ahora acepta "
         "también un cliente ya creado. En producción se sigue llamando con el nombre de la "
         "cuenta. La primera ejecución contra PostgreSQL falló por un error de la prueba, que "
         "copiaba un paciente con su user_id; PostgreSQL lo rechazó por la restricción de unicidad "
         "que el almacén en memoria no tiene.")


def _contrato(doc):
    h2(doc, "4.4 Contrato OpenAPI")
    para(doc,
         "La web y la app se programan contra docs/api/openapi.yaml. Si el backend devuelve algo "
         "distinto a lo documentado, el error aparece en el cliente y no en el servidor. "
         "contratoOpenapi.test.ts recorre 13 operaciones documentadas y valida cada cuerpo de "
         "respuesta contra el esquema que el contrato declara para esa ruta, método y código, con "
         "Ajv. Antes de fiarse del validador, una autoprueba le entrega respuestas falsas y "
         "comprueba que las rechaza.")
    para(doc,
         "La primera ejecución encontró dos errores, ambos del contrato y no del backend. La "
         "respuesta de /auth/login se declaraba como oneOf de tres esquemas sin campos "
         "obligatorios, así que una misma respuesta cumplía dos a la vez y ningún generador de "
         "clientes podría distinguirlas. Y image_url se declaraba como URI absoluta, cuando el "
         "backend devuelve una ruta relativa con token firmado. Corregimos el contrato a la "
         "versión 0.2.1 y las 14 pruebas pasan.")
    note(doc,
         "Límite: los esquemas del contrato no prohíben campos adicionales, así que la prueba no "
         "detecta campos de más. Además, notas, archivos, perfil, horario y citas siguen sin "
         "documentarse en openapi.yaml y, por lo tanto, sin prueba de contrato.")


def _bdd(doc):
    h2(doc, "4.5 Escenarios BDD con Cucumber")
    para(doc,
         "El flujo clínico central se escribió como especificación ejecutable en Gherkin, en "
         "español. Un asesor sin conocimientos de programación puede leer el escenario y "
         "confirmar si describe el proceso clínico correcto.")
    code(doc,
         "Característica: Flujo clínico Human-in-the-Loop (HITL)\n"
         "  Antecedentes:\n"
         "    Dado que inicio sesión como el médico especial\n"
         "    Y tengo un paciente asignado\n"
         "\n"
         "  Escenario: La IA prediagnostica y el médico autoriza\n"
         "    Cuando subo una imagen de ECG del paciente\n"
         "    Entonces el estudio queda \"prediagnosticado\" con una clase predicha\n"
         "    Cuando autorizo el prediagnóstico\n"
         "    Entonces el estudio queda \"validado\"\n"
         "    Y la clase final coincide con la predicha por la IA\n"
         "\n"
         "  Escenario: Emitir y firmar una receta (NOM-024)\n"
         "    Cuando creo una receta con un medicamento del catálogo\n"
         "    Entonces la receta queda en estado \"draft\"\n"
         "    Cuando firmo la receta con mi contraseña de firma\n"
         "    Entonces la receta queda en estado \"signed\"")
    caption(doc, "Figura 4. Extracto de web/backend/tests/bdd/features/hitl.feature.")
    para(doc,
         "Los tres escenarios (autorizar, corregir a «Normal» y firmar una receta) y sus 19 pasos "
         "se ejecutaron sin fallos. Cubren los requisitos RF-W04 y RF-W05, núcleo del paradigma "
         "HITL y del cumplimiento de la NOM-024-SSA3-2012.")


def _resumen(doc):
    h2(doc, "4.6 Resultado y huecos")
    table(doc,
          ["Grupo", "Pruebas", "Aprobadas", "Fallidas"],
          [["IA: pipeline y servicio", "24", "24", "0"],
           ["Backend: API, acceso, recetas, citas", "70", "70", "0"],
           ["Backend: PostgreSQL y almacenamiento", "38", "38", "0"],
           ["Backend: IA real, caída y colgada", "5", "5 (a)", "0"],
           ["Backend: contrato OpenAPI", "14", "14", "0"],
           ["**Total**", "**151**", "**151**", "**0**"],
           ["BDD (Cucumber)", "3 escenarios", "3", "0"]],
          widths=[7.0, 3.0, 3.0, 2.9], size=9)
    caption(doc, "Tabla 12. Resultado de las pruebas de integración. (a) IP-03 es un fallo esperado "
                 "que documenta el defecto del tiempo límite.")
    para(doc,
         "Las siete pruebas de integración que la versión 1.0 proponía (IP-01 a IP-07) quedaron "
         "hechas; IP-07, la de navegador, se describe en la sección 6.4 porque recorre el sistema "
         "completo. Quedan dos huecos: las rutas sin documentar en el contrato OpenAPI y la "
         "integración de la app móvil con el backend real, que sólo se ha probado a mano en el "
         "teléfono.")
