# CardioDetect: despliegue y nube

> **Nivel 2 de 3: ingeniería.** Este es el documento técnico del tema. El mismo tema está explicado para cualquier persona, con analogías, en `docs/niveles/basico/12-despliegue-y-nube.md`, y analizado para maestría y doctorado en `docs/niveles/posgrado/12-despliegue-y-nube.md`. **Estado al 6 de noviembre de 2026:** no hubo despliegues después del 24 de septiembre; el CI sigue en verde desde el 5 de octubre y el crédito de Azure alcanza hasta finales de noviembre.

Estado al 27 de septiembre de 2026, comprobado ese día contra Azure con consultas de sólo lectura
(`az containerapp list`, `az postgres flexible-server show`, `az storage account show` y otras) y
contra GitHub (`gh run list`, `gh release list`). No incluye contraseñas ni claves: viven fuera del
repositorio, en `%USERPROFILE%\.cardiodetect\`. El 7 de octubre se actualizó el estado de la integración
continua (sección 10) y se agregó la sección 15 con las herramientas, los servicios y los comandos, y
para qué se usó cada uno.

## Contenido

1. Dónde corre cada cosa
2. La suscripción y sus límites
3. Los recursos, uno por uno
4. Red y entrada
5. Configuración, secretos e identidades
6. Imágenes Docker
7. Historial de despliegues
8. Cómo se despliega una versión nueva
9. Entorno local
10. Integración continua
11. La app móvil
12. Operación diaria
13. Problemas ya resueltos
14. Pendientes de infraestructura
15. Herramientas, servicios y comandos

---

## 1. Dónde corre cada cosa

Todo el sistema del lado del servidor vive en un grupo de recursos de Azure, `rg-cardiodetect`, en la
región Mexico Central. Los tres componentes propios corren como contenedores en Azure Container Apps;
la base de datos y los archivos usan servicios administrados. La app del paciente es un APK instalado en
el teléfono que habla con la API pública.

```mermaid
flowchart TB
  subgraph Internet
    NAV[Navegador del médico<br/>o del administrador]
    TEL[App Android<br/>del paciente]
  end
  subgraph RG[rg-cardiodetect · Mexico Central]
    subgraph CAE[Entorno cae-cardio · perfil Consumption]
      FRONT[ca-cardio-front<br/>nginx + React · :80<br/>0 a 2 réplicas]
      BACK[ca-cardio-back<br/>Node · :4000<br/>1 réplica]
      IA[ca-cardio-ia<br/>FastAPI · :8000<br/>1 réplica · interna]
    end
    ACR[(crcardiodetect2026<br/>Container Registry)]
    PG[(psql-cardiodetect<br/>PostgreSQL 16 · B1ms)]
    ST[(stcardiodetect2026<br/>Blob Storage)]
    LOG[(Log Analytics)]
  end
  NAV -->|HTTPS| FRONT
  TEL -->|HTTPS| BACK
  FRONT -->|/api| BACK
  BACK -->|http://ca-cardio-ia| IA
  BACK -->|TLS| PG
  BACK -->|identidad administrada| ST
  ACR -.->|imágenes| CAE
  CAE -.->|registros| LOG
```

| Dirección | Para qué |
|---|---|
| `https://ca-cardio-front.bluerock-fffacad9.mexicocentral.azurecontainerapps.io` | Web del médico y del administrador |
| `https://ca-cardio-back.bluerock-fffacad9.mexicocentral.azurecontainerapps.io/api` | API (la usa la app; la web la usa a través de su propio `/api`) |
| `http://ca-cardio-ia` | IA, sólo dentro del entorno; desde internet responde 404 |

El 27 de septiembre `GET /health` del backend respondió `{"status":"ok","ia_connected":true}` y la
web respondió 200.

## 2. La suscripción y sus límites

El proyecto usa una suscripción **Azure for Students**. Tiene tres límites que moldearon el despliegue:

| Límite | Consecuencia |
|---|---|
| Una directiva de la suscripción sólo permite algunas regiones; South Central US no está entre ellas | Todo se creó en **Mexico Central** (`mexicocentral`) |
| No admite ACR Tasks (`az acr build` responde `TasksOperationsNotAllowed`) | Las imágenes se construyen en la PC de desarrollo con Docker y se suben con `docker push` |
| Crédito limitado | Presupuesto `presupuesto-cardiodetect` de 30 USD al mes con alertas al 50 %, al 90 % y al 100 % previsto |

El gasto de septiembre al día 27 era de **18.07 USD** según el presupuesto. **Actualización del 5 de
octubre:** el desglose sí existe, pero hay que pedirlo en el ámbito del perfil de facturación (la
suscripción está en un contrato MCA y en su propio ámbito la API sólo da el mes en curso). Del 12 de
septiembre al 4 de octubre se gastaron **26.60 USD**: 22.86 en Container Apps (casi todo réplicas en
reposo de la IA y del backend), 3.67 en Container Registry, 0.07 en PostgreSQL y menos de un centavo en
almacenamiento. PostgreSQL B1ms, su almacenamiento y Blob Storage usan medidores gratuitos. El gasto
estable es de unos 40 USD al mes y el crédito alcanza hasta el 25 a 29 de noviembre. Datos, programa y
explicación en [`docs/proyecto-doc/costos/`](../proyecto-doc/costos/README.md) y en la sección 26 del
Project Charter.

## 3. Los recursos, uno por uno

| Recurso | Tipo | Configuración verificada el 27 de septiembre |
|---|---|---|
| `rg-cardiodetect` | Grupo de recursos | Mexico Central; contiene los ocho recursos de esta tabla |
| `crcardiodetect2026` | Container Registry, plan Basic | Usuario administrador desactivado; las apps descargan con su identidad administrada. Repositorios `cardio-ia` (v1 a v4), `cardio-back` (v1 a v7) y `cardio-front` (v1 a v8) |
| `cae-cardio` | Entorno de Container Apps | Modo *workload profiles*, perfil `Consumption`, sin red virtual propia, sin redundancia de zona. Dominio `bluerock-fffacad9.mexicocentral.azurecontainerapps.io` |
| `ca-cardio-ia` | Container App | Imagen `cardio-ia:v4` (modelo 1.2.0), revisión `ca-cardio-ia--0000004`, 1 CPU y 2 GiB, 1 réplica fija, entrada interna al puerto 8000 |
| `ca-cardio-back` | Container App | Imagen `cardio-back:v7`, revisión `ca-cardio-back--0000007`, 0.5 CPU y 1 GiB, 1 réplica fija, entrada externa al puerto 4000, identidad administrada del sistema |
| `ca-cardio-front` | Container App | Imagen `cardio-front:v8`, revisión `ca-cardio-front--0000008`, 0.25 CPU y 0.5 GiB, de 0 a 2 réplicas, entrada externa al puerto 80 |
| `psql-cardiodetect` | Azure Database for PostgreSQL, servidor flexible | PostgreSQL 16, plan Burstable `Standard_B1ms`, 32 GB, respaldos de 7 días sin copia en otra región, sin alta disponibilidad, acceso público con reglas de firewall, extensiones permitidas `PGCRYPTO` y `CITEXT`. Base `cardiodetect`, usuario `cardioadmin` |
| `stcardiodetect2026` | Cuenta de almacenamiento StorageV2, `Standard_LRS` | Sólo HTTPS, TLS 1.2 mínimo, acceso público a blobs desactivado. Contenedores privados `ecg` y `expedientes`. Regla de ciclo de vida `borrar-ecg-90-dias` |
| `workspace-rgcardiodetectKHOz` | Log Analytics | Recibe los registros de los contenedores |

### 3.1 Por qué cada tamaño

La IA tiene 2 GiB porque carga OpenCV, SciPy, XGBoost y el modelo, y procesa fotos de hasta 15 MB. El
backend tiene 1 GiB y una sola réplica porque guarda en memoria el contador de intentos fallidos y las
conexiones de tiempo real; con dos réplicas esos datos se partirían. La web es un nginx con archivos
estáticos y puede bajar a cero réplicas: la primera visita después de un rato sin uso tarda unos
segundos mientras el contenedor arranca.

### 3.2 La base de datos

