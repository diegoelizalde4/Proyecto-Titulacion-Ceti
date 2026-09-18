import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";

// P0-5: antes se podía desplegar con el JWT_SECRET de desarrollo, CORS abierto
// y sin clave para la IA, sin que nada avisara. En producción eso debe impedir
// el arranque.
async function loadCheck(env: Record<string, string | undefined>) {
  vi.resetModules();
  for (const [k, v] of Object.entries(env)) {
    if (v === undefined) delete process.env[k];
    else process.env[k] = v;
  }
  return import("../src/configCheck.js");
}

const SEGURO = {
  JWT_SECRET: "u".repeat(48),
  CORS_ORIGINS: "https://cardiodetect.example",
  IA_SERVICE_KEY: "clave-de-servicio",
  DATABASE_URL: "postgres://u:p@db:5432/cardiodetect",
  SPECIAL_USER_PASSWORD: "otra-contrasena-larga",
  SPECIAL_USER_SIGNATURE: "otra-firma-larga",
  PATIENT_USER_PASSWORD: "otra-de-paciente",
  ADMIN_PASSWORD: "otra-de-administracion",
};

const ORIGINAL = { ...process.env };
beforeEach(() => { vi.resetModules(); });
afterEach(() => { process.env = { ...ORIGINAL }; });

describe("Comprobación de configuración (P0-5)", () => {
  it("no reporta problemas con una configuración completa y segura", async () => {
    const { findConfigIssues } = await loadCheck(SEGURO);
    expect(findConfigIssues()).toEqual([]);
  });

  it("detecta el JWT_SECRET de desarrollo", async () => {
    const { findConfigIssues } = await loadCheck({ ...SEGURO, JWT_SECRET: undefined });
    const vars = findConfigIssues().map((i) => i.variable);
    expect(vars).toContain("JWT_SECRET");
  });

  it("detecta un JWT_SECRET demasiado corto", async () => {
    const { findConfigIssues } = await loadCheck({ ...SEGURO, JWT_SECRET: "corto" });
    expect(findConfigIssues().map((i) => i.variable)).toContain("JWT_SECRET");
  });

  it("detecta CORS abierto, IA sin clave y ausencia de base de datos", async () => {
    const { findConfigIssues } = await loadCheck({
      ...SEGURO, CORS_ORIGINS: undefined, IA_SERVICE_KEY: undefined, DATABASE_URL: undefined,
    });
    const vars = findConfigIssues().map((i) => i.variable);
    expect(vars).toEqual(expect.arrayContaining(["CORS_ORIGINS", "IA_SERVICE_KEY", "DATABASE_URL"]));
  });

  it("detecta las credenciales de demostración", async () => {
    const { findConfigIssues } = await loadCheck({
      ...SEGURO,
      SPECIAL_USER_PASSWORD: "CardioDetect2026!",
      SPECIAL_USER_SIGNATURE: "Firma2026!",
      PATIENT_USER_PASSWORD: "Paciente2026!",
      ADMIN_PASSWORD: "Admin2026!",
    });
    const vars = findConfigIssues().map((i) => i.variable);
    expect(vars).toEqual(expect.arrayContaining([
      "SPECIAL_USER_PASSWORD", "SPECIAL_USER_SIGNATURE", "PATIENT_USER_PASSWORD", "ADMIN_PASSWORD",
    ]));
  });

  it("en producción impide el arranque", async () => {
    const { assertSafeConfig } = await loadCheck({ ...SEGURO, JWT_SECRET: undefined });
    expect(() => assertSafeConfig("production")).toThrowError(/Configuración insegura/);
  });

  it("fuera de producción sólo avisa", async () => {
    const { assertSafeConfig } = await loadCheck({ ...SEGURO, JWT_SECRET: undefined });
    const warn = vi.spyOn(console, "warn").mockImplementation(() => {});
    expect(() => assertSafeConfig("development")).not.toThrow();
    expect(warn).toHaveBeenCalled();
    warn.mockRestore();
  });

  it("con configuración segura arranca en producción", async () => {
    const { assertSafeConfig } = await loadCheck(SEGURO);
    expect(() => assertSafeConfig("production")).not.toThrow();
  });
});
