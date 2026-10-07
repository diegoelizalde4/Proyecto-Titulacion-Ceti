// Captura de la alerta de riesgo alto que el médico recibe en tiempo real (Server-Sent Events)
// cuando la paciente sube desde la app un estudio que podría ser grave. Para el reporte de
// titulación. Misma configuración que reporte.spec.ts (backend en memoria :4300, IA local :8011):
//   npx playwright test -c playwright.capturas.config.ts reporte-alerta.spec.ts
import { test, expect } from "@playwright/test";
import { createHmac } from "node:crypto";
import { readFileSync } from "node:fs";

const OUT = "D:/Proyecto Ceti/docs/proyecto-doc/assets/png/";
const API = "http://localhost:4300/api";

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

test("alerta de riesgo alto en el panel del médico", async ({ page, request }) => {
  test.setTimeout(240_000);
  await page.goto("/login");
  await page.getByLabel("Correo institucional").fill("diego@cardiodetect.local");
  await page.getByLabel("Contraseña").fill("CardioDetect2026!");
  await page.getByRole("button", { name: "Ingresar al panel" }).click();
  const secreto = (await page.getByLabel("Clave de configuración").textContent())!.replace(/\s/g, "");
  await page.getByLabel("Código de 6 dígitos").fill(totp(secreto));
  await page.getByRole("button", { name: "Verificar e ingresar" }).click();
  await expect(page).not.toHaveURL(/\/login/);
  await page.waitForTimeout(3000);

  // La paciente entra por la API y sube un ECG con infarto del conjunto de datos.
  const l = await (await request.post(`${API}/auth/login`, { data: { email: "paciente@cardiodetect.local", password: "Paciente2026!" } })).json();
  const v = await (await request.post(`${API}/auth/mfa/verify`, { data: { mfa_token: l.mfa_token, code: totp(l.secret ?? l.mfa?.secret ?? l.totp_secret) } })).json();
  const up = await request.post(`${API}/studies`, {
    headers: { Authorization: `Bearer ${v.access_token}` },
    multipart: { image: { name: "ecg.jpg", mimeType: "image/jpeg", buffer: readFileSync("D:/Proyecto Ceti/ai/samples/dataset_MI_ejemplo.jpg") } },
  });
  console.log("estudio de la paciente", up.status());

  await expect(page.getByRole("button", { name: "Abrir estudio" })).toBeVisible({ timeout: 90_000 });
  await page.waitForTimeout(1200);
  await page.screenshot({ path: OUT + "rep-alerta-medico.png" });
});
