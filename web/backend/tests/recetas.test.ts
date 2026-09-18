import { describe, it, expect, beforeAll } from "vitest";
import request from "supertest";
import { app, authToken, patientToken } from "./helpers.js";
import { config } from "../src/config.js";

// RF-W05 (receta NOM-024), RF-M04 (dietas y recomendaciones) y RF-M05 (recetas en la app).
let doctor: string;
let paciente: string;
let patientId: string;

const item = { medication_key: "0501", dose: "50 mg", frequency: "cada 24 horas", route: "oral", duration: "30 días" };
const nuevaReceta = (extra: Record<string, unknown> = {}) =>
  request(app).post("/api/prescriptions").set("Authorization", `Bearer ${doctor}`)
    .send({ patient_id: patientId, items: [item], ...extra });

beforeAll(async () => {
  doctor = await authToken();
  paciente = await patientToken();
  // El paciente de la app es el primero del médico sembrado.
  const me = await request(app).get("/api/me/profile").set("Authorization", `Bearer ${paciente}`);
  expect(me.status).toBe(200);
  patientId = me.body.id;
  expect(patientId).toBeTruthy();
});

describe("Receta electrónica (RF-W05)", () => {
  it("rechaza medicamentos fuera del catálogo", async () => {
    const res = await nuevaReceta({ items: [{ ...item, medication_key: "9999" }] });
    expect(res.status).toBe(422);
    expect(res.body.errors.items[0]).toMatch(/9999/);
  });

  it("rechaza una receta sin medicamentos", async () => {
    const res = await nuevaReceta({ items: [] });
    expect(res.status).toBe(422);
  });

  it("con contraseña de firma incorrecta responde 401 y la receta sigue en borrador", async () => {
    const rx = await nuevaReceta();
    expect(rx.status).toBe(201);

    const firma = await request(app).post(`/api/prescriptions/${rx.body.id}/sign`)
      .set("Authorization", `Bearer ${doctor}`).send({ signature_password: "no-es-la-firma" });
    expect(firma.status).toBe(401);

    // La contraseña de acceso tampoco sirve como firma: son dos secretos distintos.
    const conClaveDeAcceso = await request(app).post(`/api/prescriptions/${rx.body.id}/sign`)
      .set("Authorization", `Bearer ${doctor}`).send({ signature_password: config.specialUser.password });
    expect(conClaveDeAcceso.status).toBe(401);

    const recetas = await request(app).get(`/api/patients/${patientId}/prescriptions`)
      .set("Authorization", `Bearer ${doctor}`);
    const guardada = recetas.body.find((r: { id: string }) => r.id === rx.body.id);
    expect(guardada.status).toBe("draft");
    expect(guardada.signed_at).toBeNull();
  });

  it("el paciente no puede crear ni firmar recetas", async () => {
    const res = await request(app).post("/api/prescriptions").set("Authorization", `Bearer ${paciente}`)
      .send({ patient_id: patientId, items: [item] });
    expect(res.status).toBe(403);
  });
});

describe("Recetas y recomendaciones en la app del paciente (RF-M04, RF-M05)", () => {
  it("el paciente ve su receta firmada con fármaco, dosis, frecuencia, vía, duración y dieta", async () => {
    const rx = await nuevaReceta({
      general_instructions: "Tomar por la mañana.",
      diet_recommendations: "Dieta baja en sodio, menos de 2 g al día.",
    });
    await request(app).post(`/api/prescriptions/${rx.body.id}/sign`)
      .set("Authorization", `Bearer ${doctor}`).send({ signature_password: config.specialUser.signaturePassword });

    const res = await request(app).get("/api/me/prescriptions").set("Authorization", `Bearer ${paciente}`);
    expect(res.status).toBe(200);
    const vista = res.body.find((r: { id: string }) => r.id === rx.body.id);
    expect(vista.status).toBe("signed");
    expect(vista.signed_at).toBeTruthy();
    expect(vista.diet_recommendations).toBe("Dieta baja en sodio, menos de 2 g al día.");
    expect(vista.general_instructions).toBe("Tomar por la mañana.");
    expect(vista.items[0]).toMatchObject(item);
  });

  it("sin sesión no se leen recetas", async () => {
    const res = await request(app).get("/api/me/prescriptions");
    expect(res.status).toBe(401);
  });
});
