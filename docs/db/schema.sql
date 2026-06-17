-- ============================================================
-- CardioDetect — Esquema de referencia (PostgreSQL)
-- Congelado en Sprint 0. Las migraciones de Laravel deben
-- implementar este modelo (ver docs/db/ERD.md).
-- Este archivo es REFERENCIA, no la fuente de verdad de prod.
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";  -- gen_random_uuid()

-- ---------- Enums ----------
CREATE TYPE user_role        AS ENUM ('patient', 'doctor');
CREATE TYPE ecg_class        AS ENUM ('MI', 'HB', 'PMI', 'Normal');
CREATE TYPE study_status     AS ENUM ('procesando', 'prediagnosticado', 'validado', 'no_procesado');
CREATE TYPE validation_action AS ENUM ('authorize', 'deny', 'correct');
CREATE TYPE prescription_status AS ENUM ('draft', 'signed');

-- ---------- Usuarios y perfiles ----------
CREATE TABLE users (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role                    user_role   NOT NULL,
    email                   CITEXT      NOT NULL UNIQUE,
    password_hash           TEXT        NOT NULL,
    signature_password_hash TEXT,                 -- solo médicos (firma NOM-024)
    created_at              TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE doctors (
    id                   UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    full_name            TEXT NOT NULL,
    professional_license TEXT NOT NULL,           -- cédula profesional
    specialty            TEXT
);

CREATE TABLE patients (
    id            UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    doctor_id     UUID REFERENCES doctors(id) ON DELETE SET NULL,  -- RBAC
    full_name     TEXT NOT NULL,
    record_number TEXT NOT NULL UNIQUE,           -- EXP-000000
    age           INT  CHECK (age >= 0 AND age < 150),
    sex           CHAR(1) CHECK (sex IN ('M', 'F')),
    background    JSONB NOT NULL DEFAULT '[]',
    allergies     JSONB NOT NULL DEFAULT '[]'
);
CREATE INDEX idx_patients_doctor ON patients(doctor_id);

-- ---------- Estudios e inferencia ----------
CREATE TABLE studies (
    id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id     UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    image_blob_url TEXT NOT NULL,
    status         study_status NOT NULL DEFAULT 'procesando',
    created_at     TIMESTAMPTZ  NOT NULL DEFAULT now()
);
CREATE INDEX idx_studies_patient ON studies(patient_id, created_at DESC);

CREATE TABLE predictions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    study_id        UUID NOT NULL UNIQUE REFERENCES studies(id) ON DELETE CASCADE,
    model_version   TEXT NOT NULL,
    predicted_class ecg_class NOT NULL,
    confidence      JSONB NOT NULL,               -- {"MI":0.88,...}
    anomalies       JSONB NOT NULL DEFAULT '[]',  -- [{lead,label,bbox}]
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE validations (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    study_id     UUID NOT NULL UNIQUE REFERENCES studies(id) ON DELETE CASCADE,
    doctor_id    UUID NOT NULL REFERENCES doctors(id),
    action       validation_action NOT NULL,
    final_class  ecg_class,                       -- requerido si action = correct/authorize
    note         TEXT,
    validated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------- Catálogo y recetas (NOM-024) ----------
CREATE TABLE medications_catalog (
    key          TEXT PRIMARY KEY,                -- clave oficial del Cuadro Básico
    name         TEXT NOT NULL,
    presentation TEXT NOT NULL
);

CREATE TABLE prescriptions (
    id                   UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id           UUID NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    doctor_id            UUID NOT NULL REFERENCES doctors(id),
    study_id             UUID REFERENCES studies(id) ON DELETE SET NULL,
    general_instructions TEXT,
    diet_recommendations TEXT,
    status               prescription_status NOT NULL DEFAULT 'draft',
    signed_at            TIMESTAMPTZ,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_prescriptions_patient ON prescriptions(patient_id, created_at DESC);

CREATE TABLE prescription_items (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    prescription_id UUID NOT NULL REFERENCES prescriptions(id) ON DELETE CASCADE,
    medication_key  TEXT NOT NULL REFERENCES medications_catalog(key),  -- sin texto libre
    dose            TEXT NOT NULL,
    frequency       TEXT NOT NULL,
    route           TEXT NOT NULL,
    duration        TEXT NOT NULL
);

-- ---------- Bitácora de auditoría (append-only) ----------
CREATE TABLE audit_log (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_id   UUID REFERENCES users(id),
    action     TEXT NOT NULL,                     -- login, validate, sign_prescription, view_record...
    entity     TEXT,
    entity_id  UUID,
    ip         INET,
    metadata   JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_audit_actor ON audit_log(actor_id, created_at DESC);

-- NOTA: 'CITEXT' requiere CREATE EXTENSION IF NOT EXISTS citext;
