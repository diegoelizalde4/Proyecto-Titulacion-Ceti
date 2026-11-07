# CardioDetect: seguridad de la aplicación

> **Nivel 2 de 3: ingeniería.** Este es el documento técnico del tema. El mismo tema está explicado para cualquier persona, con analogías, en `docs/niveles/basico/13-seguridad.md`, y analizado para maestría y doctorado en `docs/niveles/posgrado/13-seguridad.md`. **Estado al 6 de noviembre de 2026:** ninguna brecha se corrigió después del 27 de septiembre: el código del backend, la web y la app no ha cambiado desde entonces.

Estado al 27 de septiembre de 2026. Parte del análisis de seguridad del 24 de septiembre (código,
dependencias y peticiones de sólo lectura al sistema publicado) y lo completa con lo que se comprobó en
Azure el 27: la regla del firewall de PostgreSQL, que había quedado como pregunta abierta, y la
configuración de la cuenta de almacenamiento. Diego decidió documentar las brechas sin corregirlas
todavía; la sección 15 propone el orden para hacerlo. El 7 de octubre se amplió la sección 5 con las
librerías que intervienen en la seguridad y las funciones que implementan cada control.

## Contenido

1. Qué se protege y de quién
2. Paradigmas y marcos de referencia
3. Cómo se decidió cada técnica
4. Cómo se construyó
5. Primitivas criptográficas, librerías y funciones
6. Autenticación en dos pasos
7. Tokens y sesiones
8. Alta y activación de cuentas
9. Autorización: quién ve qué
10. Protección de los datos
11. Configuración, secretos, encabezados y bitácora
12. Cómo se probó
13. Análisis del 24 y del 27 de septiembre
14. Brechas conocidas
15. Plan de corrección

---

## 1. Qué se protege y de quién

CardioDetect guarda electrocardiogramas, diagnósticos, recetas y datos de identidad de pacientes:
datos personales sensibles. El equipo fijó un grado de seguridad «reforzado» con la
NOM-024-SSA3-2012 como referencia y lo documentó en `docs/SEGURIDAD.md` el 1 de septiembre. Este
documento explica cómo está implementado, con qué criterios se eligió cada técnica, cómo se construyó y
qué falta.

| Amenaza | Control implementado | Sección |
|---|---|---|
| Robo o adivinación de la contraseña | Segundo factor TOTP; bloqueo tras 5 códigos erróneos | 6 |
| Base de datos filtrada | Contraseñas con scrypt; secretos TOTP cifrados con AES-256-GCM | 5, 6 |
| Token de acceso robado | Vida de 15 minutos | 7 |
| Activar la cuenta de otra persona | Código de activación de un solo uso, 7 días | 8 |
| Un usuario ve datos ajenos | Autorización por recurso en cada consulta | 9 |
| Imagen de un ECG accesible por URL | Enlace firmado de 10 minutos ligado al estudio | 10 |
| Llamadas directas a la IA | IA sin entrada pública y clave de servicio | 10 |
| El paciente lee un prediagnóstico sin revisar | El servidor no se lo envía; sólo una alerta sin diagnóstico si es de riesgo alto | 10 |
| Despliegue con credenciales de demostración | El backend no arranca en producción | 11 |
| Acción sin responsable | Bitácora con autor, fecha y acción | 11 |

```mermaid
flowchart LR
  U[Usuario] -->|HTTPS| F[Web nginx]
  U -->|HTTPS| B[Backend]
  F -->|/api| B
  B -->|red interna +<br/>X-Service-Key| IA[IA]
  B -->|TLS| DB[(PostgreSQL)]
  B -->|identidad<br/>administrada| S[(Blob Storage)]
```

La frontera de confianza es el backend. Todo lo que llega de un cliente se trata como no confiable
hasta validarlo, y sólo el backend tiene credenciales para la base, el almacenamiento y la IA.

## 2. Paradigmas y marcos de referencia

El equipo diseñó la seguridad con ocho paradigmas y tomó como referencia la NOM-024-SSA3-2012, la
LFPDPPP y el OWASP Top 10. Los paradigmas explican por qué existe cada control de las secciones 5 a 11;
los marcos fijaron cuánto había que proteger.

| Paradigma | Qué significa en CardioDetect | Dónde se ve |
|---|---|---|
| Seguridad desde el diseño | El modelo de seguridad se escribió el 1 de septiembre, antes de programar el segundo factor, la activación de cuentas y el panel de administración | `docs/SEGURIDAD.md` |
| Defensa en profundidad | Cada amenaza tiene al menos dos barreras independientes: contraseña y código TOTP, rol y recurso, red interna y clave de servicio | Secciones 6, 9 y 10 |
| El backend como única frontera de confianza | El cliente nunca decide. Todo lo que llega se valida con zod y se autoriza en el servidor, aunque la interfaz ya lo haya filtrado | Sección 9 |
| Mínimo privilegio | El médico ve sólo a sus pacientes, el administrador no abre expedientes, la IA no recibe tráfico de internet y el backend entra a Blob Storage sin claves | Secciones 9 y 10 |
| Fallar cerrado | Ante la duda el sistema niega: una configuración insegura impide arrancar, un token vencido da 401 y una foto sin papel milimétrico no recibe prediagnóstico | Secciones 7 y 11 |
| Privacidad desde el diseño | Se guarda y se muestra lo mínimo: las notificaciones no llevan el diagnóstico, el paciente no recibe el prediagnóstico, las fotos se borran a los 90 días y nadie se registra como paciente sin que su médico lo dé de alta | Secciones 8 y 10 |
| Trazabilidad | Cada acción clínica o de acceso deja autor, acción, recurso y hora | Sección 11 |
| Humano en el ciclo | La IA propone y el médico decide la clase final. Es también un control de seguridad clínica: un error del modelo no llega al expediente sin revisión | Sección 9 |

Los paradigmas no se aplicaron por igual en todas las capas. El mínimo privilegio no llegó a la base de
datos, donde el backend entra con el usuario administrador del servidor, ni al firewall de PostgreSQL,
que acepta conexiones de cualquier servicio de Azure (sección 14).

| Marco | Qué se tomó de él | Estado al 27 de septiembre |
|---|---|---|
| NOM-024-SSA3-2012, sistemas de información de registro electrónico para la salud | El grado «reforzado», la bitácora, la firma de recetas y el cifrado de al menos 128 bits | Parcial: la firma sigue siendo simple y no se registran las consultas al expediente |
| LFPDPPP, Ley Federal de Protección de Datos Personales en Posesión de los Particulares | Los datos de salud son datos personales sensibles: acceso por rol y cifrado en tránsito y en reposo | Controles técnicos implementados; el aviso de privacidad y los derechos ARCO no se revisaron aquí |
| OWASP Top 10 (2021) | Lista de revisión: control de acceso, fallas criptográficas, inyección, configuración insegura y componentes vulnerables | Revisado el 24 de septiembre (sección 13) |
| RFC 6238 y RFC 4226 | El algoritmo del código del autenticador (TOTP sobre HOTP) | Implementado y probado con los vectores del RFC |
| RFC 7519 y RFC 7518 | El formato JWT y la clave mínima de 256 bits para HS256 | Implementado |
| NIST SP 800-63B | Límite de intentos fallidos (a lo sumo 100 seguidos) y contraseñas de al menos 8 caracteres cuando hay segundo factor | Se usó como vara en el análisis |
| Hoja de OWASP para guardar contraseñas | Parámetros mínimos de scrypt: N = 2¹⁷, r = 8, p = 1 | El backend usa N = 2¹⁴ (sección 14) |

