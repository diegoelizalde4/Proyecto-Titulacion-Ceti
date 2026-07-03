import { api, setToken, ApiError, API_BASE } from "./api";

describe("Cliente de API (TDD)", () => {
  afterEach(() => { (global as any).fetch = undefined; setToken(null); });

  it("apunta al backend en /api", () => {
    expect(API_BASE).toContain("/api");
  });

  it("login exitoso devuelve los datos del backend", async () => {
    (global as any).fetch = jest.fn().mockResolvedValue({
      ok: true, status: 200,
      json: async () => ({ access_token: "tok", user: { role: "patient" } }),
    });
    const res = await api.login("paciente@cardiodetect.local", "Paciente2026!");
    expect(res.access_token).toBe("tok");
    expect(res.user.role).toBe("patient");
  });

  it("lanza ApiError con el status en respuestas no OK", async () => {
    (global as any).fetch = jest.fn().mockResolvedValue({
      ok: false, status: 401, json: async () => ({ message: "Credenciales inválidas" }),
    });
    await expect(api.login("x@y.z", "mala")).rejects.toBeInstanceOf(ApiError);
    await expect(api.login("x@y.z", "mala")).rejects.toMatchObject({ status: 401 });
  });

  it("adjunta el token Bearer cuando está definido", async () => {
    setToken("mi-token");
    const fetchMock = jest.fn().mockResolvedValue({ ok: true, status: 200, json: async () => [] });
    (global as any).fetch = fetchMock;
    await api.studies();
    const headers = fetchMock.mock.calls[0][1].headers;
    expect(headers.Authorization).toBe("Bearer mi-token");
  });
});
