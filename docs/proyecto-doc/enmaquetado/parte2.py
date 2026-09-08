# -*- coding: utf-8 -*-
"""PARTE II — Desarrollo: frontend, integración, autenticación, CRUD, validaciones y pruebas."""
from docxlib import parte, h1, h2, para, bullets, numbered, code, image, table, flujo, page_break


def build():
    parte("II", "Desarrollo del sistema",
          "El desarrollo es la implementación práctica de lo que se diseñó en la primera parte: "
          "las pantallas con las que trabaja el médico, su conexión con el servidor, el control de "
          "acceso, las operaciones sobre la información y las comprobaciones que la protegen.")

    _frontend()
    page_break()
    _integracion()
    page_break()
    _autenticacion()
    page_break()
    _crud()
    page_break()
    _validaciones()
    page_break()
    _pruebas()


# =====================================================================
def _frontend():
    h1(6, "Frontend")

    h2("¿Qué es?")
    para("El frontend es la parte visible con la que interactúa el usuario: botones, formularios, "
         "menús, tablas, pantallas, colores y tipografía. En CardioDetect son dos superficies. La "
         "plataforma web es la herramienta de trabajo del médico. La app móvil es el punto de "
         "contacto del paciente.")

    h2("6.1 Wireframes y diseño de interfaces")
    para("El enmaquetado fue la primera línea de trabajo del proyecto. Antes de programar se "
         "diseñaron todas las pantallas en formato vectorial: 22 para la web y 25 para el móvil. "
         "Cada una se dibujó en sus cuatro estados, no sólo en el ideal.")
    table(
        ["Estado", "Cuándo aparece", "Qué comunica"],
        [
            ["Normal", "Los datos llegaron correctamente", "El contenido listo para operar"],
            ["Cargando", "Mientras se espera la respuesta de la IA", "Progreso, para no parecer bloqueo"],
            ["Vacío", "Todavía no hay estudios ni pacientes", "Qué es la pantalla y cómo empezar"],
            ["Error", "Falla de red o imagen inválida", "Qué ocurrió y cómo recuperarse"],
        ],
        widths=[2.0, 4.6, 5.0],
    )
    para("Diseñar los cuatro estados por adelantado evitó improvisar la interfaz cuando algo sale "
         "mal, que es justo cuando la experiencia suele romperse.")

    h2("6.2 Navegación")
    para("La navegación se organizó por rol. El médico entra al panel, abre un paciente, revisa un "
         "estudio y emite la receta. El paciente sigue un recorrido lineal: capturar el ECG, "
         "subirlo y consultar el resultado.")
    image("diag-navegacion.png", 16.6, "Mapa de navegación de la web y del móvil.")

    h2("6.3 Pantallas de la plataforma web")
    para("El acceso presenta el propósito del producto y el formulario de entrada.")
    image("fe-login.png", 15.0, "Pantalla de acceso del especialista.")
    para("El panel resume la actividad clínica con indicadores y la lista de pacientes recientes, "
         "cada uno con su último resultado etiquetado por color.")
    image("fe-dashboard.png", 15.5, "Panel de triaje del médico.")
    para("El expediente muestra la ficha del paciente, sus antecedentes y el historial de "
         "estudios, y desde ahí se sube un ECG nuevo.")
    image("fe-expediente.png", 15.5, "Expediente del paciente con su historial.")
    para("La pantalla de estudio concentra el trabajo clínico. Sobre la imagen del ECG se dibujan "
         "los recuadros de las anomalías detectadas. A la derecha aparecen la clase predicha, la "
         "confianza de cada una de las cuatro clases y los tres botones de decisión.")
    image("fe-estudio.png", 16.0,
          "Estudio con IA: trazado, anomalías, confianza por clase y validación médica.")

    h2("6.4 Pantallas de la app móvil")
    para("El paciente ve una versión reducida y lineal. La app le muestra su estado, sus estudios "
         "y sus recetas, y le acompaña mientras la IA analiza la fotografía recién subida.")
    image("mob-inicio.png", 5.4, "Móvil — inicio del paciente.")
    image("mob-estudios.png", 5.4, "Móvil — listado de estudios.")
    image("mob-analizando.png", 5.4, "Móvil — estado de análisis en curso.")

    h2("6.5 Componentes")
    para("La interfaz se apoya en componentes pequeños y reutilizables. ClassBadge traduce la "
         "clase técnica a una etiqueta legible con su color. SignalChart dibuja la señal "
         "digitalizada en SVG, sin bibliotecas de gráficas.")
    code('''export function ClassBadge({ cls }) {
  const LABELS = { MI: "Infarto (MI)", HB: "Latido anormal",
                   PMI: "Historial MI", Normal: "Normal" };
  return <span className={`badge badge-${cls}`}>{LABELS[cls] ?? cls}</span>;
}''')
    para("Los recuadros de anomalía se posicionan en porcentaje sobre la imagen, a partir del "
         "rectángulo que devuelve la IA. Así siguen alineados aunque la imagen se escale en "
         "pantalla.")
    code('''{imgSize && anomalies.map((a, i) => a.bbox && (
  <div key={i} style={{
    position: "absolute",
    left:   `${(a.bbox[0] / imgSize.w) * 100}%`,
    top:    `${(a.bbox[1] / imgSize.h) * 100}%`,
    width:  `${(a.bbox[2] / imgSize.w) * 100}%`,
    height: `${(a.bbox[3] / imgSize.h) * 100}%`,
    border: "2px solid var(--red)",
  }}>{a.lead} · {a.label}</div>
))}''')

    h2("6.6 Formularios")
    para("Los formularios del proyecto son pocos y directos: acceso, subida de ECG, validación y "
         "receta. Todos avisan del progreso, bloquean el botón mientras envían y muestran el error "
         "junto al campo que lo provoca.")
    code('''async function submit(e) {
  e.preventDefault();
  setError(""); setBusy(true);
  try {
    await login(email, password);
    nav("/");
  } catch (err) {
    setError(err.status === 401 ? "Correo o contraseña incorrectos."
                                : "No se pudo iniciar sesión.");
  } finally { setBusy(false); }
}''')

    h2("6.7 Diseño responsivo y sistema de diseño")
    para("La paleta, la tipografía, los radios y las sombras se extrajeron de los diseños y viven "
         "en un archivo de variables CSS. El color codifica gravedad clínica: rojo para infarto, "
         "verde para normal, ámbar para los casos intermedios.")
    code(''':root {
  --navy: #14233A;  --blue: #2F6BED;  --green: #16A34A;
  --red: #E5484D;   --amber: #F59E0B; --bg: #F3F6FB;
  --radius: 12px;
}
.badge-MI     { background: var(--red-soft);   color: var(--red); }
.badge-Normal { background: var(--green-soft); color: var(--green); }''')
    para("La gravedad nunca se comunica sólo con color. Cada etiqueta lleva texto, para que la "
         "lectura no dependa de la percepción cromática.")