El plan de riesgos del proyecto ya pedía en el riesgo R-06 un límite de intentos, auditoría de accesos y
una revisión OWASP antes de desplegar. La revisión se hizo el 24 de septiembre; los otros dos puntos
siguen abiertos.

## 3. Cómo se decidió cada técnica

Cada técnica se eligió con cuatro criterios: que cerrara una amenaza de la sección 1, que la pudiera
construir y mantener una sola persona, que no sumara costo a la suscripción Azure for Students y que se
pudiera probar de forma automática. Cuando dos opciones cumplían, ganó la que agregaba menos
dependencias.

| Decisión | Se eligió | Otras opciones | Por qué |
|---|---|---|---|
| Segundo factor | TOTP propio en el backend | Azure Entra External ID (el diseño del 1 de septiembre), SMS | El tenant de Entra no existía y OIDC obligaba a rehacer el acceso en la web y en la app. SMS cuesta por mensaje y depende de la línea telefónica; TOTP funciona sin red en el teléfono |
| Código TOTP | 82 líneas sobre `node:crypto` | otplib, speakeasy | El acceso no depende de una librería de terceros; el RFC es corto y los vectores oficiales permiten probarlo |
| Contraseñas | scrypt | bcrypt, Argon2id | Viene en la biblioteca estándar de Node y es costoso en memoria. Argon2id y bcrypt exigen paquetes con código nativo, más difíciles de compilar en la imagen Docker |
| Sesión | JWT sin estado, HS256 | Sesiones guardadas en el servidor, RS256 | Una sola API para la web y la app. El backend emite y verifica sus propios tokens, así que una clave simétrica basta. El costo es que no se pueden revocar (sección 14) |
| Secreto del autenticador | AES-256-GCM en la aplicación | `pgcrypto` en la base, Key Vault | GCM cifra y autentica; la clave vive fuera de la base, así que una copia de la base no genera códigos. Key Vault quedó pendiente |
| Autorización | Rol en el middleware y una consulta por recurso (`canAccessPatient`) | Filtrar en el cliente, Row Level Security de PostgreSQL | Una sola regla la usan todas las rutas. RLS habría exigido pasar la identidad del usuario a cada conexión |
| Entrada | Esquemas zod | Validación a mano | Declarativo y devuelve errores por campo que la interfaz muestra junto al campo |
| SQL | Consultas parametrizadas con `pg` | Un ORM | El equipo controla el SQL y el esquema; para evitar inyección bastan los parámetros `$1, $2` |
| Imágenes | Enlace firmado de 10 minutos (`?t=`) | Blob público, SAS de Azure directa | Una etiqueta `<img>` no manda `Authorization`. El token hace lo que una SAS, pero pasa antes por el control de acceso y no expone la cuenta de almacenamiento |
| Almacenamiento | Identidad administrada | Clave de la cuenta en una variable | No hay clave que se filtre ni que rotar |
| Servicio de IA | Ingreso interno y `X-Service-Key` | IA pública con clave | Dos barreras; la IA nunca necesita tráfico de internet |
| Avisos en tiempo real | SSE leído con `fetch` y el mismo JWT | `EventSource` con el token en la URL, WebSocket | `EventSource` no manda encabezados; un token en la URL queda en registros. La conexión se cierra cuando vence el token |
| Sesión en el teléfono | SecureStore (Keystore de Android) | AsyncStorage | AsyncStorage guarda texto sin cifrar en los datos de la app |
| Sesión en la web | Acceso en `localStorage`, renovación en `sessionStorage` | Cookie HttpOnly | La sesión muere al cerrar el navegador de una computadora compartida. La cookie HttpOnly es mejor frente a XSS y quedó como corrección (sección 14) |
| Alta de pacientes | El médico crea la cuenta y entrega un código de activación | Registro libre | El médico conoce al paciente en persona; nadie activa una cuenta ajena sabiendo sólo el correo |
| Segundo factor del paciente | Sólo en un teléfono nuevo | Código en cada acceso | Ajuste pedido por Diego para reducir la fricción de quien abre la app en su propio teléfono |
| Configuración | `configCheck.ts` impide arrancar | Una lista de pasos en la documentación | Un despliegue mal configurado falla al arrancar en vez de servir datos clínicos con la puerta abierta |

### Parámetros y de dónde sale cada valor

| Parámetro | Valor | Razón |
|---|---|---|
| Token de acceso | 15 min | Limita lo que sirve un token robado; la web y la app lo renuevan solas |
| Token de renovación | 7 días | El teléfono recuerda la sesión una semana |
| Token intermedio del segundo paso | 10 min | Tiempo para abrir el autenticador o configurarlo la primera vez |
| Enlace firmado de archivos | 10 min | Lo que tarda en cargarse una pantalla; un enlace copiado sirve poco tiempo |
| Código TOTP | 6 dígitos, 30 s, SHA-1, ±1 periodo | Lo que aceptan Google y Microsoft Authenticator; ±1 tolera relojes desfasados hasta 30 s |
| Secreto TOTP | 160 bits aleatorios | Tamaño que recomienda el RFC 4226 |
| Bloqueo por códigos erróneos | 5 fallos, 15 min | Deja 480 intentos al día en lugar de miles por minuto |
| Código de activación | 8 caracteres de 31 símbolos, 7 días | 31⁸ ≈ 8.5 × 10¹¹ combinaciones; una semana para que el paciente instale la app |
| scrypt | Sal de 16 B, salida de 64 B, N = 2¹⁴, r = 8, p = 1 | Valores por defecto de Node; OWASP pide N = 2¹⁷ (sección 14) |
| AES-256-GCM | IV aleatorio de 12 B, etiqueta de 16 B | 12 B es el tamaño de IV recomendado para GCM |
| `JWT_SECRET` | 32 caracteres o más | HS256 pide una clave de al menos 256 bits (RFC 7518, sección 3.2) |
| Token de dispositivo de confianza | 32 B aleatorios; el servidor guarda su SHA-256 | 256 bits no se adivinan; con sólo la huella, una copia de la base no da el token |
| Contraseña del paciente | 8 caracteres o más, con letra y número | NIST acepta 8 cuando hay segundo factor |
| Contraseña de médico y administrador | 10 caracteres o más, con letras y números | Cuentas con más alcance |
| Subidas | 15 MB por archivo, 2 MB por JSON, 20 MB en nginx | Una foto de celular en alta resolución cabe; un cuerpo enorme no |
| Fotos de ECG en Blob | Se borran a los 90 días | Menos tiempo guardada una foto que puede traer el nombre del paciente; la predicción y la validación quedan en la base |
| Espera máxima a la IA | 20 s | El análisis tarda unos 4 s; una IA colgada no deja al médico esperando |

El bloqueo de 5 fallos tiene un límite que conviene conocer. Con la ventana de ±1 periodo hay hasta 3
códigos válidos, así que cada intento acierta con probabilidad 3 en un millón. Quien ya tiene la
contraseña y prueba 480 veces al día acierta con probabilidad cercana al 0.14 % diario, porque el
contador vuelve a cero al terminar cada bloqueo. NIST pide desactivar el autenticador tras 100 fallos
seguidos (sección 14).

