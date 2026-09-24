// Almacenamiento en memoria (desarrollo local y pruebas). Implementa la misma
// interfaz que PostgresStore, por lo que las rutas no distinguen entre uno y otro.
// Se siembra con el usuario especial, pacientes de ejemplo y el Cuadro Básico.
import { randomUUID } from "node:crypto";
import { config } from "../config.js";
import { hashPassword } from "../auth/password.js";
import { defaultSchedule } from "../services/schedule.js";
import type { Store } from "./store.js";
import type {
  UserAuth, Patient, PatientUpdate, Study, Prediction, Validation,
  Medication, Prescription, AuditEntry, EcgClass, StudyStatus, LeadSignal, IaRejection,
  DoctorProfile, DoctorProfileUpdate, ClinicalNote, PatientFile,
  DoctorSchedule, Appointment, TrustedDevice,
  DiagnosisCategory, PatientDoctor, DoctorSummary, AppNotification, Message, Announcement,
} from "../types.js";
import { OTHER_MEDICATION_KEY } from "../types.js";
import { BUILTIN_CATEGORIES } from "../services/categories.js";

/** Campos de acceso de un usuario sembrado: sin autenticador ni activación pendiente. */
const NO_MFA = { totpSecret: null, totpLastStep: null, activationCodeHash: null, activationExpiresAt: null };

/** Campos de la ficha de identificación que los pacientes sembrados no traen. */
const EMPTY_PATIENT_EXTRAS = {
  emergency_contact_relationship: null, curp: null, blood_type: null, address: null,
  occupation: null, marital_status: null, weight_kg: null, height_cm: null,
  family_history: [] as string[], current_medications: [] as string[],
};

const formatRecordNumber = (n: number) => `EXP-${String(n).padStart(6, "0")}`;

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

type DoctorExtras = Omit<DoctorProfile, "user_id" | "full_name" | "email">;
const EMPTY_EXTRAS: DoctorExtras = {
  phone: null, emergency_phone: null, specialty: null,
  license_number: null, clinic_address: null, photo_key: null,
};

export class MemoryStore implements Store {
  users: UserAuth[] = [];
  doctorExtras = new Map<string, DoctorExtras>();
  patients: Patient[] = [];
  studies: Study[] = [];
  medicationList: Medication[] = [];
  prescriptions: Prescription[] = [];
  notes: ClinicalNote[] = [];
  files: PatientFile[] = [];
  schedules = new Map<string, DoctorSchedule>();
  appointments: Appointment[] = [];
  trustedDevices: TrustedDevice[] = [];
  audit: AuditEntry[] = [];
  /** Acceso compartido: pares paciente-médico (incluye al principal). */
  patientDoctors: Array<{ patient_id: string; doctor_id: string }> = [];
  customCategories: DiagnosisCategory[] = [];
  notifications: AppNotification[] = [];
  messages: Message[] = [];
  announcementList: Announcement[] = [];

  constructor() {
    this.seed();
  }

  async init(): Promise<void> { /* la siembra ocurre en el constructor */ }
  async close(): Promise<void> { /* nada que liberar */ }

  private nameOf(userId: string): string {
    return this.users.find((u) => u.id === userId)?.full_name ?? "";
  }

