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
  constructor(public status: number, message: string, public errors: Record<string, string[]> = {}) {
    super(message);
  }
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
  if (!res.ok) throw new ApiError(res.status, (data as any).message ?? "Error de red", (data as any).errors ?? {});
  return data as T;
}

/**
 * Envío multipart (fotos del ECG).
 *
 * En Android e iOS NO se usa fetch: desde el SDK 52 el `fetch` global es el de
 * Expo (expo/fetch), que no entiende las partes { uri, name, type } de React
 * Native y lanza "Unsupported FormDataPart implementation". XMLHttpRequest sigue
 * siendo el de React Native, que lee el archivo desde la uri y lo sube en
 * streaming, sin cargarlo entero en memoria de JavaScript.
 */
export function postForm<T>(path: string, form: FormData): Promise<T> {
  if (Platform.OS === "web") return req<T>("POST", path, form);

  return new Promise<T>((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${API_BASE}${path}`);
    xhr.setRequestHeader("Accept", "application/json");
    if (token) xhr.setRequestHeader("Authorization", `Bearer ${token}`);
    // La inferencia de la IA puede tardar; sin límite, una red caída dejaría la pantalla esperando.
    xhr.timeout = 120_000;
    xhr.onload = () => {
      let data: any = {};
      try { data = xhr.responseText ? JSON.parse(xhr.responseText) : {}; } catch { /* respuesta no JSON */ }
      if (xhr.status >= 200 && xhr.status < 300) resolve(data as T);
      else reject(new ApiError(xhr.status, data.message ?? "No se pudo enviar el archivo.", data.errors ?? {}));
    };
    xhr.onerror = () => reject(new ApiError(0, "Sin conexión con el servidor. Revisa tu internet e inténtalo de nuevo."));
    xhr.ontimeout = () => reject(new ApiError(0, "El servidor tardó demasiado en responder. Inténtalo de nuevo."));
    // Sin Content-Type: React Native lo pone con el boundary del multipart.
    xhr.send(form);
  });
}

export const api = {
  /** Primer paso. Con device_token de un teléfono de confianza, el paciente entra sin código. */
  login: (email: string, password: string, device_token?: string) =>
    req<any>("POST", "/auth/login", { email, password, device_token }),
  verifyMfa: (mfa_token: string, code: string, device_name?: string) =>
    req<any>("POST", "/auth/mfa/verify", { mfa_token, code, device_name }),
  activationStart: (email: string, code: string) =>
    req<any>("POST", "/auth/activation/start", { email, code }),
  activationComplete: (body: { activation_token: string; password: string; code: string; device_name?: string }) =>
    req<any>("POST", "/auth/activation/complete", body),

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
    fd.append("image", file as any);
    return postForm<any>("/studies", fd);
  },
};
