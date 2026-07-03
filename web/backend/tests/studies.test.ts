import { describe, it, expect, vi, beforeAll } from "vitest";

// Mock del cliente de IA: no necesitamos el FastAPI real para probar la orquestación.
vi.mock("../src/services/iaClient.js", () => ({
  iaHealth: async () => true,
  predictEcg: async () => ({
    ok: true,
    prediction: {
      model_version: "1.0.0", predicted_class: "MI",
      confidence: { MI: 0.7, HB: 0.2, Normal: 0.05, PMI: 0.05 },
      anomalies: [{ lead: "V2", label: "Desnivel ST", z: 3.4, bbox: [1, 2, 3, 4] }],
      quality: { is_ecg: true, score: 1, reasons: [] },
    },
  }),
}));

import request from "supertest";
import { app, authToken } from "./helpers.js";

let token: string;
let patientId: string;

beforeAll(async () => {
  token = await authToken();
  const res = await request(app).get("/api/patients").set("Authorization", `Bearer ${token}`);
  patientId = res.body.data[0].id;
});

describe("Estudios + orquestación de IA (TDD)", () => {
  it("sube una imagen, llama a la IA y persiste la predicción", async () => {
    const res = await request(app).post("/api/studies")
      .set("Authorization", `Bearer ${token}`)
      .field("patient_id", patientId)
      .attach("image", Buffer.from("fake-jpeg"), "ecg.jpg");
    expect(res.status).toBe(201);
    expect(res.body.status).toBe("prediagnosticado");
    expect(res.body.prediction.predicted_class).toBe("MI");
  });

  it("rechaza la subida sin imagen con 422", async () => {
    const res = await request(app).post("/api/studies")
      .set("Authorization", `Bearer ${token}`)
      .field("patient_id", patientId);
    expect(res.status).toBe(422);
  });

  it("registra la validación HITL 'authorize' y marca el estudio validado", async () => {
    const created = await request(app).post("/api/studies")
      .set("Authorization", `Bearer ${token}`)
      .field("patient_id", patientId)
      .attach("image", Buffer.from("fake"), "ecg.jpg");
    const studyId = created.body.id;

    const res = await request(app).post(`/api/studies/${studyId}/validate`)
      .set("Authorization", `Bearer ${token}`)
      .send({ action: "authorize" });
    expect(res.status).toBe(200);
    expect(res.body.action).toBe("authorize");
    expect(res.body.final_class).toBe("MI");

    const detail = await request(app).get(`/api/studies/${studyId}`)
      .set("Authorization", `Bearer ${token}`);
    expect(detail.body.status).toBe("validado");
  });

  it("la corrección requiere corrected_class", async () => {
    const created = await request(app).post("/api/studies")
      .set("Authorization", `Bearer ${token}`)
      .field("patient_id", patientId)
      .attach("image", Buffer.from("fake"), "ecg.jpg");
    const res = await request(app).post(`/api/studies/${created.body.id}/validate`)
      .set("Authorization", `Bearer ${token}`)
      .send({ action: "correct" });
    expect(res.status).toBe(422);
  });
});
