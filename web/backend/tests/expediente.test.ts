import { describe, it, expect, beforeAll, afterAll } from "vitest";
import { mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";

// Directorio temporal aislado para los archivos del expediente.
const dir = await mkdtemp(path.join(tmpdir(), "cardiodetect-exp-"));
process.env.IMAGE_DIR = dir;

import request from "supertest";
import { app, authToken } from "./helpers.js";
import { config } from "../src/config.js";
import { ageFrom } from "../src/services/patients.js";

const PDF = Buffer.concat([Buffer.from("%PDF-1.4\n"), Buffer.from("laboratorio de prueba")]);
const PNG = Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), Buffer.from("png")]);

/** supertest no bufferiza PDF por defecto: se recoge el cuerpo a mano. */
const binary = (res: any, cb: (err: Error | null, body: Buffer) => void) => {
  const chunks: Buffer[] = [];
  res.on("data", (c: Buffer) => chunks.push(c));
  res.on("end", () => cb(null, Buffer.concat(chunks)));
};

let token: string;
let patientId: string;
const auth = () => ({ Authorization: `Bearer ${token}` });

beforeAll(async () => {
  token = await authToken();
  const res = await request(app).get("/api/patients").set(auth());
  patientId = res.body.data[0].id;
});

afterAll(async () => {
  await rm(dir, { recursive: true, force: true });
});

describe("Edición de datos del paciente", () => {
  it("guarda contacto y calcula la edad a partir de la fecha de nacimiento", async () => {
    const res = await request(app).put(`/api/patients/${patientId}`).set(auth()).send({
      birth_date: "1990-01-15",
      phone: "33 1234 5678",
      emergency_contact_name: "Luis López",
      emergency_contact_phone: "3398765432",
    });
    expect(res.status).toBe(200);
    expect(res.body.birth_date).toBe("1990-01-15");
    expect(res.body.age).toBe(ageFrom("1990-01-15"));
    expect(res.body.emergency_contact_name).toBe("Luis López");

    const detail = await request(app).get(`/api/patients/${patientId}`).set(auth());
    expect(detail.body.phone).toBe("33 1234 5678");
    expect(detail.body.age).toBe(ageFrom("1990-01-15"));
  });

  it("un campo vacío se borra (null)", async () => {
    const res = await request(app).put(`/api/patients/${patientId}`).set(auth()).send({ phone: "" });
    expect(res.status).toBe(200);
    expect(res.body.phone).toBeNull();
  });

  it("rechaza fecha futura y campos no editables", async () => {
    const futura = await request(app).put(`/api/patients/${patientId}`).set(auth())
      .send({ birth_date: "2999-01-01" });
    expect(futura.status).toBe(422);

    const expediente = await request(app).put(`/api/patients/${patientId}`).set(auth())
      .send({ record_number: "EXP-999" });
    expect(expediente.status).toBe(422);
  });

  it("la edad no suma un año hasta el cumpleaños", () => {
    expect(ageFrom("2000-12-31", "2026-12-30")).toBe(25);
    expect(ageFrom("2000-12-31", "2026-12-31")).toBe(26);
  });
});

describe("Notas clínicas del expediente", () => {
  it("guarda el médico, la fecha y la hora automáticamente", async () => {
    const before = Date.now();
    const res = await request(app).post(`/api/patients/${patientId}/notes`).set(auth())
      .send({ body: "Refiere dolor torácico al esfuerzo. Se solicita prueba de esfuerzo." });
    expect(res.status).toBe(201);
    expect(res.body.doctor_name).toBe(config.specialUser.fullName);
    expect(new Date(res.body.created_at).getTime()).toBeGreaterThanOrEqual(before - 1000);

    const list = await request(app).get(`/api/patients/${patientId}/notes`).set(auth());
    expect(list.status).toBe(200);
    expect(list.body[0].body).toContain("dolor torácico");
    expect(list.body[0].doctor_name).toBe(config.specialUser.fullName);
  });

  it("no acepta notas vacías", async () => {
    const res = await request(app).post(`/api/patients/${patientId}/notes`).set(auth()).send({ body: "   " });
    expect(res.status).toBe(422);
  });

  it("el paciente no puede leer las notas (sólo el portal del médico)", async () => {
    const login = await request(app).post("/api/auth/login")
      .send({ email: config.patientUser.email, password: config.patientUser.password });
    const res = await request(app).get(`/api/patients/${patientId}/notes`)
      .set("Authorization", `Bearer ${login.body.access_token}`);
    expect(res.status).toBe(403);
  });
});

