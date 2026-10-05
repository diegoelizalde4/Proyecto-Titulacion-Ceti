# CardioDetect: backend, web y app móvil

Estado al 27 de septiembre de 2026: backend `cardio-back:v7`, web `cardio-front:v8` y app 1.4.0, las
versiones desplegadas. Explica cómo está hecho cada uno por dentro, qué rutas expone el backend, qué
pantallas tienen la web y la app y cómo se prueban. La seguridad se detalla en el documento 04 y el
modelo de datos en el 06.

## Contenido

1. Los tres proyectos
2. Backend: estructura y arranque
3. Backend: cómo se atiende una petición
4. Backend: catálogo de rutas
5. Backend: servicios de dominio
6. Backend: persistencia y archivos
7. Backend: tiempo real
8. Web: estructura, sesión y rutas
9. Web: páginas y componentes
10. Web: la página del estudio
11. App: estructura y navegación
12. App: acceso y sesión
13. App: subir el ECG y ver el resultado
14. App: avisos, recetas y citas
15. Contrato y pruebas
16. Defectos y pendientes conocidos

---

## 1. Los tres proyectos

| Proyecto | Carpeta | Lenguaje y marco | Código fuente (líneas, con pruebas de componentes) | Pruebas al 24 sep |
|---|---|---|---|---|
| Backend | `web/backend` | TypeScript sobre Node 20, Express 4, zod, `pg`, `@azure/storage-blob` | 5 554 en `src/` | 222 de Vitest y 3 escenarios BDD de Cucumber |
| Web | `web/frontend` | TypeScript, React 18, React Router 6, Vite 5; sin librería de componentes | 6 588 en `src/` | 69 de Vitest y 2 recorridos de Playwright |
| App | `mobile/expo-app` | TypeScript, React Native 0.86, Expo SDK 57 | 3 605 en `src/` y `App.tsx` | 71 de Jest |

Los tres hablan el mismo idioma: JSON sobre HTTPS con un JWT en el encabezado `Authorization`. La web
y la app no comparten código entre sí; comparten el contrato del backend (`docs/api/openapi.yaml`) y
los recursos de marca de `shared/`.

## 2. Backend: estructura y arranque

```
web/backend/src/
├── server.ts          arranque: configuración, almacén, escucha en :4000
├── app.ts             Express: CORS, JSON, /health, /samples y los 13 routers bajo /api
├── config.ts          variables de entorno con valores por defecto de desarrollo
├── configCheck.ts     en producción, no arranca con valores inseguros
├── types.ts           tipos del dominio (alineados con openapi.yaml)
├── auth/              jwt.ts, password.ts (scrypt), totp.ts (RFC 6238), secretBox.ts (AES-256-GCM)
├── middleware/auth.ts requireAuth, requireDoctor, requireAdmin
├── routes/            13 routers: auth, me, patients, studies, medications, prescriptions,
│                      profile, appointments, clinical, messages, announcements, events, admin
├── services/          lógica de dominio (sección 5)
└── store/             interfaz Store, MemoryStore, PostgresStore y schema.sql
```

El arranque (`server.ts`) sigue un orden deliberado:

1. `assertSafeConfig()`: con `NODE_ENV=production` y algún valor inseguro (secreto JWT de desarrollo,
   CORS abierto, sin clave de la IA, sin base de datos o con contraseñas de demostración) lanza un
   error y el proceso termina.
2. `initStore()`: si hay `DATABASE_URL`, crea el `PostgresStore`, aplica `schema.sql` (idempotente) y
   siembra el catálogo y los usuarios de demostración si la base está vacía. Si no, usa `MemoryStore`
   y lo avisa en consola.
3. `createApp()` y `listen` en el puerto 4000. Se imprime qué almacén de imágenes se usa de verdad
   (Blob Storage o disco).
4. Ante `SIGINT` o `SIGTERM` cierra el pool de conexiones.

Una base que no responde o un esquema que falla impiden arrancar: es preferible no servir a servir a
medias.

## 3. Backend: cómo se atiende una petición

```mermaid
flowchart TB
  A[Petición] --> B[CORS y JSON<br/>límite 2 MB]
  B --> C[Router /api]
  C --> D[requireAuth<br/>JWT de acceso + usuario activo]
  D --> E[requireDoctor o<br/>requireAdmin]
  E --> F[multer<br/>archivos en memoria]
  F --> G[zod<br/>cuerpo validado]
  G --> H[canAccessPatient<br/>acceso al recurso]
  H --> I[Servicio y Store]
  I --> J[Bitácora y avisos]
  J --> K[Respuesta JSON]
```

