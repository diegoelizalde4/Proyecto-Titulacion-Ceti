# -*- coding: utf-8 -*-
"""PARTE IV — Implementación: despliegue, documentación, manual de usuario y manual técnico."""
import os

from docxlib import parte, h1, h2, para, bullets, numbered, code, image, table, flujo, page_break
import docxlib


def build():
    parte("IV", "Implementación",
          "La implementación es el paso del código a un sistema que otras personas pueden usar: "
          "su publicación en la nube, la documentación que lo explica, el manual para quien lo "
          "usa y el manual para quien tenga que mantenerlo.")
    _despliegue()
    page_break()
    _documentacion()
    page_break()
    _manual_usuario()
    page_break()
    _manual_tecnico()


def _captura(fname, width_cm, caption):
    """Inserta una captura sólo si existe; así el documento se genera aunque falte alguna."""
    if os.path.exists(os.path.join(docxlib.PNG, fname)):
        image(fname, width_cm, caption)


# =====================================================================
def _despliegue():
    h1(15, "Despliegue")

    h2("¿Qué es?")
    para("Desplegar es instalar el sistema en servidores accesibles desde internet, para que "
         "funcione sin depender de la computadora donde se desarrolló. CardioDetect se desplegó "
         "en Microsoft Azure, en la región México Central, con la suscripción Azure for "
         "Students.")

    h2("15.1 Arquitectura en la nube")
    para("Cada componente corre en un contenedor de Azure Container Apps. Los tres comparten un "
         "mismo entorno y una red interna, de modo que el servicio de IA puede recibir "
         "peticiones del backend sin tener dirección pública.")
    table(
        ["Recurso de Azure", "Nombre", "Función"],
        [
            ["Container App, entrada pública", "ca-cardio-front", "Sirve la web con nginx y "
             "reenvía /api al backend"],
            ["Container App, entrada pública", "ca-cardio-back", "API REST; también la usa la "
             "app móvil"],
            ["Container App, entrada interna", "ca-cardio-ia", "Servicio de IA; sin acceso "
             "desde internet"],
            ["Container Registry", "crcardiodetect2026", "Guarda las imágenes de contenedor "
             "de cada versión"],
            ["PostgreSQL flexible, B1ms", "psql-cardiodetect", "Base de datos"],
            ["Storage Account", "stcardiodetect2026", "Imágenes de ECG, borradas a los 90 días, "
             "y archivos del expediente"],
            ["Log Analytics", "workspace-rgcardiodetect…", "Registros de los contenedores"],
        ],
        widths=[3.8, 3.6, 5.0],
        mono_cols=(1,),
    )
    para("El backend corre con una sola réplica a propósito. El bloqueo por intentos fallidos "
         "del segundo factor vive en memoria, y con dos réplicas cada una llevaría su propia "
         "cuenta. El servicio de IA también tiene una réplica fija, porque cargar el modelo "
         "tarda y un contenedor apagado haría esperar al primer usuario.")

    h2("15.2 De código a producción")
    para("Azure for Students no permite construir imágenes en la nube, así que se construyen en "
         "la computadora de desarrollo y se suben al registro. Cada ronda de cambios tiene un "
         "script en infra/azure/ que repite los mismos pasos.")
    flujo([
        ("Construir", "docker compose build ia backend frontend"),
        ("Etiquetar", "crcardiodetect2026.azurecr.io/cardio-back:v5"),
        ("Subir", "az acr login y docker push"),
        ("Actualizar", "az containerapp update con la etiqueta nueva"),
        ("Migrar", "El backend amplía el esquema de la base al arrancar"),
        ("Verificar", "humo.ps1 contra las direcciones públicas"),
    ], titulo="Recorrido de un despliegue")
    para("La IA se actualiza primero, porque un backend nuevo puede mandarle campos que la "
         "versión anterior no entiende. Si una revisión nueva no arranca, Container Apps la deja "
         "en estado de activación y la anterior sigue atendiendo, así que un despliegue fallido "
         "no deja el sistema fuera de servicio.")

    h2("15.3 Versiones desplegadas")
    table(
        ["Fecha", "IA", "Backend", "Frontend", "Contenido"],
        [
            ["12/09/2026", "v1", "v1 y v2", "v1 a v3", "Primer despliegue; PostgreSQL y Blob "
             "Storage"],
            ["13/09/2026", "v1", "v3", "v4", "Acceso en dos pasos y alta de pacientes"],
            ["18/09/2026", "v2", "v4", "v5", "Modelo 1.1.0, administrador y mensajes"],
            ["18/09/2026", "v3", "v5", "v6", "IA que ubica la cuadrícula, avisos y anuncios"],
            ["24/09/2026", "v4", "v6", "v7", "Lector de fotos por papel milimétrico, mediciones "
             "y modelo 1.2.0"],
            ["24/09/2026", "v4", "v7", "v8", "El paciente ya no ve el prediagnóstico; alertas "
             "de riesgo alto"],
        ],
        widths=[2.2, 1.2, 1.8, 1.8, 5.4],
    )

    h2("15.4 Configuración y secretos")
    para("Ninguna contraseña ni clave está en el repositorio. Los valores de producción se "
         "guardan como secretos de cada Container App y se leen como variables de entorno. La "
         "copia de trabajo vive fuera del repositorio, en la carpeta .cardiodetect del usuario, "
         "junto con la clave de firma del APK. La sección 18.4 lista las variables.")

    h2("15.5 Problemas del despliegue")
    para("El primer despliegue sacó a la luz problemas que el entorno local ocultaba. El entorno "
         "de contenedores creado por omisión era de tipo Express, que no admite identidad para "
         "leer el registro, y hubo que recrearlo. La web respondía 426 porque nginx hablaba "
         "HTTP/1.0 con el backend. PostgreSQL de Azure bloquea las extensiones que no están "
         "autorizadas, y el backend no arrancaba hasta autorizar pgcrypto y citext. Y la "
         "suscripción de estudiante sólo permite ciertas regiones, lo que llevó a México "
         "Central. Cada problema quedó resuelto en el script correspondiente.")

    h2("15.6 Distribución de la app móvil")
    para("La app no está en la Play Store. Se compila como APK firmado con una clave propia, que "
         "se guarda fuera del repositorio: sin ella, una versión nueva no podría instalarse "
         "encima de la anterior. Desde el 21 de septiembre el APK es universal, con código para "
         "teléfonos de 64 y de 32 bits, y funciona desde Android 7.0. Se reparte con un enlace "
         "de Google Drive, y cada versión queda además como release privado en GitHub. La app "
         "apunta al backend de Azure, así que cualquier teléfono con internet puede usarla. No "
         "hay versión para iPhone, porque exige una cuenta de desarrollador de Apple.")

    h2("15.7 Costo de operación")
    _costo_operacion()