# =====================================================================
def _integracion():
    h1(7, "Integración")

    h2("¿Qué es?")
    para("La integración consiste en conectar las partes del sistema. El frontend envía una "
         "solicitud HTTP, la API la recibe, el backend la procesa y la base de datos guarda el "
         "resultado. En CardioDetect hay un salto más: el backend llama al microservicio de IA.")
    image("diag-integracion.png", 16.6,
          "Mapa de integración: los clientes hablan sólo con la API, que orquesta datos e IA.")

    h2("7.1 Integración del frontend con la API")
    para("Toda la comunicación del frontend pasa por un cliente único. Ese cliente adjunta el "
         "token, arma el cuerpo de la solicitud y convierte los errores HTTP en excepciones con "
         "su código, de modo que cada pantalla pueda reaccionar de forma distinta a un 401 y a un "
         "422.")
    code('''async function req(method, path, body, isForm = false) {
  const headers = {};
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;

  let payload;
  if (isForm) payload = body;                       // FormData: subida del ECG
  else if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  const res = await fetch(`/api${path}`, { method, headers, body: payload });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new ApiError(res.status, data.message ?? "Error de red");
  return data;
}''')
    para("Cuando el médico pulsa el botón de subir, el frontend arma un FormData con la imagen y "
         "el paciente, y deja que el backend haga el resto.")
    code('''createStudy: (patientId, file) => {
  const fd = new FormData();
  fd.append("patient_id", patientId);
  fd.append("image", file);
  return req("POST", "/studies", fd, true);
},''')

    h2("7.2 El proxy de desarrollo")
    para("En desarrollo el frontend corre en el puerto 5173 y el backend en el 4000. Son orígenes "
         "distintos, así que el navegador bloquearía las peticiones. En lugar de relajar la "
         "seguridad se configuró el proxy del servidor de desarrollo, que reenvía las rutas al "
         "backend. Para el navegador todo procede del mismo origen.")
    code('''// vite.config.ts
server: {
  port: 5173,
  proxy: {
    "/api":     { target: "http://localhost:4000", changeOrigin: true },
    "/samples": { target: "http://localhost:4000", changeOrigin: true },
  },
}''')

    h2("7.3 Integración del backend con la IA")
    para("El backend reenvía la imagen al microservicio como multipart y adjunta la clave de "
         "servicio. El cliente distingue con cuidado dos situaciones que se confunden con "
         "facilidad: que la IA no responda y que la IA rechace la imagen.")
    code('''export async function predictEcg(buffer, filename, contentType) {
  const form = new FormData();
  form.append("image", new Blob([buffer], { type: contentType }), filename);
  const headers = {};
  if (config.iaServiceKey) headers["X-Service-Key"] = config.iaServiceKey;

  let res;
  try {
    res = await fetch(`${config.iaUrl}/predict`, { method: "POST", body: form, headers });
  } catch (e) {
    return { ok: false, status: 503, error: "ia_unreachable" };   // la IA no responde
  }
  const body = await res.json().catch(() => ({}));
  if (!res.ok) return { ok: false, status: res.status, error: body.error };  // la rechazó
  return { ok: true, prediction: body };
}''')

    h2("7.4 Errores que cruzan de un componente a otro")
    para("Un error nacido en la IA tiene que llegar al médico como un mensaje accionable. La "
         "correspondencia se fijó de antemano.")
    table(
        ["Origen", "Código", "Qué ve el usuario"],
        [
            ["La IA determina que la imagen no es un ECG", "422", "Pantalla de imagen no válida con las causas"],
            ["La IA no responde", "503", "Aviso de que no se pudo procesar; el estudio queda para reintentar"],
            ["Token ausente o vencido", "401", "Vuelta al inicio de sesión"],
            ["Recurso de otro médico", "403", "Acceso denegado"],
            ["Datos del formulario incorrectos", "422", "Mensaje junto al campo"],
        ],
        widths=[4.6, 1.4, 5.6],
    )

    h2("7.5 Entorno integrado")
    para("El sistema completo se levanta en local con Docker Compose. El orden de arranque se "
         "controla con una comprobación de salud: el backend no arranca hasta que la IA responde, "
         "y ambos esperan a la base de datos.")
    code('''services:
  db:
    image: postgres:16-alpine
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U cardio -d cardiodetect"]
  ia:
    build: { context: ../ai }
    ports: ["8000:8000"]
  backend:
    environment:
      - DATABASE_URL=postgres://cardio:cardio@db:5432/cardiodetect
      - IA_URL=http://ia:8000
      - IMAGE_DIR=/data/uploads
    depends_on:
      ia: { condition: service_healthy }
      db: { condition: service_healthy }
  frontend:
    ports: ["5173:80"]''')
    para("El backend expone además su propio estado y el de la IA en un mismo punto, lo que "
         "permite comprobar de un vistazo si la cadena está completa.")
    code('''GET /health   ->   { "status": "ok", "ia_connected": true }''')