  // ---- usuarios ----
  async findUserByEmail(email: string) {
    return this.users.find((u) => u.email.toLowerCase() === email.toLowerCase());
  }
  async findUserById(id: string) {
    return this.users.find((u) => u.id === id);
  }
  async createUser(user: UserAuth) {
    this.users.push({ active: true, ...user });
    if (user.role === "doctor") this.doctorExtras.set(user.id, { ...EMPTY_EXTRAS });
  }
  async setUserActive(userId: string, active: boolean) {
    const u = this.users.find((x) => x.id === userId);
    if (u) u.active = active;
  }
  async setUserPassword(userId: string, passwordHash: string) {
    const u = this.users.find((x) => x.id === userId);
    if (u) u.passwordHash = passwordHash;
  }
  async setSignaturePassword(userId: string, signatureHash: string) {
    const u = this.users.find((x) => x.id === userId);
    if (u) u.signatureHash = signatureHash;
  }
  async resetTotp(userId: string) {
    const u = this.users.find((x) => x.id === userId);
    if (u) { u.totpSecret = null; u.totpLastStep = null; }
    this.trustedDevices = this.trustedDevices.filter((d) => d.user_id !== userId);
  }
  async listDoctors(): Promise<DoctorSummary[]> {
    return this.users
      .filter((u) => u.role === "doctor")
      .map((u) => {
        const extras = this.doctorExtras.get(u.id) ?? EMPTY_EXTRAS;
        const principal = this.patients.filter((p) => p.doctor_id === u.id).length;
        const shared = this.patientDoctors.filter((pd) => pd.doctor_id === u.id).length - principal;
        return {
          id: u.id, full_name: u.full_name, email: u.email, specialty: extras.specialty,
          license_number: extras.license_number, phone: extras.phone, active: u.active !== false,
          has_authenticator: Boolean(u.totpSecret), principal_patients: principal,
          shared_patients: Math.max(0, shared),
        };
      })
      .sort((a, b) => a.full_name.localeCompare(b.full_name));
  }

  // ---- segundo factor, activación y dispositivos ----
  async enrollTotp(userId: string, sealedSecret: string, step: number) {
    const u = this.users.find((x) => x.id === userId);
    if (!u || u.totpSecret) return false;
    u.totpSecret = sealedSecret;
    u.totpLastStep = step;
    return true;
  }
  async consumeTotpStep(userId: string, step: number) {
    const u = this.users.find((x) => x.id === userId);
    if (!u || (u.totpLastStep !== null && u.totpLastStep >= step)) return false;
    u.totpLastStep = step;
    return true;
  }
  async activateAccount(userId: string, passwordHash: string, sealedSecret: string, step: number) {
    const u = this.users.find((x) => x.id === userId);
    if (!u || u.passwordHash !== "" || !u.activationCodeHash) return false;
    Object.assign(u, {
      passwordHash, totpSecret: sealedSecret, totpLastStep: step,
      activationCodeHash: null, activationExpiresAt: null,
    });
    return true;
  }
  async setActivationCode(userId: string, codeHash: string, expiresAt: string) {
    const u = this.users.find((x) => x.id === userId);
    if (u && u.passwordHash === "") {
      u.activationCodeHash = codeHash;
      u.activationExpiresAt = expiresAt;
    }
  }
  async addTrustedDevice(device: TrustedDevice) { this.trustedDevices.push({ ...device }); }
  async findTrustedDevice(userId: string, tokenHash: string) {
    return this.trustedDevices.find((d) => d.user_id === userId && d.token_hash === tokenHash);
  }
  async touchTrustedDevice(id: string, at: string) {
    const d = this.trustedDevices.find((x) => x.id === id);
    if (d) d.last_used_at = at;
  }

  // ---- perfil del médico ----
  async findDoctorProfile(userId: string): Promise<DoctorProfile | undefined> {
    const u = this.users.find((x) => x.id === userId && x.role === "doctor");
    if (!u) return undefined;
    return { user_id: u.id, full_name: u.full_name, email: u.email, ...(this.doctorExtras.get(u.id) ?? EMPTY_EXTRAS) };
  }
  async updateDoctorProfile(userId: string, patch: DoctorProfileUpdate) {
    const u = this.users.find((x) => x.id === userId && x.role === "doctor");
    if (!u) return undefined;
    const { full_name, email, ...rest } = patch;
    if (full_name !== undefined) u.full_name = full_name;
    if (email !== undefined) u.email = email;
    const extras: DoctorExtras = { ...(this.doctorExtras.get(u.id) ?? EMPTY_EXTRAS) };
    for (const [k, v] of Object.entries(rest)) {
      if (v !== undefined) (extras as Record<string, unknown>)[k] = v;
    }
    this.doctorExtras.set(u.id, extras);
    return this.findDoctorProfile(u.id);
  }