No todas las rutas pasan por todos los pasos: `multer` sólo está en las que reciben archivos y
`canAccessPatient` en las que tocan un paciente. Las convenciones de respuesta son las mismas en todo
el backend:

| Código | Cuándo |
|---|---|
| 200, 201, 204 | Éxito; 201 al crear, 204 sin cuerpo |
| 401 | Sin token, token vencido o inválido; contraseña o código incorrectos |
| 403 | Rol equivocado o sin acceso a ese paciente o recurso; cuenta desactivada |
| 404 | El recurso no existe (o la imagen ya caducó a los 90 días) |
| 409 | Conflicto: correo ya registrado, estudio ya validado, cuenta ya activada, hueco de cita ocupado |
| 415 | Tipo de archivo no admitido |
| 422 | Datos inválidos; el cuerpo trae `errors` por campo |
| 429 | Demasiados códigos erróneos (bloqueo de 15 minutos) |
| 503, 504 | La IA no está disponible o no respondió a tiempo (reanálisis) |

Todo error devuelve `{ "message": "...", "errors"?: { campo: [mensajes] } }`. La web muestra
`message` en un aviso y cada mensaje de `errors` junto a su campo. Las rutas desconocidas responden
404 con «Ruta no encontrada».

## 4. Backend: catálogo de rutas

El backend expone 83 rutas bajo `/api`, más `GET /health` (salud y conexión con la IA) y `/samples`
(imágenes de ejemplo para la demostración local). «Médico» significa `requireDoctor` más acceso al
paciente cuando la ruta lleva uno.

### 4.1 Acceso y cuenta

| Método y ruta | Quién | Qué hace |
|---|---|---|
| `POST /auth/login` | Público | Primer paso: correo y contraseña; devuelve sesión (teléfono de confianza), `mfa_required` o `mfa_setup_required` con el QR |
| `POST /auth/mfa/verify` | Token intermedio | Segundo paso: código del autenticador; al paciente le entrega además el `device_token` |
| `POST /auth/activation/start` | Público | El paciente da su correo y código de activación; recibe el QR del autenticador |
| `POST /auth/activation/complete` | Token de activación | Contraseña nueva y primer código; abre sesión |
| `POST /auth/refresh` | Token de renovación | Nueva pareja de tokens |
| `POST /auth/logout` | Público | Responde 204; no invalida nada en el servidor |
| `GET /me` | Cualquiera con sesión | Datos públicos del usuario |

### 4.2 Pacientes y expediente (médico)

| Método y ruta | Qué hace |
|---|---|
| `GET /patients` | Lista paginada (`search`, `page`, `per_page` hasta 200) con estudios pendientes, mensajes sin leer y si usa la app |
| `POST /patients` | Alta con ficha completa; crea la cuenta de la app y devuelve una vez el código de activación |
| `GET /patients/:id` | Expediente: datos, estado de la cuenta, médicos con acceso y lista de estudios |
| `PUT /patients/:id` | Editar datos (el número de expediente no se edita) |
| `POST /patients/:id/activation-code` | Código nuevo; crea la cuenta si no existía |
| `GET /doctors/directory` | Médicos activos para transferir |
| `POST /patients/:id/transfer` | Sólo el titular: pasa el paciente a otro médico, con o sin conservar acceso |
| `GET /patients/:id/notes`, `POST /patients/:id/notes` | Notas clínicas; no se editan ni se borran |
| `GET /patients/:id/files`, `POST /patients/:id/files` | Archivos del expediente (PDF, JPEG, PNG, WebP; tipo por sus primeros bytes) |
| `GET /patients/:id/files/:fileId/download?t=` | Descarga con enlace firmado de 10 minutos |
| `GET /patients/:id/prescriptions` | Recetas del paciente |
| `GET /patients/:id/messages`, `POST /patients/:id/messages`, `POST /patients/:id/messages/read` | Hilo de mensajes del paciente |
| `GET /messages/threads` | Bandeja: una conversación por paciente |

### 4.3 Estudios