# =====================================================================
def _documentacion():
    h1(16, "Documentación")

    h2("¿Qué es?")
    para("La documentación es el conjunto de textos que explican el sistema a cada persona que "
         "lo necesita: a quien evalúa el proyecto, a quien lo usa, a quien lo programa y a quien "
         "lo opera. Un sistema sin documentación depende de la memoria de quien lo construyó.")

    h2("16.1 Mapa de documentos")
    table(
        ["Documento", "Para quién", "Qué contiene"],
        [
            ["Project Charter", "Asesores y jurado", "Alcance, objetivos, riesgos, encuestas, "
             "entrevistas y análisis de costos"],
            ["Documento técnico", "Asesores y jurado", "Descripción completa del sistema y del "
             "modelo"],
            ["Enmaquetado (este documento)", "Asesores", "El proceso según la guía del CETI"],
            ["Documento de Pruebas", "Asesores y equipo", "Estrategia, casos, matriz y "
             "resultados de las pruebas"],
            ["Necesidades del proyecto", "Asesor metodológico", "Lo que falta para completar y "
             "sostener el proyecto"],
            ["Documento del modelo de IA", "Equipo y asesores", "Cómo funciona el modelo, capa "
             "por capa"],
            ["Tesina", "Jurado", "Memoria recepcional con el marco teórico"],
            ["docs/api/openapi.yaml", "Programadores", "Contrato de la API"],
            ["docs/db/ERD.md y schema.sql", "Programadores", "Modelo de datos"],
            ["docs/SEGURIDAD.md", "Equipo", "Modelo de seguridad y su estado"],
            ["docs/cambios/", "Equipo", "Qué cambió en cada ronda, por qué y cómo"],
            ["docs/CONTEXTO-SESION.md", "Quien retome el trabajo", "Recursos, direcciones y "
             "pendientes"],
            ["Colección de Postman", "Programadores", "Peticiones de ejemplo con aserciones"],
        ],
        widths=[4.2, 3.0, 5.2],
    )

    h2("16.2 La documentación como contrato")
    para("Dos documentos no sólo describen el sistema: lo obligan. El archivo openapi.yaml "
         "define cada ruta de la API, y una prueba automática compara las respuestas reales con "
         "él, de modo que un cambio en la API que no actualice el contrato hace fallar la suite. "
         "El contrato va en la versión 0.6.0 y cada cambio sube su número. Lo mismo ocurre con "
         "el esquema de la base: schema.sql es el que ejecuta el backend al arrancar.")

    h2("16.3 Registro de cambios")
    para("Cada ronda de trabajo deja un archivo en docs/cambios/ con la fecha en el nombre. "
         "Explica qué se pidió, qué se hizo, qué decisiones se tomaron y qué quedó pendiente. "
         "Entre el 13 y el 18 de septiembre se escribieron siete. Sirven para responder, meses "
         "después, por qué el sistema hace algo de cierta manera.")

    h2("16.4 Cómo se generan los documentos formales")
    para("Los documentos en Word no se editan a mano. Cada uno tiene un generador en Python "
         "dentro de docs/proyecto-doc/, que arma el archivo a partir del texto y las figuras. "
         "Así, corregir un dato y volver a generar el documento es cuestión de un comando, y los "
         "cambios quedan en el historial de git como cualquier otro código.")


