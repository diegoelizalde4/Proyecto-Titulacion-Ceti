// La sesión recordada existe para que el paciente no escriba la contraseña cada
// vez que abre la app o se le instala una versión nueva. Lo que hay que
// garantizar: (1) nunca se guarda el access_token, (2) un servidor que rechaza
// la sesión la borra, (3) una caída de red NO la borra.
import * as SecureStore from "expo-secure-store";
import { Platform } from "react-native";
import { ApiError, api, getToken, setToken } from "./api";
import { clearSession, restoreSession, saveSession } from "./session";

jest.mock("expo-secure-store", () => ({
  getItemAsync: jest.fn(),
  setItemAsync: jest.fn(),
  deleteItemAsync: jest.fn(),
}));

jest.mock("./api", () => {
  const real = jest.requireActual("./api");
  return { ...real, api: { ...real.api, refresh: jest.fn() } };
});

const almacen = SecureStore as jest.Mocked<typeof SecureStore>;
const refresh = api.refresh as jest.Mock;

const SESION = {
  access_token: "acceso-1", refresh_token: "renov-1", user: { id: "u1", full_name: "María" },
};

/** Lo último que se escribió en SecureStore, ya como objeto. */
const guardado = () => JSON.parse(almacen.setItemAsync.mock.calls.at(-1)![1] as string);

describe("Sesión recordada", () => {
  const realOS = Platform.OS;
  beforeEach(() => {
    jest.resetAllMocks();
    setToken(null);
    Object.defineProperty(Platform, "OS", { value: "android", configurable: true });
  });
  afterAll(() => Object.defineProperty(Platform, "OS", { value: realOS, configurable: true }));

  it("guarda el refresh_token y el usuario, nunca el access_token", async () => {
    await saveSession(SESION);
    expect(almacen.setItemAsync).toHaveBeenCalledTimes(1);
    expect(guardado()).toEqual({ refresh_token: "renov-1", user: SESION.user });
    expect(almacen.setItemAsync.mock.calls[0][1]).not.toContain("acceso-1");
  });

  it("sin refresh_token no guarda nada", async () => {
    await saveSession({ user: SESION.user });
    expect(almacen.setItemAsync).not.toHaveBeenCalled();
  });

  it("al abrir la app canjea el refresh guardado y deja lista la sesión", async () => {
    almacen.getItemAsync.mockResolvedValue(JSON.stringify({ refresh_token: "renov-1", user: SESION.user }));
    refresh.mockResolvedValue({ access_token: "acceso-2", refresh_token: "renov-2", user: SESION.user });

    const user = await restoreSession();

    expect(refresh).toHaveBeenCalledWith("renov-1");
    expect(user).toEqual(SESION.user);
    expect(getToken()).toBe("acceso-2");
    // El refresh nuevo sustituye al usado: así una app abierta a diario no caduca.
    expect(guardado().refresh_token).toBe("renov-2");
  });

  it("sin sesión guardada devuelve null y no llama al servidor", async () => {
    almacen.getItemAsync.mockResolvedValue(null);
    expect(await restoreSession()).toBeNull();
    expect(refresh).not.toHaveBeenCalled();
  });

  it("si el servidor rechaza la sesión, la borra y pide contraseña", async () => {
    almacen.getItemAsync.mockResolvedValue(JSON.stringify({ refresh_token: "vencido" }));
    refresh.mockRejectedValue(new ApiError(401, "Refresh token inválido."));

    expect(await restoreSession()).toBeNull();
    expect(almacen.deleteItemAsync).toHaveBeenCalled();
  });

  it("sin internet NO borra la sesión: al recuperar la red se entra sin contraseña", async () => {
    almacen.getItemAsync.mockResolvedValue(JSON.stringify({ refresh_token: "renov-1" }));
    refresh.mockRejectedValue(new ApiError(0, "Sin conexión"));

    expect(await restoreSession()).toBeNull();
    expect(almacen.deleteItemAsync).not.toHaveBeenCalled();
  });

  it("un dato corrupto en el almacén no rompe el arranque", async () => {
    almacen.getItemAsync.mockResolvedValue("{no es json");
    expect(await restoreSession()).toBeNull();
  });

  it("cerrar sesión borra lo guardado", async () => {
    await clearSession();
    expect(almacen.deleteItemAsync).toHaveBeenCalled();
  });

  it("en web no toca el almacén seguro", async () => {
    Object.defineProperty(Platform, "OS", { value: "web", configurable: true });
    await saveSession(SESION);
    expect(await restoreSession()).toBeNull();
    expect(almacen.setItemAsync).not.toHaveBeenCalled();
    expect(almacen.getItemAsync).not.toHaveBeenCalled();
  });
});
