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
  constructor(public status: number, message: string) { super(message); }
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
  if (!res.ok) throw new ApiError(res.status, (data as any).message ?? "Error de red");
  return data as T;
}

export const api = {
  login: (email: string, password: string) =>
    req<any>("POST", "/auth/login", { email, password }),
  me: () => req<any>("GET", "/me"),
  patients: (search = "") => req<any>("GET", `/patients?search=${encodeURIComponent(search)}`),
  patient: (id: string) => req<any>("GET", `/patients/${id}`),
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
};
