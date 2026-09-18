// Ronda del 2026-09-18 (2): el paciente corrige sus datos desde la app, el médico
// titular transfiere al paciente, avisos al teléfono del paciente y anuncios del
// administrador.
import { describe, it, expect, beforeAll } from "vitest";
import { randomUUID } from "node:crypto";
import request from "supertest";
import { app, authToken, patientToken } from "./helpers.js";
import { store } from "../src/store/index.js";
import { hashPassword } from "../src/auth/password.js";
import { signAccess } from "../src/auth/jwt.js";
import { addDays, localDate, weekday } from "../src/services/schedule.js";
import { config } from "../src/config.js";
import type { UserAuth } from "../src/types.js";

const H = (t: string) => ({ Authorization: `Bearer ${t}` });

let medico: string;
let paciente: string;
let admin: string;
let patientId: string;
let doctorB: UserAuth;
let medicoB: string;

async function avisos(token: string) {
  return (await request(app).get("/api/notifications").set(H(token))).body.data as any[];
}

async function nuevoMedico(nombre: string, active = true): Promise<UserAuth> {
  const u: UserAuth = {
    id: randomUUID(), role: "doctor", full_name: nombre, email: `${randomUUID()}@cardiodetect.local`,
    passwordHash: hashPassword("Otra2026!x"), signatureHash: hashPassword("FirmaOtra2026!"),
    totpSecret: null, totpLastStep: null, activationCodeHash: null, activationExpiresAt: null,
  };
  await store.createUser(u);
  if (!active) await store.setUserActive(u.id, false);
  return u;
}

beforeAll(async () => {
  medico = await authToken();
  paciente = await patientToken();
  admin = signAccess((await store.findUserByEmail(config.adminUser.email))!);
  patientId = (await request(app).get("/api/me/profile").set(H(paciente))).body.id;
  doctorB = await nuevoMedico("Dra. Ana Ruiz");
  medicoB = signAccess(doctorB);
});

describe("El paciente corrige sus datos desde la app", () => {
  it("actualiza teléfono, contacto de emergencia y alergias", async () => {
    const res = await request(app).put("/api/me/profile").set(H(paciente)).send({
      phone: "33 1234 5678",
      emergency_contact_name: "Luis López", emergency_contact_relationship: "Hermano",
      emergency_contact_phone: "33 8765 4321",
      allergies: ["Penicilina", "Ácido acetilsalicílico"],
    });
    expect(res.status).toBe(200);
    expect(res.body).toMatchObject({ phone: "33 1234 5678", emergency_contact_name: "Luis López" });
    expect(res.body.allergies).toEqual(["Penicilina", "Ácido acetilsalicílico"]);
    // El médico lo ve igual en el expediente.
    const exp = await request(app).get(`/api/patients/${patientId}`).set(H(medico));
    expect(exp.body.emergency_contact_phone).toBe("33 8765 4321");
  });

  it("un cambio de alergias llega a la campana del médico", async () => {
    const aviso = (await avisos(medico)).find((n) => n.type === "patient_updated");
    expect(aviso.title).toMatch(/Alergias/);
    expect(aviso.body).toContain("Penicilina");
    expect(aviso.link).toBe(`/pacientes/${patientId}?tab=datos`);
  });

  it("no deja cambiar lo que mantiene el médico ni datos inválidos", async () => {
    const nombre = await request(app).put("/api/me/profile").set(H(paciente)).send({ full_name: "Otra Persona" });
    expect(nombre.status).toBe(422);
    const tel = await request(app).put("/api/me/profile").set(H(paciente)).send({ phone: "llámame" });
    expect(tel.status).toBe(422);
    expect(tel.body.errors.phone).toBeTruthy();
  });

  it("un médico no usa la ruta del paciente", async () => {
    const res = await request(app).put("/api/me/profile").set(H(medico)).send({ phone: "33 1111 2222" });
    expect(res.status).toBe(404);
  });
});