  // ---- pacientes ----
  async patientsOf(doctorId: string) {
    const shared = new Set(this.patientDoctors.filter((pd) => pd.doctor_id === doctorId).map((pd) => pd.patient_id));
    return this.patients.filter((p) => p.doctor_id === doctorId || shared.has(p.id));
  }
  async allPatients() {
    return [...this.patients].sort((a, b) => a.full_name.localeCompare(b.full_name));
  }
  async doctorsOfPatient(patientId: string): Promise<PatientDoctor[]> {
    const p = this.patients.find((x) => x.id === patientId);
    if (!p) return [];
    const ids = new Set(this.patientDoctors.filter((pd) => pd.patient_id === patientId).map((pd) => pd.doctor_id));
    ids.add(p.doctor_id);
    return [...ids]
      .map((id) => ({ doctor_id: id, full_name: this.nameOf(id), is_principal: id === p.doctor_id }))
      .sort((a, b) => Number(b.is_principal) - Number(a.is_principal) || a.full_name.localeCompare(b.full_name));
  }
  async canAccessPatient(patientId: string, doctorId: string) {
    const p = this.patients.find((x) => x.id === patientId);
    if (!p) return false;
    return p.doctor_id === doctorId
      || this.patientDoctors.some((pd) => pd.patient_id === patientId && pd.doctor_id === doctorId);
  }
  async sharePatient(patientId: string, doctorId: string) {
    if (!this.patientDoctors.some((pd) => pd.patient_id === patientId && pd.doctor_id === doctorId))
      this.patientDoctors.push({ patient_id: patientId, doctor_id: doctorId });
  }
  async unsharePatient(patientId: string, doctorId: string) {
    const p = this.patients.find((x) => x.id === patientId);
    if (!p || p.doctor_id === doctorId) return false;
    this.patientDoctors = this.patientDoctors.filter((pd) => !(pd.patient_id === patientId && pd.doctor_id === doctorId));
    return true;
  }
  async setPrincipalDoctor(patientId: string, doctorId: string) {
    const p = this.patients.find((x) => x.id === patientId);
    if (!p) return;
    await this.sharePatient(patientId, p.doctor_id);
    await this.sharePatient(patientId, doctorId);
    p.doctor_id = doctorId;
  }
  async findPatient(id: string) {
    return this.patients.find((p) => p.id === id);
  }
  async patientByUser(userId: string) {
    return this.patients.find((p) => p.user_id === userId);
  }
  async createPatient(patient: Omit<Patient, "record_number">, account: UserAuth | null) {
    const last = Math.max(1000, ...this.patients.map((p) => Number(p.record_number.replace(/\D/g, "")) || 0));
    const created: Patient = { ...patient, record_number: formatRecordNumber(last + 1) };
    this.patientDoctors.push({ patient_id: created.id, doctor_id: created.doctor_id });
    if (account) {
      this.users.push({ ...account });
      created.user_id = account.id;
    }
    this.patients.push(created);
    return created;
  }
  async linkPatientAccount(patientId: string, account: UserAuth) {
    const p = this.patients.find((x) => x.id === patientId);
    if (!p || p.user_id) return;
    this.users.push({ ...account });
    p.user_id = account.id;
  }
  async updatePatient(id: string, patch: PatientUpdate) {
    const p = this.patients.find((x) => x.id === id);
    if (!p) return undefined;
    for (const [k, v] of Object.entries(patch)) {
      if (v !== undefined) (p as unknown as Record<string, unknown>)[k] = v;
    }
    return p;
  }
  async updatePatientLastResult(patientId: string, cls: string, at: string) {
    const p = this.patients.find((x) => x.id === patientId);
    if (p) { p.last_result = cls; p.last_study_at = at; }
  }