# =====================================================================
def _autenticacion():
    h1(8, "Autenticación")

    h2("¿Qué es?")
    para("La autenticación comprueba quién es el usuario. El sistema pide un correo y una "
         "contraseña, el backend verifica que la cuenta exista y que la contraseña sea correcta, y "
         "si todo encaja emite un token. Ese token identifica al usuario en las solicitudes "
         "siguientes.")
    flujo([
        ("Usuario", "Introduce correo y contraseña"),
        ("Backend", "Comprueba que la cuenta exista"),
        ("Backend", "Verifica la contraseña contra su hash"),
        ("Token", "Se emite un JWT de acceso y uno de refresco"),
        ("Acceso permitido", "El token viaja en cada solicitud posterior"),
    ], titulo="Inicio de sesión")

    h2("8.1 Rutas de autenticación")
    para("El acceso se resuelve con cuatro rutas. Sólo la primera es pública; las demás exigen "
         "un token válido.")
    table(
        ["Método", "Endpoint", "Acción"],
        [
            ["POST", "/api/auth/login", "Verifica credenciales y devuelve los tokens"],
            ["POST", "/api/auth/refresh", "Renueva el acceso sin volver a pedir la contraseña"],
            ["POST", "/api/auth/logout", "Cierra la sesión"],
            ["GET", "/api/me", "Devuelve el perfil del usuario autenticado"],
        ],
        widths=[1.5, 4.6, 5.5],
        mono_cols=(1,),
    )

    h2("8.2 Respuesta del inicio de sesión")
    para("Si las credenciales son correctas, la API responde con el token y el perfil público. El "
         "hash de la contraseña nunca sale del servidor.")
    code('''{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "expires_in": 900,
  "user": { "id": "...", "role": "doctor", "full_name": "Dr. ...", "email": "..." }
}''')

    h2("8.3 Cómo se guardan las contraseñas")
    para("Las contraseñas se derivan con scrypt y una sal aleatoria por usuario. La comparación se "
         "hace en tiempo constante, para que el tiempo de respuesta no filtre información sobre el "
         "acierto parcial.")
    code('''export function hashPassword(plain) {
  const salt = randomBytes(16).toString("hex");
  const derived = scryptSync(plain, salt, 64).toString("hex");
  return `${salt}:${derived}`;
}

export function verifyPassword(plain, stored) {
  const [salt, hash] = stored.split(":");
  const derived = scryptSync(plain, salt, 64);
  return timingSafeEqual(Buffer.from(hash, "hex"), derived);
}''')

    h2("8.4 Comprobación del token en cada petición")
    para("Un middleware valida el token antes de que la petición llegue a la lógica de negocio. "
         "Rechaza los tokens ausentes, vencidos o de tipo equivocado, para que un token de "
         "refresco no sirva como token de acceso.")
    code('''export async function requireAuth(req, res, next) {
  const header = req.header("authorization") ?? "";
  const token = header.startsWith("Bearer ") ? header.slice(7) : null;
  if (!token) return res.status(401).json({ message: "No autenticado." });
  try {
    const payload = verify(token);
    if (payload.type !== "access") throw new Error("tipo de token incorrecto");
    const user = await store.findUserById(payload.sub);
    if (!user) return res.status(401).json({ message: "Usuario no encontrado." });
    req.user = user;
    next();
  } catch {
    return res.status(401).json({ message: "Token inválido o expirado." });
  }
}''')
    para("La sesión dura poco por diseño. El token de acceso vive quince minutos y el de refresco "
         "una semana, de modo que un token filtrado sirva durante una ventana corta.")

    h2("8.5 Autorización por rol")
    para("Autenticar no basta. El sistema comprueba además que el recurso pertenezca a quien lo "
         "pide. Un médico sólo alcanza a sus pacientes; un paciente sólo alcanza lo suyo.")
    table(
        ["Operación", "Paciente", "Médico"],
        [
            ["Ver la lista de pacientes", "No", "Sólo los suyos"],
            ["Subir un estudio", "Sí, a su expediente", "Sí, a sus pacientes"],
            ["Ver un estudio", "Sólo el propio", "Sólo de sus pacientes"],
            ["Validar un estudio", "No", "Sí"],
            ["Crear y firmar recetas", "No", "Sí"],
        ],
        widths=[5.0, 3.2, 3.4],
    )

    h2("8.6 Firma de recetas")
    para("La firma de una receta exige una segunda credencial, distinta de la de acceso. Sin ella "
         "la receta permanece en borrador. La separación responde a la NOM-024: el acto de firmar "
         "tiene que ser deliberado y atribuible.")
    image("fe-firma.png", 14.5, "Modal de firma electrónica de la receta.")

    h2("8.7 Modelo objetivo de identidad")
    para("El sistema desplegado emite sus propios tokens, lo que bastó para construir y verificar "
         "el flujo. El modelo aprobado para producción delega el inicio de sesión en Azure Entra "
         "External ID con segundo factor obligatorio, y sustituye la contraseña de firma por un "
         "código temporal de una app autenticadora. En ese escenario el backend deja de emitir "
         "tokens y pasa a validarlos.")
    image("diag-seguridad.png", 16.0,
          "Modelo de autenticación y firma: acceso, firma reforzada y verificación de cédula.")


