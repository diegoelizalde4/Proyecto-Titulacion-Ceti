import { describe, it, expect, beforeAll } from "vitest";
import request from "supertest";
import { app, authToken } from "./helpers.js";
import { config } from "../src/config.js";
import {
  addDays, availableSlots, defaultSchedule, localDate, weekday, zonedTimeToUtc,
} from "../src/services/schedule.js";
import type { Appointment } from "../src/types.js";

let doctor: string;
let patient: string;
let patientId: string;
let date: string;

/** Siguiente día hábil (lunes a viernes) a partir de mañana, en hora del consultorio. */
function nextWeekday(): string {
  let d = addDays(localDate(new Date()), 1);
  while (weekday(d) === 0 || weekday(d) === 6) d = addDays(d, 1);
  return d;
}

beforeAll(async () => {
  doctor = await authToken();
  const login = await request(app).post("/api/auth/login")
    .send({ email: config.patientUser.email, password: config.patientUser.password });
  patient = login.body.access_token;
  const profile = await request(app).get("/api/me/profile").set("Authorization", `Bearer ${patient}`);
  patientId = profile.body.id;
  date = nextWeekday();
});

describe("Cálculo de huecos (unidad)", () => {
  it("convierte la hora local de Ciudad de México a UTC", () => {
    expect(zonedTimeToUtc("2026-09-14", "09:00", "America/Mexico_City").toISOString())
      .toBe("2026-09-14T15:00:00.000Z");
  });

  it("ofrece los huecos del horario y quita los ocupados y los pasados", () => {
    const schedule = defaultSchedule("doc");
    const all = availableSlots(schedule, date, []);
    expect(all).toHaveLength(16); // 9:00 a 17:00 cada 30 min
    expect(all[0].label).toBe("09:00");

    const booked: Appointment = {
      id: "a", doctor_id: "doc", patient_id: "p", starts_at: all[0].starts_at, ends_at: all[0].ends_at,
      status: "confirmada", reason: null, created_by: "patient", created_at: new Date().toISOString(),
    };
    expect(availableSlots(schedule, date, [booked])).toHaveLength(15);
    expect(availableSlots(schedule, date, [{ ...booked, status: "cancelada" }])).toHaveLength(16);
    expect(availableSlots(schedule, date, [], new Date(all[15].ends_at))).toHaveLength(0);
  });

  it("un sábado no hay huecos con el horario por defecto", () => {
    let saturday = date;
    while (weekday(saturday) !== 6) saturday = addDays(saturday, 1);
    expect(availableSlots(defaultSchedule("doc"), saturday, [])).toHaveLength(0);
  });
});

describe("Citas desde la app: autorización automática", () => {
  const asPatient = () => ({ Authorization: `Bearer ${patient}` });
  const asDoctor = () => ({ Authorization: `Bearer ${doctor}` });
  let firstSlot: { starts_at: string; label: string };
  let appointmentId: string;

  it("el paciente ve los días con disponibilidad", async () => {
    const res = await request(app).get("/api/me/appointment-days?days=7").set(asPatient());
    expect(res.status).toBe(200);
    expect(res.body.days).toHaveLength(7);
    expect(res.body.days.some((d: { available: number }) => d.available > 0)).toBe(true);
  });

  it("elige un hueco libre y la cita queda confirmada al instante", async () => {
    const slots = await request(app).get(`/api/me/appointment-slots?date=${date}`).set(asPatient());
    expect(slots.status).toBe(200);
    expect(slots.body.slots.length).toBeGreaterThan(0);
    firstSlot = slots.body.slots[0];

    const res = await request(app).post("/api/me/appointments").set(asPatient())
      .send({ starts_at: firstSlot.starts_at, reason: "Revisión de resultados" });
    expect(res.status).toBe(201);
    expect(res.body.status).toBe("confirmada");
    expect(res.body.message).toContain(firstSlot.label);
    appointmentId = res.body.id;

    const after = await request(app).get(`/api/me/appointment-slots?date=${date}`).set(asPatient());
    expect(after.body.slots.map((s: { starts_at: string }) => s.starts_at)).not.toContain(firstSlot.starts_at);
  });

  it("no deja reservar un horario ya ocupado", async () => {
    const res = await request(app).post("/api/me/appointments").set(asPatient())
      .send({ starts_at: firstSlot.starts_at });
    expect(res.status).toBe(409);
  });

  it("rechaza un horario fuera de la agenda del médico", async () => {
    const res = await request(app).post("/api/me/appointments").set(asPatient())
      .send({ starts_at: zonedTimeToUtc(date, "22:00").toISOString() });
    expect(res.status).toBe(422);
  });

  it("el médico ve la cita en su calendario con el nombre del paciente", async () => {
    const res = await request(app).get(`/api/appointments?from=${date}&to=${date}`).set(asDoctor());
    expect(res.status).toBe(200);
    const cita = res.body.find((a: { id: string }) => a.id === appointmentId);
    expect(cita.patient_name).toBe(config.patientUser.fullName);
  });

  it("el médico agenda una cita y no puede encimar otra", async () => {
    const res = await request(app).post("/api/appointments").set(asDoctor())
      .send({ patient_id: patientId, date, time: "13:00", reason: "Control" });
    expect(res.status).toBe(201);

    const encimada = await request(app).post("/api/appointments").set(asDoctor())
      .send({ patient_id: patientId, date, time: "13:15" });
    expect(encimada.status).toBe(409);
  });

  it("el médico cambia su horario y la app lo refleja", async () => {
    const res = await request(app).put("/api/doctor/schedule").set(asDoctor()).send({
      slot_minutes: 60,
      blocks: [{ weekday: weekday(date), start: "10:00", end: "12:00" }],
    });
    expect(res.status).toBe(200);

    const slots = await request(app).get(`/api/me/appointment-slots?date=${date}`).set(asPatient());
    expect(slots.body.slots.map((s: { label: string }) => s.label)).toEqual(["10:00", "11:00"]);
  });

  it("rechaza bloques de horario que se traslapan", async () => {
    const wd = weekday(date);
    const res = await request(app).put("/api/doctor/schedule").set(asDoctor()).send({
      slot_minutes: 30,
      blocks: [{ weekday: wd, start: "09:00", end: "12:00" }, { weekday: wd, start: "11:00", end: "14:00" }],
    });
    expect(res.status).toBe(422);
  });

  it("el paciente cancela su cita", async () => {
    const res = await request(app).post(`/api/appointments/${appointmentId}/cancel`).set(asPatient());
    expect(res.status).toBe(200);
    expect(res.body.status).toBe("cancelada");

    const mine = await request(app).get("/api/me/appointments").set(asPatient());
    expect(mine.body.find((a: { id: string }) => a.id === appointmentId).status).toBe("cancelada");
  });
});
