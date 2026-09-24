// Categorías de diagnóstico, notificaciones y estadísticas del panel del médico.
import { Router } from "express";
import { z } from "zod";
import { store } from "../store/index.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";
import { categoryKey } from "../services/categories.js";
import { currentAge } from "../services/patients.js";
import type { Study } from "../types.js";

export const clinicalRouter = Router();

// ---- categorías -----------------------------------------------------------
clinicalRouter.get("/categories", requireAuth, requireDoctor, async (_req, res) => {
  res.json(await store.categories());
});

clinicalRouter.post("/categories", requireAuth, requireDoctor, async (req, res) => {
  const parsed = z.object({ label: z.string().trim().min(3, "Mínimo 3 caracteres.").max(60) }).safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });
  const label = parsed.data.label;
  const key = categoryKey(label);
  if (!key) return res.status(422).json({ message: "Escribe un nombre con letras o números." });
  const existing = (await store.categories()).find((c) =>
    c.key.toLowerCase() === key || c.label.toLowerCase() === label.toLowerCase());
  if (existing) return res.status(409).json({ message: "Esa categoría ya existe.", category: existing });
  if (!(await store.createCategory({ key, label, builtin: false }, req.user!.id)))
    return res.status(409).json({ message: "Esa categoría ya existe." });
  await store.log(req.user!.email, "category_created", `category:${key}`);
  res.status(201).json({ key, label, builtin: false });
});

// ---- notificaciones -------------------------------------------------------
clinicalRouter.get("/notifications", requireAuth, async (req, res) => {
  const list = await store.notificationsOf(req.user!.id, 30);
  res.json({ unread: list.filter((n) => !n.read_at).length, data: list });
});

clinicalRouter.post("/notifications/read-all", requireAuth, async (req, res) => {
  await store.markAllNotificationsRead(req.user!.id, new Date().toISOString());
  res.json({ ok: true });
});

clinicalRouter.post("/notifications/:id/read", requireAuth, async (req, res) => {
  await store.markNotificationRead(req.params.id, req.user!.id, new Date().toISOString());
  res.json({ ok: true });
});

// Limpiar la campana: una (al abrirla) o todas. Sólo afecta las del usuario.
clinicalRouter.delete("/notifications/:id", requireAuth, async (req, res) => {
  await store.deleteNotification(req.params.id, req.user!.id);
  res.status(204).send();
});

clinicalRouter.delete("/notifications", requireAuth, async (req, res) => {
  await store.clearNotifications(req.user!.id);
  res.status(204).send();
});

// ---- estadísticas del panel ----------------------------------------------
// ---- panel del médico: lo que tiene que atender ---------------------------
//
// Cola de estudios priorizada por riesgo y lo del día (citas, mensajes sin leer,
// fotos que la IA no leyó, recetas en borrador). Sin estadísticas: el panel
// responde «¿qué atiendo primero?».
type Risk = "alta" | "media" | "baja";