El servidor flexible de PostgreSQL exige una lista de extensiones permitidas. El esquema del backend
crea `pgcrypto` (para `gen_random_uuid()`) y `citext` (correos sin distinguir mayúsculas). Con la lista
vacía, el backend moría al arrancar con `extension "pgcrypto" is not allow-listed` y la revisión nueva
se quedaba en «Activating» mientras la anterior seguía sirviendo. Se corrigió fijando
`azure.extensions=PGCRYPTO,CITEXT` en el servidor.

El firewall tiene dos reglas: la que permite el acceso desde cualquier servicio de Azure (rango
`0.0.0.0` a `0.0.0.0`, creada el 12 de septiembre) y la IP de la PC de desarrollo desde donde se creó
el servidor. La primera es la que usa el backend, pero también deja intentar la conexión a cualquier
recurso alojado en Azure, de cualquier cliente. El documento 04 la trata como brecha.

### 3.3 El almacenamiento

Las fotos de ECG y las imágenes del procesamiento van al contenedor `ecg`. La regla
`borrar-ecg-90-dias` borra los blobs de ese contenedor 90 días después de su última modificación. La
predicción, la validación y las mediciones quedan en la base; lo que se pierde a los 90 días es la
foto. Los adjuntos del expediente, las fotos de perfil y las imágenes de los anuncios van a
`expedientes`, que no caduca.

## 4. Red y entrada

El entorno no tiene red virtual propia: usa la red administrada de Container Apps. Cada app decide su
entrada:

| App | Entrada | Transporte | Qué implica |
|---|---|---|---|
| `ca-cardio-front` | Externa | HTTPS; HTTP responde 301 | Pública |
| `ca-cardio-back` | Externa | HTTPS; HTTP responde 301 | Pública; CORS sólo admite el origen de la web |
| `ca-cardio-ia` | Interna, con `allow-insecure` | HTTP dentro del entorno | Sólo la alcanzan las apps del entorno; desde internet, 404 |

La web no llama a la API por su dominio: nginx reenvía `/api/` al backend (`proxy_pass
${BACKEND_URL}/api/`). Por eso `BACKEND_URL` de la web apunta a `https://ca-cardio-back...` y
`CORS_ORIGINS` del backend sólo contiene el dominio de la web. La plantilla de nginx fija
`proxy_http_version 1.1` (con HTTP/1.0 el ingreso responde 426), `client_max_body_size 20m` (una foto
puede pesar 15 MB) y `proxy_read_timeout 120s` (la inferencia tarda).

No hay dominio propio, ni certificado propio, ni Front Door, ni firewall de aplicaciones web. Los
certificados son los del dominio de Container Apps.

## 5. Configuración, secretos e identidades

### 5.1 Backend

Los valores sensibles se guardan como *secretos* de la Container App y se pasan a las variables con
`secretref:`. El resto son variables normales.

| Variable | Secreto | Para qué |
|---|---|---|
| `PORT` | — | 4000 |
| `NODE_ENV` | — | `production`: activa la comprobación que impide arrancar con valores inseguros |
| `IA_URL` | — | `http://ca-cardio-ia` |
| `IA_SERVICE_KEY` | `ia-key` | Clave que se manda a la IA en `X-Service-Key` |
| `JWT_SECRET` | `jwt` | Firma de los tokens de sesión (32 caracteres o más) |
| `MFA_ENCRYPTION_KEY` | `mfa-key` | Clave para cifrar los secretos del autenticador. **No debe cambiar nunca**: con otra clave ningún autenticador configurado vuelve a servir |
| `DATABASE_URL` | `db-url` | Conexión a PostgreSQL con `sslmode=require` |
| `CORS_ORIGINS` | — | Dominio de la web |
| `AZURE_STORAGE_ACCOUNT` | — | `stcardiodetect2026`; sin clave, se entra con la identidad |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | `admin-password` | Cuenta de administrador sembrada al arrancar |
| `SPECIAL_USER_PASSWORD`, `SPECIAL_USER_SIGNATURE` | `admin-pass`, `admin-sign` | Contraseña de acceso y de firma del médico de demostración |
| `PATIENT_USER_PASSWORD` | `patient-pass` | Paciente de demostración |

