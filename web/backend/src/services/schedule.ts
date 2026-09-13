// Horario del médico y cálculo de huecos para citas.
//
// El horario se guarda en hora local del consultorio ("09:00" a "17:00" los
// lunes) y las citas en UTC. La conversión usa la base de zonas horarias de
// Intl, así que no depende de la zona del servidor (en Azure es UTC).
import { config } from "../config.js";
import type { Appointment, AvailabilityBlock, DoctorSchedule } from "../types.js";

export const WEEKDAYS = ["domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"];

/** Lunes a viernes de 9:00 a 17:00, citas de 30 minutos. */
export function defaultSchedule(doctorId: string): DoctorSchedule {
  return {
    doctor_id: doctorId,
    slot_minutes: 30,
    blocks: [1, 2, 3, 4, 5].map((weekday) => ({ weekday, start: "09:00", end: "17:00" })),
  };
}

/** Minutos que la zona va adelantada respecto a UTC en ese instante (CDMX: -360). */
function offsetMinutes(tz: string, at: Date): number {
  const parts = Object.fromEntries(
    new Intl.DateTimeFormat("en-US", {
      timeZone: tz, hourCycle: "h23",
      year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", second: "2-digit",
    }).formatToParts(at).map((p) => [p.type, p.value]));
  const asUtc = Date.UTC(+parts.year, +parts.month - 1, +parts.day, +parts.hour, +parts.minute, +parts.second);
  return Math.round((asUtc - at.getTime()) / 60000);
}

/** Instante UTC que corresponde a una fecha y hora locales del consultorio. */
export function zonedTimeToUtc(date: string, time: string, tz = config.clinicTimeZone): Date {
  const [y, m, d] = date.split("-").map(Number);
  const [hh, mm] = time.split(":").map(Number);
  const guess = Date.UTC(y, m - 1, d, hh, mm);
  const first = offsetMinutes(tz, new Date(guess));
  let utc = guess - first * 60000;
  const second = offsetMinutes(tz, new Date(utc));
  if (second !== first) utc = guess - second * 60000; // cruce de horario de verano
  return new Date(utc);
}

/** Fecha local (AAAA-MM-DD) del consultorio en ese instante. */
export function localDate(at: Date, tz = config.clinicTimeZone): string {
  return new Intl.DateTimeFormat("en-CA", {
    timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit",
  }).format(at);
}

export function isValidDate(value: unknown): value is string {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  const [y, m, d] = value.split("-").map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d));
  return dt.getUTCFullYear() === y && dt.getUTCMonth() === m - 1 && dt.getUTCDate() === d;
}

export function weekday(date: string): number {
  const [y, m, d] = date.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d)).getUTCDay();
}

export function addDays(date: string, days: number): string {
  const [y, m, d] = date.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d + days)).toISOString().slice(0, 10);
}

/** Intervalo UTC [from, to) que cubre un día local completo. */
export function dayRange(date: string, tz = config.clinicTimeZone) {
  return {
    from: zonedTimeToUtc(date, "00:00", tz).toISOString(),
    to: zonedTimeToUtc(addDays(date, 1), "00:00", tz).toISOString(),
  };
}

const toMinutes = (hhmm: string) => {
  const [h, m] = hhmm.split(":").map(Number);
  return h * 60 + m;
};
const toHHMM = (minutes: number) =>
  `${String(Math.floor(minutes / 60)).padStart(2, "0")}:${String(minutes % 60).padStart(2, "0")}`;

/** Devuelve un mensaje si los bloques son incoherentes; null si están bien. */
export function validateBlocks(blocks: AvailabilityBlock[]): string | null {
  for (const b of blocks) {
    if (toMinutes(b.start) >= toMinutes(b.end))
      return `El bloque del ${WEEKDAYS[b.weekday]} (${b.start}-${b.end}) termina antes de empezar.`;
  }
  for (let wd = 0; wd < 7; wd++) {
    const day = blocks.filter((b) => b.weekday === wd).sort((a, b) => toMinutes(a.start) - toMinutes(b.start));
    for (let i = 1; i < day.length; i++) {
      if (toMinutes(day[i].start) < toMinutes(day[i - 1].end))
        return `Los bloques del ${WEEKDAYS[wd]} se traslapan (${day[i - 1].start}-${day[i - 1].end} y ${day[i].start}-${day[i].end}).`;
    }
  }
  return null;
}

export interface Slot {
  starts_at: string;
  ends_at: string;
  label: string; // HH:MM local
}

/**
 * Huecos libres de un día: dentro del horario del médico, sin cruzarse con una
 * cita confirmada y sólo en el futuro.
 */
export function availableSlots(
  schedule: DoctorSchedule, date: string, booked: Appointment[],
  now = new Date(), tz = config.clinicTimeZone,
): Slot[] {
  const wd = weekday(date);
  const step = schedule.slot_minutes;
  const blocks = schedule.blocks
    .filter((b) => b.weekday === wd)
    .sort((a, b) => toMinutes(a.start) - toMinutes(b.start));
  const slots: Slot[] = [];
  for (const block of blocks) {
    for (let m = toMinutes(block.start); m + step <= toMinutes(block.end); m += step) {
      const label = toHHMM(m);
      const start = zonedTimeToUtc(date, label, tz);
      const end = new Date(start.getTime() + step * 60000);
      if (start.getTime() <= now.getTime()) continue;
      const taken = booked.some((a) => a.status === "confirmada"
        && new Date(a.starts_at) < end && new Date(a.ends_at) > start);
      if (!taken) slots.push({ starts_at: start.toISOString(), ends_at: end.toISOString(), label });
    }
  }
  return slots;
}