/** Nivel de riesgo de un estudio sin validar y por qué. */
function studyRisk(s: Study): { risk: Risk; reasons: string[] } {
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

/** Inicio y fin del día de hoy en la zona del consultorio (México no cambia de horario desde 2022). */
function todayBounds(): [string, string] {
  const d = new Date().toLocaleDateString("en-CA", { timeZone: "America/Mexico_City" });
  return [new Date(`${d}T00:00:00-06:00`).toISOString(), new Date(`${d}T23:59:59-06:00`).toISOString()];
}

clinicalRouter.get("/dashboard/overview", requireAuth, requireDoctor, async (req, res) => {
  const me = req.user!;
  const patients = await store.patientsOf(me.id);
  const rank: Record<Risk, number> = { alta: 0, media: 1, baja: 2 };
  const queue: any[] = [];
  const messages: any[] = [];
  const drafts: any[] = [];
  for (const p of patients) {
    for (const s of await store.studiesOf(p.id)) {
      if (s.status !== "prediagnosticado" && s.status !== "no_procesado") continue;
      const { risk, reasons } = studyRisk(s);
      queue.push({
        study_id: s.id, patient_id: p.id, full_name: p.full_name, record_number: p.record_number,
        age: currentAge(p), sex: p.sex, created_at: s.created_at, status: s.status, risk, reasons,
        predicted_class: s.prediction?.predicted_class ?? null,
        confidence: s.prediction ? s.prediction.confidence?.[s.prediction.predicted_class] ?? null : null,
        measurements: s.prediction?.measurements
          ? { hr_bpm: s.prediction.measurements.hr_bpm, qtc_ms: s.prediction.measurements.qtc_ms } : null,
      });
    }
    const msgs = await store.messagesOf(p.id);
    const unread = msgs.filter((m) => m.sender_role === "patient" && !m.read_at);
    if (unread.length) {
      const last = unread[unread.length - 1];
      messages.push({ patient_id: p.id, full_name: p.full_name, unread: unread.length,
        body: last.body, created_at: last.created_at });
    }
    for (const rx of await store.prescriptionsOf(p.id)) {
      if (rx.status === "draft" && rx.doctor_id === me.id)
        drafts.push({ id: rx.id, patient_id: p.id, full_name: p.full_name, created_at: rx.created_at });
    }
  }
  queue.sort((a, b) => rank[a.risk as Risk] - rank[b.risk as Risk] || a.created_at.localeCompare(b.created_at));
  messages.sort((a, b) => b.created_at.localeCompare(a.created_at));
  const [from, to] = todayBounds();
  const today = (await store.appointmentsOfDoctor(me.id, from, to))
    .filter((a) => a.status === "confirmada")
    .sort((a, b) => a.starts_at.localeCompare(b.starts_at));
  res.json({
    counts: {
      patients: patients.length,
      pending: queue.filter((q) => q.status === "prediagnosticado").length,
      high_risk: queue.filter((q) => q.risk === "alta").length,
      unreadable_photos: queue.filter((q) => q.status === "no_procesado").length,
      unread_messages: messages.reduce((n, m) => n + m.unread, 0),
      appointments_today: today.length,
      drafts: drafts.length,
    },
    queue,
    today: today.map((a) => ({ id: a.id, patient_id: a.patient_id, patient_name: a.patient_name,
      starts_at: a.starts_at, ends_at: a.ends_at, reason: a.reason, created_by: a.created_by })),
    messages,
    drafts,
  });
});

const MONTHS_ES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];

/** Diagnóstico vigente: el del médico si validó; si no, el de la IA. */
const currentClass = (s: Study) => s.validation?.final_class ?? s.prediction?.predicted_class ?? null;

