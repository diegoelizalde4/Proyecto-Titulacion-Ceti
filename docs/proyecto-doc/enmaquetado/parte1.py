# -*- coding: utf-8 -*-
"""PARTE I — Ingeniería del sistema: arquitectura, tecnologías, base de datos, API y backend."""
from docxlib import parte, h1, h2, para, bullets, numbered, code, image, table, flujo, page_break


def build():
    parte("I", "Ingeniería del sistema",
          "La ingeniería reúne la planificación, el diseño técnico y la estructura interna de "
          "CardioDetect: cómo se organizan sus componentes, con qué herramientas se construyeron, "
          "cómo se guardan los datos, qué interfaz expone el sistema y qué ocurre en el servidor.")

    _arquitectura()
    page_break()
    _tecnologias()
    page_break()
    _base_de_datos()
    page_break()
    _api()
    page_break()
    _backend()


# =====================================================================
def _arquitectura():
    h1(1, "Arquitectura del sistema")

    h2("¿Qué es?")
    para("La arquitectura define cómo se organizan y se comunican las piezas de una aplicación. "
         "Responde a cuatro preguntas: dónde interactúa el usuario, dónde se procesa la "
         "información, dónde se almacenan los datos y cómo se comunican las partes entre sí.")
    para("En CardioDetect el usuario interactúa con dos clientes distintos. El médico trabaja en "
         "una plataforma web; el paciente usa una app móvil. Ambos envían sus peticiones a una "
         "misma API. Esa API procesa la información, guarda lo que corresponde en la base de datos "
         "y delega el análisis del electrocardiograma en un servicio aparte.")

    h2("1.1 Las capas del sistema")
    para("El sistema se organizó en las tres capas habituales, más una cuarta pieza propia del "
         "proyecto. La capa de presentación son los clientes. La capa de lógica es el backend. La "
         "capa de datos guarda expedientes e imágenes. La pieza añadida es el microservicio de "
         "inteligencia artificial, que analiza la imagen del ECG y devuelve un prediagnóstico.")
    flujo([
        ("USUARIO", "Médico (web) · Paciente (móvil)"),
        ("FRONTEND", "React + Vite · interfaz gráfica"),
        ("API / BACKEND", "Node + Express · lógica del sistema"),
        ("BASE DE DATOS", "PostgreSQL · expedientes y estudios"),
    ], titulo="Capas de CardioDetect")
    para("El microservicio de IA se sitúa al lado del backend, no debajo de él. El backend lo "
         "invoca cuando llega un estudio nuevo y guarda la respuesta. Los clientes nunca hablan "
         "con la IA de forma directa.")
    image("diag-arquitectura.png", 16.6, "Vista general de la arquitectura y su despliegue.")

    h2("1.2 Recorrido de una petición")
    para("El caso que mejor explica la arquitectura es la subida de un electrocardiograma. El "
         "médico selecciona una imagen en la pantalla del expediente y pulsa el botón de subir. A "
         "partir de ahí la petición atraviesa todas las capas.")
    flujo([
        ("Usuario", "Selecciona la foto del ECG y confirma"),
        ("Frontend", "Envía la imagen a POST /api/studies"),
        ("API / Backend", "Valida, guarda la imagen y crea el estudio"),
        ("Microservicio de IA", "Analiza el trazado y devuelve el prediagnóstico"),
        ("Base de datos", "Guarda estudio, predicción y bitácora"),
        ("Backend", "Responde con el estudio ya prediagnosticado"),
        ("Frontend", "Muestra el trazado, la clase y las anomalías"),
    ], titulo="Registrar un estudio de ECG")
    para("El recorrido termina con una decisión humana. El médico revisa el prediagnóstico y lo "
         "autoriza, lo deniega o lo corrige. Esa validación es la que convierte una sugerencia "
         "automática en un dato clínico del expediente.")
    image("diag-flujo-hitl.png", 16.6,
          "Recorrido completo de un estudio, de la captura a la validación médica.")

    h2("1.3 Componentes")
    para("Cada componente tiene una responsabilidad delimitada y una forma acordada de "
         "comunicarse con los demás.")
    table(
        ["Componente", "Responsabilidad", "Se comunica mediante"],
        [
            ["Plataforma web", "Trabajo clínico del médico: revisar, validar y recetar",
             "HTTPS + JWT hacia la API"],
            ["App móvil", "El paciente sube su ECG y consulta resultados",
             "HTTPS + JWT hacia la API"],
            ["Backend / API", "Autenticación, reglas de negocio, orquestación y auditoría",
             "Expone el contrato OpenAPI"],
            ["Microservicio de IA", "Digitaliza el trazado y clasifica el ECG",
             "POST /predict por red interna"],
            ["Base de datos", "Expedientes, estudios, predicciones, recetas y bitácora", "SQL"],
            ["Almacén de imágenes", "Fotografías de los ECG", "Volumen de disco o Blob Storage"],
        ],
        widths=[2.6, 5.4, 3.4],
    )

    h2("1.4 Por qué el análisis vive en un servicio aparte")
    para("La IA se separó del backend por dos razones prácticas. Usa un ecosistema distinto, "
         "Python con OpenCV y XGBoost, que no conviene mezclar con el servidor de la API. Y "
         "consume mucha CPU sólo cuando llega un estudio, así que interesa poder escalarla y "
         "apagarla por separado.")
    para("La separación también acota el riesgo. El microservicio no guarda nada: recibe una "
         "imagen y devuelve un JSON. Si falla, el estudio queda registrado con la imagen a salvo y "
         "la inferencia se reintenta más tarde.")


