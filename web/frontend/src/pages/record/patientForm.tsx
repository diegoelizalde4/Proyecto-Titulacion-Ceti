// Piezas compartidas por el alta de paciente y la edición de sus datos.
import type { ChangeEvent, ReactNode } from "react";
import { fmtDateTime } from "../../format";

export const BLOOD_TYPES = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"];
export const MARITAL_STATUSES = ["Soltero(a)", "Casado(a)", "Unión libre", "Divorciado(a)", "Viudo(a)"];

export const toText = (list: string[] = []) => list.join(", ");
export const toList = (text: string) => text.split(",").map((s) => s.trim()).filter(Boolean);

/** "" -> null; "68,5" -> 68.5. Un texto no numérico se envía tal cual para que el servidor lo marque. */
function toNumber(text: string): number | string | null {
  const t = text.trim().replace(",", ".");
  if (t === "") return null;
  const n = Number(t);
  return Number.isFinite(n) ? n : t;
}

export function toForm(p: any = {}) {
  return {
    full_name: p.full_name ?? "",
    sex: p.sex ?? "",
    birth_date: p.birth_date ?? "",
    curp: p.curp ?? "",
    marital_status: p.marital_status ?? "",
    occupation: p.occupation ?? "",
    phone: p.phone ?? "",
    email: p.email ?? "",
    address: p.address ?? "",
    emergency_contact_name: p.emergency_contact_name ?? "",
    emergency_contact_relationship: p.emergency_contact_relationship ?? "",
    emergency_contact_phone: p.emergency_contact_phone ?? "",
    blood_type: p.blood_type ?? "",
    weight_kg: p.weight_kg != null ? String(p.weight_kg) : "",
    height_cm: p.height_cm != null ? String(p.height_cm) : "",
    background: toText(p.background),
    family_history: toText(p.family_history),
    allergies: toText(p.allergies),
    current_medications: toText(p.current_medications),
  };
}
export type PatientForm = ReturnType<typeof toForm>;

export const toPayload = (f: PatientForm) => ({
  ...f,
  weight_kg: toNumber(f.weight_kg),
  height_cm: toNumber(f.height_cm),
  background: toList(f.background),
  family_history: toList(f.family_history),
  allergies: toList(f.allergies),
  current_medications: toList(f.current_medications),
});

/** Props de un control ligado a un campo del formulario. */
export function binder(form: PatientForm, setForm: (f: PatientForm) => void) {
  return (key: keyof PatientForm) => ({
    id: key,
    name: key,
    value: form[key],
    onChange: (e: ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) =>
      setForm({ ...form, [key]: e.target.value }),
  });
}

/** Índice de masa corporal, con un decimal; null si faltan datos. */
export function bmi(weightKg?: number | null, heightCm?: number | null): number | null {
  if (!weightKg || !heightCm) return null;
  const m = heightCm / 100;
  return Math.round((weightKg / (m * m)) * 10) / 10;
}

export function Field({ label, htmlFor, error, hint, full, required, children }:
  { label: string; htmlFor?: string; error?: string[]; hint?: string; full?: boolean; required?: boolean; children: ReactNode }) {
  return (
    <div style={{ gridColumn: full ? "1 / -1" : undefined }}>
      <label className="label" htmlFor={htmlFor}>{label}{required && <span className="req"> *</span>}</label>
      {children}
      {error?.length ? <div className="field-error">{error[0]}</div>
        : hint ? <div className="muted" style={{ fontSize: 12, marginTop: 4 }}>{hint}</div> : null}
    </div>
  );
}

/** Código de activación recién emitido: sólo se muestra en este momento. */
export function ActivationCode({ activation, email }: { activation: { code: string; expires_at: string }; email: string }) {
  return (
    <div>
      <div className="label">Código de activación de la app</div>
      <div className="activation-code" data-testid="activation-code">{activation.code}</div>
      <p className="small muted" style={{ marginBottom: 0 }}>
        Entrégaselo al paciente. En la app CardioDetect elige <b>«Activar mi cuenta»</b>, escribe su correo
        (<b>{email}</b>) y este código; después crea su contraseña y configura Google Authenticator.
        Vence el {fmtDateTime(activation.expires_at)}. Sólo se muestra ahora: si se pierde, genera uno nuevo
        desde «Datos del paciente».
      </p>
    </div>
  );
}
