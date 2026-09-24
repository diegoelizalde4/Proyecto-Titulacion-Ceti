// Ronda del 2026-09-23: eliminar un ECG que no debió subirse (foto indebida
// tomada con la cámara, algo que no es un ECG, la foto equivocada o un duplicado).
// Lo hacen el médico con acceso y el administrador; un estudio validado no se borra.
import { describe, it, expect, beforeAll, vi } from "vitest";
import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { randomUUID } from "node:crypto";

process.env.IMAGE_DIR = await mkdtemp(path.join(tmpdir(), "cardiodetect-borrar-"));

const PIXEL = Buffer.from([0xff, 0xd8, 0xff, 0xe0, 0, 16, 74, 70, 73, 70]).toString("base64");

vi.mock("../src/services/iaClient.js", () => ({
  iaHealth: async () => true,
  predictEcg: async () => ({
    ok: true,
    prediction: {
      model_version: "1.1.0", predicted_class: "HB",
      confidence: { HB: 0.6, MI: 0.2, PMI: 0.1, Normal: 0.1 },
      anomalies: [], quality: { is_ecg: true, score: 1, reasons: [] },
    },
    visuals: { overlay: PIXEL },
  }),
}));

import request from "supertest";
import { app, authToken, patientToken } from "./helpers.js";
import { store } from "../src/store/index.js";
import { storage } from "../src/services/storage.js";
import { hashPassword } from "../src/auth/password.js";
import { signAccess } from "../src/auth/jwt.js";
import { config } from "../src/config.js";

const H = (t: string) => ({ Authorization: `Bearer ${t}` });
const JPG = Buffer.from([0xff, 0xd8, 0xff, 0xe0, 1, 2, 3, 4]);
let doctor: string;
let paciente: string;
let admin: string;
let patientId: string;

async function subirComoPaciente() {
  const up = await request(app).post("/api/studies").set(H(paciente))
    .attach("image", JPG, { filename: "foto.jpg", contentType: "image/jpeg" });
  expect(up.status).toBe(201);
  return up.body;
}

const borrar = (id: string, token: string, reason: string | null = "foto_indebida") =>
  request(app).delete(`/api/studies/${id}`).set(H(token)).send(reason ? { reason } : {});

beforeAll(async () => {
  doctor = await authToken();
  paciente = await patientToken();
  admin = signAccess((await store.findUserByEmail(config.adminUser.email))!);
  patientId = (await store.patientByUser((await store.findUserByEmail(config.patientUser.email))!.id))!.id;
});

