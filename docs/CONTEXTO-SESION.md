# Contexto para continuar — CardioDetect

> Estado al **2026-09-12**. Léelo al empezar una sesión nueva.
> **Aquí no hay contraseñas:** están en `C:\Users\diego\.cardiodetect\` (fuera del repo, que es público).
> `azure-secrets.env` guarda los secretos que usa Azure; `credenciales.txt`, los accesos en claro.

---

## 1. Dónde estamos

El sistema está **desplegado y funcionando en Azure**, y la app móvil está instalada en el teléfono de
Diego (Galaxy M35, Android 16). Todo lo pedido en la última ronda está implementado y verificado:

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
| IA | `ca-cardio-ia` | ingress **interno** :8000, 1 réplica fija, imagen `cardio-ia:v1` |
| Backend | `ca-cardio-back` | externo :4000, 1 réplica, imagen `cardio-back:v2` |
| Frontend | `ca-cardio-front` | externo :80, 0-2 réplicas, imagen `cardio-front:v3` |
| PostgreSQL | `psql-cardiodetect` | Flexible Server B1ms, PG 16, base `cardiodetect`, usuario `cardioadmin`, `azure.extensions=PGCRYPTO,CITEXT` |
| Storage | `stcardiodetect2026` | contenedores privados `ecg` (se borran a los 90 días) y `expedientes` (sin caducidad) |
| Log Analytics | `workspace-rgcardiodetectKHOz` | |
| Presupuesto | `presupuesto-cardiodetect` | 30 USD/mes, alertas 50 %, 90 % y previsto 100 % |

**URLs**
- Web (médico): https://ca-cardio-front.bluerock-fffacad9.mexicocentral.azurecontainerapps.io
- API (app móvil): https://ca-cardio-back.bluerock-fffacad9.mexicocentral.azurecontainerapps.io/api

**Configuración del backend** (variables; los valores sensibles son *secrets* de la Container App):
`PORT`, `NODE_ENV=production`, `IA_URL=http://ca-cardio-ia`, `IA_SERVICE_KEY` (secreto `ia-key`),
`JWT_SECRET` (`jwt`), `SPECIAL_USER_PASSWORD` (`admin-pass`), `SPECIAL_USER_SIGNATURE` (`admin-sign`),
`PATIENT_USER_PASSWORD` (`patient-pass`), `DATABASE_URL` (`db-url`, con `sslmode=require`),
`CORS_ORIGINS=https://ca-cardio-front…`, `AZURE_STORAGE_ACCOUNT=stcardiodetect2026`.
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
| `redeploy-v2.ps1` | Sube imágenes, configura PostgreSQL/Blob en el backend, actualiza front y prueba |
| `e2e-v2.ps1` | Prueba de punta a punta contra Azure (login, paciente, nota, PDF, ECG, cita) |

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

**Pruebas (todas en verde):** IA 84 · backend 53 + 3 BDD · frontend 8 · móvil 6 · PostgresStore contra PostgreSQL 16 real (16 comprobaciones) · prueba de punta a punta en Azure.

---

## 7. Pendientes

1. ~~Subir a GitHub los commits de esta sesión~~ — hecho el 2026-09-12 (`master` en GitHub al día). Baca y Roman deben hacer `git pull`.
2. **Datos de verificación en Azure:** el expediente de *María López Hernández* tiene una nota, un PDF y un ECG de prueba. Las notas no se pueden borrar desde la app (por diseño).
3. **`docs/api/openapi.yaml`** no documenta aún los endpoints nuevos (sección 6).
4. **CI/CD:** el job `deploy` de `.github/workflows/ci.yml` sigue como TODO; no hay IaC (P0-4 de `CONTEXTO-DESPLIEGUE.md`).
5. **Seguridad:** secretos en *secrets* de Container Apps, no en Key Vault; sin rate limiting ni helmet (P1-2); MFA/Entra sólo diseñado.
6. **Móvil:** la sesión no persiste al cerrar la app (P0-M3); el paciente no ve la foto de su ECG (P1-M4).
7. **IA en Azure** corre `cardio-ia:v1` (modelo entrenado en el build, mismas métricas). El `ai/Dockerfile` actual usa el modelo versionado; redesplegar la IA es opcional.
8. **Documentación pendiente** del equipo en [`Agregar.txt`](../Agregar.txt) (escalamiento 7PM-7AM, SLA, Docker, fuentes APA, manuales).
9. `web/backend/data/` y `FALTANTES.txt` están sin versionar (datos locales y un archivo vacío de Diego).
