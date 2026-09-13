# Cambios del 13 de septiembre de 2026

Verificación en dos pasos, alta de pacientes y corrección de la subida del ECG.

Commit `f4325b8`. Los pedidos venían de la lista de Diego Elizalde en `FALTANTES.txt`.

## 1. Error al subir el ECG escaneado desde la app

Al escanear un electrocardiograma, la cámara y el recorte funcionaban, pero la subida terminaba con
el mensaje «Unsupported FormDataPart implementation». La causa estaba en Expo. Desde el SDK 52, Expo
reemplaza el `fetch` global de React Native por su propia implementación (`expo/fetch`). Esa
implementación sólo acepta en un `FormData` textos, objetos `Blob` u objetos con `bytes()`. La app
adjuntaba la foto como `{ uri, name, type }`, la forma propia de React Native para un archivo local, y
`expo/fetch` la rechazaba antes de enviar la petición.

Cambiamos la subida para que use `XMLHttpRequest`, que Expo no reemplaza. El `XMLHttpRequest` de
React Native lee el archivo desde la `uri` y lo envía sin cargarlo completo en la memoria de
JavaScript. La función es `postForm`, en `mobile/expo-app/src/api.ts`, y la usan `upload.ts` y
`api.uploadStudy`. Tiene un límite de 120 s porque la inferencia de la IA puede tardar.

Descartamos la variable `EXPO_PUBLIC_USE_RN_FETCH`, que devuelve el `fetch` de React Native a toda la
app. Arreglaba la subida, pero cambiaba el comportamiento de todas las demás llamadas.

## 2. Verificación en dos pasos

### Cómo funciona

El inicio de sesión tiene dos pasos. En el primero el usuario escribe correo y contraseña. Si son
correctos, el servidor todavía no entrega la sesión: responde con un token intermedio que dura diez
minutos y sólo sirve para el segundo paso. En el segundo paso el usuario escribe el código de seis
dígitos de su app autenticadora. Funciona con Google Authenticator, Microsoft Authenticator o
cualquier app compatible con TOTP (RFC 6238).

La primera vez, el usuario todavía no tiene autenticador. El servidor genera un secreto de 160 bits
y lo devuelve con un código QR y una URL `otpauth://`. En la web el médico escanea el QR. En el
teléfono no se puede escanear un QR que está en la misma pantalla, así que la app abre la URL
directamente en Google Authenticator y deja la clave visible para capturarla a mano si hace falta. El
secreto propuesto viaja firmado dentro del token intermedio. Se guarda sólo cuando el usuario escribe
un código correcto.

El médico pasa el segundo paso en cada acceso a la web. El paciente lo pasa sólo la primera vez que
entra desde un teléfono: al verificar el código recibe un token de dispositivo, que la app guarda en
SecureStore (el Keystore de Android). En los accesos siguientes la app envía ese token junto con la
contraseña y el servidor abre la sesión sin pedir código. El servidor guarda únicamente el SHA-256 del
token, en la tabla `trusted_devices`. SecureStore se borra al desinstalar la app, de modo que
reinstalarla cuenta como teléfono nuevo.

### Protecciones

El secreto TOTP se guarda cifrado con AES-256-GCM (`web/backend/src/auth/secretBox.ts`). La clave
sale de la variable `MFA_ENCRYPTION_KEY`; en Azure es el secreto `mfa-key` de la Container App del
backend. Esa clave no debe cambiar. Con otra clave los secretos guardados ya no se descifran y todos
los usuarios tendrían que configurar el autenticador otra vez.

El servidor acepta el código del periodo actual y el de un periodo antes o después, para tolerar
relojes desfasados. Guarda el último periodo usado por cada usuario, así que un código aceptado no
sirve una segunda vez. Tras cinco códigos incorrectos la cuenta queda bloqueada quince minutos y el
servidor responde 429. Ese contador vive en memoria, lo que basta mientras el backend corra con una
sola réplica. Los intentos, altas y accesos quedan en `audit_log`.

Escribimos TOTP con `node:crypto` en lugar de añadir una librería. El algoritmo ocupa unas sesenta
líneas (`web/backend/src/auth/totp.ts`) y lo probamos contra los vectores del RFC 6238. La única
dependencia nueva del backend es `qrcode`, para dibujar el QR.

### Diferencia con el modelo de seguridad

`docs/SEGURIDAD.md` proponía delegar el inicio de sesión en Azure Entra External ID. Ese tenant no se
creó, y pasar a OIDC obligaba a rehacer el acceso en la web y en la app. El backend sigue emitiendo
sus propios JWT y ahora exige el segundo factor. La sección 0.1 de `SEGURIDAD.md` resume qué controles
quedaron cubiertos y cuáles siguen pendientes.

## 3. Alta de pacientes y primer acceso a la app

La barra lateral de la web tiene una opción nueva, «Nuevo paciente». El formulario pide los datos de
una ficha de identificación: nombre, fecha de nacimiento, sexo, CURP, estado civil, ocupación, correo,
teléfono, domicilio, contacto de emergencia con parentesco y teléfono, tipo de sangre, peso, talla,
antecedentes personales patológicos, antecedentes heredofamiliares, alergias y medicamentos actuales.
Son obligatorios el nombre, la fecha de nacimiento, el sexo, el correo y el teléfono. La edad y el IMC
se calculan solos. Los mismos campos se editan después en la pestaña «Datos del paciente».

El servidor asigna el número de expediente con el siguiente consecutivo. En PostgreSQL la asignación
toma un candado de transacción, para que dos altas simultáneas no reciban el mismo número.