| Método y ruta | Quién | Qué hace |
|---|---|---|
| `POST /studies` | Médico (con `patient_id`) o paciente (a su expediente) | Sube la foto, la guarda, llama a la IA, guarda la predicción o el motivo del rechazo y dispara avisos o alertas |
| `GET /studies/:id` | Médico con acceso o paciente dueño | Detalle; al paciente, sin el prediagnóstico |
| `GET /studies/:id/image?t=` | Enlace firmado | La foto |
| `GET /studies/:id/visuals/:name?t=` | Enlace firmado | Imágenes del procesamiento de la IA |
| `POST /studies/:id/validate` | Médico | Autorizar, negar o corregir; al corregir con una categoría agregada exige las derivaciones |
| `POST /studies/:id/reanalyze` | Médico | Nuevo análisis con la distribución corregida (no si está validado) |
| `DELETE /studies/:id` | Médico con acceso o administrador | Borra un estudio sin validar con motivo (`foto_indebida`, `no_es_ecg`, `foto_equivocada`, `duplicado`) |
| `GET /categories`, `POST /categories` | Médico | Catálogo de diagnósticos: las 4 del modelo y las agregadas |

### 4.4 Recetas y catálogo

| Método y ruta | Qué hace |
|---|---|
| `GET /medications` | Cuadro básico (búsqueda por nombre o clave) |
| `POST /prescriptions` | Borrador: sólo claves del catálogo, o `OTRO` con nombre escrito |
| `POST /prescriptions/:id/sign` | Firma con la contraseña de firma; sólo el médico que la creó; avisa al paciente |

### 4.5 Horario y citas

| Método y ruta | Quién | Qué hace |
|---|---|---|
| `GET /doctor/schedule`, `PUT /doctor/schedule` | Médico | Horario semanal (bloques por día y duración de 15 a 60 min) |
| `GET /appointments?from=&to=` | Médico | Citas del calendario |
| `POST /appointments` | Médico | Cita para un paciente |
| `POST /appointments/:id/cancel` | Médico o paciente | Cancelar; avisa a la otra parte |
| `GET /me/appointments` | Paciente | Sus citas |
| `GET /me/appointment-days?days=` | Paciente | Días con huecos libres (hasta 60 días) |
| `GET /me/appointment-slots?date=` | Paciente | Huecos libres de un día |
| `POST /me/appointments` | Paciente | Reserva un hueco; queda confirmada si sigue libre |

### 4.6 Paciente desde la app

| Método y ruta | Qué hace |
|---|---|
| `GET /me/profile`, `PUT /me/profile` | Su expediente resumido; puede cambiar teléfono, contacto de emergencia y alergias (el médico recibe aviso) |
| `GET /me/studies` | Sus estudios, sin prediagnóstico |
| `GET /me/prescriptions` | Sus recetas |
| `GET /me/messages`, `POST /me/messages`, `POST /me/messages/read` | Su hilo con el equipo médico |

### 4.7 Perfil del médico, panel, avisos y tiempo real

| Método y ruta | Quién | Qué hace |
|---|---|---|
| `GET /doctor/profile`, `PUT /doctor/profile` | Médico | Datos, cédula (7 u 8 dígitos), consultorio |
| `POST /doctor/profile/photo`, `GET /doctor/profile/photo?t=` | Médico; enlace firmado | Foto de perfil |
| `GET /dashboard/overview` | Médico | Cola de riesgo, citas del día, mensajes sin leer, recetas en borrador y conteos |
| `GET /dashboard/stats?months=` | Médico | Estadísticas por mes (quedó de la versión anterior del panel) |
| `GET /notifications` | Cualquiera | Últimas 30 y cuántas sin leer |
| `POST /notifications/:id/read`, `POST /notifications/read-all` | Cualquiera | Marcar leídas |
| `DELETE /notifications/:id`, `DELETE /notifications` | Cualquiera | Quitar una o vaciar la campana |
| `GET /events` | Cualquiera | Flujo SSE con eventos `notification` y `alert` |
| `GET /alerts` | Médico | Alertas de riesgo alto pendientes |
| `POST /alerts/:id/ack` | Médico | Marca la alerta como vista (bitácora) |
| `GET /announcements/current` | Cualquiera | Mantenimientos vigentes |
| `GET /announcements/:id`, `GET /announcements/:id/images/:n?t=` | Cualquiera de la audiencia; enlace firmado | Un anuncio y sus imágenes |

### 4.8 Administración

