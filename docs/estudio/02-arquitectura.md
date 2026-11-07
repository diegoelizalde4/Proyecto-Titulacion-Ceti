# CardioDetect: arquitectura del sistema

> **Nivel 2 de 3: ingeniería.** Este es el documento técnico del tema. El mismo tema está explicado para cualquier persona, con analogías, en `docs/niveles/basico/11-arquitectura.md`, y analizado para maestría y doctorado en `docs/niveles/posgrado/11-arquitectura.md`. **Estado al 6 de noviembre de 2026:** la arquitectura no cambió; las cifras de pruebas de la sección 8 son del 24 de septiembre y el total actual es de 512 pruebas, con 28 brechas de seguridad documentadas (documento 04).

Estado al 27 de septiembre de 2026. Describe lo que está construido y desplegado en Azure (IA
`cardio-ia:v4` con el modelo 1.2.0, backend `cardio-back:v7`, web `cardio-front:v8`, app 1.4.0), no el
diseño de junio. Donde el diseño y lo construido difieren, la sección 7 dice en qué y por qué. La
sección 11, agregada el 7 de octubre, reúne todas las tecnologías del proyecto y para qué se usó cada una.

## Contenido

1. El sistema en una página
2. Estilo arquitectónico
3. Componentes y responsabilidades
4. Cómo se comunican
5. Flujos principales
6. Decisiones de arquitectura
7. Diseño contra lo construido
8. Atributos de calidad
9. Estructura del repositorio
10. Límites conocidos
11. Tecnologías y para qué se usó cada una

---

## 1. El sistema en una página

CardioDetect recibe la foto de un electrocardiograma (ECG) de 12 derivaciones impreso en papel y
devuelve un prediagnóstico en cuatro clases: infarto agudo (MI), latido anormal (HB), historial de
infarto (PMI) y Normal. El médico revisa cada prediagnóstico y decide la clase final. Ese paradigma se
llama humano en el ciclo (*human-in-the-loop*, HITL) y es la regla que ordena toda la arquitectura: la
IA nunca escribe un diagnóstico en el expediente por sí sola.

Tres tipos de usuario usan el sistema. El médico trabaja en la web: expedientes, estudios, validación,
recetas, citas y mensajes. El paciente usa la app Android: sube la foto de su ECG, ve el resultado
cuando su médico lo valida, recibe recetas y avisos, pide citas y escribe a su médico. El administrador
usa un panel en la misma web: da de alta médicos, reparte pacientes, publica anuncios y consulta la
bitácora.

```mermaid
flowchart LR
  M[Médico<br/>navegador] -->|HTTPS| F[Web<br/>nginx + React]
  A[Administrador<br/>navegador] -->|HTTPS| F
  P[Paciente<br/>app Android] -->|HTTPS| B
  F -->|/api, mismo origen| B[Backend<br/>Node + Express]
  B -->|HTTP interno<br/>X-Service-Key| IA[Servicio de IA<br/>FastAPI + XGBoost]
  B -->|TLS| DB[(PostgreSQL 16)]
  B -->|identidad administrada| S[(Blob Storage)]
```

| Componente | Tecnología | Carpeta | Dónde corre |
|---|---|---|---|
| Servicio de IA | Python 3.12, FastAPI, OpenCV, XGBoost | `ai/` | Container App `ca-cardio-ia`, sin entrada pública |
| Backend (API REST) | Node 20, Express 4, TypeScript, zod | `web/backend/` | Container App `ca-cardio-back`, entrada pública |
| Web del médico y del administrador | React 18, Vite 5, React Router 6 | `web/frontend/` | Container App `ca-cardio-front` (nginx) |
| App del paciente | React Native 0.86 con Expo SDK 57 | `mobile/expo-app/` | Teléfono Android (APK firmado) |
| Base de datos | PostgreSQL 16 | esquema en `web/backend/src/store/schema.sql` | Azure Database for PostgreSQL, `psql-cardiodetect` |
| Archivos | Azure Blob Storage | código en `web/backend/src/services/storage.ts` | Cuenta `stcardiodetect2026` |

## 2. Estilo arquitectónico

El sistema es cliente-servidor con una API REST en el centro y un microservicio separado para la IA.
Los dos clientes (web y app) hablan sólo con el backend; el backend es el único que habla con la base,
con el almacenamiento y con la IA. Esa forma se eligió para que la frontera de confianza fuera una sola:
todo lo que llega de un cliente se valida y se autoriza en el backend.

