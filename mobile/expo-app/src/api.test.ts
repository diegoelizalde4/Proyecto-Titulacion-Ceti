import { api, setToken, setTokenRenewer, ApiError, API_BASE, postForm } from "./api";

/** XMLHttpRequest falso: guarda lo enviado y responde con `reply`. */
function fakeXhr(reply: { status: number; body?: unknown; fail?: boolean }) {
  const sent: { method?: string; url?: string; headers: Record<string, string>; body?: unknown } = { headers: {} };
  class FakeXhr {
    status = 0; responseText = ""; timeout = 0;
    onload?: () => void; onerror?: () => void; ontimeout?: () => void;
    open(method: string, url: string) { sent.method = method; sent.url = url; }
    setRequestHeader(k: string, v: string) { sent.headers[k] = v; }
    send(body: unknown) {
      sent.body = body;
      if (reply.fail) { this.onerror?.(); return; }
      this.status = reply.status;
      this.responseText = reply.body === undefined ? "" : JSON.stringify(reply.body);
      this.onload?.();
    }
  }
  (global as any).XMLHttpRequest = FakeXhr;
  return sent;
}

describe("Cliente de API (TDD)", () => {
  const realXhr = (global as any).XMLHttpRequest;
  afterEach(() => {
    (global as any).fetch = undefined;
    (global as any).XMLHttpRequest = realXhr;
    setToken(null);
  });

  it("sube la foto del ECG con XMLHttpRequest, no con el fetch de Expo", async () => {
    // El fetch de Expo lanza "Unsupported FormDataPart implementation" con {uri,name,type}.
    (global as any).fetch = jest.fn().mockRejectedValue(new Error("Unsupported FormDataPart implementation"));
    const sent = fakeXhr({ status: 201, body: { id: "s1", status: "prediagnosticado" } });
    setToken("tok");

    const study = await api.uploadStudy({ uri: "file:///ecg.jpg", name: "ecg-escaneado.jpg", type: "image/jpeg" });

    expect(study.id).toBe("s1");
    expect((global as any).fetch).not.toHaveBeenCalled();
    expect(sent.method).toBe("POST");
    expect(sent.url).toBe(`${API_BASE}/studies`);
    expect(sent.headers.Authorization).toBe("Bearer tok");
    expect(sent.headers["Content-Type"]).toBeUndefined(); // lo pone RN con el boundary
    expect(sent.body).toBeInstanceOf(FormData);
  });

  it("la subida devuelve el mensaje del servidor o avisa si no hay conexión", async () => {
    fakeXhr({ status: 415, body: { message: "Formato de imagen no soportado." } });
    await expect(postForm("/studies", new FormData())).rejects.toMatchObject({
      status: 415, message: "Formato de imagen no soportado.",
    });

    fakeXhr({ status: 0, fail: true });
    await expect(postForm("/studies", new FormData())).rejects.toMatchObject({ status: 0, message: expect.stringMatching(/conexión/) });
  });

  it("envía el token del teléfono al iniciar sesión y el nombre del teléfono al verificar", async () => {
    const fetchMock = jest.fn().mockResolvedValue({ ok: true, status: 200, json: async () => ({ mfa_required: true }) });
    (global as any).fetch = fetchMock;

    await api.login("p@x.mx", "Clave2026", "dev-tok");
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({ email: "p@x.mx", password: "Clave2026", device_token: "dev-tok" });

    await api.verifyMfa("mfa-tok", "123456", "samsung SM-M356B");
    expect(fetchMock.mock.calls[1][0]).toBe(`${API_BASE}/auth/mfa/verify`);
    expect(JSON.parse(fetchMock.mock.calls[1][1].body)).toEqual({ mfa_token: "mfa-tok", code: "123456", device_name: "samsung SM-M356B" });
  });

  it("conserva los errores por campo (p. ej. contraseña débil en la activación)", async () => {
    (global as any).fetch = jest.fn().mockResolvedValue({
      ok: false, status: 422,
      json: async () => ({ message: "Datos inválidos.", errors: { password: ["Incluye al menos un número."] } }),
    });
    await expect(api.activationComplete({ activation_token: "t", password: "abcdefgh", code: "123456" }))
      .rejects.toMatchObject({ status: 422, errors: { password: ["Incluye al menos un número."] } });
  });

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

// El access_token dura 15 minutos. Sin renovación, una app abierta más tiempo
// empieza a responder 401 y parece rota; con ella, el paciente no se entera.
describe("Renovación del token caducado", () => {
  afterEach(() => { (global as any).fetch = undefined; setToken(null); setTokenRenewer(null); });

  /** fetch que responde 401 la primera vez y 200 después. */
  function fetchQueCaduca(ok: unknown) {
    let primera = true;
    return jest.fn().mockImplementation(async () => {
      if (primera) { primera = false; return { ok: false, status: 401, json: async () => ({ message: "Token inválido." }) }; }
      return { ok: true, status: 200, json: async () => ok };
    });
  }

  it("renueva y repite la llamada, con el token nuevo", async () => {
    const fetchMock = fetchQueCaduca([{ id: "s1" }]);
    (global as any).fetch = fetchMock;
    setToken("viejo");
    setTokenRenewer(async () => { setToken("nuevo"); return "nuevo"; });

    await expect(api.studies()).resolves.toEqual([{ id: "s1" }]);
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(fetchMock.mock.calls[0][1].headers.Authorization).toBe("Bearer viejo");
    expect(fetchMock.mock.calls[1][1].headers.Authorization).toBe("Bearer nuevo");
  });

  it("si la renovación falla, el 401 llega a la app y se pedirá la contraseña", async () => {
    const fetchMock = fetchQueCaduca([]);
    (global as any).fetch = fetchMock;
    setTokenRenewer(async () => null);

    await expect(api.studies()).rejects.toMatchObject({ status: 401 });
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it("no renueva en /auth: ahí un 401 es una credencial incorrecta", async () => {
    const fetchMock = fetchQueCaduca({});
    (global as any).fetch = fetchMock;
    const renovar = jest.fn(async () => "nuevo");
    setTokenRenewer(renovar);

    await expect(api.login("x@y.z", "mala")).rejects.toMatchObject({ status: 401 });
    expect(renovar).not.toHaveBeenCalled();
  });

  it("no entra en bucle: renueva una sola vez por llamada", async () => {
    const fetchMock = jest.fn().mockResolvedValue({ ok: false, status: 401, json: async () => ({}) });
    (global as any).fetch = fetchMock;
    setTokenRenewer(async () => "nuevo");

    await expect(api.studies()).rejects.toMatchObject({ status: 401 });
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });
});
