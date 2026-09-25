// Cliente tipado del API.
//
// El access_token dura 15 minutos. Antes la web no lo renovaba: al vencer, cada
// petición respondía 401 y las páginas se quedaban en blanco sin explicación.
// Ahora, ante un 401, se canjea el refresh_token por una sesión nueva y se repite
// la petición una vez; si ya no se puede, se avisa (evento `cd:session-expired`)
// y la app regresa al inicio de sesión.
//
// El refresh_token (7 días) se guarda en sessionStorage, no en localStorage: la
// sesión termina al cerrar el navegador, que es lo prudente en una computadora
// de consultorio que usa más de una persona.
const TOKEN_KEY = "cd_token";
const REFRESH_KEY = "cd_refresh";
export const SESSION_EXPIRED_EVENT = "cd:session-expired";

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}
export function setToken(t: string | null) {
  if (t) localStorage.setItem(TOKEN_KEY, t);
  else localStorage.removeItem(TOKEN_KEY);
}
export function setRefreshToken(t: string | null) {
  try {
    if (t) sessionStorage.setItem(REFRESH_KEY, t);
    else sessionStorage.removeItem(REFRESH_KEY);
  } catch { /* sin almacenamiento: la sesión dura lo que el access_token */ }
}
const getRefreshToken = () => { try { return sessionStorage.getItem(REFRESH_KEY); } catch { return null; } };

// Varias peticiones pueden recibir 401 a la vez (la campana, la página): una
// sola renovación para todas.
let renewing: Promise<string | null> | null = null;
function renewSession(): Promise<string | null> {
  const refresh = getRefreshToken();
  if (!refresh) return Promise.resolve(null);
  renewing ??= fetch("/api/auth/refresh", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: refresh }),
  }).then(async (res) => {
    if (!res.ok) return null;
    const data = await res.json();
    setToken(data.access_token);
    setRefreshToken(data.refresh_token);
    return data.access_token as string;
  }).catch(() => null).finally(() => { renewing = null; });
  return renewing;
}

function expireSession() {
  setToken(null);
  setRefreshToken(null);
  window.dispatchEvent(new Event(SESSION_EXPIRED_EVENT));
}

export class ApiError extends Error {
  constructor(public status: number, message: string, public errors: Record<string, string[]> = {}) {
    super(message);
  }
}

async function req<T>(method: string, path: string, body?: unknown, isForm = false, retry = false): Promise<T> {
  const headers: Record<string, string> = {};
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;
  let payload: BodyInit | undefined;
  if (isForm) payload = body as FormData;
  else if (body !== undefined) { headers["Content-Type"] = "application/json"; payload = JSON.stringify(body); }

  const res = await fetch(`/api${path}`, { method, headers, body: payload });
  // Token vencido: se renueva una vez y se repite. Las rutas /auth quedan fuera
  // (su 401 significa credenciales o código incorrectos, no sesión vencida).
  if (res.status === 401 && !path.startsWith("/auth/")) {
    if (!retry && (await renewSession())) return req<T>(method, path, body, isForm, true);
    if (token) expireSession();
  }
  if (res.status === 204) return undefined as T;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new ApiError(res.status, (data as any).message ?? "Error de red", (data as any).errors);
  return data as T;
}

/** Alerta urgente pendiente (GET /alerts). */
export interface UrgentAlert {
  id: string;
  study_id: string;
  created_at: string;
  study_created_at: string;
  patient: { id: string; full_name: string; record_number: string; age: number; sex: string };
  predicted_class: string | null;
  confidence: number | null;
  reasons: string[];
}

/**
 * Avisos en tiempo real (GET /api/events, Server-Sent Events).
 *
 * Se lee con fetch y no con EventSource porque EventSource no puede mandar el
 * encabezado Authorization. Si la conexión se cae (red, reinicio del backend,
 * token vencido) se vuelve a abrir sola: primero a los 2 s y cada vez más
 * espaciado, hasta 30 s. Un 401 renueva la sesión antes de reintentar; si ya no
 * se puede, se deja de intentar. Devuelve la función para cerrar.
 */
