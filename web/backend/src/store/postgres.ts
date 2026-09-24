// Persistencia en PostgreSQL. Implementa la misma interfaz que MemoryStore.
// Se activa cuando existe DATABASE_URL; aplica el esquema al arrancar
// (idempotente) y siembra el catálogo y los usuarios de demostración si la base
// está vacía.
import { readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { randomUUID } from "node:crypto";
import pg from "pg";
import { config } from "../config.js";
import { hashPassword } from "../auth/password.js";
import { defaultSchedule } from "../services/schedule.js";
import type { Store } from "./store.js";
import type {
  UserAuth, Patient, PatientUpdate, Study, Prediction, Validation, IaRejection,
  Medication, Prescription, AuditEntry, EcgClass, StudyStatus,
  DoctorProfile, DoctorProfileUpdate, ClinicalNote, PatientFile,
  DoctorSchedule, Appointment, TrustedDevice,
  DiagnosisCategory, PatientDoctor, DoctorSummary, AppNotification, Message, Announcement,
} from "../types.js";
import { OTHER_MEDICATION_KEY } from "../types.js";
import { BUILTIN_CATEGORIES } from "../services/categories.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));

// DATE llega como texto AAAA-MM-DD. Si pg lo convirtiera a Date, la zona horaria
// del servidor podría mover la fecha de nacimiento un día.
pg.types.setTypeParser(1082, (value: string) => value);

const iso = (v: unknown) => new Date(v as string).toISOString();

// --- mapeo fila -> dominio -------------------------------------------------
const toUser = (r: any): UserAuth => ({
  id: r.id, role: r.role, full_name: r.full_name, email: r.email,
  passwordHash: r.password_hash, signatureHash: r.signature_password_hash ?? "",
  totpSecret: r.totp_secret ?? null,
  // BIGINT llega como texto.
  totpLastStep: r.totp_last_step == null ? null : Number(r.totp_last_step),
  activationCodeHash: r.activation_code_hash ?? null,
  activationExpiresAt: r.activation_expires_at ? iso(r.activation_expires_at) : null,
  active: r.active !== false,
});

const toNotification = (r: any): AppNotification => ({
  id: r.id, user_id: r.user_id, type: r.type, title: r.title, body: r.body,
  link: r.link ?? null, created_at: iso(r.created_at), read_at: r.read_at ? iso(r.read_at) : null,
});

const toAnnouncement = (r: any): Announcement => ({
  id: r.id, kind: r.kind, audience: r.audience, title: r.title, summary: r.summary,
  body: r.body ?? null, images: r.images ?? [], links: r.links ?? [],
  starts_at: r.starts_at ? iso(r.starts_at) : null, ends_at: r.ends_at ? iso(r.ends_at) : null,
  created_by: r.created_by, created_at: iso(r.created_at), recipients: r.recipients ?? 0,
});

const toMessage = (r: any): Message => ({
  id: r.id, patient_id: r.patient_id, sender_id: r.sender_id, sender_role: r.sender_role,
  body: r.body, study_id: r.study_id ?? null, prescription_id: r.prescription_id ?? null,
  created_at: iso(r.created_at), read_at: r.read_at ? iso(r.read_at) : null,
});

const toDevice = (r: any): TrustedDevice => ({
  id: r.id, user_id: r.user_id, token_hash: r.token_hash, name: r.name ?? null,
  created_at: iso(r.created_at), last_used_at: iso(r.last_used_at),
});

async function insertUser(db: pg.PoolClient, u: UserAuth) {
  await db.query(
    `INSERT INTO users (id, role, full_name, email, password_hash, signature_password_hash,
         totp_secret, totp_last_step, activation_code_hash, activation_expires_at, active)
     VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)`,
    [u.id, u.role, u.full_name, u.email, u.passwordHash, u.signatureHash || null,
     u.totpSecret, u.totpLastStep, u.activationCodeHash, u.activationExpiresAt, u.active !== false]);
}

const toDoctorProfile = (r: any): DoctorProfile => ({
  user_id: r.id, full_name: r.full_name, email: r.email,
  phone: r.phone ?? null, emergency_phone: r.emergency_phone ?? null,
  specialty: r.specialty ?? null, license_number: r.license_number ?? null,
  clinic_address: r.clinic_address ?? null, photo_key: r.photo_key ?? null,
});

const toPatient = (r: any): Patient => ({
  id: r.id, doctor_id: r.doctor_id, user_id: r.user_id ?? undefined,
  full_name: r.full_name, record_number: r.record_number,
  age: r.age, sex: r.sex,
  birth_date: r.birth_date ?? null, phone: r.phone ?? null, email: r.email ?? null,
  emergency_contact_name: r.emergency_contact_name ?? null,
  emergency_contact_relationship: r.emergency_contact_relationship ?? null,
  emergency_contact_phone: r.emergency_contact_phone ?? null,
  curp: r.curp ?? null, blood_type: r.blood_type ?? null, address: r.address ?? null,
  occupation: r.occupation ?? null, marital_status: r.marital_status ?? null,
  // NUMERIC llega como texto.
  weight_kg: r.weight_kg == null ? null : Number(r.weight_kg),
  height_cm: r.height_cm ?? null,
  last_study_at: r.last_study_at ? iso(r.last_study_at) : null,
  last_result: r.last_result ?? undefined,
  background: r.background ?? [], allergies: r.allergies ?? [],
  family_history: r.family_history ?? [], current_medications: r.current_medications ?? [],
});

const toNote = (r: any): ClinicalNote => ({
  id: r.id, patient_id: r.patient_id, doctor_id: r.doctor_id,
  doctor_name: r.doctor_name ?? undefined, body: r.body, created_at: iso(r.created_at),
});

const toFile = (r: any): PatientFile => ({
  id: r.id, patient_id: r.patient_id, uploaded_by: r.uploaded_by,
  uploaded_by_name: r.uploaded_by_name ?? undefined, file_name: r.file_name,
  content_type: r.content_type, size_bytes: r.size_bytes, description: r.description ?? null,
  storage_key: r.storage_key, created_at: iso(r.created_at),
});

const toAppointment = (r: any): Appointment => ({
  id: r.id, doctor_id: r.doctor_id, patient_id: r.patient_id,
  patient_name: r.patient_name ?? undefined,
  starts_at: iso(r.starts_at), ends_at: iso(r.ends_at), status: r.status,
  reason: r.reason ?? null, created_by: r.created_by, created_at: iso(r.created_at),
});

function toStudy(r: any): Study {
  const study: Study = {
    id: r.id, patient_id: r.patient_id,
    image_url: r.image_url ?? "", image_key: r.image_key ?? null,
    status: r.status, created_at: iso(r.created_at),
    prediction: null, validation: null, ia_error: r.ia_error ?? null,
  };
  if (r.model_version) {
    study.prediction = {
      model_version: r.model_version, predicted_class: r.predicted_class,
      confidence: r.confidence, anomalies: r.anomalies ?? [],
      signals: r.signals ?? {}, quality: r.quality ?? undefined,
      visuals: r.visuals ?? {}, layout: r.layout ?? null, measurements: r.measurements ?? null,
    } as Prediction;
  }
  if (r.validation_action) {
    study.validation = {
      id: r.validation_id, doctor_id: r.validation_doctor_id,
      action: r.validation_action, final_class: r.final_class,
      note: r.note ?? undefined,
      leads: r.leads ?? [],
      validated_at: iso(r.validated_at),
    };
  }
  return study;
}

// Consulta reutilizada: estudio + su predicción y validación.
const STUDY_SELECT = `
  SELECT s.*,
         p.model_version, p.predicted_class, p.confidence, p.anomalies, p.signals, p.quality, p.visuals, p.layout,
         p.measurements,
         v.id AS validation_id, v.doctor_id AS validation_doctor_id,
         v.action AS validation_action, v.final_class, v.note, v.leads, v.validated_at
  FROM studies s
  LEFT JOIN predictions p ON p.study_id = s.id
  LEFT JOIN validations v ON v.study_id = s.id`;

const APPOINTMENT_SELECT = `
  SELECT a.*, p.full_name AS patient_name
  FROM appointments a
  JOIN patients p ON p.id = a.patient_id`;

const PATIENT_COLUMNS = [
  "full_name", "sex", "birth_date", "phone", "email",
  "emergency_contact_name", "emergency_contact_relationship", "emergency_contact_phone",
  "curp", "blood_type", "address", "occupation", "marital_status", "weight_kg", "height_cm",
  "background", "family_history", "allergies", "current_medications", "age",
] as const;
const JSON_COLUMNS = new Set(["background", "family_history", "allergies", "current_medications"]);

const DOCTOR_COLUMNS = [
  "full_name", "email", "phone", "emergency_phone", "specialty",
  "license_number", "clinic_address", "photo_key",
] as const;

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

export class PostgresStore implements Store {
  private pool: pg.Pool;

  constructor(connectionString: string) {
    this.pool = new pg.Pool({
      connectionString,
      // Azure PostgreSQL exige TLS; en local (docker-compose) no.
      ssl: /\bsslmode=require\b/.test(connectionString) ? { rejectUnauthorized: false } : undefined,
      max: 10,
    });
  }

  async init(): Promise<void> {
    const ddl = await readFile(path.join(HERE, "schema.sql"), "utf8");
    await this.pool.query(ddl);
    await this.seedIfEmpty();
  }

  async close(): Promise<void> {
    await this.pool.end();
  }

  // ---- usuarios ----
  async findUserByEmail(email: string) {
    const { rows } = await this.pool.query("SELECT * FROM users WHERE email = $1", [email]);
    return rows[0] ? toUser(rows[0]) : undefined;
  }
  async findUserById(id: string) {
    const { rows } = await this.pool.query("SELECT * FROM users WHERE id = $1", [id]);
    return rows[0] ? toUser(rows[0]) : undefined;
  }
  async createUser(u: UserAuth) {
    const client = await this.pool.connect();
    try {
      await insertUser(client, u);
    } finally {
      client.release();
    }
  }
  async setUserActive(userId: string, active: boolean) {
    await this.pool.query("UPDATE users SET active = $2 WHERE id = $1", [userId, active]);
  }
  async setUserPassword(userId: string, passwordHash: string) {
    await this.pool.query("UPDATE users SET password_hash = $2 WHERE id = $1", [userId, passwordHash]);
  }
  async setSignaturePassword(userId: string, signatureHash: string) {
    await this.pool.query("UPDATE users SET signature_password_hash = $2 WHERE id = $1", [userId, signatureHash]);
  }
  async resetTotp(userId: string) {
    await this.pool.query("UPDATE users SET totp_secret = NULL, totp_last_step = NULL WHERE id = $1", [userId]);
    await this.pool.query("DELETE FROM trusted_devices WHERE user_id = $1", [userId]);
  }
  async listDoctors(): Promise<DoctorSummary[]> {
    const { rows } = await this.pool.query(
      `SELECT u.*,
              (SELECT COUNT(*)::int FROM patients p WHERE p.doctor_id = u.id) AS principal_patients,
              (SELECT COUNT(*)::int FROM patient_doctors pd JOIN patients p ON p.id = pd.patient_id
                WHERE pd.doctor_id = u.id AND p.doctor_id <> u.id) AS shared_patients
       FROM users u WHERE u.role = 'doctor' ORDER BY u.full_name`);
    return rows.map((r) => ({
      id: r.id, full_name: r.full_name, email: r.email, specialty: r.specialty ?? null,
      license_number: r.license_number ?? null, phone: r.phone ?? null, active: r.active !== false,
      has_authenticator: Boolean(r.totp_secret), principal_patients: r.principal_patients,
      shared_patients: r.shared_patients,
    }));
  }

  // ---- segundo factor, activación y dispositivos ----
  // Las condiciones van en el WHERE para que dos peticiones simultáneas no
  // puedan, por ejemplo, reutilizar el mismo código.
  async enrollTotp(userId: string, sealedSecret: string, step: number) {
    const { rowCount } = await this.pool.query(
      "UPDATE users SET totp_secret = $2, totp_last_step = $3 WHERE id = $1 AND totp_secret IS NULL",
      [userId, sealedSecret, step]);
    return (rowCount ?? 0) > 0;
  }
  async consumeTotpStep(userId: string, step: number) {
    const { rowCount } = await this.pool.query(
      `UPDATE users SET totp_last_step = $2
       WHERE id = $1 AND (totp_last_step IS NULL OR totp_last_step < $2)`, [userId, step]);
    return (rowCount ?? 0) > 0;
  }
  async activateAccount(userId: string, passwordHash: string, sealedSecret: string, step: number) {
    const { rowCount } = await this.pool.query(
      `UPDATE users SET password_hash = $2, totp_secret = $3, totp_last_step = $4,
           activation_code_hash = NULL, activation_expires_at = NULL
       WHERE id = $1 AND password_hash = '' AND activation_code_hash IS NOT NULL`,
      [userId, passwordHash, sealedSecret, step]);
    return (rowCount ?? 0) > 0;
  }
  async setActivationCode(userId: string, codeHash: string, expiresAt: string) {
    await this.pool.query(
      `UPDATE users SET activation_code_hash = $2, activation_expires_at = $3
       WHERE id = $1 AND password_hash = ''`, [userId, codeHash, expiresAt]);
  }
  async addTrustedDevice(d: TrustedDevice) {
    await this.pool.query(
      `INSERT INTO trusted_devices (id, user_id, token_hash, name, created_at, last_used_at)
       VALUES ($1, $2, $3, $4, $5, $6)`,
      [d.id, d.user_id, d.token_hash, d.name, d.created_at, d.last_used_at]);
  }
  async findTrustedDevice(userId: string, tokenHash: string) {
    const { rows } = await this.pool.query(
      "SELECT * FROM trusted_devices WHERE user_id = $1 AND token_hash = $2", [userId, tokenHash]);
    return rows[0] ? toDevice(rows[0]) : undefined;
  }
  async touchTrustedDevice(id: string, at: string) {
    await this.pool.query("UPDATE trusted_devices SET last_used_at = $2 WHERE id = $1", [id, at]);
  }

  // ---- perfil del médico ----
  async findDoctorProfile(userId: string) {
    const { rows } = await this.pool.query(
      "SELECT * FROM users WHERE id = $1 AND role = 'doctor'", [userId]);
    return rows[0] ? toDoctorProfile(rows[0]) : undefined;
  }
  async updateDoctorProfile(userId: string, patch: DoctorProfileUpdate) {
    const values: unknown[] = [userId];
    const sets = buildSet(DOCTOR_COLUMNS, patch, values);
    if (sets.length === 0) return this.findDoctorProfile(userId);
    const { rows } = await this.pool.query(
      `UPDATE users SET ${sets.join(", ")} WHERE id = $1 AND role = 'doctor' RETURNING *`, values);
    return rows[0] ? toDoctorProfile(rows[0]) : undefined;
  }

  // ---- pacientes ----
  async patientsOf(doctorId: string) {
    const { rows } = await this.pool.query(
      `SELECT * FROM patients p
       WHERE p.doctor_id = $1
          OR EXISTS (SELECT 1 FROM patient_doctors pd WHERE pd.patient_id = p.id AND pd.doctor_id = $1)
       ORDER BY p.full_name`, [doctorId]);
    return rows.map(toPatient);
  }
  async allPatients() {
    const { rows } = await this.pool.query("SELECT * FROM patients ORDER BY full_name");
    return rows.map(toPatient);
  }
  async doctorsOfPatient(patientId: string): Promise<PatientDoctor[]> {
    const { rows } = await this.pool.query(
      `SELECT u.id AS doctor_id, u.full_name, (p.doctor_id = u.id) AS is_principal
       FROM patients p
       JOIN users u ON u.id = p.doctor_id
          OR u.id IN (SELECT doctor_id FROM patient_doctors WHERE patient_id = p.id)
       WHERE p.id = $1
       ORDER BY is_principal DESC, u.full_name`, [patientId]);
    return rows.map((r) => ({ doctor_id: r.doctor_id, full_name: r.full_name, is_principal: r.is_principal }));
  }
  async canAccessPatient(patientId: string, doctorId: string) {
    const { rowCount } = await this.pool.query(
      `SELECT 1 FROM patients p WHERE p.id = $1 AND (p.doctor_id = $2
          OR EXISTS (SELECT 1 FROM patient_doctors pd WHERE pd.patient_id = p.id AND pd.doctor_id = $2))`,
      [patientId, doctorId]);
    return (rowCount ?? 0) > 0;
  }
  async sharePatient(patientId: string, doctorId: string) {
    await this.pool.query(
      "INSERT INTO patient_doctors (patient_id, doctor_id) VALUES ($1, $2) ON CONFLICT DO NOTHING",
      [patientId, doctorId]);
  }
  async unsharePatient(patientId: string, doctorId: string) {
    const { rowCount } = await this.pool.query(
      `DELETE FROM patient_doctors pd USING patients p
       WHERE pd.patient_id = $1 AND pd.doctor_id = $2 AND p.id = pd.patient_id AND p.doctor_id <> $2`,
      [patientId, doctorId]);
    return (rowCount ?? 0) > 0;
  }
  async setPrincipalDoctor(patientId: string, doctorId: string) {
    const client = await this.pool.connect();
    try {
      await client.query("BEGIN");
      await client.query(
        `INSERT INTO patient_doctors (patient_id, doctor_id)
         SELECT id, doctor_id FROM patients WHERE id = $1 AND doctor_id IS NOT NULL
         ON CONFLICT DO NOTHING`, [patientId]);
      await client.query(
        "INSERT INTO patient_doctors (patient_id, doctor_id) VALUES ($1, $2) ON CONFLICT DO NOTHING",
        [patientId, doctorId]);
      await client.query("UPDATE patients SET doctor_id = $2 WHERE id = $1", [patientId, doctorId]);
      await client.query("COMMIT");
    } catch (e) {
      await client.query("ROLLBACK");
      throw e;
    } finally {
      client.release();
    }
  }
  async findPatient(id: string) {
    const { rows } = await this.pool.query("SELECT * FROM patients WHERE id = $1", [id]);
    return rows[0] ? toPatient(rows[0]) : undefined;
  }
  async patientByUser(userId: string) {
    const { rows } = await this.pool.query("SELECT * FROM patients WHERE user_id = $1", [userId]);
    return rows[0] ? toPatient(rows[0]) : undefined;
  }
  async createPatient(p: Omit<Patient, "record_number">, account: UserAuth | null) {
    const client = await this.pool.connect();
    try {
      await client.query("BEGIN");
      // Serializa la numeración: dos altas simultáneas no reciben el mismo expediente.
      await client.query("SELECT pg_advisory_xact_lock(hashtext('patients.record_number'))");
      if (account) await insertUser(client, account);
      const { rows: [seq] } = await client.query(
        `SELECT COALESCE(MAX(NULLIF(regexp_replace(record_number, '\\D', '', 'g'), '')::bigint), 1000) + 1 AS next
         FROM patients`);
      const recordNumber = `EXP-${String(seq.next).padStart(6, "0")}`;
      const values = [
        p.id, p.doctor_id, account?.id ?? p.user_id ?? null, p.full_name, recordNumber, p.age, p.sex,
        JSON.stringify(p.background), JSON.stringify(p.allergies), p.birth_date, p.phone, p.email,
        p.emergency_contact_name, p.emergency_contact_relationship, p.emergency_contact_phone,
        p.curp, p.blood_type, p.address, p.occupation, p.marital_status, p.weight_kg, p.height_cm,
        JSON.stringify(p.family_history), JSON.stringify(p.current_medications),
      ];
      const { rows } = await client.query(
        `INSERT INTO patients (id, doctor_id, user_id, full_name, record_number, age, sex,
             background, allergies, birth_date, phone, email,
             emergency_contact_name, emergency_contact_relationship, emergency_contact_phone,
             curp, blood_type, address, occupation, marital_status, weight_kg, height_cm,
             family_history, current_medications)
         VALUES (${values.map((_, i) => `$${i + 1}`).join(", ")})
         RETURNING *`, values);
      await client.query(
        "INSERT INTO patient_doctors (patient_id, doctor_id) VALUES ($1, $2) ON CONFLICT DO NOTHING",
        [p.id, p.doctor_id]);
      await client.query("COMMIT");
      return toPatient(rows[0]);
    } catch (e) {
      await client.query("ROLLBACK");
      throw e;
    } finally {
      client.release();
    }
  }
  async linkPatientAccount(patientId: string, account: UserAuth) {
    const client = await this.pool.connect();
    try {
      await client.query("BEGIN");
      await insertUser(client, account);
      const { rowCount } = await client.query(
        "UPDATE patients SET user_id = $2 WHERE id = $1 AND user_id IS NULL", [patientId, account.id]);
      if (!rowCount) throw new Error("El paciente ya tiene una cuenta vinculada.");
      await client.query("COMMIT");
    } catch (e) {
      await client.query("ROLLBACK");
      throw e;
    } finally {
      client.release();
    }
  }
  async updatePatient(id: string, patch: PatientUpdate) {
    const values: unknown[] = [id];
    const sets = buildSet(PATIENT_COLUMNS, patch, values);
    if (sets.length === 0) return this.findPatient(id);
    const { rows } = await this.pool.query(
      `UPDATE patients SET ${sets.join(", ")} WHERE id = $1 RETURNING *`, values);
    return rows[0] ? toPatient(rows[0]) : undefined;
  }
  async updatePatientLastResult(patientId: string, cls: string, at: string) {
    await this.pool.query(
      "UPDATE patients SET last_result = $2, last_study_at = $3 WHERE id = $1",
      [patientId, cls, at]);
  }

  // ---- expediente: notas y archivos ----
  async createNote(note: ClinicalNote) {
    await this.pool.query(
      `INSERT INTO clinical_notes (id, patient_id, doctor_id, body, created_at)
       VALUES ($1, $2, $3, $4, $5)`,
      [note.id, note.patient_id, note.doctor_id, note.body, note.created_at]);
  }
  async notesOf(patientId: string) {
    const { rows } = await this.pool.query(
      `SELECT n.*, u.full_name AS doctor_name
       FROM clinical_notes n JOIN users u ON u.id = n.doctor_id
       WHERE n.patient_id = $1 ORDER BY n.created_at DESC`, [patientId]);
    return rows.map(toNote);
  }
  async createPatientFile(f: PatientFile) {
    await this.pool.query(
      `INSERT INTO patient_files (id, patient_id, uploaded_by, file_name, content_type,
           size_bytes, description, storage_key, created_at)
       VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)`,
      [f.id, f.patient_id, f.uploaded_by, f.file_name, f.content_type,
       f.size_bytes, f.description, f.storage_key, f.created_at]);
  }
  async filesOf(patientId: string) {
    const { rows } = await this.pool.query(
      `SELECT f.*, u.full_name AS uploaded_by_name
       FROM patient_files f JOIN users u ON u.id = f.uploaded_by
       WHERE f.patient_id = $1 ORDER BY f.created_at DESC`, [patientId]);
    return rows.map(toFile);
  }
  async findPatientFile(id: string) {
    const { rows } = await this.pool.query(
      `SELECT f.*, u.full_name AS uploaded_by_name
       FROM patient_files f JOIN users u ON u.id = f.uploaded_by WHERE f.id = $1`, [id]);
    return rows[0] ? toFile(rows[0]) : undefined;
  }

  // ---- estudios ----
  async createStudy(study: Study) {
    await this.pool.query(
      `INSERT INTO studies (id, patient_id, image_url, image_key, status, created_at)
       VALUES ($1, $2, $3, $4, $5, $6)`,
      [study.id, study.patient_id, study.image_url, study.image_key ?? null,
       study.status, study.created_at]);
  }

  async findStudy(id: string) {
    const { rows } = await this.pool.query(`${STUDY_SELECT} WHERE s.id = $1`, [id]);
    return rows[0] ? toStudy(rows[0]) : undefined;
  }

  async studiesOf(patientId: string) {
    const { rows } = await this.pool.query(
      `${STUDY_SELECT} WHERE s.patient_id = $1 ORDER BY s.created_at DESC`, [patientId]);
    return rows.map(toStudy);
  }

  async setStudyPrediction(studyId: string, prediction: Prediction | null, status: StudyStatus) {
    const client = await this.pool.connect();
    try {
      await client.query("BEGIN");
      await client.query("UPDATE studies SET status = $2 WHERE id = $1", [studyId, status]);
      if (prediction) {
        await client.query(
          `INSERT INTO predictions (study_id, model_version, predicted_class, confidence, anomalies, signals, quality, visuals, layout, measurements)
           VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
           ON CONFLICT (study_id) DO UPDATE SET
             model_version = EXCLUDED.model_version,
             predicted_class = EXCLUDED.predicted_class,
             confidence = EXCLUDED.confidence,
             anomalies = EXCLUDED.anomalies,
             signals = EXCLUDED.signals,
             quality = EXCLUDED.quality,
             visuals = EXCLUDED.visuals,
             layout = EXCLUDED.layout,
             measurements = EXCLUDED.measurements`,
          [studyId, prediction.model_version, prediction.predicted_class,
           JSON.stringify(prediction.confidence), JSON.stringify(prediction.anomalies ?? []),
           JSON.stringify(prediction.signals ?? {}), JSON.stringify(prediction.quality ?? {}),
           JSON.stringify(prediction.visuals ?? {}),
           prediction.layout ? JSON.stringify(prediction.layout) : null,
           prediction.measurements ? JSON.stringify(prediction.measurements) : null]);
      }
      await client.query("COMMIT");
    } catch (e) {
      await client.query("ROLLBACK");
      throw e;
    } finally {
      client.release();
    }
  }

  async setStudyIaError(studyId: string, error: IaRejection | null) {
    await this.pool.query("UPDATE studies SET ia_error = $2 WHERE id = $1",
      [studyId, error ? JSON.stringify(error) : null]);
  }

  async setStudyValidation(studyId: string, v: Validation) {
    const client = await this.pool.connect();
    try {
      await client.query("BEGIN");
      await client.query(
        `INSERT INTO validations (id, study_id, doctor_id, action, final_class, note, leads, validated_at)
         VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
         ON CONFLICT (study_id) DO UPDATE SET
           doctor_id = EXCLUDED.doctor_id, action = EXCLUDED.action,
           final_class = EXCLUDED.final_class, note = EXCLUDED.note, leads = EXCLUDED.leads,
           validated_at = EXCLUDED.validated_at`,
        [v.id, studyId, v.doctor_id, v.action, v.final_class, v.note ?? null,
         JSON.stringify(v.leads ?? []), v.validated_at]);
      await client.query("UPDATE studies SET status = 'validado' WHERE id = $1", [studyId]);
      await client.query("COMMIT");
    } catch (e) {
      await client.query("ROLLBACK");
      throw e;
    } finally {
      client.release();
    }
  }

  async deleteStudy(id: string) {
    const client = await this.pool.connect();
    try {
      await client.query("BEGIN");
      // Predicción y validación caen por ON DELETE CASCADE; recetas y mensajes, por SET NULL.
      const { rows } = await client.query(
        "DELETE FROM studies WHERE id = $1 RETURNING patient_id, created_at", [id]);
      if (rows[0]) {
        await client.query("DELETE FROM notifications WHERE link = ANY($1)",
          [[`/estudios/${id}`, `app:study:${id}`]]);
        // Sin estudios con resultado, la subconsulta no devuelve filas y ambos quedan en NULL.
        await client.query(
          `UPDATE patients SET (last_result, last_study_at) = (
             SELECT COALESCE(v.final_class::text, pr.predicted_class::text), s.created_at
             FROM studies s
             LEFT JOIN predictions pr ON pr.study_id = s.id
             LEFT JOIN validations v ON v.study_id = s.id
             WHERE s.patient_id = $1 AND (pr.study_id IS NOT NULL OR v.study_id IS NOT NULL)
             ORDER BY s.created_at DESC LIMIT 1)
           WHERE id = $1 AND last_study_at = $2`,
          [rows[0].patient_id, rows[0].created_at]);
      }
      await client.query("COMMIT");
    } catch (e) {
      await client.query("ROLLBACK");
      throw e;
    } finally {
      client.release();
    }
  }

  async pendingStudies(limit = 100) {
    const { rows } = await this.pool.query(
      `${STUDY_SELECT} WHERE s.status <> 'validado' ORDER BY s.created_at DESC LIMIT $1`, [limit]);
    return rows.map(toStudy);
  }

  // ---- catálogo ----
  async medications(): Promise<Medication[]> {
    const { rows } = await this.pool.query("SELECT * FROM medications_catalog ORDER BY name");
    return rows.map((r) => ({ key: r.key, name: r.name, presentation: r.presentation }));
  }
  async hasMedication(key: string) {
    const { rowCount } = await this.pool.query(
      "SELECT 1 FROM medications_catalog WHERE key = $1", [key]);
    return (rowCount ?? 0) > 0;
  }
  async categories(): Promise<DiagnosisCategory[]> {
    const { rows } = await this.pool.query("SELECT * FROM diagnosis_categories ORDER BY label");
    return [...BUILTIN_CATEGORIES, ...rows.map((r) => ({
      key: r.key, label: r.label, builtin: false, created_at: iso(r.created_at),
    }))];
  }
  async createCategory(category: DiagnosisCategory, createdBy: string) {
    if (BUILTIN_CATEGORIES.some((c) => c.key.toLowerCase() === category.key.toLowerCase())) return false;
    const { rowCount } = await this.pool.query(
      `INSERT INTO diagnosis_categories (key, label, created_by) VALUES ($1, $2, $3)
       ON CONFLICT (key) DO NOTHING`, [category.key, category.label, createdBy]);
    return (rowCount ?? 0) > 0;
  }

  // ---- recetas ----
  async createPrescription(rx: Prescription) {
    const client = await this.pool.connect();
    try {
      await client.query("BEGIN");
      await client.query(
        `INSERT INTO prescriptions (id, patient_id, doctor_id, study_id,
             general_instructions, diet_recommendations, status, signed_at, created_at)
         VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)`,
        [rx.id, rx.patient_id, rx.doctor_id, rx.study_id ?? null,
         rx.general_instructions ?? null, rx.diet_recommendations ?? null,
         rx.status, rx.signed_at, rx.created_at]);
      for (const it of rx.items) {
        await client.query(
          `INSERT INTO prescription_items (prescription_id, medication_key, medication_name, dose, frequency, route, duration)
           VALUES ($1, $2, $3, $4, $5, $6, $7)`,
          [rx.id, it.medication_key, it.medication_name ?? null, it.dose, it.frequency, it.route, it.duration]);
      }
      await client.query("COMMIT");
    } catch (e) {
      await client.query("ROLLBACK");
      throw e;
    } finally {
      client.release();
    }
  }

  private async hydratePrescriptions(rows: any[]): Promise<Prescription[]> {
    if (rows.length === 0) return [];
    const ids = rows.map((r) => r.id);
    const { rows: items } = await this.pool.query(
      "SELECT * FROM prescription_items WHERE prescription_id = ANY($1::uuid[])", [ids]);
    return rows.map((r) => ({
      id: r.id, doctor_id: r.doctor_id, patient_id: r.patient_id,
      study_id: r.study_id ?? null,
      general_instructions: r.general_instructions ?? undefined,
      diet_recommendations: r.diet_recommendations ?? undefined,
      items: items.filter((i) => i.prescription_id === r.id).map((i) => ({
        medication_key: i.medication_key, medication_name: i.medication_name ?? undefined,
        dose: i.dose, frequency: i.frequency,
        route: i.route, duration: i.duration,
      })),
      status: r.status,
      signed_at: r.signed_at ? iso(r.signed_at) : null,
      created_at: iso(r.created_at),
    }));
  }

  async findPrescription(id: string) {
    const { rows } = await this.pool.query("SELECT * FROM prescriptions WHERE id = $1", [id]);
    return (await this.hydratePrescriptions(rows))[0];
  }

  async prescriptionsOf(patientId: string) {
    const { rows } = await this.pool.query(
      "SELECT * FROM prescriptions WHERE patient_id = $1 ORDER BY created_at DESC", [patientId]);
    return this.hydratePrescriptions(rows);
  }

  async markPrescriptionSigned(id: string, signedAt: string) {
    await this.pool.query(
      "UPDATE prescriptions SET status = 'signed', signed_at = $2 WHERE id = $1", [id, signedAt]);
  }

  // ---- horario y citas ----
  async scheduleOf(doctorId: string): Promise<DoctorSchedule> {
    const { rows } = await this.pool.query("SELECT * FROM doctor_schedule WHERE doctor_id = $1", [doctorId]);
    if (!rows[0]) return defaultSchedule(doctorId);
    return { doctor_id: doctorId, slot_minutes: rows[0].slot_minutes, blocks: rows[0].blocks ?? [] };
  }
  async setSchedule(s: DoctorSchedule) {
    await this.pool.query(
      `INSERT INTO doctor_schedule (doctor_id, slot_minutes, blocks, updated_at)
       VALUES ($1, $2, $3, now())
       ON CONFLICT (doctor_id) DO UPDATE SET
         slot_minutes = EXCLUDED.slot_minutes, blocks = EXCLUDED.blocks, updated_at = now()`,
      [s.doctor_id, s.slot_minutes, JSON.stringify(s.blocks)]);
  }
  async createAppointment(a: Appointment) {
    try {
      await this.pool.query(
        `INSERT INTO appointments (id, doctor_id, patient_id, starts_at, ends_at, status, reason, created_by, created_at)
         VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)`,
        [a.id, a.doctor_id, a.patient_id, a.starts_at, a.ends_at, a.status, a.reason, a.created_by, a.created_at]);
      return true;
    } catch (e) {
      // uq_appointments_doctor_slot: otra cita confirmada ganó la carrera.
      if ((e as { code?: string }).code === "23505") return false;
      throw e;
    }
  }
  async appointmentsOfDoctor(doctorId: string, fromIso: string, toIso: string) {
    const { rows } = await this.pool.query(
      `${APPOINTMENT_SELECT}
       WHERE a.doctor_id = $1 AND a.starts_at < $3 AND a.ends_at > $2
       ORDER BY a.starts_at`, [doctorId, fromIso, toIso]);
    return rows.map(toAppointment);
  }
  async appointmentsOfPatient(patientId: string) {
    const { rows } = await this.pool.query(
      `${APPOINTMENT_SELECT} WHERE a.patient_id = $1 ORDER BY a.starts_at`, [patientId]);
    return rows.map(toAppointment);
  }
  async findAppointment(id: string) {
    const { rows } = await this.pool.query(`${APPOINTMENT_SELECT} WHERE a.id = $1`, [id]);
    return rows[0] ? toAppointment(rows[0]) : undefined;
  }
  async cancelAppointment(id: string) {
    await this.pool.query("UPDATE appointments SET status = 'cancelada' WHERE id = $1", [id]);
  }

  // ---- notificaciones ----
  async createNotification(n: AppNotification) {
    await this.pool.query(
      `INSERT INTO notifications (id, user_id, type, title, body, link, created_at, read_at)
       VALUES ($1, $2, $3, $4, $5, $6, $7, $8)`,
      [n.id, n.user_id, n.type, n.title, n.body, n.link, n.created_at, n.read_at]);
  }
  async notificationsOf(userId: string, limit = 30) {
    const { rows } = await this.pool.query(
      "SELECT * FROM notifications WHERE user_id = $1 ORDER BY created_at DESC LIMIT $2", [userId, limit]);
    return rows.map(toNotification);
  }
  async markNotificationRead(id: string, userId: string, at: string) {
    await this.pool.query(
      "UPDATE notifications SET read_at = $3 WHERE id = $1 AND user_id = $2 AND read_at IS NULL", [id, userId, at]);
  }
  async markAllNotificationsRead(userId: string, at: string) {
    await this.pool.query(
      "UPDATE notifications SET read_at = $2 WHERE user_id = $1 AND read_at IS NULL", [userId, at]);
  }
  async deleteNotification(id: string, userId: string) {
    await this.pool.query("DELETE FROM notifications WHERE id = $1 AND user_id = $2", [id, userId]);
  }
  async clearNotifications(userId: string) {
    await this.pool.query("DELETE FROM notifications WHERE user_id = $1", [userId]);
  }

  // ---- anuncios ----
  async activeUserIds(roles: Array<"doctor" | "patient">) {
    const { rows } = await this.pool.query(
      "SELECT id FROM users WHERE role = ANY($1) AND active IS NOT FALSE AND password_hash <> ''", [roles]);
    return rows.map((r) => r.id as string);
  }
  async createAnnouncement(a: Announcement) {
    await this.pool.query(
      `INSERT INTO announcements (id, kind, audience, title, summary, body, images, links,
                                  starts_at, ends_at, created_by, created_at, recipients)
       VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13)`,
      [a.id, a.kind, a.audience, a.title, a.summary, a.body, JSON.stringify(a.images), JSON.stringify(a.links),
        a.starts_at, a.ends_at, a.created_by, a.created_at, a.recipients]);
  }
  async findAnnouncement(id: string) {
    const { rows } = await this.pool.query("SELECT * FROM announcements WHERE id = $1", [id]);
    return rows[0] ? toAnnouncement(rows[0]) : undefined;
  }
  async announcements(limit = 50) {
    const { rows } = await this.pool.query(
      "SELECT * FROM announcements ORDER BY created_at DESC LIMIT $1", [limit]);
    return rows.map(toAnnouncement);
  }

  // ---- mensajes ----
  async createMessage(m: Message) {
    await this.pool.query(
      `INSERT INTO messages (id, patient_id, sender_id, sender_role, body, study_id, prescription_id, created_at, read_at)
       VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)`,
      [m.id, m.patient_id, m.sender_id, m.sender_role, m.body, m.study_id, m.prescription_id, m.created_at, m.read_at]);
  }
  async messagesOf(patientId: string): Promise<Message[]> {
    const { rows } = await this.pool.query(
      "SELECT * FROM messages WHERE patient_id = $1 ORDER BY created_at", [patientId]);
    return rows.map(toMessage);
  }
  async markMessagesRead(patientId: string, readerRole: Message["sender_role"], at: string) {
    const { rowCount } = await this.pool.query(
      "UPDATE messages SET read_at = $3 WHERE patient_id = $1 AND sender_role <> $2 AND read_at IS NULL",
      [patientId, readerRole, at]);
    return rowCount ?? 0;
  }

  // ---- auditoría (append-only: sólo INSERT) ----
  async log(actor: string, action: string, entity: string) {
    await this.pool.query(
      "INSERT INTO audit_log (actor, action, entity) VALUES ($1, $2, $3)",
      [actor, action, entity]);
  }
  async auditEntries(limit = 100): Promise<AuditEntry[]> {
    const { rows } = await this.pool.query(
      "SELECT * FROM audit_log ORDER BY created_at DESC LIMIT $1", [limit]);
    return rows.map((r) => ({
      actor: r.actor, action: r.action, entity: r.entity ?? "",
      at: iso(r.created_at),
    }));
  }

  // ---- siembra inicial ----
  private async seedIfEmpty() {
    await this.pool.query(
      `INSERT INTO medications_catalog (key, name, presentation) VALUES ($1, 'Otro medicamento', 'Fuera del cuadro básico')
       ON CONFLICT (key) DO NOTHING`, [OTHER_MEDICATION_KEY]);
    const { rows: admins } = await this.pool.query("SELECT 1 FROM users WHERE role = 'admin' LIMIT 1");
    if (admins.length === 0) {
      await this.pool.query(
        `INSERT INTO users (role, full_name, email, password_hash) VALUES ('admin', $1, $2, $3)
         ON CONFLICT (email) DO NOTHING`,
        [config.adminUser.fullName, config.adminUser.email, hashPassword(config.adminUser.password)]);
    }

    const { rows } = await this.pool.query("SELECT COUNT(*)::int AS n FROM users WHERE role <> 'admin'");
    if (rows[0].n > 0) return;

    const doctorId = randomUUID();
    await this.pool.query(
      `INSERT INTO users (id, role, full_name, email, password_hash, signature_password_hash, specialty)
       VALUES ($1, 'doctor', $2, $3, $4, $5, 'Cardiología')`,
      [doctorId, config.specialUser.fullName, config.specialUser.email,
       hashPassword(config.specialUser.password),
       hashPassword(config.specialUser.signaturePassword)]);

    const patientUserId = randomUUID();
    await this.pool.query(
      `INSERT INTO users (id, role, full_name, email, password_hash)
       VALUES ($1, 'patient', $2, $3, $4)`,
      [patientUserId, config.patientUser.fullName, config.patientUser.email,
       hashPassword(config.patientUser.password)]);

    const seedPatients = [
      { name: "María López Hernández", rec: "EXP-001023", age: 58, sex: "F", birth: "1968-03-14",
        phone: "33 1234 5678", email: config.patientUser.email,
        ecName: "Luis López", ecPhone: "33 8765 4321",
        bg: ["Hipertensión", "Diabetes tipo 2"], al: ["Penicilina"], user: patientUserId },
      { name: "José Ramírez Cruz", rec: "EXP-001044", age: 64, sex: "M", birth: "1962-07-02",
        phone: null, email: null, ecName: null, ecPhone: null,
        bg: ["Tabaquismo"], al: [], user: null },
      { name: "Ana Torres Vega", rec: "EXP-001050", age: 47, sex: "F", birth: "1979-01-25",
        phone: null, email: null, ecName: null, ecPhone: null,
        bg: [], al: ["Sulfas"], user: null },
    ];
    for (const p of seedPatients) {
      await this.pool.query(
        `INSERT INTO patients (doctor_id, user_id, full_name, record_number, age, sex, background, allergies,
             birth_date, phone, email, emergency_contact_name, emergency_contact_phone)
         VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13)`,
        [doctorId, p.user, p.name, p.rec, p.age, p.sex,
         JSON.stringify(p.bg), JSON.stringify(p.al),
         p.birth, p.phone, p.email, p.ecName, p.ecPhone]);
    }
    await this.pool.query(
      `INSERT INTO patient_doctors (patient_id, doctor_id)
       SELECT id, doctor_id FROM patients WHERE doctor_id = $1 ON CONFLICT DO NOTHING`, [doctorId]);

    const meds = [
      ["0501", "Losartán", "Tableta 50 mg"],
      ["0502", "Enalapril", "Tableta 10 mg"],
      ["0101", "Ácido acetilsalicílico", "Tableta 100 mg"],
      ["0231", "Atorvastatina", "Tableta 20 mg"],
      ["0621", "Metoprolol", "Tableta 100 mg"],
      ["0106", "Clopidogrel", "Tableta 75 mg"],
    ];
    for (const [key, name, presentation] of meds) {
      await this.pool.query(
        `INSERT INTO medications_catalog (key, name, presentation) VALUES ($1, $2, $3)
         ON CONFLICT (key) DO NOTHING`, [key, name, presentation]);
    }
    console.log("[store] PostgreSQL sembrado con usuarios de demostración y catálogo.");
  }
}
