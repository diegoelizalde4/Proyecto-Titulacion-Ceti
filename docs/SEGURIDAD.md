# Modelo de Seguridad — CardioDetect

> **Definido con el equipo (2026-09-01).** Fija el *grado de seguridad* del proyecto y las
> decisiones de autenticación, firma de recetas y cumplimiento. Es **fuente de verdad**: los
> cambios sobre los contratos congelados (`docs/api/openapi.yaml`, `docs/db/ERD.md`) se gestionan
> por control de cambios (ver §6).
>
> Diagrama: [`proyecto-doc/assets/diag-seguridad.svg`](proyecto-doc/assets/diag-seguridad.svg).

## 0. Resumen de decisiones

| # | Tema | Decisión |
|---|---|---|
| 1 | Identidad / MFA (login) | **Híbrido:** login delegado a **Azure Entra External ID** con **MFA obligatoria (TOTP)** para médico y paciente. |
| 2 | Firma de receta (NOM-024) | **TOTP de firma dedicado**: el médico **re-ingresa un código** (step-up) de un autenticador exclusivo para firmar. |
| 3 | Cédula profesional | **Verificación manual por administrador** al alta; solo cédulas verificadas pueden firmar. |
| 4 | Grado global | **Reforzado (orientado a NOM-024).** |

Hosting: **Microsoft Azure** (App Service, Container Apps, PostgreSQL Flexible Server, Blob Storage, Key Vault).

## 0.1 Estado implementado (2026-09-13)

El 13 de septiembre implementamos el segundo factor del inicio de sesión dentro del backend propio,
sin Azure Entra External ID. El tenant de Entra no se había creado, y pasar a OIDC obligaba a rehacer
el acceso en la web y en la app. El backend sigue emitiendo sus JWT, pero ya no los entrega con la
contraseña sola. El detalle está en
[`cambios/2026-09-13-verificacion-y-alta-de-pacientes.md`](cambios/2026-09-13-verificacion-y-alta-de-pacientes.md).

| Control del modelo | Estado |
|---|---|
| MFA TOTP al iniciar sesión, médico | Implementado. Se pide en cada acceso a la web. |
| MFA TOTP al iniciar sesión, paciente | Implementado con un ajuste pedido por Diego: sólo en un teléfono nuevo. El teléfono verificado queda de confianza (`trusted_devices`). |
| Secreto TOTP cifrado | AES-256-GCM en la aplicación. La clave está en el secreto `mfa-key` de la Container App, todavía no en Key Vault. |
| Ventana ±1 y anti-replay | Implementados (`users.totp_last_step`). |
| Bloqueo por intentos | 5 códigos incorrectos bloquean 15 minutos (HTTP 429). El contador vive en memoria y sólo es válido con una réplica del backend. |
| Bitácora | Se registran `login`, `login_failed`, `mfa_setup_started`, `mfa_enrolled`, `mfa_failed`, `activation_failed`, `account_activated`, `activation_code_issued` y `patient_created`. |
| Alta de cuentas de paciente | El médico crea la cuenta; el paciente la activa con un código de un solo uso que vence en 7 días. |
| TOTP de firma de recetas | Pendiente. La firma sigue con la contraseña de firma. |
| Verificación de cédula y rol `admin` | Pendientes. |
| Rate limiting del paso de contraseña | Pendiente. |

**Restablecer un autenticador.** Todavía no hay pantalla para hacerlo. Si alguien pierde el
teléfono, un administrador de la base borra el secreto y los teléfonos de confianza; en su siguiente
acceso el usuario configura el autenticador de nuevo:

```sql
UPDATE users SET totp_secret = NULL, totp_last_step = NULL WHERE email = 'correo@ejemplo.mx';
DELETE FROM trusted_devices WHERE user_id = (SELECT id FROM users WHERE email = 'correo@ejemplo.mx');
```

La clave `MFA_ENCRYPTION_KEY` no debe cambiar una vez desplegada: con otra clave los secretos
guardados no se pueden descifrar y todos los usuarios tendrían que restablecer su autenticador.

## 0.2 Estado de los controles transversales (sección 4) al 24 de septiembre