export function openEvents(onEvent: (event: string, data: any) => void): () => void {
  let closed = false;
  let ctrl: AbortController | null = null;
  let wait = 2000;
  let timer: number | undefined;

  const retry = () => {
    if (closed) return;
    timer = window.setTimeout(connect, wait);
    wait = Math.min(wait * 2, 30_000);
  };

  async function connect() {
    if (closed) return;
    const token = getToken();
    if (!token) return;
    ctrl = new AbortController();
    try {
      const res = await fetch("/api/events", { headers: { Authorization: `Bearer ${token}` }, signal: ctrl.signal });
      if (res.status === 401) {
        if (await renewSession()) { wait = 2000; return void connect(); }
        return;
      }
      if (!res.ok || !res.body) return retry();
      wait = 2000;
      const reader = res.body.getReader();
      const dec = new TextDecoder();
      let buf = "";
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        let cut: number;
        while ((cut = buf.indexOf("\n\n")) >= 0) {
          const frame = buf.slice(0, cut);
          buf = buf.slice(cut + 2);
          let event = "message";
          const data: string[] = [];
          for (const line of frame.split("\n")) {
            if (line.startsWith("event: ")) event = line.slice(7);
            else if (line.startsWith("data: ")) data.push(line.slice(6));
          }
          if (data.length) {
            try { onEvent(event, JSON.parse(data.join("\n"))); } catch { /* evento mal formado */ }
          }
        }
      }
    } catch {
      if (closed) return;
    }
    retry();
  }

  void connect();
  return () => {
    closed = true;
    window.clearTimeout(timer);
    ctrl?.abort();
  };
}

function form(fields: Record<string, string | Blob | undefined>): FormData {
  const fd = new FormData();
  for (const [k, v] of Object.entries(fields)) if (v !== undefined) fd.append(k, v);
  return fd;
}