| Método y ruta | Qué hace |
|---|---|
| `GET /admin/doctors`, `POST /admin/doctors`, `PUT /admin/doctors/:id` | Médicos: lista, alta (contraseñas de acceso y firma distintas), edición y desactivación |
| `POST /admin/doctors/:id/password` | Cambia la contraseña de acceso o de firma |
| `POST /admin/doctors/:id/reset-authenticator` | Borra el autenticador: se configura de nuevo en el siguiente acceso |
| `POST /admin/doctors/:id/transfer` | Pasa todos los pacientes de un médico a otro |
| `GET /admin/patients` | Todos los pacientes con sus médicos |
| `POST /admin/patients/:id/doctors`, `DELETE /admin/patients/:id/doctors/:doctorId` | Compartir, hacer titular o quitar acceso |
| `GET /admin/studies` | Estudios sin validar (para quitar fotos indebidas) |
| `GET /admin/audit?limit=` | Últimos eventos de la bitácora (hasta 200) |
| `GET /admin/announcements`, `POST /admin/announcements`, `POST /admin/announcements/images` | Anuncios: lista, publicación (crea una notificación por cuenta activa de la audiencia) e imágenes |

## 5. Backend: servicios de dominio

| Servicio | Qué decide |
|---|---|
| `iaClient.ts` | Arma el multipart para `POST /predict`, manda `X-Service-Key`, corta a los 20 s y traduce los errores a `ia_timeout`, `ia_unreachable` o el motivo de la IA |
| `studies.ts` | Serializa el estudio: al médico con enlaces firmados; al paciente con `patientStudyView` (estado, foto, diagnóstico validado, motivo del rechazo y alerta sin diagnóstico) |
| `risk.ts` | La regla de riesgo: «alta» si MI con 60 % o más, FC de 130 o más o de 40 o menos, o QTc de 500 ms o más; «media» si PMI, HB, MI con menos de 60 %, QRS de 120 ms o más o 3 hallazgos o más |
| `alerts.ts` | Si el estudio recién analizado es de riesgo alto: `study_urgent` a los médicos con acceso (salvo el que subió) y `study_alert` al paciente; lista y acuse de alertas pendientes |
| `notify.ts` | Crea las notificaciones y las publica en tiempo real; si falla, no interrumpe la operación |
| `events.ts` | Conexiones SSE abiertas por usuario, en memoria |
| `mfa.ts` | Respuesta de sesión, QR del autenticador, dispositivos de confianza y códigos de activación |
| `attempts.ts` | Bloqueo tras 5 fallos durante 15 minutos, en memoria |
| `transfer.ts` | Cambio de titular, con o sin conservar el acceso del anterior, y avisos |
| `schedule.ts` | Horario por defecto (lunes a viernes, 9:00 a 17:00, 30 min), conversión entre hora local y UTC con `Intl`, huecos libres |
| `storage.ts` | Blob Storage con identidad administrada o disco; claves `contenedor/carpeta/uuid.ext` validadas contra *path traversal* |
| `validation.ts` | Teléfonos, campos que se pueden vaciar, tipo real de un archivo por sus primeros bytes y nombre de archivo seguro |
| `patients.ts`, `prescriptions.ts`, `messages.ts`, `categories.ts` | Vistas de paciente (edad calculada), recetas con nombres de medicamentos, hilos con nombre del autor, claves de categorías |

## 6. Backend: persistencia y archivos

Las rutas nunca tocan la base directamente: llaman a la interfaz `Store` (`store/store.ts`, unos 70
métodos). Hay dos implementaciones:

| Implementación | Cuándo se usa | Detalles |
|---|---|---|
| `PostgresStore` | Con `DATABASE_URL` (producción y `docker-compose`) | Pool de 10 conexiones de `pg`; TLS si la cadena trae `sslmode=require`; consultas parametrizadas; transacciones en las operaciones compuestas (alta de paciente con su cuenta, validación, borrado de un estudio); número de expediente `EXP-000000` asignado bajo un candado de asesoría |
| `MemoryStore` | Sin `DATABASE_URL` (desarrollo y casi todas las pruebas) | Arreglos en memoria con los mismos datos de demostración |

Una prueba de contrato (`tests/storeContract.test.ts`) corre los mismos casos contra las dos
implementaciones; en el CI, contra un PostgreSQL 16 real. Así un cambio que funcione en memoria y no en
PostgreSQL (o al revés) falla antes de desplegarse. El esquema y sus tablas se explican en el
documento 06.

Los archivos van a `ObjectStorage` (`services/storage.ts`), también con dos implementaciones:
`AzureBlobStorage` en Azure y `LocalDiskStorage` en local. Nunca se exponen por URL pública: el backend
los lee y los manda después de comprobar un enlace firmado.