## 4. Cómo se construyó

La seguridad se construyó en ocho rondas entre el 3 de julio y el 24 de septiembre de 2026. Primero se
hizo funcionar la plataforma con lo básico (contraseña, JWT y roles); después se cerraron los huecos que
impedían desplegar; al final se agregó el segundo factor, el control fino por paciente y la protección
del paciente frente al prediagnóstico sin revisar. Cada ronda quedó en un commit con sus pruebas.

| Fecha | Commit | Qué se agregó | Por qué en ese momento |
|---|---|---|---|
| 24 sep, tarde | `c245bd7` | El servidor deja de enviar al paciente el prediagnóstico; alerta sin diagnóstico al paciente y alerta en tiempo real al médico por SSE, con la conexión atada a la vida del token | El paciente veía clase y porcentajes antes de la revisión médica (brecha 7) |
| 24 sep | `625130d` | Borrado de estudios indebidos con motivo obligatorio en la bitácora; el lector de la IA rechaza fotos sin papel milimétrico, como caras o capturas de pantalla | Desde la app se podían subir fotos que no eran un ECG y quedaban en el expediente |
| 21 sep | `ff8f5c4` | Tiempo límite de 20 s a la IA; el backend deja de anunciar Express | Dos defectos abiertos del documento de pruebas |
| 18 sep | `0fb7fb3`, `f51eb7b` | Rol de administrador con segundo factor; pacientes compartidos con una sola regla de acceso (`canAccessPatient`); `configCheck` revisa también la contraseña del administrador; sesión del teléfono en SecureStore; renovación de la web en `sessionStorage`; avisos sin diagnóstico; prueba de humo | Había más de un médico por paciente y la app pedía contraseña y código cada vez que se cerraba |
| 13 sep | `f4325b8` | Acceso en dos pasos con TOTP, secretos cifrados con AES-256-GCM, bloqueo por intentos, alta de pacientes con código de activación, dispositivos de confianza | La contraseña sola abría expedientes en un sistema ya publicado en Azure |
| 12 sep | `391b09c` | Expediente con archivos validados por sus primeros bytes, Blob Storage con identidad administrada; despliegue con la IA en red interna y todo por HTTPS | Primer despliegue en Azure |
| 6 sep | `eb96fa1`, `0b11e9b` | La imagen del ECG se guarda y se sirve con enlace firmado; PostgreSQL con consultas parametrizadas; `configCheck.ts` impide arrancar con secretos de demostración o CORS abierto | Faltas P0 que bloqueaban el despliegue |
| 1 sep | `8f325c1` | Modelo de seguridad en `docs/SEGURIDAD.md`: grado reforzado, Entra External ID, TOTP de firma y verificación de cédula | Definido con el equipo antes de construir el resto |
| 3 jul | `0a6bd2f` | Backend Node con contraseñas scrypt, JWT de 15 minutos y roles médico y paciente | Primera versión de la plataforma web |

El modelo del 1 de septiembre y lo construido se separaron en tres puntos. El segundo factor se hizo
dentro del backend en lugar de Entra, la firma siguió con contraseña en lugar de TOTP y la cédula no se
verifica. `docs/SEGURIDAD.md` lo registra en sus secciones 0.1 y 0.2, pero su sección 4 todavía
describe el diseño completo (sección 13).

## 5. Primitivas criptográficas, librerías y funciones

Toda la criptografía del backend sale del módulo `node:crypto`, salvo la firma de los JWT. No se
escribió ningún algoritmo criptográfico propio: el código del proyecto sólo combina primitivas
estándar.

| Uso | Primitiva | Parámetros | Archivo (en `web/backend/src/`) |
|---|---|---|---|
| Contraseñas de acceso y de firma, códigos de activación | scrypt | Sal aleatoria de 16 bytes, salida de 64 bytes, costo N = 2¹⁴ (valor por defecto de Node), comparación en tiempo constante | `auth/password.ts` |
| Códigos del autenticador | HMAC-SHA1 (TOTP, RFC 6238) | 6 dígitos, periodo de 30 s, tolerancia de ±1 periodo | `auth/totp.ts` |
| Secretos TOTP guardados | AES-256-GCM | IV aleatorio de 12 bytes, etiqueta de autenticación; clave SHA-256 de `MFA_ENCRYPTION_KEY` | `auth/secretBox.ts` |
| Tokens de sesión, intermedios y de recursos | JWT HS256 (`jsonwebtoken` 9.0) | Secreto `JWT_SECRET` de 32 caracteres o más | `auth/jwt.ts` |
| Tokens de dispositivo de confianza | SHA-256 | El servidor guarda sólo la huella | `services/mfa.ts` |
| Tokens y códigos aleatorios | `randomBytes`, `randomInt` | Generador criptográfico del sistema | varios |

TOTP usa SHA-1 porque es lo que implementan Google Authenticator y Microsoft Authenticator. En HMAC,
SHA-1 sigue siendo seguro: sus debilidades conocidas son de colisiones, que no afectan a este uso.

El formato del secreto cifrado lleva versión (`v1.iv.tag.datos`), para poder cambiar de algoritmo sin
romper los secretos ya guardados.

Todos los JWT del sistema se firman con el mismo `JWT_SECRET`, pero llevan un campo `type` distinto
(`access`, `refresh`, `mfa`, `activation`, `image`, `file`, `avatar`, `announcement`) y cada ruta
exige el suyo. Un token de imagen no sirve como sesión, ni uno de renovación como acceso.

### Librerías que intervienen en la seguridad

| Librería | Versión | Dónde | Para qué se usa |
|---|---|---|---|
| `node:crypto` | Node 20 | Backend | scrypt, AES-256-GCM, HMAC-SHA1, SHA-256 y números aleatorios criptográficos (tabla anterior) |
| `jsonwebtoken` | 9.0.3 | Backend | Firmar y verificar los JWT HS256 con caducidad (`expiresIn`) |
| `qrcode` | 1.5.4 | Backend, `services/mfa.ts` | Dibujar el QR del autenticador como imagen PNG en base64 (`QRCode.toDataURL`, 220 px) |
| `zod` | 3.25.76 | Backend, todas las rutas que reciben datos | Validar cada cuerpo contra un esquema antes de tocar la base; lo que no cumple responde 422 con el error por campo |
| `multer` | 1.4.5-lts.2 | Backend, rutas con archivos | Recibir archivos en memoria con límite de tamaño (15 MB para el ECG y los adjuntos, 5 MB para fotos de perfil y anuncios) |
| `cors` | 2.8.6 | Backend, `app.ts` | Aceptar peticiones sólo de los orígenes de `CORS_ORIGINS` |
| `@azure/identity` | 4.13.2 | Backend, `services/storage.ts` | `DefaultAzureCredential`: entrar a Blob Storage con la identidad administrada del contenedor, sin claves en la configuración |
| `expo-secure-store` | 57.0.4 | App | Guardar el token de renovación y el del teléfono de confianza en el almacén cifrado del sistema (Android Keystore) |
| `ajv`, `ajv-formats` | 8.20.0, 3.0.1 | Pruebas del backend | Comprobar que las respuestas reales cumplen `openapi.yaml`, incluidas las de error |

### Las funciones que implementan cada control

Cada control de las secciones 6 a 11 vive en una función corta y con pruebas propias. Esta tabla las
reúne para encontrar rápido dónde está cada uno.

