# -*- coding: utf-8 -*-
"""Seccion 10 — Automatizacion de pruebas (GitHub Actions y Postman)."""
from doclib import caption, code, h1, h2, h3, note, para, table


def build(doc):
    h1(doc, "10. Automatización de pruebas")
    para(doc,
         "Una prueba automatizada sólo protege el proyecto si alguien la ejecuta. Cuando depende "
         "de que el desarrollador se acuerde, deja de correrse justo en las semanas de más "
         "presión. Por eso las suites se conectaron a un flujo de GitHub Actions que las ejecuta "
         "en cada cambio, y la API cuenta ahora con una colección de Postman que Newman ejecuta "
         "desde la línea de comandos.")
    _actions(doc)
    _postman(doc)


def _actions(doc):
    h2(doc, "10.1 GitHub Actions")
    h3(doc, "10.1.1 Un flujo que nunca se había ejecutado")
    para(doc,
         "El archivo .github/workflows/ci.yml se creó el 3 de julio de 2026. Al validar su "
         "sintaxis el 17 de septiembre, antes de ampliarlo, encontramos que no era YAML válido. "
         "El trabajo de despliegue tenía la línea run: echo \"TODO: az containerapp up…\", y la "
         "secuencia de dos puntos y espacio dentro de un valor sin comillas externas es un error "
         "de sintaxis. GitHub no ejecuta parcialmente un flujo mal formado: lo rechaza completo. "
         "Revisamos las tres versiones del archivo en el historial y las tres tienen el error, así "
         "que el CI nunca llegó a ejecutar un solo trabajo.")
    para(doc,
         "La versión 1.0 de este documento afirmaba que las suites «se ejecutan en cada cambio». "
         "La afirmación describía el diseño del flujo y no su funcionamiento, y la corregimos "
         "aquí. Las pruebas sí se ejecutaron siempre en local, por eso el defecto no se tradujo en "
         "código roto, pero durante dos meses y medio nada impidió integrar un cambio que "
         "rompiera las pruebas. La corrección consistió en escribir ese comando como bloque "
         "literal. El archivo completo se validó después con un analizador YAML.")
    note(doc,
         "Lección registrada: un flujo de CI también es código y necesita su propia verificación. "
         "La [[tabla:mejoras-ci]] agrega esa comprobación como mejora GA-07.")

    h3(doc, "10.1.2 Flujo actual")
    para(doc,
         "Tras la corrección, el flujo tiene ocho trabajos. Se dispara con cada push y cada pull "
         "request hacia master.")
    table(doc,
          ["Trabajo", "Qué ejecuta", "Depende de"],
          [["ia", "pytest con cobertura; falla si baja de 58 %", "—"],
           ["backend", "Verificación de tipos; Vitest con cobertura, incluidas la suite contra "
            "PostgreSQL 16 (servicio del flujo) y la de Blob Storage contra Azurite; Cucumber", "—"],
           ["api-postman", "Levanta el backend compilado y ejecuta la colección con Newman; publica "
            "el reporte JUnit", "backend"],
           ["frontend", "Tipos, Vitest con cobertura y compilación", "—"],
           ["e2e-web", "Playwright con Chromium contra la web y el backend reales", "backend, "
            "frontend"],
           ["mobile", "Tipos y Jest con cobertura, en Node 22", "—"],
           ["docker-build", "Construye las tres imágenes y ejecuta la prueba de humo de la IA",
            "ia, backend, frontend"],
           ["deploy", "Comprueba credenciales de Azure; el despliegue sigue sin implementar",
            "Los siete anteriores"]],
          widths=[2.6, 10.3, 3.0], size=8.5)
    caption(doc, "Tabla 32. Trabajos del flujo de CI/CD después del 17 de septiembre de 2026.")
    code(doc,
         "backend:\n"
         "  services:\n"
         "    postgres:\n"
         "      image: postgres:16\n"
         "      env: { POSTGRES_PASSWORD: test }\n"
         "      ports: [\"5432:5432\"]\n"
         "  env:\n"
         "    TEST_DATABASE_URL: postgres://postgres:test@localhost:5432/postgres\n"
         "    AZURITE_URL: http://127.0.0.1:10000/devstoreaccount1\n"
         "  steps:\n"
         "    - run: docker run -d -p 10000:10000 mcr.microsoft.com/azure-storage/azurite \\\n"
         "        azurite-blob --blobHost 0.0.0.0 --skipApiVersionCheck\n"
         "    - run: npm ci\n"
         "    - run: npm run typecheck\n"
         "    - run: npm run test:coverage\n"
         "    - run: npm run test:bdd")
    caption(doc, "Figura 6. Extracto del trabajo backend en .github/workflows/ci.yml.")
    para(doc,
         "Los umbrales de cobertura se fijaron con la cobertura medida el 17 de septiembre, "
         "redondeada hacia abajo: 65 % de líneas en el backend, 45 % en la web, 20 % en la app y "
         "58 % en el código desplegado de la IA. La intención es que el CI detecte retrocesos "
         "desde hoy, y subir los umbrales cuando se agreguen pruebas. Un 70 % uniforme habría "
         "dejado el CI en rojo desde el primer día.")

    h3(doc, "10.1.3 Limitaciones y mejoras pendientes")
    para(doc,
         "El flujo corregido todavía no se ha ejecutado en GitHub, porque los cambios no se han "
         "subido al repositorio. Hasta que eso ocurra, la evidencia de este documento sigue siendo "
         "la ejecución local. El despliegue real se hace desde la computadora de desarrollo con "
         "los scripts de infra/azure, porque la suscripción Azure for Students no permite ACR "
         "Tasks.")
    table(doc,
          ["ID", "Mejora", "Estado"],
          [["GA-01", "Cobertura con umbral", "Hecha"],
           ["GA-02", "PostgreSQL en el CI", "Hecha"],
           ["GA-03", "Pruebas de API con Newman", "Hecha, sin la carpeta 04"],
           ["GA-04", "Humo después de desplegar", "Script listo (infra/azure/humo.ps1); falta el "
            "trabajo de despliegue"],
           ["GA-05", "Punta a punta programada contra Azure", "Pendiente: requiere una cuenta de "
            "prueba con autenticador propio"],
           ["GA-06", "Protección de rama en master", "Pendiente: se configura en GitHub"],
           ["GA-07", "Validar la sintaxis del flujo (actionlint) antes de subirlo", "Pendiente"]],
          widths=[1.5, 8.4, 6.0], size=9)
    caption(doc, "Tabla 33. Mejoras al flujo de GitHub Actions.", label="mejoras-ci")