  // ---- expediente: notas y archivos ----
  async createNote(note: ClinicalNote) { this.notes.push({ ...note }); }
  async notesOf(patientId: string) {
    return this.notes
      .filter((n) => n.patient_id === patientId)
      .map((n) => ({ ...n, doctor_name: this.nameOf(n.doctor_id) }))
      .sort((a, b) => b.created_at.localeCompare(a.created_at));
  }
  async createPatientFile(file: PatientFile) { this.files.push({ ...file }); }
  async filesOf(patientId: string) {
    return this.files
      .filter((f) => f.patient_id === patientId)
      .map((f) => ({ ...f, uploaded_by_name: this.nameOf(f.uploaded_by) }))
      .sort((a, b) => b.created_at.localeCompare(a.created_at));
  }
  async findPatientFile(id: string) {
    const f = this.files.find((x) => x.id === id);
    return f ? { ...f, uploaded_by_name: this.nameOf(f.uploaded_by) } : undefined;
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
  async setStudyIaError(studyId: string, error: IaRejection | null) {
    const s = this.studies.find((x) => x.id === studyId);
    if (s) s.ia_error = error;
  }
  async deleteStudy(id: string) {
    const s = this.studies.find((x) => x.id === id);
    if (!s) return;
    this.studies = this.studies.filter((x) => x.id !== id);
    for (const rx of this.prescriptions) if (rx.study_id === id) rx.study_id = null;
    for (const m of this.messages) if (m.study_id === id) m.study_id = null;
    const links = [`/estudios/${id}`, `app:study:${id}`];
    this.notifications = this.notifications.filter((n) => !links.includes(n.link ?? ""));
    const p = this.patients.find((x) => x.id === s.patient_id);
    if (p && p.last_study_at === s.created_at) {
      const latest = (await this.studiesOf(p.id)).find((x) => x.validation || x.prediction);
      p.last_result = latest ? latest.validation?.final_class ?? latest.prediction!.predicted_class : undefined;
      p.last_study_at = latest?.created_at ?? null;
    }
  }
  async pendingStudies(limit = 100) {
    return this.studies
      .filter((s) => s.status !== "validado")
      .sort((a, b) => b.created_at.localeCompare(a.created_at))
      .slice(0, limit);
  }

  // ---- catálogo ----
  async medications() { return this.medicationList; }
  async hasMedication(key: string) { return this.medicationList.some((m) => m.key === key); }
  async categories() {
    return [...BUILTIN_CATEGORIES, ...[...this.customCategories].sort((a, b) => a.label.localeCompare(b.label))];
  }
  async createCategory(category: DiagnosisCategory, _createdBy: string) {
    const all = await this.categories();
    if (all.some((c) => c.key.toLowerCase() === category.key.toLowerCase())) return false;
    this.customCategories.push({ ...category, builtin: false, created_at: new Date().toISOString() });
    return true;
  }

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

  // ---- horario y citas ----
  async scheduleOf(doctorId: string) {
    const s = this.schedules.get(doctorId);
    return s ? structuredClone(s) : defaultSchedule(doctorId);
  }
  async setSchedule(schedule: DoctorSchedule) {
    this.schedules.set(schedule.doctor_id, structuredClone(schedule));
  }
  async createAppointment(appointment: Appointment) {
    const clash = appointment.status === "confirmada" && this.appointments.some((a) =>
      a.doctor_id === appointment.doctor_id && a.status === "confirmada" && a.starts_at === appointment.starts_at);
    if (clash) return false;
    this.appointments.push({ ...appointment });
    return true;
  }
  private withPatientName(a: Appointment): Appointment {
    return { ...a, patient_name: this.patients.find((p) => p.id === a.patient_id)?.full_name };
  }
  async appointmentsOfDoctor(doctorId: string, fromIso: string, toIso: string) {
    return this.appointments
      .filter((a) => a.doctor_id === doctorId && a.starts_at < toIso && a.ends_at > fromIso)
      .sort((a, b) => a.starts_at.localeCompare(b.starts_at))
      .map((a) => this.withPatientName(a));
  }
  async appointmentsOfPatient(patientId: string) {
    return this.appointments
      .filter((a) => a.patient_id === patientId)
      .sort((a, b) => a.starts_at.localeCompare(b.starts_at))
      .map((a) => this.withPatientName(a));
  }
  async findAppointment(id: string) {
    const a = this.appointments.find((x) => x.id === id);
    return a ? this.withPatientName(a) : undefined;
  }
  async cancelAppointment(id: string) {
    const a = this.appointments.find((x) => x.id === id);
    if (a) a.status = "cancelada";
  }

  // ---- notificaciones ----
  async createNotification(n: AppNotification) { this.notifications.push({ ...n }); }
  async notificationsOf(userId: string, limit = 30) {
    return this.notifications
      .filter((n) => n.user_id === userId)
      .sort((a, b) => b.created_at.localeCompare(a.created_at))
      .slice(0, limit);
  }
  async markNotificationRead(id: string, userId: string, at: string) {
    const n = this.notifications.find((x) => x.id === id && x.user_id === userId);
    if (n && !n.read_at) n.read_at = at;
  }
  async markAllNotificationsRead(userId: string, at: string) {
    for (const n of this.notifications) if (n.user_id === userId && !n.read_at) n.read_at = at;
  }
  async deleteNotification(id: string, userId: string) {
    this.notifications = this.notifications.filter((n) => !(n.id === id && n.user_id === userId));
  }
  async clearNotifications(userId: string) {
    this.notifications = this.notifications.filter((n) => n.user_id !== userId);
  }

  // ---- anuncios ----
  async activeUserIds(roles: Array<"doctor" | "patient">) {
    // Una cuenta de paciente pendiente de activar no tiene contraseña: no la usa nadie aún.
    return this.users.filter((u) => roles.includes(u.role as "doctor" | "patient")
      && u.active !== false && u.passwordHash !== "").map((u) => u.id);
  }
  async createAnnouncement(a: Announcement) { this.announcementList.push({ ...a }); }
  async findAnnouncement(id: string) {
    const a = this.announcementList.find((x) => x.id === id);
    return a ? { ...a } : undefined;
  }
  async announcements(limit = 50) {
    return [...this.announcementList].sort((a, b) => b.created_at.localeCompare(a.created_at)).slice(0, limit);
  }

  // ---- mensajes ----
  async createMessage(m: Message) { this.messages.push({ ...m }); }
  async messagesOf(patientId: string) {
    return this.messages
      .filter((m) => m.patient_id === patientId)
      .sort((a, b) => a.created_at.localeCompare(b.created_at));
  }
  async markMessagesRead(patientId: string, readerRole: Message["sender_role"], at: string) {
    let n = 0;
    for (const m of this.messages) {
      if (m.patient_id === patientId && m.sender_role !== readerRole && !m.read_at) { m.read_at = at; n++; }
    }
    return n;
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
      ...NO_MFA,
    });
    this.doctorExtras.set(doctorId, { ...EMPTY_EXTRAS, specialty: "Cardiología" });
    this.users.push({
      id: randomUUID(), role: "admin", full_name: config.adminUser.fullName,
      email: config.adminUser.email, passwordHash: hashPassword(config.adminUser.password),
      signatureHash: "", ...NO_MFA,
    });

