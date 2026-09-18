// IP-06: las respuestas reales de la API deben cumplir docs/api/openapi.yaml.
//
// Se valida el cuerpo de cada respuesta contra el esquema que el contrato declara
// para esa ruta, método y código. Los esquemas del contrato no prohíben campos
// extra, así que la prueba detecta campos faltantes con tipo o formato erróneo,
// enumeraciones inválidas y nulos no declarados.
import { describe, it, expect, beforeAll, vi } from "vitest";
import { readFileSync } from "node:fs";
import path from "node:path";
import { parse } from "yaml";
import Ajv from "ajv";
import addFormats from "ajv-formats";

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
import { app, authToken, patientToken } from "./helpers.js";
import { config } from "../src/config.js";

// ---- carga del contrato ----------------------------------------------------
type Json = any;
const spec: Json = parse(readFileSync(path.resolve(__dirname, "../../../docs/api/openapi.yaml"), "utf8"));

/** OpenAPI 3.0 -> JSON Schema: `nullable` se traduce a un tipo que admite null. */
function toJsonSchema(node: Json): Json {
  if (Array.isArray(node)) return node.map(toJsonSchema);
  if (!node || typeof node !== "object") return node;
  const out: Json = {};
  for (const [k, v] of Object.entries(node)) {
    if (k === "nullable" || k === "example") continue;
    out[k] = k === "$ref" ? String(v).replace("#/components/", "openapi#/components/") : toJsonSchema(v);
  }
  if (node.nullable) {
    if (out.$ref || out.allOf) return { anyOf: [out, { type: "null" }] };
    if (out.type) out.type = [out.type, "null"];
    if (out.enum) out.enum = [...out.enum, null];
  }
  return out;
}

const ajv = new Ajv({ strict: false, allErrors: true });
addFormats(ajv);
ajv.addSchema({ $id: "openapi", components: toJsonSchema(spec.components) });

/** Esquema de respuesta declarado en el contrato para (método, ruta, código). */
function responseSchema(method: string, route: string, status: number): Json | undefined {
  let resp = spec.paths[route]?.[method]?.responses?.[String(status)];
  if (!resp) return undefined;
  if (resp.$ref) resp = spec.components.responses[resp.$ref.split("/").pop()];
  const schema = resp.content?.["application/json"]?.schema;
  return schema ? toJsonSchema(schema) : undefined;
}

/** Afirma que la respuesta tiene un código declarado y cumple su esquema. */
function cumpleContrato(method: string, route: string, res: request.Response) {
  const operation = spec.paths[route]?.[method];
  expect(operation, `${method.toUpperCase()} ${route} no está en el contrato`).toBeTruthy();
  expect(Object.keys(operation.responses), `código ${res.status} no declarado`).toContain(String(res.status));
  const schema = responseSchema(method, route, res.status);
  if (!schema) return;
  const validate = ajv.compile(schema);
  const ok = validate(res.body);
  expect(ok, `${method.toUpperCase()} ${route} ${res.status}: ${ajv.errorsText(validate.errors, { separator: "\n" })}`)
    .toBe(true);
}

// ---- recorrido de la API ---------------------------------------------------
let doctor: string;
let paciente: string;
let patientId: string;
let studyId: string;
let rxId: string;
const H = (t: string) => ({ Authorization: `Bearer ${t}` });

beforeAll(async () => {
  doctor = await authToken();
  paciente = await patientToken();
});

