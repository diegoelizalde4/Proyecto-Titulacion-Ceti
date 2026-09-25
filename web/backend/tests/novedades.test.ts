// Ronda del 2026-09-17: administrador, pacientes compartidos, categorías de
// diagnóstico, «otro» medicamento, notificaciones, estadísticas e imágenes del
// procesamiento de cada estudio.
import { describe, it, expect, beforeAll, vi } from "vitest";
import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";

process.env.IMAGE_DIR = await mkdtemp(path.join(tmpdir(), "cardiodetect-nov-"));

const PIXEL = Buffer.from([0xff, 0xd8, 0xff, 0xe0, 0, 16, 74, 70, 73, 70]).toString("base64");
vi.mock("../src/services/iaClient.js", () => ({
  iaHealth: async () => true,
  predictEcg: async () => ({
    ok: true,
    prediction: {
      model_version: "1.0.0", predicted_class: "MI",
      confidence: { MI: 0.81, HB: 0.1, Normal: 0.05, PMI: 0.04 },
      anomalies: [{ lead: "V2", label: "Desnivel ST", z: 3.4, bbox: [1, 2, 3, 4] }],
      quality: { is_ecg: true, score: 1, reasons: [] },
    },
    visuals: { overlay: PIXEL, waveforms: PIXEL, "../malo": PIXEL },
  }),
}));

import request from "supertest";
import { app, authToken, patientToken } from "./helpers.js";
import { store } from "../src/store/index.js";
import { signAccess } from "../src/auth/jwt.js";
import { config } from "../src/config.js";

let admin: string;
let doctor: string;
let paciente: string;
let doctorId: string;
let patientId: string;
const H = (t: string) => ({ Authorization: `Bearer ${t}` });
const JPG = Buffer.from([0xff, 0xd8, 0xff, 0xe0, 1, 2, 3, 4]);

beforeAll(async () => {
  admin = signAccess((await store.findUserByEmail(config.adminUser.email))!);
  doctor = await authToken();
  paciente = await patientToken();
  doctorId = (await store.findUserByEmail(config.specialUser.email))!.id;
  patientId = (await store.patientByUser((await store.findUserByEmail(config.patientUser.email))!.id))!.id;
});

