# Contexto para continuar — CardioDetect

> Estado al **2026-10-06**. Léelo al empezar una sesión nueva.
> Los cambios de cada ronda se describen en [`cambios/`](cambios/).
> **Aquí no hay contraseñas:** están en `C:\Users\diego\.cardiodetect\` (fuera del repo, que es privado).
> `azure-secrets.env` guarda los secretos que usa Azure; `credenciales.txt`, los accesos en claro;
> `android-firma.keystore`, la clave con la que se firma el APK (sin ella no se puede publicar una
> actualización que se instale encima de la app ya instalada).

---

## 1. Dónde estamos

El sistema está **desplegado y funcionando en Azure**, y la app móvil está instalada en el teléfono de
Diego (Galaxy M35, Android 16). Hubo dos rondas de pedidos, la del 2026-09-12 y la del 2026-09-13.
Las dos están implementadas, desplegadas y subidas a `origin/master`.

### Ronda 2026-09-12

| Pedido | Dónde quedó |
|---|---|
| Editar datos del paciente, fecha de nacimiento y edad automática | Web → paciente → pestaña **Datos** · `PUT /api/patients/:id` |
| Expedientes: notas, imágenes, PDF y ECG | Web → pestaña **Expediente** · notas con médico, fecha y hora puestas por el servidor; archivos validados por contenido |
| La foto del ECG no se veía | Resuelto: se guarda en Blob Storage y se sirve con enlace firmado |
| Guardar imágenes 90 días en Azure | Regla de ciclo de vida `borrar-ecg-90-dias` en el contenedor `ecg` |
| Teclado tapaba el login (móvil) | `KeyboardAvoidingView` + `ScrollView` |
| Logo y mascota | `shared/brand/` (logo, mascota "Cardi", ícono de app); usados en web y móvil |
| Barra inferior del móvil chica y sin íconos | 60 px, íconos SVG, respeta la barra de gestos |
| Recetas del paciente en la web | Pestaña **Recetas**: catálogo, borrador y firma; botón "Crear receta" en el estudio |
| Cámara en vez de galería y recorte automático del ECG | **Escáner ML Kit** (detecta la hoja y recorta); respaldo: cámara con recorte 4:3 |
| Imágenes de cómo se obtiene la señal | Estudio → "¿Cómo se obtiene la señal?" (`web/frontend/public/pipeline/`) |
| Calendario con citas (web) | Menú **Calendario** + editor del horario de atención |
| Solicitar cita desde la app con autorización automática | Pestaña **Citas**: sólo huecos libres; la cita se confirma al momento |
| Editar información del doctor, foto, correo, teléfono, emergencia | Menú **Mi perfil** · `GET/PUT /api/doctor/profile`, `POST /api/doctor/profile/photo` |

### Ronda 2026-09-13 (código `f4325b8`, documentación `860a194`; desplegada y subida a GitHub el mismo día)

Detalle en [`cambios/2026-09-13-verificacion-y-alta-de-pacientes.md`](cambios/2026-09-13-verificacion-y-alta-de-pacientes.md).

| Pedido | Dónde quedó |
|---|---|
| Error crítico al subir el ECG escaneado ("Unsupported FormDataPart implementation") | Causa: desde el SDK 52 el `fetch` global es `expo/fetch`, que no acepta las partes `{uri,name,type}` de React Native. `mobile/expo-app/src/api.ts` → `postForm` usa `XMLHttpRequest` (el de RN) para multipart. **Diego lo verificó en su teléfono el 2026-09-13: escanear y subir funciona** |
| Verificación en dos pasos del médico (Google Authenticator) | Web: `pages/Login.tsx` (QR + clave la primera vez, código en cada acceso). Backend: `auth/totp.ts` (RFC 6238 sin dependencias), `routes/auth.ts` (`/auth/mfa/verify`) |
| App móvil: segundo factor sólo en teléfono nuevo | Tras el código, el servidor entrega un `device_token` (se guarda su SHA-256 en `trusted_devices`); el teléfono lo guarda en SecureStore (`src/deviceTrust.ts`) |
| Visor de las imágenes de "¿Cómo se obtiene la señal?" dentro de la página | `components/ImageViewer.tsx` (botón ×, Esc o clic fuera) |
| Alta de paciente desde la barra lateral, con correo | Menú **Nuevo paciente** → `pages/NewPatient.tsx` · `POST /api/patients` (ficha: CURP, tipo de sangre, peso/talla, antecedentes heredofamiliares, medicamentos…) |
| Primer acceso del paciente registrado por el médico: contraseña + autenticador | Al dar de alta se muestra **una vez** un código de activación (vence en 7 días; se regenera en «Datos del paciente»). App: «Activar mi cuenta» → código → contraseña → autenticador (`screens/ActivateScreen.tsx`) · `/auth/activation/start` y `/complete` |

Decisiones: el secreto TOTP se guarda cifrado (AES-256-GCM, clave `MFA_ENCRYPTION_KEY` o derivada de `JWT_SECRET`);
un código no se acepta dos veces; 5 códigos erróneos bloquean 15 min (contador en memoria: vale porque el backend
tiene 1 réplica). El código de activación existe para que nadie active la cuenta de otro sólo con conocer su correo.

**Despliegue (2026-09-13, `infra/azure/redeploy-v3.ps1`):**
1. Backend `cardio-back:v3` y frontend `cardio-front:v4` en Azure. El esquema de PostgreSQL se amplió
   solo al arrancar (columnas en `users` y `patients`, tabla `trusted_devices`); `/health` respondió
   `ia_connected: true`.
2. Verificación sin sesión, todo correcto: el login del médico y el del paciente ya no dan sesión con la
   contraseña sola (ambos piden configurar el autenticador); la activación con código falso responde 401;
   el alta de paciente sin sesión responde 401; la web publicada ya muestra «Nuevo paciente».
3. **Diego** configura Google Authenticator en su siguiente acceso a la web (QR en pantalla). **María**
   (paciente de prueba) lo configura en su siguiente acceso desde la app.
4. La prueba de punta a punta con sesión (`e2e-v2.ps1 -CodigoMedico …`) necesita el código del autenticador
   de Diego: el agente no puede completar el segundo paso con su cuenta sin quedarse con su secreto.
   **Diego decidió posponerla** (2026-09-13); no insistir hasta que él la retome.
5. APK nuevo compilado con `prebuild --clean` + `assembleRelease` (16 min, 31 MB) e instalado por USB en
   el Galaxy M35 el 2026-09-13 a las 10:38 (`mx.ceti.cardiodetect`, versionName 1.0.0, versionCode 1).
   Apunta al backend de Azure ya desplegado.

### Ronda 2026-09-18, tarde y noche (commits `f51eb7b` y `94ff2e6`, desplegada el mismo día)

Detalle en [`cambios/2026-09-18-cuadricula-del-ecg.md`](cambios/2026-09-18-cuadricula-del-ecg.md) y
[`cambios/2026-09-18-avisos-y-anuncios.md`](cambios/2026-09-18-avisos-y-anuncios.md).

| Pedido | Dónde quedó |
|---|---|
| La IA no ubicaba la cuadrícula en una foto de pantalla y corría las derivaciones una fila | `ai/ecg_grid.py` (capa 2): marco de la cuadrícula, foto enderezada al lienzo del dataset; pestaña «Cuadrícula ubicada» en el estudio |
| Teclado tapaba el campo en Mensajes (app) | `src/useKeyboardOverlap.ts` |
| Editar teléfono, contacto de emergencia y alergias en la app | Perfil → «Editar mis datos» · `PUT /api/me/profile` |
| Alarma sin permiso mostraba error | Abre los ajustes de la app en el teléfono |
| Cancelar cita usaba el cuadro del navegador | `components/Feedback.tsx` (diálogo y avisos propios) |
| Ojito y confirmación de contraseñas en el panel de administración | `components/PasswordField.tsx`, `pages/Admin.tsx` |
| Transferir paciente a otro médico, con avisos al médico y al paciente | Expediente → «Transferir paciente» · `POST /api/patients/:id/transfer` |
| Avisos al teléfono del paciente (ECG revisado, receta, citas…) | `src/notifications.ts` (notificaciones locales + tarea en segundo plano, sin Firebase) |
| Anuncios del administrador con mensaje extendido | Administración → «Anuncios» · `/api/admin/announcements` |
| La web se quedaba en blanco a los 15 min | `api.ts` renueva el acceso con el `refresh_token` (sessionStorage); si no puede, vuelve al login con aviso |
| Limpiar notificaciones; abrir una la quita | Campana: «Limpiar todas», ×, `DELETE /api/notifications[/:id]` |
| Categoría nueva: marcar en qué derivación se vio | Ventana con la foto y los 13 recuadros · `leads` al validar |
| Acomodar a mano las 12 derivaciones y volver a analizar (opcional) | Estudio → «Ajustar derivaciones…» · `POST /api/studies/:id/reanalyze` · campo `layout` de la IA |

Detalle de las últimas cuatro en [`cambios/2026-09-18-derivaciones-y-sesion.md`](cambios/2026-09-18-derivaciones-y-sesion.md).

**Desplegada** con `infra/azure/redeploy-v5.ps1`: IA `v3`, backend `v5`, frontend `v6`; todas las comprobaciones
sin sesión en verde y `/health` con `ia_connected: true`. APK 1.2.0 (versionCode 3) compilado con
`prebuild --clean` (se agregaron `expo-notifications`, `expo-background-task` y `expo-task-manager`) e
instalado como actualización en el Galaxy M35 el 2026-09-18 a las 17:59 (`firstInstallTime` del 12 de septiembre:
los datos y la sesión se conservaron). La app arrancó sin errores; falta que Diego acepte el permiso de
notificaciones y pruebe los avisos, el teclado de Mensajes y la edición del perfil en el teléfono.

Commits `f51eb7b`, `94ff2e6` y `d4f70a3` subidos a `origin/master` el 2026-09-18.

**Documento explicativo del modelo de IA** (Claude Docs, 2026-09-18): «CardioDetect — El modelo de IA, de la
foto al prediagnóstico», https://claude.ai/code/artifact/2e182c13-b86f-425d-8c1f-a029585a4edd. Resume el
notebook y el código: datos, capas del reconocimiento, calibración, características, elección de XGBoost,
validez, resultados del modelo 1.1.0, servicio y limitaciones. Queda una pregunta abierta en el documento:
el modelo desplegado usa las 299 características, aunque el notebook recomendó sólo las 247 de morfología.

### Ronda 2026-09-23/24 (desplegada el 2026-09-24)

Detalle en [`cambios/2026-09-23-eliminar-estudios.md`](cambios/2026-09-23-eliminar-estudios.md) y
[`cambios/2026-09-23-lector-de-fotos-y-mediciones.md`](cambios/2026-09-23-lector-de-fotos-y-mediciones.md).

| Pedido | Dónde quedó |
|---|---|
| Eliminar un ECG cuando se usó la cámara para algo indebido | Estudio → «Eliminar estudio» (médico) y Administración → «Estudios» · `DELETE /api/studies/:id` con motivo; un estudio validado no se borra |
| Una cara salió como ECG (la IA tomó la ceja por trazo) | Lector nuevo `ai/ecg_photo.py`: sin papel milimétrico la foto se rechaza (`no_grid`) |
| Hoja doblada: ruido y derivaciones corridas | El lector sigue cada fila y reconoce 3×4 y 6×2 con sus tiras de ritmo; una fila partida toma los extremos de la fila completa más cercana; si no se puede, pide otra foto |
| Mostrar FC, PR, QRS, QT/QTc y ejes P/QRS/T | `ai/ecg_measure.py` · campo `measurements` · tarjeta «Mediciones del trazo» en el estudio |
| Panel sin estadísticas, con la cola de riesgo | `pages/Dashboard.tsx` · `GET /api/dashboard/overview` |
| Chat como WhatsApp | Menú **Mensajes** (`/mensajes`) · `GET /api/messages/threads` |
| Pacientes con el nombre y botones a un lado | `pages/Patients.tsx` (Expediente, Subir ECG, Mensaje, Cita, Receta) |

Modelo **1.2.0**: entrenado con el dataset leído por el lector nuevo (exactitud 0.968, sensibilidad MI 1.00).
Las fotos reales subidas desde la app se bajaron de Blob Storage a `ai/data/fotos_reales/` (fuera de git)
para probar: de 18 hojas se leyeron 14 en su formato correcto; la cara y una captura se rechazan.
El equipo del hospital imprime a **2.5 mm/mV** y en 3×4 con 3 tiras de ritmo: el lector mide la ganancia con el pulso.

**Desplegada** con `infra/azure/redeploy-v6.ps1`: IA `v4` (revisión `ca-cardio-ia--0000004`), backend `v6`
(`--0000006`), frontend `v7` (`--0000007`); comprobaciones sin sesión en verde y `ia_connected: true`.
El backend agregó al arrancar `predictions.measurements` y `studies.ia_error`. APK **1.3.0** (versionCode 4,
universal) publicado en GitHub como release `v1.3.0-movil`; se instala encima del 1.2.0 (misma firma).

### Ronda 2026-09-24, tarde (desplegada el mismo día)

Detalle en [`cambios/2026-09-24-alertas-de-riesgo-alto.md`](cambios/2026-09-24-alertas-de-riesgo-alto.md).
El paciente ya no recibe el prediagnóstico de la IA (el servidor devuelve `PatientStudy`). Si el estudio
es de riesgo alto (regla de la cola del panel, `web/backend/src/services/risk.ts`), el paciente ve a
pantalla completa que podría ser grave y qué precauciones tomar, y los médicos con acceso reciben una
alerta en tiempo real a pantalla completa (Server-Sent Events, `GET /api/events`) que queda en la
bitácora al verla. Contrato OpenAPI 0.7.0.

**Desplegada** con `infra/azure/redeploy-v7.ps1`: backend `v7` (`--0000007`) y frontend `v8`
(`--0000008`); la IA sigue en `v4`. Humo 8/8. APK **1.4.0** (versionCode 5, universal, misma firma)
publicado como release `v1.4.0-movil` e instalado en el Galaxy M35 de Diego como actualización (1.3.0 → 1.4.0,
arrancó sin errores). Commits `c4c4bc7` (documentación), `c245bd7` (alertas) y `c0ddd4c` (despliegue).
Pendiente: que Diego pruebe con su sesión la alerta en tiempo real en Azure.

Ese mismo día se hizo el análisis de seguridad (25 brechas, sólo documentadas; está en el documento de
Seguridad de Claude Docs y en `docs/SEGURIDAD.md` sección 0.2) y se escribió
[`ia/CardioDetect_Modulo_IA.md`](ia/CardioDetect_Modulo_IA.md), el documento extenso del módulo de IA.

**Reporte de titulación (2026-09-24):** `docs/reporte-titulacion/` genera el reporte de proyecto o prototipo (sección 4.1 de la guía de titulación del CETI): `python build.py` y después `actualizar_indice_y_pdf.ps1` (Word actualiza índice y exporta PDF). 69 páginas.

### Del 27 de septiembre al 6 de octubre (sólo documentación; Azure sin cambios)

- **27-sep — fuga en la evaluación del modelo.** El dataset repite archivos (927 imágenes = 490 ECG; MI = 30
  archivos copiados hasta ocho veces). Sin fuga: exactitud 0.903 ± 0.019 y sensibilidad MI 0.60. Script
  `ai/evaluate_model.py`, resultados en `ai/outputs/model/evaluacion/` (fuera de git), explicación en
  `docs/ia/CardioDetect_Modulo_IA.md`. El modelo desplegado (1.2.0) no se reentrenó.
- **27-sep — documentos de estudio** en [`estudio/`](estudio/README.md) y corrección del e2e de Playwright
  (`f7e3742`).
- **29-sep — Charter 2.6** (interesados, RACI, cronograma, presupuesto) y corte 1 de la matriz diagnóstica.
- **5-oct — Charter 2.7 y 2.8, Reporte de titulación, Enmaquetado, Pruebas 1.2, Necesidades, Documento
  Técnico y README** al día: cifras sin fuga, sistema desplegado, sección 14 reducida, normas ISO de calidad
  (Charter 15.3, Reporte 2.2.8, Enmaquetado 14.6) y **gastos del proyecto** con el gasto real de Azure por
  medidor (Charter sección 26, Reporte 1.4.2). Cifras de costos: [`proyecto-doc/costos/`](proyecto-doc/costos/README.md).
  Gasto real: 26.60 USD del 12-sep al 4-oct, unos 40 USD al mes; el crédito alcanza hasta el 25-29 de
  noviembre. El 5-oct seguían en Azure IA `v4`, backend `v7` y frontend `v8`.
- **5-oct — CI en verde.** Se subió `f7e3742` (e2e) con `0a5773b` (`ai/evaluate_model.py`); la corrida
  37360187790 pasó los ocho trabajos. Suites locales: IA 150, backend 222 (+2 omitidas) y 3 escenarios
  BDD, web 69, móvil 71 (dos se vencen a 5 s con la máquina cargada; solas pasan), Playwright 2.
- **5-oct — documentos técnicos nuevos:** [`estudio/07-vision-artificial.md`](estudio/07-vision-artificial.md)
  (lector de fotos y pulso de calibración) y [`estudio/08-base-de-datos.md`](estudio/08-base-de-datos.md).
- **6-oct — Reporte de titulación al día (83 páginas).** Portada con el logo que puso Diego
  (`reporte-titulacion/CETI_Logo.png`, 8.73 cm) y fecha de octubre. Los seis diagramas se rehicieron con
  el sistema desplegado: [`reporte-titulacion/diagramas.py`](reporte-titulacion/diagramas.py) escribe
  `diagramas/rep-diag-*.svg` y los pasa a PNG con el Chromium de Playwright, más la gráfica de la ablación
  sin fuga (lee `ai/outputs/model/evaluacion/ablation.json`). Capturas nuevas de la app (el paciente ya
  no ve el prediagnóstico; alerta de riesgo alto) y de la alerta del médico, con
  `web/frontend/e2e-capturas/reporte-movil.spec.ts` y `reporte-alerta.spec.ts`. Se corrigió el texto
  del control de calibración (el 0.333 es con fuga; no se pudo repetir sin ella) y el nivel absoluto sin
  fuga (0.771, no 0.92); conjunto de datos: 928 imágenes, 927 leídas, 490 distintas.
  Para regenerar: `python diagramas.py`, `python build.py` y `actualizar_indice_y_pdf.ps1`.
  Las configuraciones de Playwright de las capturas se vencen al levantar el backend con `npx tsx`
  (más de 60 s): conviene levantar a mano el backend en :4300, la IA en :8011 y Expo web en :8082
  (con `web.output` en `"single"` en `app.json` mientras corre) o vite en :5373.

**Ramas:** sólo existe `master`. La rama `docs/documento-tecnico-expandido` tenía código (PostgreSQL,
imagen del ECG, cámara) y se fusionó el 2026-09-12. **No volver a trabajar código en ramas de documentación.**

---

## 2. Azure (suscripción Azure for Students)

Región **Mexico Central** (`mexicocentral`); la directiva de la suscripción sólo permite algunas regiones.

| Recurso | Nombre | Notas |
|---|---|---|
| Grupo de recursos | `rg-cardiodetect` | |
| Container Registry | `crcardiodetect2026` (Basic) | usuario admin desactivado; las apps descargan con identidad administrada |
| Entorno Container Apps | `cae-cardio` | **modo WorkloadProfiles** (perfil `Consumption`). Dominio `bluerock-fffacad9.mexicocentral.azurecontainerapps.io` |
| IA | `ca-cardio-ia` | ingress **interno** :8000, 1 réplica fija, imagen `cardio-ia:v4` (revisión `ca-cardio-ia--0000004`, 2026-09-24; **modelo 1.2.0**, lector de fotos `ecg_photo.py`) |
| Backend | `ca-cardio-back` | externo :4000, 1 réplica, imagen `cardio-back:v7` (revisión `ca-cardio-back--0000007`, 2026-09-24) |
| Frontend | `ca-cardio-front` | externo :80, 0-2 réplicas, imagen `cardio-front:v8` (revisión `ca-cardio-front--0000008`, 2026-09-24) |
| PostgreSQL | `psql-cardiodetect` | Flexible Server B1ms, PG 16, base `cardiodetect`, usuario `cardioadmin`, `azure.extensions=PGCRYPTO,CITEXT` |
| Storage | `stcardiodetect2026` | contenedores privados `ecg` (se borran a los 90 días) y `expedientes` (sin caducidad) |
| Log Analytics | `workspace-rgcardiodetectKHOz` | |
| Presupuesto | `presupuesto-cardiodetect` | 30 USD/mes, alertas 50 %, 90 % y previsto 100 %. El gasto real es de ~40 USD/mes: conviene subirlo a 45 |

**URLs**
- Web (médico): https://ca-cardio-front.bluerock-fffacad9.mexicocentral.azurecontainerapps.io
- API (app móvil): https://ca-cardio-back.bluerock-fffacad9.mexicocentral.azurecontainerapps.io/api

**Configuración del backend** (variables; los valores sensibles son *secrets* de la Container App):
`PORT`, `NODE_ENV=production`, `IA_URL=http://ca-cardio-ia`, `IA_SERVICE_KEY` (secreto `ia-key`),
`JWT_SECRET` (`jwt`), `SPECIAL_USER_PASSWORD` (`admin-pass`), `SPECIAL_USER_SIGNATURE` (`admin-sign`),
`PATIENT_USER_PASSWORD` (`patient-pass`), `DATABASE_URL` (`db-url`, con `sslmode=require`),
`CORS_ORIGINS=https://ca-cardio-front…`, `AZURE_STORAGE_ACCOUNT=stcardiodetect2026`,
`MFA_ENCRYPTION_KEY` (secreto `mfa-key`, desde 2026-09-13; **no cambiarlo**),
`ADMIN_PASSWORD` (secreto `admin-password`, desde 2026-09-18) y `ADMIN_EMAIL`. Sin `ADMIN_PASSWORD`
propia el backend **no arranca** en producción: el administrador da de alta médicos.
La IA lee `ECG_SERVICE_KEY` (secreto `ia-key`, mismo valor). El frontend lee `BACKEND_URL`.
La identidad del backend tiene el rol **Storage Blob Data Contributor** sobre la cuenta de Storage.

