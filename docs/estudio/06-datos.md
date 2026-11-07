# CardioDetect: los datos

> **Nivel 2 de 3: ingeniería.** Este es el documento técnico del tema. El mismo tema está explicado para cualquier persona, con analogías, en `docs/niveles/basico/15-datos.md`, y analizado para maestría y doctorado en `docs/niveles/posgrado/15-datos.md`. **Estado al 6 de noviembre de 2026:** el esquema no cambió y los huecos de la sección 15 siguen abiertos.

Estado al 27 de septiembre de 2026. Describe qué datos guarda el sistema, dónde, con qué forma y por
cuánto tiempo: la base PostgreSQL de la aplicación, los archivos en Blob Storage y los datos del módulo
de IA (dataset, características y modelo). El esquema es el que aplica el backend desplegado
(`web/backend/src/store/schema.sql`). La sección 16, agregada el 7 de octubre, dice qué tecnología guarda
cada dato y qué funciones del código lo escriben y lo leen.

## Contenido

1. Mapa de los datos
2. El modelo relacional
3. Las tablas, una por una
4. Integridad: llaves, restricciones e índices
5. Los campos JSON
6. El ciclo de vida de un estudio
7. Qué no se borra y qué sí
8. Diferencias con el esquema de referencia de junio
9. Cómo evolucionó el esquema
10. Archivos en Blob Storage
11. Datos de demostración
12. Datos personales y su sensibilidad
13. Los datos del módulo de IA
14. Respaldos y retención
15. Huecos conocidos
16. Con qué se escribe y se lee cada dato

---

## 1. Mapa de los datos

| Dato | Dónde vive | Formato | Quién lo crea | Cuánto dura |
|---|---|---|---|---|
| Usuarios, pacientes, estudios, predicciones, validaciones, recetas, citas, mensajes, notificaciones, bitácora | PostgreSQL `psql-cardiodetect`, base `cardiodetect` | 19 tablas | Backend | Indefinido (sin rutina de borrado) |
| Fotos de ECG e imágenes del procesamiento | Blob Storage, contenedor `ecg` | JPEG, PNG o WebP | Backend al subir y al analizar | 90 días desde que se escriben |
| Adjuntos del expediente, fotos de perfil, imágenes de anuncios | Blob Storage, contenedor `expedientes` | PDF, JPEG, PNG, WebP | Backend | Indefinido |
| Token de acceso de la web | `localStorage` del navegador | JWT | Backend al iniciar sesión | 15 minutos |
| Token de renovación de la web | `sessionStorage` del navegador | JWT | Backend | 7 días o hasta cerrar el navegador |
| Sesión y token de teléfono de confianza en la app | SecureStore del teléfono (Keystore de Android) | JWT y token aleatorio | Backend | 7 días la sesión; el token, hasta desinstalar |
| Contador de intentos fallidos y conexiones de tiempo real | Memoria del backend | Mapas en memoria | Backend | Hasta reiniciar el contenedor |
| Dataset de entrenamiento | PC de desarrollo, `ai/data/` (fuera de git) | 929 archivos JPEG y PNG | Khan, Hussain y Malik (2021) | — |
| Características y línea base de la clase Normal | `ai/outputs/model/features.csv` (fuera de git) y `baseline.json` (en git) | CSV y JSON | `build_features.py` | — |
| Modelo | `ai/outputs/model/model.pkl` (en git y en la imagen Docker) | joblib | `train_model.py` | — |
| Fotos reales bajadas para validar el lector | `ai/data/fotos_reales/` (fuera de git) | JPEG | Usuarios de la app | Sin fecha de borrado (brecha 24) |

La IA no guarda nada: recibe una foto, la escribe en un archivo temporal, responde y lo borra.

## 2. El modelo relacional

