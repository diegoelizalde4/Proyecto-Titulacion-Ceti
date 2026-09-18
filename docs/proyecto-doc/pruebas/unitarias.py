# -*- coding: utf-8 -*-
"""Seccion 3 — Pruebas unitarias y TDD."""
from doclib import caption, code, h1, h2, note, para, table


def build(doc):
    h1(doc, "3. Pruebas unitarias y TDD")
    _tdd(doc)
    _ia(doc)
    _backend(doc)
    _web(doc)
    _movil(doc)
    _resultado(doc)
    _faltantes(doc)


def _tdd(doc):
    h2(doc, "3.1 Cómo se aplicó TDD")
    para(doc,
         "Una prueba unitaria ejercita una sola unidad de código, una función o un componente, "
         "aislada de la red, la base de datos y el reloj. En el desarrollo guiado por pruebas "
         "(TDD) esa prueba se escribe antes que el código, siguiendo el ciclo que describe Beck "
         "(2003): se escribe una prueba que falla (rojo), se escribe el código mínimo que la hace "
         "pasar (verde) y después se reordena el código sin cambiar su comportamiento "
         "(refactorización).")
    para(doc,
         "Aplicamos TDD en la construcción de la plataforma web y de la app móvil, a partir de "
         "julio de 2026. Las suites que siguieron ese ciclo llevan la marca «(TDD)» en su "
         "descripción, por ejemplo «Login (TDD)» en la web o «Cliente de API (TDD)» en la app. En "
         "el módulo de IA el orden fue distinto: el pipeline de extracción ya existía cuando se "
         "escribió el arnés de pruebas, en junio de 2026, así que esas pruebas funcionan como red "
         "de seguridad para los cambios posteriores. Lo decimos así porque sería incorrecto "
         "presentarlas como TDD.")
    para(doc,
         "Las pruebas también se usaron para fijar defectos corregidos. El 13 de septiembre la app "
         "instalada en el teléfono fallaba al subir la foto del electrocardiograma con el error "
         "«Unsupported FormDataPart implementation». La causa estaba en Expo SDK 57, cuyo fetch "
         "global no acepta archivos descritos por su ruta local. La corrección, una función "
         "postForm basada en XMLHttpRequest, se entregó con una prueba que reproduce la condición "
         "del fallo: simula un fetch que lanza ese mismo error y exige que la subida no lo use. "
         "Si alguien regresa al fetch de Expo, la prueba falla antes de llegar al teléfono.")
    code(doc,
         'it("sube la foto del ECG con XMLHttpRequest, no con el fetch de Expo", async () => {\n'
         '  (global as any).fetch = jest.fn().mockRejectedValue(\n'
         '    new Error("Unsupported FormDataPart implementation"));\n'
         '  const sent = fakeXhr({ status: 201, body: { id: "s1", status: "prediagnosticado" } });\n'
         '  setToken("tok");\n'
         '  const study = await api.uploadStudy({ uri: "file:///ecg.jpg",\n'
         '    name: "ecg-escaneado.jpg", type: "image/jpeg" });\n'
         '  expect(study.id).toBe("s1");\n'
         '  expect((global as any).fetch).not.toHaveBeenCalled();\n'
         '  expect(sent.headers.Authorization).toBe("Bearer tok");\n'
         '  expect(sent.body).toBeInstanceOf(FormData);\n'
         '});')
    caption(doc, "Figura 1. Prueba de regresión de la subida del ECG "
                 "(mobile/expo-app/src/api.test.ts).", label="xhr")


