// Alertas de riesgo alto (2026-09-24): el paciente ya no recibe el prediagnóstico
// de la IA; si el estudio es de riesgo alto, el paciente recibe una alerta sin
// diagnóstico y los médicos una alerta urgente que la web muestra al instante.
import { describe, it, expect, beforeAll, beforeEach, afterAll, vi } from "vitest";
import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import type { AddressInfo } from "node:net";
import type { Server } from "node:http";

process.env.IMAGE_DIR = await mkdtemp(path.join(tmpdir(), "cardiodetect-alertas-"));

const GRAVE = {
  ok: true,
  prediction: {
    model_version: "1.2.0", predicted_class: "MI",
    confidence: { MI: 0.93, HB: 0.03, PMI: 0.03, Normal: 0.01 },
    anomalies: [{ lead: "V2", label: "Desnivel ST", z: 5.1 }],
    quality: { is_ecg: true, score: 1, reasons: [] }, layout: null,
    measurements: { hr_bpm: 88, qtc_ms: 430, qrs_ms: 96 },
  },
  visuals: {},
};
const NORMAL = {
  ok: true,
  prediction: {
    model_version: "1.2.0", predicted_class: "Normal",
    confidence: { MI: 0.01, HB: 0.02, PMI: 0.02, Normal: 0.95 },
    anomalies: [], quality: { is_ecg: true, score: 1, reasons: [] }, layout: null,
    measurements: { hr_bpm: 72, qtc_ms: 410, qrs_ms: 90 },
  },
  visuals: {},
};
let respuesta: any = GRAVE;

vi.mock("../src/services/iaClient.js", () => ({
  iaHealth: async () => true,
  predictEcg: async () => respuesta,
}));

import request from "supertest";
import { randomUUID } from "node:crypto";
import { app, authToken, patientToken } from "./helpers.js";
import { store } from "../src/store/index.js";
import { config } from "../src/config.js";
import { signAccess } from "../src/auth/jwt.js";
import { hashPassword } from "../src/auth/password.js";
import { studyRisk, isUrgent } from "../src/services/risk.js";
import type { Study } from "../src/types.js";

const H = (t: string) => ({ Authorization: `Bearer ${t}` });
const JPG = Buffer.from([0xff, 0xd8, 0xff, 0xe0, 1, 2, 3, 4]);
let doctor: string;
let doctorId: string;
let paciente: string;
let pacienteUserId: string;
let patientId: string;
let otro: string;
let otroId: string;

const subirComoPaciente = () => request(app).post("/api/studies").set(H(paciente))
  .attach("image", JPG, { filename: "foto.jpg", contentType: "image/jpeg" });
const subirComoMedico = (token: string) => request(app).post("/api/studies").set(H(token))
  .field("patient_id", patientId)
  .attach("image", JPG, { filename: "foto.jpg", contentType: "image/jpeg" });
const avisosDe = async (userId: string) => store.notificationsOf(userId, 500);

beforeAll(async () => {
  doctor = await authToken();
  doctorId = (await store.findUserByEmail(config.specialUser.email))!.id;
  paciente = await patientToken();
  pacienteUserId = (await store.findUserByEmail(config.patientUser.email))!.id;
  patientId = (await store.patientByUser(pacienteUserId))!.id;
  // Segundo médico con el paciente compartido.
  otroId = randomUUID();
  await store.createUser({
    id: otroId, role: "doctor", full_name: "Dra. Compartida", email: "compartida@cardiodetect.local",
    passwordHash: hashPassword("Clave-de-prueba-1"), signatureHash: hashPassword("Firma-de-prueba-1"),
    totpSecret: null, totpLastStep: null, activationCodeHash: null, activationExpiresAt: null, active: true,
  });
  await store.sharePatient(patientId, otroId);
  otro = signAccess((await store.findUserById(otroId))!);
});
beforeEach(() => { respuesta = GRAVE; });