Sin `ADMIN_PASSWORD` propia, sin `DATABASE_URL`, con CORS abierto o con cualquiera de las contraseñas
de demostración, `configCheck.ts` impide que el backend arranque en producción. Tampoco arranca si
PostgreSQL no responde o el esquema falla.

Hay variables con valor por defecto que no se fijaron en Azure: `ACCESS_TTL_SEC` (900 s),
`REFRESH_TTL_SEC` (7 días), `IA_TIMEOUT_MS` (20 000), `IMAGE_TOKEN_TTL_SEC` (600),
`MFA_TOKEN_TTL_SEC` (600), `ACTIVATION_TTL_DAYS` (7), `CLINIC_TIMEZONE` (`America/Mexico_City`),
`ECG_CONTAINER` (`ecg`) y `FILES_CONTAINER` (`expedientes`).

### 5.2 IA y web

La IA lee `ECG_SERVICE_KEY` del mismo secreto `ia-key`: si está definida, `POST /predict` exige ese
valor en `X-Service-Key`. La web sólo lee `BACKEND_URL`, que la imagen oficial de nginx sustituye en la
plantilla al arrancar.

### 5.3 Identidades administradas

Las tres apps tienen identidad administrada del sistema y la usan para descargar su imagen del
registro. La del backend tiene además el rol **Storage Blob Data Contributor** sobre la cuenta de
almacenamiento: por eso el backend guarda y lee blobs sin ninguna clave (`DefaultAzureCredential` en
`services/storage.ts`). La cuenta de almacenamiento conserva activado el acceso por clave compartida,
aunque nada del sistema lo usa.

### 5.4 Dónde está la copia de los secretos

