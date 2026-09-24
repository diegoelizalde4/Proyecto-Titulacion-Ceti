-- ============================================================
-- CardioDetect — esquema aplicado por el backend (PostgreSQL)
-- Se ejecuta al arrancar (idempotente) cuando existe DATABASE_URL.
-- Implementa docs/db/schema.sql con dos desviaciones deliberadas:
--
--  1) `patients.id` es un UUID propio y la vinculación con la cuenta de acceso
--     se hace con `patients.user_id` (único, opcional). Motivo: un expediente
--     lo da de alta el médico y puede existir ANTES de que el paciente tenga
--     cuenta; el esquema de referencia asumía patient.id = user.id.
--  2) `users` guarda `full_name` en lugar de tablas `doctors`/`patients`
--     separadas para el nombre. Simplifica el modelo sin perder RBAC, que se
--     resuelve con `patients.doctor_id`.
--
-- El resto (enums, restricciones, índices, auditoría append-only) es fiel.
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "citext";

DO $$ BEGIN
  CREATE TYPE user_role AS ENUM ('patient', 'doctor');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

DO $$ BEGIN
  CREATE TYPE ecg_class AS ENUM ('MI', 'HB', 'PMI', 'Normal');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

DO $$ BEGIN
  CREATE TYPE study_status AS ENUM ('procesando', 'prediagnosticado', 'validado', 'no_procesado');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

DO $$ BEGIN
  CREATE TYPE validation_action AS ENUM ('authorize', 'deny', 'correct');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

DO $$ BEGIN
  CREATE TYPE prescription_status AS ENUM ('draft', 'signed');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

