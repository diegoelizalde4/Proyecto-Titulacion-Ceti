import { describe, it, expect } from "vitest";
import request from "supertest";
import { app, login, authToken } from "./helpers.js";
import { config } from "../src/config.js";

describe("Autenticación (TDD)", () => {
  it("el usuario especial inicia sesión y recibe tokens + perfil", async () => {
    const res = await login();
    expect(res.status).toBe(200);
    expect(res.body.access_token).toBeTruthy();
    expect(res.body.refresh_token).toBeTruthy();
    expect(res.body.user.email).toBe(config.specialUser.email);
    expect(res.body.user.role).toBe("doctor");
  });

  it("rechaza credenciales incorrectas con 401", async () => {
    const res = await login(config.specialUser.email, "clave-mala");
    expect(res.status).toBe(401);
  });

  it("valida el formato del correo con 422", async () => {
    const res = await request(app).post("/api/auth/login").send({ email: "no-email", password: "x" });
    expect(res.status).toBe(422);
  });

  it("/me requiere token y devuelve el perfil", async () => {
    const sinToken = await request(app).get("/api/me");
    expect(sinToken.status).toBe(401);

    const token = await authToken();
    const res = await request(app).get("/api/me").set("Authorization", `Bearer ${token}`);
    expect(res.status).toBe(200);
    expect(res.body.role).toBe("doctor");
  });

  it("refresca el access token con el refresh token", async () => {
    const loginRes = await login();
    const res = await request(app).post("/api/auth/refresh")
      .send({ refresh_token: loginRes.body.refresh_token });
    expect(res.status).toBe(200);
    expect(res.body.access_token).toBeTruthy();
  });
});