| Archivo en `%USERPROFILE%\.cardiodetect\` | Contenido |
|---|---|
| `azure-secrets.env` | Los valores que leen los scripts de despliegue (una variable por línea; debe terminar en salto de línea) |
| `credenciales.txt` | Accesos en claro de las cuentas de demostración |
| `android-firma.keystore` | Clave con la que se firma el APK |

Ninguno está en git ni en su historial. Los scripts de `infra/azure/` leen `azure-secrets.env` y no
imprimen secretos.

## 6. Imágenes Docker

| Imagen | Dockerfile | Base | Cómo se construye | Tamaño aproximado |
|---|---|---|---|---|
| `cardio-ia` | `ai/Dockerfile` | `python:3.12-slim` con `libglib2.0-0` y `libgl1` | Instala dependencias con versiones fijas (`constraints.txt`), cambia OpenCV por la versión sin interfaz gráfica, copia el código y el modelo versionado y carga el predictor completo como última prueba | 2.5 GB |
| `cardio-back` | `web/backend/Dockerfile` | `node:20-slim`, dos etapas | Compila TypeScript en la primera etapa; la segunda sólo instala dependencias de producción y copia `dist/` con el `schema.sql` | Pequeña |
| `cardio-front` | `web/frontend/Dockerfile` | `node:20-slim` para compilar, `nginx:1.27-alpine` para servir | `npm run build` y copia `dist/` a nginx con la plantilla de configuración | Pequeña |

Las tres imágenes tienen `HEALTHCHECK`. Las tres corren como root (brecha 19 del documento 04). Cada
componente tiene un `.dockerignore` de lista blanca: sin él, el contexto de la IA subía el entorno
virtual (~1.6 GB) y los datos (~3.1 GB).

`docker compose build` en `web/` produce `web-ia`, `web-backend` y `web-frontend`, que se etiquetan
como `crcardiodetect2026.azurecr.io/cardio-{ia,back,front}:vN`.

## 7. Historial de despliegues

Cada versión tiene su script en `infra/azure/`. Container Apps crea una revisión nueva por cada cambio
de imagen; si la nueva no arranca, la anterior sigue sirviendo.

| Fecha | Script | IA | Backend | Web | Qué cambió |
|---|---|---|---|---|---|
| 24 sep, tarde | `redeploy-v7.ps1` | v4 | v7 | v8 | El paciente deja de recibir el prediagnóstico; alertas de riesgo alto en tiempo real |
| 24 sep | `redeploy-v6.ps1` | v4 | v6 | v7 | Lector de fotos nuevo, mediciones, modelo 1.2.0, borrar estudios, panel y bandeja nuevos |
| 18 sep, noche | `redeploy-v5.ps1` | v3 | v5 | v6 | Capa 2 de la cuadrícula, transferir pacientes, anuncios, avisos sin Firebase, derivaciones manuales |
| 18 sep, mañana | `redeploy-v4.ps1` | v2 | v4 | v5 | Modelo 1.1.0, administrador, pacientes compartidos, categorías, mensajes; secreto `admin-password` |
| 13 sep | `redeploy-v3.ps1` | v1 | v3 | v4 | Segundo factor TOTP, alta y activación de pacientes; secreto `mfa-key` |
| 12 sep | `redeploy-v2.ps1` | v1 | v2 | v3 | PostgreSQL y Blob Storage; expediente, recetas en web, calendario y citas |
| 12 sep | `deploy-apps.ps1` | v1 | v1 | v1 y v2 | Creación de las tres apps con el almacén en memoria; v2 de la web corrigió el 426 de nginx |

El esquema de la base se amplía solo cuando arranca un backend nuevo: cada ronda agregó columnas o
tablas con `IF NOT EXISTS`. No hay pasos manuales de migración.

## 8. Cómo se despliega una versión nueva

1. Abrir Docker Desktop (sin él, `docker compose build` no encuentra el motor).
2. En `web/`: `docker compose build ia backend frontend` (sólo las que cambiaron). Antes, correr
   `npm run build` en la web: `tsc -b` es más estricto que `tsc --noEmit`.
3. `az login --use-device-code` (el inicio de sesión normal falla por la verificación en dos pasos de
   la cuenta).
4. Copiar el último `redeploy-vN.ps1`, subir las etiquetas y ejecutarlo. El script:
   - hace `az acr login`, `docker tag` y `docker push`;
   - actualiza primero la IA (si cambió) y espera a que la revisión esté sana, porque el backend nuevo
     puede esperar campos nuevos de su respuesta;
   - actualiza el backend y espera a que responda una ruta nueva (una ruta que la versión anterior no
     tenía responde 404 y la nueva 401 sin sesión);
   - actualiza la web y espera a que el JavaScript publicado contenga un texto nuevo;
   - comprueba sin sesión que la contraseña sola no abre sesión y que las rutas protegidas responden 401.
5. Correr la prueba de humo `infra/azure/humo.ps1` (sólo lecturas y peticiones que deben fallar).
6. Si hay sesión disponible, la prueba de punta a punta `e2e-v2.ps1 -CodigoMedico <código>`; pide el
   código del autenticador de Diego.

Si una versión nueva de la app móvil usa rutas nuevas, el backend se despliega antes que el APK: la app
apunta al backend de Azure.

## 9. Entorno local

`web/docker-compose.yml` levanta el sistema completo en una PC:

| Servicio | Imagen | Puerto local | Notas |
|---|---|---|---|
| `db` | `postgres:16-alpine` | 5432 | Usuario, contraseña y base `cardio` / `cardio` / `cardiodetect` |
| `ia` | se construye de `ai/` | 8000 | Sin clave de servicio |
| `backend` | se construye de `web/backend` | 4000 | Con `DATABASE_URL` a `db` y las imágenes en un volumen |
| `frontend` | se construye de `web/frontend` | 5173 | nginx con proxy a `backend` |

Sin Docker, el backend corre con `npm run dev` y la web con `npm run dev` (Vite con proxy a
`localhost:4000`). Sin `DATABASE_URL`, el backend usa el almacén en memoria con datos de demostración,
que se pierden al reiniciar. El `docker-compose.yml` de la raíz es de junio (PostgreSQL con el esquema de
referencia y la IA, cuando se pensaba en Laravel) y ya no se usa.

## 10. Integración continua

`.github/workflows/ci.yml` corre en cada push y pull request a `master`:

| Trabajo | Qué hace |
|---|---|
| IA | pytest con cobertura mínima de 58 %, con las versiones fijas de `constraints.txt` y OpenCV sin interfaz gráfica |
| Backend | Typecheck, Vitest con cobertura, contrato del almacén contra PostgreSQL 16 real, Blob Storage contra el emulador Azurite, escenarios BDD con Cucumber |
| API · Postman | Levanta el backend y corre la colección de Postman con Newman (carpetas de acceso, seguridad negativa, pacientes, recetas, paciente, citas y mensajes) |
| Frontend | Typecheck, Vitest con cobertura y `npm run build` |
| Web · Playwright | Dos recorridos de punta a punta en Chromium |
| Móvil | Typecheck y Jest con cobertura |
| Imágenes Docker | Construye las tres imágenes y hace una prueba de humo de la IA (debe responder `model_loaded: true`) |
| Despliegue | Preparado pero inactivo: sin el secreto `AZURE_CREDENTIALS` se salta, y el paso real es un TODO |

**Estado al 27 de septiembre.** Los cinco últimos runs de `master` (desde el 24 de septiembre) fallaron,
todos por el mismo trabajo: «Web · Playwright». La prueba `e2e/hitl.spec.ts` busca el enlace «María
López Hernández» y, desde el rediseño de la lista de pacientes del 23 de septiembre, hay cuatro
enlaces con ese nombre (Playwright falla por ambigüedad). En el reintento falla también la otra prueba,
porque la primera ya dejó configurado el autenticador en el backend en memoria. Los demás trabajos
pasan. Es un defecto de la prueba, no de la aplicación; el último run en verde fue el del 21 de
septiembre.

Se corrigió el 27 de septiembre en el commit `f7e3742`: el enlace se busca por su nombre exacto y el
CI ya no reintenta, porque un reintento de la secuencia contra el mismo backend en memoria siempre
fallaba por otra causa. En local, con `CI=1`, las dos pruebas pasan. El commit se subió a GitHub el 5
de octubre y desde entonces todas las corridas de `master` pasan los ocho trabajos (la última revisada,
del 6 de octubre).

## 11. La app móvil

La app no se publica en Google Play. Se distribuye como APK firmado:

| Versión | versionCode | Fecha | Release en GitHub |
|---|---|---|---|
| 1.4.0 | 5 | 24 sep | `v1.4.0-movil` (instalada en el teléfono de pruebas) |
| 1.3.0 | 4 | 24 sep | `v1.3.0-movil` |
| 1.2.0 | 3 | 18 sep | `v1.2.0-movil`, publicada el 21 sep |
| 1.1.0 | 2 | 18 sep | — |
| 1.0.0 | 1 | 13 sep | — |

Para compilar hacen falta el JDK 21 de Android Studio (en el PATH de la PC sólo está Java 8) y el SDK
de Android. `mobile/expo-app/.env` (fuera de git) fija `EXPO_PUBLIC_API_URL` a la API de Azure. El
script `scripts/actualizar-apk.ps1` compila, firma con `android-firma.keystore` e instala por USB como
actualización. Android conserva los datos de la app (sesión recordada, teléfono de confianza) sólo si el
paquete y la firma coinciden y el `versionCode` no baja; por eso la clave de firma no se puede perder.

Cuando cambia una dependencia nativa hay que regenerar el proyecto Android con
`npx expo prebuild --platform android --clean`; si sólo cambió JavaScript basta `gradlew
assembleRelease`. La primera compilación tarda unos 20 minutos y el APK universal pesa unos 30 MB.

## 12. Operación diaria

| Necesidad | Cómo |
|---|---|
| ¿Está vivo? | `GET https://ca-cardio-back.../health` debe responder `ia_connected: true` |
| Registros del backend | `az containerapp logs show -n ca-cardio-back -g rg-cardiodetect --tail 40 --format text` |
| Revisiones y su estado | `az containerapp revision list -n <app> -g rg-cardiodetect -o table` |
| Volver a una versión anterior | `az containerapp update -n <app> -g rg-cardiodetect --image crcardiodetect2026.azurecr.io/<repo>:v<N-1>` |
| Autenticador perdido de un médico | Panel de administración → Médicos → «Restablecer autenticador» |
| Autenticador perdido de un paciente | No hay pantalla: se borra con SQL (`docs/SEGURIDAD.md`, sección 0.1) |
| Gasto del mes | Portal → Cost Management → presupuesto `presupuesto-cardiodetect` |