```mermaid
erDiagram
  users ||--o{ patients : "titular (doctor_id)"
  users |o--o| patients : "cuenta de la app (user_id)"
  patients ||--o{ patient_doctors : "acceso"
  users ||--o{ patient_doctors : "médico con acceso"
  patients ||--o{ studies : "tiene"
  studies ||--o| predictions : "prediagnóstico de la IA"
  studies ||--o| validations : "decisión del médico"
  users ||--o{ validations : "valida"
  patients ||--o{ prescriptions : "recibe"
  users ||--o{ prescriptions : "emite"
  studies |o--o{ prescriptions : "origen opcional"
  prescriptions ||--o{ prescription_items : "contiene"
  medications_catalog ||--o{ prescription_items : "clave"
  patients ||--o{ clinical_notes : "notas"
  patients ||--o{ patient_files : "archivos"
  users ||--o| doctor_schedule : "horario"
  users ||--o{ appointments : "atiende"
  patients ||--o{ appointments : "cita"
  patients ||--o{ messages : "hilo"
  users ||--o{ messages : "escribe"
  users ||--o{ notifications : "recibe"
  users ||--o{ trusted_devices : "teléfonos"
```

Tres tablas no aparecen en el diagrama porque no tienen llaves foráneas obligatorias:
`audit_log` (el autor se guarda como correo), `announcements` (el autor también) y
`diagnosis_categories` (con `created_by` opcional).

La idea central del modelo es separar la persona clínica de la cuenta. Un paciente (`patients`) existe
desde que su médico lo da de alta, aunque nunca use la app. Su cuenta (`users` con rol `patient`) se
enlaza por `patients.user_id` y puede no existir, estar pendiente de activar o estar activa. Un médico
es un `users` con rol `doctor`; el administrador, con rol `admin`.

## 3. Las tablas, una por una

### 3.1 Cuentas y acceso

**`users`** — una fila por cuenta (médico, paciente o administrador).

| Columna | Tipo | Notas |
|---|---|---|
| `id` | UUID | `gen_random_uuid()` |
| `role` | `user_role` | `patient`, `doctor` o `admin` |
| `full_name` | TEXT | |
| `email` | CITEXT, único | Sin distinguir mayúsculas |
| `password_hash` | TEXT | scrypt `sal:derivado`; vacío mientras una cuenta de paciente no se activa |
| `signature_password_hash` | TEXT | Contraseña de firma de recetas (sólo médicos) |
| `totp_secret` | TEXT | Secreto del autenticador cifrado con AES-256-GCM (`v1.iv.tag.datos`) |
| `totp_last_step` | BIGINT | Último periodo de 30 s aceptado (anti-replay) |
| `activation_code_hash`, `activation_expires_at` | TEXT, TIMESTAMPTZ | Código de activación (scrypt) y su vencimiento |
| `active` | BOOLEAN | `false` = desactivada por el administrador |
| `phone`, `emergency_phone`, `specialty`, `license_number`, `clinic_address`, `photo_key` | TEXT | Perfil del médico; `photo_key` es la clave del blob |
| `created_at` | TIMESTAMPTZ | |

**`trusted_devices`** — teléfonos donde el paciente ya pasó el segundo factor: `user_id`,
`token_hash` (SHA-256 del token, único), `name`, `created_at`, `last_used_at`.

### 3.2 Pacientes

**`patients`** — el expediente de identificación.

| Grupo | Columnas |
|---|---|
| Relación | `id`, `doctor_id` (titular), `user_id` (cuenta de la app, única y opcional) |
| Identificación | `full_name`, `record_number` (`EXP-000000`, único), `birth_date`, `age`, `sex` (`M`/`F`), `curp`, `blood_type`, `marital_status`, `occupation`, `address` |
| Contacto | `phone`, `email`, `emergency_contact_name`, `emergency_contact_relationship`, `emergency_contact_phone` |
| Clínicos básicos | `weight_kg` (0 a 500), `height_cm` (21 a 259), `background`, `family_history`, `allergies`, `current_medications` (listas JSON) |
| Resumen | `last_result` (última clase: validada o, si no, la de la IA), `last_study_at` |

La edad se calcula al vuelo desde `birth_date` cuando existe; la columna `age` se mantiene al día al
editar. El número de expediente lo asigna el almacén: el mayor número existente más uno (desde
`EXP-001001`), bajo un candado de asesoría de PostgreSQL para que dos altas simultáneas no reciban el
mismo.

**`patient_doctors`** — acceso compartido: pares `(patient_id, doctor_id)` con llave primaria
compuesta. El titular también tiene su fila. Es la tabla que consulta `canAccessPatient`.

### 3.3 Estudios, predicciones y validaciones