# =====================================================================
def _crud():
    h1(9, "CRUD")

    h2("¿Qué es?")
    para("CRUD reúne las cuatro operaciones básicas sobre la información: crear, consultar, "
         "actualizar y eliminar.")
    table(
        ["Letra", "Acción", "Ejemplo en CardioDetect"],
        [
            ["C", "Create", "Subir un ECG y crear el estudio"],
            ["R", "Read", "Consultar el expediente y sus estudios"],
            ["U", "Update", "Registrar la validación del médico"],
            ["D", "Delete", "Restringido: la historia clínica no se borra"],
        ],
        widths=[1.2, 2.0, 8.4],
    )
    para("La cuarta operación merece explicación. En un sistema clínico no se elimina un estudio "
         "ni una validación, porque eso destruiría la historia del paciente y rompería la "
         "auditoría. El borrado quedó fuera de las operaciones de usuario.")

    h2("9.1 Endpoints CRUD")
    para("Estas son las rutas que implementan las operaciones sobre las dos entidades que el "
         "médico manipula a diario: los estudios y las recetas.")
    table(
        ["Operación", "Método y ruta", "Efecto"],
        [
            ["Crear", "POST /api/studies", "Guarda la imagen, crea el estudio y llama a la IA"],
            ["Consultar lista", "GET /api/patients", "Pacientes del médico autenticado"],
            ["Consultar uno", "GET /api/studies/{id}", "Estudio con predicción y validación"],
            ["Actualizar", "POST /api/studies/{id}/validate", "Registra la decisión y cambia el estado"],
            ["Crear", "POST /api/prescriptions", "Receta en borrador"],
            ["Actualizar", "POST /api/prescriptions/{id}/sign", "Pasa la receta a firmada"],
        ],
        widths=[2.2, 4.8, 4.6],
        mono_cols=(1,),
    )

    h2("9.2 Crear")
    para("El médico abre el expediente, elige la fotografía del ECG y confirma. El sistema guarda "
         "la imagen, crea el estudio en estado de proceso y pide el análisis. Cuando la IA "
         "responde, el estudio pasa a prediagnosticado.")
    image("fe-expediente.png", 15.0, "Crear: subida de un ECG desde el expediente.")

    h2("9.3 Consultar")
    para("La consulta alimenta dos vistas. El panel muestra los pacientes recientes con su último "
         "resultado. La lista de pacientes añade una búsqueda que espera una pausa antes de "
         "consultar, para no lanzar una petición por cada tecla.")
    code('''useEffect(() => {
  setLoading(true);
  const t = setTimeout(() => {
    api.patients(search).then((r) => setPatients(r.data)).finally(() => setLoading(false));
  }, 200);                       // espera 200 ms tras la última tecla
  return () => clearTimeout(t);
}, [search]);''')
    image("fe-pacientes.png", 15.5, "Consultar: lista de pacientes con búsqueda.")

    h2("9.4 Actualizar")
    para("La actualización central del sistema es la validación. El médico autoriza, deniega o "
         "corrige la clase, y el estudio cambia de estado. La predicción de la IA no se "
         "sobrescribe: se conserva junto a la decisión humana, de modo que después pueda "
         "compararse una con otra.")
    code('''const predicted = study.prediction?.predicted_class ?? "Normal";
const finalClass =
  action === "correct" ? corrected_class :
  action === "deny"    ? "Normal" : predicted;

await store.setStudyValidation(study.id, {
  id: randomUUID(), doctor_id: req.user.id, action,
  final_class: finalClass, note, validated_at: new Date().toISOString(),
});
await store.log(req.user.email, `validate:${action}`, `study:${study.id}`);''')

    h2("9.5 Estados en lugar de borrado")
    para("Las entidades del sistema avanzan por máquinas de estado acotadas. Un estudio recorre "
         "procesando, prediagnosticado y validado; si la IA falla queda como no procesado y se "
         "puede reintentar. Una receta pasa de borrador a firmada. Cada transición queda en la "
         "bitácora.")
    image("diag-estados.png", 16.0,
          "Ciclo de vida del estudio y de la receta; ninguna transición implica borrado.")

    h2("9.6 Integridad al eliminar")
    para("El borrado sí existe en la base de datos, pero como garantía de coherencia, no como "
         "acción cotidiana. Si algún día se elimina un paciente, sus estudios se borran en "
         "cascada; si se elimina un médico, sus pacientes quedan sin responsable en lugar de "
         "desaparecer.")
    code('''patient_id UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
doctor_id  UUID          REFERENCES users(id)    ON DELETE SET NULL,''')