Los respaldos de PostgreSQL son automáticos (7 días) y permiten restaurar a un momento dado en un
servidor nuevo. Nunca se ha probado una restauración. Los blobs no tienen respaldo.

## 13. Problemas ya resueltos

| Síntoma | Causa | Solución |
|---|---|---|
| `az acr build` → `TasksOperationsNotAllowed` | Azure for Students no permite ACR Tasks | Construir en la PC y `docker push` |
| `ExpressEnvironmentFeatureNotSupported` | `az containerapp env create` sin opciones creó un entorno Express | Crear con `--environment-mode WorkloadProfiles` |
| `/api` por la web → 426 Upgrade Required | nginx usa HTTP/1.0 hacia el upstream | `proxy_http_version 1.1` |
| La revisión nueva del backend queda en «Activating» | `pgcrypto` no estaba en la lista de extensiones | `azure.extensions=PGCRYPTO,CITEXT` |
| «Falta MFA_ENCRYPTION_KEY» aunque se agregó | `azure-secrets.env` no terminaba en salto de línea y la clave se pegó a la línea anterior | Separar la línea; comprobar el salto final antes de agregar |
| La web compila con `tsc --noEmit` pero no con `npm run build` | `tsc -b` usa la `lib` del tsconfig, anterior a ES2022 | Correr `npm run build` antes de construir la imagen |
| La imagen de la IA arrancaba sin `cv2` | Desinstalar `opencv-python` después de instalar la versión sin interfaz borraba archivos compartidos | Desinstalar primero y comprobar `import cv2` en el build |
| APK: `Inconsistent JVM-target (17) and (21)` | El módulo del escáner no fija Kotlin 17 | Plugin `plugins/with-kotlin-jvm-17.js` |
| Subir el ECG escaneado → «Unsupported FormDataPart implementation» | En Expo SDK 57 el `fetch` global no acepta partes `{uri, name, type}` | Multipart con `XMLHttpRequest` |
| `adb devices` → `unauthorized` | El teléfono no aceptó la huella de depuración | Reiniciar adb y aceptar el aviso en el teléfono |