La IA vive aparte por cuatro razones. Su código es Python, porque OpenCV, SciPy, scikit-learn y XGBoost
están en ese ecosistema. Pide más memoria que el resto (2 GiB contra 1 GiB del backend). No necesita
tráfico de internet, así que se puede dejar en la red interna. Y no guarda nada: recibe una foto y
devuelve un JSON, lo que permite reemplazarla o escalarla sin tocar datos.

Dentro del backend el código está en capas. Las rutas reciben la petición y validan el cuerpo con zod;
el middleware comprueba la sesión y el rol; los servicios contienen la lógica del dominio; y la
persistencia se hace a través de dos interfaces, `Store` para los datos y `ObjectStorage` para los
archivos. Cada interfaz tiene dos implementaciones: una para producción y otra para desarrollo y
pruebas.

```mermaid
flowchart TB
  R[Rutas<br/>routes/*.ts] --> MW[Middleware<br/>requireAuth, requireDoctor, requireAdmin]
  R --> SV[Servicios<br/>services/*.ts]
  SV --> ST[Interfaz Store]
  SV --> OS[Interfaz ObjectStorage]
  SV --> IC[iaClient]
  ST --> PG[PostgresStore<br/>producción]
  ST --> MEM[MemoryStore<br/>pruebas y desarrollo]
  OS --> AZ[AzureBlobStorage<br/>producción]
  OS --> DK[LocalDiskStorage<br/>desarrollo]
  IC --> IA[Servicio de IA]
```

El repositorio es un monorepo: los cuatro componentes, la documentación, la infraestructura y los
recursos de marca comparten historial. Un cambio que toca la API, la web y la app entra en un solo
commit con sus pruebas.

## 3. Componentes y responsabilidades

### 3.1 Servicio de IA

`ai/serve.py` expone dos rutas: `GET /health` y `POST /predict`. `POST /predict` recibe la foto
(multipart, campo `image`) y, de forma opcional, una distribución de derivaciones corregida por el médico
(campo `layout`). Responde la clase, la probabilidad de cada una de las cuatro, las mediciones (FC, PR,
QRS, QT, QTc, ejes), los hallazgos por derivación, las señales de las derivaciones con hallazgos, la
distribución que usó y hasta cuatro imágenes del procesamiento.

El trabajo tiene dos partes. La visión (`ecg_photo.py`, 1 563 líneas) lee la foto con procesamiento de
imágenes clásico: ubica el papel milimétrico, sigue cada fila de trazo, reconoce el formato de la hoja y
convierte el trazo a milivoltios contra segundos. La clasificación describe cada derivación con 23
números y pasa esas 299 características a un modelo XGBoost. Si la foto no se puede leer con seguridad,
la IA responde 422 con el motivo y no da prediagnóstico.

El modelo entrenado (`ai/outputs/model/model.pkl`) y la línea base de la clase Normal
(`baseline.json`) están versionados en el repositorio y se copian a la imagen Docker. Así la imagen
desplegada corresponde exactamente a las métricas documentadas. El documento 01 explica el módulo
completo.

### 3.2 Backend

`web/backend` es la API de todo el sistema. Expone 83 rutas bajo `/api` más `/health`; el contrato
está en `docs/api/openapi.yaml` (versión 0.7.0) y una prueba automática lo compara con las respuestas
reales. Sus responsabilidades son:

| Responsabilidad | Dónde |
|---|---|
| Autenticación en dos pasos, sesiones JWT y activación de cuentas | `routes/auth.ts`, `auth/`, `services/mfa.ts` |
| Autorización por rol y por paciente | `middleware/auth.ts`, `Store.canAccessPatient` |
| Pacientes, expediente (notas y archivos) y transferencias | `routes/patients.ts`, `services/transfer.ts` |
| Estudios: subida, orquestación de la IA, validación, reanálisis y borrado | `routes/studies.ts`, `services/iaClient.ts` |
| Regla de riesgo y alertas urgentes | `services/risk.ts`, `services/alerts.ts` |
| Recetas con catálogo y firma | `routes/prescriptions.ts` |
| Horario del médico y citas | `routes/appointments.ts`, `services/schedule.ts` |
| Mensajes paciente-médico | `routes/messages.ts` |
| Notificaciones y avisos en tiempo real | `services/notify.ts`, `services/events.ts`, `routes/events.ts` |
| Panel de administración y anuncios | `routes/admin.ts`, `routes/announcements.ts` |
| Bitácora de auditoría | `Store.log`, tabla `audit_log` |
| Comprobación de configuración al arrancar | `configCheck.ts` |

Al arrancar, el backend revisa su configuración (en producción se niega a iniciar con secretos de
demostración), aplica el esquema de la base de forma idempotente, siembra el catálogo y los usuarios
de demostración si la base está vacía y empieza a escuchar en el puerto 4000.

