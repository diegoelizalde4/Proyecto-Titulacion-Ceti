# CardioDetect: base de datos

> **Nivel 2 de 3: ingeniería.** Este es el documento técnico del tema. El mismo tema está explicado para cualquier persona, con analogías, en `docs/niveles/basico/17-base-de-datos.md`, y analizado para maestría y doctorado en `docs/niveles/posgrado/17-base-de-datos.md`. **Estado al 6 de noviembre de 2026:** el esquema y la capa de datos no cambiaron; las limitaciones de la sección 19 siguen abiertas.

Documento técnico de la base de datos de CardioDetect al 5 de octubre de 2026: el servidor PostgreSQL
16 de Azure, el esquema que aplica el backend, el código que la consulta (`web/backend/src/store/`) y
las decisiones de integridad, concurrencia y seguridad que hay detrás. Cada fragmento de código está
copiado del repositorio. El documento 06 explica qué datos se guardan y su ciclo de vida; este explica
cómo están construidas la base y su capa de acceso. El 7 de octubre se amplió la sección 2 con las
herramientas, las clases y las funciones de la capa de datos.

| Pregunta | Respuesta corta |
|---|---|
| ¿Qué motor? | PostgreSQL 16 en Azure Database for PostgreSQL, servidor flexible `psql-cardiodetect`, B1ms |
| ¿Cuántas tablas? | 19, con 6 tipos enumerados y 14 índices explícitos |
| ¿Quién la usa? | Sólo el backend (Node.js), con la librería `pg` 8 y un pool de 10 conexiones |
| ¿Cómo se crea? | El backend aplica `schema.sql` al arrancar; el archivo es idempotente |
| ¿Cómo se migra? | Con sentencias `IF NOT EXISTS` y bloques `DO`, sin herramienta de migraciones |
| ¿Cómo se prueba? | 25 pruebas de contrato contra `MemoryStore` y contra PostgreSQL 16 en la integración continua |
| ¿Cuánto ocupa? | 4.42 GB usados de 32 GB (13 %), con respaldos de 4.77 GB |
| ¿Cuánto cuesta? | 0 USD: entra en los servicios gratuitos de Azure for Students; a precio de lista, 17.70 USD al mes |
| ¿Qué falta? | Verificar el certificado TLS, un usuario sin privilegios de dueño y una bitácora de verdad inmutable |

## Contenido

1. Dónde está y cómo se conecta
2. Tecnologías, clases y funciones
3. El patrón del almacén: una interfaz, dos implementaciones
4. Convenciones del esquema
5. Diagrama entidad-relación
6. Las 19 tablas, columna por columna
7. Índices
8. Cómo crece el esquema sin herramienta de migraciones
9. Del renglón al objeto: tipos y mapeo
10. Las consultas principales
11. Transacciones y concurrencia
12. Seguridad de los datos
13. Siembra inicial
14. La base en Azure
15. Relación con Blob Storage
16. Calidad de los datos según ISO/IEC 25012
17. Cómo se prueba
18. Operación: respaldo, restauración y consultas útiles
19. Limitaciones y mejoras
20. Referencias

---

## 1. Dónde está y cómo se conecta

| Archivo | Líneas | Papel |
|---|---|---|
| `web/backend/src/store/schema.sql` | 366 | El esquema completo, idempotente |
| `web/backend/src/store/store.ts` | 147 | La interfaz `Store`: todas las operaciones de datos |
| `web/backend/src/store/postgres.ts` | 898 | `PostgresStore`: la implementación con PostgreSQL |
| `web/backend/src/store/memory.ts` | 550 | `MemoryStore`: la misma interfaz en memoria, para pruebas y desarrollo |
| `web/backend/src/store/index.ts` | 23 | Elige la implementación al arrancar |
| `web/backend/tests/storeContract.test.ts` | | Las pruebas de contrato que corren contra las dos |
| `docs/db/schema.sql`, `docs/db/ERD.md` | | El esquema de referencia de junio |

El backend decide al arrancar. Si existe la variable `DATABASE_URL`, usa PostgreSQL; si no, memoria. En
producción, `configCheck.ts` impide arrancar sin ella, porque con memoria los datos se perderían al
reiniciar el contenedor.

```typescript
export let store: Store = new MemoryStore();

export async function initStore(): Promise<Store> {
  if (config.databaseUrl) {
    const pgStore = new PostgresStore(config.databaseUrl);
    await pgStore.init();
    store = pgStore;
    console.log("[store] Persistencia: PostgreSQL");
  } else {
    await store.init();
    console.warn("[store] Persistencia: EN MEMORIA (sin DATABASE_URL). " +
      "Los datos se pierden al reiniciar; no usar para pruebas con evaluadores.");
  }
  return store;
}
```

`store` se exporta con `let`. Gracias a los enlaces vivos de los módulos ECMAScript, las rutas que lo
importaron antes de `initStore()` ven la implementación real después.

La conexión es un pool de `pg`. Azure exige TLS; el pool lo activa cuando la cadena de conexión lleva
`sslmode=require`, que es el caso del secreto `db-url` de la Container App del backend:

```typescript
constructor(connectionString: string) {
  this.pool = new pg.Pool({
    connectionString,
    // Azure PostgreSQL exige TLS; en local (docker-compose) no.
    ssl: /\bsslmode=require\b/.test(connectionString) ? { rejectUnauthorized: false } : undefined,
    max: 10,
  });
}
```

`rejectUnauthorized: false` cifra el canal pero no verifica el certificado del servidor; la sección 19
lo trata. `max: 10` limita las conexiones simultáneas: el plan B1ms admite unas 50, y el backend corre
con una sola réplica.

## 2. Tecnologías, clases y funciones

| Tecnología | Versión | Qué se usa | Para qué |
|---|---|---|---|
| PostgreSQL | 16 | `pgcrypto.gen_random_uuid()` | Llaves primarias UUID generadas en la base |
| PostgreSQL | | `citext` | Correos sin distinguir mayúsculas |
| PostgreSQL | | Tipos `ENUM` | Roles, clases, estados, acciones |
| PostgreSQL | | `JSONB` | Señales, confianzas, anomalías, listas de la ficha, horarios |
| PostgreSQL | | Índice único parcial | Una sola cita confirmada por médico y hora |
| PostgreSQL | | `pg_advisory_xact_lock` | Numerar expedientes sin repetir |
| PostgreSQL | | `INSERT … ON CONFLICT` | Altas idempotentes y reemplazos (upsert) |
| PostgreSQL | | `RETURNING` | Devolver el renglón escrito sin otra consulta |
| PostgreSQL | | `= ANY($1::uuid[])` | Traer las partidas de varias recetas en una consulta |
| PostgreSQL | | Bloques `DO $$ … $$` | Migraciones condicionales en el mismo archivo |
| node-postgres (`pg`) | 8.23 | `Pool`, `pool.query`, `pool.connect`, `client.release` | Conexiones, consultas parametrizadas y transacciones |
| node-postgres | | `pg.types.setTypeParser` | Que las fechas no cambien de día por la zona horaria |
| Node.js `crypto` | 20 (contenedor) | `scryptSync`, `timingSafeEqual`, `randomBytes` | Contraseñas, códigos de activación y firma |
| Node.js `crypto` | | `createCipheriv("aes-256-gcm")` | Cifrar los secretos del segundo factor |
| Node.js `crypto` | | `createHash("sha256")` | Huella de los tokens de teléfonos de confianza |
| Azure | | Database for PostgreSQL, servidor flexible | El servidor administrado |

