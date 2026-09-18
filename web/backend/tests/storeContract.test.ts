// Prueba de contrato del almacén: las mismas comprobaciones se ejecutan sobre
// MemoryStore (siempre) y sobre PostgresStore cuando existe TEST_DATABASE_URL.
// Así se garantiza que las demás pruebas, que usan memoria, describen también
// el comportamiento de producción.
//
//   docker run -d --name cd-pg-test -e POSTGRES_PASSWORD=test -p 55432:5432 postgres:16
//   $env:TEST_DATABASE_URL="postgres://postgres:test@localhost:55432/postgres"; npx vitest run tests/storeContract.test.ts
//
// ATENCIÓN: contra PostgreSQL la prueba BORRA el esquema public de esa base.
import { describe, it, expect, beforeAll, afterAll } from "vitest";
import { randomUUID } from "node:crypto";
import pg from "pg";
import { MemoryStore } from "../src/store/memory.js";
import { PostgresStore } from "../src/store/postgres.js";
import { config } from "../src/config.js";
import { hashPassword } from "../src/auth/password.js";
import type { Store } from "../src/store/store.js";
import type { Patient, UserAuth } from "../src/types.js";

const PG_URL = process.env.TEST_DATABASE_URL;

async function freshPostgres(): Promise<Store> {
  const admin = new pg.Client({ connectionString: PG_URL });
  await admin.connect();
  await admin.query("DROP SCHEMA public CASCADE; CREATE SCHEMA public;");
  await admin.end();
  const s = new PostgresStore(PG_URL!);
  await s.init();
  return s;
}

const targets: Array<[string, () => Promise<Store>]> = [
  ["MemoryStore", async () => { const s = new MemoryStore(); await s.init(); return s; }],
];
if (PG_URL) targets.push(["PostgresStore", freshPostgres]);

const hora = (h: number) => new Date(Date.UTC(2030, 0, 7, h, 0, 0)).toISOString();