**`studies`** — un electrocardiograma subido.

| Columna | Tipo | Notas |
|---|---|---|
| `id`, `patient_id` | UUID | |
| `image_key` | TEXT | Clave del blob (`ecg/<uuid>.jpg`); `image_url` quedó del esquema anterior |
| `status` | `study_status` | `procesando`, `prediagnosticado`, `validado` o `no_procesado` |
| `ia_error` | JSONB | Por qué la IA no leyó la foto (sección 5) |
| `created_at` | TIMESTAMPTZ | |

**`predictions`** — la respuesta de la IA, una por estudio (`study_id` único). Columnas:
`model_version`, `predicted_class` (`ecg_class`: MI, HB, PMI o Normal), `confidence`, `anomalies`,
`signals`, `quality`, `visuals`, `layout`, `measurements` (JSON) y `created_at`.

**`validations`** — la decisión del médico, una por estudio (`study_id` único): `doctor_id`, `action`
(`authorize`, `deny` o `correct`), `final_class` (TEXT: una de las 4 clases o una categoría agregada),
`note`, `leads` (derivaciones donde vio el hallazgo) y `validated_at`. La clase final se decide así:
autorizar copia la clase de la IA, negar pone Normal y corregir pone la elegida.

**`diagnosis_categories`** — categorías que agregan los médicos (`key`, `label`, `created_by`). Las
cuatro del modelo no están en la tabla: el código las antepone siempre.

### 3.4 Recetas

**`medications_catalog`** — cuadro básico: `key` (clave del medicamento), `name`, `presentation`. La
clave `OTRO` permite un medicamento fuera del cuadro con su nombre escrito.

**`prescriptions`** — `patient_id`, `doctor_id`, `study_id` (opcional), `general_instructions`,
`diet_recommendations`, `status` (`draft` o `signed`), `signed_at`, `created_at`.

**`prescription_items`** — renglones: `medication_key` (llave foránea al catálogo), `medication_name`
(sólo con `OTRO`), `dose`, `frequency`, `route`, `duration`.

### 3.5 Expediente, agenda y comunicación

| Tabla | Columnas | Notas |
|---|---|---|
| `clinical_notes` | `patient_id`, `doctor_id`, `body` (1 a 5 000 caracteres), `created_at` | Sin rutas de edición ni borrado |
| `patient_files` | `patient_id`, `uploaded_by`, `file_name`, `content_type`, `size_bytes`, `description`, `storage_key`, `created_at` | El binario vive en Blob Storage |
| `doctor_schedule` | `doctor_id` (llave primaria), `slot_minutes` (15, 20, 30, 45 o 60), `blocks` (JSON), `updated_at` | Hora local del consultorio |
| `appointments` | `doctor_id`, `patient_id`, `starts_at`, `ends_at`, `status` (`confirmada` o `cancelada`), `reason`, `created_by` (`user_role`), `created_at` | En UTC; `ends_at > starts_at` |
| `messages` | `patient_id`, `sender_id`, `sender_role`, `body`, `study_id`, `prescription_id`, `created_at`, `read_at` | Un hilo por paciente; sin edición ni borrado |
| `notifications` | `user_id`, `type`, `title`, `body`, `link`, `created_at`, `read_at` | Campana de la web y avisos de la app |
| `announcements` | `kind`, `audience`, `title`, `summary`, `body`, `images`, `links`, `starts_at`, `ends_at`, `created_by`, `created_at`, `recipients` | Del administrador; texto plano |
| `audit_log` | `actor` (correo), `action`, `entity`, `created_at` | La bitácora |

Los tipos de notificación son 14: al médico `study_uploaded`, `study_urgent`, `appointment_requested`,
`patient_transferred` y `patient_updated`; al paciente `study_validated`, `study_alert`,
`prescription_signed`, `appointment_created`, `doctor_changed` y `study_deleted`; a los dos
`appointment_cancelled`, `message` y `announcement`. Los enlaces del paciente son destinos de la app
(`app:study:<id>`); los del médico, rutas de la web (`/estudios/<id>`).

## 4. Integridad: llaves, restricciones e índices

**Qué pasa al borrar.** Las llaves foráneas deciden qué arrastra un borrado:

| Se borra | Efecto |
|---|---|
| Un paciente | `CASCADE` en estudios, recetas, notas, archivos, citas, mensajes y accesos compartidos. No existe una ruta que borre pacientes |
| Un estudio | `CASCADE` en su predicción y su validación; `SET NULL` en las recetas y mensajes que lo citaban |
| Una receta | `CASCADE` en sus renglones; `SET NULL` en los mensajes que la citaban |
| Un usuario | `CASCADE` en notificaciones, dispositivos, mensajes enviados, horario y accesos compartidos; `SET NULL` en `patients.doctor_id` y `patients.user_id`. Las validaciones, recetas, notas, archivos y citas de un médico lo impiden (sin `ON DELETE`, la base rechaza el borrado). No existe una ruta que borre usuarios: se desactivan |

**Restricciones.** Correo único (sin distinguir mayúsculas), número de expediente único, una
predicción y una validación por estudio, una cuenta por paciente, edad entre 0 y 149, sexo `M` o `F`,
peso y talla en rango, nota de 1 a 5 000 caracteres, duración de cita válida y fin después del inicio.

**Doble reserva.** Un índice único parcial impide que un médico tenga dos citas confirmadas que
empiecen a la misma hora, incluso si dos pacientes reservan en el mismo instante:

```sql
CREATE UNIQUE INDEX uq_appointments_doctor_slot
    ON appointments(doctor_id, starts_at) WHERE status = 'confirmada';
```

**Índices.** Hay índices para las consultas frecuentes: pacientes por médico, estudios por paciente y
fecha, recetas, notas, archivos y mensajes por paciente y fecha, citas por médico y por paciente,
notificaciones por usuario y fecha, accesos compartidos por médico, bitácora por autor y fecha,
anuncios por fecha y dispositivos por usuario.

## 5. Los campos JSON

Los datos que cambian de forma con cada versión de la IA se guardan en JSONB, para no alterar el
esquema cada vez que la IA agrega un campo.

| Campo | Contenido |
|---|---|
| `predictions.confidence` | Probabilidad de cada clase: `{"HB": 0.001, "MI": 0.998, "Normal": 0.0005, "PMI": 0.0005}` |
| `predictions.anomalies` | Hallazgos: derivación, etiqueta, característica, z, valor, media y desviación normales, dirección y recuadro en la foto |
| `predictions.signals` | La señal (t, mV) de las derivaciones con hallazgos y de DII |
| `predictions.quality` | Si la señal pasa la compuerta de amplitud, derivaciones válidas, formato leído (`3x4+1`), origen de la cuadrícula y notas de la lectura |
| `predictions.visuals` | Nombre de cada imagen del procesamiento → clave del blob |
| `predictions.layout` | Cuatro esquinas de la cuadrícula y divisiones de filas y columnas (fracciones) |
| `predictions.measurements` | FC, RR, PR, QRS, QT, QTc (Bazett, Hodges, Fridericia), ejes P, QRS y T, derivaciones medidas |
| `studies.ia_error` | `{"code": "signal_not_detected", "reason": "no_grid", "message": "La foto no muestra el papel milimétrico..."}` |
| `validations.leads` | `["II", "III", "aVF"]` |
| `patients.background`, `family_history`, `allergies`, `current_medications` | Listas de textos (hasta 30 de 120 caracteres) |
| `doctor_schedule.blocks` | `[{"weekday": 1, "start": "09:00", "end": "17:00"}, ...]` |
| `announcements.images`, `links` | Claves de blobs; enlaces `{label, url}` sólo http(s) |

La calibración que devuelve la IA (`calibration`) y el tiempo de proceso no se guardan: el backend los
quita al adaptar la respuesta.

## 6. El ciclo de vida de un estudio

```mermaid
sequenceDiagram
  participant C as App o web
  participant B as Backend
  participant S as Blob ecg
  participant D as PostgreSQL
  C->>B: foto
  B->>S: ecg/uuid.jpg
  B->>D: studies (procesando)
  B->>B: IA
  alt la IA leyó la foto
    B->>S: ecg/uuid.jpg por cada imagen del procesamiento
    B->>D: predictions + studies (prediagnosticado) + patients.last_result
  else la IA la rechazó o no respondió
    B->>D: studies (no_procesado) + studies.ia_error
  end
  B->>D: audit_log, notifications
  Note over B,D: días después
  C->>B: validación del médico
  B->>D: validations + studies (validado) + patients.last_result
  Note over S: a los 90 días la regla borra la foto y las imágenes
```