Alrededor del código se usaron estas herramientas:

| Herramienta | Versión | Para qué se usó |
|---|---|---|
| TypeScript y `@types/pg` | 5.9.3 y 8.23.1 | Tipar los renglones y las funciones de `pg`; los tipos del dominio están en `src/types.ts` |
| Vitest | 2.1.9 | Correr la prueba de contrato del almacén contra memoria y contra PostgreSQL (sección 17) |
| Imagen `postgres:16` | | Base real en el CI (servicio del trabajo «Backend») y `postgres:16-alpine` en `web/docker-compose.yml` para trabajar en local |
| Azure CLI | | Consultar el servidor (`az postgres flexible-server show`) y sus reglas de firewall, siempre en modo de sólo lectura al documentar |

### 2.1 Las clases y funciones del código

La capa de datos vive en `web/backend/src/store/` y tiene cuatro archivos. `store.ts` declara la
interfaz, `postgres.ts` y `memory.ts` la implementan y `index.ts` elige cuál usar al arrancar. Las
rutas importan la variable `store` de `index.ts`; como es un enlace vivo de los módulos ES, ven la
implementación real después de `initStore()`.

| Pieza | Archivo | Tipo | Para qué se usa |
|---|---|---|---|
| `Store` | `store.ts` | Interfaz con 75 métodos | El contrato de todas las operaciones de datos, con comentarios que dicen qué significa cada una (por ejemplo, que `consumeTotpStep` devuelve `false` si ese código ya se usó) |
| `initStore()` | `index.ts` | Función | Con `DATABASE_URL` crea un `PostgresStore`, aplica el esquema y lo deja como almacén; sin ella usa `MemoryStore` y lo avisa en la consola |
| `PostgresStore` | `postgres.ts` | Clase (implementa `Store`) | El almacén de producción: SQL parametrizado sobre un `pg.Pool` de 10 conexiones |
| `MemoryStore` | `memory.ts` | Clase (implementa `Store`) | El almacén de desarrollo y de casi todas las pruebas: arreglos y mapas con los mismos datos de demostración |
| `schema.sql` | `store/` | Script SQL | Las 19 tablas, los tipos, los índices y las migraciones condicionales; se copia a `dist/` al compilar |

`PostgresStore` agrupa sus métodos por dominio, en el mismo orden que la interfaz:

| Grupo | Métodos | Qué hacen |
|---|---|---|
| Ciclo de vida | `init`, `close` | Leer y aplicar `schema.sql`, sembrar si la base está vacía; cerrar el pool al apagar el contenedor |
| Usuarios | `findUserByEmail`, `findUserById`, `createUser`, `setUserActive`, `setUserPassword`, `setSignaturePassword`, `resetTotp`, `listDoctors` | Cuentas, contraseñas y estado de cada usuario |
| Segundo factor y activación | `enrollTotp`, `consumeTotpStep`, `activateAccount`, `setActivationCode`, `addTrustedDevice`, `findTrustedDevice`, `touchTrustedDevice` | Guardar el secreto cifrado, impedir que un código se use dos veces y registrar teléfonos de confianza |
| Perfil del médico | `findDoctorProfile`, `updateDoctorProfile` | Datos profesionales y foto |
| Pacientes | `patientsOf`, `allPatients`, `doctorsOfPatient`, `canAccessPatient`, `sharePatient`, `unsharePatient`, `setPrincipalDoctor`, `findPatient`, `patientByUser`, `createPatient`, `linkPatientAccount`, `updatePatient`, `updatePatientLastResult` | Ficha, acceso de cada médico y cuenta de la app; `canAccessPatient` es la consulta de autorización por paciente |
| Expediente | `createNote`, `notesOf`, `createPatientFile`, `filesOf`, `findPatientFile` | Notas clínicas y archivos adjuntos |
| Estudios | `createStudy`, `findStudy`, `studiesOf`, `setStudyPrediction`, `setStudyIaError`, `setStudyValidation`, `deleteStudy`, `pendingStudies` | El ciclo de vida de un estudio, de la subida a la validación o el borrado |
| Catálogo | `medications`, `hasMedication`, `categories`, `createCategory` | Cuadro básico de medicamentos y categorías de diagnóstico |
| Recetas | `createPrescription`, `findPrescription`, `prescriptionsOf`, `markPrescriptionSigned` | Recetas con sus partidas y su firma |
| Horario y citas | `scheduleOf`, `setSchedule`, `createAppointment`, `appointmentsOfDoctor`, `appointmentsOfPatient`, `findAppointment`, `cancelAppointment` | Bloques de atención y citas; `createAppointment` devuelve `false` si el índice único rechaza la hora |
| Notificaciones | `createNotification`, `notificationsOf`, `markNotificationRead`, `markAllNotificationsRead`, `deleteNotification`, `clearNotifications` | La campana de la web y los avisos de la app |
| Anuncios y mensajes | `activeUserIds`, `createAnnouncement`, `findAnnouncement`, `announcements`, `createMessage`, `messagesOf`, `markMessagesRead` | Avisos del administrador y conversaciones paciente-médico |
| Bitácora | `log`, `auditEntries` | Escribir y leer `audit_log` |

Siete métodos abren una transacción con `BEGIN` (sección 11): `setPrincipalDoctor`, `createPatient`,
`linkPatientAccount`, `setStudyPrediction`, `setStudyValidation`, `deleteStudy` y `createPrescription`.
`createPatient` además toma el candado `pg_advisory_xact_lock` para numerar el expediente.

Las funciones auxiliares de `postgres.ts` no salen del archivo:

| Función o constante | Para qué se usa |
|---|---|
| `toUser`, `toPatient`, `toStudy`, `toDoctorProfile`, `toNote`, `toFile`, `toAppointment`, `toNotification`, `toAnnouncement`, `toMessage`, `toDevice` | Convertir un renglón de `pg` en el objeto del dominio: fechas a ISO 8601, `BIGINT` (que llega como texto) a número, `NULL` a valores por defecto. `toStudy` arma además la predicción y la validación que llegan en el mismo renglón (sección 9) |
| `insertUser(db, u)` | Insertar una cuenta con el cliente de una transacción; la usan `createUser`, `createPatient` y `linkPatientAccount` |
| `buildSet(columns, patch, values)` | Armar `columna = $n` sólo con las columnas presentes en el cambio y que están en una lista blanca (`PATIENT_COLUMNS`, `DOCTOR_COLUMNS`); las de `JSON_COLUMNS` se guardan con `JSON.stringify` |
| `STUDY_SELECT`, `APPOINTMENT_SELECT` | Consultas reutilizadas: el estudio con su predicción y su validación (`LEFT JOIN`), y la cita con el nombre del paciente |
| `hydratePrescriptions(rows)` | Traer las partidas de varias recetas en una sola consulta (`= ANY($1::uuid[])`) |
| `seedIfEmpty()` | Sembrar la primera vez el cuadro básico de medicamentos, el administrador y los usuarios de demostración (sección 13). Las categorías de fábrica no se guardan en la base: `categories()` las toma de `services/categories.ts` y les suma las de `diagnosis_categories` |
| `pg.types.setTypeParser(1082, …)` | Que las columnas `DATE` lleguen como texto `AAAA-MM-DD` y la zona horaria no mueva una fecha de nacimiento |

En `memory.ts`, `synthEcg` genera señales de ECG sintéticas para los estudios de demostración, y la
siembra (`seed`) crea los mismos usuarios y pacientes que `seedIfEmpty`.

## 3. El patrón del almacén: una interfaz, dos implementaciones

Las rutas y los servicios del backend no conocen SQL. Hablan con la interfaz `Store`, que declara cada
operación de datos con su significado:

```typescript
export interface Store {
  /** Prepara el almacén (crea esquema y siembra datos si procede). */
  init(): Promise<void>;
  /** Libera recursos (pool de conexiones). */
  close(): Promise<void>;
  findUserByEmail(email: string): Promise<UserAuth | undefined>;
  ...
  /** Marca el paso TOTP como usado. false si ese código (o uno posterior) ya se usó. */
  consumeTotpStep(userId: string, step: number): Promise<boolean>;
  ...
}
```

`PostgresStore` la implementa con SQL; `MemoryStore`, con arreglos y mapas. Las pruebas de las rutas
(más de 200) usan memoria, que es rápida y no necesita servidor. Para que eso no esconda diferencias, la
prueba de contrato (sección 17) corre las mismas comprobaciones sobre las dos implementaciones. El
patrón es el de repositorio: cambiar de motor obliga a escribir otra clase, no a tocar las rutas.

## 4. Convenciones del esquema

- **Llaves.** Todas las tablas usan `UUID` con `DEFAULT gen_random_uuid()`, salvo el catálogo de
  medicamentos y las categorías (llave de texto) y `patient_doctors` (llave compuesta). Un UUID no
  revela cuántos registros hay ni se puede adivinar el siguiente.
- **Tiempo.** Toda marca de tiempo es `TIMESTAMPTZ` con `DEFAULT now()`; la base guarda UTC y la API
  responde en ISO 8601. Las fechas de nacimiento son `DATE`.
- **Enumerados.** Los valores cerrados son tipos `ENUM`: `user_role` (patient, doctor, admin),
  `ecg_class` (MI, HB, PMI, Normal), `study_status` (procesando, prediagnosticado, validado,
  no_procesado), `validation_action` (authorize, deny, correct), `prescription_status` (draft, signed) y
  `appointment_status` (confirmada, cancelada).
- **JSON.** Lo que tiene forma variable o sólo se lee completo va en `JSONB`: la señal y las anomalías
  de la IA, las listas de antecedentes y alergias, los bloques del horario.
- **Borrado.** `ON DELETE CASCADE` donde el hijo no tiene sentido sin el padre (la predicción sin su
  estudio); `ON DELETE SET NULL` donde el hijo debe sobrevivir (la receta cuando se borra el estudio que
  la originó).
- **Nombres.** Tablas en plural y en inglés, igual que el contrato OpenAPI; comentarios en español.

## 5. Diagrama entidad-relación

El esquema se lee mejor en dos partes. La primera es el núcleo clínico: el paciente, sus estudios con
la predicción y la validación, y sus recetas.

```mermaid
erDiagram
  users ||--o{ patients : "es médico principal de"
  users ||--o| patients : "es la cuenta de"
  patients ||--o{ patient_doctors : "se comparte con"
  users ||--o{ patient_doctors : "tiene acceso a"
  patients ||--o{ studies : "tiene"
  studies ||--o| predictions : "recibe"
  studies ||--o| validations : "recibe"
  users ||--o{ validations : "valida"
  patients ||--o{ prescriptions : "recibe"
  studies ||--o{ prescriptions : "origina"
  prescriptions ||--|{ prescription_items : "contiene"
  medications_catalog ||--o{ prescription_items : "se receta en"
```

La segunda es el expediente, la agenda, el acceso y la comunicación alrededor del paciente:

```mermaid
erDiagram
  patients ||--o{ clinical_notes : "tiene"
  patients ||--o{ patient_files : "tiene"
  patients ||--o{ appointments : "agenda"
  users ||--o{ appointments : "atiende"
  users ||--o| doctor_schedule : "define"
  users ||--o{ trusted_devices : "usa"
  users ||--o{ notifications : "recibe"
  patients ||--o{ messages : "conversa en"
  users ||--o{ messages : "escribe"
  users ||--o{ diagnosis_categories : "crea"
```

`audit_log` y `announcements` no tienen llaves foráneas: el actor de la bitácora y el autor de un
anuncio se guardan como texto, para que el registro sobreviva aunque se borre la cuenta.

## 6. Las 19 tablas, columna por columna

### 6.1 Cuentas y acceso

**`users`** — una fila por persona que entra al sistema: médicos, pacientes con cuenta y
administradores.

| Columna | Tipo | Restricción | Nota |
|---|---|---|---|
| `id` | UUID | PK | |
| `role` | `user_role` | NOT NULL | patient, doctor o admin |
| `full_name` | TEXT | NOT NULL | |
| `email` | CITEXT | NOT NULL, UNIQUE | Único sin distinguir mayúsculas |
| `password_hash` | TEXT | NOT NULL | `salt:hash` de scrypt; vacío mientras la cuenta no se activa |
| `signature_password_hash` | TEXT | | Segunda contraseña para firmar recetas |
| `phone`, `emergency_phone`, `specialty`, `license_number`, `clinic_address`, `photo_key` | TEXT | | Perfil del médico; `license_number` es la cédula |
| `totp_secret` | TEXT | | Secreto del autenticador cifrado con AES-256-GCM |
| `totp_last_step` | BIGINT | | Último paso de 30 s aceptado: un código no sirve dos veces |
| `activation_code_hash`, `activation_expires_at` | TEXT, TIMESTAMPTZ | | Código de activación de la cuenta que dio de alta el médico (7 días) |
| `active` | BOOLEAN | NOT NULL, DEFAULT true | El administrador puede desactivar un médico |
| `created_at` | TIMESTAMPTZ | NOT NULL | |