| Función | Archivo | Para qué se usa |
|---|---|---|
| `hashPassword(plain)` | `auth/password.ts` | Guardar una contraseña o un código: sal aleatoria de 16 bytes y scrypt de 64 bytes, en formato `sal:hash` |
| `verifyPassword(plain, stored)` | `auth/password.ts` | Comprobar una contraseña con `timingSafeEqual`, que tarda lo mismo acierte o falle |
| `seal(plain)`, `unseal(sealed)` | `auth/secretBox.ts` | Cifrar y descifrar el secreto TOTP con AES-256-GCM; el formato `v1.iv.tag.datos` permite cambiar de algoritmo |
| `base32Encode`, `base32Decode`, `generateTotpSecret` | `auth/totp.ts` | Crear un secreto de 20 bytes aleatorios y escribirlo en base32, el alfabeto que leen los autenticadores |
| `hotp(secret, counter)`, `totpCode`, `currentStep` | `auth/totp.ts` | Calcular el código de 6 dígitos de un periodo de 30 s (RFC 4226 y 6238) |
| `matchTotp(secret, code)` | `auth/totp.ts` | Aceptar el código del periodo actual, el anterior o el siguiente y devolver cuál fue, para que `consumeTotpStep` impida reusarlo |
| `otpauthUrl(secret, account, issuer)` | `auth/totp.ts` | El enlace `otpauth://totp/...` que contiene el QR |
| `signAccess`, `signRefresh`, `verify` | `auth/jwt.ts` | Tokens de sesión: acceso de 15 minutos y renovación de 7 días |
| `signMfaToken`, `signActivationToken`, `verifyStepToken` | `auth/jwt.ts` | Tokens intermedios de 10 minutos entre la contraseña y el código, o durante la activación; llevan firmado el secreto propuesto para que el cliente no lo cambie |
| `signResourceToken`, `verifyResourceToken` | `auth/jwt.ts` | Enlaces firmados de 10 minutos para una imagen, un adjunto, una foto de perfil o un anuncio, ligados a un solo recurso |
| `requireAuth` | `middleware/auth.ts` | Exigir un token `access` válido y un usuario existente y activo; deja el usuario en `req.user` |
| `requireDoctor`, `requireAdmin` | `middleware/auth.ts` | Exigir el rol; si no, 403 |
| `Store.canAccessPatient(patientId, doctorId)` | `store/` | Autorización por paciente: el médico titular o uno con acceso compartido; la usan 12 puntos de las rutas |
| `isLocked`, `registerFailure`, `clearFailures` | `services/attempts.ts` | Bloquear 15 minutos una clave tras 5 códigos erróneos, en memoria |
| `authenticatorSetup(user, secret)` | `services/mfa.ts` | Devolver el secreto, el enlace y el QR para configurar el autenticador |
| `trustDevice`, `isTrustedDevice` | `services/mfa.ts` | Registrar un teléfono de confianza (token de 32 bytes del que el servidor guarda sólo la huella SHA-256) y reconocerlo después |
| `newActivationCode`, `normalizeActivationCode`, `pendingPatientAccount` | `services/mfa.ts` | Código de activación de 8 caracteres sin letras confusas (sin 0, O, 1, I ni L), válido 7 días y guardado como hash; cuenta de paciente pendiente de activar |
| `publicUser`, `sessionResponse` | `services/mfa.ts` | Quitar hashes y secretos del usuario antes de responder |
| `findConfigIssues`, `assertSafeConfig` | `configCheck.ts` | Al arrancar en producción, negarse a iniciar con secreto JWT de desarrollo o corto, CORS abierto, sin clave de la IA, sin base de datos o con contraseñas de demostración |
| `sniffType(buf)`, `safeFileName(name)` | `services/validation.ts` | Tipo real de un archivo por sus primeros bytes (PDF, JPEG, PNG, WebP) y nombre de archivo sin rutas ni caracteres peligrosos |
| `newKey`, `isSafeKey` | `services/storage.ts` | Claves de Blob Storage generadas por el servidor y validadas con una expresión regular contra *path traversal* |
| `Store.log(actor, action, entity)` | `store/` | Escribir la bitácora de auditoría |

En los clientes, la seguridad de la sesión está en tres archivos. En la web, `getToken`, `setToken` y
`setRefreshToken` de `src/api.ts` guardan el token de acceso en `localStorage` y el de renovación en
`sessionStorage`; `renewSession` lo canjea una sola vez aunque fallen varias peticiones a la vez, y
`expireSession` avisa a `auth.tsx` que la sesión venció. En la app, `saveSession`, `restoreSession`,
`clearSession` y `backgroundAccessToken` de `src/session.ts` guardan sólo el token de renovación en
SecureStore y piden uno de acceso nuevo al abrir; `getDeviceToken` y `saveDeviceToken` de
`src/deviceTrust.ts` guardan el token del teléfono de confianza por correo.

## 6. Autenticación en dos pasos

Desde el 13 de septiembre la contraseña sola no inicia sesión. El login tiene dos pasos, y entre ellos
el servidor entrega un token intermedio de 10 minutos que sólo sirve para el segundo.

```mermaid
sequenceDiagram
  participant U as Usuario
  participant B as Backend
  U->>B: POST /auth/login (correo, contraseña)
  alt primera vez
    B-->>U: mfa_setup_required + QR + mfa_token
  else ya configurado
    B-->>U: mfa_required + mfa_token
  end
  U->>B: POST /auth/mfa/verify (mfa_token, código)
  B->>B: bloqueo, código, anti-replay
  B-->>U: tokens de acceso y renovación
```

La primera vez, el secreto propuesto viaja dentro del token intermedio firmado, así que el cliente no lo
puede cambiar; el autenticador queda registrado sólo cuando el usuario demuestra un código válido.

### El código TOTP, implementado a mano

`auth/totp.ts` implementa el RFC 6238 en 82 líneas, sin dependencias. Calcula HMAC-SHA1 del número de
periodos de 30 segundos desde 1970, toma 31 bits según el último nibble y los reduce a 6 dígitos. Las
pruebas lo comparan con los vectores oficiales del RFC.

```ts
export function matchTotp(secret: string, code: string, now = Date.now()): number | null {
  const clean = String(code ?? "").replace(/\s/g, "");
  if (!/^\d{6}$/.test(clean)) return null;
  const step = currentStep(now);
  for (const s of [step, step - 1, step + 1]) {
    if (timingSafeEqual(Buffer.from(hotp(secret, s)), Buffer.from(clean))) return s;
  }
  return null;
}
```

| Control | Cómo funciona |
|---|---|
| Tolerancia de reloj | Se acepta el periodo actual, el anterior y el siguiente |
| Anti-replay | `consumeTotpStep` guarda el último periodo usado; un código ya usado se rechaza |
| Bloqueo | 5 códigos erróneos bloquean 15 minutos con respuesta 429 (`services/attempts.ts`) |
| Comparación | `timingSafeEqual`, para no filtrar aciertos parciales por el tiempo de respuesta |
| Secreto guardado | Cifrado con AES-256-GCM; una copia de la base no basta para generar códigos |

### Dispositivos de confianza