## 7. Backend: tiempo real

`GET /api/events` deja abierta una respuesta `text/event-stream`. El servidor manda `retry: 5000` al
conectar, un comentario de latido cada 25 s para que ningún proxy cierre la conexión y el encabezado
`X-Accel-Buffering: no` para que nginx no guarde los eventos en búfer. Cuando `notify` crea una
notificación, `publish` escribe `event: notification` (o `event: alert` si es `study_urgent`) en todas
las pestañas abiertas de ese usuario.

La conexión dura lo que el token con que se abrió: al vencer, el servidor la cierra y la web se
reconecta con un token renovado. Así una cuenta desactivada deja de recibir eventos. Las conexiones
viven en la memoria del proceso, lo que obliga a una sola réplica del backend.

## 8. Web: estructura, sesión y rutas

```
web/frontend/src/
├── main.tsx, App.tsx     arranque, proveedores y rutas
├── auth.tsx              contexto de sesión: login en dos pasos, logout, sesión vencida
├── api.ts                cliente tipado del API, renovación de sesión y flujo SSE
├── format.ts             fechas, edades y textos
├── lib/homography.ts     homografía 4 puntos (ajuste de derivaciones)
├── components/           Layout, UrgentAlerts, Feedback, ImageViewer, AnomalyZoom, SignalChart,
│                         ChatThread, PatientPicker, PasswordField, ClassBadge, Logo, Icon, AnnouncementView
├── pages/                Login, Dashboard, Patients, NewPatient, Record, Study, Inbox, Calendar,
│                         Profile, Admin, AnnouncementPage
│   ├── record/           Expediente, PatientData, Prescriptions, Messages, TransferPatient, patientForm
│   ├── study/            LeadsDialog, DeleteStudyDialog, Measurements
│   └── admin/            Studies, Announcements
└── theme.css             estilos globales con variables de color
```

**Sesión.** `api.ts` guarda el token de acceso en `localStorage` y el de renovación en
`sessionStorage`. Ante un 401 en cualquier ruta que no sea `/auth/*`, canjea el token de renovación
por uno nuevo y repite la petición una vez; si varias peticiones reciben 401 a la vez, comparten una
sola renovación. Si no se puede renovar, emite el evento `cd:session-expired`: `auth.tsx` limpia la
sesión y el inicio de sesión explica que venció, para después regresar a la página donde estaba el
médico.

**Rutas.** `App.tsx` envuelve cada página en `Protected`: sin sesión redirige a `/login`; el
administrador sólo entra a `/admin` y los médicos no entran ahí. Toda página protegida se dibuja dentro
de `Layout`.

**Sin librerías de interfaz.** No hay Material UI, Tailwind ni una librería de gráficas: los
componentes, los íconos (SVG) y las gráficas de señal (`SignalChart`, SVG propio) están escritos en el
proyecto. Los colores son variables CSS de `theme.css` (azul `#2F6BED`, fondo `#F3F6FB`, texto
`#14233A`), las mismas de la app.

## 9. Web: páginas y componentes

| Página | Qué hace |
|---|---|
| `Login.tsx` | Contraseña; la primera vez muestra el QR y la clave en grupos de cuatro para Google Authenticator; después pide el código de seis dígitos |
| `Dashboard.tsx` | Panel sin estadísticas: la cola de estudios sin validar ordenada por riesgo y antigüedad, con los motivos («IA: infarto (92 %)», «QTc 510 ms»); citas de hoy, mensajes sin leer y recetas en borrador; se refresca cada 60 s |
| `Patients.tsx` | Lista con búsqueda; cada fila con nombre, expediente, pendientes y los botones Expediente, Subir ECG, Mensaje, Cita y Receta |
| `NewPatient.tsx` | Alta con ficha completa (CURP, tipo de sangre, peso y talla, antecedentes, medicamentos); al guardar muestra una vez el código de activación |
| `Record.tsx` | Expediente con pestañas: Expediente (estudios, notas y archivos), Datos del paciente (edición, cuenta de la app, código nuevo), Recetas (catálogo, borrador y firma) y Mensajes; transferir paciente |
| `Study.tsx` | La pantalla central (sección 10) |
| `Inbox.tsx` | Mensajes estilo WhatsApp: conversaciones a la izquierda, chat a la derecha; la selección vive en la URL |
| `Calendar.tsx` | Semana con citas, alta y cancelación, y editor del horario de atención |
| `Profile.tsx` | Datos del médico, cédula y foto |
| `Admin.tsx` | Pestañas Médicos, Pacientes y acceso, Estudios, Anuncios y Bitácora; cada contraseña se escribe dos veces |
| `AnnouncementPage.tsx` | Un anuncio del administrador con su texto, imágenes y enlaces |