# =====================================================================
def _tecnologias():
    h1(2, "Tecnologías")

    h2("¿Qué son?")
    para("Son las herramientas, lenguajes, marcos de trabajo y plataformas con los que se "
         "construyó la aplicación. La selección se hizo en el Sprint 0 y se dejó registrada, "
         "porque cada elección condiciona el resto del proyecto.")

    h2("2.1 Herramientas por área")
    para("La tabla reúne lo que se usó en cada área del proyecto. La justificación de las "
         "elecciones que más condicionaron el desarrollo viene después.")
    table(
        ["Área", "Tecnología"],
        [
            ["Diseño de interfaces", "Figma (exportado a SVG)"],
            ["Frontend", "HTML, CSS y TypeScript"],
            ["Framework frontend", "React 18 + Vite"],
            ["Backend", "Node.js 20"],
            ["Framework backend", "Express"],
            ["Base de datos", "PostgreSQL 16"],
            ["Inteligencia artificial", "Python · FastAPI · XGBoost · OpenCV · neurokit2"],
            ["Contenedores", "Docker y Docker Compose"],
            ["Pruebas", "Vitest, supertest, Cucumber, pytest, Playwright"],
            ["Pruebas de API", "Postman y mocks generados del contrato OpenAPI"],
            ["Control de versiones", "Git y GitHub (con GitHub Actions)"],
            ["Nube", "Microsoft Azure"],
        ],
        widths=[4.2, 7.4],
    )
    image("diag-stack.png", 16.6, "Stack tecnológico por capa.")

    h2("2.2 Justificación de las elecciones principales")
    para("**React.** Se eligió React para la interfaz del médico porque permite organizar la "
         "pantalla en componentes reutilizables. La vista de un estudio combina la imagen del ECG, "
         "los recuadros de anomalías, las barras de confianza y los controles de validación; "
         "resolverla con componentes independientes simplificó su construcción y sus pruebas.")
    para("**Node.js y Express.** El backend se construyó en Node porque permitió usar TypeScript "
         "en el servidor y en los dos clientes. Con un equipo de tres personas, compartir lenguaje "
         "y tipos entre frontend y backend redujo el costo de cambiar de contexto. Node 20 incluye "
         "además fetch y FormData nativos, lo que hizo directo el reenvío de la imagen al servicio "
         "de IA sin añadir dependencias.")
    para("**PostgreSQL.** Los datos del proyecto son estructurados y relacionados entre sí: un "
         "médico atiende a varios pacientes, cada paciente acumula estudios y cada estudio tiene "
         "una predicción y una validación. PostgreSQL sostiene esas relaciones con claves foráneas "
         "y admite además columnas JSONB para la salida de la IA, que es variable por naturaleza.")
    para("**Python para la IA.** El análisis de la imagen exige visión por computadora y "
         "aprendizaje automático. Python concentra las bibliotecas maduras de ambos campos: "
         "OpenCV para procesar la fotografía, neurokit2 para las medidas clínicas y XGBoost para "
         "clasificar.")
    para("**Docker.** Cada componente se empaqueta como imagen. El mismo artefacto que se prueba "
         "en local corre en la nube, y el entorno completo se levanta con un solo comando.")

    h2("2.3 Decisiones que conviene explicar")
    para("El plan inicial contemplaba Laravel para el backend. Se cambió a Node por disponibilidad "
         "del entorno y por homogeneidad de lenguaje con los clientes. Como la integración se hace "
         "contra un contrato OpenAPI, la decisión quedó reversible: otra implementación que respete "
         "el mismo contrato puede sustituir al backend sin tocar el frontend ni la IA.")
    para("Para el clasificador se comparó XGBoost con otras cinco familias de aprendizaje "
         "automático y se descartó el aprendizaje profundo. La comparación y sus gráficas están en "
         "el Anexo A.")