# =====================================================================
def _validaciones():
    h1(10, "Validaciones")

    h2("¿Qué son?")
    para("Las validaciones comprueban que la información sea correcta antes de usarla. Se pueden "
         "hacer en el frontend, en el backend y en la base de datos. CardioDetect combina los tres "
         "niveles y añade un cuarto propio: la comprobación de que la imagen recibida sea "
         "realmente un electrocardiograma.")
    para("La repetición entre niveles es intencionada. La validación de la interfaz ayuda al "
         "usuario, pero cualquiera puede saltarse la pantalla y llamar a la API. La del servidor "
         "protege la lógica. La de la base de datos garantiza la integridad incluso si falla el "
         "código.")
    table(
        ["Nivel", "Qué comprueba", "Herramienta", "Respuesta"],
        [
            ["Frontend", "Campos obligatorios y formato", "HTML5 y React", "Mensaje junto al campo"],
            ["Backend", "Forma y tipos del cuerpo", "zod", "422 con el detalle"],
            ["Negocio", "Reglas clínicas y permisos", "Lógica de las rutas", "422 o 403"],
            ["Base de datos", "Integridad y dominios", "PostgreSQL", "Error de restricción"],
            ["Modelo de IA", "¿La imagen es un ECG?", "Compuerta de calidad", "422 con las causas"],
        ],
        widths=[2.0, 4.2, 2.8, 2.6],
    )

    h2("10.1 Validación en el frontend")
    para("El formulario marca los campos obligatorios, exige el formato de correo y bloquea el "
         "botón mientras envía. El mensaje de error se anuncia a los lectores de pantalla.")
    code('''<input id="email" className="input" type="email" required
       placeholder="doctor@hospital.mx"
       value={email} onChange={(e) => setEmail(e.target.value)} />

<button className="btn btn-primary" disabled={busy} type="submit">
  {busy ? "Ingresando…" : "Ingresar al panel"}
</button>

{error && <div className="alert alert-error" role="alert">{error}</div>}''')
    para("Ante credenciales incorrectas el mensaje no indica si falló el correo o la contraseña. "
         "Decirlo permitiría averiguar qué cuentas existen.")
    image("fe-login-error.png", 14.0, "Validación en la interfaz: error de credenciales.")

    h2("10.2 Validación en el backend")
    para("Cada cuerpo de petición se contrasta contra un esquema antes de tocar la lógica. El "
         "esquema declara los tipos, los campos obligatorios y los valores admitidos.")
    code('''const validateSchema = z.object({
  action: z.enum(["authorize", "deny", "correct"]),
  corrected_class: z.enum(["MI", "HB", "PMI", "Normal"]).optional(),
  note: z.string().optional(),
});

const parsed = validateSchema.safeParse(req.body);
if (!parsed.success)
  return res.status(422).json({ message: "Datos inválidos.",
                                errors: parsed.error.flatten().fieldErrors });''')
    para("El tamaño también se acota. La imagen admite hasta 15 MB y el cuerpo JSON hasta 2 MB, "
         "para que una petición desmedida no agote la memoria del servidor.")
    code('''const upload = multer({ storage: multer.memoryStorage(),
                        limits: { fileSize: 15 * 1024 * 1024 } });
app.use(express.json({ limit: "2mb" }));''')

    h2("10.3 Reglas de negocio")
    para("Por encima del formato están las reglas clínicas. La más estricta gobierna las recetas: "
         "cada medicamento debe existir en el Cuadro Básico y no se admite texto libre, como exige "
         "la NOM-024.")
    code('''const invalid = [];
for (const it of data.items) {
  if (!(await store.hasMedication(it.medication_key)))
    invalid.push(`Clave desconocida: ${it.medication_key}`);
}
if (invalid.length)
  return res.status(422).json({ message: "Claves de medicamento no válidas.",
                                errors: { items: invalid } });''')
    para("Otra regla vigila la coherencia de la decisión clínica: si el médico corrige la clase, "
         "tiene que indicar cuál es la correcta.")
    code('''if (action === "correct" && !corrected_class)
  return res.status(422).json({ message: "corrected_class es requerido al corregir." });''')
    image("fe-receta-error.png", 15.0, "Validación de negocio en la emisión de una receta.")

    h2("10.4 Validación en la base de datos")
    para("La base es la última línea. Los enumerados cierran los dominios, las restricciones CHECK "
         "acotan los rangos y las claves únicas impiden duplicados. Ninguna ruta puede introducir "
         "un estudio con una clase inexistente ni dos expedientes con el mismo número.")
    code('''CREATE TYPE ecg_class AS ENUM ('MI', 'HB', 'PMI', 'Normal');

record_number TEXT NOT NULL UNIQUE,
age           INT  CHECK (age >= 0 AND age < 150),
sex           CHAR(1) CHECK (sex IN ('M', 'F'))''')

    h2("10.5 La compuerta de validez de la señal")
    para("La validación más propia del proyecto decide si la imagen es un electrocardiograma. "
         "Antes de clasificar, el servicio mide la señal extraída y la compara con umbrales "
         "calibrados sobre casos reales y casos falsos.")
    table(
        ["Criterio", "Umbral", "Motivo"],
        [
            ["Derivación válida", "Amplitud entre 0.15 y 8 mV", "Descarta trazos planos o saturados"],
            ["Es un ECG", "Al menos 6 derivaciones válidas", "Un ECG real aporta 12 o 13"],
            ["Amplitud global", "Mediana ≥ 0.30 mV", "Separa la señal del ruido"],
        ],
        widths=[3.0, 3.6, 5.0],
    )
    para("Si la imagen no supera la compuerta, el servicio responde 422 y el clasificador no llega "
         "a ejecutarse. La pantalla explica las causas probables y ofrece una salida, en lugar de "
         "mostrar un prediagnóstico sin fundamento.")
    image("fe-estudio-error.png", 16.0,
          "La respuesta 422 del servicio traducida a una pantalla accionable.")