**Azure CLI:** `C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd`. Diego inicia sesión con
`az login --use-device-code` (el login normal falla por MFA).

---

## 3. Cómo redesplegar

Scripts en [`infra/azure/`](../infra/azure/) (leen los secretos de `azure-secrets.env`; rutas de esta PC):

| Script | Qué hace |
|---|---|
| `deploy-apps.ps1` | Creación inicial de las tres apps (ya ejecutado; referencia) |
| `redeploy-v2.ps1` | Despliegue del 2026-09-12 (PostgreSQL/Blob). Referencia: su prueba final inicia sesión sólo con contraseña y ya no funciona |
| `redeploy-v3.ps1` | Despliegue del 2026-09-13: backend `v3`, frontend `v4`, secreto `mfa-key`. Verifica sin completar el segundo paso de nadie |
| `redeploy-v4.ps1` | Despliegue del 2026-09-18 (mañana): IA `v2` (modelo 1.1.0), backend `v4`, frontend `v5`, secreto `admin-password` |
| `redeploy-v5.ps1` | Despliegue del 2026-09-18 (noche): IA `v3`, backend `v5`, frontend `v6`. Espera la IA sana antes del backend |
| `redeploy-v6.ps1` | Despliegue del 2026-09-24: IA `v4` (modelo 1.2.0, lector de fotos), backend `v6`, frontend `v7` |
| `redeploy-v7.ps1` | Despliegue del 2026-09-24 (tarde): backend `v7` y frontend `v8` (alertas de riesgo alto, paciente sin prediagnóstico). No toca la IA |
| `e2e-v2.ps1` | Prueba de punta a punta. Pide el código del autenticador: `.\e2e-v2.ps1 -CodigoMedico 123456 [-CodigoPaciente 654321]` |