clinicalRouter.get("/dashboard/stats", requireAuth, requireDoctor, async (req, res) => {
  const months = Math.min(12, Math.max(3, Number(req.query.months ?? 6)));
  const patients = await store.patientsOf(req.user!.id);
  const labels = new Map((await store.categories()).map((c) => [c.key, c.builtin ? c.key : c.label]));
  const studies: Array<Study & { patient_name: string }> = [];
  for (const p of patients) {
    for (const s of await store.studiesOf(p.id)) studies.push({ ...s, patient_name: p.full_name });
  }

  const now = new Date();
  const monthKeys: string[] = [];
  for (let i = months - 1; i >= 0; i--) {
    const d = new Date(now.getFullYear(), now.getMonth() - i, 1);
    monthKeys.push(`${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`);
  }
  const byMonth = new Map(monthKeys.map((k) => [k, { MI: 0, HB: 0, PMI: 0, Normal: 0, Otra: 0, total: 0 }]));
  const distribution: Record<string, number> = {};
  const concordance = { authorize: 0, correct: 0, deny: 0 };
  const corrections: Record<string, number> = {};
  const hours: number[] = [];
  const leadCounts: Record<string, number> = {};
  const confidenceBuckets = [0, 0, 0, 0, 0]; // <50, 50-65, 65-80, 80-90, >=90
  let pending = 0;

  for (const s of studies) {
    const cls = currentClass(s);
    if (cls) distribution[cls] = (distribution[cls] ?? 0) + 1;
    const key = s.created_at.slice(0, 7);
    const bucket = byMonth.get(key);
    if (bucket && cls) {
      const col = (["MI", "HB", "PMI", "Normal"].includes(cls) ? cls : "Otra") as keyof typeof bucket;
      bucket[col] += 1;
      bucket.total += 1;
    }
    if (s.status === "prediagnosticado") pending += 1;
    if (s.validation) {
      concordance[s.validation.action] += 1;
      if (s.validation.action === "correct" && s.prediction) {
        const k = `${s.prediction.predicted_class} → ${labels.get(s.validation.final_class) ?? s.validation.final_class}`;
        corrections[k] = (corrections[k] ?? 0) + 1;
      }
      const h = (Date.parse(s.validation.validated_at) - Date.parse(s.created_at)) / 3.6e6;
      if (h >= 0) hours.push(h);
    }
    if (s.prediction) {
      const top = Math.max(...Object.values(s.prediction.confidence ?? { x: 0 }));
      confidenceBuckets[top < 0.5 ? 0 : top < 0.65 ? 1 : top < 0.8 ? 2 : top < 0.9 ? 3 : 4] += 1;
      for (const a of s.prediction.anomalies ?? []) leadCounts[a.lead] = (leadCounts[a.lead] ?? 0) + 1;
    }
  }

  hours.sort((a, b) => a - b);
  const validated = concordance.authorize + concordance.correct + concordance.deny;
  const risk = ["MI", "PMI"];
  const pendingByPatient = new Map<string, Study[]>();
  for (const s of studies.filter((x) => x.status === "prediagnosticado")) {
    pendingByPatient.set(s.patient_id, [...(pendingByPatient.get(s.patient_id) ?? []), s]);
  }

  res.json({
    totals: {
      patients: patients.length,
      studies: studies.length,
      pending_validation: pending,
      validated,
      studies_last_30_days: studies.filter((s) => Date.now() - Date.parse(s.created_at) < 30 * 864e5).length,
    },
    by_month: monthKeys.map((k) => ({
      month: k, label: `${MONTHS_ES[Number(k.slice(5)) - 1]} ${k.slice(2, 4)}`, ...byMonth.get(k)!,
    })),
    distribution,
    concordance: {
      ...concordance,
      agreement_rate: validated ? concordance.authorize / validated : null,
      top_corrections: Object.entries(corrections).sort((a, b) => b[1] - a[1]).slice(0, 5)
        .map(([pair, count]) => ({ pair, count })),
    },
    validation_hours: {
      median: hours.length ? hours[Math.floor(hours.length / 2)] : null,
      p90: hours.length ? hours[Math.min(hours.length - 1, Math.floor(hours.length * 0.9))] : null,
    },
    confidence_histogram: ["< 50 %", "50–65 %", "65–80 %", "80–90 %", "≥ 90 %"]
      .map((label, i) => ({ label, count: confidenceBuckets[i] })),
    anomaly_leads: Object.entries(leadCounts).sort((a, b) => b[1] - a[1]).slice(0, 12)
      .map(([lead, count]) => ({ lead, count })),
    risk_queue: patients
      .filter((p) => risk.includes(String(p.last_result)) || pendingByPatient.has(p.id))
      .map((p) => {
        const waiting = pendingByPatient.get(p.id) ?? [];
        const oldest = waiting.map((s) => s.created_at).sort()[0] ?? null;
        return {
          patient_id: p.id, full_name: p.full_name, record_number: p.record_number,
          last_result: p.last_result ?? null, pending_studies: waiting.length, oldest_pending_at: oldest,
          study_id: waiting.sort((a, b) => a.created_at.localeCompare(b.created_at))[0]?.id ?? null,
        };
      })
      .sort((a, b) => Number(risk.includes(String(b.last_result))) - Number(risk.includes(String(a.last_result)))
        || b.pending_studies - a.pending_studies)
      .slice(0, 8),
  });
});