describe("Regla de riesgo alto", () => {
  const estudio = (pred: any, status: Study["status"] = "prediagnosticado") =>
    ({ id: "x", patient_id: "p", image_url: "", status, created_at: "", prediction: pred, validation: null }) as Study;

  it("infarto con 60 % o más, FC en zona de peligro o QTc de 500 ms o más", () => {
    expect(isUrgent(estudio(GRAVE.prediction))).toBe(true);
    expect(isUrgent(estudio({ ...GRAVE.prediction, confidence: { MI: 0.55 } }))).toBe(false);
    expect(isUrgent(estudio({ ...NORMAL.prediction, measurements: { hr_bpm: 38 } }))).toBe(true);
    expect(isUrgent(estudio({ ...NORMAL.prediction, measurements: { hr_bpm: 72, qtc_ms: 512 } }))).toBe(true);
    expect(isUrgent(estudio(NORMAL.prediction))).toBe(false);
  });

  it("un estudio validado ya no es alerta", () => {
    expect(isUrgent(estudio(GRAVE.prediction, "validado"))).toBe(false);
    expect(studyRisk(estudio(GRAVE.prediction)).reasons[0]).toBe("IA: infarto (93 %)");
  });
});

describe("El paciente no ve el prediagnóstico de la IA", () => {
  it("al subir recibe la alerta, pero no la clase, las probabilidades ni las mediciones", async () => {
    const up = await subirComoPaciente();
    expect(up.status).toBe(201);
    expect(up.body.prediction).toBeUndefined();
    expect(JSON.stringify(up.body)).not.toMatch(/MI|confidence|measurements|anomalies/);
    expect(up.body.review).toBe("en_revision");
    expect(up.body.alert.level).toBe("urgente");
    expect(up.body.alert.message).toMatch(/podría ser grave/);
  });

  it("su lista y el detalle tampoco lo traen; el médico sí lo ve", async () => {
    const up = await subirComoPaciente();
    const lista = await request(app).get("/api/me/studies").set(H(paciente));
    expect(lista.status).toBe(200);
    for (const s of lista.body) expect(s.prediction).toBeUndefined();
    const propio = await request(app).get(`/api/studies/${up.body.id}`).set(H(paciente));
    expect(propio.body.prediction).toBeUndefined();
    expect(propio.body.alert.level).toBe("urgente");
    const medico = await request(app).get(`/api/studies/${up.body.id}`).set(H(doctor));
    expect(medico.body.prediction.predicted_class).toBe("MI");
  });

  it("sin riesgo alto no hay alerta; al validar ve el diagnóstico del médico", async () => {
    respuesta = NORMAL;
    const up = await subirComoPaciente();
    expect(up.body.alert).toBeNull();
    await request(app).post(`/api/studies/${up.body.id}/validate`).set(H(doctor)).send({ action: "authorize" });
    const visto = await request(app).get(`/api/studies/${up.body.id}`).set(H(paciente));
    expect(visto.body.review).toBe("validado");
    expect(visto.body.validation).toEqual({ final_class: "Normal", validated_at: expect.any(String) });
  });
});