Después de los 90 días el estudio sigue en la base con su predicción, sus mediciones y su validación,
pero la foto ya no: la web muestra «Las fotos de ECG se conservan 90 días» y el reanálisis deja de ser
posible.

## 7. Qué no se borra y qué sí

| Dato | ¿Se puede borrar o editar desde la aplicación? |
|---|---|
| Estudio validado | No: ya forma parte del expediente (409) |
| Estudio sin validar | Sí, lo borra el médico con acceso o el administrador, con motivo; se borran también su foto y sus imágenes, y los avisos que llevaban a él |
| Notas clínicas, mensajes | No se editan ni se borran |
| Validación | No hay ruta para borrarla, pero una segunda validación reemplaza a la primera (sección 15) |
| Receta firmada | No se edita |
| Bitácora | Ninguna ruta la modifica; la base sí lo permitiría con la credencial del backend (documento 04, brecha 8) |
| Paciente, usuario | No se borran: los usuarios se desactivan |
| Notificaciones | El usuario las borra de su campana |

## 8. Diferencias con el esquema de referencia de junio

`docs/db/ERD.md` y `docs/db/schema.sql` se congelaron en el Sprint 0 para un backend Laravel. El
esquema implementado mantiene los enums, las restricciones, los índices y la bitácora, con estas
diferencias deliberadas:

| Referencia | Implementado | Por qué |
|---|---|---|
| `patients.id` = `users.id` (perfil 1 a 1) | `patients.id` propio y `patients.user_id` opcional | El médico da de alta al paciente antes de que tenga cuenta |
| Tablas `doctors` y `patients` con el nombre | `users.full_name` y columnas del perfil en `users` | Menos tablas sin perder el RBAC, que se resuelve con `patients.doctor_id` y `patient_doctors` |
| `studies.image_blob_url` | `studies.image_key` | Se guarda la clave, no una URL pública; la URL firmada se arma al responder |
| `final_class` y `last_result` como `ecg_class` | TEXT | Admiten categorías agregadas por los médicos |
| Rol `patient` o `doctor` | Se agregó `admin` | Panel de administración |
| — | 10 tablas nuevas | Notas, archivos, horario, citas, dispositivos, accesos compartidos, categorías, notificaciones, mensajes y anuncios |

## 9. Cómo evolucionó el esquema

El backend aplica `schema.sql` completo en cada arranque. Cada ronda agregó un bloque al final con
`CREATE TABLE IF NOT EXISTS`, `ALTER TABLE ... ADD COLUMN IF NOT EXISTS` o `ALTER TYPE ... ADD VALUE IF
NOT EXISTS`, así que aplicarlo sobre una base vieja la pone al día y aplicarlo otra vez no hace nada.

| Fecha | Qué agregó |
|---|---|
| 6 sep | Tablas base en PostgreSQL (hasta entonces el backend sólo tenía el almacén en memoria): usuarios, pacientes, estudios, predicciones, validaciones, catálogo, recetas, bitácora |
| 12 sep | Perfil del médico, contacto del paciente, notas, archivos, horario y citas |
| 13 sep | Autenticador (TOTP), activación de cuentas, dispositivos de confianza, ficha de identificación |
| 17 sep | Rol `admin`, `active`, categorías, accesos compartidos, medicamento fuera del cuadro, notificaciones, imágenes del procesamiento; `final_class` y `last_result` pasan a TEXT |
| 18 sep | Mensajes, anuncios, distribución de derivaciones (`layout`) y derivaciones marcadas al validar (`leads`) |
| 23 sep | Mediciones (`measurements`) y motivo del rechazo (`ia_error`) |

La ronda del 24 de septiembre (alertas) no tocó el esquema: las notificaciones nuevas usan la misma
tabla.

## 10. Archivos en Blob Storage

