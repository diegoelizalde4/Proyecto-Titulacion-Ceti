// Mensajes entre el paciente y su equipo médico (un hilo por paciente).
//
// Lo que hay que garantizar: el hilo es el mismo para los dos lados, el anclaje
// no puede apuntar a otro expediente, cada parte ve sólo lo suyo como "sin leer"
// y un médico sin acceso al paciente no entra al hilo.
import { describe, it, expect, beforeAll } from "vitest";
import { randomUUID } from "node:crypto";
import request from "supertest";
import { app, authToken, patientToken } from "./helpers.js";
import { store } from "../src/store/index.js";
import { hashPassword } from "../src/auth/password.js";
import { signAccess } from "../src/auth/jwt.js";
import { config } from "../src/config.js";
import type { UserAuth } from "../src/types.js";

let medico: string;
let paciente: string;
let ajeno: string;
let patientId: string;
let studyId: string;

const H = (t: string) => ({ Authorization: `Bearer ${t}` });

beforeAll(async () => {
  medico = await authToken();
  paciente = await patientToken();

  const doctorB: UserAuth = {
    id: randomUUID(), role: "doctor", full_name: "Dr. Sin Acceso", email: `sinacceso-${randomUUID()}@cardiodetect.local`,
    passwordHash: hashPassword("Otra2026!"), signatureHash: hashPassword("FirmaOtra2026!"),
    totpSecret: null, totpLastStep: null, activationCodeHash: null, activationExpiresAt: null,
  };
  await store.createUser(doctorB);
  ajeno = signAccess(doctorB);

  const cuenta = await store.findUserByEmail(config.patientUser.email);
  patientId = (await store.patientByUser(cuenta!.id))!.id;
  const estudios = await request(app).get("/api/me/studies").set(H(paciente));
  studyId = estudios.body[0].id;
});

describe("Mensajes entre paciente y médico", () => {
  it("el hilo empieza vacío", async () => {
    const res = await request(app).get("/api/me/messages").set(H(paciente));
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ unread: 0, data: [] });
  });

  it("el paciente escribe anclando su ECG y el médico lo ve con el anclaje resuelto", async () => {
    const enviado = await request(app).post("/api/me/messages").set(H(paciente))
      .send({ body: "¿Qué significa lo que salió en mi electrocardiograma?", study_id: studyId });
    expect(enviado.status).toBe(201);
    expect(enviado.body.sender_role).toBe("patient");

    const hilo = await request(app).get(`/api/patients/${patientId}/messages`).set(H(medico));
    expect(hilo.status).toBe(200);
    expect(hilo.body.unread).toBe(1);
    const [m] = hilo.body.data;
    expect(m.body).toContain("electrocardiograma");
    expect(m.sender_name).toBe(config.patientUser.fullName);
    expect(m.anchor).toMatchObject({ kind: "study", id: studyId });
    expect(m.anchor.label).toMatch(/^ECG del /);
  });

  it("el mensaje del paciente llega a la campana del médico", async () => {
    const res = await request(app).get("/api/notifications").set(H(medico));
    const aviso = res.body.data.find((n: { type: string }) => n.type === "message");
    expect(aviso).toBeTruthy();
    expect(aviso.link).toContain(patientId);
  });

  it("el médico responde y el paciente lo ve como sin leer; sus propios mensajes no cuentan", async () => {
    const enviado = await request(app).post(`/api/patients/${patientId}/messages`).set(H(medico))
      .send({ body: "Lo revisamos en tu cita del jueves. Sigue con el medicamento." });
    expect(enviado.status).toBe(201);
    expect(enviado.body.sender_role).toBe("doctor");

    const hilo = await request(app).get("/api/me/messages").set(H(paciente));
    expect(hilo.body.data).toHaveLength(2);
    expect(hilo.body.unread).toBe(1); // sólo el del médico
    expect(hilo.body.data[1].sender_name).toBe(config.specialUser.fullName);
  });

  it("marcar leído sólo afecta a los mensajes de la otra parte", async () => {
    const leidos = await request(app).post("/api/me/messages/read").set(H(paciente));
    expect(leidos.body.read).toBe(1);

    expect((await request(app).get("/api/me/messages").set(H(paciente))).body.unread).toBe(0);
    // El del paciente sigue sin leer para el médico.
    expect((await request(app).get(`/api/patients/${patientId}/messages`).set(H(medico))).body.unread).toBe(1);
  });

  it("no se puede anclar un estudio de otro expediente", async () => {
    const otro = await request(app).post("/api/patients").set(H(medico)).send({
      full_name: "Paciente Ajeno", sex: "M", birth_date: "1975-01-01",
      email: `ajeno-${Date.now()}@cardiodetect.local`, phone: "33 1234 5678",
    });
    expect(otro.status).toBe(201);
    const res = await request(app).post(`/api/patients/${otro.body.id}/messages`).set(H(medico))
      .send({ body: "anclaje cruzado", study_id: studyId });
    expect(res.status).toBe(404);
    expect((await request(app).get(`/api/patients/${otro.body.id}/messages`).set(H(medico))).body.data).toHaveLength(0);
  });

  it("rechaza el mensaje vacío y el demasiado largo", async () => {
    for (const body of ["   ", "x".repeat(2001)]) {
      const res = await request(app).post("/api/me/messages").set(H(paciente)).send({ body });
      expect(res.status).toBe(422);
      expect(res.body.errors.body).toBeTruthy();
    }
  });

  it("un médico sin acceso al paciente no lee ni escribe en el hilo", async () => {
    expect((await request(app).get(`/api/patients/${patientId}/messages`).set(H(ajeno))).status).toBe(404);
    expect((await request(app).post(`/api/patients/${patientId}/messages`).set(H(ajeno))
      .send({ body: "intrusión" })).status).toBe(404);
    expect((await request(app).post(`/api/patients/${patientId}/messages/read`).set(H(ajeno))).status).toBe(404);
  });

  it("al compartir el paciente, el otro médico entra al mismo hilo", async () => {
    const cuenta = await store.findUserByEmail(config.patientUser.email);
    const yo = (await store.findUserByEmail(config.specialUser.email))!;
    const nuevo = (await store.listDoctors()).find((d) => d.id !== yo.id && d.email.startsWith("sinacceso-"))!;
    await store.sharePatient(patientId, nuevo.id);

    const hilo = await request(app).get(`/api/patients/${patientId}/messages`).set(H(ajeno));
    expect(hilo.status).toBe(200);
    expect(hilo.body.data.length).toBeGreaterThanOrEqual(2);
    expect(cuenta).toBeTruthy();
  });

  it("sin sesión no hay hilo", async () => {
    expect((await request(app).get("/api/me/messages")).status).toBe(401);
    expect((await request(app).get(`/api/patients/${patientId}/messages`)).status).toBe(401);
  });
});