### 3.3 Web del médico y del administrador

`web/frontend` es una aplicación de una sola página (SPA) en React. En producción la sirve nginx, que
además hace de proxy: todo lo que empieza con `/api/` lo reenvía al backend. Para el navegador la web y
la API tienen el mismo origen, así que no hace falta CORS entre ellas.

| Ruta | Página | Para qué |
|---|---|---|
| `/login` | `Login.tsx` | Contraseña y código del autenticador; QR la primera vez |
| `/` | `Dashboard.tsx` | Cola de estudios por riesgo, citas del día, mensajes sin leer, recetas en borrador |
| `/pacientes`, `/pacientes/nuevo`, `/pacientes/:id` | `Patients`, `NewPatient`, `Record` | Lista, alta y expediente (pestañas Expediente, Datos, Recetas, Mensajes) |
| `/estudios/:id` | `Study.tsx` | Foto, hallazgos, mediciones, señales, validación, reanálisis y borrado |
| `/mensajes` | `Inbox.tsx` | Bandeja de conversaciones con los pacientes |
| `/calendario` | `Calendar.tsx` | Citas y horario de atención |
| `/perfil` | `Profile.tsx` | Datos, cédula y foto del médico |
| `/admin` | `Admin.tsx` | Sólo el administrador: médicos, pacientes y acceso, estudios, anuncios y bitácora |

Encima de cualquier página, `UrgentAlerts.tsx` escucha el flujo de eventos del backend y cubre la
pantalla cuando llega una alerta de riesgo alto.

### 3.4 App del paciente

`mobile/expo-app` es una app React Native construida con Expo y compilada como APK de Android
(`mx.ceti.cardiodetect`, versión 1.4.0). Tiene seis pestañas (Inicio, Estudios, Citas, Recetas,
Mensajes y Perfil) y las pantallas de acceso, activación, avisos y anuncios. Habla directo con la API
del backend en Azure.

Para subir el ECG usa el escáner de documentos de ML Kit, que detecta la hoja, la endereza y la
recorta; si no está disponible, la cámara con recorte 4:3 o la galería. La sesión se recuerda siete
días en el almacén seguro del teléfono (Keystore de Android). Los avisos llegan como notificaciones
locales: la app consulta al backend cada minuto cuando está abierta y una tarea en segundo plano lo
hace cada 15 minutos o más cuando está cerrada. No se usa Firebase.

### 3.5 Servicios de Azure

| Servicio | Recurso | Qué guarda o hace |
|---|---|---|
| Container Apps | Entorno `cae-cardio` con las apps `ca-cardio-ia`, `ca-cardio-back` y `ca-cardio-front` | Ejecuta los tres contenedores |
| Container Registry | `crcardiodetect2026` | Imágenes `cardio-ia`, `cardio-back`, `cardio-front` |
| Database for PostgreSQL | `psql-cardiodetect` (B1ms, PG 16) | Usuarios, pacientes, estudios, predicciones, validaciones, recetas, citas, mensajes, notificaciones, bitácora |
| Blob Storage | `stcardiodetect2026` | Contenedor `ecg` (fotos e imágenes del procesamiento, se borran a los 90 días) y `expedientes` (adjuntos, fotos de perfil, imágenes de anuncios) |
| Log Analytics | `workspace-rgcardiodetectKHOz` | Registros de los contenedores |

El documento 03 describe cada recurso, su configuración y cómo se despliega.

## 4. Cómo se comunican

| Origen → destino | Protocolo | Autenticación | Formato | Plazo |
|---|---|---|---|---|
| Navegador → web | HTTPS (ingreso de Container Apps) | Ninguna para los archivos estáticos | HTML, JS, CSS | — |
| Web → backend | HTTPS a `/api` a través de nginx (HTTP/1.1) | `Authorization: Bearer <JWT>` | JSON; multipart para fotos y archivos | nginx espera 120 s |
| App → backend | HTTPS directo a `ca-cardio-back` | `Authorization: Bearer <JWT>` | JSON; multipart con `XMLHttpRequest` | — |
| Backend → IA | HTTP dentro del entorno (`http://ca-cardio-ia`) | Encabezado `X-Service-Key` | Multipart de ida, JSON de vuelta | 20 s (`IA_TIMEOUT_MS`) |
| Backend → PostgreSQL | TCP con TLS (`sslmode=require`) | Usuario y contraseña en `DATABASE_URL` | SQL parametrizado, pool de 10 conexiones | — |
| Backend → Blob Storage | HTTPS | Identidad administrada de la Container App | Binario | — |
| Backend → web (tiempo real) | Server-Sent Events en `GET /api/events` | El mismo JWT; la conexión se cierra al vencer | Eventos `notification` y `alert` | Latido cada 25 s |
| Navegador → imagen | HTTPS a `/api/studies/:id/image?t=...` | Token firmado de 10 minutos ligado al recurso | JPEG, PNG o WebP | — |