describe("Panel de administración", () => {
  let nuevoId: string;
  let nuevoToken: string;

  it("sólo el administrador entra a /admin", async () => {
    expect((await request(app).get("/api/admin/doctors").set(H(doctor))).status).toBe(403);
    expect((await request(app).get("/api/admin/doctors")).status).toBe(401);
    const res = await request(app).get("/api/admin/doctors").set(H(admin));
    expect(res.status).toBe(200);
    expect(res.body.map((d: any) => d.email)).toContain(config.specialUser.email);
  });

  it("da de alta un médico, que entra con contraseña y configura su autenticador", async () => {
    const res = await request(app).post("/api/admin/doctors").set(H(admin)).send({
      full_name: "Dra. Laura Méndez", email: "laura.mendez@cardiodetect.local",
      password: "Laura2026seg", signature_password: "FirmaLaura2026", specialty: "Cardiología",
    });
    expect(res.status).toBe(201);
    expect(res.body).toMatchObject({ full_name: "Dra. Laura Méndez", active: true, has_authenticator: false,
      principal_patients: 0 });
    nuevoId = res.body.id;
    nuevoToken = signAccess((await store.findUserById(nuevoId))!);

    const login = await request(app).post("/api/auth/login")
      .send({ email: "laura.mendez@cardiodetect.local", password: "Laura2026seg" });
    expect(login.status).toBe(200);
    expect(login.body.mfa_setup_required).toBe(true);
  });

  it("rechaza correo repetido, contraseña débil y firma igual a la contraseña", async () => {
    const base = { full_name: "Otro Médico", email: "otro.medico@cardiodetect.local",
      password: "Segura2026x", signature_password: "Firma2026xyz" };
    expect((await request(app).post("/api/admin/doctors").set(H(admin))
      .send({ ...base, email: config.specialUser.email })).status).toBe(409);
    expect((await request(app).post("/api/admin/doctors").set(H(admin))
      .send({ ...base, password: "corta" })).status).toBe(422);
    expect((await request(app).post("/api/admin/doctors").set(H(admin))
      .send({ ...base, signature_password: base.password })).status).toBe(422);
  });

  it("comparte un paciente: el segundo médico lo ve y el principal no cambia", async () => {
    expect((await request(app).get(`/api/patients/${patientId}`).set(H(nuevoToken))).status).toBe(403);
    const res = await request(app).post(`/api/admin/patients/${patientId}/doctors`).set(H(admin))
      .send({ doctor_id: nuevoId });
    expect(res.status).toBe(200);
    expect(res.body.find((d: any) => d.is_principal).doctor_id).toBe(doctorId);

    const exp = await request(app).get(`/api/patients/${patientId}`).set(H(nuevoToken));
    expect(exp.status).toBe(200);
    expect(exp.body.doctors.map((d: any) => d.full_name)).toContain("Dra. Laura Méndez");
    const lista = await request(app).get("/api/patients").set(H(nuevoToken));
    expect(lista.body.data.map((p: any) => p.id)).toEqual([patientId]);
  });

  it("no deja quitar al principal; sí a un médico compartido", async () => {
    expect((await request(app).delete(`/api/admin/patients/${patientId}/doctors/${doctorId}`).set(H(admin))).status)
      .toBe(422);
    expect((await request(app).delete(`/api/admin/patients/${patientId}/doctors/${nuevoId}`).set(H(admin))).status)
      .toBe(200);
    expect((await request(app).get(`/api/patients/${patientId}`).set(H(nuevoToken))).status).toBe(403);
  });

  it("transfiere todos los pacientes y el anterior conserva acceso si se pide", async () => {
    const antes = (await store.allPatients()).filter((p) => p.doctor_id === doctorId).length;
    const res = await request(app).post(`/api/admin/doctors/${doctorId}/transfer`).set(H(admin))
      .send({ to_doctor_id: nuevoId, keep_access: true });
    expect(res.body.transferred).toBe(antes);
    expect((await store.findPatient(patientId))!.doctor_id).toBe(nuevoId);
    expect((await request(app).get(`/api/patients/${patientId}`).set(H(doctor))).status).toBe(200);

    // Se regresan para no alterar las demás pruebas de este archivo.
    await request(app).post(`/api/admin/doctors/${nuevoId}/transfer`).set(H(admin))
      .send({ to_doctor_id: doctorId, keep_access: false });
    expect((await store.findPatient(patientId))!.doctor_id).toBe(doctorId);
    expect((await request(app).get(`/api/patients/${patientId}`).set(H(nuevoToken))).status).toBe(403);
  });

  it("desactivar un médico le impide entrar y usar su sesión", async () => {
    await request(app).put(`/api/admin/doctors/${nuevoId}`).set(H(admin)).send({ active: false });
    const login = await request(app).post("/api/auth/login")
      .send({ email: "laura.mendez@cardiodetect.local", password: "Laura2026seg" });
    expect(login.status).toBe(403);
    expect((await request(app).get("/api/patients").set(H(nuevoToken))).status).toBe(403);
    const audit = await request(app).get("/api/admin/audit").set(H(admin));
    expect(audit.body.map((a: any) => a.action)).toContain("admin_doctor_disabled");
  });
});