El médico da el código en cada acceso a la web. Al paciente se le pide sólo en un teléfono nuevo: tras
verificarlo, el servidor entrega un `device_token` aleatorio que la app guarda en SecureStore. El
servidor sólo guarda su huella SHA-256 en `trusted_devices`. En el siguiente login, si la app envía ese
token, el segundo paso se omite y la bitácora lo registra como `login auth:trusted_device`.
Reinstalar la app borra el token, así que cuenta como teléfono nuevo.

## 7. Tokens y sesiones

La sesión son dos JWT firmados con HS256. El de acceso vive 15 minutos; el de renovación, 7 días. El
middleware `requireAuth` exige `type: "access"`, busca al usuario en la base y rechaza la cuenta si
está desactivada.

|  | Web | App móvil |
|---|---|---|
| Acceso (15 min) | `localStorage` | Memoria del proceso |
| Renovación (7 días) | `sessionStorage`, se borra al cerrar el navegador | SecureStore, cifrado con el Keystore de Android |
| Tarea en segundo plano | No aplica | Pide un acceso pero no guarda la renovación nueva, para que la sesión no se vuelva eterna |
| Tiempo real | `GET /api/events` con el token en el encabezado; se cierra al vencer y se reabre con uno renovado | No aplica |

La web olvida la sesión al cerrar el navegador porque en un consultorio la computadora se comparte. El
teléfono es personal y la app la recuerda siete días.

Los tokens no tienen estado en el servidor. Eso simplifica el backend, pero tiene tres consecuencias
que se tratan en la sección 14. `POST /auth/logout` no invalida nada en el servidor. Cada renovación
entrega otro token de renovación de 7 días, así que la cadena no termina mientras se siga usando. Y
cambiar la contraseña o restablecer el autenticador desde el panel no corta las sesiones abiertas.

Hoy la única forma de cortar una sesión es desactivar la cuenta, porque `requireAuth` revisa el campo
`active` en cada petición y la conexión de tiempo real muere cuando vence su token. El panel del
administrador tiene ese interruptor para los médicos; para los pacientes no existe.

## 8. Alta y activación de cuentas

Un paciente no se registra solo: lo da de alta su médico. La cuenta nace sin contraseña y con un código
de activación que el médico ve una sola vez y entrega al paciente.

| Propiedad | Valor |
|---|---|
| Formato | 8 caracteres en dos grupos, como `K7QM-4XTR` |
| Alfabeto | 31 símbolos, sin 0/O ni 1/I/L para que no se confundan al dictarlo |
| Combinaciones | 31⁸ ≈ 8.5 × 10¹¹ |
| Vigencia | 7 días (`ACTIVATION_TTL_DAYS`) |
| Cómo se guarda | Derivado con scrypt, igual que una contraseña |
| Intentos | 5 fallos por correo bloquean 15 minutos |

La activación pide el correo y el código, después una contraseña nueva y por último el código del
autenticador. El código de activación existe para que nadie active la cuenta de otra persona conociendo
sólo su correo. Con 5 intentos cada 15 minutos, probar todas las combinaciones tomaría millones de años.
El médico puede emitir un código nuevo mientras la cuenta no se active; el anterior deja de servir.

Las cuentas de médicos las crea el administrador desde su panel, con contraseña de acceso y de firma
distintas, y puede cambiarlas, restablecer el autenticador o desactivar la cuenta.

## 9. Autorización: quién ve qué

Autenticar dice quién es el usuario; autorizar decide qué puede tocar. El backend autoriza en dos
niveles: por rol, con middleware en la ruta, y por recurso, con una consulta en cada petición. El
cliente nunca decide.

| Operación | Paciente | Médico | Administrador |
|---|---|---|---|
| Ver su propio expediente, estudios y recetas | Sí, sin el prediagnóstico de la IA | No aplica | No |
| Ver expedientes | No | Sólo de sus pacientes | No |
| Subir un ECG | A su expediente | A sus pacientes | No |
| Validar un estudio o firmar una receta | No | Sí, de sus pacientes (la receta, sólo quien la creó) | No |
| Transferir un paciente | No | Sólo el médico titular | Sí, desde el panel |
| Crear médicos, repartir pacientes, anuncios, bitácora | No | No | Sí |
| Quitar un estudio indebido | No | De sus pacientes, si no está validado | Sí, si no está validado |

«Sus pacientes» significa que el médico es el principal o que se lo compartieron. La regla vive en una
sola consulta que usan todas las rutas:

```sql
SELECT 1 FROM patients p WHERE p.id = $1 AND (p.doctor_id = $2
  OR EXISTS (SELECT 1 FROM patient_doctors pd WHERE pd.patient_id = p.id AND pd.doctor_id = $2))
```

Pedir el estudio de un paciente ajeno responde 403 aunque la sesión sea válida. El administrador no pasa
por esa consulta porque su rol no es `doctor`, así que no abre expedientes ni estudios. Sí ve, en la
lista para repartir pacientes, el nombre, la edad, el sexo y el último resultado de cada uno, y la foto
de los estudios sin validar, para quitar los que no debieron subirse (sección 14).

Todas las consultas a PostgreSQL son parametrizadas (`$1`, `$2`), lo que evita la inyección de SQL. Los
cuerpos de las peticiones se validan con zod antes de llegar a la lógica. Los mensajes comprueban que el
estudio o la receta a los que se anclan sean del mismo paciente.

## 10. Protección de los datos

Los datos viajan cifrados y las imágenes nunca tienen una dirección pública. Estos son los controles
por tipo de dato.

| Dato | En tránsito | En reposo | Acceso |
|---|---|---|---|
| Peticiones de web y app | HTTPS del ingreso de Container Apps; HTTP responde 301 | No aplica | Token de acceso |
| Contraseñas | HTTPS | scrypt con sal | Nunca salen del servidor |
| Secretos del autenticador | HTTPS sólo al configurarlo | AES-256-GCM | Sólo el backend los descifra |
| Expedientes y recetas | HTTPS; TLS a PostgreSQL | Cifrado del proveedor en PostgreSQL | Autorización por recurso |
| Prediagnóstico de la IA | HTTPS | Cifrado del proveedor | Sólo médicos con acceso; al paciente nunca se le envía |
| Fotos de ECG y visuales | HTTPS | Cifrado del proveedor en Blob Storage; borrado a los 90 días | Enlace firmado de 10 min ligado al estudio |
| Archivos del expediente | HTTPS | Blob Storage, contenedor `expedientes` | Autorización por recurso; tipo validado por sus primeros bytes |

**Imágenes.** Una etiqueta `<img>` no puede mandar el encabezado `Authorization`, así que el backend
pone en la dirección un token corto firmado (`?t=...`) que sólo vale para ese estudio y vence a los 10
minutos. Copiar el enlace a otra persona le da, como mucho, esos minutos de acceso a esa imagen.

**Archivos subidos.** El backend no confía en el tipo que declara el navegador: lee los primeros bytes
y sólo acepta PDF, JPEG, PNG y WebP. Un ejecutable renombrado a `.pdf` no pasa. La revisión por bytes
cubre los archivos del expediente, la foto del perfil del médico y las imágenes de los anuncios. La
foto del ECG todavía se acepta por el tipo que declara el cliente y se sirve sin
`X-Content-Type-Options: nosniff` (sección 14).

**Prediagnóstico y paciente.** Desde el 24 de septiembre, `POST /studies`, `GET /studies/:id` y
`GET /me/studies` devuelven al paciente una vista reducida (`patientStudyView`): estado, foto, motivo
si la foto no se leyó, diagnóstico cuando el médico valida y, si el estudio es de riesgo alto, una
alerta con precauciones sin diagnóstico. El filtro está en el servidor, no sólo en la app.