| Componente | Qué hace |
|---|---|
| `Layout.tsx` | Menú lateral (Panel, Pacientes, Nuevo paciente, Mensajes, Calendario, Mi perfil; Administración para el administrador), campana de notificaciones, aviso de mantenimiento y contador de mensajes sin leer |
| `UrgentAlerts.tsx` | Escucha `/api/events`; ante una alerta cubre la pantalla, suena tres pitidos, hace parpadear el título y, si la pestaña está oculta, muestra un aviso del sistema. No se cierra con Escape ni con un clic afuera: el médico abre el estudio o marca «Enterado» |
| `Feedback.tsx` | Diálogos de confirmación y avisos propios (sustituyen a `window.confirm`) |
| `ImageViewer.tsx`, `AnomalyZoom.tsx` | Visor de imágenes a pantalla completa y zoom animado sobre el recuadro de un hallazgo, con flechas para pasar al siguiente |
| `SignalChart.tsx` | Gráfica SVG de una derivación en mV contra segundos, con la ventana del hallazgo resaltada |
| `ChatThread.tsx` | Hilo de mensajes que se recarga solo |
| `PasswordField.tsx`, `PatientPicker.tsx`, `ClassBadge.tsx` | Contraseña con ojito, buscador de pacientes, etiqueta de color por clase |

## 10. Web: la página del estudio

`Study.tsx` es donde se cumple el paradigma humano en el ciclo. Tiene cinco vistas de la foto:

| Vista | Qué muestra |
|---|---|
| Hallazgos | La foto con los recuadros de las derivaciones con hallazgos (z de 3 o más) y, si el estudio está validado, las derivaciones que marcó el médico |
| Original | La foto tal como se subió |
| Cuadrícula ubicada | Lo que encontró la IA: el papel milimétrico, la línea base de cada fila y el formato leído |
| Señal | Las 12 derivaciones y la tira de ritmo reconstruidas en mV contra segundos |
| Derivaciones | La foto con el recuadro y el nombre de cada derivación |

Debajo aparecen el prediagnóstico con la probabilidad de cada clase, la tarjeta «Mediciones del
trazo» (FC, PR, QRS, QT, QTc con tres fórmulas y los ejes, con el margen de error esperado), la lista
de hallazgos con su z y la señal de las derivaciones afectadas. Si la IA no leyó la foto, se ve el
motivo en palabras.

El médico decide con tres botones: autorizar, negar o corregir. Al corregir elige una de las cuatro
clases o una categoría del catálogo, que puede ampliar; si es una categoría agregada, `LeadsDialog`
le pide marcar sobre la foto en qué derivaciones vio el hallazgo. Desde la misma ventana puede pasar al
modo «ajustar»: mueve las cuatro esquinas de la cuadrícula y las líneas de filas y columnas (con el
ratón o con las flechas del teclado) y pide un nuevo análisis. `lib/homography.ts` resuelve la
homografía de 8 incógnitas por eliminación gaussiana para dibujar las divisiones rectas sobre una foto
en perspectiva y traducir cada línea a la fracción de la cuadrícula que recibe la IA.

Los enlaces firmados de las imágenes vencen a los 10 minutos; con el estudio abierto más tiempo, la
página los renueva en silencio. Desde aquí también se crea la receta ligada al estudio y se borra un
estudio indebido (`DeleteStudyDialog`, con motivo obligatorio).

## 11. App: estructura y navegación

```
mobile/expo-app/
├── App.tsx               sesión recordada, barra inferior de 6 pestañas, avisos y navegación por estado
├── app.json, eas.json    identidad (mx.ceti.cardiodetect, 1.4.0, versionCode 5), permisos y perfiles de compilación
├── plugins/              with-kotlin-jvm-17.js (fija Kotlin 17 para el escáner)
├── scripts/              actualizar-apk.ps1 (compila, firma e instala como actualización)
└── src/
    ├── api.ts            cliente del API; multipart con XMLHttpRequest
    ├── session.ts        sesión recordada en SecureStore
    ├── deviceTrust.ts    token de teléfono de confianza
    ├── upload.ts         escáner ML Kit, cámara y galería
    ├── notifications.ts  avisos locales y tarea en segundo plano
    ├── alarm.ts          alarma del medicamento en el reloj de Android
    ├── useKeyboardOverlap.ts, theme.ts
    ├── components/       AlertaGrave, EstadoEstudio, ClassBadge, Brand, Icon, PasswordInput
    └── screens/          Login, SecondFactor, Activate, Home, Studies, StudyDetail, Prescriptions,
                          PrescriptionDetail, Appointments, Messages, Profile, Notifications, Announcement
```

