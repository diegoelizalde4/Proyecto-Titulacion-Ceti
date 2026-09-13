// Tipos del dominio, alineados con docs/api/openapi.yaml
export type EcgClass = "MI" | "HB" | "PMI" | "Normal";
export type Role = "patient" | "doctor";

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
  last_result?: EcgClass;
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

export interface Prediction {
  model_version: string;
  predicted_class: EcgClass;
  confidence: Record<string, number>;
  anomalies: Anomaly[];
  signals?: Record<string, LeadSignal>;
  quality?: { is_ecg: boolean; score: number; reasons: string[]; [k: string]: unknown };
}

export interface Validation {
  id: string;
  doctor_id: string;
  action: "authorize" | "deny" | "correct";
  final_class: EcgClass;
  note?: string;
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
}

export interface Medication {
  key: string;
  name: string;
  presentation: string;
}

export interface PrescriptionItem {
  medication_key: string;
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
