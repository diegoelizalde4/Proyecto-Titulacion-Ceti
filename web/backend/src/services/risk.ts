// Nivel de riesgo de un estudio sin validar y por qué.
//
// Es la misma regla con que el panel ordena la cola de estudios y con la que se
// decide si un estudio recién subido dispara la alerta urgente al médico y al
// paciente: riesgo «alta» = la IA ve un infarto agudo con 60 % o más de
// confianza, o la frecuencia cardiaca o el QTc medidos están en zona de peligro.
import type { Study } from "../types.js";

export type Risk = "alta" | "media" | "baja";

export function studyRisk(s: Study): { risk: Risk; reasons: string[] } {
  const reasons: string[] = [];
  if (!s.prediction) {
    return { risk: "media", reasons: [s.ia_error ? "La IA no leyó la foto: pedir otra" : "Sin prediagnóstico"] };
  }
  const p = s.prediction;
  const conf = p.confidence?.[p.predicted_class] ?? 0;
  const m = p.measurements;
  let risk: Risk = "baja";
  if (p.predicted_class === "MI") {
    reasons.push(`IA: infarto (${Math.round(conf * 100)} %)`);
    risk = conf >= 0.6 ? "alta" : "media";
  } else if (p.predicted_class === "PMI" || p.predicted_class === "HB") {
    reasons.push(`IA: ${p.predicted_class === "PMI" ? "historial de infarto" : "latido anormal"} (${Math.round(conf * 100)} %)`);
    risk = "media";
  }
  if (m?.hr_bpm != null && (m.hr_bpm >= 130 || m.hr_bpm <= 40)) { reasons.push(`FC ${m.hr_bpm} lpm`); risk = "alta"; }
  if (m?.qtc_ms != null && m.qtc_ms >= 500) { reasons.push(`QTc ${m.qtc_ms} ms`); risk = "alta"; }
  if (m?.qrs_ms != null && m.qrs_ms >= 120) { reasons.push(`QRS ${m.qrs_ms} ms`); if (risk === "baja") risk = "media"; }
  if ((p.anomalies?.length ?? 0) >= 3) { reasons.push(`${p.anomalies.length} hallazgos`); if (risk === "baja") risk = "media"; }
  if (!reasons.length) reasons.push("IA: normal");
  return { risk, reasons };
}

/** ¿El estudio pide la alerta urgente? Sólo mientras nadie lo ha validado. */
export const isUrgent = (s: Study) => s.status === "prediagnosticado" && studyRisk(s).risk === "alta";