Dos detalles de esta tabla salieron de problemas reales. Con el HTTP/1.0 que nginx usa por defecto
hacia el upstream, el ingreso de Container Apps respondía 426; por eso la plantilla fija
`proxy_http_version 1.1`. Y como una etiqueta `<img>` no puede mandar el encabezado `Authorization`,
las imágenes se piden con un token corto en la dirección, parecido a una SAS de Azure pero emitido por
el backend después de comprobar el acceso.

Los clientes también consultan de forma periódica, como respaldo del tiempo real o donde no lo hay:

| Qué | Cada cuánto |
|---|---|
| Campana de la web | 30 s (y al instante con el flujo SSE) |
| Alertas urgentes en la web | 30 s de respaldo si el flujo se corta |
| Panel del médico y mensajes sin leer del menú | 60 s |
| Anuncios de mantenimiento en la web | 5 min |
| Avisos y mensajes en la app abierta | 60 s |
| Avisos con la app cerrada | Tarea de Android de 15 min como mínimo; el sistema decide el momento |

## 5. Flujos principales

### 5.1 Subir un ECG y recibir el prediagnóstico

La foto se guarda antes de llamar a la IA. Si la inferencia falla o tarda más de 20 s, el estudio queda
«no procesado» con el motivo, la foto sigue disponible y el médico puede pedir un reanálisis.

```mermaid
sequenceDiagram
  participant C as App o web
  participant B as Backend
  participant S as Blob Storage
  participant I as IA
  participant D as PostgreSQL
  C->>B: POST /api/studies (foto)
  B->>B: sesión, rol y acceso al paciente
  B->>S: guarda la foto (contenedor ecg)
  B->>D: estudio en estado procesando
  B->>I: POST /predict (foto, X-Service-Key)
  I-->>B: clase, mediciones, hallazgos, imágenes
  B->>S: guarda las imágenes del procesamiento
  B->>D: predicción y estado prediagnosticado
  B->>B: regla de riesgo: ¿alerta urgente?
  B-->>C: estudio (el paciente no recibe la predicción)
```

Si el que sube es el paciente, la respuesta que recibe no trae la clase, las probabilidades, los
hallazgos ni las mediciones: sólo el estado del estudio y, si es de riesgo alto, una alerta con
precauciones. El servidor arma esa vista reducida en `patientStudyView` (`services/studies.ts`).

### 5.2 Validación del médico

Un estudio pasa por cuatro estados. El médico lo cierra con una de tres acciones: autorizar (la clase
de la IA queda como final), negar (queda Normal) o corregir (elige otra clase del modelo o una categoría
agregada por los médicos; si es agregada, marca en qué derivaciones vio el hallazgo).

```mermaid
stateDiagram-v2
  [*] --> procesando: foto guardada
  procesando --> prediagnosticado: la IA respondió
  procesando --> no_procesado: la IA rechazó la foto o no respondió
  no_procesado --> prediagnosticado: reanálisis con distribución corregida
  prediagnosticado --> prediagnosticado: reanálisis
  prediagnosticado --> validado: autorizar, negar o corregir
  no_procesado --> validado: el médico decide sin prediagnóstico
  validado --> validado: otra validación reemplaza la anterior
  validado --> [*]
```

Un estudio validado ya forma parte del expediente: no se puede borrar ni volver a analizar. La API sí
acepta otra validación sobre uno ya validado; la nueva reemplaza a la anterior en la tabla
`validations` y sólo la bitácora conserva las dos (documento 06). Un estudio sin validar lo puede
borrar el médico con acceso o el administrador, con un motivo obligatorio que queda en la bitácora.

### 5.3 Acceso en dos pasos

La contraseña sola no abre sesión. El primer paso (`POST /api/auth/login`) devuelve un token intermedio
de 10 minutos; el segundo (`POST /api/auth/mfa/verify`) cambia ese token y el código de seis dígitos
del autenticador por la sesión. El médico da el código en cada acceso. El paciente lo da sólo en un
teléfono nuevo: después el teléfono queda como dispositivo de confianza. El documento 04 detalla el
flujo, la activación de cuentas y los controles.

### 5.4 Alerta de riesgo alto

Un estudio es de riesgo alto si la IA ve infarto agudo con 60 % o más de confianza, o si la frecuencia
medida es de 130 lpm o más o de 40 o menos, o si el QTc es de 500 ms o más. Es la misma regla que ordena
la cola del panel (`services/risk.ts`).