def _postman(doc):
    h2(doc, "10.2 Postman y Newman")
    para(doc,
         "Postman permite agrupar peticiones HTTP en colecciones y adjuntar a cada una scripts que "
         "verifican la respuesta. Newman ejecuta esas colecciones sin interfaz gráfica. Las "
         "pruebas de Supertest de la sección 4.1 ya cubren la API dentro del proceso; la colección "
         "aporta lo que les falta: se ejecuta contra un servidor real a través de la red y sirve "
         "de documentación que se puede abrir y probar a mano.")

    h3(doc, "10.2.1 Colección implementada")
    para(doc,
         "La colección está en docs/api/postman/ y la produce un generador en JavaScript "
         "(build-collection.mjs). Así los scripts se revisan como código y no dentro de un JSON "
         "de miles de líneas. Tiene 8 carpetas, 34 peticiones y 49 aserciones.")
    table(doc,
          ["Carpeta", "Peticiones", "Pruebas principales"],
          [["00 Salud", "1", "200 en menos de 3 s; IA conectada"],
           ["01 Acceso del médico", "3", "La contraseña sola no entrega sesión; código TOTP; rol"],
           ["02 Seguridad negativa", "6", "Clave incorrecta, sin token y token alterado dan 401; un "
            "código ya usado y uno incorrecto dan 401"],
           ["03 Pacientes", "4", "Edad calculada; fecha futura 422; nota con autor"],
           ["04 Estudios y HITL", "5", "Subida con IA real en menos de 5 s; 422 sin imagen; "
            "autorización con clase final igual a la predicha"],
           ["05 Recetas", "5", "Clave fuera del catálogo 422; firma incorrecta 401; firma"],
           ["06 Paciente", "5", "Ve su receta firmada con dieta; 403 al listar pacientes"],
           ["07 Citas", "5", "Reserva confirmada; mismo horario 409; cancelación"]],
          widths=[3.6, 2.0, 10.3], size=8.5)
    caption(doc, "Tabla 34. Carpetas de la colección CardioDetect API.")

    h3(doc, "10.2.2 Scripts de prueba")
    code(doc,
         "// 01 Acceso del médico / POST {{base_url}}/api/auth/login  (Tests)\n"
         "pm.test(\"La contraseña sola no entrega sesión\", () => {\n"
         "  pm.expect(body).to.not.have.property(\"access_token\");\n"
         "  pm.expect(body.mfa_token).to.be.a(\"string\");\n"
         "});\n"
         "if (body.mfa_setup_required) {\n"
         "  pm.test(\"El entorno permite registrar el autenticador de esta cuenta\", () =>\n"
         "    pm.expect(pm.environment.get(\"allow_enroll\")).to.eql(\"true\"));\n"
         "  pm.collectionVariables.set(\"doctor_totp_secret\", body.secret);\n"
         "}")
    caption(doc, "Figura 7. Script de prueba del login.")
    para(doc,
         "El segundo paso necesita un código de seis dígitos. Un script previo a la petición lo "
         "calcula con crypto-js siguiendo el RFC 6238, el mismo algoritmo que valida la prueba "
         "CP-04. La salvaguarda allow_enroll impide que la colección registre por error el "
         "autenticador de una cuenta real: sólo el entorno local la permite.")
    code(doc,
         "// 02 Seguridad negativa / Reutilizar el código ya usado  (Tests)\n"
         "pm.test(\"Un código TOTP no sirve dos veces: 401\", () =>\n"
         "  pm.response.to.have.status(401));\n"
         "\n"
         "// 04 Estudios y HITL / Subir ECG  (Tests)\n"
         "pm.test(\"Responde en menos de 5 s (RNF-05)\", () =>\n"
         "  pm.expect(pm.response.responseTime).to.be.below(5000));\n"
         "\n"
         "// 06 Paciente / Listar pacientes del médico  (Tests)\n"
         "pm.test(\"RBAC: responde 403\", () => pm.response.to.have.status(403));")
    caption(doc, "Figura 8. Scripts de prueba del código reutilizado, el rendimiento y el control "
                 "de acceso.")

    h3(doc, "10.2.3 Resultados")
    para(doc,
         "El 17 de septiembre ejecutamos la colección completa contra el backend local conectado "
         "al contenedor real de la IA. Las 34 peticiones y las 49 aserciones pasaron, en 4.5 "
         "segundos. La subida del ECG, que recorre el servicio de IA, tardó 638 ms. El reporte "
         "JUnit quedó en docs/proyecto-doc/pruebas/evidencias/newman-local-2026-09-17.xml. "
         "También verificamos el subconjunto que usará el CI, sin la carpeta 04: 29 peticiones y "
         "40 aserciones, sin fallos.")
    para(doc,
         "La primera ejecución falló, y los fallos fueron de la colección, no del sistema. El "
         "script de colección que calculaba el código corría antes que el de la petición, y "
         "declarar la variable CryptoJS chocaba con la global del entorno de Postman. Ambos se "
         "corrigieron antes de obtener el resultado anterior.")
    note(doc,
         "Límite: la colección no se ha ejecutado contra Azure. Hacerlo requiere una cuenta de "
         "prueba con su propio autenticador; usar la cuenta del médico ligaría su segundo factor a "
         "un secreto guardado en la colección.")