Para la siguiente versión, copia `redeploy-v6.ps1` y sube las etiquetas (`$iaTag`, `$backTag`, `$frontTag`).
Antes, Docker Desktop tiene que estar abierto (si no, `docker compose build` no encuentra el motor).
**`MFA_ENCRYPTION_KEY` (secreto `mfa-key`) no se debe cambiar nunca**: con otra clave, todos los
autenticadores configurados dejan de servir.

Pasos a mano para una versión nueva:
1. `docker compose build backend frontend` en `web/` (imágenes `web-backend`, `web-frontend`).
2. `az acr login --name crcardiodetect2026`, `docker tag` a `crcardiodetect2026.azurecr.io/cardio-back:vN` y `docker push`.
3. `az containerapp update -n ca-cardio-back -g rg-cardiodetect --image crcardiodetect2026.azurecr.io/cardio-back:vN`.
4. Comprobar `GET /health` → `ia_connected: true` y correr `e2e-v2.ps1`.

---

## 4. Problemas ya resueltos (no repetirlos)

| Síntoma | Causa | Solución |
|---|---|---|
| `az acr build` → `TasksOperationsNotAllowed` | Azure for Students no permite ACR Tasks | Construir local con Docker y `docker push` |
| `ExpressEnvironmentFeatureNotSupported` | `az containerapp env create` creó un entorno **Express** | Crear con `--environment-mode WorkloadProfiles` |
| `/api` por el frontend → **426 Upgrade Required** | nginx habla HTTP/1.0 al upstream | `proxy_http_version 1.1` en `nginx.conf.template` |
| Backend nuevo no arranca; la revisión queda en "Activating" y sigue sirviendo la anterior | `extension "pgcrypto" is not allow-listed` | `azure.extensions=PGCRYPTO,CITEXT` en el servidor PostgreSQL |
| `prebuild --clean` → `EBUSY` al borrar `android/` | Una terminal tenía `android/` como directorio actual | Ejecutar desde `mobile/expo-app` y usar `Push-Location`/`Pop-Location` |
| APK: `Inconsistent JVM-target (17) and (21)` en el escáner | El módulo no fija Kotlin 17 con AGP 8+ | Plugin `mobile/expo-app/plugins/with-kotlin-jvm-17.js` |
| Contraseña rechazada en la web | El navegador autocompletó otra | Pegar la de `credenciales.txt` |
| App: subir el ECG escaneado → «Unsupported FormDataPart implementation» | En Expo SDK 57 el `fetch` global es `expo/fetch`, que no acepta partes `{uri,name,type}` | Multipart con `XMLHttpRequest` (`postForm` en `mobile/expo-app/src/api.ts`) |
| Preview `web-backend` se queda en "starting" sin imprimir nada | `tsx watch` se cuelga en esta PC | Usar la configuración `web-backend-sinwatch` de `.claude/launch.json` |
| `redeploy-v3.ps1` → «Falta MFA_ENCRYPTION_KEY» aunque se había agregado | `azure-secrets.env` no terminaba en salto de línea y `Add-Content` pegó la clave al final de `POSTGRES_ADMIN_PASSWORD` | Se separó la línea (copia en `azure-secrets.env.bak-20260913`). Al agregar un secreto, comprobar antes el salto de línea final |
| Comandos con `cd "D:\Proyecto Ceti"` bloqueados por el agente («Remove-Item on system path») | El filtro de seguridad malinterpreta la ruta con espacio | Usar `git -C "D:\Proyecto Ceti"`, `Push-Location` o rutas absolutas |
| `adb devices` → `unauthorized` | El teléfono no aceptó la huella de depuración USB | Desbloquear el teléfono y aceptar «Permitir depuración USB» |
| `actualizar-apk.ps1` se detiene en «Running prebuild» con `NativeCommandError` | En PowerShell 5.1, con la salida redirigida (`*>`), un aviso que `expo prebuild` escribe en stderr se vuelve error fatal (`$ErrorActionPreference = "Stop"`) | Correr el script sin redirigir, o `npx expo prebuild --platform android --clean` desde Bash, restaurar la clave y compilar con `gradlew.bat` |
| La web compila en `tsc --noEmit` pero `npm run build` falla | `tsc -b` usa la `lib` del tsconfig (anterior a ES2022): rechaza `Array.at()` | Correr `npm run build` antes de construir la imagen |