export const api = {
  login: (email: string, password: string) =>
    req<any>("POST", "/auth/login", { email, password }),
  verifyMfa: (mfa_token: string, code: string) =>
    req<any>("POST", "/auth/mfa/verify", { mfa_token, code }),
  me: () => req<any>("GET", "/me"),
  patients: (search = "") => req<any>("GET", `/patients?per_page=200&search=${encodeURIComponent(search)}`),
  patient: (id: string) => req<any>("GET", `/patients/${id}`),
  createPatient: (body: any) => req<any>("POST", "/patients", body),
  issueActivationCode: (patientId: string) => req<any>("POST", `/patients/${patientId}/activation-code`),
  study: (id: string) => req<any>("GET", `/studies/${id}`),
  createStudy: (patientId: string, file: File) => {
    const fd = new FormData();
    fd.append("patient_id", patientId);
    fd.append("image", file);
    return req<any>("POST", "/studies", fd, true);
  },
  validate: (studyId: string, body: any) => req<any>("POST", `/studies/${studyId}/validate`, body),
  /** Vuelve a analizar la foto con la distribución de derivaciones que acomodó el médico. */
  reanalyzeStudy: (studyId: string, layout: { quad: [number, number][]; rows: number[]; cols: number[] }) =>
    req<any>("POST", `/studies/${studyId}/reanalyze`, { layout }),
  /** Quita un estudio sin validar que no debió subirse (médico con acceso o administrador). */
  deleteStudy: (studyId: string, reason: string) => req<void>("DELETE", `/studies/${studyId}`, { reason }),
  medications: (search = "") => req<any>("GET", `/medications?search=${encodeURIComponent(search)}`),
  createPrescription: (body: any) => req<any>("POST", "/prescriptions", body),
  signPrescription: (id: string, signature_password: string) =>
    req<any>("POST", `/prescriptions/${id}/sign`, { signature_password }),
  prescriptions: (patientId: string) => req<any[]>("GET", `/patients/${patientId}/prescriptions`),

  // Datos y expediente del paciente
  updatePatient: (id: string, body: any) => req<any>("PUT", `/patients/${id}`, body),
  notes: (patientId: string) => req<any[]>("GET", `/patients/${patientId}/notes`),
  addNote: (patientId: string, body: string) => req<any>("POST", `/patients/${patientId}/notes`, { body }),
  files: (patientId: string) => req<any[]>("GET", `/patients/${patientId}/files`),
  uploadFile: (patientId: string, file: File, description?: string) =>
    req<any>("POST", `/patients/${patientId}/files`, form({ file, description: description || undefined }), true),

  // Perfil del médico
  doctorProfile: () => req<any>("GET", "/doctor/profile"),
  updateDoctorProfile: (body: any) => req<any>("PUT", "/doctor/profile", body),
  uploadDoctorPhoto: (photo: File) => req<any>("POST", "/doctor/profile/photo", form({ photo }), true),

  // Horario y citas
  schedule: () => req<any>("GET", "/doctor/schedule"),
  saveSchedule: (body: any) => req<any>("PUT", "/doctor/schedule", body),
  appointments: (from: string, to: string) => req<any[]>("GET", `/appointments?from=${from}&to=${to}`),
  createAppointment: (body: any) => req<any>("POST", "/appointments", body),
  cancelAppointment: (id: string) => req<any>("POST", `/appointments/${id}/cancel`),

  // Categorías de diagnóstico, notificaciones y estadísticas
  categories: () => req<any[]>("GET", "/categories"),
  createCategory: (label: string) => req<any>("POST", "/categories", { label }),
  notifications: () => req<{ unread: number; data: any[] }>("GET", "/notifications"),
  readNotification: (id: string) => req<any>("POST", `/notifications/${id}/read`),
  readAllNotifications: () => req<any>("POST", "/notifications/read-all"),
  deleteNotification: (id: string) => req<void>("DELETE", `/notifications/${id}`),
  clearNotifications: () => req<void>("DELETE", "/notifications"),
  dashboardStats: (months = 6) => req<any>("GET", `/dashboard/stats?months=${months}`),

  // Alertas de estudios de riesgo alto (pantalla completa hasta que el médico las ve)
  alerts: () => req<UrgentAlert[]>("GET", "/alerts"),
  ackAlert: (id: string) => req<void>("POST", `/alerts/${id}/ack`),

  // Mensajes con el paciente (un hilo por expediente)
  /** Panel del médico: cola priorizada por riesgo y lo del día. */
  dashboardOverview: () => req<any>("GET", "/dashboard/overview"),
  /** Bandeja de mensajes: una conversación por paciente, la más reciente arriba. */
  messageThreads: () => req<any[]>("GET", "/messages/threads"),
  messages: (patientId: string) => req<{ unread: number; data: any[] }>("GET", `/patients/${patientId}/messages`),
  sendMessage: (patientId: string, body: { body: string; study_id?: string; prescription_id?: string }) =>
    req<any>("POST", `/patients/${patientId}/messages`, body),
  readMessages: (patientId: string) => req<{ read: number }>("POST", `/patients/${patientId}/messages/read`),

  // Transferencia del paciente a otro médico titular
  doctorDirectory: () => req<any[]>("GET", "/doctors/directory"),
  transferPatient: (patientId: string, body: { to_doctor_id: string; keep_access: boolean; reason?: string }) =>
    req<any>("POST", `/patients/${patientId}/transfer`, body),

  // Anuncios del administrador (lectura)
  announcement: (id: string) => req<any>("GET", `/announcements/${id}`),
  currentAnnouncements: () => req<any[]>("GET", "/announcements/current"),

  // Administración
  admin: {
    doctors: () => req<any[]>("GET", "/admin/doctors"),
    createDoctor: (body: any) => req<any>("POST", "/admin/doctors", body),
    updateDoctor: (id: string, body: any) => req<any>("PUT", `/admin/doctors/${id}`, body),
    setPasswords: (id: string, body: any) => req<any>("POST", `/admin/doctors/${id}/password`, body),
    resetAuthenticator: (id: string) => req<any>("POST", `/admin/doctors/${id}/reset-authenticator`),
    transfer: (id: string, to_doctor_id: string, keep_access: boolean) =>
      req<any>("POST", `/admin/doctors/${id}/transfer`, { to_doctor_id, keep_access }),
    patients: () => req<any[]>("GET", "/admin/patients"),
    addDoctor: (patientId: string, doctor_id: string, principal = false) =>
      req<any[]>("POST", `/admin/patients/${patientId}/doctors`, { doctor_id, principal }),
    removeDoctor: (patientId: string, doctorId: string) =>
      req<any[]>("DELETE", `/admin/patients/${patientId}/doctors/${doctorId}`),
    audit: (limit = 50) => req<any[]>("GET", `/admin/audit?limit=${limit}`),
    /** Estudios sin validar de todos los pacientes, para quitar los que no debieron subirse. */
    studies: () => req<any[]>("GET", "/admin/studies"),
    announcements: () => req<any[]>("GET", "/admin/announcements"),
    createAnnouncement: (body: any) => req<any>("POST", "/admin/announcements", body),
    uploadAnnouncementImage: (image: File) =>
      req<{ key: string }>("POST", "/admin/announcements/images", form({ image }), true),
  },
};
