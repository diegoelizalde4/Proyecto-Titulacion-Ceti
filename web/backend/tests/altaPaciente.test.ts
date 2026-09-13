import { describe, it, expect, beforeAll } from "vitest";
import request from "supertest";
import { app, authToken } from "./helpers.js";
import { config } from "../src/config.js";
import { ageFrom } from "../src/services/patients.js";
import { currentStep, hotp, totpCode } from "../src/auth/totp.js";

let token: string;
const auth = () => ({ Authorization: `Bearer ${token}` });

const NEW_PATIENT = {
  full_name: "Rosa Martínez Jiménez",
  sex: "F",
  birth_date: "1971-05-20",
  email: "rosa.martinez@correo.mx",
  phone: "33 2222 1111",
  curp: "maxr710520mjlrmsa4",
  blood_type: "O+",
  marital_status: "Casado(a)",
  occupation: "Docente",
  address: "Av. Juárez 100, Guadalajara, Jal.",
  emergency_contact_name: "Pedro Martínez",
  emergency_contact_relationship: "Esposo",
  emergency_contact_phone: "33 3333 4444",
  weight_kg: 68.5,
  height_cm: 160,
  background: ["Hipertensión"],
  family_history: ["Cardiopatía isquémica (padre)"],
  allergies: ["Penicilina"],
  current_medications: ["Losartán 50 mg c/24 h"],
};

const createPatient = (body: Record<string, unknown>) => request(app).post("/api/patients").set(auth()).send(body);
const start = (email: string, code: string) => request(app).post("/api/auth/activation/start").send({ email, code });
const complete = (body: Record<string, unknown>) => request(app).post("/api/auth/activation/complete").send(body);

beforeAll(async () => {
  token = await authToken();
});

describe("Alta de paciente por el médico", () => {
  it("guarda la ficha, asigna expediente y entrega el código de activación una sola vez", async () => {
    const res = await createPatient(NEW_PATIENT);
    expect(res.status).toBe(201);
    expect(res.body.record_number).toMatch(/^EXP-\d{6}$/);
    expect(res.body.age).toBe(ageFrom(NEW_PATIENT.birth_date));
    expect(res.body.curp).toBe("MAXR710520MJLRMSA4");
    expect(res.body.family_history).toEqual(NEW_PATIENT.family_history);
    expect(res.body.weight_kg).toBe(68.5);
    expect(res.body.account_status).toBe("pendiente");
    expect(res.body.activation.code).toMatch(/^[A-Z0-9]{4}-[A-Z0-9]{4}$/);

    const detail = await request(app).get(`/api/patients/${res.body.id}`).set(auth());
    expect(detail.body.account_status).toBe("pendiente");
    expect(detail.body.activation).toBeUndefined();
    expect(detail.body.emergency_contact_relationship).toBe("Esposo");

    const list = await request(app).get("/api/patients?search=rosa").set(auth());
    expect(list.body.data).toHaveLength(1);
  });

  it("exige correo y valida la ficha", async () => {
    const { email: _omit, ...withoutEmail } = NEW_PATIENT;
    const missing = await createPatient({ ...withoutEmail, full_name: "Otro Paciente" });
    expect(missing.status).toBe(422);
    expect(missing.body.errors.email).toBeTruthy();

    const bad = await createPatient({ ...NEW_PATIENT, email: "otro@correo.mx", curp: "ABC", blood_type: "Z+", height_cm: 1.6 });
    expect(bad.status).toBe(422);
    expect(Object.keys(bad.body.errors)).toEqual(expect.arrayContaining(["curp", "blood_type", "height_cm"]));
  });

  it("no repite un correo que ya tiene cuenta", async () => {
    const res = await createPatient({ ...NEW_PATIENT, email: config.patientUser.email });
    expect(res.status).toBe(409);
    expect(res.body.errors.email).toBeTruthy();
  });

  it("sólo el médico da de alta pacientes", async () => {
    const res = await request(app).post("/api/patients").send(NEW_PATIENT);
    expect(res.status).toBe(401);
  });
});

describe("Primer acceso del paciente en la app", () => {
  it("activa la cuenta con contraseña y autenticador; el teléfono queda de confianza", async () => {
    const email = "luis.perez@correo.mx";
    const created = await createPatient({ ...NEW_PATIENT, full_name: "Luis Pérez Soto", sex: "M", email, curp: "" });
    const code: string = created.body.activation.code;

    // Sin activar no hay contraseña con la que entrar.
    expect((await request(app).post("/api/auth/login").send({ email, password: "cualquiera1" })).status).toBe(401);

    expect((await start(email, "ZZZZ-ZZZZ")).status).toBe(401);
    const started = await start(email, code.toLowerCase().replace("-", " "));
    expect(started.status).toBe(200);
    expect(started.body.full_name).toBe("Luis Pérez Soto");
    const { activation_token, secret } = started.body;

    const weak = await complete({ activation_token, password: "corta", code: totpCode(secret) });
    expect(weak.status).toBe(422);
    expect(weak.body.errors.password).toBeTruthy();

    const wrong = await complete({ activation_token, password: "Corazon2026", code: hotp(secret, currentStep() + 5) });
    expect(wrong.status).toBe(401);

    const done = await complete({ activation_token, password: "Corazon2026", code: totpCode(secret), device_name: "Galaxy" });
    expect(done.status).toBe(200);
    expect(done.body.user.role).toBe("patient");
    expect(done.body.device_token).toBeTruthy();

    const profile = await request(app).get("/api/me/profile").set("Authorization", `Bearer ${done.body.access_token}`);
    expect(profile.body.record_number).toBe(created.body.record_number);

    const again = await request(app).post("/api/auth/login")
      .send({ email, password: "Corazon2026", device_token: done.body.device_token });
    expect(again.body.access_token).toBeTruthy();

    const detail = await request(app).get(`/api/patients/${created.body.id}`).set(auth());
    expect(detail.body.account_status).toBe("activa");

    // Cuenta activa: ni el código viejo ni uno nuevo sirven.
    expect((await start(email, code)).status).toBe(401);
    expect((await request(app).post(`/api/patients/${created.body.id}/activation-code`).set(auth())).status).toBe(409);
    expect((await complete({ activation_token, password: "Corazon2026", code: totpCode(secret) })).status).toBe(409);
  });

  it("un código nuevo invalida el anterior", async () => {
    const email = "carmen.ruiz@correo.mx";
    const created = await createPatient({ ...NEW_PATIENT, full_name: "Carmen Ruiz Díaz", email, curp: "" });
    const oldCode = created.body.activation.code;

    const renewed = await request(app).post(`/api/patients/${created.body.id}/activation-code`).set(auth());
    expect(renewed.status).toBe(200);
    expect(renewed.body.activation.code).not.toBe(oldCode);

    expect((await start(email, oldCode)).status).toBe(401);
    expect((await start(email, renewed.body.activation.code)).status).toBe(200);
  });

  it("crea la cuenta de un paciente registrado antes, cuando ya tiene correo", async () => {
    const list = await request(app).get("/api/patients?search=José").set(auth());
    const jose = list.body.data[0];

    const noEmail = await request(app).post(`/api/patients/${jose.id}/activation-code`).set(auth());
    expect(noEmail.status).toBe(422);

    await request(app).put(`/api/patients/${jose.id}`).set(auth()).send({ email: "jose.ramirez@correo.mx" });
    const issued = await request(app).post(`/api/patients/${jose.id}/activation-code`).set(auth());
    expect(issued.status).toBe(200);
    expect((await start("jose.ramirez@correo.mx", issued.body.activation.code)).status).toBe(200);
  });
});
