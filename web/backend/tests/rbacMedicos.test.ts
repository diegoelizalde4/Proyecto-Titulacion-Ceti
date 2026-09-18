import { describe, it, expect, beforeAll } from "vitest";
import { randomUUID } from "node:crypto";
import request from "supertest";
import { app, authToken, patientToken } from "./helpers.js";
import { store } from "../src/store/index.js";
import { hashPassword } from "../src/auth/password.js";
import { signAccess } from "../src/auth/jwt.js";
import type { UserAuth } from "../src/types.js";

// RNF-03: un médico sólo ve a los pacientes vinculados a su perfil. El almacén de
// pruebas trae un solo médico; se agrega un segundo directamente en memoria.
let tokenA: string;
let tokenB: string;
let patientId: string;
let studyId: string;
let rxId: string;

beforeAll(async () => {
  tokenA = await authToken();
  const doctorB: UserAuth = {
    id: randomUUID(), role: "doctor", full_name: "Dra. Otra Consulta", email: "otra@cardiodetect.local",
    passwordHash: hashPassword("Otra2026!"), signatureHash: hashPassword("FirmaOtra2026!"),
    totpSecret: null, totpLastStep: null, activationCodeHash: null, activationExpiresAt: null,
  };
  (store as unknown as { users: UserAuth[] }).users.push(doctorB);
  tokenB = signAccess(doctorB);

  const pacientes = await request(app).get("/api/patients").set("Authorization", `Bearer ${tokenA}`);
  patientId = pacientes.body.data[0].id;

  // El paciente sembrado de la app pertenece al médico A y ya trae un estudio.
  const estudios = await request(app).get("/api/me/studies").set("Authorization", `Bearer ${await patientToken()}`);
  studyId = estudios.body[0]?.id ?? estudios.body.data?.[0]?.id;

  const rx = await request(app).post("/api/prescriptions").set("Authorization", `Bearer ${tokenA}`)
    .send({ patient_id: patientId, items: [{ medication_key: "0501", dose: "50 mg", frequency: "cada 24 h",
      route: "oral", duration: "30 días" }] });
  rxId = rx.body.id;
});

describe("Control de acceso entre médicos (RNF-03)", () => {
  it("la lista del segundo médico no incluye pacientes ajenos", async () => {
    const res = await request(app).get("/api/patients").set("Authorization", `Bearer ${tokenB}`);
    expect(res.status).toBe(200);
    expect(res.body.data.map((p: { id: string }) => p.id)).not.toContain(patientId);
  });

  const casos: Array<[string, () => request.Test]> = [
    ["abrir el expediente", () => request(app).get(`/api/patients/${patientId}`)],
    ["editar la ficha", () => request(app).put(`/api/patients/${patientId}`).send({ phone: "33 0000 0000" })],
    ["leer las notas", () => request(app).get(`/api/patients/${patientId}/notes`)],
    ["escribir una nota", () => request(app).post(`/api/patients/${patientId}/notes`).send({ body: "intrusión" })],
    ["listar archivos", () => request(app).get(`/api/patients/${patientId}/files`)],
    ["listar recetas", () => request(app).get(`/api/patients/${patientId}/prescriptions`)],
    ["leer el hilo de mensajes", () => request(app).get(`/api/patients/${patientId}/messages`)],
    ["escribir en el hilo", () => request(app).post(`/api/patients/${patientId}/messages`).send({ body: "intrusión" })],
    ["generar código de activación", () => request(app).post(`/api/patients/${patientId}/activation-code`)],
    ["abrir un estudio", () => request(app).get(`/api/studies/${studyId}`)],
    ["validar un estudio", () => request(app).post(`/api/studies/${studyId}/validate`).send({ action: "authorize" })],
    ["firmar una receta ajena", () => request(app).post(`/api/prescriptions/${rxId}/sign`).send({ signature_password: "FirmaOtra2026!" })],
  ];

  it.each(casos)("no puede %s de un paciente ajeno", async (_nombre, peticion) => {
    const res = await peticion().set("Authorization", `Bearer ${tokenB}`);
    expect([403, 404]).toContain(res.status);
    expect(JSON.stringify(res.body)).not.toContain("María");
  });

  it("no puede recetar ni agendar a un paciente ajeno", async () => {
    const rx = await request(app).post("/api/prescriptions").set("Authorization", `Bearer ${tokenB}`)
      .send({ patient_id: patientId, items: [{ medication_key: "0501", dose: "50 mg", frequency: "cada 24 h",
        route: "oral", duration: "30 días" }] });
    expect(rx.status).toBe(422);

    const cita = await request(app).post("/api/appointments").set("Authorization", `Bearer ${tokenB}`)
      .send({ patient_id: patientId, date: "2030-01-07", time: "10:00" });
    expect(cita.status).toBe(422);
  });

  it("no puede subir un ECG al expediente de un paciente ajeno", async () => {
    const res = await request(app).post("/api/studies").set("Authorization", `Bearer ${tokenB}`)
      .field("patient_id", patientId)
      .attach("image", Buffer.from([0xff, 0xd8, 0xff, 0xe0, 1, 2, 3]), "ecg.jpg");
    expect([403, 404, 422]).toContain(res.status);
  });

  // Garantiza que los 403/404 de arriba vienen del control de acceso y no de ids inexistentes.
  it("el médico titular conserva el acceso a los mismos recursos", async () => {
    expect(studyId).toBeTruthy();
    expect(rxId).toBeTruthy();
    const auth = { Authorization: `Bearer ${tokenA}` };
    expect((await request(app).get(`/api/patients/${patientId}`).set(auth)).status).toBe(200);
    expect((await request(app).get(`/api/patients/${patientId}/notes`).set(auth)).status).toBe(200);
    expect((await request(app).get(`/api/studies/${studyId}`).set(auth)).status).toBe(200);
  });
});