# =====================================================================
def _pruebas():
    h1(11, "Pruebas")

    h2("¿Qué son?")
    para("Las pruebas comprueban que el sistema hace lo que se espera y avisan cuando un cambio "
         "rompe algo que antes funcionaba. El proyecto las organizó en una pirámide: muchas "
         "pruebas pequeñas y rápidas en la base, pocas y lentas en la cima.")
    image("diag-pruebas-ci.png", 16.6, "Pirámide de pruebas y flujo de integración continua.")

    h2("11.1 Qué se prueba en cada nivel")
    para("Cada nivel usa la herramienta propia de su lenguaje, pero todos se ejecutan juntos en "
         "el mismo pipeline.")
    table(
        ["Nivel", "Herramienta", "Qué verifica"],
        [
            ["Unitario", "Vitest y pytest", "Lógica aislada: hash, features, esquemas"],
            ["Integración", "supertest y TestClient", "Rutas de la API y contrato de la IA"],
            ["Comportamiento", "Cucumber", "Escenarios de negocio en lenguaje natural"],
            ["Extremo a extremo", "Playwright", "Flujos completos en la interfaz"],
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
    para("Estas son las cifras de la última ejecución completa sobre el sistema desplegado en "
         "local.")
    table(
        ["Componente", "Pruebas", "Estado"],
        [
            ["Módulo de IA (pytest)", "84", "Correctas"],
            ["Backend (Vitest y supertest)", "27", "Correctas"],
            ["Backend (Cucumber)", "3 escenarios", "Correctos"],
            ["Frontend (Vitest)", "3", "Correctas"],
        ],
        widths=[5.4, 3.0, 3.2],
    )
    para("El pipeline de integración continua ejecuta estas suites en cada solicitud de cambio, "
         "construye las imágenes de contenedor y comprueba que el servicio de IA arranca con el "
         "modelo cargado. Esa última comprobación se añadió después de descubrir que la imagen de "
         "IA llevaba tiempo sin poder ejecutarse por una dependencia mal instalada.")

    h2("11.4 Verificación del flujo completo")
    para("Además de las suites automáticas, el flujo se recorrió de principio a fin contra la base "
         "de datos y el servicio de IA reales. La comprobación decisiva fue reiniciar el proceso y "
         "confirmar que nada se perdía.")
    table(
        ["Comprobación", "Resultado"],
        [
            ["Subida de un ECG real e inferencia", "Clase MI con confianza 0.9227"],
            ["Tiempo de análisis", "438 ms, por debajo del límite de 5 s"],
            ["Descarga de la imagen por enlace firmado", "Idéntica al original; sin token responde 401"],
            ["Validación médica", "Autorizada, clase final MI, estado validado"],
            ["Receta contra el catálogo", "Creada y firmada; clave inventada rechazada con 422"],
            ["Reinicio del proceso", "Estudio, predicción, validación, imagen y receta intactos"],
            ["Bitácora", "Diez entradas, incluido un intento fallido de firma"],
        ],
        widths=[6.0, 5.6],
    )