# =====================================================================
def _base_de_datos():
    h1(3, "Base de datos")

    h2("¿Qué es?")
    para("La base de datos almacena, organiza y permite consultar la información de la "
         "aplicación. En CardioDetect guarda las cuentas de acceso, los expedientes de los "
         "pacientes, los estudios de ECG, las predicciones de la IA, las validaciones del médico, "
         "las recetas emitidas y la bitácora de auditoría.")
    para("Las fotografías de los ECG no se guardan en la base. Son binarios pesados y viven en un "
         "almacén de objetos; la base sólo conserva la referencia. Así la base se mantiene ligera "
         "y barata de respaldar.")

    h2("3.1 Entidades y atributos")
    para("El modelo se congeló en el Sprint 0. Estas son las entidades principales con sus "
         "atributos más relevantes.")
    table(
        ["Entidad", "Atributos principales"],
        [
            ["**usuarios**", "id · rol · nombre · correo · hash de contraseña · hash de firma"],
            ["**pacientes**", "id · doctor_id · user_id · nombre · num. expediente · edad · sexo · "
                              "antecedentes · alergias"],
            ["**estudios**", "id · patient_id · url de imagen · clave de imagen · estado · fecha"],
            ["**predicciones**", "id · study_id · versión del modelo · clase · confianza · "
                                 "anomalías · señales · calidad"],
            ["**validaciones**", "id · study_id · doctor_id · acción · clase final · nota · fecha"],
            ["**recetas**", "id · patient_id · doctor_id · study_id · estado · fecha de firma"],
            ["**receta_items**", "id · prescription_id · clave de medicamento · dosis · "
                                 "frecuencia · vía · duración"],
            ["**catalogo_medicamentos**", "clave · nombre · presentación"],
            ["**bitacora**", "id · actor · acción · entidad · fecha"],
        ],
        widths=[3.2, 8.4],
    )

    h2("3.2 Relaciones entre las tablas")
    para("Las cardinalidades reflejan el trabajo clínico. Un médico atiende a muchos pacientes. Un "
         "paciente acumula muchos estudios. Cada estudio tiene como mucho una predicción y una "
         "validación.")
    flujo([
        ("USUARIO (médico)", "1"),
        ("PACIENTE", "N pacientes por médico · 1 paciente"),
        ("ESTUDIO", "N estudios por paciente · 1 estudio"),
        ("PREDICCIÓN y VALIDACIÓN", "1 a 1 con el estudio"),
    ], titulo="Cardinalidades principales")
    table(
        ["Relación", "Cardinalidad", "Regla"],
        [
            ["usuarios → pacientes", "1 – N", "pacientes.doctor_id resuelve el control de acceso"],
            ["usuarios → pacientes", "1 – 1", "user_id vincula la cuenta del paciente, si la tiene"],
            ["pacientes → estudios", "1 – N", "al borrar el paciente se borran sus estudios"],
            ["estudios → predicciones", "1 – 1", "study_id es único en predicciones"],
            ["estudios → validaciones", "1 – 1", "study_id es único en validaciones"],
            ["recetas → receta_items", "1 – N", "cada ítem referencia el catálogo oficial"],
        ],
        widths=[3.2, 2.0, 6.4],
    )
    image("diag-erd.png", 16.6, "Diagrama entidad-relación de CardioDetect.")

    h2("3.3 Diccionario de datos")
    para("El diccionario documenta los campos que condicionan la lógica del sistema.")
    table(
        ["Campo", "Tipo", "Descripción"],
        [
            ["usuarios.rol", "ENUM", "patient o doctor; determina qué rutas puede usar"],
            ["usuarios.correo", "CITEXT", "único e insensible a mayúsculas"],
            ["usuarios.hash_firma", "TEXT", "segunda credencial, sólo para médicos (NOM-024)"],
            ["pacientes.doctor_id", "UUID", "médico responsable; base del aislamiento de datos"],
            ["pacientes.num_expediente", "TEXT", "único, formato EXP-000000"],
            ["pacientes.edad", "INT", "restringido a 0–149 por CHECK"],
            ["estudios.estado", "ENUM", "procesando, prediagnosticado, validado, no_procesado"],
            ["estudios.clave_imagen", "TEXT", "referencia en el almacén de objetos"],
            ["predicciones.clase", "ENUM", "MI, HB, PMI o Normal"],
            ["predicciones.confianza", "JSONB", "probabilidad de las cuatro clases"],
            ["predicciones.anomalias", "JSONB", "derivación, etiqueta, z-score y recuadro"],
            ["validaciones.accion", "ENUM", "authorize, deny o correct"],
            ["recetas.estado", "ENUM", "draft o signed"],
            ["receta_items.clave_medicamento", "TEXT", "clave del Cuadro Básico; sin texto libre"],
        ],
        widths=[3.6, 1.8, 6.2],
    )

    h2("3.4 Script de creación")
    para("El backend aplica el esquema al arrancar. El script es idempotente, de modo que "
         "ejecutarlo dos veces no rompe nada. Estas son las tablas centrales del modelo.")
    code('''CREATE TYPE user_role    AS ENUM ('patient', 'doctor');
CREATE TYPE ecg_class    AS ENUM ('MI', 'HB', 'PMI', 'Normal');
CREATE TYPE study_status AS ENUM ('procesando', 'prediagnosticado', 'validado', 'no_procesado');

CREATE TABLE users (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role                    user_role   NOT NULL,
    full_name               TEXT        NOT NULL,
    email                   CITEXT      NOT NULL UNIQUE,
    password_hash           TEXT        NOT NULL,
    signature_password_hash TEXT,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE patients (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    doctor_id     UUID REFERENCES users(id) ON DELETE SET NULL,
    user_id       UUID UNIQUE REFERENCES users(id) ON DELETE SET NULL,
    full_name     TEXT NOT NULL,
    record_number TEXT NOT NULL UNIQUE,
    age           INT  CHECK (age >= 0 AND age < 150),
    sex           CHAR(1) CHECK (sex IN ('M', 'F')),
    background    JSONB NOT NULL DEFAULT '[]',
    allergies     JSONB NOT NULL DEFAULT '[]'
);
CREATE INDEX idx_patients_doctor ON patients(doctor_id);

CREATE TABLE studies (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    image_key  TEXT,
    status     study_status NOT NULL DEFAULT 'procesando',
    created_at TIMESTAMPTZ  NOT NULL DEFAULT now()
);
CREATE INDEX idx_studies_patient ON studies(patient_id, created_at DESC);

CREATE TABLE predictions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    study_id        UUID NOT NULL UNIQUE REFERENCES studies(id) ON DELETE CASCADE,
    model_version   TEXT NOT NULL,
    predicted_class ecg_class NOT NULL,
    confidence      JSONB NOT NULL,
    anomalies       JSONB NOT NULL DEFAULT '[]'
);''')
    para("La bitácora se declaró como tabla de sólo inserción. No se actualiza ni se borra, "
         "porque su valor está en poder reconstruir qué ocurrió y cuándo.")
    code('''CREATE TABLE audit_log (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor      TEXT NOT NULL,
    action     TEXT NOT NULL,      -- login, validate, prescription_signed...
    entity     TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_audit_actor ON audit_log(actor, created_at DESC);''')

    h2("3.5 Pasos que siguió el equipo")
    para("El modelo no se dibujó de una vez. Se construyó siguiendo el orden clásico, y cada paso "
         "dejó un artefacto revisable.")
    numbered([
        "Se identificó la información necesaria a partir del flujo clínico: quién sube un ECG, "
        "quién lo valida y qué queda registrado.",
        "Se definieron las entidades, separando la cuenta de acceso del expediente clínico.",
        "Se fijaron los atributos y sus tipos, usando enumerados para los dominios cerrados.",
        "Se eligieron las claves primarias. Las entidades de negocio usan UUID para evitar que "
        "los identificadores sean adivinables.",
        "Se establecieron las claves foráneas y su comportamiento al borrar.",
        "Se dibujó el diagrama entidad-relación y se contrastó con los diseños de pantalla.",
        "Se implementó el esquema en PostgreSQL y se verificó con el flujo completo.",
    ])