---

## 5. App móvil (Expo SDK 57, React Native 0.86)

- Identificador `mx.ceti.cardiodetect`. `mobile/expo-app/.env` (fuera de git) fija `EXPO_PUBLIC_API_URL` a la API de Azure.
- **Compilar e instalar** (PowerShell, desde `mobile/expo-app`):
  ```powershell
  $env:JAVA_HOME = 'D:\Androide\jbr'; $env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk"
  npx expo prebuild --platform android --clean --no-install
  Push-Location android; .\gradlew.bat assembleRelease -PreactNativeArchitectures=arm64-v8a; Pop-Location
  & "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" install -r android\app\build\outputs\apk\release\app-release.apk
  ```
  En el PATH sólo hay Java 8; hay que usar el JDK 21 de Android Studio. Primer build ~20 min, APK ~30 MB.
- El teléfono necesita depuración USB, cable de datos, driver USB de Samsung y aceptar la huella RSA.
- Desde el 2026-09-13 la app usa `expo-secure-store` (módulo nativo). Cada vez que cambie una
  dependencia nativa hay que repetir `prebuild --clean`; con cambios sólo de JavaScript basta `assembleRelease`.
- Con `EXPO_PUBLIC_API_URL` apuntando a Azure, la app habla con el backend desplegado: una versión nueva
  de la app que use rutas nuevas necesita el backend nuevo desplegado antes.
