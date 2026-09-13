// Almacenamiento en memoria (desarrollo local y pruebas). Implementa la misma
// interfaz que PostgresStore, por lo que las rutas no distinguen entre uno y otro.
// Se siembra con el usuario especial, pacientes de ejemplo y el Cuadro Básico.
import { randomUUID } from "node:crypto";
import { config } from "../config.js";
import { hashPassword } from "../auth/password.js";
import type { Store } from "./store.js";
import type {
  UserAuth, Patient, Study, Prediction, Validation,
  Medication, Prescription, AuditEntry, EcgClass, StudyStatus, LeadSignal,
} from "../types.js";

// Genera una señal tipo ECG (PQRST repetido) para la demo del estudio sembrado.
// abnormalST desplaza el segmento ST (simula el hallazgo del MI).
function synthEcg(seconds = 2.5, fs = 200, hr = 75, abnormalST = 0): LeadSignal {
  const n = Math.round(seconds * fs);
  const rr = 60 / hr;
  const t: number[] = [], v: number[] = [];
  for (let i = 0; i < n; i++) {
    const ti = i / fs;
    const phase = (ti % rr) / rr;
    let y = 0;
    y += 0.1 * Math.exp(-Math.pow((phase - 0.15) / 0.03, 2));      // Onda P
    y -= 0.15 * Math.exp(-Math.pow((phase - 0.28) / 0.012, 2));    // QRS
    y += 1.0 * Math.exp(-Math.pow((phase - 0.31) / 0.012, 2));
    y -= 0.25 * Math.exp(-Math.pow((phase - 0.35) / 0.014, 2));
    if (phase > 0.36 && phase < 0.5) y += abnormalST;              // Segmento ST
    y += 0.25 * Math.exp(-Math.pow((phase - 0.55) / 0.04, 2));     // Onda T
    y += 0.02 * Math.sin(2 * Math.PI * 0.7 * ti);                  // deriva basal
    t.push(Number(ti.toFixed(3)));
    v.push(Number(y.toFixed(4)));
  }
  return { t, v };
}

export class MemoryStore implements Store {
  users: UserAuth[] = [];
  patients: Patient[] = [];
  studies: Study[] = [];
  medicationList: Medication[] = [];
  prescriptions: Prescription[] = [];
  audit: AuditEntry[] = [];

  constructor() {
    this.seed();
  }

  async init(): Promise<void> { /* la siembra ocurre en el constructor */ }
  async close(): Promise<void> { /* nada que liberar */ }

  // ---- usuarios ----
  async findUserByEmail(email: string) {
    return this.users.find((u) => u.email.toLowerCase() === email.toLowerCase());
  }
  async findUserById(id: string) {
    return this.users.find((u) => u.id === id);
  }

  // ---- pacientes ----
  async patientsOf(doctorId: string) {
    return this.patients.filter((p) => p.doctor_id === doctorId);
  }
  async findPatient(id: string) {
    return this.patients.find((p) => p.id === id);
  }
  async patientByUser(userId: string) {
    return this.patients.find((p) => p.user_id === userId);
  }
  async updatePatientLastResult(patientId: string, cls: EcgClass, at: string) {
    const p = this.patients.find((x) => x.id === patientId);
    if (p) { p.last_result = cls; p.last_study_at = at; }
  }

  // ---- estudios ----
  async createStudy(study: Study) { this.studies.push(study); }
  async findStudy(id: string) { return this.studies.find((s) => s.id === id); }
  async studiesOf(patientId: string) {
    return this.studies
      .filter((s) => s.patient_id === patientId)
      .sort((a, b) => b.created_at.localeCompare(a.created_at));
  }
  async setStudyPrediction(studyId: string, prediction: Prediction | null, status: StudyStatus) {
    const s = this.studies.find((x) => x.id === studyId);
    if (s) { s.prediction = prediction; s.status = status; }
  }
  async setStudyValidation(studyId: string, validation: Validation) {
    const s = this.studies.find((x) => x.id === studyId);
    if (s) { s.validation = validation; s.status = "validado"; }
  }

