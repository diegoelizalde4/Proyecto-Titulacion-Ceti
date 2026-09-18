// Horario del médico y citas.
//
// El médico define su horario semanal y agenda desde el calendario web. El
// paciente, desde la app, sólo puede elegir huecos libres de ese horario: si el
// hueco sigue libre al guardar, la cita queda confirmada en ese momento.
import { Router, type Request, type Response } from "express";
import { randomUUID } from "node:crypto";
import { z } from "zod";
import { store } from "../store/index.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";
import {
  addDays, availableSlots, dayRange, isValidDate, localDate, validateBlocks, weekday, zonedTimeToUtc,
} from "../services/schedule.js";
import type { Appointment, Patient } from "../types.js";
import { dateTimeLabel, notify, notifyPatient } from "../services/notify.js";

export const appointmentsRouter = Router();

const HHMM = /^([01]\d|2[0-3]):[0-5]\d$/;
const MAX_DAYS_AHEAD = 60;
const dateSchema = z.string().refine(isValidDate, "Fecha inválida (AAAA-MM-DD).");

/** ¿El médico ya tiene una cita confirmada que se cruce con [start, end)? */
async function overlaps(doctorId: string, start: Date, end: Date): Promise<boolean> {
  const list = await store.appointmentsOfDoctor(doctorId, start.toISOString(), end.toISOString());
  return list.some((a) => a.status === "confirmada");
}

// ---------------------------------------------------------------------------
// Horario del médico
// ---------------------------------------------------------------------------
const scheduleSchema = z.object({
  slot_minutes: z.union([z.literal(15), z.literal(20), z.literal(30), z.literal(45), z.literal(60)]),
  blocks: z.array(z.object({
    weekday: z.number().int().min(0).max(6),
    start: z.string().regex(HHMM, "Hora inválida (HH:MM)."),
    end: z.string().regex(HHMM, "Hora inválida (HH:MM)."),
  })).max(42),
});

appointmentsRouter.get("/doctor/schedule", requireAuth, requireDoctor, async (req, res) => {
  res.json(await store.scheduleOf(req.user!.id));
});

appointmentsRouter.put("/doctor/schedule", requireAuth, requireDoctor, async (req, res) => {
  const parsed = scheduleSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Horario inválido.", errors: parsed.error.flatten().fieldErrors });
  const problem = validateBlocks(parsed.data.blocks);
  if (problem) return res.status(422).json({ message: problem });

  const schedule = { doctor_id: req.user!.id, ...parsed.data };
  await store.setSchedule(schedule);
  await store.log(req.user!.email, "schedule_updated", `user:${req.user!.id}`);
  res.json(schedule);
});

// ---------------------------------------------------------------------------
// Calendario del médico
// ---------------------------------------------------------------------------
appointmentsRouter.get("/appointments", requireAuth, requireDoctor, async (req, res) => {
  const from = String(req.query.from ?? localDate(new Date()));
  const to = String(req.query.to ?? addDays(from, 30));
  if (!isValidDate(from) || !isValidDate(to) || to < from)
    return res.status(422).json({ message: "Rango de fechas inválido." });
  res.json(await store.appointmentsOfDoctor(
    req.user!.id, dayRange(from).from, dayRange(to).to));
});

const doctorAppointmentSchema = z.object({
  patient_id: z.string().min(1),
  date: dateSchema,
  time: z.string().regex(HHMM, "Hora inválida (HH:MM)."),
  duration_minutes: z.number().int().min(10).max(240).optional(),
  reason: z.string().trim().max(300).optional(),
});

appointmentsRouter.post("/appointments", requireAuth, requireDoctor, async (req, res) => {
  const parsed = doctorAppointmentSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Cita inválida.", errors: parsed.error.flatten().fieldErrors });
  const data = parsed.data;

  const patient = await store.findPatient(data.patient_id);
  if (!patient || !(await store.canAccessPatient(patient.id, req.user!.id)))
    return res.status(422).json({ message: "patient_id inválido o sin acceso." });

  const schedule = await store.scheduleOf(req.user!.id);
  const start = zonedTimeToUtc(data.date, data.time);
  const end = new Date(start.getTime() + (data.duration_minutes ?? schedule.slot_minutes) * 60000);
  if (start.getTime() <= Date.now())
    return res.status(422).json({ message: "No se puede agendar una cita en el pasado." });
  if (await overlaps(req.user!.id, start, end))
    return res.status(409).json({ message: "Ya tienes una cita en ese horario." });

  const appointment: Appointment = {
    id: randomUUID(), doctor_id: req.user!.id, patient_id: patient.id,
    starts_at: start.toISOString(), ends_at: end.toISOString(), status: "confirmada",
    reason: data.reason || null, created_by: "doctor", created_at: new Date().toISOString(),
  };
  if (!(await store.createAppointment(appointment)))
    return res.status(409).json({ message: "Ya tienes una cita en ese horario." });
  await store.log(req.user!.email, "appointment_created", `appointment:${appointment.id}`);
  await notifyPatient(patient, "appointment_created", "Tienes una cita",
    `${req.user!.full_name} te agendó una cita el ${dateTimeLabel(appointment.starts_at)}.`, "app:appointments");
  res.status(201).json({ ...appointment, patient_name: patient.full_name });
});