- Íconos PNG generados desde `shared/brand/app-icon.svg` con PyMuPDF (`ai/.venv`). PyMuPDF no dibuja degradados.

---

## 6. Qué se implementó (resumen técnico)

**Backend** (`web/backend`, Node/Express/TS)
- `services/storage.ts`: `AzureBlobStorage` (identidad administrada) o disco; claves `contenedor/[carpeta/]uuid.ext`.
- `routes/patients.ts`: `PUT /patients/:id`, notas (`GET/POST /patients/:id/notes`), archivos (`GET/POST /patients/:id/files`, descarga firmada).
- `routes/profile.ts`: perfil y foto del médico.
- `routes/appointments.ts` + `services/schedule.ts`: horario del médico (`GET/PUT /doctor/schedule`), calendario (`GET/POST /appointments`, `POST /appointments/:id/cancel`), app (`GET /me/appointments`, `/me/appointment-days`, `/me/appointment-slots`, `POST /me/appointments`). Zona horaria `America/Mexico_City`; índice único parcial evita doble reserva.
- `store/schema.sql` ampliado de forma idempotente (users, patients, clinical_notes, patient_files, doctor_schedule, appointments).

**Web** (`web/frontend`): `pages/record/{Expediente,PatientData,Prescriptions}.tsx`, `pages/Calendar.tsx`, `pages/Profile.tsx`, `components/{Logo,Icon}.tsx`, `format.ts`.

