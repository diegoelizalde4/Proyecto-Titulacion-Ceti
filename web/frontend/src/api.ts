// Cliente tipado del API. Guarda el access token en memoria + localStorage.
const TOKEN_KEY = "cd_token";

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}
export function setToken(t: string | null) {
  if (t) localStorage.setItem(TOKEN_KEY, t);
  else localStorage.removeItem(TOKEN_KEY);
}

export class ApiError extends Error {
  constructor(public status: number, message: string, public errors: Record<string, string[]> = {}) {
    super(message);
  }
}

async function req<T>(method: string, path: string, body?: unknown, isForm = false): Promise<T> {
  const headers: Record<string, string> = {};
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;
  let payload: BodyInit | undefined;
  if (isForm) payload = body as FormData;
  else if (body !== undefined) { headers["Content-Type"] = "application/json"; payload = JSON.stringify(body); }

  const res = await fetch(`/api${path}`, { method, headers, body: payload });
  if (res.status === 204) return undefined as T;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new ApiError(res.status, (data as any).message ?? "Error de red", (data as any).errors);
  return data as T;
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
  patients: (search = "") => req<any>("GET", `/patients?search=${encodeURIComponent(search)}`),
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
};