```mermaid
sequenceDiagram
  participant P as App del paciente
  participant B as Backend
  participant W as Web del médico
  W->>B: GET /api/events (abierto todo el tiempo)
  P->>B: POST /api/studies (foto)
  B->>B: prediagnóstico de riesgo alto
  B->>B: notificación study_urgent a cada médico con acceso
  B-->>W: evento alert
  W->>W: alerta a pantalla completa, alarma y título parpadeando
  B-->>P: estudio con alert (precauciones, sin diagnóstico)
  W->>B: POST /api/alerts/:id/ack (queda en bitácora)
```

El médico que subió la foto no recibe su propia alerta. Una alerta cuyo estudio ya se validó o se
borró deja de estar pendiente sola. Las conexiones abiertas viven en la memoria del backend, lo que
funciona mientras haya una sola réplica.

### 5.5 Reanálisis con la distribución corregida

Si la IA ubicó mal la cuadrícula, el médico abre «Ajustar derivaciones», mueve las cuatro esquinas y
las líneas de filas y columnas sobre la foto y pide un nuevo análisis. La web calcula con una
homografía (`lib/homography.ts`) qué fracción de la cuadrícula es cada línea, aunque la foto esté en
perspectiva. El backend vuelve a leer la foto guardada y se la manda a la IA con el campo `layout`; la
IA no detecta nada y usa esa distribución. La predicción anterior se reemplaza y el cambio queda en la
bitácora.

### 5.6 Avisos al paciente

Cada evento que le importa al paciente (su ECG revisado, una receta firmada, una cita, un mensaje, un
cambio de médico, un anuncio, una alerta) crea una fila en la tabla `notifications`. La app no recibe
push de un servidor: consulta esa tabla y convierte lo nuevo en notificaciones del teléfono. El texto
nunca lleva el diagnóstico, porque se ve en la pantalla bloqueada. Las alertas urgentes van por un canal
de Android de importancia máxima.

## 6. Decisiones de arquitectura

| Decisión | Alternativa descartada | Por qué |
|---|---|---|
| Backend en Node, Express y TypeScript | Laravel (el plan de junio) | La API de referencia en Node ya existía, estaba probada contra el contrato OpenAPI y compartía lenguaje con la web y la app. No había un backend Laravel funcionando (`backend/` sólo tiene un README) |
| App con React Native y Expo | Kotlin nativo (ADR-007) | El entorno no tenía JDK ni SDK de Android cuando se decidió, y Expo corre en web y Android desde una base con pruebas en Jest. El proyecto Kotlin de `mobile/app/` quedó como plantilla vacía |
| Visión clásica más XGBoost | Red neuronal convolucional | 927 imágenes, que resultaron ser 490 ECG distintos, no alcanzan para una red profunda sin sobreajuste; XGBoost con características físicas se explica al médico y corre en CPU en milisegundos |
| IA en un contenedor aparte, sin entrada pública | Integrarla al backend | Otro lenguaje, otra memoria, sin estado y aislada de internet |
| Azure Container Apps | App Service, máquina virtual | Un solo servicio para los tres contenedores, escala a cero para la web, red interna para la IA y facturación por uso dentro de Azure for Students |
| Persistencia detrás de la interfaz `Store` | Acceso directo a la base desde las rutas | Las pruebas corren en memoria sin base; una prueba de contrato ejecuta los mismos casos contra PostgreSQL 16 real |
| Esquema aplicado al arrancar, idempotente | Herramienta de migraciones | Un solo archivo `schema.sql` con `CREATE ... IF NOT EXISTS` y `ALTER ... ADD COLUMN IF NOT EXISTS`; cada ronda agrega su bloque al final |
| Backend con una réplica fija | Autoescalado | El contador de intentos fallidos y las conexiones SSE viven en memoria; con una réplica son correctos |
| Segundo factor TOTP en el backend | Azure Entra External ID | El tenant no existía y OIDC obligaba a rehacer el acceso de la web y la app |
| Enlaces firmados de 10 minutos para imágenes | Blobs públicos o SAS directas | El acceso se comprueba antes de emitir el enlace y no se expone la cuenta de almacenamiento |
| Server-Sent Events para las alertas | WebSocket, consulta cada 30 s | Sólo hace falta del servidor al navegador; SSE viaja por HTTP normal a través de nginx y del ingreso |
| Avisos del teléfono sin Firebase | Push con Firebase Cloud Messaging | Sin cuenta externa ni credenciales; a cambio, un aviso con la app cerrada puede tardar de 15 minutos a un par de horas |
| Web y API en el mismo origen con el proxy de nginx | CORS entre dominios | Menos configuración y deja lista una futura sesión en cookie `SameSite` |
| Modelo versionado en git y copiado a la imagen | Entrenar dentro del build de Docker | La imagen corresponde a métricas conocidas y el build no necesita el dataset |

