// Capturas del reporte de titulación (docs/reporte-titulacion): panel con la cola de
// riesgo, estudio con mediciones, pacientes, bandeja de mensajes y diálogo para
// eliminar un estudio. Backend en memoria + IA local en :8011 (misma configuración
// que capturas.spec.ts). Uso:
//   npx playwright test -c playwright.capturas.config.ts reporte.spec.ts
import { test, expect } from "@playwright/test";
import { createHmac } from "node:crypto";
import { readFileSync } from "node:fs";

const OUT = "D:/Proyecto Ceti/docs/proyecto-doc/assets/png/";
const API = "http://localhost:4300/api";
const DOCTOR = { email: "diego@cardiodetect.local", password: "CardioDetect2026!" };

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

test("capturas del reporte", async ({ page, request }) => {
  test.setTimeout(240_000);
  await page.goto("/login");
  await page.getByLabel("Correo institucional").fill(DOCTOR.email);
  await page.getByLabel("Contraseña").fill(DOCTOR.password);
  await page.getByRole("button", { name: "Ingresar al panel" }).click();
  await expect(page.getByLabel("Clave de configuración")).toBeVisible();
  const secreto = (await page.getByLabel("Clave de configuración").textContent())!.replace(/\s/g, "");
  await page.getByLabel("Código de 6 dígitos").fill(totp(secreto));
  await page.getByRole("button", { name: "Verificar e ingresar" }).click();
  await expect(page).not.toHaveURL(/\/login/);

  const refresh = await page.evaluate(() => sessionStorage.getItem("cd_refresh"));
  const r = await request.post(`${API}/auth/refresh`, { data: { refresh_token: refresh } });
  const { access_token } = await r.json();
  const auth = { Authorization: `Bearer ${access_token}` };
  const pats = await (await request.get(`${API}/patients`, { headers: auth })).json();
  const lista = Array.isArray(pats) ? pats : (pats.items ?? pats.data);
  const maria = lista.find((p: any) => /María/.test(p.full_name ?? p.name ?? ""));

  // Dos estudios: uno del conjunto de datos (se lee y se mide) y una foto que no es
  // un ECG (se rechaza con motivo). Ambos quedan en la cola de riesgo.
  const subir = async (patientId: string, file: string, name: string) => {
    const up = await request.post(`${API}/studies`, {
      headers: auth,
      multipart: { patient_id: patientId, image: { name, mimeType: "image/jpeg", buffer: readFileSync(file) } },
    });
    return up.json();
  };
  const estudio = await subir(maria.id, "D:/Proyecto Ceti/ai/samples/dataset_MI_ejemplo.jpg", "ecg.jpg");
  const otro = lista.find((p: any) => p.id !== maria.id);
  if (otro) await subir(otro.id, "D:/Proyecto Ceti/ai/samples/Prueba5.jpg", "ecg2.jpg");

  // Un mensaje para que la bandeja tenga una conversación abierta.
  await request.post(`${API}/patients/${maria.id}/messages`, {
    headers: auth, data: { body: "Buenos días, María. Ya revisé su electrocardiograma; la espero el jueves a las 10." },
  });

  await page.goto("/");
  await page.waitForTimeout(2500);
  await page.screenshot({ path: OUT + "rep-panel.png" });

  await page.goto(`/estudios/${estudio.id}`);
  await expect(page.getByRole("heading", { name: "Estudio de ECG" })).toBeVisible();
  await page.waitForTimeout(3000);
  await page.screenshot({ path: OUT + "rep-estudio.png", fullPage: true });

  await page.getByRole("button", { name: /Eliminar estudio/ }).click();
  await page.waitForTimeout(600);
  await page.screenshot({ path: OUT + "rep-eliminar.png" });
  await page.keyboard.press("Escape");

  await page.goto("/pacientes");
  await page.waitForTimeout(1500);
  await page.screenshot({ path: OUT + "rep-pacientes.png" });

  await page.goto(`/mensajes?paciente=${maria.id}`);
  await page.waitForTimeout(1500);
  await page.screenshot({ path: OUT + "rep-mensajes.png" });
});