describe("Categorías de diagnóstico", () => {
  it("lista las 4 del modelo y agrega una compartida", async () => {
    const base = await request(app).get("/api/categories").set(H(doctor));
    expect(base.body.filter((c: any) => c.builtin).map((c: any) => c.key)).toEqual(["MI", "HB", "PMI", "Normal"]);
    const res = await request(app).post("/api/categories").set(H(doctor)).send({ label: "Fibrilación auricular" });
    expect(res.status).toBe(201);
    expect(res.body.key).toBe("fibrilacion-auricular");
    expect((await request(app).post("/api/categories").set(H(doctor)).send({ label: "fibrilación AURICULAR" })).status)
      .toBe(409);
  });

  it("corrige un estudio a la categoría nueva y rechaza una inexistente", async () => {
    const up = await request(app).post("/api/studies").set(H(doctor)).field("patient_id", patientId)
      .attach("image", JPG, { filename: "ecg.jpg", contentType: "image/jpeg" });
    const mala = await request(app).post(`/api/studies/${up.body.id}/validate`).set(H(doctor))
      .send({ action: "correct", corrected_class: "no-existe" });
    expect(mala.status).toBe(422);
    // Una categoría agregada por los médicos exige marcar dónde se vio.
    const sinDerivacion = await request(app).post(`/api/studies/${up.body.id}/validate`).set(H(doctor))
      .send({ action: "correct", corrected_class: "fibrilacion-auricular" });
    expect(sinDerivacion.status).toBe(422);
    expect(sinDerivacion.body.errors.leads).toBeTruthy();
    const desconocida = await request(app).post(`/api/studies/${up.body.id}/validate`).set(H(doctor))
      .send({ action: "correct", corrected_class: "fibrilacion-auricular", leads: ["V9"] });
    expect(desconocida.status).toBe(422);
    const ok = await request(app).post(`/api/studies/${up.body.id}/validate`).set(H(doctor))
      .send({ action: "correct", corrected_class: "fibrilacion-auricular", leads: ["II", "V1", "II"] });
    expect(ok.status).toBe(200);
    expect(ok.body.final_class).toBe("fibrilacion-auricular");
    expect(ok.body.leads).toEqual(["II", "V1"]);
    const leido = await request(app).get(`/api/studies/${up.body.id}`).set(H(doctor));
    expect(leido.body.validation.leads).toEqual(["II", "V1"]);
  });
});

describe("Recetas: otro medicamento y médico que receta", () => {
  it("exige el nombre de un medicamento fuera del cuadro básico", async () => {
    const res = await request(app).post("/api/prescriptions").set(H(doctor)).send({
      patient_id: patientId,
      items: [{ medication_key: "OTRO", dose: "1", frequency: "c/12 h", route: "Oral", duration: "7 días" }],
    });
    expect(res.status).toBe(422);
  });

  it("guarda el nombre libre y el paciente ve fármaco, vía y médico", async () => {
    const rx = await request(app).post("/api/prescriptions").set(H(doctor)).send({
      patient_id: patientId,
      items: [
        { medication_key: "OTRO", medication_name: "Ivabradina 5 mg", dose: "1 tableta", frequency: "c/12 h",
          route: "Oral", duration: "30 días" },
        { medication_key: "0501", dose: "50 mg", frequency: "c/24 h", route: "Oral", duration: "30 días" },
      ],
    });
    expect(rx.status).toBe(201);
    expect(rx.body.doctor_name).toBe(config.specialUser.fullName);
    await request(app).post(`/api/prescriptions/${rx.body.id}/sign`).set(H(doctor))
      .send({ signature_password: config.specialUser.signaturePassword });

    const mias = await request(app).get("/api/me/prescriptions").set(H(paciente));
    const vista = mias.body.find((r: any) => r.id === rx.body.id);
    expect(vista.doctor_name).toBe(config.specialUser.fullName);
    expect(vista.items.map((i: any) => i.medication_name)).toEqual(["Ivabradina 5 mg", "Losartán"]);
    expect(vista.items[1]).toMatchObject({ route: "Oral", presentation: "Tableta 50 mg" });
  });
});