## 7. Diseño contra lo construido

El documento del proyecto (`docs/CardioDetect_Proyecto.md`, junio) y el modelo de seguridad
(`docs/SEGURIDAD.md`, 1 de septiembre) describen una arquitectura que no se construyó completa. La
diferencia importa en la defensa, porque se puede comprobar en minutos.

| Diseño | Construido | Motivo |
|---|---|---|
| Backend en Laravel | Node, Express y TypeScript | Sección 6 |
| App en Kotlin | React Native con Expo | Sección 6 |
| Azure App Service | Azure Container Apps | Un servicio para los tres contenedores y red interna para la IA |
| Identidad en Azure Entra External ID | JWT propios con TOTP en el backend | Sección 6 |
| Firma de recetas con TOTP dedicado y cédula verificada | Contraseña de firma; la cédula no se verifica | Pendiente (brechas 1 y 23 del documento 04) |
| Secretos en Key Vault | Secretos de cada Container App | Pendiente (brecha 15) |
| Firewall de aplicaciones web (WAF) | No existe | No se construyó |
| Tablas `doctors` y `patients` 1 a 1 con `users` | `users.full_name` y `patients` con `user_id` opcional | El médico da de alta al paciente antes de que tenga cuenta (documento 06) |
| Pipeline de IA por capas 1 a 9 con CNN opcional | Lector de fotos por papel milimétrico y XGBoost | El pipeline por capas se equivocaba con fotos reales (documento 01, sección 6) |
| Unas 360 características con `neurokit2` | 299 características propias | Documento 01, sección 9 |

## 8. Atributos de calidad

**Rendimiento.** El requisito RNF-05 pide menos de 5 s por análisis en CPU. La predicción completa de
una foto tarda de 3.2 a 4.3 s en la PC de desarrollo; casi todo se va en la lectura de la foto, y
XGBoost clasifica en unos 0.2 ms. El backend espera a la IA 20 s como máximo y nginx 120 s.

**Disponibilidad.** No hay redundancia. La IA y el backend corren en una réplica cada uno; la web
escala de 0 a 2 réplicas, así que la primera visita tras un rato sin uso tarda unos segundos mientras
arranca el contenedor. PostgreSQL es un servidor B1ms sin alta disponibilidad, con respaldos de 7 días
y sin copia en otra región. No hay un acuerdo de nivel de servicio.

**Escalabilidad.** El sistema no puede escalar el backend horizontalmente sin cambios: el bloqueo por
intentos fallidos y las conexiones SSE están en memoria. Para dos o más réplicas harían falta un canal
compartido (PostgreSQL `LISTEN/NOTIFY` o Redis) y el contador en la base. La IA sí podría escalar, porque
no guarda estado.

**Seguridad.** Segundo factor obligatorio, autorización por paciente en cada consulta, IA sin entrada
pública, imágenes con enlaces firmados y un backend que no arranca con secretos de demostración. El
análisis del 24 de septiembre encontró 25 brechas, ninguna crítica; el documento 04 las lista con su
plan de corrección.

**Mantenibilidad y pruebas.** Al 24 de septiembre: 150 pruebas de la IA (pytest), 222 del backend más
3 escenarios BDD, 69 de la web, 71 de la app y 2 recorridos de punta a punta con Playwright. El flujo de
CI (`.github/workflows/ci.yml`) corre todo eso, construye las tres imágenes y hace una prueba de humo de
la IA. El trabajo de despliegue del CI está preparado pero no se ejecuta: el despliegue se hace con los
scripts de `infra/azure/`.

**Portabilidad.** `web/docker-compose.yml` levanta el sistema completo en una PC (PostgreSQL, IA,
backend y web) con el mismo código que corre en Azure. Sin `DATABASE_URL`, el backend usa el almacén en
memoria.

## 9. Estructura del repositorio

