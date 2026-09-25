// Ronda del 2026-09-23: la IA rechaza fotos que no son ECG (y el motivo se guarda
// con el estudio), mediciones del trazo, panel centrado en la cola de riesgo,
// bandeja de mensajes y lista de pacientes con lo pendiente.
import { describe, it, expect, beforeAll, beforeEach, vi } from "vitest";
import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";

process.env.IMAGE_DIR = await mkdtemp(path.join(tmpdir(), "cardiodetect-0923-"));

const MEDICIONES = { hr_bpm: 142, rr_ms: 423, pr_ms: 150, qrs_ms: 96, qt_ms: 330, qtc_ms: 507,
  qtc_hodges_ms: 470, qtc_fridericia_ms: 440, p_axis: 50, qrs_axis: 30, t_axis: 40, leads_measured: 12, source: "foto" };
let respuesta: any = null;

vi.mock("../src/services/iaClient.js", () => ({
  iaHealth: async () => true,
  predictEcg: async () => respuesta ?? ({
    ok: true,
    prediction: {
      model_version: "1.2.0", predicted_class: "MI",
      confidence: { MI: 0.91, HB: 0.05, PMI: 0.03, Normal: 0.01 },
      anomalies: [], quality: { is_ecg: true, score: 1, reasons: [], grid: "papel", format: "3x4+1" },
      layout: null, measurements: MEDICIONES,
    },
    visuals: {},
  }),
}));

import request from "supertest";
import { app, authToken, patientToken } from "./helpers.js";
import { store } from "../src/store/index.js";
import { config } from "../src/config.js";

const H = (t: string) => ({ Authorization: `Bearer ${t}` });
const JPG = Buffer.from([0xff, 0xd8, 0xff, 0xe0, 1, 2, 3, 4]);
let doctor: string;
let paciente: string;
let patientId: string;

const subir = () => request(app).post("/api/studies").set(H(paciente))
  .attach("image", JPG, { filename: "foto.jpg", contentType: "image/jpeg" });

beforeAll(async () => {
  doctor = await authToken();
  paciente = await patientToken();
  patientId = (await store.patientByUser((await store.findUserByEmail(config.patientUser.email))!.id))!.id;
});
beforeEach(() => { respuesta = null; });

describe("Fotos que la IA no lee", () => {
  it("el estudio queda sin procesar con el motivo que dio la IA", async () => {
    respuesta = { ok: false, status: 422, error: "signal_not_detected", reason: "no_grid",
      message: "La foto no muestra el papel milimetrico de un electrocardiograma." };
    const up = await subir();
    expect(up.status).toBe(201);
    expect(up.body.status).toBe("no_procesado");
    expect(up.body.ia_error).toEqual({ code: "signal_not_detected", reason: "no_grid",
      message: "La foto no muestra el papel milimetrico de un electrocardiograma." });
    const leido = await request(app).get(`/api/studies/${up.body.id}`).set(H(doctor));
    expect(leido.body.ia_error.reason).toBe("no_grid");
    const logs = await store.auditEntries(3);
    expect(logs.map((l) => l.action)).toContain("ia_error:no_grid");
  });

  it("si la IA no estaba disponible no muestra el detalle técnico", async () => {
    respuesta = { ok: false, status: 503, error: "ia_unreachable", message: "No se pudo contactar al servicio de IA en http://ia:8000" };
    const up = await subir();
    expect(up.body.ia_error.message).not.toContain("http://");
    expect(up.body.ia_error.message).toMatch(/volver a analizar/);
  });
});

describe("Mediciones del trazo", () => {
  it("se guardan con la predicción y vuelven al leer el estudio", async () => {
    const up = await subir();
    // El paciente que sube la foto no las recibe: son para su médico.
    expect(up.body.prediction).toBeUndefined();
    const leido = await request(app).get(`/api/studies/${up.body.id}`).set(H(doctor));
    expect(leido.body.prediction.measurements).toEqual(MEDICIONES);
    expect(leido.body.ia_error ?? null).toBeNull();
  });
});

describe("Panel del médico", () => {
  it("prioriza por riesgo y explica por qué", async () => {
    const alto = await subir();                       // MI 91 %, FC 142, QTc 507
    respuesta = { ok: false, status: 422, error: "signal_not_detected", reason: "no_grid", message: "No es un ECG." };
    const sinLeer = await subir();
    const res = await request(app).get("/api/dashboard/overview").set(H(doctor));
    expect(res.status).toBe(200);
    const q = res.body.queue;
    const a = q.find((x: any) => x.study_id === alto.body.id);
    const b = q.find((x: any) => x.study_id === sinLeer.body.id);
    expect(a.risk).toBe("alta");
    expect(a.reasons).toEqual(expect.arrayContaining(["IA: infarto (91 %)", "FC 142 lpm", "QTc 507 ms"]));
    expect(b.status).toBe("no_procesado");
    expect(b.reasons[0]).toMatch(/pedir otra/);
    // Primero todo lo de riesgo alto.
    const firstNonHigh = q.findIndex((x: any) => x.risk !== "alta");
    expect(q.slice(0, firstNonHigh === -1 ? q.length : firstNonHigh).every((x: any) => x.risk === "alta")).toBe(true);
    expect(res.body.counts.high_risk).toBeGreaterThanOrEqual(1);
    expect(res.body.counts.unreadable_photos).toBeGreaterThanOrEqual(1);
    expect(Array.isArray(res.body.today)).toBe(true);
  });

  it("es solo para médicos", async () => {
    expect((await request(app).get("/api/dashboard/overview").set(H(paciente))).status).toBe(403);
  });
});

describe("Bandeja de mensajes", () => {
  it("una conversación por paciente con el último mensaje y los no leídos", async () => {
    await request(app).post("/api/me/messages").set(H(paciente)).send({ body: "¿Ya vio mi ECG?" });
    const res = await request(app).get("/api/messages/threads").set(H(doctor));
    expect(res.status).toBe(200);
    const t = res.body.find((x: any) => x.patient_id === patientId);
    expect(t.last.body).toBe("¿Ya vio mi ECG?");
    expect(t.unread).toBeGreaterThanOrEqual(1);
    expect(t.has_app).toBe(true);
    // La más reciente arriba.
    expect(res.body[0].patient_id).toBe(patientId);
    await request(app).post(`/api/patients/${patientId}/messages/read`).set(H(doctor));
    const despues = await request(app).get("/api/messages/threads").set(H(doctor));
    expect(despues.body.find((x: any) => x.patient_id === patientId).unread).toBe(0);
  });

  it("el aviso al médico abre la bandeja en la conversación", async () => {
    await request(app).post("/api/me/messages").set(H(paciente)).send({ body: "Hola" });
    const doctorUser = (await store.findUserByEmail(config.specialUser.email))!;
    const [n] = await store.notificationsOf(doctorUser.id, 1);
    expect(n.link).toBe(`/mensajes?paciente=${patientId}`);
  });
});

describe("Lista de pacientes", () => {
  it("trae lo pendiente de cada paciente", async () => {
    const res = await request(app).get("/api/patients?per_page=200").set(H(doctor));
    const p = res.body.data.find((x: any) => x.id === patientId);
    expect(p.pending_studies).toBeGreaterThanOrEqual(1);
    expect(typeof p.unread_messages).toBe("number");
    expect(p.has_app).toBe(true);
  });
});
