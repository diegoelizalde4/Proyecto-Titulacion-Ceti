// Ronda del 2026-09-18 (3): el médico corrige la distribución de las 12
// derivaciones y la IA vuelve a analizar la misma foto; limpiar la campana.
import { describe, it, expect, beforeAll, vi, beforeEach } from "vitest";
import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { randomUUID } from "node:crypto";

process.env.IMAGE_DIR = await mkdtemp(path.join(tmpdir(), "cardiodetect-rean-"));

const PIXEL = Buffer.from([0xff, 0xd8, 0xff, 0xe0, 0, 16, 74, 70, 73, 70]).toString("base64");
const LAYOUT_IA = { quad: [[70, 235], [1998, 234], [2015, 1358], [58, 1365]], rows: [0.27, 0.51, 0.76], cols: [0.27, 0.5, 0.74] };
const llamadas: any[] = [];
let respuesta: any = null;

vi.mock("../src/services/iaClient.js", () => ({
  iaHealth: async () => true,
  predictEcg: async (_b: Buffer, _n: string, _t: string, layout?: any) => {
    llamadas.push(layout ?? null);
    if (respuesta) return respuesta;
    return {
      ok: true,
      prediction: {
        model_version: "1.1.0", predicted_class: layout ? "Normal" : "PMI",
        confidence: layout ? { Normal: 0.9, MI: 0.05, HB: 0.03, PMI: 0.02 } : { PMI: 0.7, MI: 0.1, HB: 0.1, Normal: 0.1 },
        anomalies: [], quality: { is_ecg: true, score: 1, reasons: [], grid: layout ? "manual" : "estimada" },
        layout: layout ?? LAYOUT_IA,
      },
      visuals: { overlay: PIXEL },
    };
  },
}));

import request from "supertest";
import { app, authToken } from "./helpers.js";
import { store } from "../src/store/index.js";
import { hashPassword } from "../src/auth/password.js";
import { signAccess } from "../src/auth/jwt.js";
import { config } from "../src/config.js";

const H = (t: string) => ({ Authorization: `Bearer ${t}` });
const JPG = Buffer.from([0xff, 0xd8, 0xff, 0xe0, 1, 2, 3, 4]);
let doctor: string;
let patientId: string;

async function nuevoEstudio() {
  const up = await request(app).post("/api/studies").set(H(doctor)).field("patient_id", patientId)
    .attach("image", JPG, { filename: "ecg.jpg", contentType: "image/jpeg" });
  expect(up.status).toBe(201);
  return up.body;
}

beforeAll(async () => {
  doctor = await authToken();
  patientId = (await store.patientByUser((await store.findUserByEmail(config.patientUser.email))!.id))!.id;
});
beforeEach(() => { llamadas.length = 0; respuesta = null; });

describe("Distribución manual de las derivaciones", () => {
  it("el estudio trae la distribución que usó la IA", async () => {
    const s = await nuevoEstudio();
    expect(s.prediction.layout).toEqual(LAYOUT_IA);
    expect(llamadas).toEqual([null]); // al subir, la IA detecta sola
  });

  it("reanalizar manda la distribución corregida y reemplaza la predicción", async () => {
    const s = await nuevoEstudio();
    const corregida = { ...LAYOUT_IA, rows: [0.3, 0.55, 0.8] };
    const res = await request(app).post(`/api/studies/${s.id}/reanalyze`).set(H(doctor)).send({ layout: corregida });
    expect(res.status).toBe(200);
    expect(llamadas.at(-1)).toEqual(corregida);
    expect(res.body.prediction.predicted_class).toBe("Normal");
    expect(res.body.prediction.quality.grid).toBe("manual");
    expect(res.body.prediction.visuals.overlay).toMatch(/^\/api\/studies\//);
    const leido = await request(app).get(`/api/studies/${s.id}`).set(H(doctor));
    expect(leido.body.prediction.layout).toEqual(corregida);
    const [log] = await store.auditEntries(1);
    expect(log.action).toBe("study_reanalyzed_manual_layout");
  });

  it("rechaza una distribución mal formada sin llamar a la IA", async () => {
    const s = await nuevoEstudio();
    llamadas.length = 0;
    for (const layout of [{ ...LAYOUT_IA, rows: [0.3, 1.2, 0.8] }, { ...LAYOUT_IA, quad: [[0, 0]] }, { ...LAYOUT_IA, extra: 1 }]) {
      const res = await request(app).post(`/api/studies/${s.id}/reanalyze`).set(H(doctor)).send({ layout });
      expect(res.status).toBe(422);
    }
    expect(llamadas).toHaveLength(0);
  });

  it("si la IA rechaza la distribución, conserva la predicción anterior", async () => {
    const s = await nuevoEstudio();
    respuesta = { ok: false, status: 422, error: "invalid_layout", message: "La distribucion manual no es valida." };
    const res = await request(app).post(`/api/studies/${s.id}/reanalyze`).set(H(doctor)).send({ layout: LAYOUT_IA });
    expect(res.status).toBe(422);
    const leido = await request(app).get(`/api/studies/${s.id}`).set(H(doctor));
    expect(leido.body.prediction.predicted_class).toBe("PMI");
  });

  it("no reanaliza un estudio validado ni uno ajeno", async () => {
    const s = await nuevoEstudio();
    await request(app).post(`/api/studies/${s.id}/validate`).set(H(doctor)).send({ action: "authorize" });
    expect((await request(app).post(`/api/studies/${s.id}/reanalyze`).set(H(doctor)).send({ layout: LAYOUT_IA })).status)
      .toBe(409);

    const otro = await nuevoEstudio();
    const ajeno = { id: randomUUID(), role: "doctor" as const, full_name: "Dr. Ajeno", email: `${randomUUID()}@x.mx`,
      passwordHash: hashPassword("Otra2026!x"), signatureHash: hashPassword("Firma2026!x"),
      totpSecret: null, totpLastStep: null, activationCodeHash: null, activationExpiresAt: null };
    await store.createUser(ajeno);
    const res = await request(app).post(`/api/studies/${otro.id}/reanalyze`).set(H(signAccess(ajeno))).send({ layout: LAYOUT_IA });
    expect(res.status).toBe(403);
  });
});

describe("Limpiar la campana", () => {
  const aviso = (userId: string) => ({ id: randomUUID(), user_id: userId, type: "message" as const, title: "t", body: "b",
    link: null, created_at: new Date().toISOString(), read_at: null });

  it("borra una notificación del usuario y no la de otro", async () => {
    const yo = (await store.findUserByEmail(config.specialUser.email))!.id;
    const otro = (await store.findUserByEmail(config.patientUser.email))!.id;
    const mia = aviso(yo); const ajena = aviso(otro);
    await store.createNotification(mia); await store.createNotification(ajena);

    expect((await request(app).delete(`/api/notifications/${mia.id}`).set(H(doctor))).status).toBe(204);
    expect((await request(app).delete(`/api/notifications/${ajena.id}`).set(H(doctor))).status).toBe(204);
    expect((await store.notificationsOf(yo)).some((n) => n.id === mia.id)).toBe(false);
    expect((await store.notificationsOf(otro)).some((n) => n.id === ajena.id)).toBe(true);
  });

  it("vacía la campana", async () => {
    const yo = (await store.findUserByEmail(config.specialUser.email))!.id;
    await store.createNotification(aviso(yo)); await store.createNotification(aviso(yo));
    expect((await request(app).delete("/api/notifications").set(H(doctor))).status).toBe(204);
    const res = await request(app).get("/api/notifications").set(H(doctor));
    expect(res.body).toEqual({ unread: 0, data: [] });
  });
});