appointmentsRouter.post("/appointments/:id/cancel", requireAuth, async (req, res) => {
  const appointment = await store.findAppointment(req.params.id);
  if (!appointment) return res.status(404).json({ message: "Cita no encontrada." });

  const isDoctor = req.user!.role === "doctor" && appointment.doctor_id === req.user!.id;
  const own = req.user!.role === "patient" ? await store.patientByUser(req.user!.id) : undefined;
  const isPatient = own?.id === appointment.patient_id;
  if (!isDoctor && !isPatient) return res.status(403).json({ message: "Sin acceso a esta cita." });

  if (appointment.status !== "cancelada") {
    await store.cancelAppointment(appointment.id);
    await store.log(req.user!.email, "appointment_cancelled", `appointment:${appointment.id}`);
    // Avisa a la otra parte: quien cancela ya lo sabe.
    const cuando = dateTimeLabel(appointment.starts_at);
    if (isDoctor) {
      const patient = await store.findPatient(appointment.patient_id);
      if (patient) await notifyPatient(patient, "appointment_cancelled", "Tu cita fue cancelada",
        `${req.user!.full_name} canceló tu cita del ${cuando}. Puedes pedir otra desde la app.`, "app:appointments");
    } else {
      await notify([appointment.doctor_id], "appointment_cancelled", "Cita cancelada por el paciente",
        `${own!.full_name} canceló su cita del ${cuando}.`, "/calendario");
    }
  }
  res.json({ ...appointment, status: "cancelada" });
});

// ---------------------------------------------------------------------------
// Paciente (app móvil)
// ---------------------------------------------------------------------------
async function myPatient(req: Request, res: Response): Promise<Patient | undefined> {
  const p = await store.patientByUser(req.user!.id);
  if (!p) res.status(404).json({ message: "Sin expediente vinculado." });
  return p ?? undefined;
}

appointmentsRouter.get("/me/appointments", requireAuth, async (req, res) => {
  const p = await myPatient(req, res);
  if (!p) return;
  const doctor = await store.findUserById(p.doctor_id);
  const list = await store.appointmentsOfPatient(p.id);
  res.json(list.map((a) => ({ ...a, doctor_name: doctor?.full_name ?? null })));
});

/** Días de las próximas semanas con cuántos huecos libres tiene cada uno. */
appointmentsRouter.get("/me/appointment-days", requireAuth, async (req, res) => {
  const p = await myPatient(req, res);
  if (!p) return;
  const days = Math.min(Math.max(Number(req.query.days ?? 14) || 14, 1), MAX_DAYS_AHEAD);
  const today = localDate(new Date());
  const last = addDays(today, days - 1);
  const schedule = await store.scheduleOf(p.doctor_id);
  const booked = await store.appointmentsOfDoctor(p.doctor_id, dayRange(today).from, dayRange(last).to);
  const result = [];
  for (let i = 0; i < days; i++) {
    const date = addDays(today, i);
    result.push({ date, weekday: weekday(date), available: availableSlots(schedule, date, booked).length });
  }
  res.json({ slot_minutes: schedule.slot_minutes, days: result });
});

appointmentsRouter.get("/me/appointment-slots", requireAuth, async (req, res) => {
  const p = await myPatient(req, res);
  if (!p) return;
  const date = String(req.query.date ?? "");
  const today = localDate(new Date());
  if (!isValidDate(date) || date < today || date > addDays(today, MAX_DAYS_AHEAD))
    return res.status(422).json({ message: `Elige una fecha entre hoy y ${MAX_DAYS_AHEAD} días.` });

  const schedule = await store.scheduleOf(p.doctor_id);
  const range = dayRange(date);
  const booked = await store.appointmentsOfDoctor(p.doctor_id, range.from, range.to);
  const doctor = await store.findUserById(p.doctor_id);
  res.json({
    date, slot_minutes: schedule.slot_minutes, doctor_name: doctor?.full_name ?? null,
    slots: availableSlots(schedule, date, booked),
  });
});

const patientAppointmentSchema = z.object({
  starts_at: z.string().datetime({ offset: true, message: "starts_at debe ser una fecha ISO 8601." }),
  reason: z.string().trim().max(300).optional(),
});

appointmentsRouter.post("/me/appointments", requireAuth, async (req, res) => {
  const p = await myPatient(req, res);
  if (!p) return;
  const parsed = patientAppointmentSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Cita inválida.", errors: parsed.error.flatten().fieldErrors });

  const start = new Date(parsed.data.starts_at);
  const date = localDate(start);
  const today = localDate(new Date());
  if (date < today || date > addDays(today, MAX_DAYS_AHEAD))
    return res.status(422).json({ message: `Elige una fecha entre hoy y ${MAX_DAYS_AHEAD} días.` });

  // 1) ¿Es un hueco del horario del médico? 2) ¿Sigue libre?
  const schedule = await store.scheduleOf(p.doctor_id);
  const slot = availableSlots(schedule, date, []).find((s) => s.starts_at === start.toISOString());
  if (!slot)
    return res.status(422).json({ message: "Ese horario no está dentro de la agenda del médico." });
  if (await overlaps(p.doctor_id, new Date(slot.starts_at), new Date(slot.ends_at)))
    return res.status(409).json({ message: "Ese horario acaba de ocuparse. Elige otro." });

  const appointment: Appointment = {
    id: randomUUID(), doctor_id: p.doctor_id, patient_id: p.id,
    starts_at: slot.starts_at, ends_at: slot.ends_at, status: "confirmada",
    reason: parsed.data.reason || null, created_by: "patient", created_at: new Date().toISOString(),
  };
  if (!(await store.createAppointment(appointment)))
    return res.status(409).json({ message: "Ese horario acaba de ocuparse. Elige otro." });

  await store.log(req.user!.email, "appointment_requested", `appointment:${appointment.id}`);
  await notify([p.doctor_id], "appointment_requested", "Nueva cita",
    `${p.full_name} agendó una cita para el ${date} a las ${slot.label}.`, "/calendario");
  const doctor = await store.findUserById(p.doctor_id);
  res.status(201).json({
    ...appointment,
    doctor_name: doctor?.full_name ?? null,
    message: `Cita confirmada el ${date} a las ${slot.label}.`,
  });
});