CREATE TABLE IF NOT EXISTS users (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role                    user_role   NOT NULL,
    full_name               TEXT        NOT NULL,
    email                   CITEXT      NOT NULL UNIQUE,
    password_hash           TEXT        NOT NULL,
    signature_password_hash TEXT,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS patients (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    doctor_id     UUID REFERENCES users(id) ON DELETE SET NULL,
    user_id       UUID UNIQUE REFERENCES users(id) ON DELETE SET NULL,
    full_name     TEXT NOT NULL,
    record_number TEXT NOT NULL UNIQUE,
    age           INT  CHECK (age >= 0 AND age < 150),
    sex           CHAR(1) CHECK (sex IN ('M', 'F')),
    background    JSONB NOT NULL DEFAULT '[]',
    allergies     JSONB NOT NULL DEFAULT '[]',
    last_result   ecg_class,
    last_study_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_patients_doctor ON patients(doctor_id);

CREATE TABLE IF NOT EXISTS studies (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    image_url  TEXT NOT NULL DEFAULT '',
    image_key  TEXT,                       -- clave en el almacén de objetos
    status     study_status NOT NULL DEFAULT 'procesando',
    created_at TIMESTAMPTZ  NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_studies_patient ON studies(patient_id, created_at DESC);

CREATE TABLE IF NOT EXISTS predictions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    study_id        UUID NOT NULL UNIQUE REFERENCES studies(id) ON DELETE CASCADE,
    model_version   TEXT NOT NULL,
    predicted_class ecg_class NOT NULL,
    confidence      JSONB NOT NULL,
    anomalies       JSONB NOT NULL DEFAULT '[]',
    signals         JSONB NOT NULL DEFAULT '{}',
    quality         JSONB NOT NULL DEFAULT '{}',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS validations (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    study_id     UUID NOT NULL UNIQUE REFERENCES studies(id) ON DELETE CASCADE,
    doctor_id    UUID NOT NULL REFERENCES users(id),
    action       validation_action NOT NULL,
    final_class  ecg_class,
    note         TEXT,
    validated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS medications_catalog (
    key          TEXT PRIMARY KEY,
    name         TEXT NOT NULL,
    presentation TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS prescriptions (
    id                   UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id           UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    doctor_id            UUID NOT NULL REFERENCES users(id),
    study_id             UUID REFERENCES studies(id) ON DELETE SET NULL,
    general_instructions TEXT,
    diet_recommendations TEXT,
    status               prescription_status NOT NULL DEFAULT 'draft',
    signed_at            TIMESTAMPTZ,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_prescriptions_patient ON prescriptions(patient_id, created_at DESC);

CREATE TABLE IF NOT EXISTS prescription_items (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    prescription_id UUID NOT NULL REFERENCES prescriptions(id) ON DELETE CASCADE,
    medication_key  TEXT NOT NULL REFERENCES medications_catalog(key),
    dose            TEXT NOT NULL,
    frequency       TEXT NOT NULL,
    route           TEXT NOT NULL,
    duration        TEXT NOT NULL
);

-- Bitácora append-only: sólo INSERT (ver revocación de permisos más abajo).
CREATE TABLE IF NOT EXISTS audit_log (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor      TEXT NOT NULL,
    action     TEXT NOT NULL,
    entity     TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_audit_actor ON audit_log(actor, created_at DESC);

-- ============================================================
-- Ampliación 2026-09: perfil del médico, datos de contacto del paciente,
-- expediente (notas y archivos), horario y citas. Idempotente: se puede aplicar
-- sobre una base creada con la versión anterior del esquema.
-- ============================================================

-- Perfil del médico ("Mi perfil").
ALTER TABLE users ADD COLUMN IF NOT EXISTS phone           TEXT;
ALTER TABLE users ADD COLUMN IF NOT EXISTS emergency_phone TEXT;
ALTER TABLE users ADD COLUMN IF NOT EXISTS specialty       TEXT;
ALTER TABLE users ADD COLUMN IF NOT EXISTS license_number  TEXT;   -- cédula profesional
ALTER TABLE users ADD COLUMN IF NOT EXISTS clinic_address  TEXT;
ALTER TABLE users ADD COLUMN IF NOT EXISTS photo_key       TEXT;   -- clave en el almacén de objetos

-- Datos del paciente. La edad se calcula a partir de birth_date cuando existe.
ALTER TABLE patients ADD COLUMN IF NOT EXISTS birth_date              DATE;
ALTER TABLE patients ADD COLUMN IF NOT EXISTS phone                   TEXT;
ALTER TABLE patients ADD COLUMN IF NOT EXISTS email                   TEXT;
ALTER TABLE patients ADD COLUMN IF NOT EXISTS emergency_contact_name  TEXT;
ALTER TABLE patients ADD COLUMN IF NOT EXISTS emergency_contact_phone TEXT;

-- Notas clínicas: sólo INSERT desde la API (no se editan ni se borran).
CREATE TABLE IF NOT EXISTS clinical_notes (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    doctor_id  UUID NOT NULL REFERENCES users(id),
    body       TEXT NOT NULL CHECK (char_length(body) BETWEEN 1 AND 5000),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_notes_patient ON clinical_notes(patient_id, created_at DESC);

-- Archivos del expediente. El binario vive en Blob Storage; aquí sólo los metadatos.
CREATE TABLE IF NOT EXISTS patient_files (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id   UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    uploaded_by  UUID NOT NULL REFERENCES users(id),
    file_name    TEXT NOT NULL,
    content_type TEXT NOT NULL,
    size_bytes   INT  NOT NULL CHECK (size_bytes >= 0),
    description  TEXT,
    storage_key  TEXT NOT NULL,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_files_patient ON patient_files(patient_id, created_at DESC);

-- Horario semanal del médico, en hora local del consultorio.
CREATE TABLE IF NOT EXISTS doctor_schedule (
    doctor_id    UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    slot_minutes INT   NOT NULL CHECK (slot_minutes IN (15, 20, 30, 45, 60)),
    blocks       JSONB NOT NULL DEFAULT '[]',
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

DO $$ BEGIN
  CREATE TYPE appointment_status AS ENUM ('confirmada', 'cancelada');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

CREATE TABLE IF NOT EXISTS appointments (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    doctor_id  UUID NOT NULL REFERENCES users(id),
    patient_id UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    starts_at  TIMESTAMPTZ NOT NULL,
    ends_at    TIMESTAMPTZ NOT NULL,
    status     appointment_status NOT NULL DEFAULT 'confirmada',
    reason     TEXT,
    created_by user_role NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (ends_at > starts_at)
);
-- Dos citas confirmadas del mismo médico no pueden empezar a la misma hora, ni
-- siquiera si dos pacientes reservan a la vez.
CREATE UNIQUE INDEX IF NOT EXISTS uq_appointments_doctor_slot
    ON appointments(doctor_id, starts_at) WHERE status = 'confirmada';
CREATE INDEX IF NOT EXISTS idx_appointments_doctor  ON appointments(doctor_id, starts_at);
CREATE INDEX IF NOT EXISTS idx_appointments_patient ON appointments(patient_id, starts_at);

-- ============================================================
-- Ampliación 2026-09-13: autenticación en dos pasos (TOTP), activación de las
-- cuentas que da de alta el médico, dispositivos de confianza de la app móvil y
-- ficha de identificación del paciente. Idempotente.
-- ============================================================

-- Secreto del autenticador, cifrado con AES-256-GCM (auth/secretBox.ts).
ALTER TABLE users ADD COLUMN IF NOT EXISTS totp_secret           TEXT;
-- Último paso de 30 s aceptado: un código ya usado no sirve dos veces.
ALTER TABLE users ADD COLUMN IF NOT EXISTS totp_last_step        BIGINT;
-- Cuenta creada por el médico: password_hash = '' hasta que el paciente la activa.
ALTER TABLE users ADD COLUMN IF NOT EXISTS activation_code_hash  TEXT;
ALTER TABLE users ADD COLUMN IF NOT EXISTS activation_expires_at TIMESTAMPTZ;

-- Teléfonos donde el paciente ya pasó el segundo factor. Se guarda el SHA-256
-- del token, nunca el token.
CREATE TABLE IF NOT EXISTS trusted_devices (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash   TEXT NOT NULL UNIQUE,
    name         TEXT,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_used_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_trusted_devices_user ON trusted_devices(user_id);

-- Ficha de identificación y datos clínicos básicos del alta.
ALTER TABLE patients ADD COLUMN IF NOT EXISTS curp                           TEXT;
ALTER TABLE patients ADD COLUMN IF NOT EXISTS blood_type                     TEXT;
ALTER TABLE patients ADD COLUMN IF NOT EXISTS address                        TEXT;
ALTER TABLE patients ADD COLUMN IF NOT EXISTS occupation                     TEXT;
ALTER TABLE patients ADD COLUMN IF NOT EXISTS marital_status                 TEXT;
ALTER TABLE patients ADD COLUMN IF NOT EXISTS emergency_contact_relationship TEXT;
ALTER TABLE patients ADD COLUMN IF NOT EXISTS weight_kg                      NUMERIC(5,1) CHECK (weight_kg > 0 AND weight_kg < 500);
ALTER TABLE patients ADD COLUMN IF NOT EXISTS height_cm                      INT CHECK (height_cm > 20 AND height_cm < 260);
ALTER TABLE patients ADD COLUMN IF NOT EXISTS family_history                 JSONB NOT NULL DEFAULT '[]';
ALTER TABLE patients ADD COLUMN IF NOT EXISTS current_medications            JSONB NOT NULL DEFAULT '[]';

-- ============================================================
-- Ampliación 2026-09-17: administrador, pacientes compartidos entre médicos,
-- categorías de diagnóstico, medicamentos fuera del cuadro básico,
-- notificaciones e imágenes del procesamiento de cada estudio. Idempotente.
-- ============================================================

-- Rol de administrador (panel de alta de médicos).
ALTER TYPE user_role ADD VALUE IF NOT EXISTS 'admin';
ALTER TABLE users ADD COLUMN IF NOT EXISTS active BOOLEAN NOT NULL DEFAULT true;

-- El diagnóstico final puede ser una categoría agregada por los médicos, así que
-- deja de ser el enum de las 4 clases del modelo.
DO $$ BEGIN
  IF (SELECT data_type FROM information_schema.columns
      WHERE table_name = 'validations' AND column_name = 'final_class') <> 'text' THEN
    ALTER TABLE validations ALTER COLUMN final_class TYPE TEXT USING final_class::text;
  END IF;
  IF (SELECT data_type FROM information_schema.columns
      WHERE table_name = 'patients' AND column_name = 'last_result') <> 'text' THEN
    ALTER TABLE patients ALTER COLUMN last_result TYPE TEXT USING last_result::text;
  END IF;
END $$;

CREATE TABLE IF NOT EXISTS diagnosis_categories (
    key        TEXT PRIMARY KEY,
    label      TEXT NOT NULL,
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Acceso compartido. patients.doctor_id sigue siendo el médico principal y también
-- tiene su fila aquí.
CREATE TABLE IF NOT EXISTS patient_doctors (
    patient_id UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    doctor_id  UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (patient_id, doctor_id)
);
CREATE INDEX IF NOT EXISTS idx_patient_doctors_doctor ON patient_doctors(doctor_id);
INSERT INTO patient_doctors (patient_id, doctor_id)
    SELECT id, doctor_id FROM patients WHERE doctor_id IS NOT NULL
    ON CONFLICT DO NOTHING;

-- Medicamento fuera del cuadro básico: clave OTRO y nombre escrito por el médico.
ALTER TABLE prescription_items ADD COLUMN IF NOT EXISTS medication_name TEXT;

CREATE TABLE IF NOT EXISTS notifications (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id    UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type       TEXT NOT NULL,
    title      TEXT NOT NULL,
    body       TEXT NOT NULL,
    link       TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    read_at    TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id, created_at DESC);

-- Imágenes del procesamiento del estudio (claves en el almacén de objetos).
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS visuals JSONB NOT NULL DEFAULT '{}';

-- ============================================================
-- Ampliación 2026-09-18: mensajes entre el paciente y su equipo médico.
-- Un hilo por paciente; escriben el paciente y los médicos con acceso.
-- Idempotente.
-- ============================================================
CREATE TABLE IF NOT EXISTS messages (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id      UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    sender_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    sender_role     TEXT NOT NULL,
    body            TEXT NOT NULL,
    -- Anclaje opcional. ON DELETE SET NULL: si el estudio desaparece, el mensaje
    -- sigue siendo parte de la conversación aunque pierda su referencia.
    study_id        UUID REFERENCES studies(id) ON DELETE SET NULL,
    prescription_id UUID REFERENCES prescriptions(id) ON DELETE SET NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    read_at         TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_messages_patient ON messages(patient_id, created_at);

-- ============================================================
-- Ampliación 2026-09-18 (2): anuncios del administrador (mantenimiento, avisos y
-- mensajes extendidos con imágenes y enlaces). Idempotente.
-- ============================================================
CREATE TABLE IF NOT EXISTS announcements (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    kind       TEXT NOT NULL,
    audience   TEXT NOT NULL,
    title      TEXT NOT NULL,
    summary    TEXT NOT NULL,
    body       TEXT,
    images     JSONB NOT NULL DEFAULT '[]',
    links      JSONB NOT NULL DEFAULT '[]',
    starts_at  TIMESTAMPTZ,
    ends_at    TIMESTAMPTZ,
    created_by TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    recipients INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_announcements_created ON announcements(created_at DESC);

-- ============================================================
-- Ampliación 2026-09-18 (3): distribución de las derivaciones que usó la IA
-- (el médico puede corregirla y volver a analizar) y derivaciones que el médico
-- marca como sitio del hallazgo al validar. Idempotente.
-- ============================================================
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS layout JSONB;
ALTER TABLE validations ADD COLUMN IF NOT EXISTS leads JSONB NOT NULL DEFAULT '[]';

-- ============================================================
-- Ampliación 2026-09-23: mediciones del ECG sobre la foto (FC, PR, QRS, QT/QTc,
-- ejes) y motivo por el que la IA no leyó una foto (se le muestra al médico).
-- Idempotente.
-- ============================================================
ALTER TABLE predictions ADD COLUMN IF NOT EXISTS measurements JSONB;
ALTER TABLE studies ADD COLUMN IF NOT EXISTS ia_error JSONB;
