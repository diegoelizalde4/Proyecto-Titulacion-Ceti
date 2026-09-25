// Tipos del dominio, alineados con docs/api/openapi.yaml
export type EcgClass = "MI" | "HB" | "PMI" | "Normal";
export type Role = "patient" | "doctor" | "admin";
/** Clase de diagnóstico final: una de las 4 del modelo o una del catálogo de categorías. */
export type DiagnosisClass = string;

export interface User {
  id: string;
  role: Role;
  full_name: string;
  email: string;
}

export interface UserAuth extends User {
  /** Vacío mientras la cuenta creada por el médico no se activa. */
  passwordHash: string;
  signatureHash: string; // segunda contraseña (firma NOM-024)
  /** Secreto TOTP cifrado (ver auth/secretBox.ts). null = sin autenticador configurado. */
  totpSecret: string | null;
  /** Último paso TOTP aceptado: un código ya usado no vuelve a servir. */
  totpLastStep: number | null;
  /** Código de activación (hash) de una cuenta dada de alta por el médico. */
  activationCodeHash: string | null;
  activationExpiresAt: string | null;
  /** false = cuenta desactivada por el administrador (no puede iniciar sesión). */
  active?: boolean;
}

/** Estado de la cuenta de la app móvil de un paciente, visto por el médico. */
export type AccountStatus = "sin_cuenta" | "pendiente" | "activa";

/** Teléfono en el que el paciente ya pasó el segundo factor. */
export interface TrustedDevice {
  id: string;
  user_id: string;
  /** SHA-256 del token que guarda el teléfono. El token en claro nunca se almacena. */
  token_hash: string;
  name: string | null;
  created_at: string;
  last_used_at: string;
}

/** Datos del médico que él mismo edita en "Mi perfil". */
export interface DoctorProfile {
  user_id: string;
  full_name: string;
  email: string;
  phone: string | null;
  emergency_phone: string | null;
  specialty: string | null;
  license_number: string | null; // cédula profesional
  clinic_address: string | null;
  /** Clave de la foto en el almacén de objetos. Interna: no se expone. */
  photo_key: string | null;
}
export type DoctorProfileUpdate = Partial<Omit<DoctorProfile, "user_id">>;

export interface Patient {
  id: string;
  doctor_id: string;
  user_id?: string; // usuario paciente vinculado (para la app móvil)
  full_name: string;
  record_number: string;
  /** Edad guardada. Con birth_date, la edad que ve el cliente se calcula al vuelo. */
  age: number;
  sex: "M" | "F";
  birth_date: string | null; // AAAA-MM-DD
  phone: string | null;
  email: string | null;
  emergency_contact_name: string | null;
  emergency_contact_relationship: string | null;
  emergency_contact_phone: string | null;
  curp: string | null;
  blood_type: string | null;
  address: string | null;
  occupation: string | null;
  marital_status: string | null;
  weight_kg: number | null;
  height_cm: number | null;
  last_study_at: string | null;
  last_result?: DiagnosisClass;
  /** Antecedentes personales patológicos. */
  background: string[];
  /** Antecedentes heredofamiliares. */
  family_history: string[];
  allergies: string[];
  current_medications: string[];
}
export type PatientUpdate = Partial<Pick<Patient,
  "full_name" | "sex" | "birth_date" | "phone" | "email" |
  "emergency_contact_name" | "emergency_contact_relationship" | "emergency_contact_phone" |
  "curp" | "blood_type" | "address" | "occupation" | "marital_status" | "weight_kg" | "height_cm" |
  "background" | "family_history" | "allergies" | "current_medications" | "age">>;

export interface Anomaly {
  lead: string;
  label: string;
  feature?: string;
  z?: number;
  value?: number;
  normal_mean?: number;
  normal_std?: number;
  direction?: "alta" | "baja";
  bbox: number[] | null;
}

export interface LeadSignal { t: number[]; v: number[]; }

/**
 * Dónde quedaron la cuadrícula y las 12 derivaciones en la foto: las cuatro
 * esquinas de la cuadrícula (sup-izq, sup-der, inf-der, inf-izq, en píxeles de
 * la foto) y dónde terminan las filas y columnas, como fracción del alto y del
 * ancho. La IA devuelve la que detectó; el médico puede corregirla y pedir que
 * se vuelva a analizar con la suya.
 */