describe("Contrato OpenAPI (docs/api/openapi.yaml)", () => {
  it("el validador rechaza respuestas que no cumplen (autoprueba)", () => {
    const falsa = (status: number, body: unknown) => ({ status, body }) as request.Response;
    expect(() => cumpleContrato("get", "/patients", falsa(200, { data: [{ id: "no-uuid", sex: "X" }] }))).toThrow();
    expect(() => cumpleContrato("get", "/medications", falsa(200, { no: "es arreglo" }))).toThrow();
    expect(() => cumpleContrato("get", "/medications", falsa(418, []))).toThrow(/no declarado/);
  });

  it("POST /auth/login con credenciales incorrectas (401)", async () => {
    const res = await request(app).post("/api/auth/login").send({ email: config.specialUser.email, password: "x" });
    cumpleContrato("post", "/auth/login", res);
  });

  it("POST /auth/login con contraseña correcta (200: pide autenticador)", async () => {
    const res = await request(app).post("/api/auth/login")
      .send({ email: config.specialUser.email, password: config.specialUser.password });
    cumpleContrato("post", "/auth/login", res);
  });

  it("POST /auth/mfa/verify con token inválido (401)", async () => {
    const res = await request(app).post("/api/auth/mfa/verify").send({ mfa_token: "x", code: "123456" });
    cumpleContrato("post", "/auth/mfa/verify", res);
  });

  it("GET /me (200 y 401)", async () => {
    cumpleContrato("get", "/me", await request(app).get("/api/me").set(H(doctor)));
    cumpleContrato("get", "/me", await request(app).get("/api/me"));
  });

  it("GET /patients (200 médico, 403 paciente)", async () => {
    const res = await request(app).get("/api/patients").set(H(doctor));
    patientId = res.body.data[0].id;
    cumpleContrato("get", "/patients", res);
    cumpleContrato("get", "/patients", await request(app).get("/api/patients").set(H(paciente)));
  });

  it("POST /patients (201 y 422)", async () => {
    const ok = await request(app).post("/api/patients").set(H(doctor)).send({
      full_name: "Paciente Contrato", sex: "F", birth_date: "1980-05-20",
      email: `contrato-${Date.now()}@cardiodetect.local`, phone: "33 1234 5678",
    });
    cumpleContrato("post", "/patients", ok);
    cumpleContrato("post", "/patients", await request(app).post("/api/patients").set(H(doctor)).send({}));
  });

  it("GET /patients/{id} (200 y 404)", async () => {
    cumpleContrato("get", "/patients/{id}", await request(app).get(`/api/patients/${patientId}`).set(H(doctor)));
    cumpleContrato("get", "/patients/{id}",
      await request(app).get("/api/patients/00000000-0000-0000-0000-000000000000").set(H(doctor)));
  });

  it("POST /studies (201 y 422)", async () => {
    const res = await request(app).post("/api/studies").set(H(doctor)).field("patient_id", patientId)
      .attach("image", Buffer.from([0xff, 0xd8, 0xff, 0xe0]), { filename: "ecg.jpg", contentType: "image/jpeg" });
    studyId = res.body.id;
    cumpleContrato("post", "/studies", res);
    cumpleContrato("post", "/studies", await request(app).post("/api/studies").set(H(doctor)));
  });

  it("GET /studies/{id} (200 y 404)", async () => {
    cumpleContrato("get", "/studies/{id}", await request(app).get(`/api/studies/${studyId}`).set(H(doctor)));
    cumpleContrato("get", "/studies/{id}",
      await request(app).get("/api/studies/00000000-0000-0000-0000-000000000000").set(H(doctor)));
  });

  it("POST /studies/{id}/validate (200 y 422)", async () => {
    cumpleContrato("post", "/studies/{id}/validate",
      await request(app).post(`/api/studies/${studyId}/validate`).set(H(doctor)).send({ action: "correct" }));
    cumpleContrato("post", "/studies/{id}/validate",
      await request(app).post(`/api/studies/${studyId}/validate`).set(H(doctor)).send({ action: "authorize" }));
  });

  it("GET /medications (200)", async () => {
    cumpleContrato("get", "/medications", await request(app).get("/api/medications").set(H(doctor)));
  });

  it("POST /prescriptions y /prescriptions/{id}/sign (201, 401, 200)", async () => {
    const rx = await request(app).post("/api/prescriptions").set(H(doctor)).send({
      patient_id: patientId, diet_recommendations: "Baja en sodio",
      items: [{ medication_key: "0501", dose: "50 mg", frequency: "c/24 h", route: "oral", duration: "30 días" }],
    });
    rxId = rx.body.id;
    cumpleContrato("post", "/prescriptions", rx);
    cumpleContrato("post", "/prescriptions/{id}/sign", await request(app).post(`/api/prescriptions/${rxId}/sign`)
      .set(H(doctor)).send({ signature_password: "mala" }));
    cumpleContrato("post", "/prescriptions/{id}/sign", await request(app).post(`/api/prescriptions/${rxId}/sign`)
      .set(H(doctor)).send({ signature_password: config.specialUser.signaturePassword }));
  });

  it("GET y POST /categories (200, 201 y 409)", async () => {
    cumpleContrato("get", "/categories", await request(app).get("/api/categories").set(H(doctor)));
    cumpleContrato("post", "/categories", await request(app).post("/api/categories").set(H(doctor)).send({ label: "Bloqueo AV contrato" }));
    cumpleContrato("post", "/categories", await request(app).post("/api/categories").set(H(doctor)).send({ label: "Bloqueo AV contrato" }));
  });

  it("GET /notifications (200) y /dashboard/stats (200, 403)", async () => {
    cumpleContrato("get", "/notifications", await request(app).get("/api/notifications").set(H(doctor)));
    cumpleContrato("get", "/dashboard/stats", await request(app).get("/api/dashboard/stats").set(H(doctor)));
    cumpleContrato("get", "/dashboard/stats", await request(app).get("/api/dashboard/stats").set(H(paciente)));
  });

  it("GET /admin/doctors (200 admin, 403 médico)", async () => {
    const { signAccess } = await import("../src/auth/jwt.js");
    const { store } = await import("../src/store/index.js");
    const admin = signAccess((await store.findUserByEmail(config.adminUser.email))!);
    cumpleContrato("get", "/admin/doctors", await request(app).get("/api/admin/doctors").set(H(admin)));
    cumpleContrato("get", "/admin/doctors", await request(app).get("/api/admin/doctors").set(H(doctor)));
  });

  it("hilo de mensajes: /me/messages y /patients/{id}/messages (200, 201, 422)", async () => {
    cumpleContrato("get", "/me/messages", await request(app).get("/api/me/messages").set(H(paciente)));
    cumpleContrato("post", "/me/messages", await request(app).post("/api/me/messages").set(H(paciente))
      .send({ body: "¿Puedo hacer ejercicio?" }));
    cumpleContrato("post", "/me/messages", await request(app).post("/api/me/messages").set(H(paciente)).send({ body: "" }));
    cumpleContrato("post", "/me/messages/read", await request(app).post("/api/me/messages/read").set(H(paciente)));

    cumpleContrato("get", "/patients/{id}/messages",
      await request(app).get(`/api/patients/${patientId}/messages`).set(H(doctor)));
    cumpleContrato("post", "/patients/{id}/messages",
      await request(app).post(`/api/patients/${patientId}/messages`).set(H(doctor)).send({ body: "Sí, caminata ligera." }));
    cumpleContrato("post", "/patients/{id}/messages/read",
      await request(app).post(`/api/patients/${patientId}/messages/read`).set(H(doctor)));
  });

  it("GET /patients/{id}/prescriptions (200)", async () => {
    cumpleContrato("get", "/patients/{id}/prescriptions",
      await request(app).get(`/api/patients/${patientId}/prescriptions`).set(H(doctor)));
  });
});