**`trusted_devices`** — teléfonos donde el paciente ya pasó el segundo factor. Se guarda el SHA-256
del token (`token_hash`, UNIQUE), nunca el token, y `last_used_at`.

### 6.2 Pacientes

**`patients`** — el expediente. Existe aunque el paciente no tenga cuenta: lo da de alta el médico.

| Columna | Tipo | Restricción | Nota |
|---|---|---|---|
| `id` | UUID | PK | |
| `doctor_id` | UUID | FK `users`, ON DELETE SET NULL | Médico principal |
| `user_id` | UUID | FK `users`, UNIQUE, ON DELETE SET NULL | La cuenta del paciente, si la activó |
| `full_name` | TEXT | NOT NULL | |
| `record_number` | TEXT | NOT NULL, UNIQUE | `EXP-001051`, consecutivo (sección 11) |
| `age` | INT | CHECK 0 a 149 | Se calcula de `birth_date` cuando existe |
| `sex` | CHAR(1) | CHECK M o F | |
| `birth_date` | DATE | | |
| `phone`, `email`, `address`, `occupation`, `marital_status`, `curp`, `blood_type` | TEXT | | Ficha de identificación |
| `emergency_contact_name`, `emergency_contact_relationship`, `emergency_contact_phone` | TEXT | | |
| `weight_kg` | NUMERIC(5,1) | CHECK 0 a 500 | |
| `height_cm` | INT | CHECK 20 a 260 | |
| `background`, `allergies`, `family_history`, `current_medications` | JSONB | NOT NULL, DEFAULT `[]` | Listas de texto |
| `last_result` | TEXT | | Última clase, de la validación o de la IA |
| `last_study_at` | TIMESTAMPTZ | | |

**`patient_doctors`** — acceso compartido. Llave compuesta (`patient_id`, `doctor_id`); el médico
principal también tiene su fila. Ambas llaves foráneas con ON DELETE CASCADE.

### 6.3 Estudios, predicciones y validaciones

**`studies`** — una foto de electrocardiograma subida.

| Columna | Tipo | Restricción | Nota |
|---|---|---|---|
| `id` | UUID | PK | |
| `patient_id` | UUID | NOT NULL, FK `patients`, ON DELETE CASCADE | |
| `image_url`, `image_key` | TEXT | | Clave del objeto en Blob Storage |
| `status` | `study_status` | NOT NULL, DEFAULT procesando | |
| `ia_error` | JSONB | | Motivo por el que la IA no leyó la foto |
| `created_at` | TIMESTAMPTZ | NOT NULL | |

**`predictions`** — la respuesta de la IA. `study_id` es UNIQUE: una predicción por estudio, que se
reemplaza al volver a analizar. Guarda `model_version`, `predicted_class` (`ecg_class`) y siete columnas
JSONB: `confidence` (probabilidad por clase), `anomalies`, `signals` (las derivaciones para graficar),
`quality`, `visuals` (claves de las imágenes del procesamiento), `layout` (la distribución de las
derivaciones) y `measurements` (FC, PR, QRS, QT, QTc y ejes).

**`validations`** — la decisión del médico. `study_id` UNIQUE, `doctor_id` NOT NULL, `action`
(`validation_action`), `final_class` (TEXT desde el 17 de septiembre, para admitir categorías creadas por
los médicos), `note`, `leads` (JSONB: derivaciones donde el médico vio el hallazgo) y `validated_at`.

**`diagnosis_categories`** — categorías de diagnóstico que agregan los médicos además de las cuatro del
modelo. Llave de texto (`key`).

### 6.4 Recetas

**`medications_catalog`** (`key` PK, `name`, `presentation`): el catálogo del Cuadro Básico y la clave
`OTRO` para un medicamento fuera de él. **`prescriptions`**: `patient_id`, `doctor_id`, `study_id` (ON
DELETE SET NULL), indicaciones, dieta, `status` (draft o signed), `signed_at`. **`prescription_items`**:
cada partida con `medication_key` (FK al catálogo), `medication_name` (sólo para `OTRO`), `dose`,
`frequency`, `route` y `duration`, todas NOT NULL: la receta no admite partidas a medias.

### 6.5 Expediente, agenda y comunicación

| Tabla | Columnas clave | Regla |
|---|---|---|
| `clinical_notes` | `patient_id`, `doctor_id`, `body`, `created_at` | `body` entre 1 y 5 000 caracteres; la API sólo inserta |
| `patient_files` | `patient_id`, `uploaded_by`, `file_name`, `content_type`, `size_bytes`, `storage_key` | El binario vive en Blob Storage; aquí los metadatos |
| `doctor_schedule` | `doctor_id` PK, `slot_minutes`, `blocks` JSONB | `slot_minutes` en 15, 20, 30, 45 o 60 |
| `appointments` | `doctor_id`, `patient_id`, `starts_at`, `ends_at`, `status`, `created_by` | CHECK `ends_at > starts_at`; único parcial por médico y hora |
| `notifications` | `user_id`, `type`, `title`, `body`, `link`, `read_at` | La campana de la web y los avisos de la app |
| `messages` | `patient_id`, `sender_id`, `sender_role`, `body`, `study_id`, `prescription_id`, `read_at` | Un hilo por paciente; las anclas quedan en NULL si se borra el estudio |
| `announcements` | `kind`, `audience`, `title`, `summary`, `body`, `images`, `links`, `recipients` | Avisos del administrador |
| `audit_log` | `actor`, `action`, `entity`, `created_at` | La bitácora; sin llaves foráneas |

## 7. Índices

Además de los índices que PostgreSQL crea para cada llave primaria y cada restricción UNIQUE, el esquema
declara 14. Cada uno existe para una consulta concreta del backend:

| Índice | Columnas | Consulta que acelera |
|---|---|---|
| `idx_patients_doctor` | `patients(doctor_id)` | Pacientes de un médico (`patientsOf`) |
| `idx_patient_doctors_doctor` | `patient_doctors(doctor_id)` | Pacientes compartidos con un médico |
| `idx_studies_patient` | `studies(patient_id, created_at DESC)` | Estudios del paciente, el más reciente primero |
| `idx_prescriptions_patient` | `prescriptions(patient_id, created_at DESC)` | Recetas del paciente |
| `idx_notes_patient` | `clinical_notes(patient_id, created_at DESC)` | Notas del expediente |
| `idx_files_patient` | `patient_files(patient_id, created_at DESC)` | Archivos del expediente |
| `uq_appointments_doctor_slot` | `appointments(doctor_id, starts_at) WHERE status = 'confirmada'` | Único parcial: impide dos citas confirmadas a la misma hora |
| `idx_appointments_doctor` | `appointments(doctor_id, starts_at)` | Calendario del médico por rango de fechas |
| `idx_appointments_patient` | `appointments(patient_id, starts_at)` | Citas del paciente |
| `idx_trusted_devices_user` | `trusted_devices(user_id)` | Teléfonos de confianza de un usuario |
| `idx_notifications_user` | `notifications(user_id, created_at DESC)` | La campana |
| `idx_messages_patient` | `messages(patient_id, created_at)` | El hilo en orden cronológico |
| `idx_announcements_created` | `announcements(created_at DESC)` | Anuncios recientes |
| `idx_audit_actor` | `audit_log(actor, created_at DESC)` | Bitácora por persona |

Los índices compuestos con `created_at DESC` sirven la consulta y su orden a la vez: PostgreSQL recorre
el índice ya ordenado y no necesita ordenar el resultado.

## 8. Cómo crece el esquema sin herramienta de migraciones

El proyecto no usa una herramienta de migraciones. `PostgresStore.init()` lee `schema.sql` y lo ejecuta
completo en cada arranque:

```typescript
async init(): Promise<void> {
  const ddl = await readFile(path.join(HERE, "schema.sql"), "utf8");
  await this.pool.query(ddl);
  await this.seedIfEmpty();
}
```

Eso funciona porque cada sentencia es idempotente: aplicarla dos veces deja la base igual que una.

```sql
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE TABLE IF NOT EXISTS clinical_notes ( ... );
ALTER TABLE users ADD COLUMN IF NOT EXISTS totp_secret TEXT;
CREATE INDEX IF NOT EXISTS idx_notes_patient ON clinical_notes(patient_id, created_at DESC);
ALTER TYPE user_role ADD VALUE IF NOT EXISTS 'admin';
```

Lo que PostgreSQL no permite condicionar con `IF NOT EXISTS` va en bloques `DO`. Crear un tipo
enumerado que ya existe lanza `duplicate_object`, que se atrapa:

```sql
DO $$ BEGIN
  CREATE TYPE study_status AS ENUM ('procesando', 'prediagnosticado', 'validado', 'no_procesado');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
```

El cambio más delicado fue convertir `final_class` de enumerado a texto, para admitir categorías creadas
por los médicos. El bloque consulta el catálogo del sistema y sólo cambia el tipo si todavía no es texto:

```sql
DO $$ BEGIN
  IF (SELECT data_type FROM information_schema.columns
      WHERE table_name = 'validations' AND column_name = 'final_class') <> 'text' THEN
    ALTER TABLE validations ALTER COLUMN final_class TYPE TEXT USING final_class::text;
  END IF;
END $$;
```

Las ampliaciones quedaron fechadas en el archivo:

| Fecha | Ampliación |
|---|---|
| Junio | Usuarios, pacientes, estudios, predicciones, validaciones, catálogo, recetas, bitácora |
| 12 de septiembre | Perfil del médico, ficha del paciente, notas, archivos, horario y citas |
| 13 de septiembre | Segundo factor (TOTP), activación de cuentas, teléfonos de confianza, ficha de identificación |
| 17 de septiembre | Administrador, pacientes compartidos, categorías, medicamentos fuera del cuadro, notificaciones, imágenes del procesamiento |
| 18 de septiembre | Mensajes, anuncios, distribución de derivaciones y derivaciones marcadas |
| 23 de septiembre | Mediciones del trazo y motivo de rechazo de la IA |

La ventaja es la simplicidad: un solo archivo describe la base entera y el despliegue no tiene un paso
de migración aparte. El costo es que no hay migraciones hacia atrás ni registro de versiones aplicadas, y
cada arranque ejecuta todo el archivo (unos milisegundos con 366 líneas). Si el esquema creciera mucho,
convendría una herramienta como node-pg-migrate.

## 9. Del renglón al objeto: tipos y mapeo

`pg` convierte cada columna a un tipo de JavaScript. Tres conversiones por defecto causaban errores y se
corrigieron:

```typescript
// DATE llega como texto AAAA-MM-DD. Si pg lo convirtiera a Date, la zona horaria
// del servidor podría mover la fecha de nacimiento un día.
pg.types.setTypeParser(1082, (value: string) => value);
```

- `DATE` (OID 1082): con la conversión por defecto, una fecha de nacimiento del 14 de marzo podía
  llegar como 13 de marzo a las 18:00 en la zona de México. Ahora llega como texto `AAAA-MM-DD`.
- `BIGINT` y `NUMERIC` llegan como texto, porque JavaScript no los representa sin pérdida. El mapeo los
  convierte con `Number()` donde el rango es pequeño (`totp_last_step`, `weight_kg`).
- `TIMESTAMPTZ` llega como `Date` y se devuelve en ISO 8601 con `toISOString()`.

Cada tabla tiene su función de mapeo, de renglón a objeto del dominio:

```typescript
const toPatient = (r: any): Patient => ({
  id: r.id, doctor_id: r.doctor_id, user_id: r.user_id ?? undefined,
  full_name: r.full_name, record_number: r.record_number,
  age: r.age, sex: r.sex,
  birth_date: r.birth_date ?? null, ...
  // NUMERIC llega como texto.
  weight_kg: r.weight_kg == null ? null : Number(r.weight_kg),
  ...
  background: r.background ?? [], allergies: r.allergies ?? [],
});
```

Al escribir, las columnas JSONB reciben `JSON.stringify(...)`; al leer, `pg` ya devuelve el objeto.

## 10. Las consultas principales

Todas las consultas son parametrizadas (`$1`, `$2`, …): los valores viajan aparte del texto SQL, lo que
impide la inyección. El único SQL que se arma con texto es la lista de columnas de un `UPDATE` parcial, y
sale de una lista blanca:

```typescript
/** Construye "col = $n" sólo con las columnas presentes en el parche (lista blanca). */
function buildSet(columns: readonly string[], patch: Record<string, unknown>, values: unknown[]): string[] {
  const sets: string[] = [];
  for (const col of columns) {
    if (patch[col] === undefined) continue;
    values.push(JSON_COLUMNS.has(col) ? JSON.stringify(patch[col]) : patch[col]);
    sets.push(`${col} = $${values.length}`);
  }
  return sets;
}
```