export interface LeadLayout {
  quad: [number, number][];
  rows: number[];
  cols: number[];
}

/** Derivaciones que el médico puede marcar como sitio del hallazgo. */
export const ECG_LEADS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6", "Ritmo"] as const;

export interface Prediction {
  model_version: string;
  predicted_class: EcgClass;
  confidence: Record<string, number>;
  anomalies: Anomaly[];
  signals?: Record<string, LeadSignal>;
  quality?: { is_ecg: boolean; score: number; reasons: string[]; [k: string]: unknown };
  /** Imágenes del procesamiento de ESTE estudio: nombre -> clave en el almacén. */
  visuals?: Record<string, string>;
  layout?: LeadLayout | null;
  /** FC, PR, QRS, QT/QTc y ejes medidos sobre la foto (null si no se pudieron medir). */
  measurements?: Measurements | null;
}

export interface Measurements {
  hr_bpm: number | null;
  rr_ms: number | null;
  pr_ms: number | null;
  qrs_ms: number | null;
  qt_ms: number | null;
  /** QT corregido con Bazett (también se calculan Hodges y Fridericia). */
  qtc_ms: number | null;
  qtc_hodges_ms?: number | null;
  qtc_fridericia_ms?: number | null;
  p_axis: number | null;
  qrs_axis: number | null;
  t_axis: number | null;
  leads_measured?: number;
  source?: string;
}

/** Por qué la IA no leyó la foto (se guarda con el estudio y se le muestra al médico). */
export interface IaRejection {
  code: string;
  reason?: string | null;
  message: string;
}

export interface Validation {
  id: string;
  doctor_id: string;
  action: "authorize" | "deny" | "correct";
  final_class: DiagnosisClass;
  note?: string;
  /** Derivaciones donde el médico ubicó el hallazgo (obligatorio al corregir con una categoría agregada). */
  leads?: string[];
  validated_at: string;
}

export type StudyStatus = "procesando" | "prediagnosticado" | "validado" | "no_procesado";

export interface Study {
  id: string;
  patient_id: string;
  /** URL que consume el cliente. Para estudios subidos se firma en cada lectura. */
  image_url: string;
  /** Clave en el almacen de objetos. Interna: no se expone en las respuestas. */
  image_key?: string | null;
  status: StudyStatus;
  created_at: string;
  prediction?: Prediction | null;
  validation?: Validation | null;
  /** Si la IA no leyó la foto, el motivo (p. ej. «La foto no muestra el papel milimétrico…»). */
  ia_error?: IaRejection | null;
}

export interface Medication {
  key: string;
  name: string;
  presentation: string;
}

/** Clave del catálogo para un medicamento fuera del cuadro básico (se escribe su nombre). */
export const OTHER_MEDICATION_KEY = "OTRO";

export interface PrescriptionItem {
  medication_key: string;
  /** Nombre libre cuando medication_key = OTRO; en la respuesta, nombre resuelto del catálogo. */
  medication_name?: string;
  dose: string;
  frequency: string;
  route: string;
  duration: string;
}

export interface Prescription {
  id: string;
  doctor_id: string;
  patient_id: string;
  study_id?: string | null;
  general_instructions?: string;
  diet_recommendations?: string;
  items: PrescriptionItem[];
  status: "draft" | "signed";
  signed_at: string | null;
  created_at: string;
  /** Nombre del médico que la emitió (sólo en respuestas). */
  doctor_name?: string;
}

/** Nota clínica del expediente. Autor, fecha y hora las fija el servidor. */
export interface ClinicalNote {
  id: string;
  patient_id: string;
  doctor_id: string;
  doctor_name?: string;
  body: string;
  created_at: string;
}

/** Archivo adjunto al expediente (PDF o imagen). */
export interface PatientFile {
  id: string;
  patient_id: string;
  uploaded_by: string;
  uploaded_by_name?: string;
  file_name: string;
  content_type: string;
  size_bytes: number;
  description: string | null;
  /** Clave en el almacén de objetos. Interna: no se expone. */
  storage_key: string;
  created_at: string;
}

/** Bloque de atención semanal, en hora local del consultorio. weekday: 0 = domingo. */
export interface AvailabilityBlock {
  weekday: number;
  start: string; // HH:MM
  end: string;   // HH:MM
}