La app no usa React Navigation: `App.tsx` guarda la pantalla actual y sus parámetros en el estado y
dibuja la que toca. La barra inferior tiene seis pestañas: Inicio, Estudios, Citas, Recetas, Mensajes y
Perfil, con un punto rojo en Mensajes si hay mensajes sin leer (consulta cada 60 s).

| Pantalla | Qué hace |
|---|---|
| `LoginScreen`, `SecondFactor` | Correo y contraseña; el código del autenticador sólo en un teléfono nuevo o la configuración la primera vez |
| `ActivateScreen` | Primer acceso de un paciente dado de alta: código de activación, contraseña nueva y autenticador |
| `HomeScreen` | Saludo, botón para subir el ECG, estado del último estudio, avisos y mantenimientos; si el estudio recién subido es de riesgo alto, abre la alerta a pantalla completa |
| `StudiesScreen`, `StudyDetailScreen` | Estudios con su estado; en el detalle, la foto, el estado y el diagnóstico sólo cuando el médico lo validó |
| `PrescriptionsScreen`, `PrescriptionDetailScreen` | Recetas firmadas y sus medicamentos, con botón para crear la alarma de cada uno |
| `AppointmentsScreen` | Próximas citas, días con huecos y reserva; cancelar |
| `MessagesScreen` | Hilo con el equipo médico; se puede citar un estudio o una receta |
| `ProfileScreen` | Datos del expediente; editar teléfono, contacto de emergencia y alergias |
| `NotificationsScreen`, `AnnouncementScreen` | Lista de avisos y anuncios completos |

## 12. App: acceso y sesión

El paciente no se registra solo: su médico lo da de alta y le entrega un código de activación. En la
app, «Activar mi cuenta» pide correo y código, después una contraseña y al final el código de Google
Authenticator. Al terminar, el servidor entrega un `device_token` que la app guarda en SecureStore
(Keystore de Android): en ese teléfono ya no se vuelve a pedir el código.

La sesión se recuerda siete días. `session.ts` guarda en SecureStore sólo el token de renovación y los
datos públicos del usuario; el de acceso vive en memoria y se pide uno nuevo al abrir la app o cuando
el servidor responde 401 (`setTokenRenewer` en `api.ts`). Cerrar sesión borra la sesión guardada y
apaga los avisos. La tarea en segundo plano pide un token de acceso con la renovación guardada, pero no
guarda la renovación nueva, para que una tarea automática no extienda la sesión para siempre.

## 13. App: subir el ECG y ver el resultado

`upload.ts` ofrece tres fuentes. La principal es el escáner de documentos de Google ML Kit
(`@infinitered/react-native-mlkit-document-scanner`): detecta los bordes de la hoja, corrige la
perspectiva y recorta sólo el papel. Si el teléfono no tiene los servicios de Google, se usa la cámara
con recorte fijo 4:3; también se puede elegir una foto de la galería.

La foto se sube con `postForm`, que usa `XMLHttpRequest` y no `fetch`. En Expo SDK 57 el `fetch`
global no acepta las partes `{uri, name, type}` de React Native y fallaba con «Unsupported
FormDataPart implementation»; `XMLHttpRequest` lee el archivo desde la uri y lo sube en streaming.

La app nunca muestra el prediagnóstico de la IA: el servidor no se lo manda. `EstadoEstudio.tsx`
traduce el estado a palabras del paciente: «En revisión», «Foto sin leer» (con el motivo y cómo tomar
otra: hoja completa, de frente, con buena luz), «Requiere atención» o el diagnóstico validado por el
médico. Si el estudio es de riesgo alto, `AlertaGrave.tsx` ocupa la pantalla: dice que podría ser
grave y que su médico ya fue avisado, lista los síntomas con los que debe llamar al 911 o ir a urgencias
(dolor u opresión en el pecho, falta de aire, sudor frío, desmayo) y las precauciones mientras tanto (no
manejar, reposar, tener el teléfono a la mano), con un botón para llamar al 911 y otro para escribirle a
su médico.