El correo es obligatorio porque con él se crea la cuenta del paciente para la app. La cuenta nace sin
contraseña y con un código de activación de ocho caracteres, por ejemplo `GBWD-54AH`, que vence en
siete días. El médico ve el código una sola vez, al terminar el alta, y se lo entrega al paciente; el
servidor guarda sólo su hash. Si el código se pierde o vence, el médico genera otro en «Datos del
paciente». Ahí mismo ve si la cuenta está sin crear, pendiente o activa, y puede crear la cuenta de un
paciente registrado antes de este cambio, siempre que tenga correo.

Añadimos el código de activación por una razón concreta. Sin él, cualquiera que conociera el correo
de un paciente recién registrado podría abrir la app, elegir una contraseña y quedarse con su
expediente.

En la app el paciente toca «Activar mi cuenta» y sigue tres pasos. Escribe su correo y el código.
Crea una contraseña de al menos ocho caracteres con letras y números. Configura su app autenticadora y
escribe el código de seis dígitos. Con ese código el servidor guarda la contraseña y el autenticador en
una sola operación, borra el código de activación y deja el teléfono como de confianza.

## 4. Visor de imágenes en la web

En la pantalla del estudio, las imágenes de «¿Cómo se obtiene la señal?» abrían otra pestaña del
navegador. Ahora se abren en un visor dentro de la misma página, con el título del paso, su
explicación y un botón para cerrar. También se cierra con Esc o con un clic fuera de la imagen
(`web/frontend/src/components/ImageViewer.tsx`).

## 5. API y base de datos

| Ruta | Uso |
|---|---|
| `POST /api/auth/mfa/verify` | Segundo paso del acceso |
| `POST /api/auth/activation/start` | Comprueba el correo y el código de activación |
| `POST /api/auth/activation/complete` | Guarda la contraseña y el autenticador |
| `POST /api/patients` | Alta de paciente |
| `POST /api/patients/{id}/activation-code` | Código de activación nuevo |

`POST /api/auth/login` acepta `device_token` y puede responder `mfa_required` o
`mfa_setup_required` en lugar de la sesión. El contrato quedó en `docs/api/openapi.yaml` (versión
0.2.0).

El esquema (`web/backend/src/store/schema.sql`) se amplía solo cuando arranca el backend y se aplica
sobre la base existente sin perder datos. La tabla `users` ganó `totp_secret`, `totp_last_step`,
`activation_code_hash` y `activation_expires_at`. La tabla `patients` ganó los campos de la ficha. La
tabla nueva `trusted_devices` guarda los teléfonos de confianza.

## 6. Pruebas

| Conjunto | Resultado |
|---|---|
| Backend (Vitest) | 63 pruebas en verde |
| Backend (BDD, Cucumber) | 3 escenarios en verde |
| Web (Vitest + Testing Library) | 13 pruebas en verde |
| App móvil (Jest) | 10 pruebas en verde |
| `PostgresStore` contra PostgreSQL 16 en Docker | 27 comprobaciones correctas |

El flujo completo de acceso se prueba en `web/backend/tests/auth.test.ts` y
`web/backend/tests/altaPaciente.test.ts`, con el reloj fijo para que el periodo de 30 s no cambie a
mitad de una prueba. Las demás pruebas del backend parten de una sesión firmada directamente, porque
un código TOTP no se puede reutilizar dentro de su periodo. En el navegador revisamos la página de
alta, la ficha del paciente con su cuenta pendiente y el visor de imágenes.

Después de instalar el APK nuevo, Diego escaneó un electrocardiograma con la app en su Galaxy M35 y la
subida funcionó. Con eso quedó confirmado en el teléfono el arreglo de la sección 1.

## 7. Despliegue

El mismo 13 de septiembre construimos las imágenes `cardio-back:v3` y `cardio-front:v4` y las
desplegamos en Azure con `infra/azure/redeploy-v3.ps1`. El script creó el secreto `mfa-key` en la
Container App del backend. Las revisiones activas quedaron como `ca-cardio-back--0000003` y
`ca-cardio-front--0000004`. Al arrancar, el backend amplió el esquema de PostgreSQL sin tocar los datos
existentes y `/health` respondió con la IA conectada.

La verificación dio el resultado esperado en los cuatro puntos. El login del médico y el del paciente
pidieron configurar el autenticador en lugar de abrir sesión. La activación con un código falso
respondió 401, igual que el alta de paciente sin sesión. La web publicada ya incluía «Nuevo paciente».

La verificación del script no completa el segundo paso con ninguna cuenta real: si lo hiciera, el
autenticador del médico quedaría ligado a un secreto que sólo conoce el script. Comprueba que la
contraseña sola ya no abre sesión y que las rutas nuevas responden. La prueba de punta a punta
(`infra/azure/e2e-v2.ps1`) ahora pide el código del autenticador del médico como parámetro. Diego
decidió dejar esa prueba para más adelante, cuando configure su autenticador.

## 8. Pendientes

- No existe pantalla para restablecer un autenticador perdido. Mientras tanto se hace en la base, con
  el SQL de `docs/SEGURIDAD.md` §0.1.
- El bloqueo por intentos vive en memoria y dejaría de ser fiable con más de una réplica del backend.
- Si el médico cambia el correo de un paciente con cuenta activa, cambia el dato del expediente pero
  no el correo con el que el paciente entra a la app.
- Siguen pendientes la firma de recetas con TOTP, la verificación de cédula y el límite de intentos en
  el paso de la contraseña.
