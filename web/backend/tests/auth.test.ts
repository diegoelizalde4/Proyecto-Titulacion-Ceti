import { describe, it, expect, afterEach, beforeEach, vi } from "vitest";
import request from "supertest";
import { app, login, authToken } from "./helpers.js";
import { config } from "../src/config.js";
import { base32Encode, currentStep, hotp, matchTotp, totpCode } from "../src/auth/totp.js";

const verifyCode = (mfa_token: string, code: string, device_name?: string) =>
  request(app).post("/api/auth/mfa/verify").send({ mfa_token, code, device_name });

/** Código de otro momento: nunca cae en la tolerancia de ±1 paso. */
const wrongCode = (secret: string) => hotp(secret, currentStep() + 5);

// El tiempo se fija para que ningún paso de 30 s cambie a mitad de una prueba.
const T0 = new Date("2026-09-14T15:00:05Z");
beforeEach(() => { vi.useFakeTimers({ now: T0, toFake: ["Date"] }); });
afterEach(() => { vi.useRealTimers(); });

describe("TOTP (RFC 6238)", () => {
  const secret = base32Encode(Buffer.from("12345678901234567890"));

  it("coincide con los vectores de prueba del RFC (SHA-1, 6 dígitos)", () => {
    expect(totpCode(secret, 59_000)).toBe("287082");
    expect(totpCode(secret, 1111111109_000)).toBe("081804");
    expect(totpCode(secret, 1234567890_000)).toBe("005924");
  });

  it("tolera un paso de desfase del reloj y nada más", () => {
    const now = Date.now();
    const step = currentStep(now);
    expect(matchTotp(secret, hotp(secret, step - 1), now)).toBe(step - 1);
    expect(matchTotp(secret, hotp(secret, step + 1), now)).toBe(step + 1);
    expect(matchTotp(secret, hotp(secret, step + 2), now)).toBeNull();
    expect(matchTotp(secret, "12a456", now)).toBeNull();
  });
});

describe("Acceso del médico con autenticador", () => {
  it("rechaza credenciales incorrectas con 401", async () => {
    const res = await login(config.specialUser.email, "clave-mala");
    expect(res.status).toBe(401);
  });

  it("valida el formato del correo con 422", async () => {
    const res = await request(app).post("/api/auth/login").send({ email: "no-email", password: "x" });
    expect(res.status).toBe(422);
  });

  it("la contraseña sola no da sesión: primero configura el autenticador, luego pide el código", async () => {
    const first = await login();
    expect(first.status).toBe(200);
    expect(first.body.access_token).toBeUndefined();
    expect(first.body.mfa_setup_required).toBe(true);
    expect(first.body.otpauth_url).toMatch(/^otpauth:\/\/totp\/CardioDetect:/);
    expect(first.body.qr_data_url).toMatch(/^data:image\/png;base64,/);
    const secret: string = first.body.secret;

    expect((await verifyCode(first.body.mfa_token, wrongCode(secret))).status).toBe(401);

    const enrolled = await verifyCode(first.body.mfa_token, totpCode(secret));
    expect(enrolled.status).toBe(200);
    expect(enrolled.body.access_token).toBeTruthy();
    expect(enrolled.body.user.role).toBe("doctor");
    // El médico no recibe dispositivo de confianza: siempre se le pide el código.
    expect(enrolled.body.device_token).toBeUndefined();

    // Siguiente acceso: ya no se ofrece configurar; sólo se pide el código.
    const second = await login();
    expect(second.body.mfa_required).toBe(true);
    expect(second.body.secret).toBeUndefined();

    // El mismo código no sirve dos veces.
    expect((await verifyCode(second.body.mfa_token, totpCode(secret))).status).toBe(401);

    vi.setSystemTime(T0.getTime() + 30_000);
    const ok = await verifyCode(second.body.mfa_token, totpCode(secret));
    expect(ok.status).toBe(200);

    const refreshed = await request(app).post("/api/auth/refresh").send({ refresh_token: ok.body.refresh_token });
    expect(refreshed.status).toBe(200);
    expect(refreshed.body.access_token).toBeTruthy();

    // Un token del paso intermedio no sirve como sesión.
    const asSession = await request(app).get("/api/me").set("Authorization", `Bearer ${second.body.mfa_token}`);
    expect(asSession.status).toBe(401);
  });

  it("/me requiere token y devuelve el perfil", async () => {
    const sinToken = await request(app).get("/api/me");
    expect(sinToken.status).toBe(401);

    const token = await authToken();
    const res = await request(app).get("/api/me").set("Authorization", `Bearer ${token}`);
    expect(res.status).toBe(200);
    expect(res.body.role).toBe("doctor");
  });
});

describe("App móvil: segundo factor sólo en un teléfono nuevo", () => {
  const patientLogin = (device_token?: string) => request(app).post("/api/auth/login")
    .send({ email: config.patientUser.email, password: config.patientUser.password, device_token });

  it("tras verificar, el mismo teléfono entra directo y otro teléfono vuelve a pedir el código", async () => {
    const first = await patientLogin();
    expect(first.body.mfa_setup_required).toBe(true);

    const verified = await verifyCode(first.body.mfa_token, totpCode(first.body.secret), "Galaxy M35");
    expect(verified.status).toBe(200);
    expect(verified.body.user.role).toBe("patient");
    const deviceToken: string = verified.body.device_token;
    expect(deviceToken).toBeTruthy();

    const sameDevice = await patientLogin(deviceToken);
    expect(sameDevice.status).toBe(200);
    expect(sameDevice.body.access_token).toBeTruthy();

    const otherDevice = await patientLogin("token-de-otro-telefono");
    expect(otherDevice.body.access_token).toBeUndefined();
    expect(otherDevice.body.mfa_required).toBe(true);

    // El token del teléfono no sustituye a la contraseña.
    const wrongPassword = await request(app).post("/api/auth/login")
      .send({ email: config.patientUser.email, password: "otra", device_token: deviceToken });
    expect(wrongPassword.status).toBe(401);
  });

  it("bloquea el segundo factor tras 5 códigos incorrectos", async () => {
    const res = await patientLogin();
    const token = res.body.mfa_token;
    const secret = "JBSWY3DPEHPK3PXP"; // cualquier secreto: sólo produce códigos erróneos
    for (let i = 0; i < 5; i++) {
      expect((await verifyCode(token, hotp(secret, currentStep() + 7 + i))).status).toBe(401);
    }
    const locked = await verifyCode(token, "123456");
    expect(locked.status).toBe(429);
  });
});