describe.each(targets)("Contrato del almacén: %s", (_nombre, crear) => {
  let store: Store;
  let doctorId: string;
  let patient: Patient;
  let cuenta: UserAuth;

  beforeAll(async () => {
    store = await crear();
    const doctor = await store.findUserByEmail(config.specialUser.email);
    doctorId = doctor!.id;
  });
  afterAll(async () => { await store.close(); });

  it("siembra el médico, el paciente de la app y el catálogo", async () => {
    const doctor = await store.findUserById(doctorId);
    expect(doctor?.role).toBe("doctor");
    const pacienteApp = await store.findUserByEmail(config.patientUser.email);
    expect(pacienteApp?.role).toBe("patient");
    expect((await store.patientByUser(pacienteApp!.id))?.record_number).toBe("EXP-001023");
    expect((await store.patientsOf(doctorId)).length).toBe(3);
    expect(await store.hasMedication("0501")).toBe(true);
    expect(await store.hasMedication("9999")).toBe(false);
  });

  it("el correo no distingue mayúsculas", async () => {
    const u = await store.findUserByEmail(config.specialUser.email.toUpperCase());
    // CITEXT en PostgreSQL. Si MemoryStore no lo hace, la prueba lo delata.
    expect(u?.id).toBe(doctorId);
  });

  it("alta de paciente con cuenta pendiente y número de expediente consecutivo y único", async () => {
    cuenta = {
      id: randomUUID(), role: "patient", full_name: "Paciente Contrato", email: `contrato-${Date.now()}@x.mx`,
      passwordHash: "", signatureHash: "", totpSecret: null, totpLastStep: null,
      activationCodeHash: "hash-1", activationExpiresAt: new Date(Date.now() + 3600e3).toISOString(),
    };
    patient = await store.createPatient({
      id: randomUUID(), doctor_id: doctorId, full_name: "Paciente Contrato", age: 40, sex: "M",
      birth_date: "1986-02-28", phone: null, email: cuenta.email, emergency_contact_name: null,
      emergency_contact_relationship: null, emergency_contact_phone: null, curp: null, blood_type: "O+",
      address: null, occupation: null, marital_status: null, weight_kg: 72.5, height_cm: 175,
      last_study_at: null, background: ["Hipertensión"], family_history: [], allergies: [],
      current_medications: ["Losartán"],
    }, cuenta);
    const { record_number: _r, user_id: _u, ...ficha } = patient;
    const otro = await store.createPatient({ ...ficha, id: randomUUID(), email: null }, null);

    expect(patient.record_number).toMatch(/^EXP-\d+$/);
    expect(otro.record_number).not.toBe(patient.record_number);
    const leido = await store.findPatient(patient.id);
    expect(leido).toMatchObject({ birth_date: "1986-02-28", weight_kg: 72.5, background: ["Hipertensión"] });
    expect(leido?.user_id).toBe(cuenta.id);
  });

  it("actualiza la ficha sin tocar los campos no enviados", async () => {
    const act = await store.updatePatient(patient.id, { phone: "33 1111 2222", allergies: ["Sulfas"] });
    expect(act).toMatchObject({ phone: "33 1111 2222", allergies: ["Sulfas"], blood_type: "O+" });
  });

  it("activa la cuenta una sola vez y borra el código", async () => {
    await store.setActivationCode(cuenta.id, "hash-2", new Date(Date.now() + 3600e3).toISOString());
    expect((await store.findUserById(cuenta.id))?.activationCodeHash).toBe("hash-2");
    expect(await store.activateAccount(cuenta.id, hashPassword("Nueva2026!"), "v1.sellado", 100)).toBe(true);
    expect(await store.activateAccount(cuenta.id, hashPassword("Otra2026!"), "v1.otro", 101)).toBe(false);
    const u = await store.findUserById(cuenta.id);
    expect(u?.activationCodeHash).toBeNull();
    expect(u?.totpSecret).toBe("v1.sellado");
  });

  it("un código TOTP no se reutiliza ni se acepta uno anterior", async () => {
    expect(await store.consumeTotpStep(cuenta.id, 101)).toBe(true);
    expect(await store.consumeTotpStep(cuenta.id, 101)).toBe(false);
    expect(await store.consumeTotpStep(cuenta.id, 99)).toBe(false);
    expect(await store.consumeTotpStep(cuenta.id, 102)).toBe(true);
  });

  it("el autenticador sólo se registra si no había uno", async () => {
    expect(await store.enrollTotp(cuenta.id, "v1.intruso", 200)).toBe(false);
    expect((await store.findUserById(cuenta.id))?.totpSecret).toBe("v1.sellado");
  });

  it("teléfonos de confianza por usuario y hash", async () => {
    const ahora = new Date().toISOString();
    await store.addTrustedDevice({ id: randomUUID(), user_id: cuenta.id, token_hash: "h-" + randomUUID(),
      name: "Galaxy", created_at: ahora, last_used_at: ahora });
    const [d] = await Promise.all([store.findTrustedDevice(cuenta.id, "no-existe")]);
    expect(d).toBeUndefined();
  });

  it("notas con nombre del autor, más recientes primero", async () => {
    await store.createNote({ id: randomUUID(), patient_id: patient.id, doctor_id: doctorId, body: "primera",
      created_at: "2026-09-01T10:00:00.000Z" });
    await store.createNote({ id: randomUUID(), patient_id: patient.id, doctor_id: doctorId, body: "segunda",
      created_at: "2026-09-02T10:00:00.000Z" });
    const notas = await store.notesOf(patient.id);
    expect(notas.map((n) => n.body)).toEqual(["segunda", "primera"]);
    expect(notas[0].doctor_name).toBe(config.specialUser.fullName);
  });

  it("estudio: predicción, validación y último resultado del paciente", async () => {
    const id = randomUUID();
    await store.createStudy({ id, patient_id: patient.id, image_url: "", image_key: "ecg/x.jpg",
      status: "procesando", created_at: new Date().toISOString() });
    await store.setStudyPrediction(id, {
      model_version: "1.0.0", predicted_class: "MI", confidence: { MI: 0.9, HB: 0.05, PMI: 0.03, Normal: 0.02 },
      anomalies: [{ lead: "V2", label: "Desnivel ST", z: 3.4, bbox: [1, 2, 3, 4] }],
    }, "prediagnosticado");
    await store.setStudyValidation(id, { id: randomUUID(), doctor_id: doctorId, action: "correct",
      final_class: "PMI", note: "Onda Q antigua", validated_at: new Date().toISOString() });

    const s = await store.findStudy(id);
    expect(s?.status).toBe("validado");
    expect(s?.prediction?.predicted_class).toBe("MI");
    expect(s?.prediction?.anomalies[0]).toMatchObject({ lead: "V2", bbox: [1, 2, 3, 4] });
    expect(s?.validation).toMatchObject({ action: "correct", final_class: "PMI" });
    expect((await store.studiesOf(patient.id)).map((x) => x.id)).toContain(id);
  });

  it("estudio: la distribución de derivaciones se guarda, se reemplaza al reanalizar, y las derivaciones marcadas se conservan", async () => {
    const id = randomUUID();
    await store.createStudy({ id, patient_id: patient.id, image_url: "", image_key: "ecg/y.jpg",
      status: "procesando", created_at: new Date().toISOString() });
    const layout = { quad: [[70.5, 235], [1998, 234], [2015.8, 1358.4], [58.2, 1365]] as [number, number][],
      rows: [0.2666, 0.5105, 0.7553], cols: [0.2747, 0.5, 0.7386] };
    const pred = { model_version: "1.1.0", predicted_class: "PMI" as const, confidence: { PMI: 0.7 }, anomalies: [], layout };
    await store.setStudyPrediction(id, pred, "prediagnosticado");
    expect((await store.findStudy(id))?.prediction?.layout).toEqual(layout);

    const corregida = { ...layout, rows: [0.3, 0.55, 0.8] };
    await store.setStudyPrediction(id, { ...pred, predicted_class: "Normal", layout: corregida }, "prediagnosticado");
    const s = await store.findStudy(id);
    expect(s?.prediction?.layout).toEqual(corregida);
    expect(s?.prediction?.predicted_class).toBe("Normal");

    await store.setStudyValidation(id, { id: randomUUID(), doctor_id: doctorId, action: "correct",
      final_class: "Normal", leads: ["II", "V1"], validated_at: new Date().toISOString() });
    expect((await store.findStudy(id))?.validation?.leads).toEqual(["II", "V1"]);
  });

  it("notificaciones: quitar una (sólo del dueño) y vaciar la campana", async () => {
    const otro = (await store.findUserByEmail(config.patientUser.email))!.id;
    const n = (user: string) => ({ id: randomUUID(), user_id: user, type: "message" as const, title: "t", body: "b",
      link: null, created_at: new Date().toISOString(), read_at: null });
    const mia = n(doctorId), ajena = n(otro), otraMia = n(doctorId);
    for (const x of [mia, ajena, otraMia]) await store.createNotification(x);
    await store.deleteNotification(mia.id, doctorId);
    await store.deleteNotification(ajena.id, doctorId); // no es suya: no pasa nada
    expect((await store.notificationsOf(doctorId)).some((x) => x.id === mia.id)).toBe(false);
    expect((await store.notificationsOf(otro)).some((x) => x.id === ajena.id)).toBe(true);
    await store.clearNotifications(doctorId);
    expect(await store.notificationsOf(doctorId)).toEqual([]);
    expect((await store.notificationsOf(otro)).length).toBeGreaterThan(0);
  });

  it("receta: partidas y dieta se conservan; la firma cambia el estado", async () => {
    const id = randomUUID();
    await store.createPrescription({ id, doctor_id: doctorId, patient_id: patient.id, study_id: null,
      diet_recommendations: "Baja en sodio", general_instructions: "Por la mañana",
      items: [{ medication_key: "0501", dose: "50 mg", frequency: "c/24 h", route: "oral", duration: "30 días" }],
      status: "draft", signed_at: null, created_at: new Date().toISOString() });
    await store.markPrescriptionSigned(id, "2026-09-17T15:00:00.000Z");
    const rx = await store.findPrescription(id);
    expect(rx).toMatchObject({ status: "signed", diet_recommendations: "Baja en sodio" });
    expect(new Date(rx!.signed_at!).toISOString()).toBe("2026-09-17T15:00:00.000Z");
    expect(rx?.items).toEqual([{ medication_key: "0501", dose: "50 mg", frequency: "c/24 h", route: "oral",
      duration: "30 días" }]);
  });

  it("horario: sin configurar da el de omisión; luego guarda y reemplaza", async () => {
    const porDefecto = await store.scheduleOf(doctorId);
    expect(porDefecto.blocks.length).toBeGreaterThan(0);
    await store.setSchedule({ doctor_id: doctorId, slot_minutes: 20, blocks: [{ weekday: 1, start: "09:00", end: "13:00" }] });
    await store.setSchedule({ doctor_id: doctorId, slot_minutes: 30, blocks: [{ weekday: 2, start: "10:00", end: "12:00" }] });
    expect(await store.scheduleOf(doctorId)).toEqual({ doctor_id: doctorId, slot_minutes: 30,
      blocks: [{ weekday: 2, start: "10:00", end: "12:00" }] });
  });

  it("citas: no dos confirmadas a la misma hora; cancelar libera el horario", async () => {
    const cita = (id: string) => ({ id, doctor_id: doctorId, patient_id: patient.id, starts_at: hora(16),
      ends_at: hora(17), status: "confirmada" as const, reason: null, created_by: "patient" as const,
      created_at: new Date().toISOString() });
    const a = randomUUID();
    expect(await store.createAppointment(cita(a))).toBe(true);
    expect(await store.createAppointment(cita(randomUUID()))).toBe(false);

    const delDia = await store.appointmentsOfDoctor(doctorId, hora(0), hora(23));
    expect(delDia).toHaveLength(1);
    expect(delDia[0].patient_name).toBe("Paciente Contrato");

    await store.cancelAppointment(a);
    expect((await store.findAppointment(a))?.status).toBe("cancelada");
    expect(await store.createAppointment(cita(randomUUID()))).toBe(true);
    expect((await store.appointmentsOfPatient(patient.id)).length).toBe(2);
  });

  it("administrador sembrado y alta de médico; desactivar y reiniciar autenticador", async () => {
    expect((await store.findUserByEmail(config.adminUser.email))?.role).toBe("admin");
    const id = randomUUID();
    await store.createUser({ id, role: "doctor", full_name: "Dr. Contrato", email: `dr-${Date.now()}@x.mx`,
      passwordHash: hashPassword("Segura2026x"), signatureHash: hashPassword("Firma2026x"),
      totpSecret: "v1.x", totpLastStep: 5, activationCodeHash: null, activationExpiresAt: null, active: true });
    expect((await store.listDoctors()).find((d) => d.id === id)).toMatchObject({
      active: true, has_authenticator: true, principal_patients: 0 });
    await store.setUserActive(id, false);
    await store.resetTotp(id);
    const u = await store.findUserById(id);
    expect(u?.active).toBe(false);
    expect(u?.totpSecret).toBeNull();
  });

  it("pacientes compartidos: acceso, principal y no quitar al principal", async () => {
    const otro = randomUUID();
    await store.createUser({ id: otro, role: "doctor", full_name: "Dra. Compartida", email: `c-${Date.now()}@x.mx`,
      passwordHash: "x", signatureHash: "x", totpSecret: null, totpLastStep: null,
      activationCodeHash: null, activationExpiresAt: null });
    expect(await store.canAccessPatient(patient.id, otro)).toBe(false);
    await store.sharePatient(patient.id, otro);
    await store.sharePatient(patient.id, otro);
    expect(await store.canAccessPatient(patient.id, otro)).toBe(true);
    expect((await store.patientsOf(otro)).map((p) => p.id)).toEqual([patient.id]);
    expect((await store.doctorsOfPatient(patient.id)).map((d) => [d.doctor_id, d.is_principal]))
      .toEqual([[doctorId, true], [otro, false]]);

    expect(await store.unsharePatient(patient.id, doctorId)).toBe(false);
    await store.setPrincipalDoctor(patient.id, otro);
    expect((await store.findPatient(patient.id))?.doctor_id).toBe(otro);
    expect(await store.canAccessPatient(patient.id, doctorId)).toBe(true);
    expect(await store.unsharePatient(patient.id, doctorId)).toBe(true);
    expect(await store.canAccessPatient(patient.id, doctorId)).toBe(false);
    await store.setPrincipalDoctor(patient.id, doctorId);
  });

  it("categorías: las 4 del modelo más las agregadas, sin duplicados", async () => {
    expect((await store.categories()).slice(0, 4).map((c) => c.key)).toEqual(["MI", "HB", "PMI", "Normal"]);
    expect(await store.createCategory({ key: "bloqueo-av", label: "Bloqueo AV", builtin: false }, doctorId)).toBe(true);
    expect(await store.createCategory({ key: "bloqueo-av", label: "Bloqueo AV", builtin: false }, doctorId)).toBe(false);
    expect(await store.createCategory({ key: "MI", label: "Otro MI", builtin: false }, doctorId)).toBe(false);
    expect((await store.categories()).find((c) => c.key === "bloqueo-av")).toMatchObject({ builtin: false });
  });

  it("recetas con medicamento «Otro» conservan el nombre libre; el diagnóstico final admite categorías", async () => {
    const id = randomUUID();
    await store.createPrescription({ id, doctor_id: doctorId, patient_id: patient.id, study_id: null,
      items: [{ medication_key: "OTRO", medication_name: "Ivabradina", dose: "5 mg", frequency: "c/12 h",
        route: "Oral", duration: "30 días" }],
      status: "draft", signed_at: null, created_at: new Date().toISOString() });
    expect((await store.findPrescription(id))?.items[0].medication_name).toBe("Ivabradina");

    const sid = randomUUID();
    await store.createStudy({ id: sid, patient_id: patient.id, image_url: "", image_key: null,
      status: "procesando", created_at: new Date().toISOString() });
    await store.setStudyPrediction(sid, { model_version: "1", predicted_class: "HB", confidence: { HB: 1 },
      anomalies: [], visuals: { overlay: "ecg/x.jpg" } }, "prediagnosticado");
    await store.setStudyValidation(sid, { id: randomUUID(), doctor_id: doctorId, action: "correct",
      final_class: "bloqueo-av", validated_at: new Date().toISOString() });
    await store.updatePatientLastResult(patient.id, "bloqueo-av", new Date().toISOString());
    const s = await store.findStudy(sid);
    expect(s?.validation?.final_class).toBe("bloqueo-av");
    expect(s?.prediction?.visuals).toEqual({ overlay: "ecg/x.jpg" });
    expect((await store.findPatient(patient.id))?.last_result).toBe("bloqueo-av");
  });

  it("notificaciones: por usuario, más recientes primero, lectura individual y total", async () => {
    const n = (id: string, at: string) => ({ id, user_id: doctorId, type: "study_uploaded" as const,
      title: "t", body: "b", link: null, created_at: at, read_at: null });
    const a = randomUUID(), b = randomUUID();
    await store.createNotification(n(a, "2026-09-17T10:00:00.000Z"));
    await store.createNotification(n(b, "2026-09-17T11:00:00.000Z"));
    const lista = await store.notificationsOf(doctorId, 10);
    expect(lista.slice(0, 2).map((x) => x.id)).toEqual([b, a]);
    await store.markNotificationRead(a, doctorId, "2026-09-17T12:00:00.000Z");
    expect((await store.notificationsOf(doctorId)).find((x) => x.id === a)?.read_at).toBeTruthy();
    await store.markAllNotificationsRead(doctorId, "2026-09-17T12:00:00.000Z");
    expect((await store.notificationsOf(doctorId)).every((x) => x.read_at)).toBe(true);
  });

  it("mensajes: un hilo por paciente, en orden, y sólo se marcan los de la otra parte", async () => {
    const cuentaApp = await store.findUserByEmail(config.patientUser.email);
    const msg = (sender_role: "doctor" | "patient", body: string, at: string) => ({
      id: randomUUID(), patient_id: patient.id,
      sender_id: sender_role === "doctor" ? doctorId : cuentaApp!.id,
      sender_role, body, study_id: null, prescription_id: null, created_at: at, read_at: null,
    });
    await store.createMessage(msg("patient", "segundo", "2026-09-18T11:00:00.000Z"));
    await store.createMessage(msg("doctor", "primero", "2026-09-18T10:00:00.000Z"));

    const hilo = await store.messagesOf(patient.id);
    expect(hilo.map((m) => m.body)).toEqual(["primero", "segundo"]);

    // El médico lee: se marca el del paciente, no el suyo.
    expect(await store.markMessagesRead(patient.id, "doctor", "2026-09-18T12:00:00.000Z")).toBe(1);
    const leido = await store.messagesOf(patient.id);
    expect(leido.find((m) => m.sender_role === "patient")?.read_at).toBeTruthy();
    expect(leido.find((m) => m.sender_role === "doctor")?.read_at).toBeNull();
    // Volver a marcar no cuenta lo ya leído.
    expect(await store.markMessagesRead(patient.id, "doctor", "2026-09-18T13:00:00.000Z")).toBe(0);
  });

  it("anuncios: destinatarios activos por rol y anuncio completo de ida y vuelta", async () => {
    const medicos = await store.activeUserIds(["doctor"]);
    expect(medicos).toContain(doctorId);
    const pacientes = await store.activeUserIds(["patient"]);
    const app = await store.findUserByEmail(config.patientUser.email);
    expect(pacientes).toContain(app!.id);
    expect(pacientes).not.toContain(doctorId);
    // Un médico desactivado no recibe anuncios.
    await store.setUserActive(doctorId, false);
    expect(await store.activeUserIds(["doctor"])).not.toContain(doctorId);
    await store.setUserActive(doctorId, true);

    const a = {
      id: randomUUID(), kind: "mantenimiento" as const, audience: "todos" as const, title: "Mantenimiento",
      summary: "Pausa de una hora.", body: "Primer párrafo.\n\nSegundo.",
      images: ["expedientes/anuncios/3f1c2a1e-1111-4a4a-9b9b-123456789abc.png"],
      links: [{ label: "Estado", url: "https://example.com/estado" }],
      starts_at: "2030-01-07T10:00:00.000Z", ends_at: "2030-01-07T11:00:00.000Z",
      created_by: "admin@x.mx", created_at: "2026-09-18T10:00:00.000Z", recipients: 7,
    };
    await store.createAnnouncement(a);
    await store.createAnnouncement({ ...a, id: randomUUID(), created_at: "2026-09-18T11:00:00.000Z", title: "Otro" });
    expect(await store.findAnnouncement(a.id)).toEqual(a);
    expect((await store.announcements(1))[0].title).toBe("Otro");
    expect(await store.findAnnouncement(randomUUID())).toBeUndefined();
  });

  it("bitácora de auditoría: registra y devuelve lo más reciente primero", async () => {
    await store.log("contrato@x.mx", "prueba_1", "e:1");
    await new Promise((r) => setTimeout(r, 5));
    await store.log("contrato@x.mx", "prueba_2", "e:2");
    const [ultima] = await store.auditEntries(1);
    expect(ultima).toMatchObject({ actor: "contrato@x.mx", action: "prueba_2", entity: "e:2" });
  });
});
