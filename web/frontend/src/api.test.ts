// La sesión de la web: el access_token vence a los 15 minutos. Antes la página
// se quedaba en blanco; ahora se renueva sola y, si ya no se puede, avisa.
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { SESSION_EXPIRED_EVENT, api, getToken, setRefreshToken, setToken } from "./api";

const json = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

describe("Renovación de la sesión", () => {
  let fetchMock: ReturnType<typeof vi.fn>;
  beforeEach(() => {
    fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    setToken("vencido"); setRefreshToken("renov-1");
  });
  afterEach(() => { vi.unstubAllGlobals(); setToken(null); setRefreshToken(null); });

  it("ante un 401 renueva y repite la petición con el token nuevo", async () => {
    fetchMock
      .mockResolvedValueOnce(json(401, { message: "Token inválido o expirado." }))
      .mockResolvedValueOnce(json(200, { access_token: "nuevo", refresh_token: "renov-2", user: {} }))
      .mockResolvedValueOnce(json(200, { id: "p1" }));
    expect(await api.patient("p1")).toEqual({ id: "p1" });
    expect(fetchMock.mock.calls[1][0]).toBe("/api/auth/refresh");
    expect(JSON.parse(fetchMock.mock.calls[1][1].body)).toEqual({ refresh_token: "renov-1" });
    expect(fetchMock.mock.calls[2][1].headers.Authorization).toBe("Bearer nuevo");
    expect(getToken()).toBe("nuevo");
    expect(sessionStorage.getItem("cd_refresh")).toBe("renov-2");
  });

  it("varias peticiones vencidas a la vez comparten una sola renovación", async () => {
    fetchMock.mockImplementation(async (url: string, init: any) => {
      if (url === "/api/auth/refresh") return json(200, { access_token: "nuevo", refresh_token: "r2", user: {} });
      return init.headers.Authorization === "Bearer nuevo" ? json(200, { ok: true }) : json(401, {});
    });
    await Promise.all([api.patient("a"), api.notifications(), api.study("s")]);
    expect(fetchMock.mock.calls.filter(([u]) => u === "/api/auth/refresh")).toHaveLength(1);
  });

  it("si la renovación falla, borra la sesión y avisa para volver al inicio de sesión", async () => {
    const avisado = vi.fn();
    window.addEventListener(SESSION_EXPIRED_EVENT, avisado);
    fetchMock
      .mockResolvedValueOnce(json(401, {}))
      .mockResolvedValueOnce(json(401, { message: "Refresh token inválido." }));
    await expect(api.patient("p1")).rejects.toMatchObject({ status: 401 });
    expect(avisado).toHaveBeenCalledTimes(1);
    expect(getToken()).toBeNull();
    window.removeEventListener(SESSION_EXPIRED_EVENT, avisado);
  });

  it("un 401 del inicio de sesión no intenta renovar (es contraseña o código incorrecto)", async () => {
    fetchMock.mockResolvedValueOnce(json(401, { message: "Credenciales inválidas." }));
    await expect(api.login("a@b.mx", "mala")).rejects.toMatchObject({ status: 401 });
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });
});