describe("Alertas a los médicos y al paciente", () => {
  it("los médicos con acceso reciben la alerta urgente en vez del aviso normal", async () => {
    const up = await subirComoPaciente();
    for (const id of [doctorId, otroId]) {
      const delEstudio = (await avisosDe(id)).filter((n) => n.link === `/estudios/${up.body.id}`);
      expect(delEstudio.map((n) => n.type)).toEqual(["study_urgent"]);
      expect(delEstudio[0].body).toMatch(/infarto \(93 %\)/);
    }
    const alertas = await request(app).get("/api/alerts").set(H(doctor));
    expect(alertas.status).toBe(200);
    const a = alertas.body.find((x: any) => x.study_id === up.body.id);
    expect(a.patient.full_name).toBeTruthy();
    expect(a.reasons).toContain("IA: infarto (93 %)");
  });

  it("el paciente recibe un aviso sin diagnóstico", async () => {
    const up = await subirComoPaciente();
    const aviso = (await avisosDe(pacienteUserId)).find((n) => n.link === `app:study:${up.body.id}`)!;
    expect(aviso.type).toBe("study_alert");
    expect(aviso.body).toMatch(/podría ser grave/);
    expect(`${aviso.title} ${aviso.body}`).not.toMatch(/infarto|MI\b/i);
  });

  it("el médico que sube la foto no recibe su propia alerta; el compartido sí", async () => {
    const up = await subirComoMedico(doctor);
    expect(up.status).toBe(201);
    expect(up.body.prediction.predicted_class).toBe("MI");
    const mias = (await avisosDe(doctorId)).filter((n) => n.link === `/estudios/${up.body.id}`);
    expect(mias).toHaveLength(0);
    const suyas = (await avisosDe(otroId)).filter((n) => n.link === `/estudios/${up.body.id}`);
    expect(suyas.map((n) => n.type)).toEqual(["study_urgent"]);
  });

  it("marcarla como vista la quita de pendientes y queda en la bitácora", async () => {
    const up = await subirComoPaciente();
    const a = (await request(app).get("/api/alerts").set(H(doctor))).body.find((x: any) => x.study_id === up.body.id);
    const ack = await request(app).post(`/api/alerts/${a.id}/ack`).set(H(doctor));
    expect(ack.status).toBe(204);
    const despues = await request(app).get("/api/alerts").set(H(doctor));
    expect(despues.body.find((x: any) => x.study_id === up.body.id)).toBeUndefined();
    const audit = await store.auditEntries(50);
    expect(audit.some((e) => e.action === "alerta_urgente_vista" && e.entity === `study:${up.body.id}`)).toBe(true);
  });

  it("nadie marca la alerta de otro médico; el paciente no tiene alertas de médico", async () => {
    const up = await subirComoPaciente();
    const a = (await request(app).get("/api/alerts").set(H(doctor))).body.find((x: any) => x.study_id === up.body.id);
    expect((await request(app).post(`/api/alerts/${a.id}/ack`).set(H(otro))).status).toBe(404);
    expect((await request(app).get("/api/alerts").set(H(paciente))).status).toBe(403);
  });

  it("si otro médico ya validó el estudio, la alerta deja de estar pendiente", async () => {
    const up = await subirComoPaciente();
    await request(app).post(`/api/studies/${up.body.id}/validate`).set(H(otro)).send({ action: "authorize" });
    const alertas = await request(app).get("/api/alerts").set(H(doctor));
    expect(alertas.body.find((x: any) => x.study_id === up.body.id)).toBeUndefined();
  });
});

describe("Avisos en tiempo real (Server-Sent Events)", () => {
  let server: Server;
  let base: string;
  beforeAll(async () => {
    server = app.listen(0);
    await new Promise((r) => server.once("listening", r));
    base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  });
  afterAll(() => new Promise<void>((r) => server.close(() => r())));

  it("sin sesión no hay flujo", async () => {
    const res = await fetch(`${base}/api/events`);
    expect(res.status).toBe(401);
  });

  it("la alerta llega a la pestaña abierta del médico en el momento", async () => {
    const ctrl = new AbortController();
    const res = await fetch(`${base}/api/events`, { headers: H(doctor), signal: ctrl.signal });
    expect(res.status).toBe(200);
    expect(res.headers.get("content-type")).toMatch(/text\/event-stream/);
    const reader = res.body!.getReader();
    const dec = new TextDecoder();
    let texto = dec.decode((await reader.read()).value);
    expect(texto).toMatch(/conectado/);

    const up = await subirComoPaciente();
    while (!texto.includes("event: alert")) texto += dec.decode((await reader.read()).value);
    const linea = texto.split("\n").find((l, i, all) => all[i - 1] === "event: alert" && l.startsWith("data: "))!;
    expect(JSON.parse(linea.slice(6)).type).toBe("study_urgent");
    const pendientes = (await request(app).get("/api/alerts").set(H(doctor))).body;
    expect(pendientes.some((x: any) => x.study_id === up.body.id)).toBe(true);
    ctrl.abort();
  });
});