**Pacientes de un médico, propios y compartidos.** `EXISTS` se detiene en la primera coincidencia y
usa `idx_patient_doctors_doctor`:

```sql
SELECT * FROM patients p
WHERE p.doctor_id = $1
   OR EXISTS (SELECT 1 FROM patient_doctors pd WHERE pd.patient_id = p.id AND pd.doctor_id = $1)
ORDER BY p.full_name
```

**Control de acceso.** Antes de mostrar o modificar un expediente, las rutas preguntan si el médico
tiene acceso. Es la defensa contra que un médico vea pacientes ajenos cambiando un identificador en la
URL:

```sql
SELECT 1 FROM patients p WHERE p.id = $1 AND (p.doctor_id = $2
   OR EXISTS (SELECT 1 FROM patient_doctors pd WHERE pd.patient_id = p.id AND pd.doctor_id = $2))
```

**Estudio con su predicción y su validación**, una consulta reutilizada por todas las pantallas del
estudio. Los `LEFT JOIN` devuelven el estudio aunque todavía no tenga predicción o validación:

```sql
SELECT s.*,
       p.model_version, p.predicted_class, p.confidence, p.anomalies, p.signals, p.quality, p.visuals, p.layout,
       p.measurements,
       v.id AS validation_id, v.doctor_id AS validation_doctor_id,
       v.action AS validation_action, v.final_class, v.note, v.leads, v.validated_at
FROM studies s
LEFT JOIN predictions p ON p.study_id = s.id
LEFT JOIN validations v ON v.study_id = s.id
```

**Recetas con sus partidas sin N + 1 consultas.** Primero las recetas; después todas sus partidas en
una sola consulta con un arreglo de UUID:

```sql
SELECT * FROM prescription_items WHERE prescription_id = ANY($1::uuid[])
```

**Médicos con sus conteos**, para el panel de administración, con subconsultas escalares:

```sql
SELECT u.*,
       (SELECT COUNT(*)::int FROM patients p WHERE p.doctor_id = u.id) AS principal_patients,
       (SELECT COUNT(*)::int FROM patient_doctors pd JOIN patients p ON p.id = pd.patient_id
         WHERE pd.doctor_id = u.id AND p.doctor_id <> u.id) AS shared_patients
FROM users u WHERE u.role = 'doctor' ORDER BY u.full_name
```

**Recalcular el último resultado al borrar un estudio.** Una actualización con valor de renglón: si el
estudio borrado era el más reciente, el paciente toma el resultado del anterior, y si no queda ninguno,
la subconsulta no devuelve filas y las dos columnas quedan en NULL:

```sql
UPDATE patients SET (last_result, last_study_at) = (
  SELECT COALESCE(v.final_class::text, pr.predicted_class::text), s.created_at
  FROM studies s
  LEFT JOIN predictions pr ON pr.study_id = s.id
  LEFT JOIN validations v ON v.study_id = s.id
  WHERE s.patient_id = $1 AND (pr.study_id IS NOT NULL OR v.study_id IS NOT NULL)
  ORDER BY s.created_at DESC LIMIT 1)
WHERE id = $1 AND last_study_at = $2
```

## 11. Transacciones y concurrencia

### 11.1 El molde de una transacción

Las operaciones que escriben en varias tablas toman una conexión del pool y la usan de principio a fin.
Si algo falla, todo se deshace:

```typescript
const client = await this.pool.connect();
try {
  await client.query("BEGIN");
  ...
  await client.query("COMMIT");
} catch (e) {
  await client.query("ROLLBACK");
  throw e;
} finally {
  client.release();
}
```

`finally` devuelve la conexión al pool aunque haya error; sin él, diez errores agotarían el pool.

| Operación | Tablas | Qué garantiza |
|---|---|---|
| `createPatient` | `users`, `patients`, `patient_doctors` | Expediente, cuenta pendiente y acceso del médico, todo o nada |
| `linkPatientAccount` | `users`, `patients` | Una cuenta por expediente |
| `setPrincipalDoctor` | `patient_doctors`, `patients` | La transferencia conserva el acceso del médico anterior |
| `setStudyPrediction` | `studies`, `predictions` | El estado y la predicción cambian juntos |
| `setStudyValidation` | `validations`, `studies` | La validación y el estado «validado», juntos |
| `deleteStudy` | `studies` (y en cascada), `notifications`, `patients` | Se borra todo lo del estudio y se recalcula el último resultado |
| `createPrescription` | `prescriptions`, `prescription_items` | Una receta nunca queda sin partidas |

### 11.2 Numerar expedientes sin repetir

El número de expediente es el mayor existente más uno. Dos altas simultáneas leerían el mismo máximo.
Un candado consultivo de transacción las pone en fila; se libera solo al terminar la transacción:

```sql
SELECT pg_advisory_xact_lock(hashtext('patients.record_number'));
SELECT COALESCE(MAX(NULLIF(regexp_replace(record_number, '\D', '', 'g'), '')::bigint), 1000) + 1 AS next
FROM patients;
```

`regexp_replace` quita todo lo que no sea dígito (`EXP-001050` → `001050`), y el número se vuelve a
formar con `EXP-` y seis dígitos. La restricción UNIQUE de `record_number` es la última red.

### 11.3 Condiciones en el WHERE en lugar de leer y luego escribir

Para el segundo factor, leer el último código usado y después escribir dejaría una ventana en la que dos
peticiones simultáneas aceptan el mismo código. La condición va en la propia actualización, y el número
de renglones afectados dice si ganó:

```typescript
async consumeTotpStep(userId: string, step: number) {
  const { rowCount } = await this.pool.query(
    `UPDATE users SET totp_last_step = $2
     WHERE id = $1 AND (totp_last_step IS NULL OR totp_last_step < $2)`, [userId, step]);
  return (rowCount ?? 0) > 0;
}
```

El mismo patrón protege la activación de una cuenta (`WHERE password_hash = '' AND activation_code_hash
IS NOT NULL`: se activa una sola vez) y el registro del autenticador (`WHERE totp_secret IS NULL`).

### 11.4 Dos pacientes reservando la misma hora

El índice único parcial `uq_appointments_doctor_slot` hace que la base rechace la segunda cita
confirmada del mismo médico a la misma hora. El backend reconoce el código de error de PostgreSQL
`23505` (violación de unicidad) y responde que el horario ya se ocupó:

```typescript
async createAppointment(a: Appointment) {
  try {
    await this.pool.query(`INSERT INTO appointments (...) VALUES (...)`, [...]);
    return true;
  } catch (e) {
    // uq_appointments_doctor_slot: otra cita confirmada ganó la carrera.
    if ((e as { code?: string }).code === "23505") return false;
    throw e;
  }
}
```