describe("Avisos al teléfono del paciente", () => {
  it("cuando el médico valida su ECG (sin revelar el diagnóstico en el aviso)", async () => {
    const studies = (await request(app).get("/api/me/studies").set(H(paciente))).body;
    const s = studies[0];
    const res = await request(app).post(`/api/studies/${s.id}/validate`).set(H(medico)).send({ action: "authorize" });
    expect(res.status).toBe(200);
    const aviso = (await avisos(paciente)).find((n) => n.type === "study_validated");
    expect(aviso.link).toBe(`app:study:${s.id}`);
    expect(aviso.body).not.toMatch(/MI|Infarto|Normal|PMI|HB/);
  });

  it("cuando firma una receta", async () => {
    const rx = await request(app).post("/api/prescriptions").set(H(medico)).send({
      patient_id: patientId,
      items: [{ medication_key: "0501", dose: "50 mg", frequency: "cada 24 horas", route: "oral", duration: "30 días" }],
    });
    expect(rx.status).toBe(201);
    // El borrador no avisa: todavía no se puede surtir.
    expect((await avisos(paciente)).some((n) => n.type === "prescription_signed")).toBe(false);
    const firma = await request(app).post(`/api/prescriptions/${rx.body.id}/sign`).set(H(medico))
      .send({ signature_password: config.specialUser.signaturePassword });
    expect(firma.status).toBe(200);
    const aviso = (await avisos(paciente)).find((n) => n.type === "prescription_signed");
    expect(aviso.link).toBe(`app:prescription:${rx.body.id}`);
  });

  it("cuando el médico agenda o cancela una cita, y al médico cuando la cancela el paciente", async () => {
    let date = addDays(localDate(new Date()), 1);
    while (weekday(date) === 0 || weekday(date) === 6) date = addDays(date, 1);
    const cita = await request(app).post("/api/appointments").set(H(medico))
      .send({ patient_id: patientId, date, time: "10:00", reason: "Control" });
    expect(cita.status).toBe(201);
    expect((await avisos(paciente)).find((n) => n.type === "appointment_created")?.link).toBe("app:appointments");

    await request(app).post(`/api/appointments/${cita.body.id}/cancel`).set(H(medico));
    expect((await avisos(paciente)).some((n) => n.type === "appointment_cancelled")).toBe(true);

    const otra = await request(app).post("/api/appointments").set(H(medico))
      .send({ patient_id: patientId, date, time: "11:00" });
    await request(app).post(`/api/appointments/${otra.body.id}/cancel`).set(H(paciente));
    const aviso = (await avisos(medico)).find((n) => n.type === "appointment_cancelled");
    expect(aviso.body).toContain(config.patientUser.fullName);
  });
});

describe("Transferir al paciente a otro médico titular", () => {
  it("el directorio muestra a los otros médicos activos, no a uno mismo ni a los desactivados", async () => {
    const baja = await nuevoMedico("Dr. Dado de Baja", false);
    const res = await request(app).get("/api/doctors/directory").set(H(medico));
    expect(res.status).toBe(200);
    const ids = res.body.map((d: any) => d.id);
    expect(ids).toContain(doctorB.id);
    expect(ids).not.toContain(baja.id);
    expect(res.body.some((d: any) => d.full_name === config.specialUser.fullName)).toBe(false);
    expect(res.body[0]).not.toHaveProperty("email");
  });

  it("un médico con acceso compartido no puede transferir", async () => {
    await store.sharePatient(patientId, doctorB.id);
    const res = await request(app).post(`/api/patients/${patientId}/transfer`).set(H(medicoB))
      .send({ to_doctor_id: doctorB.id });
    expect(res.status).toBe(403);
  });

  it("rechaza un médico que no existe o desactivado", async () => {
    const res = await request(app).post(`/api/patients/${patientId}/transfer`).set(H(medico))
      .send({ to_doctor_id: randomUUID() });
    expect(res.status).toBe(422);
  });

  it("el titular transfiere; avisa al nuevo médico y al paciente; el anterior conserva acceso", async () => {
    const res = await request(app).post(`/api/patients/${patientId}/transfer`).set(H(medico))
      .send({ to_doctor_id: doctorB.id, reason: "Cambio de turno" });
    expect(res.status).toBe(200);
    expect(res.body.doctors.find((d: any) => d.is_principal).doctor_id).toBe(doctorB.id);

    const alNuevo = (await avisos(medicoB)).find((n) => n.type === "patient_transferred");
    expect(alNuevo.body).toContain(config.patientUser.fullName);
    expect(alNuevo.body).toContain("Cambio de turno");
    expect(alNuevo.link).toBe(`/pacientes/${patientId}`);

    const alPaciente = (await avisos(paciente)).find((n) => n.type === "doctor_changed");
    expect(alPaciente.body).toContain("Dra. Ana Ruiz");

    expect((await request(app).get(`/api/patients/${patientId}`).set(H(medico))).status).toBe(200);
    // El anterior ya no es titular: no puede volver a transferirlo.
    const otra = await request(app).post(`/api/patients/${patientId}/transfer`).set(H(medico))
      .send({ to_doctor_id: doctorB.id });
    expect(otra.status).toBe(403);
  });

  it("sin conservar acceso, el médico anterior deja de ver el expediente", async () => {
    const doctorC = await nuevoMedico("Dr. Carlos Peña");
    const res = await request(app).post(`/api/patients/${patientId}/transfer`).set(H(medicoB))
      .send({ to_doctor_id: doctorC.id, keep_access: false });
    expect(res.status).toBe(200);
    expect((await request(app).get(`/api/patients/${patientId}`).set(H(medicoB))).status).toBe(403);
    // Se devuelve al médico sembrado para no alterar otras pruebas del archivo.
    await store.setPrincipalDoctor(patientId, (await store.findUserByEmail(config.specialUser.email))!.id);
  });
});