## 14. Pendientes de infraestructura

| Pendiente | Por qué importa |
|---|---|
| Infraestructura como código (Bicep o Terraform) | Hoy los recursos se recrean siguiendo scripts y notas |
| Despliegue desde el CI | El trabajo existe, pero el paso real es un TODO y falta `AZURE_CREDENTIALS` |
| Key Vault | Los secretos viven en cada Container App |
| Cerrar el firewall de PostgreSQL a «cualquier servicio de Azure» | Usar red virtual o las IP de salida del entorno |
| Probar una restauración de la base | Los respaldos existen, pero nunca se han restaurado |
| Una segunda réplica del backend | Exige mover a la base el contador de intentos y las conexiones de tiempo real |
| Dominio propio | Las direcciones actuales son las generadas por Azure |

## 15. Herramientas, servicios y comandos

Esta sección reúne lo que se usó para construir, publicar y operar el sistema, y para qué sirvió cada
cosa. Los recursos de Azure con su configuración están en la sección 3.

### 15.1 Contenedores

| Pieza | Dónde | Para qué se usa |
|---|---|---|
| Docker Desktop | PC de desarrollo | El motor que construye las imágenes; sin él abierto, `docker compose build` falla |
| Docker Compose | `web/docker-compose.yml` | Construir las tres imágenes (`docker compose build ia backend frontend`) y levantar el sistema completo con PostgreSQL en local |
| Construcción en dos etapas | Dockerfiles del backend y de la web | Compilar con todas las dependencias en la primera etapa y copiar a la segunda sólo lo necesario para correr |
| `HEALTHCHECK` | Los tres Dockerfiles | Que Docker sepa si el contenedor responde: la IA y el backend consultan su `/health` cada 30 s |
| `.dockerignore` de lista blanca | Cada componente | Mandar al motor sólo el código; sin él, el contexto de la IA subía el entorno virtual y el dataset |
| Plantilla de nginx | `web/frontend/nginx.conf.template` | La imagen oficial de nginx sustituye `${BACKEND_URL}` al arrancar; `try_files` sirve `index.html` en cualquier ruta de la SPA, `/api/` se reenvía al backend con HTTP/1.1 y 120 s de espera (la IA puede tardar) y el cuerpo admite 20 MB |
| `docker tag` y `docker push` | Scripts `redeploy-vN.ps1` | Etiquetar las imágenes locales como `crcardiodetect2026.azurecr.io/cardio-*:vN` y subirlas al registro |