| Tipo | Contenedor y carpeta | Clave | Tipos admitidos | Tamaño máximo |
|---|---|---|---|---|
| Foto del ECG | `ecg/` | `ecg/<uuid>.jpg` | JPEG, PNG, WebP (por el tipo declarado) | 15 MB |
| Imagen del procesamiento | `ecg/` | `ecg/<uuid>.jpg` | JPEG (la genera la IA) | — |
| Adjunto del expediente | `expedientes/adjuntos/` | `expedientes/adjuntos/<uuid>.pdf` | PDF, JPEG, PNG, WebP (por sus primeros bytes) | 15 MB |
| Foto de perfil | `expedientes/perfiles/` | | JPEG, PNG, WebP (por sus primeros bytes) | 5 MB |
| Imagen de anuncio | `expedientes/anuncios/` | | JPEG, PNG, WebP (por sus primeros bytes), hasta 4 por anuncio | 5 MB |

El backend sólo acepta claves con la forma que él mismo genera (una expresión regular en
`services/storage.ts`), lo que impide pedir archivos fuera del contenedor con `../`. En local, las
mismas claves se guardan como rutas dentro de `IMAGE_DIR`.

## 11. Datos de demostración

Al arrancar con la base vacía, el backend siembra:

| Dato | Valor |
|---|---|
| Administrador | `ADMIN_EMAIL` con `ADMIN_PASSWORD` (en Azure, secretos propios) |
| Médico | Dr. Diego Elizalde, `diego@cardiodetect.local`, Cardiología |
| Paciente con cuenta | María López Hernández, `EXP-001023`, 58 años, hipertensión y diabetes tipo 2, alérgica a la penicilina |
| Pacientes sin cuenta | José Ramírez Cruz (`EXP-001044`) y Ana Torres Vega (`EXP-001050`) |
| Cuadro básico | Losartán, enalapril, ácido acetilsalicílico, atorvastatina, metoprolol y clopidogrel, más la clave `OTRO` |

En Azure, el expediente de María tiene además una nota, un PDF y ECG de prueba, y la base guarda las
fotos que subieron los usuarios de prueba entre el 13 y el 23 de septiembre.

## 12. Datos personales y su sensibilidad

Bajo la LFPDPPP los datos de salud son datos personales sensibles. Esta es su clasificación en el
sistema:

| Categoría | Datos | Dónde | Quién los ve |
|---|---|---|---|
| Identificación | Nombre, fecha de nacimiento, sexo, CURP, domicilio, estado civil, ocupación | `patients` | Médicos con acceso; el paciente, los suyos; el administrador, nombre, edad, sexo y último resultado |
| Contacto | Teléfono, correo, contacto de emergencia | `patients`, `users` | Médicos con acceso y el paciente |
| Salud (sensibles) | ECG, prediagnóstico, mediciones, diagnóstico, antecedentes, alergias, medicamentos, recetas, notas, archivos, mensajes | `studies`, `predictions`, `validations`, `prescriptions`, `clinical_notes`, `patient_files`, `messages`, Blob Storage | Médicos con acceso; el paciente ve su diagnóstico validado, recetas y mensajes, pero no el prediagnóstico |
| Credenciales | Hashes de contraseñas y de códigos, secretos TOTP cifrados, huellas de tokens | `users`, `trusted_devices` | Nadie en claro |
| Actividad | Bitácora | `audit_log` | El administrador |

Las fotos de ECG pueden traer impreso el nombre del paciente en el encabezado. Por eso caducan a los
90 días, nunca tienen una URL pública y las que se bajaron para validar el lector no están en git.

## 13. Los datos del módulo de IA

### 13.1 El dataset tiene archivos repetidos

El modelo se entrenó con *ECG Images of Cardiac Patients* (Khan, Hussain y Malik, 2021). La carpeta
tiene 929 archivos; 927 se usaron (uno no es un ECG y otro no se pudo leer). El 27 de septiembre, al
calcular el MD5 de cada archivo, se encontró que muchos son copias idénticas de otros:

| Clase | Imágenes usadas | Archivos distintos | Copias por archivo |
|---|---|---|---|
| HB | 232 | 232 | 1 |
| MI | 239 | **30** | 8 (una tiene 7) |
| Normal | 284 | 142 | 2 |
| PMI | 172 | 86 | 2 |
| Total | 927 | **490** | |

