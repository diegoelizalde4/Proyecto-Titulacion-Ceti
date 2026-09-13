// Vistas del paciente hacia el cliente y cálculo de la edad.
import { localDate } from "./schedule.js";
import type { Patient } from "../types.js";

/** Edad cumplida en `today` (AAAA-MM-DD, hoy en el consultorio por defecto). */
export function ageFrom(birthDate: string, today = localDate(new Date())): number {
  const [by, bm, bd] = birthDate.split("-").map(Number);
  const [ty, tm, td] = today.split("-").map(Number);
  let age = ty - by;
  if (tm < bm || (tm === bm && td < bd)) age--;
  return age;
}

/** Con fecha de nacimiento, la edad se calcula; si no, se usa la guardada. */
export const currentAge = (p: Patient): number => (p.birth_date ? ageFrom(p.birth_date) : p.age);

export const patientCard = (p: Patient) => ({
  id: p.id, full_name: p.full_name, record_number: p.record_number,
  age: currentAge(p), sex: p.sex, last_study_at: p.last_study_at, last_result: p.last_result,
});

export const patientDetail = (p: Patient) => ({
  ...patientCard(p),
  birth_date: p.birth_date,
  phone: p.phone,
  email: p.email,
  emergency_contact_name: p.emergency_contact_name,
  emergency_contact_relationship: p.emergency_contact_relationship,
  emergency_contact_phone: p.emergency_contact_phone,
  curp: p.curp,
  blood_type: p.blood_type,
  address: p.address,
  occupation: p.occupation,
  marital_status: p.marital_status,
  weight_kg: p.weight_kg,
  height_cm: p.height_cm,
  background: p.background,
  family_history: p.family_history,
  allergies: p.allergies,
  current_medications: p.current_medications,
});