# =====================================================================
def _manual_usuario():
    h1(17, "Manual de usuario")

    h2("¿Qué es?")
    para("El manual de usuario explica cómo usar el sistema a quien no sabe cómo está hecho. "
         "Está organizado por tarea, en el orden en que cada usuario las necesita. CardioDetect "
         "tiene tres tipos de usuario: el médico, que trabaja en la web; el paciente, que usa la "
         "app; y el administrador, que gestiona las cuentas.")

    # ---------------- MÉDICO ----------------
    h2("17.1 Médico: primer acceso")
    para("Abra la dirección de la plataforma en el navegador y escriba su correo y contraseña. "
         "La primera vez aparece un código QR: instale Google Authenticator en su teléfono, "
         "toque el botón para agregar una cuenta y escanee el código. Escriba los seis dígitos "
         "que muestra la app. En los accesos siguientes sólo se piden la contraseña y el código.")
    _captura("man-web-login.png", 14.0, "Acceso del médico con segundo factor.")
    para("Si pierde el teléfono con el autenticador, pida al administrador que lo restablezca "
         "desde su panel. En su siguiente acceso volverá a ver el código QR.")

    h2("17.2 Médico: panel principal")
    para("Al entrar aparece el panel con los estudios recientes, los que esperan su revisión y "
         "las estadísticas de su consulta. La barra lateral da acceso a pacientes, nuevo "
         "paciente, calendario y perfil. La campana de la parte superior muestra los avisos; "
         "abrir uno lo marca como leído.")
    _captura("man-web-panel.png", 16.0, "Panel principal del médico.")

    h2("17.3 Médico: dar de alta a un paciente")
    numbered([
        "En la barra lateral, elija Nuevo paciente.",
        "Llene la ficha. Son obligatorios el nombre completo, la fecha de nacimiento, el sexo, "
        "el correo y el teléfono; el correo es el que el paciente usará para entrar a la app.",
        "Guarde. El sistema muestra una sola vez el código de activación.",
        "Entregue el código al paciente. Vence en siete días; si se pierde, genere otro desde "
        "Datos del paciente.",
    ])
    _captura("man-web-nuevo.png", 15.0, "Formulario de alta de un paciente.")

    h2("17.4 Médico: revisar un estudio")
    para("Abra el estudio desde el panel o desde el expediente del paciente. La pantalla "
         "muestra la fotografía del ECG, la clase que propone la IA con su confianza y un "
         "recuadro sobre la derivación donde encontró la anomalía. Revise el trazado y elija "
         "una de tres acciones.")
    table(
        ["Acción", "Cuándo usarla", "Qué pasa"],
        [
            ["Autorizar", "Está de acuerdo con la IA", "El estudio queda validado con esa clase"],
            ["Corregir", "La clase es otra", "Elige la clase correcta y, si la categoría es "
             "propia, las derivaciones afectadas"],
            ["Denegar", "No hay la anomalía que marcó la IA", "El estudio queda validado como Normal"],
        ],
        widths=[2.4, 4.0, 5.6],
    )
    _captura("man-web-estudio.png", 16.0, "Detalle de un estudio con el prediagnóstico.")
    para("Su decisión queda registrada con su nombre, la fecha y la hora. Si la IA ubicó mal las "
         "derivaciones, use la opción para marcarlas a mano y pida un nuevo análisis.")

    h2("17.5 Médico: emitir una receta")
    numbered([
        "Desde el estudio, elija Crear receta, o abra la pestaña Recetas del expediente.",
        "Agregue cada medicamento desde el catálogo y escriba dosis, frecuencia, vía y duración.",
        "Revise el borrador y elija Firmar.",
        "Escriba su contraseña de firma, que es distinta de la de acceso.",
    ])
    para("La receta firmada aparece de inmediato en la app del paciente. Una receta sin firmar "
         "se queda como borrador y el paciente no la ve.")

    h2("17.6 Médico: expediente, citas y mensajes")
    para("El expediente de cada paciente tiene cuatro pestañas: Expediente, con las notas "
         "clínicas, los archivos y los electrocardiogramas; Datos del paciente; Recetas; y "
         "Mensajes. Desde aquí también puede subir un ECG con el botón Subir ECG o transferir el "
         "paciente a otro médico. Las notas guardan automáticamente su nombre y la "
         "hora y no se pueden editar. En el calendario se ven las citas y se define el horario de atención; los "
         "pacientes sólo pueden reservar dentro de él. Los mensajes forman un hilo por paciente "
         "y pueden anclarse a un estudio o a una receta.")
    _captura("man-web-expediente.png", 16.0, "Expediente de un paciente.")

    # ---------------- PACIENTE ----------------
    h2("17.7 Paciente: instalar y activar la app")
    numbered([
        "Abra desde su teléfono Android el enlace que le compartieron y descargue el archivo APK.",
        "Ábralo. Si Android lo bloquea, toque Configuración, active Permitir desde esta fuente "
        "y regrese.",
        "Toque Instalar. Si aparece Google Play Protect, elija Instalar de todas formas.",
        "Abra CardioDetect y elija Activar mi cuenta.",
        "Escriba el código de activación que le dio su médico y elija una contraseña.",
        "Configure Google Authenticator con el código que aparece en pantalla.",
    ])
    para("El código del autenticador sólo se pide la primera vez en cada teléfono. Después la "
         "app recuerda su sesión durante siete días.")
    _captura("man-mob-inicio.png", 6.5, "Inicio de la app, con el acceso al escáner.")

    h2("17.8 Paciente: enviar un electrocardiograma")
    numbered([
        "Coloque la hoja del ECG sobre una superficie plana, con buena luz y sin reflejos.",
        "En Inicio, toque Escanear ECG y apunte la cámara a la hoja.",
        "El escáner detecta la hoja y recorta sólo el trazado. Revise que se vean las 12 "
        "derivaciones y confirme.",
        "Espere el análisis, que tarda unos segundos.",
    ])
    para("Si el escáner no detecta la hoja, use Foto manual. La opción Galería sirve para una "
         "foto que ya tenga en el teléfono.")
    para("El resultado aparece como pendiente de revisión hasta que su médico lo valida. La IA "
         "no da diagnósticos: sólo su médico puede confirmarlo.")
    _captura("man-mob-estudios.png", 8.0, "Estudios del paciente: uno validado y otro en espera.")

    h2("17.9 Paciente: recetas, citas y mensajes")
    para("En Recetas aparecen las recetas firmadas por su médico, con el nombre de cada "
         "medicamento, la dosis, la frecuencia y la vía. Desde cada medicamento puede poner una "
         "alarma en el reloj del teléfono. En Citas elige un día y un horario libre, y la cita "
         "queda confirmada al momento. En Mensajes puede escribirle a su médico. La app revisa "
         "cada cierto tiempo si hay avisos nuevos, como un estudio validado o una receta nueva, "
         "y se los muestra como notificación.")
    _captura("man-mob-recetas.png", 8.0, "Receta firmada vista por el paciente.")

    # ---------------- ADMINISTRADOR ----------------
    h2("17.10 Administrador")
    para("El administrador entra a la web con su propia cuenta y segundo factor. Desde su panel "
         "crea las cuentas de los médicos, asigna o transfiere pacientes entre ellos y publica "
         "anuncios que ven todos los usuarios. También puede cambiar la contraseña de un médico y "
         "restablecer su autenticador. No abre expedientes ni estudios.")

    h2("17.11 Problemas frecuentes")
    table(
        ["Problema", "Solución"],
        [
            ["El código del autenticador no funciona", "Revise que la hora del teléfono sea "
             "automática; el código depende del reloj"],
            ["La cuenta se bloqueó", "Tras cinco códigos incorrectos hay que esperar 15 minutos"],
            ["Perdí el teléfono con el autenticador", "Pida al administrador que lo restablezca"],
            ["El código de activación venció", "Pida a su médico uno nuevo"],
            ["La IA no pudo leer el ECG", "Tome la foto de nuevo, con la hoja completa, plana y "
             "sin reflejos"],
            ["No llegan los avisos", "Acepte el permiso de notificaciones en los ajustes del "
             "teléfono"],
            ["La web regresó al acceso", "La sesión venció; vuelva a entrar"],
        ],
        widths=[4.6, 7.0],
    )


