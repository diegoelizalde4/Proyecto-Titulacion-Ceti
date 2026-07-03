// Almacenamiento en memoria (demo local). En producción se sustituye por
// PostgreSQL detrás de la misma interfaz. Se siembra con el usuario especial,
// pacientes de ejemplo y el Cuadro Básico de medicamentos (mínimo).
import { randomUUID } from "node:crypto";
import { config } from "../config.js";
import { hashPassword } from "../auth/password.js";
import type {
  UserAuth, Patient, Study, Medication, Prescription, AuditEntry,
} from "../types.js";

class Store {
  users: UserAuth[] = [];
  patients: Patient[] = [];
  studies: Study[] = [];
  medications: Medication[] = [];
  prescriptions: Prescription[] = [];
  audit: AuditEntry[] = [];

  constructor() {
    this.seed();
  }

  log(actor: string, action: string, entity: string) {
    this.audit.push({ actor, action, entity, at: new Date().toISOString() });
  }

  seed() {
    // --- Usuario especial (médico) ---
    const doctorId = randomUUID();
    this.users.push({
      id: doctorId,
      role: "doctor",
      full_name: config.specialUser.fullName,
      email: config.specialUser.email,
      passwordHash: hashPassword(config.specialUser.password),
      signatureHash: hashPassword(config.specialUser.signaturePassword),
    });

    // --- Pacientes de ejemplo ---
    const seedPatients: Array<Partial<Patient>> = [
      { full_name: "María López Hernández", record_number: "EXP-001023", age: 58, sex: "F",
        background: ["Hipertensión", "Diabetes tipo 2"], allergies: ["Penicilina"],
        last_result: "MI", last_study_at: new Date(Date.now() - 3600e3).toISOString() },
      { full_name: "José Ramírez Cruz", record_number: "EXP-001044", age: 64, sex: "M",
        background: ["Tabaquismo"], allergies: [], last_result: "Normal",
        last_study_at: new Date(Date.now() - 86400e3).toISOString() },
      { full_name: "Ana Torres Vega", record_number: "EXP-001050", age: 47, sex: "F",
        background: [], allergies: ["Sulfas"], last_result: "PMI", last_study_at: null },
    ];
    for (const p of seedPatients) {
      this.patients.push({
        id: randomUUID(), doctor_id: doctorId, full_name: p.full_name!,
        record_number: p.record_number!, age: p.age!, sex: p.sex!,
        last_study_at: p.last_study_at ?? null, last_result: p.last_result,
        background: p.background ?? [], allergies: p.allergies ?? [],
      });
    }

    // Un estudio ya prediagnosticado para la paciente 1 (para demo del HITL)
    this.studies.push({
      id: randomUUID(), patient_id: this.patients[0].id,
      image_url: "/samples/dataset_MI_ejemplo.jpg", status: "prediagnosticado",
      created_at: new Date(Date.now() - 3600e3).toISOString(),
      prediction: {
        model_version: "1.0.0", predicted_class: "MI",
        confidence: { MI: 0.59, HB: 0.31, Normal: 0.08, PMI: 0.01 },
        anomalies: [
          { lead: "aVR", label: "Desnivel ST", z: -7.7, bbox: [400, 0, 400, 276] },
          { lead: "V5", label: "Onda T anómala", z: 3.4, bbox: [1199, 276, 400, 462] },
        ],
        quality: { is_ecg: true, score: 1.0, reasons: [] },
      },
      validation: null,
    });

    // --- Cuadro Básico de Medicamentos (subconjunto de ejemplo) ---
    this.medications.push(
      { key: "0501", name: "Losartán", presentation: "Tableta 50 mg" },
      { key: "0502", name: "Enalapril", presentation: "Tableta 10 mg" },
      { key: "0101", name: "Ácido acetilsalicílico", presentation: "Tableta 100 mg" },
      { key: "0231", name: "Atorvastatina", presentation: "Tableta 20 mg" },
      { key: "0621", name: "Metoprolol", presentation: "Tableta 100 mg" },
      { key: "0106", name: "Clopidogrel", presentation: "Tableta 75 mg" },
    );
  }

  patientsOf(doctorId: string) {
    return this.patients.filter((p) => p.doctor_id === doctorId);
  }
  studiesOf(patientId: string) {
    return this.studies.filter((s) => s.patient_id === patientId);
  }
}

export const store = new Store();