| Carpeta o archivo | Qué contiene |
|---|---|
| `ai/` | Servicio de IA: lector de fotos, mediciones, características, entrenamiento, servicio FastAPI, pruebas y el modelo versionado en `outputs/model/` |
| `ai/data/`, `ai/outputs/` (salvo el modelo) | Dataset y resultados; fuera de git |
| `ai/legacy/` | Scripts de junio superados |
| `web/backend/` | API: `src/` (rutas, servicios, almacén, autenticación), `tests/` (Vitest y Cucumber) |
| `web/frontend/` | Web: `src/pages`, `src/components`, `e2e/` (Playwright), `nginx.conf.template` |
| `web/docker-compose.yml` | Entorno local completo |
| `mobile/expo-app/` | App del paciente: `App.tsx`, `src/screens`, `src/components`, `scripts/actualizar-apk.ps1` |
| `mobile/app/` | Plantilla Kotlin vacía de Android Studio (sin uso) |
| `backend/` | Sólo un README del backend Laravel que no se construyó |
| `shared/` | Logo, mascota, ícono de la app y tokens de diseño |
| `infra/azure/` | Scripts de despliegue y de prueba en Azure |
| `.github/workflows/ci.yml` | Integración continua |
| `docs/api/` | Contratos OpenAPI del backend y de la IA, colección de Postman |
| `docs/cambios/` | Registro de cada ronda de cambios |
| `docs/estudio/` | Estos documentos de estudio |
| `docs/SEGURIDAD.md`, `docs/CONTEXTO-SESION.md` | Modelo de seguridad y contexto de trabajo |
| `tesina/`, `docs/reporte-titulacion/`, `docs/proyecto-doc/` | Documentos académicos |

## 10. Límites conocidos

La arquitectura tiene tres límites que conviene decir antes de que alguien los pregunte. Es de una
sola réplica, sin redundancia, así que un reinicio del backend deja el sistema fuera unos segundos y
cierra las conexiones de tiempo real. La infraestructura se creó con comandos y scripts, no con
infraestructura como código (Bicep o Terraform): recrearla en otra suscripción exige seguir los scripts
en orden. Y el modelo de IA se entrenó con escaneos limpios de un solo dataset que, además, repite
archivos (927 imágenes, 490 distintas; sólo 30 infartos distintos): su exactitud en fotos reales de
celular no está medida y la del dataset se tuvo que recalcular sin esa fuga (documento 01).

## 11. Tecnologías y para qué se usó cada una

Esta sección reúne en un solo lugar todas las tecnologías del proyecto. La primera tabla es la pila
que corre en producción; la segunda, las herramientas con que se construyó, probó, desplegó y
documentó. El detalle de librerías, clases y funciones está en cada documento: el 01 (sección 3) y el
07 (sección 2) para la IA y la visión, el 04 (sección 5) para la seguridad, el 05 (sección 17) para el
backend, la web y la app, y el 08 (sección 2) para la base de datos.

### 11.1 La pila del sistema

| Capa | Tecnología | Versión | Para qué se usó | Por qué ésta |
|---|---|---|---|---|
| IA | Python | 3.12 | Lenguaje del servicio de IA | Las librerías científicas y de visión están en Python |
| IA | OpenCV, NumPy y SciPy | 4.13, 2.4.4 y 1.17.1 | Leer la foto: cuadrícula, trazo, pulso y derivaciones (documento 07) | Visión clásica en C++ rápida y sin entrenamiento |
| IA | NeuroKit2 | 0.2.13 | Limpiar la señal y encontrar los picos R para las características | Caja de herramientas publicada para señales fisiológicas |
| IA | pandas | 2.3.3 | Tablas del dataset y de las 299 características | Estándar para datos tabulares |
| IA | scikit-learn | 1.8.0 | Particiones, validación cruzada, métricas y modelos de comparación | Estándar de evaluación |
| IA | XGBoost | 3.3.0 | El clasificador de cuatro clases | Maneja faltantes sin imputar, entrena en CPU y se explica por característica (sección 6) |
| IA | FastAPI y Uvicorn | 0.138.0 y 0.49.0 | Servicio HTTP `POST /predict` y `GET /health` | Valida tipos y publica su contrato OpenAPI |
| Backend | Node.js y TypeScript | 20 y 5.9.3 | Lenguaje y entorno de la API | Mismo lenguaje que la web y la app; la API de referencia ya existía |
| Backend | Express | 4.22.2 | Rutas, middleware y respuestas JSON | Marco mínimo y conocido |
| Backend | zod | 3.25.76 | Validar cada petición | Esquemas declarativos con errores por campo |
| Backend | `pg` | 8.23.0 | Conexión a PostgreSQL | Cliente oficial de facto, con pool y consultas parametrizadas |
| Backend | `jsonwebtoken`, `qrcode`, `node:crypto` | 9.0.3, 1.5.4 | Sesiones, QR del autenticador, contraseñas, TOTP y cifrado | Primitivas estándar; nada criptográfico propio |
| Backend | `@azure/storage-blob` y `@azure/identity` | 12.33.0 y 4.13.2 | Guardar fotos y adjuntos con la identidad administrada | SDK oficial de Azure |
| Backend | Server-Sent Events | | Alertas de riesgo alto en tiempo real a la web | Sólo hace falta del servidor al navegador (sección 6) |
| Web | React y React Router | 18.3.1 y 6.30.4 | Interfaz del médico y del administrador como SPA | Componentes y rutas del lado del cliente |
| Web | Vite | 5.4.21 | Servidor de desarrollo y compilación | Rápido y con proxy al backend |
| Web | nginx | 1.27 | Servir la web y reenviar `/api/` al backend | Un solo origen para el navegador, sin CORS |
| App | React Native y Expo | 0.86.0 y SDK 57 | App Android del paciente | Mismo lenguaje que la web; corre en web para pruebas y capturas |
| App | ML Kit Document Scanner | 5.0.0 (paquete de Infinite Red) | Escanear la hoja en el teléfono | Detecta, endereza y recorta la hoja antes de subirla |
| App | `expo-secure-store`, `expo-notifications`, `expo-background-task`, `expo-image-picker` | SDK 57 | Sesión cifrada, avisos locales, revisión en segundo plano, cámara y galería | Módulos oficiales de Expo, sin servicios externos |
| Datos | PostgreSQL | 16 | Base de datos de la aplicación (documento 08) | Relacional, con JSONB, enumerados e índices parciales; servicio administrado en Azure |
| Datos | Azure Blob Storage | | Fotos de ECG (90 días), adjuntos, fotos de perfil e imágenes de anuncios | Almacén de objetos barato con regla de borrado automático |
| Nube | Azure Container Apps | | Ejecutar los tres contenedores | Un servicio para los tres, red interna para la IA y pago por uso (sección 6) |
| Nube | Azure Container Registry | | Guardar las imágenes `cardio-ia`, `cardio-back` y `cardio-front` | Registro privado junto a Container Apps |
| Nube | Log Analytics | | Registros de los contenedores | Viene con el entorno de Container Apps |
| Contenedores | Docker | | Empaquetar cada componente con sus dependencias | La misma imagen en la PC, en el CI y en Azure |