Las copias siguen un patrón en la numeración: en MI, la imagen `n` es idéntica a `n + 30`, `n + 60` y
así hasta ocho; en Normal, `n` y `n + 142`; en PMI, `n` y `n + 86`. Ningún archivo aparece en dos
clases, y no hay casi duplicados: dos archivos distintos nunca se parecen tanto como una copia (la
correlación máxima entre imágenes distintas, sin la plantilla común, fue 0.78).

La consecuencia es de fondo. La partición 80/20 del entrenamiento se hizo por imagen, así que 119 de
las 186 imágenes de prueba tienen su copia exacta en entrenamiento, y los 48 infartos de prueba son
copias de infartos que el modelo ya vio. Las métricas publicadas hasta el 24 de septiembre (96.8 % de
exactitud, sensibilidad de 1.0 en MI) incluyen esa fuga. Sin ella, la exactitud es 0.90 y la
sensibilidad para infarto 0.60; el documento 01 recalcula todo y explica qué cambia.

### 13.2 Los artefactos

| Archivo | Contenido | En git |
|---|---|---|
| `ai/data/ecg_data_new_version/` | Las 929 imágenes en cuatro carpetas por clase | No |
| `ai/outputs/dataset_v5/ecg_dataset_physical.csv` | 927 imágenes × 13 señales × 500 muestras en formato largo (255 MB) | No |
| `ai/outputs/dataset_v5/no_leidas.csv` | Imágenes que el lector no leyó y el motivo | No |
| `ai/outputs/model/features.csv` | 927 filas × 299 características (3.7 MB) | No |
| `ai/outputs/model/baseline.json` | Media y desviación de cada característica en las 284 imágenes Normal | Sí |
| `ai/outputs/model/model.pkl` | Modelo XGBoost 1.2.0 con su lista de columnas (1.5 MB) | Sí |
| `ai/outputs/model/metrics.json`, `importance.csv` | Métricas y importancia del entrenamiento | No |
| `ai/outputs/model/evaluacion/` | Evaluación extendida del 27 de septiembre (`evaluate_model.py`) | No |
| `ai/data/fotos_reales/` | 20 fotos subidas desde la app (13 al 23 de septiembre) | No |
| `ai/samples/` | Cuatro imágenes de ejemplo | Sí |

## 14. Respaldos y retención

| Dato | Respaldo | Retención |
|---|---|---|
| PostgreSQL | Automático de Azure, 7 días, restauración a un momento dado en un servidor nuevo; sin copia en otra región | Sin límite en la aplicación |
| Blob `ecg` | Ninguno | 90 días desde la última modificación (regla `borrar-ecg-90-dias`) |
| Blob `expedientes` | Ninguno | Sin límite |
| Modelo y línea base | Git y las imágenes del registro (`cardio-ia:v1` a `v4`) | — |
| Dataset | Sólo en la PC de desarrollo (y la fuente pública) | — |

Nunca se ha probado una restauración de la base.

## 15. Huecos conocidos

| Hueco | Consecuencia |
|---|---|
| Duplicados en el dataset | Las métricas del modelo publicadas antes del 27 de septiembre están infladas (sección 13.1) |
| Una validación se puede reescribir por la API | La tabla `validations` conserva sólo la última decisión; la bitácora sí guarda las dos acciones |
| Cambiar el correo de un paciente con cuenta | Cambia `patients.email` pero no `users.email`, con el que entra a la app |
| La bitácora no registra consultas | Abrir un expediente no deja rastro (NOM-024) |
| `audit_log` modificable con la credencial del backend | La inmutabilidad depende de que ninguna ruta lo haga |
| Las fotos de ECG se aceptan por el tipo declarado | Un archivo que no es imagen se guarda en Blob Storage y llega hasta la IA |
| `studies.image_url` | Columna que ya no se usa (quedó del esquema anterior) |
| Fotos reales en la PC de desarrollo | Traen nombres de pacientes y no tienen fecha de borrado |
| Sin respaldo de blobs | Un borrado accidental de una foto no se recupera |

## 16. Con qué se escribe y se lee cada dato

Esta sección dice, para cada dato del mapa de la sección 1, qué tecnología lo guarda y qué funciones
del código lo escriben y lo leen. Las funciones de la base de datos se describen a fondo en el
documento 08, sección 2.