# =====================================================================
def _manual_tecnico():
    h1(18, "Manual técnico")

    h2("¿Qué es?")
    para("El manual técnico explica cómo instalar, ejecutar, probar, desplegar y mantener el "
         "sistema. Está dirigido a quien tenga que continuar el proyecto, y supone "
         "conocimientos de programación y de la línea de comandos.")

    h2("18.1 Estructura del repositorio")
    table(
        ["Carpeta", "Contenido"],
        [
            ["ai/", "Servicio de IA en Python: capas de visión, calibración, características, "
             "modelo y API FastAPI (serve.py)"],
            ["web/backend/", "API REST en Node.js, Express y TypeScript"],
            ["web/frontend/", "Plataforma web del médico en React"],
            ["mobile/expo-app/", "App del paciente en React Native con Expo"],
            ["shared/", "Logotipo, mascota y variables de diseño comunes"],
            ["infra/azure/", "Scripts de despliegue, humo y punta a punta"],
            ["docs/", "Contratos, seguridad, cambios y documentos formales"],
            [".github/workflows/", "Integración continua"],
        ],
        widths=[3.4, 8.2],
        mono_cols=(0,),
    )
    para("Las carpetas backend/ y mobile/app/ de la raíz son de versiones anteriores, con "
         "Laravel y Kotlin, y no forman parte del sistema actual.")

    h2("18.2 Requisitos")
    table(
        ["Herramienta", "Versión", "Para qué"],
        [
            ["Node.js", "22 o superior", "Backend, web y app"],
            ["Python", "3.14 con entorno virtual en ai/.venv", "Servicio de IA"],
            ["Docker Desktop", "Reciente", "Entorno local completo y construcción de imágenes"],
            ["JDK", "21, el de Android Studio", "Compilar el APK"],
            ["Android SDK", "Plataforma 36", "Compilar el APK"],
            ["Azure CLI", "Reciente", "Desplegar"],
        ],
        widths=[3.0, 4.2, 4.4],
    )

    h2("18.3 Ejecutar en local")
    para("La forma más corta levanta la base de datos, la IA, el backend y la web con un solo "
         "comando. El servicio de IA necesita el modelo en ai/outputs/model/.")
    code('''cd web
docker compose up --build
# Web:      http://localhost:5173
# Backend:  http://localhost:4000/health
# IA:       http://localhost:8000/health''')
    para("Para trabajar en un solo componente conviene ejecutarlo por separado. Sin la variable "
         "DATABASE_URL el backend usa un almacén en memoria con cuentas de demostración, que se "
         "borra al reiniciar.")
    code('''# Servicio de IA
cd ai
.venv\\Scripts\\python.exe -m uvicorn serve:app --port 8000

# Backend
cd web/backend
npm install
npm run dev

# Web
cd web/frontend
npm install
npm run dev''')

    h2("18.4 Variables de entorno del backend")
    table(
        ["Variable", "Uso", "Obligatoria en producción"],
        [
            ["DATABASE_URL", "Conexión a PostgreSQL", "Sí"],
            ["JWT_SECRET", "Firma de los tokens; 32 caracteres o más", "Sí"],
            ["CORS_ORIGINS", "Orígenes que pueden llamar a la API", "Sí"],
            ["IA_URL", "Dirección del servicio de IA", "Sí"],
            ["IA_SERVICE_KEY", "Clave compartida con la IA (ECG_SERVICE_KEY)", "Sí"],
            ["MFA_ENCRYPTION_KEY", "Cifra los secretos del autenticador; no debe cambiar",
             "Sí"],
            ["AZURE_STORAGE_ACCOUNT", "Blob Storage para imágenes y archivos", "En Azure"],
            ["IMAGE_DIR", "Carpeta de imágenes si no hay Blob Storage", "Sin Azure"],
            ["ADMIN_EMAIL, ADMIN_PASSWORD", "Cuenta del administrador", "Sí"],
            ["ACCESS_TTL_SEC, REFRESH_TTL_SEC", "Duración de los tokens; 900 s y 7 días",
             "No"],
            ["IA_TIMEOUT_MS", "Espera máxima por la IA; 20 000 ms", "No"],
            ["CLINIC_TIMEZONE", "Zona horaria de las citas", "No"],
        ],
        widths=[4.4, 5.2, 2.4],
        mono_cols=(0,),
    )
    para("En producción el backend no arranca si falta alguna obligatoria o si conserva un "
         "valor de demostración, como se explicó en la sección 12.6.")

    h2("18.5 Ejecutar las pruebas")
    code('''cd ai && .venv\\Scripts\\python.exe -m pytest -q
cd web/backend && npm test          # npm run test:all incluye Cucumber
cd web/frontend && npm test         # npm run test:e2e para Playwright
cd mobile/expo-app && npm test''')
    para("Tres suites opcionales se activan con variables: TEST_DATABASE_URL corre las pruebas "
         "del almacén contra PostgreSQL, AZURITE_URL contra un emulador de Blob Storage e "
         "IA_TEST_URL contra el servicio de IA real.")

    h2("18.6 Compilar la app móvil")
    code('''cd mobile/expo-app
npx expo prebuild --platform android
# restaurar la clave de firma guardada fuera del repositorio
copy %USERPROFILE%\\.cardiodetect\\android-firma.keystore android\\app\\debug.keystore
cd android
gradlew assembleRelease -PreactNativeArchitectures=armeabi-v7a,arm64-v8a''')
    para("El APK queda en android/app/build/outputs/apk/release/. Para que una versión nueva se "
         "instale encima de la anterior sin borrar datos, hay que subir versionCode en app.json "
         "y firmar con la misma clave. El script scripts/actualizar-apk.ps1 hace todo lo "
         "anterior y lo instala por USB en un teléfono conectado.")

    h2("18.7 Desplegar una versión nueva")
    numbered([
        "Ejecutar npm run build en web/backend y web/frontend, que es más estricto que la "
        "verificación de tipos.",
        "En web/, construir las imágenes con docker compose build ia backend frontend.",
        "Iniciar sesión en Azure con az login --use-device-code.",
        "Copiar el último script infra/azure/redeploy-vN.ps1, subir las etiquetas y ejecutarlo.",
        "Correr infra/azure/humo.ps1 contra las direcciones públicas.",
    ])

    h2("18.8 Reentrenar el modelo")
    para("Cualquier cambio en la extracción de la señal obliga a reentrenar, por el desfase "
         "descrito en la sección 14.3. La cadena completa tarda cerca de 25 minutos.")
    code('''cd ai
.venv\\Scripts\\python.exe build_ecg_dataset.py
.venv\\Scripts\\python.exe build_features.py
.venv\\Scripts\\python.exe train_model.py --class-weight balanced
.venv\\Scripts\\python.exe compare_features.py   # confirma que no hay desfase''')

    h2("18.9 Tareas de operación")
    para("El autenticador de un médico lo restablece el administrador desde su panel (POST "
         "/api/admin/doctors/:id/reset-authenticator). Para un paciente todavía no hay pantalla y "
         "se hace en la base de datos.")
    code('''UPDATE users SET totp_secret = NULL, totp_last_step = NULL
 WHERE email = 'correo@ejemplo.mx';
DELETE FROM trusted_devices
 WHERE user_id = (SELECT id FROM users WHERE email = 'correo@ejemplo.mx');''')
    para("Los registros de cada contenedor se consultan en Log Analytics o con az containerapp "
         "logs show. La salud del sistema se revisa en la ruta /health del backend, que además "
         "informa si la IA está conectada.")


