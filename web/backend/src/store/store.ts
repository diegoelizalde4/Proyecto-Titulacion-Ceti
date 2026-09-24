// Interfaz de persistencia. La implementan MemoryStore (local/pruebas) y
// PostgresStore (producción). Las rutas sólo conocen esta interfaz, de modo que
// cambiar de almacén no obliga a tocar la lógica de dominio.
import type {
  UserAuth, Patient, PatientUpdate, Study, Prediction, Validation,
  Medication, Prescription, AuditEntry, EcgClass, StudyStatus,
  DoctorProfile, DoctorProfileUpdate, ClinicalNote, PatientFile,
  DoctorSchedule, Appointment, TrustedDevice,
  DiagnosisCategory, PatientDoctor, DoctorSummary, AppNotification, Message, Announcement, IaRejection,
} from "../types.js";

export interface Store {
  /** Prepara el almacén (crea esquema y siembra datos si procede). */
  init(): Promise<void>;
  /** Libera recursos (pool de conexiones). */
  close(): Promise<void>;

  // ---- usuarios ----
  findUserByEmail(email: string): Promise<UserAuth | undefined>;
  findUserById(id: string): Promise<UserAuth | undefined>;
  /** Alta de un usuario (médico o administrador) desde el panel de administración. */
  createUser(user: UserAuth): Promise<void>;
  setUserActive(userId: string, active: boolean): Promise<void>;
  setUserPassword(userId: string, passwordHash: string): Promise<void>;
  setSignaturePassword(userId: string, signatureHash: string): Promise<void>;
  /** Borra el autenticador: en el siguiente acceso se configura de nuevo. */
  resetTotp(userId: string): Promise<void>;
  listDoctors(): Promise<DoctorSummary[]>;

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
  /** Pacientes a los que el médico tiene acceso: principales y compartidos. */
  patientsOf(doctorId: string): Promise<Patient[]>;
  allPatients(): Promise<Patient[]>;
  doctorsOfPatient(patientId: string): Promise<PatientDoctor[]>;
  canAccessPatient(patientId: string, doctorId: string): Promise<boolean>;
  sharePatient(patientId: string, doctorId: string): Promise<void>;
  /** Quita el acceso de un médico. No aplica al principal (devuelve false). */
  unsharePatient(patientId: string, doctorId: string): Promise<boolean>;
  /** Cambia el médico principal; el anterior conserva acceso compartido. */
  setPrincipalDoctor(patientId: string, doctorId: string): Promise<void>;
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
  updatePatientLastResult(patientId: string, cls: string, at: string): Promise<void>;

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
  /** Motivo por el que la IA no leyó la foto (null lo borra, p. ej. al reanalizar bien). */
  setStudyIaError(studyId: string, error: IaRejection | null): Promise<void>;
  /**
   * Borra el estudio con su predicción y validación. Recetas y mensajes que lo
   * citaban se conservan sin la referencia, se quitan los avisos que llevaban a
   * él y, si era el último resultado del paciente, se recalcula con los que quedan.
   * No toca el almacén de objetos: la foto la borra quien llama.
   */
  deleteStudy(id: string): Promise<void>;
  /** Estudios sin validar de todos los pacientes, del más reciente al más antiguo. */
  pendingStudies(limit?: number): Promise<Study[]>;

  // ---- catálogo ----
  medications(): Promise<Medication[]>;
  hasMedication(key: string): Promise<boolean>;
  /** Categorías de diagnóstico: las 4 del modelo y las agregadas por los médicos. */
  categories(): Promise<DiagnosisCategory[]>;
  /** false si ya existe una categoría con esa clave. */
  createCategory(category: DiagnosisCategory, createdBy: string): Promise<boolean>;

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

  // ---- notificaciones ----
  createNotification(n: AppNotification): Promise<void>;
  notificationsOf(userId: string, limit?: number): Promise<AppNotification[]>;
  markNotificationRead(id: string, userId: string, at: string): Promise<void>;
  markAllNotificationsRead(userId: string, at: string): Promise<void>;
  /** Quita una notificación de la campana (sólo si es del usuario). */
  deleteNotification(id: string, userId: string): Promise<void>;
  /** Vacía la campana del usuario. */
  clearNotifications(userId: string): Promise<void>;

  // ---- anuncios del administrador ----
  /** Ids de las cuentas activas con esos roles (destinatarios de un anuncio). */
  activeUserIds(roles: Array<"doctor" | "patient">): Promise<string[]>;
  createAnnouncement(a: Announcement): Promise<void>;
  findAnnouncement(id: string): Promise<Announcement | undefined>;
  announcements(limit?: number): Promise<Announcement[]>;

  // ---- mensajes (un hilo por paciente) ----
  createMessage(m: Message): Promise<void>;
  messagesOf(patientId: string): Promise<Message[]>;
  /** Marca como leídos los mensajes del hilo que NO escribió `readerRole`. */
  markMessagesRead(patientId: string, readerRole: Message["sender_role"], at: string): Promise<number>;

  // ---- auditoría (append-only) ----
  log(actor: string, action: string, entity: string): Promise<void>;
  auditEntries(limit?: number): Promise<AuditEntry[]>;
}