describe("Anuncios del administrador", () => {
  // PNG de 1x1 válido.
  const png = Buffer.from(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==", "base64");

  it("sólo el administrador publica", async () => {
    const res = await request(app).post("/api/admin/announcements").set(H(medico))
      .send({ kind: "aviso", audience: "todos", title: "Hola", summary: "Prueba" });
    expect(res.status).toBe(403);
  });

  it("no acepta enlaces que no sean http(s) ni imágenes ajenas", async () => {
    const js = await request(app).post("/api/admin/announcements").set(H(admin)).send({
      kind: "promocion", audience: "todos", title: "Promo", summary: "Resumen",
      links: [{ label: "Ver", url: "javascript:alert(1)" }],
    });
    expect(js.status).toBe(422);
    const ajena = await request(app).post("/api/admin/announcements").set(H(admin)).send({
      kind: "promocion", audience: "todos", title: "Promo", summary: "Resumen",
      images: ["expedientes/adjuntos/3f1c2a1e-1111-4a4a-9b9b-123456789abc.pdf"],
    });
    expect(ajena.status).toBe(422);
  });

  it("mensaje extendido con imagen y enlace: llega a médicos y pacientes con su destino", async () => {
    const img = await request(app).post("/api/admin/announcements/images").set(H(admin))
      .attach("image", png, "promo.png");
    expect(img.status).toBe(201);
    const res = await request(app).post("/api/admin/announcements").set(H(admin)).send({
      kind: "promocion", audience: "todos", title: "Chequeo cardiológico",
      summary: "Este mes, electrocardiograma con 20 % de descuento.",
      body: "Agenda desde la app.\n\nVálido hasta el 31 de octubre.",
      images: [img.body.key], links: [{ label: "Más información", url: "https://example.com/promo" }],
    });
    expect(res.status).toBe(201);
    expect(res.body.recipients).toBeGreaterThanOrEqual(2);
    expect(res.body.images[0]).toMatch(/^\/api\/announcements\/.+\/images\/0\?t=/);

    const aMedico = (await avisos(medico)).find((n) => n.type === "announcement");
    expect(aMedico.link).toBe(`/anuncios/${res.body.id}`);
    const aPaciente = (await avisos(paciente)).find((n) => n.type === "announcement");
    expect(aPaciente.link).toBe(`app:announcement:${res.body.id}`);
    expect(aPaciente.body).toBe("Este mes, electrocardiograma con 20 % de descuento.");

    const detalle = await request(app).get(`/api/announcements/${res.body.id}`).set(H(paciente));
    expect(detalle.body.links[0].url).toBe("https://example.com/promo");
    const imagen = await request(app).get(detalle.body.images[0]);
    expect(imagen.status).toBe(200);
    expect(imagen.headers["content-type"]).toBe("image/png");
    expect((await request(app).get(detalle.body.images[0].replace(/t=.*/, "t=falso"))).status).toBe(401);
  });

  it("un anuncio sólo para médicos no lo ve el paciente", async () => {
    const res = await request(app).post("/api/admin/announcements").set(H(admin))
      .send({ kind: "aviso", audience: "medicos", title: "Junta", summary: "Junta el lunes a las 8." });
    expect((await request(app).get(`/api/announcements/${res.body.id}`).set(H(paciente))).status).toBe(404);
    expect((await request(app).get(`/api/announcements/${res.body.id}`).set(H(medico))).status).toBe(200);
  });

  it("un mantenimiento con ventana aparece en la franja hasta que termina", async () => {
    const inicio = new Date(Date.now() + 3600_000).toISOString();
    const fin = new Date(Date.now() + 7200_000).toISOString();
    const res = await request(app).post("/api/admin/announcements").set(H(admin)).send({
      kind: "mantenimiento", audience: "todos", title: "Mantenimiento programado",
      summary: "El servicio se pausará una hora.", starts_at: inicio, ends_at: fin,
    });
    expect(res.status).toBe(201);
    const franja = await request(app).get("/api/announcements/current").set(H(paciente));
    expect(franja.body.map((a: any) => a.id)).toContain(res.body.id);

    const alReves = await request(app).post("/api/admin/announcements").set(H(admin)).send({
      kind: "mantenimiento", audience: "todos", title: "Mal", summary: "Mal", starts_at: fin, ends_at: inicio,
    });
    expect(alReves.status).toBe(422);
  });
});