Como el índice es parcial (`WHERE status = 'confirmada'`), una cita cancelada libera la hora.

### 11.5 Reemplazos idempotentes

Volver a analizar un estudio reemplaza su predicción; volver a validar, su validación. Se hace con
`INSERT … ON CONFLICT (study_id) DO UPDATE SET … = EXCLUDED.…`, que inserta o reemplaza en una sola
sentencia sin consultar antes.

## 12. Seguridad de los datos

| Dato | Cómo se guarda | Código |
|---|---|---|
| Contraseña de acceso | scrypt con sal aleatoria de 16 bytes y salida de 64 bytes, guardado como `sal:hash` en hexadecimal | `auth/password.ts` |
| Contraseña de firma | Igual que la de acceso, en su propia columna | `auth/password.ts` |
| Código de activación | Igual que una contraseña; vence a los 7 días | `services/mfa.ts` |
| Secreto TOTP | AES-256-GCM con IV de 12 bytes y etiqueta de autenticación, formato `v1.iv.tag.datos` en base64url | `auth/secretBox.ts` |
| Token de teléfono de confianza | Sólo su SHA-256 | `services/mfa.ts` |
| Fotos y archivos | Fuera de la base, en Blob Storage; la base guarda la clave | `services/storage.ts` |

```typescript
export function hashPassword(plain: string): string {
  const salt = randomBytes(16).toString("hex");
  const derived = scryptSync(plain, salt, 64).toString("hex");
  return `${salt}:${derived}`;
}
```

scrypt (Percival y Josefsson, 2016) es una función de derivación que exige memoria además de
procesador, lo que encarece los ataques con hardware especializado. Node usa por omisión N = 16 384,
r = 8 y p = 1. La comparación usa `timingSafeEqual`, que tarda lo mismo acierte o falle.

```typescript
export function seal(plain: string): string {
  const iv = randomBytes(12);
  const cipher = createCipheriv("aes-256-gcm", key(), iv);
  const data = Buffer.concat([cipher.update(plain, "utf8"), cipher.final()]);
  const tag = cipher.getAuthTag();
  return ["v1", iv, tag, data].map((p) => (typeof p === "string" ? p : p.toString("base64url"))).join(".");
}
```

GCM (Dworkin, 2007) cifra y autentica: si alguien altera el texto cifrado en la base, el descifrado
falla. La clave se deriva con SHA-256 de `MFA_ENCRYPTION_KEY`, que vive en los secretos de la Container
App y no en la base: una copia de la base no basta para generar códigos.

Azure cifra en reposo el almacenamiento del servidor y sus respaldos. Las brechas pendientes de esta capa
están en la sección 19.

## 13. Siembra inicial

`seedIfEmpty` corre después del esquema. Siempre asegura la clave `OTRO` del catálogo y un
administrador con las credenciales de la configuración (`ADMIN_EMAIL`, `ADMIN_PASSWORD`). Si no hay
ningún médico ni paciente, crea los datos de demostración: el médico de prueba, la cuenta de la paciente
de prueba, tres expedientes y seis medicamentos del Cuadro Básico (losartán, enalapril, ácido
acetilsalicílico, atorvastatina, metoprolol y clopidogrel). Todas las altas usan `ON CONFLICT DO
NOTHING`, así que la siembra tampoco duplica nada si se repite.

## 14. La base en Azure

Configuración leída con la CLI de Azure el 5 de octubre de 2026 (sólo lectura):

| Parámetro | Valor |
|---|---|
| Servidor | `psql-cardiodetect`, grupo `rg-cardiodetect`, región México Central |
| Creado | 13 de septiembre de 2026 |
| Versión | PostgreSQL 16 |
| Cómputo | Standard_B1ms, nivel Burstable (1 vCore, 2 GiB de memoria) |
| Almacenamiento | 32 GB, 120 IOPS, sin crecimiento automático |
| Usado | 4.42 GB (13.2 %) |
| Respaldos | Automáticos, 7 días de retención, sin redundancia geográfica; 4.77 GB usados |
| Alta disponibilidad | Desactivada |
| Extensiones permitidas | `azure.extensions = PGCRYPTO,CITEXT` |
| Base y usuario | `cardiodetect`, usuario administrador `cardioadmin` |
| Red | Acceso público con TLS; la regla de firewall admite cualquier servicio de Azure |
| Costo real | 0 USD con el medidor «B1MS Compute - Free» (537 horas al 5 de octubre); una hora de B2s el día de la creación costó 0.07 USD |

Azure exige declarar qué extensiones se pueden crear. Al primer despliegue, con la lista vacía, el
backend murió al arrancar con `extension "pgcrypto" is not allow-listed`, y Container Apps dejó la
revisión en «Activating» mientras la anterior seguía sirviendo. Se fijó `azure.extensions` con las dos
que usa el esquema.

## 15. Relación con Blob Storage

La base no guarda binarios. Guarda la clave del objeto, que genera `newKey` con un UUID:

```typescript
/** Clave nueva: "<contenedor>/[carpeta/]<uuid>.<ext>". */
export function newKey(bucket: Bucket, contentType: string): string {
  const ext = EXT[contentType.toLowerCase()] ?? "bin";
  return `${containerFor(bucket)}/${FOLDER[bucket]}${randomUUID()}.${ext}`;
}
```

| Columna | Contenedor | Retención |
|---|---|---|
| `studies.image_key`, `predictions.visuals` | `ecg` | Una regla de ciclo de vida borra los objetos a los 90 días |
| `patient_files.storage_key` | `expedientes/adjuntos/` | Sin caducidad |
| `users.photo_key` | `expedientes/perfiles/` | Sin caducidad |

Antes de leer un objeto, el backend valida la clave con una expresión regular (defensa contra rutas
del tipo `../`) y comprueba que quien lo pide tiene acceso al paciente. Si la foto ya caducó, el estudio
conserva su resultado y la web avisa que la imagen se borró a los 90 días. Al 4 de octubre la cuenta
tenía 112 objetos y 40.6 MB.

## 16. Calidad de los datos según ISO/IEC 25012

ISO/IEC 25012 define el modelo de calidad de los datos (International Organization for Standardization,
2008). El proyecto lo tomó como referencia para revisar qué garantiza la base por sí misma y qué depende
del backend:

| Característica | Cómo se cumple | Dónde |
|---|---|---|
| Exactitud | Rangos con CHECK (edad, peso, talla, sexo, duración de la cita) | Esquema |
| Completitud | NOT NULL en lo indispensable; partidas de receta completas | Esquema |
| Consistencia | Llaves foráneas, UNIQUE, enumerados, transacciones | Esquema y `postgres.ts` |
| Credibilidad | Cada validación guarda quién y cuándo; la clase final es la del médico | `validations`, `audit_log` |
| Actualidad | `last_result` y `last_study_at` se recalculan al validar o borrar | `postgres.ts` |
| Confidencialidad | Contraseñas con scrypt, secretos cifrados, acceso por médico verificado en cada consulta | Sección 12 |
| Trazabilidad | Bitácora de acciones, autor y fecha en notas, archivos y validaciones | `audit_log` |
| Recuperabilidad | Respaldos automáticos de 7 días con restauración a un punto en el tiempo | Azure |
| Disponibilidad | Servidor administrado de una sola instancia, sin alta disponibilidad | Azure (limitación) |

## 17. Cómo se prueba

`tests/storeContract.test.ts` tiene 25 pruebas que se ejecutan sobre `MemoryStore` siempre y sobre
`PostgresStore` cuando existe `TEST_DATABASE_URL`. Cada corrida contra PostgreSQL borra el esquema
`public` y lo vuelve a crear con `init()`, así que también prueba que el esquema se aplica completo desde
cero:

```typescript
async function freshPostgres(): Promise<Store> {
  const admin = new pg.Client({ connectionString: PG_URL });
  await admin.connect();
  await admin.query("DROP SCHEMA public CASCADE; CREATE SCHEMA public;");
  await admin.end();
  const s = new PostgresStore(PG_URL!);
  await s.init();
  return s;
}
```

Entre las comprobaciones están: el correo no distingue mayúsculas; los expedientes salen consecutivos y
únicos; la cuenta se activa una sola vez; un código TOTP no se reutiliza ni se acepta uno anterior; el
autenticador sólo se registra si no había uno; la predicción y la validación actualizan el último
resultado; la distribución de derivaciones se reemplaza al reanalizar; las partidas de una receta se
conservan; y no puede haber dos citas confirmadas a la misma hora.

En la integración continua el trabajo del backend levanta PostgreSQL 16 como servicio y Azurite (el
emulador de Blob Storage) en un contenedor, y corre ahí todas las pruebas; la corrida del 5 de
octubre pasó. En la computadora de desarrollo, sin `TEST_DATABASE_URL`, corren sólo contra memoria.

## 18. Operación: respaldo, restauración y consultas útiles

**Ver la configuración y el espacio** (sólo lectura):

```bash
az postgres flexible-server show -g rg-cardiodetect -n psql-cardiodetect -o table
az monitor metrics list --resource <id-del-servidor> --metrics storage_used backup_storage_used --aggregation Maximum
```

**Restaurar a un punto en el tiempo** dentro de los 7 días de retención. Crea un servidor nuevo; el
original no se toca:

```bash
az postgres flexible-server restore -g rg-cardiodetect --name psql-cardiodetect-restaurado \
  --source-server psql-cardiodetect --restore-time "2026-10-04T18:00:00Z"
```

**Respaldo lógico** fuera de Azure, por ejemplo antes de la presentación:

```bash
pg_dump "host=psql-cardiodetect.postgres.database.azure.com dbname=cardiodetect user=cardioadmin sslmode=require" -Fc -f cardiodetect.dump
```

**Consultas útiles** para revisar el estado sin tocar datos:

```sql
-- Estudios por estado
SELECT status, COUNT(*) FROM studies GROUP BY status;
-- Estudios sin validar más antiguos
SELECT id, created_at FROM studies WHERE status <> 'validado' ORDER BY created_at LIMIT 20;
-- Tamaño de cada tabla
SELECT relname, pg_size_pretty(pg_total_relation_size(relid))
FROM pg_catalog.pg_statio_user_tables ORDER BY pg_total_relation_size(relid) DESC;
```

## 19. Limitaciones y mejoras

| Limitación | Riesgo | Mejora |
|---|---|---|
| TLS sin verificar el certificado (`rejectUnauthorized: false`) | Un intermediario podría suplantar al servidor | Cargar el certificado raíz de Azure y verificarlo |
| El backend entra como `cardioadmin`, dueño de las tablas | Un error o una intrusión en el backend puede borrar o reescribir todo | Un usuario de aplicación con sólo SELECT, INSERT, UPDATE y DELETE donde haga falta |
| `audit_log` se declara «sólo INSERT», pero el esquema no revoca UPDATE ni DELETE | La bitácora se puede editar con el usuario actual | `REVOKE UPDATE, DELETE ON audit_log` al usuario de aplicación |
| Firewall abierto a cualquier servicio de Azure | Otra suscripción de Azure puede intentar conectarse | Red privada o reglas por IP de salida del entorno |
| Lecturas del expediente sin bitácora | No se sabe quién consultó un expediente | Registrar las lecturas de datos clínicos |
| Una sola instancia, sin alta disponibilidad ni respaldo geográfico | Una falla de la zona deja el sistema fuera | Alta disponibilidad con zona de respaldo para un uso clínico |
| Sin herramienta de migraciones | No hay vuelta atrás de un cambio de esquema | node-pg-migrate o Flyway si el esquema sigue creciendo |
| Sin seguridad por renglón (RLS) | El aislamiento entre médicos depende de que cada ruta llame a `canAccessPatient` | Políticas RLS como segunda barrera |

Las cuatro primeras están registradas como brechas en el análisis de seguridad del 24 y 27 de
septiembre (documento 04), con su plan de corrección.

## 20. Referencias

Dworkin, M. (2007). *Recommendation for block cipher modes of operation: Galois/Counter Mode (GCM) and
GMAC* (NIST Special Publication 800-38D). National Institute of Standards and Technology.
https://doi.org/10.6028/NIST.SP.800-38D

International Organization for Standardization. (2008). *ISO/IEC 25012:2008. Software engineering —
Software product Quality Requirements and Evaluation (SQuaRE) — Data quality model*. ISO.

M'Raihi, D., Machani, S., Pei, M., & Rydell, J. (2011). *TOTP: Time-based one-time password algorithm*
(RFC 6238). Internet Engineering Task Force. https://doi.org/10.17487/RFC6238

Microsoft. (s.f.). *Azure Database for PostgreSQL flexible server documentation*. Microsoft Learn.
https://learn.microsoft.com/en-us/azure/postgresql/flexible-server/

node-postgres. (s.f.). *node-postgres documentation*. https://node-postgres.com/

Percival, C., & Josefsson, S. (2016). *The scrypt password-based key derivation function* (RFC 7914).
Internet Engineering Task Force. https://doi.org/10.17487/RFC7914

PostgreSQL Global Development Group. (s.f.). *PostgreSQL 16 documentation*.
https://www.postgresql.org/docs/16/
