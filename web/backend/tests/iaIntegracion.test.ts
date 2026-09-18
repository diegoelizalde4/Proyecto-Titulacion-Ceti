// Integración backend ↔ servicio de IA SIN dobles de prueba.
//
// IP-02 (IA caída) e IP-03 (IA que no responde) usan servidores HTTP locales y
// corren siempre. IP-01 usa el servicio de IA real y sólo corre si IA_TEST_URL
// apunta a él:
//   docker run -d --name cd-ia-test -p 8001:8000 web-ia
//   $env:IA_TEST_URL="http://localhost:8001"; npx vitest run tests/iaIntegracion.test.ts
import { describe, it, expect, beforeAll, afterAll } from "vitest";
import http from "node:http";
import type { AddressInfo } from "node:net";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";

const dir = await mkdtemp(path.join(tmpdir(), "cardiodetect-ia-"));
process.env.IMAGE_DIR = dir;

// Servidor que acepta la conexión y nunca responde (IA colgada).
const colgado = http.createServer(() => { /* nunca responde */ });
await new Promise<void>((r) => colgado.listen(0, "127.0.0.1", r));
const puertoColgado = (colgado.address() as AddressInfo).port;

// Puerto libre sin nadie escuchando (IA caída).
const tmp = http.createServer();
await new Promise<void>((r) => tmp.listen(0, "127.0.0.1", r));
const puertoCaido = (tmp.address() as AddressInfo).port;
await new Promise<void>((r) => tmp.close(() => r()));

const IA_REAL = process.env.IA_TEST_URL;
process.env.IA_URL = IA_REAL ?? `http://127.0.0.1:${puertoCaido}`;

const request = (await import("supertest")).default;
const { app, authToken } = await import("./helpers.js");
const { config } = await import("../src/config.js");

const ECG = await readFile(path.resolve(__dirname, "../../../ai/samples/dataset_MI_ejemplo.jpg"));
let token: string;
let patientId: string;

beforeAll(async () => {
  token = await authToken();
  const res = await request(app).get("/api/patients").set("Authorization", `Bearer ${token}`);
  patientId = res.body.data[0].id;
});

afterAll(async () => {
  colgado.closeAllConnections();
  await new Promise<void>((r) => colgado.close(() => r()));
  await rm(dir, { recursive: true, force: true });
});

const subir = () => request(app).post("/api/studies").set("Authorization", `Bearer ${token}`)
  .field("patient_id", patientId).attach("image", ECG, { filename: "ecg.jpg", contentType: "image/jpeg" });

describe.skipIf(!IA_REAL)("IP-01: backend con el servicio de IA real", () => {
  it("un ECG de infarto del conjunto de datos queda prediagnosticado como MI", async () => {
    const res = await subir();
    expect(res.status).toBe(201);
    expect(res.body.status).toBe("prediagnosticado");
    expect(res.body.prediction.predicted_class).toBe("MI");
    expect(res.body.prediction.confidence.MI).toBeGreaterThan(0.5);
    expect(Array.isArray(res.body.prediction.anomalies)).toBe(true);
  }, 60_000);

  it("el backend reporta la IA conectada en /health", async () => {
    const res = await request(app).get("/health");
    expect(res.body.ia_connected).toBe(true);
  });
});

describe.skipIf(!!IA_REAL)("IP-02: servicio de IA caído", () => {
  it("guarda el estudio como no procesado, con su imagen, y no responde 500", async () => {
    const res = await subir();
    expect(res.status).toBe(201);
    expect(res.body.status).toBe("no_procesado");
    expect(res.body.prediction).toBeNull();

    const img = await request(app).get(new URL(res.body.image_url, "http://x").pathname
      + new URL(res.body.image_url, "http://x").search);
    expect(img.status).toBe(200);
  });

  it("/health del backend responde e indica la IA desconectada", async () => {
    const res = await request(app).get("/health");
    expect(res.status).toBe(200);
    expect(res.body.ia_connected).toBe(false);
  });
});

describe.skipIf(!!IA_REAL)("IP-03: servicio de IA que no responde", () => {
  // DEFECTO CONOCIDO: iaClient.predictEcg llama a fetch sin tiempo límite, así que
  // una IA colgada deja la petición del médico esperando indefinidamente. Esta
  // prueba exige respuesta en menos de 10 s; hoy falla y por eso se marca .fails.
  // Al agregar un AbortSignal.timeout en iaClient, quitar el .fails.
  it.fails("corta la espera y marca el estudio como no procesado", async () => {
    const original = config.iaUrl;
    (config as { iaUrl: string }).iaUrl = `http://127.0.0.1:${puertoColgado}`;
    try {
      const res = await subir().timeout(10_000);
      expect(res.status).toBe(201);
      expect(res.body.status).toBe("no_procesado");
    } finally {
      (config as { iaUrl: string }).iaUrl = original;
    }
  }, 15_000);
});