describe("Eliminar un estudio", () => {
  it("el médico lo elimina: se van el estudio, la foto, sus imágenes y el aviso que llevaba a él", async () => {
    const s = await subirComoPaciente();
    const guardado = (await store.findStudy(s.id))!;
    const claves = [guardado.image_key!, ...Object.values(guardado.prediction!.visuals!)];
    const doctorUser = (await store.findUserByEmail(config.specialUser.email))!;
    expect((await store.notificationsOf(doctorUser.id)).some((n) => n.link === `/estudios/${s.id}`)).toBe(true);

    const res = await borrar(s.id, doctor);
    expect(res.status).toBe(204);
    expect((await request(app).get(`/api/studies/${s.id}`).set(H(doctor))).status).toBe(404);
    for (const k of claves) expect(await storage.read(k)).toBeUndefined();
    expect((await store.notificationsOf(doctorUser.id)).some((n) => n.link === `/estudios/${s.id}`)).toBe(false);
    const [log] = await store.auditEntries(1);
    expect(log.action).toBe("study_deleted:foto_indebida");
    expect(log.entity).toBe(`study:${s.id} patient:${patientId}`);
  });

  it("el paciente deja de verlo en la app y recibe un aviso sin enlace", async () => {
    const s = await subirComoPaciente();
    expect((await borrar(s.id, doctor, "no_es_ecg")).status).toBe(204);
    const mios = await request(app).get("/api/me/studies").set(H(paciente));
    expect(mios.body.map((x: any) => x.id)).not.toContain(s.id);
    const avisos = await request(app).get("/api/notifications").set(H(paciente));
    const aviso = avisos.body.data.find((n: any) => n.type === "study_deleted");
    expect(aviso.title).toBe("Se quitó un electrocardiograma");
    expect(aviso.body).toMatch(/^Tu médico quitó/);
    expect(aviso.link).toBeNull();
  });

  it("el último resultado del paciente vuelve al estudio anterior", async () => {
    const anterior = await subirComoPaciente();
    await request(app).post(`/api/studies/${anterior.id}/validate`).set(H(doctor)).send({ action: "authorize" });
    const s = await subirComoPaciente();
    expect((await store.findPatient(patientId))!.last_study_at).toBe(s.created_at);
    await borrar(s.id, doctor);
    const p = (await store.findPatient(patientId))!;
    expect(p.last_study_at).toBe(anterior.created_at);
    expect(p.last_result).toBe("HB");
  });

  it("el mensaje que citaba el estudio se conserva sin la referencia", async () => {
    const s = await subirComoPaciente();
    const msg = await request(app).post(`/api/patients/${patientId}/messages`).set(H(doctor))
      .send({ body: "Revisé tu foto.", study_id: s.id });
    expect(msg.status).toBe(201);
    await borrar(s.id, doctor);
    const hilo = await request(app).get(`/api/patients/${patientId}/messages`).set(H(doctor));
    const conservado = (hilo.body.data ?? hilo.body).find((m: any) => m.id === msg.body.id);
    expect(conservado.body).toBe("Revisé tu foto.");
    expect(conservado.study_id ?? null).toBeNull();
  });

  it("el administrador ve los estudios sin validar y puede eliminarlos", async () => {
    const s = await subirComoPaciente();
    const lista = await request(app).get("/api/admin/studies").set(H(admin));
    expect(lista.status).toBe(200);
    const fila = lista.body.find((x: any) => x.id === s.id);
    expect(fila.patient_name).toBeTruthy();
    expect(fila.image_url).toMatch(new RegExp(`^/api/studies/${s.id}/image\\?t=`));
    expect(fila.prediction).toBeUndefined(); // sin señales: la lista sólo muestra la foto
    expect((await request(app).get("/api/admin/studies").set(H(doctor))).status).toBe(403);

    expect((await borrar(s.id, admin, "duplicado")).status).toBe(204);
    const avisos = await request(app).get("/api/notifications").set(H(paciente));
    expect(avisos.body.data[0].body).toMatch(/^El administrador de la plataforma quitó/);
    const despues = await request(app).get("/api/admin/studies").set(H(admin));
    expect(despues.body.map((x: any) => x.id)).not.toContain(s.id);
  });

  it("no elimina un estudio validado", async () => {
    const s = await subirComoPaciente();
    await request(app).post(`/api/studies/${s.id}/validate`).set(H(doctor)).send({ action: "deny" });
    expect((await borrar(s.id, doctor)).status).toBe(409);
    expect((await borrar(s.id, admin)).status).toBe(409);
    expect(await store.findStudy(s.id)).toBeDefined();
    const lista = await request(app).get("/api/admin/studies").set(H(admin));
    expect(lista.body.map((x: any) => x.id)).not.toContain(s.id);
  });

  it("pide el motivo, y ni el paciente ni un médico sin acceso pueden eliminar", async () => {
    const s = await subirComoPaciente();
    expect((await borrar(s.id, doctor, null)).status).toBe(422);
    expect((await borrar(s.id, doctor, "porque sí")).status).toBe(422);
    expect((await borrar(s.id, paciente)).status).toBe(403);

    const ajeno = { id: randomUUID(), role: "doctor" as const, full_name: "Dr. Ajeno", email: `${randomUUID()}@x.mx`,
      passwordHash: hashPassword("Otra2026!x"), signatureHash: hashPassword("Firma2026!x"),
      totpSecret: null, totpLastStep: null, activationCodeHash: null, activationExpiresAt: null };
    await store.createUser(ajeno);
    expect((await borrar(s.id, signAccess(ajeno))).status).toBe(403);
    expect((await borrar(randomUUID(), doctor)).status).toBe(404);
    expect(await store.findStudy(s.id)).toBeDefined();
  });
});