**Móvil** (`mobile/expo-app`): `screens/AppointmentsScreen.tsx`, `upload.ts` (escáner ML Kit), `components/{Brand,Icon}.tsx`, `App.tsx` (barra), `screens/LoginScreen.tsx`.

### Ronda 2026-09-13

**Backend**
- `auth/totp.ts` (TOTP RFC 6238 con `node:crypto`), `auth/secretBox.ts` (AES-256-GCM), `auth/jwt.ts` (tokens intermedios `mfa` y `activation`).
- `services/mfa.ts` (sesión, dispositivos de confianza, QR, códigos de activación) y `services/attempts.ts` (bloqueo tras 5 fallos).
- `routes/auth.ts`: `/auth/login` en dos pasos, `/auth/mfa/verify`, `/auth/activation/start` y `/complete`.
- `routes/patients.ts`: `POST /patients` (ficha completa), `POST /patients/:id/activation-code`, `account_status` en el expediente.
- `store/schema.sql`: columnas TOTP y de activación en `users`, ficha en `patients`, tabla `trusted_devices`.

**Web:** `pages/Login.tsx` + `auth.tsx` (segundo paso con QR), `pages/NewPatient.tsx`, `pages/record/patientForm.tsx`, `pages/record/PatientData.tsx` (ficha y cuenta de la app), `components/ImageViewer.tsx`.