# =====================================================================
def _api():
    h1(4, "API")

    h2("¿Qué es?")
    para("La API es la interfaz que permite que las partes del sistema se comuniquen. El frontend "
         "envía una solicitud HTTP, la API la recibe, el backend la procesa y devuelve una "
         "respuesta. Los clientes no conocen la base de datos ni el servicio de IA: sólo conocen "
         "la API.")
    para("El contrato se especificó en OpenAPI 3.0.3 y se congeló antes de programar. Eso permitió "
         "que el frontend avanzara contra respuestas simuladas mientras el backend se construía.")
    image("diag-api.png", 16.6, "Mapa de la API: endpoints por dominio y códigos de respuesta.")

    h2("4.1 Endpoints")
    para("Las rutas se agrupan por dominio. Todas exigen un token salvo el inicio de sesión.")
    table(
        ["Método", "Endpoint", "Acción"],
        [
            ["POST", "/api/auth/login", "Iniciar sesión y obtener el token"],
            ["POST", "/api/auth/refresh", "Renovar el token de acceso"],
            ["POST", "/api/auth/logout", "Cerrar la sesión"],
            ["GET", "/api/me", "Perfil del usuario autenticado"],
            ["GET", "/api/patients", "Listar los pacientes del médico"],
            ["GET", "/api/patients/{id}", "Consultar un expediente"],
            ["POST", "/api/studies", "Subir un ECG y crear el estudio"],
            ["GET", "/api/studies/{id}", "Consultar un estudio con su predicción"],
            ["GET", "/api/studies/{id}/image", "Descargar la imagen del ECG"],
            ["POST", "/api/studies/{id}/validate", "Registrar la validación médica"],
            ["GET", "/api/medications", "Consultar el catálogo de medicamentos"],
            ["POST", "/api/prescriptions", "Crear una receta"],
            ["POST", "/api/prescriptions/{id}/sign", "Firmar y emitir la receta"],
            ["GET", "/api/health", "Estado del servicio y de la IA"],
        ],
        widths=[1.5, 5.0, 5.1],
        mono_cols=(1,),
    )

    h2("4.2 Ejemplo de solicitud y respuesta")
    para("El frontend pide el detalle de un estudio con una solicitud autenticada.")
    code('''GET /api/studies/969a3832-174a-4867-b8c1-ce618f59692e
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...''')
    para("La API responde con el estudio, la predicción de la IA y la validación si ya existe.")
    code('''{
  "id": "969a3832-174a-4867-b8c1-ce618f59692e",
  "patient_id": "ea7d9e80-b65f-4db7-a27e-2797aeca90c6",
  "status": "validado",
  "image_url": "/api/studies/969a3832.../image?t=eyJhbGciOi...",
  "prediction": {
    "model_version": "1.0.0",
    "predicted_class": "MI",
    "confidence": { "MI": 0.9227, "PMI": 0.056, "Normal": 0.0131, "HB": 0.0082 },
    "anomalies": [
      { "lead": "V4", "label": "Desnivel ST", "z": -3.13, "bbox": [1627, 283, 549, 327] }
    ]
  },
  "validation": {
    "action": "authorize",
    "final_class": "MI",
    "validated_at": "2026-09-06T19:24:02.512Z"
  }
}''')

    h2("4.3 Códigos de respuesta")
    para("Cada código tiene un significado acordado, de modo que el cliente pueda reaccionar sin "
         "interpretar el texto del mensaje.")
    table(
        ["Código", "Situación", "Qué hace el cliente"],
        [
            ["200 / 201", "Operación correcta", "Muestra el resultado"],
            ["401", "Sin sesión o token vencido", "Redirige al inicio de sesión"],
            ["403", "Autenticado pero sin permiso", "Muestra acceso denegado"],
            ["404", "El recurso no existe", "Muestra el estado vacío"],
            ["413", "Imagen mayor de 15 MB", "Pide una imagen más ligera"],
            ["415", "Formato de imagen no admitido", "Indica los formatos válidos"],
            ["422", "Datos inválidos o la imagen no es un ECG", "Señala el campo o la causa"],
            ["503", "El servicio de IA no responde", "Deja el estudio para reintentar"],
        ],
        widths=[1.6, 5.0, 5.0],
    )

    h2("4.4 Contrato con el microservicio de IA")
    para("El backend consume la IA por una red interna y se autentica con una clave de servicio. "
         "El servicio recibe la imagen como multipart y devuelve la clase, la confianza de las "
         "cuatro clases, las anomalías localizadas y un bloque de calidad de señal.")
    code('''POST /predict            (multipart/form-data)
X-Service-Key: <clave de servicio>
  image=<archivo.jpg>

200 OK
{
  "model_version": "1.0.0",
  "predicted_class": "MI",
  "confidence": { "MI": 0.9227, "HB": 0.0082, "PMI": 0.056, "Normal": 0.0131 },
  "anomalies": [ { "lead": "V4", "label": "Desnivel ST", "z": -3.13, "bbox": [...] } ],
  "quality": { "is_ecg": true, "n_valid_leads": 13, "median_ptp_mV": 1.16 },
  "processing_ms": 438
}''')
    para("Cuando la imagen no es un electrocardiograma plausible, el servicio responde 422 en "
         "lugar de emitir una predicción sin fundamento. El detalle explica la causa.")
    code('''422 Unprocessable Entity
{
  "error": "signal_not_detected",
  "message": "La imagen no parece ser un ECG valido.",
  "detail": "few_valid_leads, low_signal_amplitude"
}''')


