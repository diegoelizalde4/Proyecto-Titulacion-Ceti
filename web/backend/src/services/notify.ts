// Notificaciones para los médicos: estudios que suben los pacientes y citas que
// piden desde la app. Si falla el registro no se interrumpe la operación principal.
import { randomUUID } from "node:crypto";
import { store } from "../store/index.js";
import type { NotificationType } from "../types.js";

export async function notify(userIds: string[], type: NotificationType, title: string, body: string,
  link: string | null) {
  const at = new Date().toISOString();
  for (const userId of new Set(userIds)) {
    try {
      await store.createNotification({ id: randomUUID(), user_id: userId, type, title, body, link,
        created_at: at, read_at: null });
    } catch (e) {
      console.warn("[notify] No se pudo registrar la notificación:", e);
    }
  }
}

/** Todos los médicos con acceso al paciente (principal y compartidos). */
export async function doctorIdsOf(patientId: string): Promise<string[]> {
  return (await store.doctorsOfPatient(patientId)).map((d) => d.doctor_id);
}