**Servicio de IA.** No tiene entrada desde internet: su Container App sólo es alcanzable desde la red
interna del entorno. Además exige el encabezado `X-Service-Key`. Es un servicio sin estado: no guarda
las imágenes que analiza.

**Avisos.** Ninguna notificación lleva el diagnóstico en el texto, porque se ve en la pantalla
bloqueada del teléfono.

**Base de datos.** La conexión del backend a PostgreSQL va cifrada con TLS (`sslmode=require`), pero el
cliente no verifica el certificado del servidor (`rejectUnauthorized: false`). El canal va cifrado,
aunque nada comprueba que del otro lado esté la base de Azure. El servidor tiene acceso público con dos
reglas de firewall: «cualquier servicio de Azure» y la IP de la PC de desarrollo (sección 14).

## 11. Configuración, secretos, encabezados y bitácora

### El backend no arranca inseguro

Los valores por defecto de `config.ts` existen para que el backend funcione en desarrollo sin
configurar nada, y varios son inseguros en producción. `configCheck.ts` los revisa al arrancar: fuera
de producción sólo avisa; con `NODE_ENV=production` se niega a iniciar.

| Se revisa | Problema que evita |
|---|---|
| `JWT_SECRET` de desarrollo o de menos de 32 caracteres | Cualquiera podría falsificar sesiones |
| `CORS_ORIGINS` vacío | Cualquier sitio podría llamar a la API desde el navegador de un usuario |
| `IA_SERVICE_KEY` vacía | La IA quedaría sin autenticar |
| `DATABASE_URL` vacía | Se usaría el almacén en memoria y se perderían los datos |
| Contraseñas de demostración en médico, paciente, firma o administrador | Credenciales publicadas en la documentación |

Esta revisión encontró su propio hueco el 18 de septiembre: la contraseña de demostración del
administrador estaba en la lista, pero nadie la comparaba. Se corrigió y quedó cubierta por una prueba.

### Secretos fuera del repositorio