**Móvil:** `src/api.ts` (`postForm` con XMLHttpRequest), `src/deviceTrust.ts` (SecureStore), `screens/SecondFactor.tsx`, `screens/ActivateScreen.tsx`, `screens/LoginScreen.tsx`.

**Pruebas (todas en verde):** IA 84 · backend 53 + 3 BDD · frontend 8 · móvil 6 · PostgresStore contra PostgreSQL 16 real (16 comprobaciones) · prueba de punta a punta en Azure.
Tras la ronda del 2026-09-13: backend 63 + 3 BDD · frontend 13 · móvil 10 · métodos nuevos de PostgresStore contra PostgreSQL 16 (27 comprobaciones). En Azure se verificó el despliegue sin sesión (§1). Diego verificó en su teléfono que escanear y subir el ECG funciona. La prueba de punta a punta con sesión la pospuso Diego.

---

## 7. Pendientes

1. ~~Subir a GitHub los commits~~ — hecho el 2026-09-12 y otra vez el 2026-09-13 (`master` en GitHub al día).
   Baca y Roman deben hacer `git pull` y después `npm install` en `web/backend` (se agregó `qrcode`) y en
   `mobile/expo-app` (se agregó `expo-secure-store`).
1b. **Prueba de punta a punta con sesión** (`infra/azure/e2e-v2.ps1 -CodigoMedico …`): pospuesta por Diego el
   2026-09-13. Requiere que Diego configure antes su Google Authenticator en la web.