### 16.1 Los datos de la aplicación

| Dato | Tecnología | Lo escribe | Lo lee |
|---|---|---|---|
| Tablas de la aplicación | PostgreSQL 16 con `pg` 8.23 | Los métodos de `PostgresStore` (`createPatient`, `createStudy`, `setStudyPrediction`, `setStudyValidation` y los demás), con consultas parametrizadas y transacciones | Los mismos métodos; `toStudy`, `toPatient` y las otras funciones `to*` convierten cada renglón en el objeto del dominio |
| Validación de lo que entra | `zod` 3.25 | Cada ruta valida el cuerpo con un esquema antes de llamar al almacén; lo inválido no llega a la base | |
| Campos JSON | Columnas `JSONB` | `buildSet` los guarda con `JSON.stringify` | `pg` los devuelve ya convertidos a objetos |
| Foto del ECG | Blob Storage, `@azure/storage-blob` 12.33 | `AzureBlobStorage.save` (`getBlockBlobClient(...).uploadData` con el tipo de contenido) bajo una clave de `newKey` | `AzureBlobStorage.read` (`downloadToBuffer`), sólo después de comprobar el enlace firmado |
| Imágenes del procesamiento | Blob Storage | La IA las devuelve en JPEG base64 (`_encode_arrays` de `predict.py`); `saveVisuals` de `routes/studies.ts` las decodifica con `Buffer.from(b64, "base64")` y las guarda | Igual que la foto |
| Adjuntos, fotos de perfil e imágenes de anuncios | Blob Storage, contenedor `expedientes` | `storage.save` después de `sniffType`, que comprueba el tipo por los primeros bytes | `storage.read` con un enlace firmado del tipo que corresponde |
| Borrado de archivos | Blob Storage | `AzureBlobStorage.remove` (`deleteIfExists`) al borrar un estudio, al reanalizarlo (las imágenes del procesamiento anteriores) y al cambiar la foto de perfil; la regla de ciclo de vida a los 90 días en el contenedor `ecg` | |
| Archivos en local | Disco, `node:fs/promises` | `LocalDiskStorage.save` (`mkdir`, `writeFile`) dentro de `IMAGE_DIR` | `LocalDiskStorage.read` (`readFile`) |
| Credenciales de Blob Storage | `@azure/identity` 4.13 | | `DefaultAzureCredential` obtiene un token con la identidad administrada del contenedor |
| Tokens de la web | `localStorage` y `sessionStorage` del navegador | `setToken`, `setRefreshToken` de `src/api.ts` | `getToken` y la renovación |
| Sesión y teléfono de confianza en la app | SecureStore (`expo-secure-store` 57) | `saveSession`, `saveDeviceToken` | `restoreSession`, `getDeviceToken` |
| Intentos fallidos y conexiones SSE | `Map` en la memoria del backend | `registerFailure`, `subscribe` | `isLocked`, `publish` |

### 16.2 Los datos del módulo de IA

| Dato | Tecnología | Lo escribe | Lo lee |
|---|---|---|---|
| Imágenes del dataset | JPEG y PNG en disco | La fuente pública | `read_one` de `build_photo_dataset.py` con el lector de fotos; `md5_of` de `evaluate_model.py` calcula su huella con `hashlib` para encontrar copias |
| Señales del dataset | CSV largo (`csv` de Python) | `build_photo_dataset.py` con `csv.writer`, en cuatro procesos | `build_features.build` con `pd.read_csv` |
| Características | CSV con pandas | `build_features.build` (`DataFrame.to_csv`) | `train_model.load_features` y `evaluate_model.load` |
| Línea base de la clase Normal | JSON | `write_baseline` (`json.dumps`) | `EcgPredictor.__init__` |
| Modelo | Archivo joblib (`model.pkl`) | `train_model.py` con `joblib.dump` de un diccionario con el modelo, las clases, el orden de las columnas, la versión y `signal_source` | `EcgPredictor.__init__` con `joblib.load` |
| Métricas e importancia | JSON y CSV | `train_model.py` y `evaluate_model.save` | Los documentos y el notebook |
| Foto recibida por el servicio | Archivo temporal | `serve.predict` con `tempfile` | `load_rgb` con Pillow; el archivo se borra en cualquier caso |