    const seedPatients: Array<Partial<Patient>> = [
      { full_name: "María López Hernández", record_number: "EXP-001023", age: 58, sex: "F",
        birth_date: "1968-03-14", phone: "33 1234 5678",
        emergency_contact_name: "Luis López", emergency_contact_phone: "33 8765 4321",
        background: ["Hipertensión", "Diabetes tipo 2"], allergies: ["Penicilina"],
        last_result: "MI", last_study_at: new Date(Date.now() - 3600e3).toISOString() },
      { full_name: "José Ramírez Cruz", record_number: "EXP-001044", age: 64, sex: "M",
        birth_date: "1962-07-02",
        background: ["Tabaquismo"], allergies: [], last_result: "Normal",
        last_study_at: new Date(Date.now() - 86400e3).toISOString() },
      { full_name: "Ana Torres Vega", record_number: "EXP-001050", age: 47, sex: "F",
        birth_date: "1979-01-25",
        background: [], allergies: ["Sulfas"], last_result: "PMI", last_study_at: null },
    ];
    for (const p of seedPatients) {
      this.patients.push({
        ...EMPTY_PATIENT_EXTRAS,
        id: randomUUID(), doctor_id: doctorId, full_name: p.full_name!,
        record_number: p.record_number!, age: p.age!, sex: p.sex!,
        birth_date: p.birth_date ?? null, phone: p.phone ?? null, email: null,
        emergency_contact_name: p.emergency_contact_name ?? null,
        emergency_contact_phone: p.emergency_contact_phone ?? null,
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
      ...NO_MFA,
    });
    for (const p of this.patients) this.patientDoctors.push({ patient_id: p.id, doctor_id: doctorId });
    this.patients[0].user_id = patientUserId;
    this.patients[0].email = config.patientUser.email;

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
      { key: OTHER_MEDICATION_KEY, name: "Otro medicamento", presentation: "Fuera del cuadro básico" },
    );
  }
}