2. **Datos de verificación en Azure:** el expediente de *María López Hernández* tiene una nota, un PDF y un ECG de prueba. Las notas no se pueden borrar desde la app (por diseño).
3. **`docs/api/openapi.yaml`** (0.2.0) documenta el segundo paso del login, la activación y el alta de
   pacientes. Siguen sin documentar notas, archivos, perfil, horario y citas (sección 6).
4. **CI/CD:** el job `deploy` de `.github/workflows/ci.yml` sigue como TODO; no hay IaC (P0-4 de `CONTEXTO-DESPLIEGUE.md`).
5. **Seguridad:** secretos en *secrets* de Container Apps, no en Key Vault; sin rate limiting ni helmet (P1-2).
   El segundo factor está implementado en el backend propio, no con Entra (ver `docs/SEGURIDAD.md` §0.1).
   Falta una pantalla para restablecer un autenticador perdido (hoy es SQL, en ese mismo apartado),
   la firma de recetas con TOTP y la verificación de cédula.
6. **Móvil:** la sesión no persiste al cerrar la app (P0-M3); el paciente no ve la foto de su ECG (P1-M4).
6b. **Correo del paciente:** si el médico cambia el correo de un paciente con cuenta activa, cambia el dato del
   expediente pero no el correo con el que el paciente entra a la app.
7. **Modelo:** decidir si se reentrena partiendo por archivo (MD5) y con umbral de MI por validación anidada; la IA en Azure corre `cardio-ia:v4` (modelo 1.2.0).
8. **Documentación pendiente** del equipo en [`Agregar.txt`](../Agregar.txt) (escalamiento 7PM-7AM, SLA, Docker, fuentes APA, manuales).
8b. **Diagramas viejos en otros documentos:** los `proyecto-doc/assets/diag-*.svg` son del 6 de septiembre
   y muestran Laravel, Kotlin, App Service, Key Vault, Entra ID y un modelo de datos de 10 tablas. El
   Enmaquetado y el Documento técnico (`build_docx.py`, `enmaquetado/parte1.py`, `enmaquetado/cierre.py`)
   todavía los usan; el reporte ya usa los `rep-diag-*`. Las capturas `man-mob-*` también son anteriores
   al 24-sep (muestran la clase de la IA al paciente).
9. `web/backend/data/` y `FALTANTES.txt` están sin versionar (datos locales y la lista de pedidos de Diego, ya atendida).
10. Contenedor Docker detenido `cd-pgcheck-100330` (PostgreSQL 16 usado para probar el store): se puede borrar.