# =====================================================================
def _backend():
    h1(5, "Backend")

    h2("¿Qué es?")
    para("El backend es la parte que trabaja detrás de la interfaz. Recibe las solicitudes, aplica "
         "las reglas del sistema, consulta la base de datos, valida la información, gestiona a los "
         "usuarios y genera las respuestas. En CardioDetect también coordina al servicio de IA y "
         "escribe la bitácora de auditoría.")
    para("Es además la única frontera de confianza. Ningún cliente accede por su cuenta a la base "
         "de datos, al almacén de imágenes ni al microservicio de IA.")

    h2("5.1 Estructura de módulos")
    para("El código se organizó por responsabilidad, de modo que cada archivo tenga un motivo "
         "claro para cambiar.")
    table(
        ["Módulo", "Responsabilidad"],
        [
            ["**routes/**", "Endpoints por dominio: auth, me, patients, studies, medications, prescriptions"],
            ["**middleware/**", "Comprobación del token y control de acceso por rol"],
            ["**auth/**", "Emisión y verificación de JWT; hash de contraseñas con scrypt"],
            ["**services/iaClient**", "Cliente del microservicio de IA"],
            ["**services/storage**", "Guarda y recupera las imágenes de ECG"],
            ["**store/**", "Persistencia: implementación en memoria y en PostgreSQL"],
            ["**config.ts**", "Configuración por variables de entorno"],
            ["**configCheck.ts**", "Impide arrancar en producción con valores inseguros"],
        ],
        widths=[3.2, 8.4],
    )
    image("diag-backend.png", 16.6,
          "Módulos del backend, ciclo de vida de una petición y dependencias externas.")

    h2("5.2 Ciclo de una petición")
    para("Toda petición atraviesa las mismas etapas. El orden importa: no se gasta esfuerzo "
         "validando el cuerpo de una solicitud que ni siquiera está autorizada.")
    flujo([
        ("1 · Petición", "HTTPS con el token en la cabecera"),
        ("2 · Autenticación", "Token válido y del tipo correcto, o 401"),
        ("3 · Autorización", "El recurso pertenece a quien lo pide, o 403"),
        ("4 · Validación", "Esquema del cuerpo con zod, o 422"),
        ("5 · Lógica de dominio", "Persistencia y llamada a la IA"),
        ("6 · Auditoría", "Registro de la acción"),
        ("7 · Respuesta", "Resultado en JSON"),
    ], titulo="Etapas de POST /api/studies")

    h2("5.3 Ejemplo en Node.js")
    para("El endpoint que crea un estudio concentra la orquestación. Comprueba la imagen, resuelve "
         "el paciente según el rol de quien sube, guarda el archivo y llama a la IA.")
    code('''studiesRouter.post("/studies", requireAuth, upload.single("image"), async (req, res) => {
  if (!req.file) return res.status(422).json({ message: "Falta la imagen (campo 'image')." });

  const contentType = (req.file.mimetype || "image/jpeg").toLowerCase();
  if (!ALLOWED_TYPES.includes(contentType))
    return res.status(415).json({ message: "Formato de imagen no soportado." });

  // La imagen se guarda ANTES de llamar a la IA: si la inferencia falla,
  // el trazado sigue disponible para revisarlo y reintentar.
  const imageKey = await imageStorage.save(req.file.buffer, contentType);

  const study = {
    id: randomUUID(), patient_id: patient.id, image_key: imageKey,
    status: "procesando", created_at: new Date().toISOString(),
  };
  await store.createStudy(study);

  const result = await predictEcg(req.file.buffer, req.file.originalname, contentType);
  if (result.ok) {
    await store.setStudyPrediction(study.id, result.prediction, "prediagnosticado");
    study.status = "prediagnosticado";
  } else {
    await store.setStudyPrediction(study.id, null, "no_procesado");
    study.status = "no_procesado";
  }
  await store.log(req.user.email, "study_created", `study:${study.id}`);
  res.status(201).json(serializeStudy(study));
});''')

    h2("5.4 Persistencia intercambiable")
    para("La persistencia se abstrajo tras una interfaz. Existen dos implementaciones: una en "
         "memoria, que sirve para el desarrollo y las pruebas, y otra sobre PostgreSQL, que se "
         "activa cuando hay una cadena de conexión configurada.")
    code('''export let store: Store = new MemoryStore();   // por defecto, sin base de datos

export async function initStore(): Promise<Store> {
  if (config.databaseUrl) {
    const pgStore = new PostgresStore(config.databaseUrl);
    await pgStore.init();          // aplica el esquema y siembra si está vacía
    store = pgStore;
  }
  return store;
}''')
    para("El servidor prepara el almacén antes de aceptar tráfico. Si la base no responde o el "
         "esquema falla, el proceso no arranca. Un despliegue que falla de forma visible es "
         "preferible a uno que atiende peticiones a medias.")

    h2("5.5 Seguridad de la configuración")
    para("Los valores por defecto del backend permiten levantarlo en local sin ceremonia, pero "
         "varios son peligrosos si el servicio se publica. Se añadió una comprobación que, en "
         "producción, impide arrancar con el secreto de desarrollo, sin orígenes CORS declarados, "
         "sin clave para la IA o con las credenciales de demostración.")
    code('''$ NODE_ENV=production node dist/server.js

Error: Configuración insegura para producción:
  - JWT_SECRET: usa el valor de desarrollo, que es público
  - CORS_ORIGINS: sin definir: cualquier origen puede llamar a la API
  - IA_SERVICE_KEY: sin definir: la IA quedaría sin autenticación
  - DATABASE_URL: sin definir: se usaría el almacén en memoria
  - SPECIAL_USER_PASSWORD: sigue siendo la credencial de demostración''')