# =====================================================================
def _costo_operacion():
    """Cifras de docs/proyecto-doc/costos/modelo.py, las mismas del Project Charter (sección 26)."""
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "costos"))
    import modelo as M

    def n(x, d=2):
        return "{:,.{d}f}".format(x, d=d).replace(",", " ")

    serv = M.gasto_por_servicio()
    pc = M.proyeccion_credito()
    lo, hi = M.lista_total()
    para("El costo de operación se midió con el detalle de uso que registra Azure por día, "
         "recurso y medidor. Del 12 de septiembre al 4 de octubre la suscripción gastó %s "
         "dólares. Casi todo es el precio de tener encendidas, en reposo, las réplicas de la IA y "
         "del backend: la IA estuvo activa unos 33 minutos de procesador en esas tres semanas."
         % n(M.gasto_total()))
    table(["Servicio", "Qué se cobra", "Gasto real (USD)"],
          [["Container Apps", "Segundos de procesador y de memoria de los tres contenedores",
            n(serv["Azure Container Apps"])],
           ["Container Registry", "Cuota diaria del nivel básico", n(serv["Container Registry"])],
           ["PostgreSQL", "Una hora de la instancia B2s; después, medidor gratuito B1ms",
            n(serv["Azure Database for PostgreSQL"])],
           ["Blob Storage y Log Analytics", "Operaciones; almacenamiento y registros gratuitos",
            n(serv.get("Storage", 0) + serv.get("Log Analytics", 0), 4)],
           ["**Total**", "", "**%s**" % n(M.gasto_total())]],
          [3.2, 8.2, 2.6])
    para("Con el sistema estable el gasto es de unos %s dólares al mes. El crédito de 100 "
         "dólares de Azure for Students alcanza hasta el %s o el %s de noviembre, después de la "
         "presentación. A precio de lista, sin los servicios gratuitos de la suscripción de "
         "estudiante, la misma configuración costaría entre %s y %s dólares al mes. La sección "
         "26 del Project Charter desglosa el gasto por medidor y por semana y presenta el "
         "presupuesto completo del proyecto; la sección 24 compara el costo por estudio con lo "
         "que cobra un hospital privado."
         % (n(M.mensual_real()[0], 0), pc["alto"]["agotado"].day, pc["media"]["agotado"].day,
            n(lo, 0), n(hi, 0)))
