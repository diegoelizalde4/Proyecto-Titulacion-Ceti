# 2026-09-18 — Sesión recordada en la app, actualización del APK y contraseña del administrador

## 1. Contraseña del administrador

Definida y guardada en `C:\Users\diego\.cardiodetect\` (fuera del repositorio): `credenciales.txt`
(acceso en claro) y `azure-secrets.env` (`ADMIN_EMAIL`, `ADMIN_PASSWORD`), junto al resto de secretos.

Al revisarlo apareció un hueco: `configCheck.ts` tenía `Admin2026!` en su lista de contraseñas de
demostración **pero no comprobaba la del administrador**, así que un despliegue en producción con la
credencial publicada habría arrancado sin protestar —y quien leyera el repositorio podría darse de
alta como médico—. Ahora `ADMIN_PASSWORD` se comprueba como las demás y la prueba de
`tests/configCheck.test.ts` lo cubre. `.env.example` documenta las tres variables del administrador.

## 2. La app ya no pide la contraseña en cada apertura

El token vivía sólo en memoria: cerrar la app obligaba a escribir correo, contraseña y —si el teléfono
era nuevo para el servidor— el código del autenticador.

`src/session.ts` guarda en SecureStore (Android Keystore) **sólo** el `refresh_token` y los datos
públicos del usuario. Al abrir, la app lo canjea por una sesión nueva y entra directo; el
`access_token` de 15 minutos no se guarda nunca. `App.tsx` muestra una pantalla de arranque mientras
comprueba, para que el formulario de contraseña no parpadee.

Además, `api.ts` renueva el token cuando el servidor responde 401 y repite la llamada (una sola vez, y
nunca en `/auth/*`, donde un 401 significa credencial incorrecta). Antes, una sesión de más de 15
minutos empezaba a fallar sin explicación; ahora tampoco se pierde la foto de un ECG que se sube justo
cuando el token caduca.

Lo que implica: quien desbloquee el teléfono entra a la app sin contraseña, como en una app de banca.
Se vuelve a pedir al cerrar sesión, tras 7 días sin abrirla o si el administrador desactiva la cuenta.
Un fallo de red no borra la sesión; un rechazo del servidor sí.

## 3. Instalar versiones nuevas como actualización

Android conserva los datos de una app —la sesión recordada incluida— sólo si la instalación es una
**actualización**: mismo paquete, misma firma y `versionCode` que no baje. Desinstalar borra todo.

- La clave de firma se copió a `~/.cardiodetect/android-firma.keystore`. Es la misma con la que se
  firmó el APK instalado hoy en el teléfono; si se pierde, ningún APK futuro se instalará encima.
- `scripts/actualizar-apk.ps1` (`npm run android:actualizar`) restaura esa clave después de
  `expo prebuild` —que reescribe `android/`—, compila el APK de release y lo instala con
  `adb install -r`. Si la firma no coincide (por ejemplo, contra un APK de EAS) lo dice y explica que
  la única salida es desinstalar una vez.
- `app.json`: versión 1.1.0, `versionCode` 2.

**No probado en el teléfono:** aquí no hay JDK ni dispositivo conectado. Falta correr el script contra
el teléfono de Diego y confirmar que la app se abre con la sesión iniciada.

## 4. Pruebas

Móvil: 38 (antes 25); cobertura de líneas 36.5 % (antes 30.2 %). Nuevas: `src/session.test.ts` (9) y
el bloque de renovación del token en `src/api.test.ts` (4). En el backend, la comprobación de
configuración sigue en verde con la nueva variable.
