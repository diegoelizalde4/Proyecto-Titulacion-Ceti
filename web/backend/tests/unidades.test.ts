import { describe, it, expect } from "vitest";
import { seal, unseal } from "../src/auth/secretBox.js";
import { clearFailures, isLocked, registerFailure } from "../src/services/attempts.js";
import { ageFrom } from "../src/services/patients.js";

describe("Cifrado del secreto del autenticador (AES-256-GCM)", () => {
  const secreto = "JBSWY3DPEHPK3PXP";

  it("recupera el secreto original y no lo deja en claro", () => {
    const sellado = seal(secreto);
    expect(sellado.startsWith("v1.")).toBe(true);
    expect(sellado).not.toContain(secreto);
    expect(unseal(sellado)).toBe(secreto);
  });

  it("dos cifrados del mismo secreto son distintos (IV aleatorio)", () => {
    expect(seal(secreto)).not.toBe(seal(secreto));
  });

  it("rechaza un texto cifrado alterado", () => {
    const [v, iv, tag, data] = seal(secreto).split(".");
    const bytes = Buffer.from(data, "base64url");
    bytes[0] ^= 0x01;
    expect(() => unseal([v, iv, tag, bytes.toString("base64url")].join("."))).toThrow();
  });

  it("rechaza un formato desconocido", () => {
    expect(() => unseal("v2.a.b.c")).toThrow(/formato desconocido/);
    expect(() => unseal("basura")).toThrow();
  });
});

describe("Bloqueo por intentos fallidos", () => {
  const MIN = 60 * 1000;

  it("cuatro fallos no bloquean; el quinto sí", () => {
    const key = "prueba:cuatro-" + Math.random();
    const t0 = 1_000_000;
    for (let i = 0; i < 4; i++) registerFailure(key, t0);
    expect(isLocked(key, t0)).toBe(false);
    registerFailure(key, t0);
    expect(isLocked(key, t0)).toBe(true);
  });

  it("el bloqueo dura 15 minutos", () => {
    const key = "prueba:ventana-" + Math.random();
    const t0 = 2_000_000;
    for (let i = 0; i < 5; i++) registerFailure(key, t0);
    expect(isLocked(key, t0 + 14 * MIN)).toBe(true);
    expect(isLocked(key, t0 + 16 * MIN)).toBe(false);
    // Al vencer se olvida el historial: un fallo nuevo no vuelve a bloquear.
    registerFailure(key, t0 + 16 * MIN);
    expect(isLocked(key, t0 + 16 * MIN)).toBe(false);
  });

  it("un acierto limpia los fallos acumulados", () => {
    const key = "prueba:acierto-" + Math.random();
    for (let i = 0; i < 4; i++) registerFailure(key, 0);
    clearFailures(key);
    registerFailure(key, 0);
    expect(isLocked(key, 0)).toBe(false);
  });
});

describe("Cálculo de la edad", () => {
  it("cumple años el mismo día, no antes", () => {
    expect(ageFrom("1968-03-14", "2026-03-13")).toBe(57);
    expect(ageFrom("1968-03-14", "2026-03-14")).toBe(58);
  });

  it("quien nació el 29 de febrero cumple el 1 de marzo en años no bisiestos", () => {
    expect(ageFrom("2000-02-29", "2026-02-28")).toBe(25);
    expect(ageFrom("2000-02-29", "2026-03-01")).toBe(26);
    expect(ageFrom("2000-02-29", "2028-02-29")).toBe(28);
  });

  it("un recién nacido tiene 0 años", () => {
    expect(ageFrom("2026-09-01", "2026-09-17")).toBe(0);
  });
});
