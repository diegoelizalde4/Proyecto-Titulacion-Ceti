// Sesión recordada entre aperturas de la app.
//
// Antes el token vivía sólo en memoria: cerrar la app —o reinstalarla después de
// compilar— obligaba al paciente a escribir correo, contraseña y, si el teléfono
// era nuevo para el servidor, el código del autenticador. Para una persona que
// abre la app a revisar una receta eso es demasiada ceremonia.
//
// Se guarda únicamente el `refresh_token` (7 días, renovable) y los datos
// públicos del usuario, en SecureStore (Android Keystore), igual que el token del
// teléfono de confianza. El `access_token` (15 min) NO se guarda: se pide uno
// nuevo al abrir la app y cuando el servidor responde 401.
//
// Qué implica: quien desbloquee el teléfono entra a la app sin contraseña,
// como en cualquier app de banca o mensajería. La contraseña se vuelve a pedir
// al cerrar sesión, tras 7 días sin abrirla, o si el administrador desactiva la
// cuenta (el servidor deja de renovar).
import * as SecureStore from "expo-secure-store";
import { Platform } from "react-native";
import { ApiError, api, setToken, setTokenRenewer } from "./api";

const KEY = "cd_sesion";

interface StoredSession {
  refresh_token: string;
  user: unknown;
}

/** Guarda la sesión que devolvió el servidor. Sin almacén seguro, no hace nada. */
export async function saveSession(session: { refresh_token?: string; user?: unknown }): Promise<void> {
  if (Platform.OS === "web" || !session?.refresh_token) return;
  try {
    const dato: StoredSession = { refresh_token: session.refresh_token, user: session.user };
    await SecureStore.setItemAsync(KEY, JSON.stringify(dato));
  } catch (e) {
    // La sesión sigue viva en memoria; sólo no se recordará al reabrir.
    console.warn("[session] No se pudo guardar la sesión:", e);
  }
}

export async function clearSession(): Promise<void> {
  if (Platform.OS === "web") return;
  try {
    await SecureStore.deleteItemAsync(KEY);
  } catch {
    /* si no se puede borrar, la renovación fallará y se pedirá la contraseña */
  }
}

async function readSession(): Promise<StoredSession | null> {
  if (Platform.OS === "web") return null;
  try {
    const raw = await SecureStore.getItemAsync(KEY);
    const dato = raw ? (JSON.parse(raw) as StoredSession) : null;
    return dato?.refresh_token ? dato : null;
  } catch {
    return null;
  }
}

/**
 * Canjea el refresh guardado por una sesión nueva. Devuelve el access_token, o
 * null si no hay sesión recordada o el servidor la rechazó.
 *
 * Un fallo de red NO borra la sesión: el teléfono sin internet debe poder entrar
 * en cuanto la recupere, sin volver a escribir la contraseña.
 */
async function renew(): Promise<{ access_token: string; user: unknown } | null> {
  const guardada = await readSession();
  if (!guardada) return null;
  try {
    const nueva = await api.refresh(guardada.refresh_token);
    setToken(nueva.access_token);
    await saveSession(nueva);
    return { access_token: nueva.access_token, user: nueva.user };
  } catch (e) {
    if (e instanceof ApiError && e.status !== 0) await clearSession();
    return null;
  }
}

/**
 * Acceso para la revisión de avisos en segundo plano (notifications.ts).
 *
 * A diferencia de `renew`, NO guarda la sesión nueva: si la revisión periódica
 * renovara el refresh_token, la sesión no caducaría nunca aunque el paciente no
 * abra la app. Así, siete días sin abrirla siguen pidiendo la contraseña, y
 * desde ese momento dejan de llegar avisos (no hay sesión con qué pedirlos).
 */
export async function backgroundAccessToken(): Promise<string | null> {
  const guardada = await readSession();
  if (!guardada) return null;
  try {
    const nueva = await api.refresh(guardada.refresh_token);
    setToken(nueva.access_token);
    return nueva.access_token;
  } catch {
    return null;
  }
}

/** Al abrir la app: devuelve el usuario si la sesión sigue siendo válida. */
export async function restoreSession(): Promise<unknown | null> {
  const s = await renew();
  return s ? s.user : null;
}

// El cliente de API renueva solo cuando el access_token de 15 minutos caduca a
// media sesión, para que la app no expulse a nadie mientras la está usando.
setTokenRenewer(async () => (await renew())?.access_token ?? null);