def _ia(doc):
    h2(doc, "3.2 Módulo de inteligencia artificial")
    para(doc,
         "El módulo de IA tiene 70 pruebas unitarias repartidas en siete archivos. Se concentraron "
         "donde un error pasaría desapercibido: la conversión de píxeles a milivoltios y la "
         "decisión de rechazar una imagen. Un error de signo en la conversión invertiría todas las "
         "ondas del trazo y el clasificador seguiría devolviendo una clase con confianza alta, sin "
         "que nada lo delatara.")
    table(doc,
          ["Archivo", "Pruebas", "Qué valida", "Por qué"],
          [["test_physical.py", "8", "Interpolación de huecos, convención de signo y amplitud "
            "(un pico hacia arriba da voltaje positivo), escala de respaldo y detección del "
            "pulso de calibración", "Protege la conversión a unidades físicas de la que dependen "
            "las 299 características"],
           ["test_signal_quality.py", "6", "Acepta un ECG plausible; rechaza imagen plana, baja "
            "amplitud, extracción vacía y pocas derivaciones; prueba el valor frontera del umbral",
            "Es la compuerta que evita predecir sobre una foto que no es un ECG"],
           ["test_quality.py", "5", "Clasifica la extracción en ok, partial o failed con sus "
            "razones", "Las razones viajan al médico en la respuesta 422"],
           ["test_features.py", "5", "Claves y finitud de las características estadísticas, "
            "conteo de picos R y frecuencia cardiaca razonable", "Un NaN o una columna faltante "
            "rompe el modelo en producción"],
           ["test_robust.py", "4", "Evaluación de calidad, preprocesamiento y extractor genérico "
            "para fotos de baja calidad", "Cubre el camino de las fotos de celular"],
           ["test_augment.py", "32", "Ocho degradaciones (rotación, oscurecer, aclarar, desenfoque, JPEG, "
            "perspectiva, baja resolución, iluminación) en cuatro severidades", "Garantiza que "
            "el arnés de robustez de la sección 6.2 genera imágenes válidas"],
           ["test_anomalies.py", "10", "El localizador reporta sólo lo que alcanza el umbral de "
            "z, incluido el valor frontera; detecta desviaciones hacia abajo; recuadro de la "
            "celda; orden por gravedad; ignora NaN, infinitos y baselines sin desviación",
            "Son los recuadros que ve el médico; un falso recuadro orienta mal la revisión"]],
          widths=[3.2, 1.5, 6.4, 4.8], size=8.5)
    caption(doc, "Tabla 4. Pruebas unitarias del módulo de IA.")
    para(doc,
         "Las pruebas de test_augment.py están parametrizadas: una sola función se ejecuta 32 "
         "veces con combinaciones distintas de degradación y severidad. La prueba de frontera de "
         "test_signal_quality.py construye una señal apenas por encima del umbral mínimo de "
         "amplitud y comprueba que se acepta. Es la técnica de análisis de valores límite, que "
         "detecta los errores de «mayor que» contra «mayor o igual que».")
    para(doc,
         "La prueba de frontera de test_anomalies.py falló la primera vez que la ejecutamos. El "
         "código no tenía error: la prueba construía el valor como 0.1 + 3 × 0.05, que en coma "
         "flotante da un z de 2.9999…, por debajo del umbral. La corregimos con valores exactos en "
         "binario. Lo registramos porque es el tipo de falso fallo que aparece al probar valores "
         "límite con números decimales.")


