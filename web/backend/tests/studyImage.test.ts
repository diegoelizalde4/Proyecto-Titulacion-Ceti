import { describe, it, expect, vi, beforeAll, afterAll } from "vitest";
import { mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";

// Directorio temporal aislado para no ensuciar el repo al probar el almacén.
const dir = await mkdtemp(path.join(tmpdir(), "cardiodetect-img-"));
process.env.IMAGE_DIR = dir;

vi.mock("../src/services/iaClient.js", () => ({
  iaHealth: async () => true,
  predictEcg: async () => ({
    ok: true,
    prediction: {
      model_version: "1.0.0", predicted_class: "MI",
      confidence: { MI: 0.7, HB: 0.2, Normal: 0.05, PMI: 0.05 },
      anomalies: [], quality: { is_ecg: true, score: 1, reasons: [] },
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

afterAll(async () => {
  await rm(dir, { recursive: true, force: true });
});

// P0-1: antes, la imagen subida se descartaba y image_url apuntaba a un archivo
// inexistente, así que el médico no podía ver el trazado que debía validar.
describe("Persistencia de la imagen del ECG", () => {
  it("guarda la imagen al subir el estudio y la sirve con un enlace firmado", async () => {
    const pixels = Buffer.from("fake-jpeg-bytes-de-un-ecg");
    const created = await request(app).post("/api/studies")
      .set("Authorization", `Bearer ${token}`)
      .field("patient_id", patientId)
      .attach("image", pixels, { filename: "ecg.jpg", contentType: "image/jpeg" });

    expect(created.status).toBe(201);
    // La URL apunta al backend y lleva el token corto ligado al estudio.
    expect(created.body.image_url).toMatch(new RegExp(`^/api/studies/${created.body.id}/image\\?t=`));
    // La clave interna del almacén no se filtra al cliente.
    expect(created.body.image_key).toBeUndefined();

    const url = created.body.image_url;
    const img = await request(app).get(url);
    expect(img.status).toBe(200);
    expect(img.headers["content-type"]).toContain("image/jpeg");
    expect(Buffer.from(img.body)).toEqual(pixels);
  });

  it("rechaza el acceso a la imagen sin token válido", async () => {
    const created = await request(app).post("/api/studies")
      .set("Authorization", `Bearer ${token}`)
      .field("patient_id", patientId)
      .attach("image", Buffer.from("otro"), { filename: "ecg.jpg", contentType: "image/jpeg" });

    const sinToken = await request(app).get(`/api/studies/${created.body.id}/image`);
    expect(sinToken.status).toBe(401);

    const tokenFalso = await request(app)
      .get(`/api/studies/${created.body.id}/image?t=no-es-un-token`);
    expect(tokenFalso.status).toBe(401);
  });

  it("un token emitido para otro estudio no sirve", async () => {
    const a = await request(app).post("/api/studies")
      .set("Authorization", `Bearer ${token}`)
      .field("patient_id", patientId)
      .attach("image", Buffer.from("a"), { filename: "a.jpg", contentType: "image/jpeg" });
    const b = await request(app).post("/api/studies")
      .set("Authorization", `Bearer ${token}`)
      .field("patient_id", patientId)
      .attach("image", Buffer.from("b"), { filename: "b.jpg", contentType: "image/jpeg" });

    const tokenDeB = String(b.body.image_url).split("t=")[1];
    const cruzado = await request(app).get(`/api/studies/${a.body.id}/image?t=${tokenDeB}`);
    expect(cruzado.status).toBe(401);
  });

  it("rechaza formatos no soportados con 415", async () => {
    const res = await request(app).post("/api/studies")
      .set("Authorization", `Bearer ${token}`)
      .field("patient_id", patientId)
      .attach("image", Buffer.from("%PDF-1.4"), { filename: "doc.pdf", contentType: "application/pdf" });
    expect(res.status).toBe(415);
  });

  it("conserva la imagen aunque la IA falle (estudio reintentable)", async () => {
    const iaClient = await import("../src/services/iaClient.js");
    const spy = vi.spyOn(iaClient, "predictEcg").mockResolvedValueOnce({
      ok: false, status: 503, error: "ia_unreachable", message: "IA caída",
    } as any);

    const created = await request(app).post("/api/studies")
      .set("Authorization", `Bearer ${token}`)
      .field("patient_id", patientId)
      .attach("image", Buffer.from("ecg-sin-ia"), { filename: "ecg.jpg", contentType: "image/jpeg" });

    expect(created.status).toBe(201);
    expect(created.body.status).toBe("no_procesado");
    // Lo importante: el trazado sigue disponible para reintentar.
    const img = await request(app).get(created.body.image_url);
    expect(img.status).toBe(200);
    spy.mockRestore();
  });
});
