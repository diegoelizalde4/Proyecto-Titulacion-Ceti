// Formatos de fecha y utilidades compartidas. Las fechas se muestran siempre en
// la hora del consultorio, aunque el navegador esté en otra zona.
export const CLINIC_TZ = "America/Mexico_City";

export const fmtDateTime = (iso: string) =>
  new Date(iso).toLocaleString("es-MX", { timeZone: CLINIC_TZ, dateStyle: "medium", timeStyle: "short" });

export const fmtTime = (iso: string) =>
  new Date(iso).toLocaleTimeString("es-MX", { timeZone: CLINIC_TZ, hour: "2-digit", minute: "2-digit" });

/** Fecha AAAA-MM-DD sin hora: se fija a mediodía para que la zona no la mueva un día. */
export const fmtCalendarDate = (date: string, style: "long" | "medium" = "long") =>
  new Date(`${date}T12:00:00`).toLocaleDateString("es-MX", { dateStyle: style });

/** Fecha local (AAAA-MM-DD) del consultorio. */
export const localDate = (at: Date | string) =>
  new Intl.DateTimeFormat("en-CA", { timeZone: CLINIC_TZ, year: "numeric", month: "2-digit", day: "2-digit" })
    .format(new Date(at));

export function addDays(date: string, days: number): string {
  const [y, m, d] = date.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d + days)).toISOString().slice(0, 10);
}

export function weekday(date: string): number {
  const [y, m, d] = date.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d)).getUTCDay();
}

export function ageFrom(birthDate: string, today = localDate(new Date())): number {
  const [by, bm, bd] = birthDate.split("-").map(Number);
  const [ty, tm, td] = today.split("-").map(Number);
  let age = ty - by;
  if (tm < bm || (tm === bm && td < bd)) age--;
  return age;
}

export const fmtSize = (bytes: number) =>
  bytes < 1024 * 1024 ? `${Math.max(1, Math.round(bytes / 1024))} KB` : `${(bytes / 1048576).toFixed(1)} MB`;

export const initials = (name = "") =>
  name.replace(/^(Dr|Dra)\.?\s+/i, "").split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join("").toUpperCase();

export const STATUS_LABEL: Record<string, string> = {
  procesando: "Procesando",
  prediagnosticado: "Prediagnosticado",
  validado: "Validado",
  no_procesado: "No procesado",
};