export interface DoctorSchedule {
  doctor_id: string;
  slot_minutes: number;
  blocks: AvailabilityBlock[];
}

export type AppointmentStatus = "confirmada" | "cancelada";

export interface Appointment {
  id: string;
  doctor_id: string;
  patient_id: string;
  patient_name?: string;
  starts_at: string;
  ends_at: string;
  status: AppointmentStatus;
  reason: string | null;
  created_by: Role;
  created_at: string;
}

export interface AuditEntry {
  actor: string;
  action: string;
  entity: string;
  at: string;
}

/** Categoría de diagnóstico. Las 4 del modelo son fijas; el resto las agregan los médicos. */
export interface DiagnosisCategory {
  key: string;
  label: string;
  builtin: boolean;
  created_at?: string;
}

/** Médico con acceso a un paciente. El principal recibe las citas y las notificaciones. */
export interface PatientDoctor {
  doctor_id: string;
  full_name: string;
  is_principal: boolean;
}

/** Resumen de un médico para el panel de administración. */
export interface DoctorSummary {
  id: string;
  full_name: string;
  email: string;
  specialty: string | null;
  license_number: string | null;
  phone: string | null;
  active: boolean;
  has_authenticator: boolean;
  principal_patients: number;
  shared_patients: number;
}

export type NotificationType =
  // al médico («study_urgent»: estudio de riesgo alto, alerta a pantalla completa en la web)
  | "study_uploaded" | "study_urgent" | "appointment_requested" | "patient_transferred" | "patient_updated"
  // al paciente («study_alert»: su estudio podría ser grave; precauciones en la app)
  | "study_validated" | "study_alert" | "prescription_signed" | "appointment_created" | "doctor_changed"
  | "study_deleted"
  // a los dos
  | "appointment_cancelled" | "message" | "announcement";

// ---------------------------------------------------------------------------
// Anuncios del administrador: mantenimiento, avisos y mensajes extendidos
// (texto largo, imágenes y enlaces; p. ej. publicidad de la clínica).
//
// Al publicarse se crea una notificación para cada usuario de la audiencia; el
// resumen es lo que se ve en la campana o en la notificación del teléfono y el
// resto se abre al tocarla. Los de mantenimiento con ventana (starts_at/ends_at)
// además se muestran como franja en la web y en la app mientras no termina.
// ---------------------------------------------------------------------------
export type AnnouncementKind = "mantenimiento" | "aviso" | "promocion";
export type AnnouncementAudience = "todos" | "medicos" | "pacientes";

export interface AnnouncementLink {
  label: string;
  url: string; // sólo http(s)
}

export interface Announcement {
  id: string;
  kind: AnnouncementKind;
  audience: AnnouncementAudience;
  title: string;
  /** Texto corto de la notificación (máx. 200). */
  summary: string;
  /** Mensaje extendido: texto largo en párrafos, sin HTML. */
  body: string | null;
  /** Claves de las imágenes en el almacén (máx. 4). */
  images: string[];
  links: AnnouncementLink[];
  starts_at: string | null;
  ends_at: string | null;
  created_by: string;
  created_at: string;
  recipients: number;
}

// ---------------------------------------------------------------------------
// Mensajes entre el paciente y su equipo médico.
//
// Un solo hilo por paciente: escriben él y cualquier médico con acceso a su
// expediente (principal o compartido), y cada mensaje lleva el nombre de quien
// lo escribió. Se puede anclar a un estudio o a una receta, que es de lo que en
// la práctica se pregunta («¿qué significa lo que salió en mi ECG?»).
//
// No se editan ni se borran: lo que el médico indica por escrito forma parte de
// la comunicación clínica y debe poder reconstruirse tal cual se dijo.
// ---------------------------------------------------------------------------
export interface Message {
  id: string;
  patient_id: string;
  sender_id: string;
  sender_role: "doctor" | "patient";
  body: string;
  study_id: string | null;
  prescription_id: string | null;
  created_at: string;
  read_at: string | null;
}

export interface AppNotification {
  id: string;
  user_id: string;
  type: NotificationType;
  title: string;
  body: string;
  link: string | null;
  created_at: string;
  read_at: string | null;
}