La sección 4 describe el diseño completo, no lo construido. El 24 de septiembre se revisó el código
y el despliegue en Azure para ver qué parte existe. El análisis completo, con 25 brechas ordenadas por
riesgo y un plan de corrección, está en el documento «CardioDetect — Seguridad de la aplicación» de
Claude Docs, secciones 13 a 15. Diego decidió documentar las brechas sin corregirlas todavía.

| Control de la sección 4 | Estado real |
|---|---|
| Cifrado en tránsito y redirección a HTTPS | Implementado: HTTP responde 301. No hay HSTS. La conexión a PostgreSQL va cifrada, pero no verifica el certificado del servidor. |
| Cifrado de datos sensibles en la aplicación | Sólo los secretos TOTP (AES-256-GCM). Expedientes y recetas tienen el cifrado en reposo del proveedor. |
| Secretos en Key Vault | No. Viven como secretos de cada Container App; Blob Storage usa identidad administrada. No hay secretos en el repositorio ni en su historial. |
| RBAC y autorización por recurso | Implementado con `canAccessPatient`. El backend entra a la base con el usuario administrador del servidor. |
| Bitácora inmutable con accesos a expedientes | Registra cambios, no consultas, y la tabla admite `UPDATE` y `DELETE`. |
| Límite de intentos en login, TOTP y firma | Sólo en códigos TOTP y de activación (5 fallos, 15 minutos). La contraseña de acceso y la de firma no tienen límite. |
| Encabezados de seguridad | Ninguno. Sólo se quitó `X-Powered-By`. |
| Dependencias auditadas en el CI | El CI no audita. `npm audit` manual: 3 avisos moderados en el backend y 2 en la web. |
| IA no expuesta y con `X-Service-Key` | Implementado: la IA responde 404 desde internet. |
| Imágenes con acceso de corta duración | Implementado como enlace firmado de 10 minutos que pasa por el backend. |

---

## 1. Autenticación e identidad (login) — modelo híbrido

**Proveedor de identidad: Azure Entra External ID** (CIAM) para ambos roles.

- **Factores:** (1) contraseña + (2) **MFA obligatoria por app autenticadora TOTP**
  (Google Authenticator / Microsoft Authenticator). RFC 6238.
- **Protocolo:** OpenID Connect / OAuth 2.0 con **Authorization Code + PKCE** desde web (React) y
  móvil (Kotlin). El cliente **nunca** maneja la contraseña contra el backend.
- **El backend NO emite tokens de login:** valida el **JWT de acceso** emitido por Entra
  (verificación de firma vía **JWKS**, `iss`, `aud`, expiración) y extrae el rol.
- **Roles:** `patient`, `doctor`, `admin` (nuevo rol para verificación de cédula). Mapeados desde
  claims de Entra o desde el perfil del backend.
- **Sesión:** access token de vida corta; refresh gestionado por Entra; logout invalida la sesión.

> **Nota de UX:** MFA es obligatoria también para el paciente. Se documenta el trade-off de
> fricción y se incluye guía de enrolamiento del autenticador en el primer acceso.

## 2. Firma de recetas — autenticación reforzada (NOM-024)

Segundo factor **dedicado y separado** del MFA de login (máxima separación de factores).

- **Enrolamiento:** al habilitar la firma, el backend genera un **secreto TOTP de firma** (QR) que
  el médico registra como una **entrada independiente** en su app autenticadora. El secreto se
  guarda **cifrado** (Key Vault / cifrado de aplicación), nunca en claro.
- **Al firmar** (`POST /prescriptions/{id}/sign`): el médico **re-ingresa el código TOTP de firma**.
  El backend valida:
  1. Código TOTP de firma correcto (ventana ±1, anti-replay).
  2. **Gate de cédula verificada** (§3): sin cédula verificada, no se puede firmar.
  3. **Bloqueo temporal** tras N intentos fallidos → responde `423 Locked`
     (mapea al diseño `14-firma-error.svg`).
- **No repudio:** la firma se liga a `doctor_id` + **cédula profesional** + **hash del contenido de
  la receta** + `timestamp`, y se escribe en `audit_log` (append-only). El estado de la receta pasa
  a `signed`.

## 3. Verificación de la cédula profesional

**Verificación manual por administrador.**

- El médico captura su cédula al darse de alta → estado `pendiente`.
- Un usuario con rol **`admin`** la revisa (consulta manual al **Registro Nacional de
  Profesionistas / SEP**) y la marca **`verificada`**, registrando quién y cuándo.
