// Alertas de estudios de riesgo alto.
//
// Cuando la IA prediagnostica un estudio con riesgo «alta» (services/risk.ts):
//   · los médicos con acceso al paciente reciben una notificación «study_urgent»,
//     que la web muestra al instante como alerta a pantalla completa hasta que el
//     médico la marca como vista (queda en la bitácora quién y cuándo);
//   · el paciente recibe «study_alert»: que su estudio podría ser grave y qué
//     precauciones tomar, sin el diagnóstico de la IA.
// El médico que subió la foto no recibe la alerta: ya tiene el estudio abierto.
import { store } from "../store/index.js";
import { currentAge } from "./patients.js";
import { doctorIdsOf, notify, notifyPatient } from "./notify.js";
import { isUrgent, studyRisk } from "./risk.js";
import type { AppNotification, Patient, Study, UserAuth } from "../types.js";

export const DOCTOR_ALERT_TITLE = "Alerta: estudio de riesgo alto";
export const PATIENT_ALERT_TITLE = "Aviso importante sobre tu electrocardiograma";
export const PATIENT_ALERT_BODY = "La revisión automática encontró algo que podría ser grave. " +
  "Abre la app para ver qué precauciones tomar; tu médico ya recibió un aviso urgente.";

/** Si el estudio recién prediagnosticado es de riesgo alto, avisa a médicos y paciente. */
export async function alertIfUrgent(study: Study, patient: Patient, uploader: UserAuth): Promise<boolean> {
  if (!isUrgent(study)) return false;
  const { reasons } = studyRisk(study);
  const doctors = (await doctorIdsOf(patient.id)).filter((id) => id !== uploader.id);
  await notify(doctors, "study_urgent", DOCTOR_ALERT_TITLE,
    `${patient.full_name}: ${reasons.join(" · ")}. Revísalo cuanto antes.`, `/estudios/${study.id}`);
  await notifyPatient(patient, "study_alert", PATIENT_ALERT_TITLE, PATIENT_ALERT_BODY, `app:study:${study.id}`);
  await store.log(uploader.email, "alerta_urgente", `study:${study.id} patient:${patient.id}`);
  return true;
}

const studyIdOf = (n: AppNotification) => n.link?.match(/^\/estudios\/([^/?#]+)/)?.[1] ?? null;

/**
 * Alertas pendientes del médico, con lo que muestra la pantalla de alerta. Una
 * alerta cuyo estudio ya se validó o se eliminó deja de estar pendiente: se
 * marca como vista sola.
 */
export async function pendingAlerts(user: UserAuth) {
  const pending = (await store.notificationsOf(user.id, 500))
    .filter((n) => n.type === "study_urgent" && !n.read_at)
    .sort((a, b) => a.created_at.localeCompare(b.created_at));
  const out = [];
  for (const n of pending) {
    const studyId = studyIdOf(n);
    const study = studyId ? await store.findStudy(studyId) : undefined;
    const patient = study ? await store.findPatient(study.patient_id) : undefined;
    if (!study || !patient || study.status === "validado"
        || !(await store.canAccessPatient(patient.id, user.id))) {
      await store.markNotificationRead(n.id, user.id, new Date().toISOString());
      continue;
    }
    const { reasons } = studyRisk(study);
    out.push({
      id: n.id, study_id: study.id, created_at: n.created_at, study_created_at: study.created_at,
      patient: { id: patient.id, full_name: patient.full_name, record_number: patient.record_number,
        age: currentAge(patient), sex: patient.sex },
      predicted_class: study.prediction?.predicted_class ?? null,
      confidence: study.prediction ? study.prediction.confidence?.[study.prediction.predicted_class] ?? null : null,
      reasons,
    });
  }
  return out;
}

/** El médico vio la alerta. Devuelve false si no es suya o no existe. */
export async function acknowledgeAlert(user: UserAuth, id: string): Promise<boolean> {
  const n = (await store.notificationsOf(user.id, 500)).find((x) => x.id === id && x.type === "study_urgent");
  if (!n) return false;
  if (!n.read_at) {
    await store.markNotificationRead(n.id, user.id, new Date().toISOString());
    await store.log(user.email, "alerta_urgente_vista", `${n.link?.replace(/^\/estudios\//, "study:") ?? ""}`);
  }
  return true;
}
