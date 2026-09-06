// Interfaz de persistencia. La implementan MemoryStore (local/pruebas) y
// PostgresStore (producción). Las rutas sólo conocen esta interfaz, de modo que
// cambiar de almacén no obliga a tocar la lógica de dominio.
import type {
  UserAuth, Patient, Study, Prediction, Validation,
  Medication, Prescription, AuditEntry, EcgClass, StudyStatus,
} from "../types.js";

export interface Store {
  /** Prepara el almacén (crea esquema y siembra datos si procede). */
  init(): Promise<void>;
  /** Libera recursos (pool de conexiones). */
  close(): Promise<void>;

  // ---- usuarios ----
  findUserByEmail(email: string): Promise<UserAuth | undefined>;
  findUserById(id: string): Promise<UserAuth | undefined>;

  // ---- pacientes ----
  patientsOf(doctorId: string): Promise<Patient[]>;
  findPatient(id: string): Promise<Patient | undefined>;
  patientByUser(userId: string): Promise<Patient | undefined>;
  updatePatientLastResult(patientId: string, cls: EcgClass, at: string): Promise<void>;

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

  // ---- auditoría (append-only) ----
  log(actor: string, action: string, entity: string): Promise<void>;
  auditEntries(limit?: number): Promise<AuditEntry[]>;
}