  // ---- catálogo ----
  async medications() { return this.medicationList; }
  async hasMedication(key: string) { return this.medicationList.some((m) => m.key === key); }

  // ---- recetas ----
  async createPrescription(rx: Prescription) { this.prescriptions.push(rx); }
  async findPrescription(id: string) { return this.prescriptions.find((r) => r.id === id); }
  async prescriptionsOf(patientId: string) {
    return this.prescriptions.filter((r) => r.patient_id === patientId);
  }
  async markPrescriptionSigned(id: string, signedAt: string) {
    const rx = this.prescriptions.find((r) => r.id === id);
    if (rx) { rx.status = "signed"; rx.signed_at = signedAt; }
  }

  // ---- auditoría ----
  async log(actor: string, action: string, entity: string) {
    this.audit.push({ actor, action, entity, at: new Date().toISOString() });
  }
  async auditEntries(limit = 100) { return this.audit.slice(-limit).reverse(); }

  // ---- siembra ----
  private seed() {
    const doctorId = randomUUID();
    this.users.push({
      id: doctorId,
      role: "doctor",
      full_name: config.specialUser.fullName,
      email: config.specialUser.email,
      passwordHash: hashPassword(config.specialUser.password),
      signatureHash: hashPassword(config.specialUser.signaturePassword),
    });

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

    const patientUserId = randomUUID();
    this.users.push({
      id: patientUserId, role: "patient",
      full_name: config.patientUser.fullName, email: config.patientUser.email,
      passwordHash: hashPassword(config.patientUser.password),
      signatureHash: hashPassword("n/a"),
    });
    this.patients[0].user_id = patientUserId;

    // Estudio ya prediagnosticado (permite probar el HITL sin depender de la IA).
    this.studies.push({
      id: randomUUID(), patient_id: this.patients[0].id,
      image_url: "/samples/dataset_MI_ejemplo.jpg", image_key: null,
      status: "prediagnosticado",
      created_at: new Date(Date.now() - 3600e3).toISOString(),
      prediction: {
        model_version: "1.0.0", predicted_class: "MI",
        confidence: { MI: 0.59, HB: 0.31, Normal: 0.08, PMI: 0.01 },
        anomalies: [
          { lead: "aVR", label: "Desnivel ST", feature: "st_level", z: -7.7,
            value: -0.41, normal_mean: -0.01, normal_std: 0.05, direction: "baja",
            bbox: [400, 0, 400, 276] },
          { lead: "V5", label: "Onda T anómala", feature: "t_amp", z: 3.4,
            value: 0.62, normal_mean: 0.28, normal_std: 0.10, direction: "alta",
            bbox: [1199, 276, 400, 462] },
        ],
        signals: {
          aVR: synthEcg(2.5, 200, 78, -0.35),
          V5: synthEcg(2.5, 200, 78, 0.15),
          II: synthEcg(2.5, 200, 78, 0.0),
        },
        quality: { is_ecg: true, score: 1.0, n_leads: 13, n_valid_leads: 13,
          median_ptp_mV: 1.16, calibration_ok: true, reasons: [] },
      },
      validation: null,
    });

    this.medicationList.push(
      { key: "0501", name: "Losartán", presentation: "Tableta 50 mg" },
      { key: "0502", name: "Enalapril", presentation: "Tableta 10 mg" },
      { key: "0101", name: "Ácido acetilsalicílico", presentation: "Tableta 100 mg" },
      { key: "0231", name: "Atorvastatina", presentation: "Tableta 20 mg" },
      { key: "0621", name: "Metoprolol", presentation: "Tableta 100 mg" },
      { key: "0106", name: "Clopidogrel", presentation: "Tableta 75 mg" },
    );
  }
}
