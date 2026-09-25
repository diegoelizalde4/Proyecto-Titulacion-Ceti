// Avisos en el teléfono del paciente.
//
// El servidor ya guarda una notificación por cada cosa que le importa al
// paciente (su ECG revisado, una receta firmada, una cita, un mensaje del
// médico, un cambio de médico, un anuncio). Este módulo las convierte en
// notificaciones del sistema:
//
//   · con la app abierta, se revisa cada minuto;
//   · con la app cerrada, Android ejecuta una tarea en segundo plano
//     (WorkManager, mínimo cada 15 min; el sistema decide el momento exacto).
//
// No usa push de un servidor (Firebase): no hace falta ninguna cuenta externa,
// a cambio de que un aviso con la app cerrada pueda tardar de 15 min a un par de
// horas si el teléfono ahorra batería. Ver docs/cambios/2026-09-18-avisos-y-anuncios.md.
//
// El texto de la notificación es el que manda el servidor, que a propósito no
// incluye diagnósticos: se ve en la pantalla bloqueada.
import * as SecureStore from "expo-secure-store";
import * as Notifications from "expo-notifications";
import * as TaskManager from "expo-task-manager";
import * as BackgroundTask from "expo-background-task";
import { Platform } from "react-native";
import { api } from "./api";
import { backgroundAccessToken } from "./session";

export const TASK = "cardiodetect-avisos";
const LAST_KEY = "cd_ultimo_aviso";
const CHANNEL = "avisos";
/**
 * Canal de los avisos de que un estudio podría ser grave («study_alert»):
 * importancia máxima (sale arriba aunque la app esté abierta), sonido,
 * vibración y visible en la pantalla bloqueada. El texto no trae el diagnóstico.
 */
const CANAL_URGENTE = "urgente";
export const TIPO_URGENTE = "study_alert";
/** Con más avisos nuevos que esto se muestra uno solo que los resume (los urgentes nunca se resumen). */
const MAX_INDIVIDUALES = 3;

/** Destino dentro de la app a partir del enlace del servidor («app:study:<id>»). */
export type Destino =
  | { screen: "studyDetail"; id: string }
  | { screen: "prescriptionDetail"; id: string }
  | { screen: "announcement"; id: string }
  | { screen: "appointments" | "messages" | "profile" | "notifications" };

export function destinoDe(link: string | null | undefined, type?: string): Destino {
  const [scheme, kind, id] = (link ?? "").split(":");
  if (scheme === "app") {
    if (kind === "study" && id) return { screen: "studyDetail", id };
    if (kind === "prescription" && id) return { screen: "prescriptionDetail", id };
    if (kind === "announcement" && id) return { screen: "announcement", id };
    if (kind === "appointments" || kind === "messages" || kind === "profile") return { screen: kind };
  }
  if (type === "message") return { screen: "messages" };
  return { screen: "notifications" };
}

// Con la app en primer plano también se muestra el aviso: arriba y sin sonido,
// salvo el urgente, que suena y va con prioridad máxima.
Notifications.setNotificationHandler({
  handleNotification: async (n) => {
    const urgente = (n?.request?.content?.data as any)?.type === TIPO_URGENTE;
    return {
      shouldShowBanner: true, shouldShowList: true, shouldPlaySound: urgente, shouldSetBadge: false,
      ...(urgente ? { priority: Notifications.AndroidNotificationPriority.MAX } : {}),
    };
  },
});

/** Pide el permiso (Android 13+ lo exige) y crea el canal. true si se puede avisar. */
export async function prepararAvisos(): Promise<boolean> {
  if (Platform.OS === "web") return false;
  try {
    if (Platform.OS === "android") {
      await Notifications.setNotificationChannelAsync(CHANNEL, {
        name: "Avisos de tu médico",
        description: "Resultados revisados, recetas, citas, mensajes y anuncios.",
        importance: Notifications.AndroidImportance.HIGH,
      });
      await Notifications.setNotificationChannelAsync(CANAL_URGENTE, {
        name: "Avisos urgentes de tu estudio",
        description: "Cuando tu electrocardiograma podría mostrar algo grave y qué precauciones tomar.",
        importance: Notifications.AndroidImportance.MAX,
        sound: "default",
        enableVibrate: true,
        vibrationPattern: [0, 400, 250, 400, 250, 400],
        lockscreenVisibility: Notifications.AndroidNotificationVisibility.PUBLIC,
      });
    }
    const actual = await Notifications.getPermissionsAsync();
    const ok = actual.granted || (await Notifications.requestPermissionsAsync()).granted;
    if (ok) await registrarTarea();
    return ok;
  } catch (e) {
    console.warn("[avisos] No se pudieron preparar:", e);
    return false;
  }
}

