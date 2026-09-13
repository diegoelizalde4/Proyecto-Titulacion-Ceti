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
import type { Store } from "./store.js";
import type {
  UserAuth, Patient, Study, Prediction, Validation,
  Medication, Prescription, AuditEntry, EcgClass, StudyStatus,
} from "../types.js";

const HERE = path.dirname(fileURLToPath(import.meta.url));

// --- mapeo fila -> dominio -------------------------------------------------
const toUser = (r: any): UserAuth => ({
  id: r.id, role: r.role, full_name: r.full_name, email: r.email,
  passwordHash: r.password_hash, signatureHash: r.signature_password_hash ?? "",
});

const toPatient = (r: any): Patient => ({
  id: r.id, doctor_id: r.doctor_id, user_id: r.user_id ?? undefined,
  full_name: r.full_name, record_number: r.record_number,
  age: r.age, sex: r.sex,
  last_study_at: r.last_study_at ? new Date(r.last_study_at).toISOString() : null,
  last_result: r.last_result ?? undefined,
  background: r.background ?? [], allergies: r.allergies ?? [],
});

function toStudy(r: any): Study {
  const study: Study = {
    id: r.id, patient_id: r.patient_id,
    image_url: r.image_url ?? "", image_key: r.image_key ?? null,
    status: r.status, created_at: new Date(r.created_at).toISOString(),
    prediction: null, validation: null,
  };
  if (r.model_version) {
    study.prediction = {
      model_version: r.model_version, predicted_class: r.predicted_class,
      confidence: r.confidence, anomalies: r.anomalies ?? [],
      signals: r.signals ?? {}, quality: r.quality ?? undefined,
    } as Prediction;
  }
  if (r.validation_action) {
    study.validation = {
      id: r.validation_id, doctor_id: r.validation_doctor_id,
      action: r.validation_action, final_class: r.final_class,
      note: r.note ?? undefined,
      validated_at: new Date(r.validated_at).toISOString(),
    };
  }
  return study;
}

// Consulta reutilizada: estudio + su predicción y validación.
const STUDY_SELECT = `
  SELECT s.*,
         p.model_version, p.predicted_class, p.confidence, p.anomalies, p.signals, p.quality,
         v.id AS validation_id, v.doctor_id AS validation_doctor_id,
         v.action AS validation_action, v.final_class, v.note, v.validated_at
  FROM studies s
  LEFT JOIN predictions p ON p.study_id = s.id
  LEFT JOIN validations v ON v.study_id = s.id`;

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

  // ---- pacientes ----
  async patientsOf(doctorId: string) {
    const { rows } = await this.pool.query(
      "SELECT * FROM patients WHERE doctor_id = $1 ORDER BY full_name", [doctorId]);
    return rows.map(toPatient);
  }
  async findPatient(id: string) {
    const { rows } = await this.pool.query("SELECT * FROM patients WHERE id = $1", [id]);
    return rows[0] ? toPatient(rows[0]) : undefined;
  }
  async patientByUser(userId: string) {
    const { rows } = await this.pool.query("SELECT * FROM patients WHERE user_id = $1", [userId]);
    return rows[0] ? toPatient(rows[0]) : undefined;
  }
  async updatePatientLastResult(patientId: string, cls: EcgClass, at: string) {
    await this.pool.query(
      "UPDATE patients SET last_result = $2, last_study_at = $3 WHERE id = $1",
      [patientId, cls, at]);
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
          `INSERT INTO predictions (study_id, model_version, predicted_class, confidence, anomalies, signals, quality)
           VALUES ($1, $2, $3, $4, $5, $6, $7)
           ON CONFLICT (study_id) DO UPDATE SET
             model_version = EXCLUDED.model_version,
             predicted_class = EXCLUDED.predicted_class,
             confidence = EXCLUDED.confidence,
             anomalies = EXCLUDED.anomalies,
             signals = EXCLUDED.signals,
             quality = EXCLUDED.quality`,
          [studyId, prediction.model_version, prediction.predicted_class,
           JSON.stringify(prediction.confidence), JSON.stringify(prediction.anomalies ?? []),
           JSON.stringify(prediction.signals ?? {}), JSON.stringify(prediction.quality ?? {})]);
      }
      await client.query("COMMIT");
    } catch (e) {
      await client.query("ROLLBACK");
      throw e;
    } finally {
      client.release();
    }
  }

  async setStudyValidation(studyId: string, v: Validation) {
    const client = await this.pool.connect();
    try {
      await client.query("BEGIN");
      await client.query(
        `INSERT INTO validations (id, study_id, doctor_id, action, final_class, note, validated_at)
         VALUES ($1, $2, $3, $4, $5, $6, $7)
         ON CONFLICT (study_id) DO UPDATE SET
           doctor_id = EXCLUDED.doctor_id, action = EXCLUDED.action,
           final_class = EXCLUDED.final_class, note = EXCLUDED.note,
           validated_at = EXCLUDED.validated_at`,
        [v.id, studyId, v.doctor_id, v.action, v.final_class, v.note ?? null, v.validated_at]);
      await client.query("UPDATE studies SET status = 'validado' WHERE id = $1", [studyId]);
      await client.query("COMMIT");
    } catch (e) {
      await client.query("ROLLBACK");
      throw e;
    } finally {
      client.release();
    }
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
          `INSERT INTO prescription_items (prescription_id, medication_key, dose, frequency, route, duration)
           VALUES ($1, $2, $3, $4, $5, $6)`,
          [rx.id, it.medication_key, it.dose, it.frequency, it.route, it.duration]);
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
        medication_key: i.medication_key, dose: i.dose, frequency: i.frequency,
        route: i.route, duration: i.duration,
      })),
      status: r.status,
      signed_at: r.signed_at ? new Date(r.signed_at).toISOString() : null,
      created_at: new Date(r.created_at).toISOString(),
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
      at: new Date(r.created_at).toISOString(),
    }));
  }

  // ---- siembra inicial ----
  private async seedIfEmpty() {
    const { rows } = await this.pool.query("SELECT COUNT(*)::int AS n FROM users");
    if (rows[0].n > 0) return;

    const doctorId = randomUUID();
    await this.pool.query(
      `INSERT INTO users (id, role, full_name, email, password_hash, signature_password_hash)
       VALUES ($1, 'doctor', $2, $3, $4, $5)`,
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
      { name: "María López Hernández", rec: "EXP-001023", age: 58, sex: "F",
        bg: ["Hipertensión", "Diabetes tipo 2"], al: ["Penicilina"], user: patientUserId },
      { name: "José Ramírez Cruz", rec: "EXP-001044", age: 64, sex: "M",
        bg: ["Tabaquismo"], al: [], user: null },
      { name: "Ana Torres Vega", rec: "EXP-001050", age: 47, sex: "F",
        bg: [], al: ["Sulfas"], user: null },
    ];
    for (const p of seedPatients) {
      await this.pool.query(
        `INSERT INTO patients (doctor_id, user_id, full_name, record_number, age, sex, background, allergies)
         VALUES ($1, $2, $3, $4, $5, $6, $7, $8)`,
        [doctorId, p.user, p.name, p.rec, p.age, p.sex,
         JSON.stringify(p.bg), JSON.stringify(p.al)]);
    }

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
