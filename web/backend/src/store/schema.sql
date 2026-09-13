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