### 11.2 Las herramientas de trabajo

| Herramienta | Para qué se usó |
|---|---|
| Git y GitHub | Versionar todo el repositorio, revisar el historial y publicar los APK como releases (`v1.4.0-movil`) |
| GitHub Actions | Integración continua: en cada push, siete trabajos de prueba y construcción (IA, backend, API, web, punta a punta, app e imágenes Docker) y uno de despliegue que sigue inactivo (documento 03, sección 10) |
| Docker Desktop y Docker Compose | Construir las imágenes y levantar el sistema completo en local (`web/docker-compose.yml`) |
| Azure CLI y PowerShell | Crear y actualizar los recursos con los scripts `infra/azure/redeploy-vN.ps1`, la prueba de humo y las consultas de sólo lectura |
| Android Studio (JDK 21 y SDK de Android), Gradle y `adb` | Compilar, firmar e instalar el APK (`scripts/actualizar-apk.ps1`) |
| Expo CLI | Correr la app en desarrollo y regenerar el proyecto Android con `expo prebuild` |
| pytest | 150 pruebas del módulo de IA con su cobertura |
| Vitest, Supertest, Testing Library y Cucumber | Pruebas del backend y de la web, incluidas las de contrato y los escenarios BDD |
| Jest y Testing Library de React Native | Pruebas de la app |
| Playwright | Recorridos de punta a punta de la web y capturas de pantalla para los documentos |
| Postman y Newman | Colección de pruebas de la API por la red (`docs/api/postman/`), que el CI corre con Newman |
| Azurite | Emulador de Blob Storage para probar `AzureBlobStorage` en el CI |
| OpenAPI 3 | Contratos del backend (`docs/api/openapi.yaml`) y de la IA (`docs/api/ia-openapi.yaml`) |
| Jupyter | Notebook de defensa del modelo, generado y ejecutado con `build_notebook.py` |
| Figma | Diseños de las pantallas de la web y de la app (`web/diseno-figma/`, `mobile/diseno-figma/`) |
| Google Forms | Las encuestas del Project Charter |
| python-docx y Microsoft Word | Generar los documentos formales (Charter, documento técnico, enmaquetado, pruebas, reporte) y sus PDF |
| Markdown, Mermaid y KaTeX | Estos documentos de estudio, con sus diagramas y fórmulas, impresos a PDF con Playwright (`docs/estudio/build.py`) |
| Obsidian | Notas y borradores de la tesina (`tesina/`) |
| Claude Pro | Asistente de programación y de redacción usado desde junio (su costo está en el Project Charter) |