- **Regla dura:** solo médicos con `professional_license_verified = true` pueden **firmar** recetas
  (pueden usar el resto de la plataforma antes de verificarse, según se decida en producto).
- Toda verificación queda en `audit_log`.

## 4. Grado global: **Reforzado (NOM-024)** — controles transversales

- **Cifrado en tránsito:** TLS 1.2+ en todos los extremos, HSTS. HTTP redirige a HTTPS.
- **Cifrado de datos sensibles:** PII de pacientes y **contenido de recetas** cifrados a nivel de
  aplicación (**≥128 bits; recomendado AES-256-GCM**), con claves en **Azure Key Vault**.
  PostgreSQL y Blob con cifrado en reposo del proveedor.
- **Gestión de secretos:** Key Vault para claves de cifrado, **secretos TOTP de firma**,
  `X-Service-Key` de la IA y *connection strings*. Acceso vía **Managed Identity** de Azure.
  **Cero secretos en el repositorio** (solo `.env.example`).
- **RBAC estricto:** `patient` / `doctor` / `admin`; aislamiento por `doctor_id`; autorización a
  nivel de recurso (policies). Un paciente solo ve lo suyo; un médico solo sus pacientes.
- **Bitácora inmutable (`audit_log`, append-only):** login, cambios de MFA, verificación de cédula,
  validaciones HITL, emisión/firma de recetas y accesos a expedientes.
- **Anti-abuso:** rate limiting y protección de fuerza bruta en login, verificación TOTP y firma.
- **OWASP Top 10:** validación de entrada, prevención de inyección, control de acceso, headers de
  seguridad, dependencias sin CVEs (auditoría en CI).
- **Superficie de la IA:** microservicio **no expuesto públicamente** (red interna) + `X-Service-Key`;
  **stateless** (no persiste datos).
- **Imágenes de ECG:** acceso vía backend o **SAS de corta duración**; sin URLs públicas permanentes.

---

## 5. Impacto en la arquitectura

- **Nuevo componente lógico:** *tenant* de **Azure Entra External ID** como IdP.
- **Nuevo rol:** `admin` (verificación de cédula y operaciones de gobierno).
- **Backend:** deja de emitir tokens de login (los valida); añade módulos de **enrolamiento/validación
  TOTP de firma**, **gate de cédula** y **verificación admin**.
