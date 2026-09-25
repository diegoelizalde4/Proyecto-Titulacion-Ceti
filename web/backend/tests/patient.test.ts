import { describe, it, expect, vi, beforeAll } from "vitest";

// La app móvil (paciente) sube su propio ECG -> la IA se mockea.
vi.mock("../src/services/iaClient.js", () => ({
  iaHealth: async () => true,
  predictEcg: async () => ({
    ok: true,
    prediction: {
      model_version: "1.0.0", predicted_class: "Normal",
      confidence: { MI: 0.05, HB: 0.05, Normal: 0.85, PMI: 0.05 },
      anomalies: [], signals: {}, quality: { is_ecg: true, score: 1, reasons: [] },
    },
  }),
}));

import request from "supertest";
import { app, patientToken } from "./helpers.js";
import { config } from "../src/config.js";

let token: string;

beforeAll(async () => {
  token = await patientToken();
});

describe("Flujo del paciente / app móvil (TDD)", () => {
  it("en un teléfono nuevo, la contraseña sola no da sesión (segundo factor)", async () => {
    const res = await request(app).post("/api/auth/login")
      .send({ email: config.patientUser.email, password: config.patientUser.password });
    expect(res.status).toBe(200);
    expect(res.body.access_token).toBeUndefined();
    expect(res.body.mfa_setup_required).toBe(true);
  });

  it("ve su perfil/expediente vinculado", async () => {
    const res = await request(app).get("/api/me/profile").set("Authorization", `Bearer ${token}`);
    expect(res.status).toBe(200);
    expect(res.body.record_number).toBeTruthy();
  });

  it("ve sus propios estudios, sin el prediagnóstico de la IA (lo revisa su médico)", async () => {
    const res = await request(app).get("/api/me/studies").set("Authorization", `Bearer ${token}`);
    expect(res.status).toBe(200);
    expect(Array.isArray(res.body)).toBe(true);
    expect(res.body.length).toBeGreaterThan(0);
    expect(res.body[0].prediction).toBeUndefined();
    expect(res.body[0].review).toBe("en_revision");
  });

  it("sube su propio ECG sin patient_id (usa su expediente)", async () => {
    const res = await request(app).post("/api/studies")
      .set("Authorization", `Bearer ${token}`)
      .attach("image", Buffer.from("fake"), "ecg.jpg");
    expect(res.status).toBe(201);
    expect(res.body.status).toBe("prediagnosticado");
  });

  it("NO puede acceder a la lista de pacientes del médico (RBAC)", async () => {
    const res = await request(app).get("/api/patients").set("Authorization", `Bearer ${token}`);
    expect(res.status).toBe(403);
  });
});
