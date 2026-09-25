// Serialización de estudios hacia el cliente.
//
// La imagen del ECG no se expone como archivo estático: si el estudio tiene una
// imagen almacenada, se devuelve una URL con un token corto ligado a ese estudio
// (equivalente a una SAS de Blob). Así una etiqueta <img>, que no puede enviar
// la cabecera Authorization, sigue estando sujeta a control de acceso.
import { signImageToken, signResourceToken } from "../auth/jwt.js";
import { isUrgent } from "./risk.js";
import type { Study } from "../types.js";

export function serializeStudy(study: Study) {
  const { image_key, ...rest } = study;
  const prediction = rest.prediction
    ? {
      ...rest.prediction,
      visuals: Object.fromEntries(Object.keys(rest.prediction.visuals ?? {}).map((name) => [name,
        `/api/studies/${study.id}/visuals/${name}?t=${signResourceToken("image", `${study.id}:${name}`)}`])),
    }
    : rest.prediction;
  return {
    ...rest,
    prediction,
    image_url: image_key
      ? `/api/studies/${study.id}/image?t=${signImageToken(study.id)}`
      : study.image_url,
  };
}

/** Lo que ve el paciente de su alerta; el diagnóstico de la IA nunca va aquí. */
export const PATIENT_ALERT_MESSAGE =
  "La revisión automática de tu electrocardiograma encontró algo que podría ser grave. " +
  "Tu médico ya recibió un aviso urgente. Esto todavía no es un diagnóstico.";

export type PatientReview = "en_revision" | "validado" | "foto_no_leida";

/**
 * Estudio visto por el paciente (app móvil).
 *
 * El prediagnóstico de la IA (clase, probabilidades, hallazgos, mediciones e
 * imágenes del procesamiento) es una herramienta para el médico: sin su revisión
 * no es un resultado y puede asustar o tranquilizar sin fundamento. Por eso no
 * sale del servidor hacia el paciente. El paciente ve en qué va su estudio, el
 * diagnóstico cuando el médico lo valida, el motivo si la foto no se pudo leer
 * (para que tome otra) y, si el estudio es de riesgo alto y nadie lo ha
 * validado, una alerta sin diagnóstico para que tome precauciones.
 */
export function patientStudyView(study: Study) {
  const review: PatientReview = study.status === "validado" ? "validado"
    : study.status === "no_procesado" ? "foto_no_leida" : "en_revision";
  return {
    id: study.id,
    patient_id: study.patient_id,
    status: study.status,
    review,
    created_at: study.created_at,
    image_url: study.image_key
      ? `/api/studies/${study.id}/image?t=${signImageToken(study.id)}`
      : study.image_url,
    validation: study.validation
      ? { final_class: study.validation.final_class, validated_at: study.validation.validated_at }
      : null,
    ia_error: study.ia_error ?? null,
    alert: isUrgent(study) ? { level: "urgente" as const, message: PATIENT_ALERT_MESSAGE } : null,
  };
}