- **Clientes (web/móvil):** integran el SDK/*flow* OIDC de Entra (MSAL o equivalente) para login.

## 6. Cambios a gestionar en los contratos (control de cambios)

> Pendiente de PR sobre cada contrato — **no aplicados todavía**, salvo lo anotado en §0.1: el
> 2026-09-13 se documentaron en `openapi.yaml` (versión 0.2.0) el segundo paso del login
> (`/auth/mfa/verify`), la activación de cuentas y el alta de pacientes.

**`docs/api/openapi.yaml`**
- Sustituir `/auth/login`, `/auth/refresh` propios por el **flujo OIDC de Entra**
  (o dejar `/auth/*` como *thin proxy* que valida el token de Entra). Documentar `bearerAuth` como
  JWT **emitido por Entra**.
- `POST /prescriptions/{id}/sign`: cambiar el cuerpo de `signature_password` a
  **`signature_totp`** (código de 6 dígitos). Mantener `401` (código inválido) y `423` (bloqueo).
- Añadir endpoints de administración: enrolamiento del TOTP de firma
  (`POST /me/signing-authenticator`) y verificación de cédula
  (`POST /admin/doctors/{id}/verify-license`).
- Añadir rol `admin` y `423 Locked` a los esquemas/errores.

**`docs/db/ERD.md` y `schema.sql`**
- `users.signature_password_hash` → **`signature_totp_secret`** (cifrado). `role` admite `admin`.
- `doctors`: añadir `professional_license_verified` (bool), `license_verified_by` (FK admin),
  `license_verified_at` (timestamptz).
- Ampliar `audit_log.action` para cubrir: `mfa_enrolled`, `license_verified`, `prescription_signed`.

**Documento técnico** (`docs/proyecto-doc/`): incorporar §Seguridad + `diag-seguridad` en el `.docx`.

## 7. Pruebas mínimas de seguridad
- Login exige MFA (no se emite sesión sin segundo factor).
- Backend rechaza JWT inválido/expirado/`aud` incorrecto.
- Firma: código TOTP correcto → `signed`; incorrecto → `401`; N fallos → `423`.
- Médico sin cédula verificada → no puede firmar (`403`).
- RBAC: paciente no accede a datos de otros; médico no accede a pacientes ajenos.
- No hay secretos en el repositorio (escaneo en CI).

---

## Apéndice A — Cómo obtener las credenciales para el autenticador

> **Aclaración importante:** *Google Authenticator no tiene una API ni una "API key".* Es una app
> cliente que implementa el estándar abierto **TOTP (RFC 6238)**. No se contrata nada con Google y
> no tiene costo. Lo que sí hay que configurar es: (A) el **IdP de Azure** para el login, y (B) una
> **librería TOTP** en el backend para la firma. Cualquier app compatible (Google Authenticator,
> Microsoft Authenticator, Authy) funciona con ambos.

### A.1 Login — credenciales de Azure Entra External ID (parte "híbrida")
Aquí sí se obtienen credenciales (client ID / tenant ID / secret). En el **Microsoft Entra admin
center** (`entra.microsoft.com`); verifica los nombres exactos en el portal, cambian con el tiempo:

1. **Crear un *external tenant*** (Entra External ID for customers / CIAM) — distinto del tenant
   corporativo. Anota el **Directory (tenant) ID**.
2. **Registrar la aplicación** (App registrations → New registration): tipo SPA/móvil según cliente.
   Anota el **Application (client) ID**.
3. **Redirect URIs:** añade las de web (p. ej. `http://localhost:5173/auth/callback` y la de prod) y
   las de móvil. Habilita **PKCE** (público, sin secreto en el cliente).
4. **Client secret** (App → Certificates & secrets): solo si el backend actúa como *confidential
   client*. Guárdalo en **Key Vault**, nunca en el repo.
5. **User flow** de sign-up/sign-in (External Identities → User flows) y **asócialo a la app**.
6. **MFA / método de autenticación:** habilita **Authenticator app (TOTP)** como método y hazlo
   **obligatorio** (Authentication methods / Conditional Access).
7. **Exponer datos al backend:** el backend valida el JWT con el **JWKS** del tenant
   (`https://<tenant>.ciamlogin.com/<tenant-id>/discovery/v2.0/keys`) y comprueba `iss` y `aud`.
8. **Variables** (a `.env` / Key Vault): `ENTRA_TENANT_ID`, `ENTRA_CLIENT_ID`, `ENTRA_AUTHORITY`,
   `ENTRA_REDIRECT_URI`, (`ENTRA_CLIENT_SECRET` si aplica). Clientes usan **MSAL**
   (`@azure/msal-react`, `@azure/msal-browser`; MSAL Android en móvil).

### A.2 Firma de recetas — TOTP propio en el backend (sin credenciales externas)
No requiere Azure ni Google; se implementa con una librería. Ejemplo en **Node/Express** (backend
demo actual) con `otplib` + `qrcode`:

```bash
npm i otplib qrcode
```

```ts
import { authenticator } from 'otplib';
import QRCode from 'qrcode';

// 1) Enrolamiento (una vez, al habilitar la firma del médico)
const secret = authenticator.generateSecret();          // guardar CIFRADO (Key Vault)
const uri = authenticator.keyuri(medico.email, 'CardioDetect (Firma)', secret);
const qrDataUrl = await QRCode.toDataURL(uri);           // el médico lo escanea en su app

// 2) Al firmar una receta (POST /prescriptions/{id}/sign)
const ok = authenticator.verify({ token: req.body.signature_totp, secret }); // secret descifrado
// ok === true → registrar firma (doctor + cédula + hash receta + timestamp) en audit_log
```

Equivalente en **Python/FastAPI**: `pip install pyotp qrcode` →
`secret = pyotp.random_base32()`, `pyotp.totp.TOTP(secret).provisioning_uri(...)`,
`pyotp.TOTP(secret).verify(codigo)`.

**Reglas:** el `secret` se almacena **cifrado** (Key Vault); ventana de validación ±1 intervalo;
anti-replay del último código; bloqueo temporal tras N intentos (`423`).
