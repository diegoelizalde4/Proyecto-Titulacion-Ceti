// IP-07: flujo del médico en el navegador, de punta a punta.
// Primer acceso con autenticador -> expediente -> estudio -> autorización HITL.
import { test, expect } from "@playwright/test";
import { createHmac } from "node:crypto";

const DOCTOR = { email: "diego@cardiodetect.local", password: "CardioDetect2026!" };

/** Código TOTP (RFC 6238) calculado como lo haría Google Authenticator. */
function totp(base32: string, ms = Date.now()): string {
  const abc = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
  let bits = "";
  for (const c of base32.replace(/\s|=/g, "").toUpperCase()) bits += abc.indexOf(c).toString(2).padStart(5, "0");
  const key = Buffer.from(bits.match(/.{8}/g)!.map((b) => parseInt(b, 2)));
  const counter = Buffer.alloc(8);
  counter.writeBigUInt64BE(BigInt(Math.floor(ms / 30000)));
  const h = createHmac("sha1", key).update(counter).digest();
  const off = h[h.length - 1] & 0xf;
  return String((h.readUInt32BE(off) & 0x7fffffff) % 1_000_000).padStart(6, "0");
}

test.describe.serial("Médico en la web", () => {
  test("la contraseña sola no abre el panel: pide configurar el autenticador", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Correo institucional").fill(DOCTOR.email);
    await page.getByLabel("Contraseña").fill(DOCTOR.password);
    await page.getByRole("button", { name: "Ingresar al panel" }).click();

    await expect(page.getByRole("heading", { name: "Configura la verificación en dos pasos" })).toBeVisible();
    await expect(page.getByLabel("Clave de configuración")).toBeVisible();

    await page.goto("/pacientes");
    await expect(page).toHaveURL(/\/login/);
  });

  test("primer acceso con autenticador, expediente y autorización del prediagnóstico", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Correo institucional").fill(DOCTOR.email);
    await page.getByLabel("Contraseña").fill(DOCTOR.password);
    await page.getByRole("button", { name: "Ingresar al panel" }).click();

    const secreto = (await page.getByLabel("Clave de configuración").textContent())!.replace(/\s/g, "");

    // Un código equivocado muestra el error y no deja entrar.
    const malo = String((Number(totp(secreto)) + 500_000) % 1_000_000).padStart(6, "0");
    await page.getByLabel("Código de 6 dígitos").fill(malo);
    await page.getByRole("button", { name: "Verificar e ingresar" }).click();
    await expect(page.getByRole("alert")).toBeVisible();

    await page.getByLabel("Código de 6 dígitos").fill(totp(secreto));
    await page.getByRole("button", { name: "Verificar e ingresar" }).click();
    await expect(page).not.toHaveURL(/\/login/);

    // Expediente de la paciente sembrada. Cada fila de la lista trae además los
    // enlaces «Mensaje a …», «Cita para …» y «Receta para …», cuyo nombre accesible
    // también contiene el de la paciente: se busca el enlace con el nombre exacto.
    await page.goto("/pacientes");
    await page.getByRole("link", { name: "María López Hernández", exact: true }).click();
    await expect(page.getByRole("heading", { name: "María López Hernández" })).toBeVisible();

    // Estudio prediagnosticado -> autorizar.
    await page.locator("a.ecg-thumb").first().click();
    await expect(page.getByRole("heading", { name: "Estudio de ECG" })).toBeVisible();
    await page.getByRole("button", { name: "Autorizar" }).click();
    await expect(page.getByText("Estudio validado")).toBeVisible();

    // La decisión persiste al recargar.
    await page.reload();
    await expect(page.getByText("Estudio validado")).toBeVisible();
    await expect(page.getByRole("button", { name: "Autorizar" })).toHaveCount(0);
  });
});