def _backend(doc):
    h2(doc, "3.3 Backend")
    para(doc,
         "En el backend hay 23 pruebas unitarias puras. Las demás levantan la aplicación Express "
         "o un almacén real y se documentan como integración en la sección 4. Las unitarias "
         "cubren seis piezas cuya lógica no depende de HTTP.")
    table(doc,
          ["Unidad", "Pruebas", "Qué valida"],
          [["auth/totp.ts (códigos del autenticador)", "2", "Los códigos coinciden con los "
            "vectores de prueba oficiales del RFC 6238 y la tolerancia de desfase del reloj es "
            "exactamente de un paso de 30 s"],
           ["Cálculo de huecos de citas", "3", "Conversión de la hora de Ciudad de México a UTC, "
            "exclusión de huecos ocupados y pasados, sábado sin huecos"],
           ["configCheck.ts (configuración de producción)", "8", "Detecta secreto JWT de "
            "desarrollo o corto, CORS abierto, IA sin clave, falta de base de datos y credenciales "
            "de demostración; en producción impide el arranque"],
           ["secretBox.ts (cifrado AES-256-GCM del secreto TOTP)", "4", "Recupera el secreto y no "
            "lo deja en claro; dos cifrados difieren; un byte alterado o un formato desconocido "
            "lanzan error"],
           ["attempts.ts (bloqueo por intentos)", "3", "Cuatro fallos no bloquean y el quinto sí; "
            "sigue bloqueado a los 14 minutos y libre a los 16; un acierto limpia los fallos"],
           ["Cálculo de la edad", "3", "Cumpleaños el mismo día; nacido un 29 de febrero cumple el "
            "1 de marzo en años no bisiestos; recién nacido con 0 años"]],
          widths=[4.6, 1.6, 9.7], size=9)
    caption(doc, "Tabla 5. Pruebas unitarias del backend.")
    para(doc,
         "La prueba del algoritmo TOTP merece explicación. Implementamos el segundo factor sin "
         "bibliotecas externas, con el módulo criptográfico de Node. Un error en esa implementación "
         "haría que Google Authenticator y el servidor generaran códigos distintos. El RFC 6238 "
         "publica una tabla de tiempos y los códigos que deben resultar; la prueba compara contra "
         "esa tabla, de modo que el oráculo es externo al equipo.")
    code(doc,
         'it("coincide con los vectores de prueba del RFC (SHA-1, 6 dígitos)", () => {\n'
         '  expect(totpCode(secret, 59_000)).toBe("287082");\n'
         '  expect(totpCode(secret, 1111111109_000)).toBe("081804");\n'
         '  expect(totpCode(secret, 1234567890_000)).toBe("005924");\n'
         '});')
    caption(doc, "Figura 2. Prueba del TOTP contra el RFC 6238 (web/backend/tests/auth.test.ts).")
    para(doc,
         "Las pruebas que dependen de la hora fijan el reloj con vi.useFakeTimers. Sin eso, una "
         "prueba que empieza en el segundo 29 de un periodo podría terminar en el siguiente y "
         "fallar de forma intermitente.")


def _web(doc):
    h2(doc, "3.4 Aplicación web")
    para(doc,
         "La web tiene 13 pruebas de componente con Testing Library. Cada una monta una página o "
         "un componente en un DOM simulado (jsdom), sustituye las llamadas al backend y actúa como "
         "lo haría el médico: escribe en campos, pulsa botones y busca textos visibles. No revisa "
         "la estructura interna del componente, así que un cambio de diseño que conserve el "
         "comportamiento no rompe la prueba.")
    table(doc,
          ["Componente", "Pruebas", "Escenarios"],
          [["Login", "5", "Muestra el formulario, envía credenciales, muestra error con "
            "credenciales inválidas, pide el código del autenticador, muestra el QR en el primer "
            "acceso"],
           ["Expediente (Record)", "3", "Notas con autor y galería de ECG; cálculo de edad al "
            "editar; inicio de receta nueva"],
           ["Nuevo paciente", "2", "Envía la ficha y muestra el código de activación; muestra los "
            "errores del servidor junto a cada campo"],
           ["Calendario", "2", "Citas de la semana, incluidas las pedidas desde la app; edición "
            "del horario"],
           ["Visor de imagen", "1", "Abre dentro de la página y se cierra con botón, tecla Esc o "
            "clic fuera"]],
          widths=[3.6, 1.6, 10.7], size=9)
    caption(doc, "Tabla 6. Pruebas de componente de la aplicación web.")


def _movil(doc):
    h2(doc, "3.5 Aplicación móvil")
    para(doc,
         "La app del paciente tiene 21 pruebas con Jest. Ocho cubren el cliente de API: la subida "
         "con XMLHttpRequest de la [[figura:xhr]], el mensaje de error cuando no hay conexión, el envío "
         "del token del teléfono de confianza, la conservación de errores por campo, la URL base, "
         "el login y el encabezado Bearer. Las dos restantes comprueban que las cuatro clases "
         "diagnósticas tienen etiqueta legible y colores definidos.")
    para(doc,
         "Otras cinco cubren el token del teléfono de confianza: la clave que se guarda en "
         "SecureStore, que no cambia con mayúsculas ni espacios en el correo; una clave distinta "
         "por cuenta; y que un fallo del almacén seguro no impide el acceso. Las seis últimas "
         "renderizan las pantallas «Mis estudios» y «Mis recetas». Antes no había pruebas de "
         "pantallas porque react-test-renderer era inestable con React 19. La versión 14 de "
         "@testing-library/react-native, que ya estaba instalada, usa otro renderizador y funcionó; "
         "exige escribir render y fireEvent con await, y Node 22 o superior.")
    para(doc,
         "Una de esas pruebas documenta un defecto. El requisito RF-M05 pide que el paciente vea "
         "el nombre del fármaco y la vía de administración. La pantalla muestra dosis, frecuencia y "
         "duración, pero no la vía, y la API sólo entrega la clave del catálogo, por ejemplo "
         "«0501», sin el nombre «Losartán». La prueba está marcada como fallo esperado con "
         "test.failing: hoy pasa porque el defecto existe, y empezará a fallar cuando se corrija, "
         "para recordar que hay que quitarle la marca.")
    para(doc,
         "La primera ejecución con cobertura produjo un fallo que no se repitió en tres corridas "
         "seguidas. Ocurrió cuando las cuatro suites competían por la CPU: la búsqueda de un texto "
         "superó su espera de un segundo. Como los servidores de GitHub también son lentos, "
         "subimos esa espera a cinco segundos en las pruebas de pantalla.")


