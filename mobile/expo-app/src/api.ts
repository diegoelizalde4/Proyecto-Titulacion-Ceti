// Cliente del API del backend web. En web (Expo web) usa localhost; en dispositivo
// hay que apuntar a la IP del backend (EXPO_PUBLIC_API_URL).
import { Platform } from "react-native";

export const API_BASE =
  process.env.EXPO_PUBLIC_API_URL ??
  (Platform.OS === "web" ? "http://localhost:4000/api" : "http://10.0.2.2:4000/api");

let token: string | null = null;
export function setToken(t: string | null) { token = t; }
export function getToken() { return token; }

export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message); }
}

async function req<T>(method: string, path: string, body?: unknown): Promise<T> {
  const headers: Record<string, string> = {};
  if (token) headers["Authorization"] = `Bearer ${token}`;
  let payload: BodyInit | undefined;
  if (body instanceof FormData) payload = body as any;
  else if (body !== undefined) { headers["Content-Type"] = "application/json"; payload = JSON.stringify(body); }

  const res = await fetch(`${API_BASE}${path}`, { method, headers, body: payload });
  if (res.status === 204) return undefined as T;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new ApiError(res.status, (data as any).message ?? "Error de red");
  return data as T;
}

export const api = {
  login: (email: string, password: string) => req<any>("POST", "/auth/login", { email, password }),
  profile: () => req<any>("GET", "/me/profile"),
  studies: () => req<any[]>("GET", "/me/studies"),
  study: (id: string) => req<any>("GET", `/studies/${id}`),
  prescriptions: () => req<any[]>("GET", "/me/prescriptions"),
  appointments: () => req<any[]>("GET", "/me/appointments"),
  appointmentDays: (days = 14) => req<any>("GET", `/me/appointment-days?days=${days}`),
  appointmentSlots: (date: string) => req<any>("GET", `/me/appointment-slots?date=${date}`),
  requestAppointment: (body: { starts_at: string; reason?: string }) => req<any>("POST", "/me/appointments", body),
  cancelAppointment: (id: string) => req<any>("POST", `/appointments/${id}/cancel`),
  uploadStudy: (file: { uri: string; name: string; type: string }) => {
    const fd = new FormData();
    // En web, fetch acepta Blob; en native, el objeto {uri,name,type}.
    fd.append("image", file as any);
    return req<any>("POST", "/studies", fd);
  },
};