## 14. App: avisos, recetas y citas

**Avisos.** La app no recibe push de un servidor. Con la app abierta revisa `/notifications` cada
minuto; con la app cerrada, una tarea de `expo-background-task` (WorkManager, cada 15 minutos como
mínimo) hace lo mismo. Lo nuevo se muestra como notificación del teléfono en el canal «avisos»; las
alertas `study_alert` van por el canal «urgente», de importancia máxima, con sonido y vibración y
visibles en la pantalla bloqueada. Si hay más de tres avisos nuevos se muestra uno que los resume,
salvo los urgentes. Tocar un aviso abre la pantalla que corresponde (`app:study:<id>`,
`app:prescription:<id>`). El texto nunca lleva el diagnóstico.

**Recetas.** Cada medicamento de una receta firmada tiene un botón para crear su alarma. `alarm.ts`
abre el reloj de Android con el intent `AlarmClock.ACTION_SET_ALARM` y la etiqueta ya escrita («Tomar
Losartán 50 mg»); el paciente elige la hora. Si falta el permiso, lleva a los ajustes de la app.

**Citas.** El paciente ve los días con huecos libres del horario de su médico, elige uno y la cita
queda confirmada al momento si el hueco sigue libre. Un índice único parcial de la base impide que dos
pacientes reserven el mismo hueco a la vez.

## 15. Contrato y pruebas

El contrato del backend está en `docs/api/openapi.yaml` (versión 0.7.0: 43 rutas con 51 operaciones). La
prueba `tests/contratoOpenapi.test.ts` valida con Ajv las respuestas reales contra los esquemas del
contrato: si el código y el documento se separan, falla. La colección de Postman
(`docs/api/postman/`) prueba la API por la red con Newman.

| Tipo | Herramienta | Qué cubre |
|---|---|---|
| Unidad e integración del backend | Vitest + Supertest | Rutas con el almacén en memoria: acceso en dos pasos, alta de pacientes, RBAC, estudios, validación, reanálisis, borrado, recetas, citas, mensajes, avisos, alertas, anuncios, configuración |
| Contrato del almacén | Vitest contra PostgreSQL 16 | Los mismos casos en `MemoryStore` y `PostgresStore` |
| Almacenamiento | Vitest contra Azurite | `AzureBlobStorage` con el emulador |
| BDD | Cucumber (`tests/bdd/features/hitl.feature`) | Tres escenarios del flujo humano en el ciclo en lenguaje Gherkin |
| API por la red | Postman + Newman | Salud, acceso, seguridad negativa, pacientes, recetas, paciente, citas y mensajes |
| Componentes web | Vitest + Testing Library | Login, panel, alta, expediente, estudio, derivaciones, borrado, alertas, calendario |
| Punta a punta web | Playwright (Chromium) | La contraseña sola no abre el panel; primer acceso con autenticador, expediente y autorización del prediagnóstico |
| App | Jest + Testing Library de React Native | Cliente del API, sesión, dispositivo de confianza, avisos, pantallas y alertas |

Los umbrales de cobertura del CI son 45 % de líneas en la web y 20 % en la app; el backend reporta la
suya con `test:coverage`.

## 16. Defectos y pendientes conocidos

| Tema | Estado |
|---|---|
| Prueba de Playwright | Fallaba desde el rediseño de la lista de pacientes del 23 de septiembre: buscaba un enlace con el nombre del paciente y ahora hay cuatro. Corregida el 27 (commit `f7e3742`, enlace exacto y sin reintentos); falta subirla para que el CI vuelva a verde |
| WebP | La web y el backend aceptan fotos WebP del ECG, pero la IA sólo JPEG, PNG, BMP y TIFF: un WebP queda «no procesado» con 415 |
| Validar dos veces | La API acepta una segunda validación y reemplaza la primera; la web no ofrece hacerlo (brecha 28 del documento 04) |
| Correo del paciente | Si el médico cambia el correo de un paciente con cuenta activa, cambia el dato del expediente pero no el correo con el que entra a la app |
| Sesiones | `POST /auth/logout` no revoca nada y la renovación no tiene fin (brecha 2 del documento 04) |
| Restablecer el autenticador de un paciente | No hay pantalla; se hace con SQL |
| `GET /dashboard/stats` | Sigue en el backend aunque el panel ya no muestra estadísticas |
| Contrato OpenAPI | Documenta 51 operaciones; el backend tiene 83 |