describe("Archivos del expediente", () => {
  it("sube un PDF y lo descarga con enlace firmado", async () => {
    const created = await request(app).post(`/api/patients/${patientId}/files`).set(auth())
      .field("description", "Perfil de lípidos")
      .attach("file", PDF, { filename: "laboratorio.pdf", contentType: "application/pdf" });
    expect(created.status).toBe(201);
    expect(created.body.file_name).toBe("laboratorio.pdf");
    expect(created.body.storage_key).toBeUndefined();

    const list = await request(app).get(`/api/patients/${patientId}/files`).set(auth());
    expect(list.body.some((f: { id: string }) => f.id === created.body.id)).toBe(true);

    const download = await request(app).get(created.body.download_url).buffer(true).parse(binary);
    expect(download.status).toBe(200);
    expect(download.headers["content-type"]).toContain("application/pdf");
    expect(Buffer.compare(download.body, PDF)).toBe(0);
  });

  it("rechaza un archivo cuyo contenido no coincide con un tipo permitido", async () => {
    const res = await request(app).post(`/api/patients/${patientId}/files`).set(auth())
      .attach("file", Buffer.from("MZ ejecutable disfrazado"), { filename: "receta.pdf", contentType: "application/pdf" });
    expect(res.status).toBe(415);
  });

  it("sin token válido no se descarga", async () => {
    const created = await request(app).post(`/api/patients/${patientId}/files`).set(auth())
      .attach("file", PDF, { filename: "otro.pdf", contentType: "application/pdf" });
    const res = await request(app).get(`/api/patients/${patientId}/files/${created.body.id}/download?t=falso`);
    expect(res.status).toBe(401);
  });
});

describe("Perfil del médico", () => {
  it("edita teléfono, número de emergencia, especialidad y cédula", async () => {
    const res = await request(app).put("/api/doctor/profile").set(auth()).send({
      phone: "33 3614 2020", emergency_phone: "911", specialty: "Cardiología intervencionista",
      license_number: "12345678",
    });
    // "911" es demasiado corto para un teléfono: se rechaza todo el cambio.
    expect(res.status).toBe(422);

    const ok = await request(app).put("/api/doctor/profile").set(auth()).send({
      phone: "33 3614 2020", emergency_phone: "33 3614 2099",
      specialty: "Cardiología intervencionista", license_number: "12345678",
    });
    expect(ok.status).toBe(200);
    expect(ok.body.license_number).toBe("12345678");

    const profile = await request(app).get("/api/doctor/profile").set(auth());
    expect(profile.body.emergency_phone).toBe("33 3614 2099");
    expect(profile.body.email).toBe(config.specialUser.email);
  });

  it("no permite usar el correo de otra cuenta", async () => {
    const res = await request(app).put("/api/doctor/profile").set(auth())
      .send({ email: config.patientUser.email });
    expect(res.status).toBe(409);
  });

  it("sube la foto de perfil y la sirve con enlace firmado", async () => {
    const res = await request(app).post("/api/doctor/profile/photo").set(auth())
      .attach("photo", PNG, { filename: "yo.png", contentType: "image/png" });
    expect(res.status).toBe(200);
    expect(res.body.photo_url).toMatch(/^\/api\/doctor\/profile\/photo\?t=/);

    const photo = await request(app).get(res.body.photo_url).buffer(true).parse(binary);
    expect(photo.status).toBe(200);
    expect(photo.headers["content-type"]).toContain("image/png");
  });

  it("rechaza una foto que no es imagen", async () => {
    const res = await request(app).post("/api/doctor/profile/photo").set(auth())
      .attach("photo", PDF, { filename: "yo.png", contentType: "image/png" });
    expect(res.status).toBe(415);
  });
});
