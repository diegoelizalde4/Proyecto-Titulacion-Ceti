// Notificaciones de la campana (web) y de la app del paciente.
//
// Médicos: estudios que suben los pacientes, citas que piden desde la app,
// mensajes y pacientes que les transfieren. Pacientes: su ECG revisado, recetas
// firmadas, citas, cambio de médico y mensajes. Los enlaces del paciente son
// destinos de la app («app:study:<id>»), no rutas de la web.
//
// Cada notificación se avisa también en tiempo real a las pestañas de la web que
// ese usuario tenga abiertas (services/events.ts): la campana se actualiza sola y
// una alerta urgente aparece en el momento.
//
// Si falla el registro no se interrumpe la operación principal.
import { randomUUID } from "node:crypto";
import { store } from "../store/index.js";
import { publish } from "./events.js";
import type { NotificationType, Patient } from "../types.js";

export async function notify(userIds: string[], type: NotificationType, title: string, body: string,
  link: string | null) {
  const at = new Date().toISOString();
  for (const userId of new Set(userIds)) {
    try {
      const id = randomUUID();
      await store.createNotification({ id, user_id: userId, type, title, body, link,
        created_at: at, read_at: null });
      publish([userId], type === "study_urgent" ? "alert" : "notification", { id, type });
    } catch (e) {
      console.warn("[notify] No se pudo registrar la notificación:", e);
    }
  }
}

/** Notificación a la app del paciente (si ya tiene cuenta). */
export async function notifyPatient(patient: Patient, type: NotificationType, title: string, body: string,
  link: string | null) {
  if (patient.user_id) await notify([patient.user_id], type, title, body, link);
}

/** «14 de septiembre» en la zona del consultorio. */
export const dayLabel = (iso: string) =>
  new Date(iso).toLocaleDateString("es-MX", { day: "numeric", month: "long", timeZone: "America/Mexico_City" });

/** «14 sep, 10:30» en la zona del consultorio. */
export const dateTimeLabel = (iso: string) =>
  new Date(iso).toLocaleString("es-MX", {
    day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", timeZone: "America/Mexico_City",
  });

/** Todos los médicos con acceso al paciente (principal y compartidos). */
export async function doctorIdsOf(patientId: string): Promise<string[]> {
  return (await store.doctorsOfPatient(patientId)).map((d) => d.doctor_id);
}