def _resultado(doc):
    h2(doc, "3.6 Resultado")
    table(doc,
          ["Componente", "Unitarias", "Aprobadas", "Fallidas"],
          [["Módulo de IA", "70", "70", "0"],
           ["Backend", "23", "23", "0"],
           ["Aplicación web", "13", "13", "0"],
           ["Aplicación móvil", "21", "21 (a)", "0"],
           ["**Total**", "**127**", "**127**", "**0**"]],
          widths=[6.4, 3.2, 3.2, 3.1], size=9)
    caption(doc, "Tabla 7. Resultado de las pruebas unitarias (17 de septiembre de 2026). (a) Una "
                 "es un fallo esperado que documenta el defecto de RF-M05.")
    para(doc,
         "Durante la ejecución aparecieron tres advertencias en pytest y avisos de React Router "
         "sobre cambios de la versión 7. Ninguno afecta el resultado, pero conviene atender los de "
         "React Router antes de actualizar esa biblioteca.")


def _faltantes(doc):
    h2(doc, "3.7 Cobertura de código")
    para(doc,
         "La versión 1.0 señalaba que no se medía la cobertura. Ahora se mide en los cuatro "
         "componentes y el CI falla si baja de un piso. La cobertura dice qué código ejecutan las "
         "pruebas, no si lo comprueban bien, así que la usamos para encontrar zonas sin probar y "
         "no como meta.")
    table(doc,
          ["Componente", "Herramienta", "Líneas", "Ramas", "Funciones", "Piso en el CI"],
          [["IA (código desplegado)", "pytest-cov", "60 %", "—", "—", "58 % de líneas"],
           ["Backend", "@vitest/coverage-v8", "83 %", "78 %", "92 %", "65 % líneas, 75 % ramas"],
           ["Web", "@vitest/coverage-v8", "50 %", "69 %", "45 %", "45 % líneas, 65 % ramas"],
           ["App móvil", "Jest", "21 %", "16 %", "24 %", "20 % líneas, 15 % ramas"]],
          widths=[3.4, 3.4, 1.6, 1.6, 1.9, 4.0], size=8.5)
    caption(doc, "Tabla 8. Cobertura medida el 17 de septiembre de 2026.")
    para(doc,
         "En la IA se excluyeron los scripts de entrenamiento, validación y preparación de datos, "
         "que se ejecutan a mano y no forman parte de la imagen desplegada; con ellos la cifra "
         "bajaba a 49 %. Los módulos menos cubiertos son ecg_layered_analyzer.py (42 %) y "
         "ecg_inference.py (46 %), las capas de visión. El 83 % del backend incluye las suites "
         "contra PostgreSQL y Azurite; sin esos servicios baja a 67 %, y por eso el piso quedó en "
         "65 %. La app móvil es la zona más débil: sólo tienen pruebas el cliente de API, el token "
         "del teléfono y dos pantallas de ocho.")
    para(doc,
         "Las seis pruebas unitarias que la versión 1.0 proponía (UP-01 a UP-06) quedaron "
         "implementadas y en verde. Siguen pendientes las pantallas de acceso, activación, "
         "segundo factor, subida y citas de la app, y las capas de visión de la IA.")