Ninguna clave está en git. En Azure viven como secretos de cada Container App (`db-url`, `mfa-key`,
`jwt`, `ia-key`, `admin-password` y las contraseñas de demostración); la copia de trabajo está en
`%USERPROFILE%\.cardiodetect\`, junto con la clave de firma del APK. Blob Storage no usa claves: el
backend se autentica con la identidad administrada de su Container App. `MFA_ENCRYPTION_KEY` no debe
cambiar nunca: con otra clave los secretos guardados no se pueden descifrar.

### Encabezados

Desde el 21 de septiembre el backend ya no envía `X-Powered-By: Express`, que revelaba la tecnología
del servidor (`app.disable("x-powered-by")`, con su prueba en `tests/encabezados.test.ts`).

Ahí termina el trabajo sobre encabezados. El 24 de septiembre se comprobó contra Azure que ni la web ni
la API envían `Strict-Transport-Security`, `Content-Security-Policy`, `X-Frame-Options`,
`X-Content-Type-Options` ni `Referrer-Policy`, y que nginx anuncia su versión (`server: nginx/1.27.5`).
Sin CSP, un script inyectado podría leer el token de `localStorage`; sin `X-Frame-Options`, otra página
puede cargar el panel dentro de un iframe y engañar al médico para que haga clic (sección 14).

### Bitácora de auditoría

Cada acción relevante queda en `audit_log` con el correo del autor, la acción, el recurso y la hora. Se
registran unas cuarenta acciones distintas; las principales son `login`, `login_failed`,
`mfa_enrolled`, `mfa_failed`, `activation_failed`, `account_activated`, `patient_created`,
`study_created`, `validate:authorize`, `study_deleted:<motivo>`, `prescription_signed`, `sign_failed`,
`alerta_urgente` y `alerta_urgente_vista`. Ninguna ruta permite modificar o borrar registros; el
administrador puede consultarlos con `GET /api/admin/audit`.

La bitácora tiene dos límites. Registra cambios y no consultas: abrir un expediente o un estudio no
deja rastro, y la NOM-024 pide registrar los accesos. Además, el backend entra a PostgreSQL con el
usuario administrador del servidor, así que la credencial de la aplicación puede modificar o borrar
filas de `audit_log`; ninguna regla de la base lo impide (sección 14).

## 12. Cómo se probó

Cada control de este documento tiene al menos una prueba automática que falla si el control
desaparece. Las pruebas corren en cada cambio y la prueba de humo, después de cada despliegue.

| Control | Prueba (en `web/backend/tests/` salvo otra carpeta) | Qué comprueba |
|---|---|---|
| TOTP | `auth.test.ts` | Vectores oficiales del RFC 6238; código reutilizado rechazado; bloqueo a los 5 fallos |
| Segundo factor obligatorio | `auth.test.ts`, Playwright `web/frontend/e2e/hitl.spec.ts` | La contraseña sola no abre el panel |
| Activación | `altaPaciente.test.ts` | Código falso o vencido → 401; código de un solo uso |
| Autorización | `rbacMedicos.test.ts`, `patient.test.ts` | Un médico no ve pacientes ajenos; un paciente no ve lo de otro |
| Paciente sin prediagnóstico | `alertas.test.ts` | Ni al subir, ni en la lista, ni en el detalle; la alerta no lleva diagnóstico |
| Enlaces de imagen | `studyImage.test.ts` | Sin token o con token de otro estudio → 401 |
| Configuración | `configCheck.test.ts` | Producción con valores de demostración no arranca |
| Encabezados | `encabezados.test.ts` | Sin `X-Powered-By` |

La prueba de humo `infra/azure/humo.ps1` revisa el sistema publicado sin crear datos ni completar el
segundo factor: que la web y el backend respondan, que la IA esté conectada, que el login con contraseña
sola no dé sesión, que las rutas protegidas respondan 401 sin token, que todo vaya por HTTPS y que no se
anuncie la tecnología del servidor.

No se ha hecho una prueba de penetración. El 24 de septiembre se corrió `npm audit` a mano en los tres
proyectos de Node (sección 13), pero el CI no lo corre. Además, el CI está en rojo desde el 24 de
septiembre por una prueba de Playwright desactualizada (documento 03, sección 10): mientras siga así,
una regresión de seguridad en la web no lo pondría más rojo de lo que ya está. La prueba se corrigió
el 27 (commit `f7e3742`, pendiente de subir).

## 13. Análisis del 24 y del 27 de septiembre

El 24 de septiembre se revisó la seguridad de los cuatro componentes y del despliegue en Azure. No
apareció ninguna vulnerabilidad crítica: ningún usuario puede leer datos de otro paciente, no hay
inyección de SQL y no hay secretos en el repositorio. El 27 se consultó en Azure lo que había quedado
pendiente. Las brechas nuevas se sumaron a la sección 14.

### Método

Se leyó el código de las rutas, el middleware, la autenticación y el almacén del backend; `serve.py` de
la IA; el cliente de la web y de la app; la plantilla de nginx; los tres Dockerfile; los scripts de
`infra/azure/` y el flujo del CI. Se buscaron secretos en el árbol de trabajo y en todo el historial de
git. Se corrió `npm audit --omit=dev` en el backend, la web y la app. Se hicieron peticiones de sólo
lectura al sistema publicado, sin iniciar sesión ni crear datos. El 27 se consultó la configuración de
los recursos con `az` en modo de sólo lectura. Se usó el OWASP Top 10 como lista de revisión y NIST SP
800-63B como vara para los límites de intentos.

### Comprobaciones contra el despliegue

| Comprobación | Resultado |
|---|---|
| Encabezados de la web (`ca-cardio-front`) | Sólo `server: nginx/1.27.5`; ningún encabezado de seguridad |
| Encabezados de la API (`ca-cardio-back`) | Ningún encabezado de seguridad; ya no envía `X-Powered-By` |
| La IA desde internet | 404: no es alcanzable |
| HTTP sin cifrar al backend | 301 hacia HTTPS |
| Preflight CORS desde un origen ajeno | 204 sin `Access-Control-Allow-Origin`: el navegador bloquea la llamada |
| `/health` sin sesión | Responde `{"status":"ok","ia_connected":true}` |
| `/samples/` | 404 |
| Firewall de PostgreSQL (27 sep) | Acceso público habilitado; reglas «cualquier servicio de Azure» (`0.0.0.0`) y la IP de la PC de desarrollo |
| Cuenta de almacenamiento (27 sep) | Sólo HTTPS, TLS 1.2 mínimo, acceso público a blobs desactivado, acceso por clave compartida activado |
| Respaldos de PostgreSQL (27 sep) | 7 días, sin copia en otra región, sin alta disponibilidad |

### Dependencias

| Componente | Avisos de `npm audit` | Qué significan aquí |
|---|---|---|
| Backend | 3 moderados | `qs` y `body-parser` dentro de Express 4: denegación de servicio. Se corrige actualizando Express |
| Web | 2 moderados | `react-router`: redirección abierta. No aplica, porque los enlaces a los que navega la campana los genera el servidor |
| App móvil | 18 (7 altos, 11 moderados) | Herramientas de compilación de Expo (`@xmldom/xmldom`, `js-yaml`, `postcss`, `brace-expansion` y otras). Corren al compilar y no viajan dentro del APK |
| IA | No se revisó con herramienta | Versiones fijadas en `constraints.txt` (FastAPI 0.138.0, Starlette 1.3.1, python-multipart 0.0.32); no se corrió `pip-audit` |

En el historial de git sólo aparecen valores de prueba del CI y de las pruebas automáticas, como
`ci-Doctor-2026!` o `clave-de-servicio`. Las contraseñas de demostración están en la documentación a
propósito, y `configCheck.ts` impide usarlas en producción.

### Lo que se confirmó que está bien

Todas las rutas de paciente pasan por `canAccessPatient` o por `patientByUser`, y los mensajes
comprueban que el estudio o la receta anclados sean del mismo expediente. Las consultas son
parametrizadas y el único `UPDATE` armado en código toma sus columnas de una lista fija. El HTML de la
web nunca se arma con `dangerouslySetInnerHTML`, así que React escapa todo el texto. Los tokens de
archivos, de dispositivo y de sesión tienen tipos distintos y ninguno sirve en lugar de otro.

### Lo que el diseño promete y el sistema no tiene

Varios documentos del proyecto describen controles que no se construyeron. Es el hallazgo que más pesa
ante un sinodal, porque se puede comprobar en minutos.

| Promesa | Dónde se promete | Estado real |
|---|---|---|
| Firewall de aplicaciones web (WAF) | `docs/CardioDetect_Proyecto.md` | No existe |
| Secretos y claves en Key Vault | `docs/SEGURIDAD.md`, sección 4; `CardioDetect_Proyecto.md` (LFPDPPP) | Secretos de cada Container App |
| Datos personales y recetas cifrados dentro de la aplicación | `docs/SEGURIDAD.md`, sección 4 | Sólo los secretos TOTP; lo demás tiene el cifrado en reposo del proveedor |
| HSTS y encabezados de seguridad | `docs/SEGURIDAD.md`, sección 4 | Ninguno |
| Bitácora de sólo inserción con accesos a expedientes | `docs/SEGURIDAD.md`, sección 4 | Tabla normal; no registra consultas |
| Límite de intentos en login, TOTP y firma | `docs/SEGURIDAD.md`, sección 4; riesgo R-06 | Sólo en códigos TOTP y de activación |
| Auditoría de dependencias en el CI | `docs/SEGURIDAD.md`, sección 4 | No existe |
| TOTP de firma y cédula verificada | `docs/SEGURIDAD.md`, secciones 2 y 3 | Contraseña de firma; sin verificación (anotado en su sección 0.1) |
| Azure Entra External ID con OIDC y PKCE | `docs/SEGURIDAD.md`, sección 1; `CONTEXTO.md` | JWT propios con TOTP en el backend |

La corrección más barata es de texto: que cada documento distinga lo implementado de lo diseñado.
`docs/SEGURIDAD.md` ya lo hace en sus secciones 0.1 y 0.2; `CONTEXTO.md` y
`docs/CardioDetect_Proyecto.md` todavía no.

## 14. Brechas conocidas

Estas son las brechas abiertas al 27 de septiembre, ordenadas de mayor a menor riesgo dentro de cada
grupo. La columna «Desde» dice cuándo se anotó cada una. Las rutas de archivo son relativas a
`web/backend/src/` salvo que digan otra carpeta.

| # | Brecha | Dónde | Riesgo | Corrección propuesta | Desde |
|---|---|---|---|---|---|
| 1 | Firma de recetas con contraseña simple; la NOM-024 pide firma electrónica avanzada | `routes/prescriptions.ts` | Alto para uso clínico real | e.firma del SAT, o TOTP de firma como paso intermedio | 21 sep |
| 2 | Las sesiones no se pueden cortar: `logout` no revoca, cada renovación entrega otra de 7 días, cambiar la contraseña o el autenticador no cierra sesiones y un paciente no se puede desactivar | `routes/auth.ts`, `routes/admin.ts` | Alto | Campo `token_version` en `users` que viaja en el JWT y sube con logout, cambio de contraseña, reinicio del segundo factor y desactivación; `/auth/refresh` lo compara | 21 sep, ampliada el 24 |
| 3 | Sin límite de intentos en la contraseña de acceso ni en la contraseña de firma | `routes/auth.ts`, `routes/prescriptions.ts` | Alto | `express-rate-limit` por correo y por dirección; bloqueo de la firma igual que el del TOTP | 21 sep, ampliada el 24 |
| 4 | Ningún encabezado de seguridad en la web ni en la API; nginx anuncia su versión | `web/frontend/nginx.conf.template`, `app.ts` | Alto, porque el token de acceso vive en `localStorage` | `add_header` para HSTS, CSP, `frame-ancestors`, `nosniff` y `Referrer-Policy`; `server_tokens off`; `helmet` en Express | 21 sep como baja; subió el 24 |
| 5 | Documentos que prometen controles que no existen (sección 13) | `docs/CardioDetect_Proyecto.md`, `CONTEXTO.md`, `docs/SEGURIDAD.md` sección 4 | Alto para la defensa | Separar lo implementado de lo diseñado | 24 sep |
| 6 | Token de acceso de la web en `localStorage`, legible por un script inyectado | `web/frontend/src/api.ts` | Medio | Cookie HttpOnly, Secure y SameSite; el proxy `/api` de nginx ya pone web y API en el mismo origen | 21 sep |
| 7 | El paciente veía el prediagnóstico de la IA antes de que el médico lo validara | `services/studies.ts` | **Corregida el 24 de septiembre** | El servidor ya no se lo manda; si el estudio es de riesgo alto, el paciente ve precauciones sin diagnóstico y los médicos una alerta en tiempo real | 24 sep |
| 8 | El backend entra a PostgreSQL con el usuario administrador; `audit_log` se puede modificar | `infra/azure/redeploy-v2.ps1`, `store/schema.sql` | Medio | Usuario de aplicación con permisos mínimos; `REVOKE UPDATE, DELETE` sobre `audit_log` | 24 sep |
| 9 | TLS a PostgreSQL sin verificar el certificado | `store/postgres.ts` | Medio | `rejectUnauthorized: true`; los certificados de Azure encadenan a raíces que Node ya trae | 24 sep |
| 10 | No se registran las consultas al expediente | `routes/patients.ts`, `routes/studies.ts` | Medio, por la NOM-024 | Registrar en bitácora `GET /patients/:id` y `GET /studies/:id` | 24 sep |
| 11 | En el primer acceso de un médico, quien entre primero con la contraseña que fijó el administrador registra su propio autenticador | `routes/auth.ts` | Medio | Alta de médicos con código de activación, como los pacientes, o cambio obligatorio de contraseña | 24 sep |
| 12 | Dependencias con avisos moderados; sin `npm audit` ni Dependabot en el CI | `package-lock.json` del backend y de la web | Medio | Actualizar Express y react-router; `npm audit --omit=dev` en el CI | 21 sep, ampliada el 24 |
| 26 | El firewall de PostgreSQL acepta conexiones de cualquier servicio de Azure, de cualquier cliente, y el servidor tiene acceso público | Servidor `psql-cardiodetect` | Medio: sólo falta la contraseña de `cardioadmin`, que además es la credencial con más privilegios (brecha 8) | Integrar el entorno a una red virtual con acceso privado a la base, o limitar el firewall a las IP de salida del entorno; quitar la regla de la IP de desarrollo cuando no se use | 27 sep |
| 13 | El bloqueo de códigos vuelve a cero y nunca desactiva el autenticador | `services/attempts.ts` | Bajo | Contar fallos acumulados y desactivar a los 100, como pide NIST | 24 sep |
| 14 | scrypt con N = 2¹⁴; OWASP pide 2¹⁷ | `auth/password.ts` | Bajo | Subir N con `maxmem` y volver a derivar el hash al siguiente inicio de sesión | 24 sep |
| 15 | Claves en secretos de Container Apps, no en Key Vault | `infra/azure/` | Bajo | Key Vault con identidad administrada | 21 sep |
| 16 | Contador de bloqueo y conexiones de avisos en tiempo real en memoria; sólo valen con una réplica | `services/attempts.ts`, `services/events.ts` | Bajo mientras haya una réplica | Guardarlos en PostgreSQL | 21 sep |
| 17 | El administrador ve el último resultado de cada paciente y las fotos de los estudios pendientes | `routes/admin.ts` | Bajo | Quitar `last_result` de su vista | 21 sep |
| 18 | La foto del ECG se acepta por el tipo declarado y se sirve sin `nosniff` | `routes/studies.ts` | Bajo | `sniffType`, como los adjuntos | 24 sep |
| 19 | Los tres contenedores corren como root | Dockerfile de `ai`, `web/backend` y `web/frontend` | Bajo | `USER node`; imagen de nginx sin privilegios | 24 sep |
| 20 | El tiempo de respuesta del login revela si un correo existe | `routes/auth.ts` | Bajo | Derivar scrypt contra un hash ficticio cuando el correo no existe | 24 sep |
| 21 | Los dispositivos de confianza no caducan y el paciente no puede revocarlos | `services/mfa.ts` | Bajo | Caducidad y una pantalla de dispositivos en la app | 24 sep |
| 22 | La IA compara `X-Service-Key` con `!=` y no limita los píxeles de la imagen | `ai/serve.py` | Muy bajo: la IA no es alcanzable desde internet | `hmac.compare_digest`; tope de píxeles antes de decodificar | 21 sep, ampliada el 24 |
| 23 | Sin verificación de cédula profesional | Panel del administrador | Bajo en el prototipo | Verificación manual por el administrador | 21 sep |
| 24 | Fotos reales con nombres de pacientes en el disco de desarrollo | `ai/data/fotos_reales/`, fuera de git | Bajo | Borrarlas al terminar la validación o guardarlas cifradas | 24 sep |
| 25 | Textos sin largo máximo (nota de validación, instrucciones de receta) y `study_id` de la receta sin comprobar que sea del mismo paciente | `routes/studies.ts`, `routes/prescriptions.ts` | Bajo | Límites en los esquemas zod y comprobación del estudio | 24 sep |
| 27 | La cuenta de almacenamiento conserva activado el acceso por clave compartida, aunque el sistema sólo usa la identidad administrada | Cuenta `stcardiodetect2026` | Bajo: la clave sólo la obtiene quien administra la suscripción | `allowSharedKeyAccess = false` | 27 sep |
| 28 | Una validación se puede reescribir por la API: un segundo `POST /studies/:id/validate` reemplaza la decisión anterior y la tabla conserva sólo la última | `routes/studies.ts`, `store/postgres.ts` (`ON CONFLICT DO UPDATE`) | Bajo: la web no ofrece validar dos veces y la bitácora guarda las dos acciones | Responder 409 si el estudio ya está validado, o guardar el historial de validaciones | 27 sep |

Antes de cualquier piloto con pacientes reales conviene cerrar la 2, la 3, la 4 y la 26, y la 1 si las
recetas van a tener validez legal.

## 15. Plan de corrección

Si se decide corregir, este es el orden sugerido: primero lo que cuesta poco y cierra más riesgo. Los
tiempos son estimaciones para una persona, con sus pruebas.

| Orden | Qué | Brechas que cierra | Esfuerzo estimado |
|---|---|---|---|
| 1 | Corregir `CONTEXTO.md`, `docs/CardioDetect_Proyecto.md` y la sección 4 de `docs/SEGURIDAD.md` para que distingan lo implementado de lo diseñado | 5 | 1 hora |
| 2 | Encabezados en nginx y `helmet` en Express | 4 | Menos de 1 hora |
| 3 | Límite de intentos en login, activación y firma | 3, 13 | 1 a 2 horas |
| 4 | Subir la corrección de Playwright (`f7e3742`), actualizar Express y react-router y agregar `npm audit` al CI | 12 | 1 hora |
| 5 | Registrar en bitácora las consultas al expediente; 409 al validar dos veces | 10, 28 | 1 hora |
| 6 | `token_version` para revocar sesiones e interruptor de cuentas de paciente | 2 | Medio día |
| 7 | Usuario de base con permisos mínimos, `audit_log` de sólo inserción, TLS verificado y firewall cerrado | 8, 9, 26 | Medio día a un día, con la migración en Azure |
| 8 | Sesión de la web en cookie HttpOnly | 6 | Un día, porque cambia el cliente web |
| 9 | Ocultar el prediagnóstico al paciente hasta la validación | 7 | Hecho el 24 de septiembre |

Las brechas 1 y 23 dependen de decisiones fuera del código: la e.firma exige trámites y la verificación
de cédula, una consulta manual al Registro Nacional de Profesionistas.