### 15.2 Azure CLI

Los scripts de `infra/azure/` usan el ejecutable `az` de la PC. Estos son los comandos y para qué
sirvió cada uno:

| Comando | Para qué se usó |
|---|---|
| `az login --use-device-code` | Iniciar sesión; el inicio normal falla por la verificación en dos pasos de la cuenta |
| `az acr login` | Autenticar Docker contra el registro antes de `docker push` |
| `az containerapp create` | Crear las tres apps la primera vez (`deploy-apps.ps1`) |
| `az containerapp update` | Cambiar la imagen, las variables o los recursos de una app; cada cambio crea una revisión nueva |
| `az containerapp secret set` | Guardar los secretos de una app (`jwt`, `mfa-key`, `db-url`, `admin-password` y otros) |
| `az containerapp ingress enable` | Abrir la entrada de una app (interna para la IA, externa para el backend y la web) |
| `az containerapp show`, `revision show`, `revision list` | Comprobar la imagen activa y que la revisión nueva quedó sana |
| `az containerapp logs show` | Leer los últimos registros cuando una revisión no arranca |
| `az containerapp env show` | Consultar el entorno y su dominio |
| `az postgres flexible-server show`, `az storage account show` y similares | Consultas de sólo lectura con que se verificó la configuración de este documento |

### 15.3 Integración continua

`.github/workflows/ci.yml` se arma con acciones publicadas en GitHub y servicios de contenedor:

| Pieza | Para qué se usa |
|---|---|
| `actions/checkout@v7` | Bajar el repositorio en cada trabajo |
| `actions/setup-python@v7` | Instalar Python para el trabajo de la IA, con las versiones de `constraints.txt` |
| `actions/setup-node@v7` | Instalar Node con caché de `npm` para el backend, la web y la app |
| Servicio `postgres:16` | Base real para la prueba de contrato del almacén |
| Contenedor `mcr.microsoft.com/azure-storage/azurite` | Emulador de Blob Storage para probar `AzureBlobStorage` |
| `npx wait-on` | Esperar a que el backend responda `/health` antes de correr Newman |
| `npx newman@6` | Correr la colección de Postman contra el backend levantado en el trabajo |
| `npx playwright install --with-deps chromium` | Instalar el navegador para las pruebas de punta a punta |
| `actions/upload-artifact@v7` | Guardar el reporte de Newman y el de Playwright aunque el trabajo falle |
| `azure/login@v2` | Iniciar sesión en Azure desde el trabajo de despliegue; está listo pero inactivo sin `AZURE_CREDENTIALS` |
| GitHub CLI (`gh run list`, `gh release`) | Revisar las corridas desde la terminal y publicar los APK como releases |

### 15.4 La app Android

| Herramienta | Para qué se usa |
|---|---|
| Android Studio (JDK 21 y SDK de Android) | Proveer el compilador de Java y las herramientas de Android; Gradle se configura con ese JDK porque en el PATH de la PC sólo está Java 8 |
| `npx expo prebuild --platform android --clean` | Regenerar la carpeta `android/` cuando cambia una dependencia nativa |
| Gradle (`gradlew assembleRelease`) | Compilar el APK de producción |
| `android-firma.keystore` | Firmar el APK con la misma clave en cada versión, para que Android lo instale como actualización |
| `adb install -r` | Instalar el APK por USB conservando los datos de la app |
| `scripts/actualizar-apk.ps1` | Hacer todo lo anterior en un paso |
| `plugins/with-kotlin-jvm-17.js` | Plugin de Expo que fija Kotlin 17 en el módulo del escáner para que compile |
| `eas.json` | Perfiles de compilación de Expo; el APK publicado se compiló en local, no en la nube de Expo |
