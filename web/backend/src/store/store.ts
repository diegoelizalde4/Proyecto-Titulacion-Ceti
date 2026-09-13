// Interfaz de persistencia. La implementan MemoryStore (local/pruebas) y
// PostgresStore (producción). Las rutas sólo conocen esta interfaz, de modo que
// cambiar de almacén no obliga a tocar la lógica de dominio.
import type {
  UserAuth, Patient, PatientUpdate, Study, Prediction, Validation,
  Medication, Prescription, AuditEntry, EcgClass, StudyStatus,
  DoctorProfile, DoctorProfileUpdate, ClinicalNote, PatientFile,
  DoctorSchedule, Appointment, TrustedDevice,
} from "../types.js";

export interface Store {
  /** Prepara el almacén (crea esquema y siembra datos si procede). */
  init(): Promise<void>;
  /** Libera recursos (pool de conexiones). */
  close(): Promise<void>;

  // ---- usuarios ----
  findUserByEmail(email: string): Promise<UserAuth | undefined>;
  findUserById(id: string): Promise<UserAuth | undefined>;

  // ---- segundo factor, activación y dispositivos de confianza ----
  /** Guarda el secreto del autenticador sólo si el usuario aún no tiene uno. */
  enrollTotp(userId: string, sealedSecret: string, step: number): Promise<boolean>;
  /** Marca el paso TOTP como usado. false si ese código (o uno posterior) ya se usó. */
  consumeTotpStep(userId: string, step: number): Promise<boolean>;
  /** Activa una cuenta pendiente: fija contraseña y autenticador y borra el código. */
  activateAccount(userId: string, passwordHash: string, sealedSecret: string, step: number): Promise<boolean>;
  /** Nuevo código de activación; sólo afecta a cuentas aún sin activar. */
  setActivationCode(userId: string, codeHash: string, expiresAt: string): Promise<void>;
  addTrustedDevice(device: TrustedDevice): Promise<void>;
  findTrustedDevice(userId: string, tokenHash: string): Promise<TrustedDevice | undefined>;
  touchTrustedDevice(id: string, at: string): Promise<void>;

  // ---- perfil del médico ----
  findDoctorProfile(userId: string): Promise<DoctorProfile | undefined>;
  updateDoctorProfile(userId: string, patch: DoctorProfileUpdate): Promise<DoctorProfile | undefined>;

  // ---- pacientes ----
  patientsOf(doctorId: string): Promise<Patient[]>;
  findPatient(id: string): Promise<Patient | undefined>;
  patientByUser(userId: string): Promise<Patient | undefined>;
  /**
   * Alta de paciente. El almacén asigna el número de expediente. Con `account`
   * crea en la misma operación la cuenta (pendiente de activar) de la app móvil.
   */
  createPatient(patient: Omit<Patient, "record_number">, account: UserAuth | null): Promise<Patient>;
  /** Crea la cuenta de la app para un paciente que todavía no la tenía. */
  linkPatientAccount(patientId: string, account: UserAuth): Promise<void>;
  updatePatient(id: string, patch: PatientUpdate): Promise<Patient | undefined>;
  updatePatientLastResult(patientId: string, cls: EcgClass, at: string): Promise<void>;

  // ---- expediente: notas y archivos ----
  createNote(note: ClinicalNote): Promise<void>;
  notesOf(patientId: string): Promise<ClinicalNote[]>;
  createPatientFile(file: PatientFile): Promise<void>;
  filesOf(patientId: string): Promise<PatientFile[]>;
  findPatientFile(id: string): Promise<PatientFile | undefined>;

  // ---- estudios ----
  createStudy(study: Study): Promise<void>;
  findStudy(id: string): Promise<Study | undefined>;
  studiesOf(patientId: string): Promise<Study[]>;
  setStudyPrediction(studyId: string, prediction: Prediction | null, status: StudyStatus): Promise<void>;
  setStudyValidation(studyId: string, validation: Validation): Promise<void>;

  // ---- catálogo ----
  medications(): Promise<Medication[]>;
  hasMedication(key: string): Promise<boolean>;

  // ---- recetas ----
  createPrescription(rx: Prescription): Promise<void>;
  findPrescription(id: string): Promise<Prescription | undefined>;
  prescriptionsOf(patientId: string): Promise<Prescription[]>;
  markPrescriptionSigned(id: string, signedAt: string): Promise<void>;

  // ---- horario y citas ----
  /** Horario semanal del médico; si nunca lo configuró, el horario por defecto. */
  scheduleOf(doctorId: string): Promise<DoctorSchedule>;
  setSchedule(schedule: DoctorSchedule): Promise<void>;
  /** Devuelve false si el médico ya tiene una cita confirmada a esa hora. */
  createAppointment(appointment: Appointment): Promise<boolean>;
  /** Citas del médico que se cruzan con [fromIso, toIso). */
  appointmentsOfDoctor(doctorId: string, fromIso: string, toIso: string): Promise<Appointment[]>;
  appointmentsOfPatient(patientId: string): Promise<Appointment[]>;
  findAppointment(id: string): Promise<Appointment | undefined>;
  cancelAppointment(id: string): Promise<void>;

  // ---- auditoría (append-only) ----
  log(actor: string, action: string, entity: string): Promise<void>;
  auditEntries(limit?: number): Promise<AuditEntry[]>;
}
