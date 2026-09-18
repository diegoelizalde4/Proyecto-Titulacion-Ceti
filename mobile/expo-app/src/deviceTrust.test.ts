import * as SecureStore from "expo-secure-store";
import { Platform } from "react-native";
import { getDeviceToken, saveDeviceToken } from "./deviceTrust";

jest.mock("expo-secure-store", () => ({
  getItemAsync: jest.fn(),
  setItemAsync: jest.fn(),
}));

const store = SecureStore as jest.Mocked<typeof SecureStore>;

describe("Token del teléfono de confianza (TDD)", () => {
  const realOS = Platform.OS;
  beforeEach(() => {
    jest.resetAllMocks();
    Object.defineProperty(Platform, "OS", { value: "android", configurable: true });
  });
  afterAll(() => Object.defineProperty(Platform, "OS", { value: realOS, configurable: true }));

  it("guarda y lee el token con una clave válida para SecureStore, por correo", async () => {
    store.getItemAsync.mockResolvedValue("tok-123");
    await saveDeviceToken("  Paciente+Uno@CardioDetect.local ", "tok-123");
    const leido = await getDeviceToken("paciente+uno@cardiodetect.local");

    const clave = store.setItemAsync.mock.calls[0][0];
    expect(clave).toMatch(/^[A-Za-z0-9._-]+$/);
    expect(store.setItemAsync).toHaveBeenCalledWith(clave, "tok-123");
    // Mayúsculas y espacios no cambian la clave.
    expect(store.getItemAsync).toHaveBeenCalledWith(clave);
    expect(leido).toBe("tok-123");
  });

  it("cada correo tiene su propia clave", async () => {
    await saveDeviceToken("a@x.mx", "1");
    await saveDeviceToken("b@x.mx", "2");
    expect(store.setItemAsync.mock.calls[0][0]).not.toBe(store.setItemAsync.mock.calls[1][0]);
  });

  it("sin correo no consulta el almacén", async () => {
    expect(await getDeviceToken("   ")).toBeNull();
    expect(store.getItemAsync).not.toHaveBeenCalled();
  });

  it("si SecureStore falla, el acceso sigue: lectura nula y guardado silencioso", async () => {
    const warn = jest.spyOn(console, "warn").mockImplementation(() => {});
    store.getItemAsync.mockRejectedValue(new Error("keystore"));
    store.setItemAsync.mockRejectedValue(new Error("keystore"));
    expect(await getDeviceToken("a@x.mx")).toBeNull();
    await expect(saveDeviceToken("a@x.mx", "1")).resolves.toBeUndefined();
    expect(warn).toHaveBeenCalled();
    warn.mockRestore();
  });

  it("en web no usa SecureStore", async () => {
    Object.defineProperty(Platform, "OS", { value: "web", configurable: true });
    expect(await getDeviceToken("a@x.mx")).toBeNull();
    await saveDeviceToken("a@x.mx", "1");
    expect(store.getItemAsync).not.toHaveBeenCalled();
    expect(store.setItemAsync).not.toHaveBeenCalled();
  });
});
