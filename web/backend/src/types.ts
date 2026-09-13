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
  passwordHash: string;
  signatureHash: string; // segunda contraseña (firma NOM-024)
}

export interface Patient {
  id: string;
  doctor_id: string;
  user_id?: string; // usuario paciente vinculado (para la app móvil)
  full_name: string;
  record_number: string;
  age: number;
  sex: "M" | "F";
  last_study_at: string | null;
  last_result?: EcgClass;
  background: string[];
  allergies: string[];
}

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

export interface AuditEntry {
  actor: string;
  action: string;
  entity: string;
  at: string;
}