async function registrarTarea() {
  if (!(await TaskManager.isTaskRegisteredAsync(TASK)))
    await BackgroundTask.registerTaskAsync(TASK, { minimumInterval: 15 });
}

/** Al cerrar sesión: sin sesión no hay a quién avisar. */
export async function apagarAvisos(): Promise<void> {
  if (Platform.OS === "web") return;
  try {
    if (await TaskManager.isTaskRegisteredAsync(TASK)) await BackgroundTask.unregisterTaskAsync(TASK);
    await SecureStore.deleteItemAsync(LAST_KEY);
    await Notifications.dismissAllNotificationsAsync();
  } catch { /* nada que apagar */ }
}

/**
 * Muestra como notificación del sistema los avisos sin leer que aún no se
 * mostraron. Devuelve cuántos sin leer hay (para el contador de la campana).
 * La primera vez sólo marca el punto de partida: no revive avisos viejos.
 */
export async function revisarAvisos(): Promise<number> {
  const { unread, data } = await api.notifications();
  const ultimo = await SecureStore.getItemAsync(LAST_KEY).catch(() => null);
  const nuevos = data.filter((n: any) => !n.read_at && (!ultimo || n.created_at > ultimo))
    .sort((a: any, b: any) => a.created_at.localeCompare(b.created_at));
  const masReciente = data.reduce((m: string, n: any) => (n.created_at > m ? n.created_at : m), ultimo ?? "");
  if (masReciente) await SecureStore.setItemAsync(LAST_KEY, masReciente).catch(() => {});
  if (!ultimo || nuevos.length === 0) return unread;

  // Los urgentes salen siempre uno por uno, en su canal; los demás se resumen si son muchos.
  const urgentes = nuevos.filter((n: any) => n.type === TIPO_URGENTE);
  const normales = nuevos.filter((n: any) => n.type !== TIPO_URGENTE);
  for (const n of urgentes) {
    await Notifications.scheduleNotificationAsync({
      content: { title: n.title, body: n.body, data: { id: n.id, link: n.link, type: n.type },
        sound: "default", priority: Notifications.AndroidNotificationPriority.MAX },
      trigger: Platform.OS === "android" ? { channelId: CANAL_URGENTE } : null,
    });
  }
  const aMostrar = normales.length > MAX_INDIVIDUALES
    ? [{ id: "resumen", title: `Tienes ${normales.length} avisos nuevos`,
        body: normales.slice(-2).map((n: any) => n.title).join(" · "), link: "app:notifications", type: "" }]
    : normales;
  for (const n of aMostrar) {
    await Notifications.scheduleNotificationAsync({
      content: { title: n.title, body: n.body, data: { id: n.id, link: n.link, type: n.type } },
      trigger: Platform.OS === "android" ? { channelId: CHANNEL } : null,
    });
  }
  return unread;
}

// La tarea se define al cargar el módulo (también cuando Android despierta la
// app sin interfaz). Pide su propio acceso: la app puede llevar horas cerrada.
TaskManager.defineTask(TASK, async () => {
  try {
    if (!(await backgroundAccessToken())) return BackgroundTask.BackgroundTaskResult.Success;
    await revisarAvisos();
    return BackgroundTask.BackgroundTaskResult.Success;
  } catch {
    return BackgroundTask.BackgroundTaskResult.Failed;
  }
});

// Una misma respuesta no debe navegar dos veces (getLastNotificationResponseAsync
// la sigue devolviendo mientras la app no se cierre).
let ultimaAtendida: string | null = null;

/** Al tocar una notificación: a dónde ir y marcarla como leída. */
export function alTocarAviso(ir: (d: Destino) => void): () => void {
  const abrir = (r: Notifications.NotificationResponse | null) => {
    const data = r?.notification.request.content.data as any;
    if (!data || r!.notification.request.identifier === ultimaAtendida) return;
    ultimaAtendida = r!.notification.request.identifier;
    if (data.id && data.id !== "resumen") void api.readNotification(data.id).catch(() => {});
    ir(destinoDe(data.link, data.type));
  };
  // Si la app se abrió desde la notificación, la respuesta ya ocurrió.
  void Notifications.getLastNotificationResponseAsync().then(abrir).catch(() => {});
  const sub = Notifications.addNotificationResponseReceivedListener(abrir);
  return () => sub.remove();
}
