// Avisos en el teléfono. Lo que hay que garantizar: (1) la primera revisión no
// revive avisos viejos, (2) cada aviso nuevo sale una sola vez, (3) muchos a la
// vez se resumen en uno, (4) cada enlace del servidor lleva a su pantalla, y
// (5) la revisión en segundo plano no renueva la sesión guardada.
import * as SecureStore from "expo-secure-store";
import * as Notifications from "expo-notifications";
import { api } from "./api";
import { destinoDe, revisarAvisos } from "./notifications";
import { backgroundAccessToken } from "./session";

jest.mock("expo-secure-store", () => {
  const mem = new Map<string, string>();
  return {
    getItemAsync: jest.fn(async (k: string) => mem.get(k) ?? null),
    setItemAsync: jest.fn(async (k: string, v: string) => { mem.set(k, v); }),
    deleteItemAsync: jest.fn(async (k: string) => { mem.delete(k); }),
    __mem: mem,
  };
});
jest.mock("expo-notifications", () => ({
  setNotificationHandler: jest.fn(),
  scheduleNotificationAsync: jest.fn(async () => "id"),
  setNotificationChannelAsync: jest.fn(),
  getPermissionsAsync: jest.fn(async () => ({ granted: true })),
  requestPermissionsAsync: jest.fn(async () => ({ granted: true })),
  AndroidImportance: { HIGH: 4, MAX: 5 },
  AndroidNotificationPriority: { MAX: "max" },
  AndroidNotificationVisibility: { PUBLIC: 1 },
}));
jest.mock("expo-task-manager", () => ({ defineTask: jest.fn(), isTaskRegisteredAsync: jest.fn(async () => false) }));
jest.mock("expo-background-task", () => ({
  registerTaskAsync: jest.fn(), unregisterTaskAsync: jest.fn(), BackgroundTaskResult: { Success: 1, Failed: 2 },
}));
jest.mock("./api", () => {
  const real = jest.requireActual("./api");
  return { ...real, api: { ...real.api, notifications: jest.fn(), refresh: jest.fn() } };
});

const avisos = api.notifications as jest.Mock;
const programar = Notifications.scheduleNotificationAsync as jest.Mock;
const n = (id: string, created_at: string, extra: object = {}) =>
  ({ id, type: "study_validated", title: `Aviso ${id}`, body: "…", link: `app:study:${id}`, created_at, read_at: null, ...extra });

describe("Revisión de avisos", () => {
  beforeEach(() => {
    programar.mockClear();
    (SecureStore as any).__mem.clear();
  });

  it("la primera vez sólo marca el punto de partida: no revive avisos viejos", async () => {
    avisos.mockResolvedValue({ unread: 2, data: [n("a", "2026-09-18T10:00:00Z"), n("b", "2026-09-18T09:00:00Z")] });
    expect(await revisarAvisos()).toBe(2);
    expect(programar).not.toHaveBeenCalled();
  });

  it("después, cada aviso nuevo sale una sola vez y con su destino", async () => {
    avisos.mockResolvedValue({ unread: 1, data: [n("a", "2026-09-18T10:00:00Z")] });
    await revisarAvisos();
    avisos.mockResolvedValue({ unread: 2, data: [n("c", "2026-09-18T11:00:00Z"), n("a", "2026-09-18T10:00:00Z")] });
    await revisarAvisos();
    await revisarAvisos();
    expect(programar).toHaveBeenCalledTimes(1);
    expect(programar.mock.calls[0][0].content).toMatchObject({ title: "Aviso c", data: { id: "c", link: "app:study:c" } });
  });

  it("uno ya leído en otro lado (la web, la lista) no se muestra", async () => {
    avisos.mockResolvedValue({ unread: 0, data: [n("a", "2026-09-18T10:00:00Z")] });
    await revisarAvisos();
    avisos.mockResolvedValue({ unread: 0, data: [n("d", "2026-09-18T12:00:00Z", { read_at: "2026-09-18T12:01:00Z" })] });
    await revisarAvisos();
    expect(programar).not.toHaveBeenCalled();
  });

  it("con muchos a la vez manda uno solo que los resume", async () => {
    avisos.mockResolvedValue({ unread: 0, data: [n("a", "2026-09-18T10:00:00Z")] });
    await revisarAvisos();
    avisos.mockResolvedValue({ unread: 5, data: ["1", "2", "3", "4", "5"].map((i) => n(i, `2026-09-18T11:0${i}:00Z`)) });
    await revisarAvisos();
    expect(programar).toHaveBeenCalledTimes(1);
    expect(programar.mock.calls[0][0].content.title).toBe("Tienes 5 avisos nuevos");
  });

  it("el aviso de que el estudio podría ser grave sale solo, con sonido y prioridad máxima", async () => {
    avisos.mockResolvedValue({ unread: 0, data: [n("a", "2026-09-18T10:00:00Z")] });
    await revisarAvisos();
    const normales = ["1", "2", "3", "4"].map((i) => n(i, `2026-09-18T11:0${i}:00Z`));
    const grave = n("g", "2026-09-18T11:09:00Z", { type: "study_alert", title: "Aviso importante sobre tu electrocardiograma" });
    avisos.mockResolvedValue({ unread: 5, data: [grave, ...normales] });
    await revisarAvisos();
    expect(programar).toHaveBeenCalledTimes(2);
    const urgente = programar.mock.calls[0][0].content;
    expect(urgente).toMatchObject({ title: "Aviso importante sobre tu electrocardiograma", sound: "default",
      priority: "max", data: { type: "study_alert", link: "app:study:g" } });
    expect(programar.mock.calls[1][0].content.title).toBe("Tienes 4 avisos nuevos");
  });
});

describe("Destino de cada aviso", () => {
  it.each([
    ["app:study:s1", undefined, { screen: "studyDetail", id: "s1" }],
    ["app:prescription:r1", undefined, { screen: "prescriptionDetail", id: "r1" }],
    ["app:announcement:x", undefined, { screen: "announcement", id: "x" }],
    ["app:appointments", undefined, { screen: "appointments" }],
    ["app:profile", undefined, { screen: "profile" }],
    ["/pacientes/p1", "message", { screen: "messages" }],
    [null, "otro", { screen: "notifications" }],
  ])("%s → %o", (link, type, esperado) => {
    expect(destinoDe(link as any, type)).toEqual(esperado);
  });
});

describe("Acceso en segundo plano", () => {
  it("pide un acceso nuevo pero NO guarda la sesión renovada", async () => {
    (SecureStore as any).__mem.set("cd_sesion", JSON.stringify({ refresh_token: "r-viejo", user: {} }));
    (api.refresh as jest.Mock).mockResolvedValue({ access_token: "a1", refresh_token: "r-nuevo", user: {} });
    (SecureStore.setItemAsync as jest.Mock).mockClear();
    expect(await backgroundAccessToken()).toBe("a1");
    expect(SecureStore.setItemAsync).not.toHaveBeenCalled();
    expect(JSON.parse((SecureStore as any).__mem.get("cd_sesion")).refresh_token).toBe("r-viejo");
  });
});