describe("Notificaciones del médico", () => {
  it("un estudio subido por el paciente genera aviso para su médico; se marca como leído", async () => {
    await request(app).post("/api/notifications/read-all").set(H(doctor));
    const up = await request(app).post("/api/studies").set(H(paciente))
      .attach("image", JPG, { filename: "ecg.jpg", contentType: "image/jpeg" });
    expect(up.status).toBe(201);

    const res = await request(app).get("/api/notifications").set(H(doctor));
    expect(res.body.unread).toBe(1);
    // La IA de esta prueba da infarto al 81 %: riesgo alto, así que el aviso es la
    // alerta urgente (tests/alertas.test.ts), que reemplaza al aviso normal.
    expect(res.body.data[0]).toMatchObject({ type: "study_urgent", link: `/estudios/${up.body.id}` });
    expect(res.body.data[0].body).toContain("María López");

    await request(app).post(`/api/notifications/${res.body.data[0].id}/read`).set(H(doctor));
    expect((await request(app).get("/api/notifications").set(H(doctor))).body.unread).toBe(0);
    // El paciente no recibe las notificaciones del médico (sí las suyas: receta, cita, etc.).
    const delPaciente = (await request(app).get("/api/notifications").set(H(paciente))).body.data;
    expect(delPaciente.some((n: any) => n.type === "study_uploaded" || n.type === "study_urgent")).toBe(false);
  });

  it("una cita pedida desde la app avisa al médico principal", async () => {
    const days = await request(app).get("/api/me/appointment-days?days=30").set(H(paciente));
    const day = days.body.days.find((d: any) => d.available > 0).date;
    const slots = await request(app).get(`/api/me/appointment-slots?date=${day}`).set(H(paciente));
    const slot = slots.body.slots[slots.body.slots.length - 1];
    const cita = await request(app).post("/api/me/appointments").set(H(paciente)).send({ starts_at: slot.starts_at });
    expect(cita.status).toBe(201);
    const res = await request(app).get("/api/notifications").set(H(doctor));
    expect(res.body.data[0]).toMatchObject({ type: "appointment_requested", link: "/calendario" });
    await request(app).post(`/api/appointments/${cita.body.id}/cancel`).set(H(paciente));
  });
});

describe("Imágenes del procesamiento del estudio", () => {
  it("guarda las imágenes que envía la IA, ignora nombres inválidos y las sirve firmadas", async () => {
    const up = await request(app).post("/api/studies").set(H(doctor)).field("patient_id", patientId)
      .attach("image", JPG, { filename: "ecg.jpg", contentType: "image/jpeg" });
    const visuals = up.body.prediction.visuals;
    expect(Object.keys(visuals).sort()).toEqual(["overlay", "waveforms"]);

    const img = await request(app).get(visuals.overlay);
    expect(img.status).toBe(200);
    expect(img.headers["content-type"]).toBe("image/jpeg");

    const sinToken = visuals.overlay.split("?")[0];
    expect((await request(app).get(sinToken)).status).toBe(401);
    const otroNombre = visuals.overlay.replace("/visuals/overlay", "/visuals/waveforms");
    expect((await request(app).get(otroNombre)).status).toBe(401);
  });
});

describe("Estadísticas del panel", () => {
  it("resume diagnósticos, concordancia con la IA y cola de riesgo", async () => {
    const res = await request(app).get("/api/dashboard/stats?months=6").set(H(doctor));
    expect(res.status).toBe(200);
    expect(res.body.by_month).toHaveLength(6);
    expect(res.body.totals.studies).toBeGreaterThan(0);
    expect(res.body.concordance.correct).toBeGreaterThanOrEqual(1);
    expect(res.body.distribution["fibrilacion-auricular"]).toBeGreaterThanOrEqual(1);
    expect(res.body.anomaly_leads[0]).toHaveProperty("lead");
    expect(res.body.risk_queue.length).toBeGreaterThan(0);
    expect((await request(app).get("/api/dashboard/stats").set(H(paciente))).status).toBe(403);
  });
});
