// Cliente del microservicio de IA (FastAPI). Reenvía la imagen a POST /predict
// y devuelve la predicción del contrato ia-openapi.yaml. Node 20+ trae fetch,
// FormData y Blob nativos.
import { config } from "../config.js";
import type { LeadLayout, Prediction } from "../types.js";

export interface IaError {
  ok: false;
  status: number;
  error: string;
  message: string;
  /** Motivo concreto del rechazo (no_grid, no_traces, layout_unknown, no_beats...). */
  reason?: string;
}
export type IaResult =
  | { ok: true; prediction: Prediction; visuals?: Record<string, string> }
  | IaError;

export async function predictEcg(
  buffer: Buffer, filename: string, contentType: string, layout?: LeadLayout,
): Promise<IaResult> {
  const form = new FormData();
  const blob = new Blob([new Uint8Array(buffer)], { type: contentType });
  form.append("image", blob, filename);
  // Distribución corregida por el médico: la IA no detecta nada, usa ésta.
  if (layout) form.append("layout", JSON.stringify(layout));

  const headers: Record<string, string> = {};
  if (config.iaServiceKey) headers["X-Service-Key"] = config.iaServiceKey;

  // Un solo plazo cubre la conexión y la lectura de la respuesta: una IA colgada
  // a mitad del cuerpo también se corta.
  const signal = AbortSignal.timeout(config.iaTimeoutMs);
  let res: Response;
  let body: unknown;
  try {
    res = await fetch(`${config.iaUrl}/predict`, { method: "POST", body: form, headers, signal });
    body = await res.json().catch((e) => { if (signal.aborted) throw e; return {}; });
  } catch (e) {
    if (signal.aborted)
      return { ok: false, status: 504, error: "ia_timeout",
        message: `El servicio de IA no respondió en ${Math.round(config.iaTimeoutMs / 1000)} s.` };
    return { ok: false, status: 503, error: "ia_unreachable",
      message: `No se pudo contactar al servicio de IA en ${config.iaUrl}` };
  }

  if (!res.ok) {
    return { ok: false, status: res.status,
      error: (body as any).error ?? "ia_error",
      message: (body as any).message ?? "El servicio de IA rechazó la imagen.",
      ...((body as any).reason ? { reason: String((body as any).reason) } : {}) };
  }
  // Adaptar al schema Prediction del backend (sin campos de calibración internos).
  const b = body as any;
  return {
    ok: true,
    prediction: {
      model_version: b.model_version,
      predicted_class: b.predicted_class,
      confidence: b.confidence,
      anomalies: b.anomalies ?? [],
      signals: b.signals ?? {},
      quality: b.quality,
      layout: b.layout ?? null,
      measurements: b.measurements ?? null,
    },
    visuals: b.visuals ?? {},
  };
}

// Salud del microservicio de IA (para el healthcheck del backend).
export async function iaHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${config.iaUrl}/health`, { signal: AbortSignal.timeout(3_000) });
    return res.ok;
  } catch {
    return false;
  }
}
