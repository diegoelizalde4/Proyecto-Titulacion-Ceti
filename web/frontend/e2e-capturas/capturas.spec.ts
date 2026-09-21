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

test("capturas del médico", async ({ page, request }) => {
  test.setTimeout(180_000);
  await page.goto("/login");
  await page.getByLabel("Correo institucional").fill(DOCTOR.email);
  await page.getByLabel("Contraseña").fill(DOCTOR.password);
  await page.getByRole("button", { name: "Ingresar al panel" }).click();
  await expect(page.getByLabel("Clave de configuración")).toBeVisible();
  await page.waitForTimeout(600);
  await page.screenshot({ path: OUT + "man-web-login.png" });
  const secreto = (await page.getByLabel("Clave de configuración").textContent())!.replace(/\s/g, "");
  await page.getByLabel("Código de 6 dígitos").fill(totp(secreto));
  await page.getByRole("button", { name: "Verificar e ingresar" }).click();
  await expect(page).not.toHaveURL(/\/login/);

  // Sube un ECG real del conjunto de datos para que el estudio lo analice la IA local.
  const refresh = await page.evaluate(() => sessionStorage.getItem("cd_refresh"));
  const r = await request.post(`${API}/auth/refresh`, { data: { refresh_token: refresh } });
  const { access_token } = await r.json();
  const auth = { Authorization: `Bearer ${access_token}` };
  const pats = await (await request.get(`${API}/patients`, { headers: auth })).json();
  const lista = Array.isArray(pats) ? pats : (pats.items ?? pats.data);
  const maria = lista.find((p: any) => /María/.test(p.full_name ?? p.name ?? ""));
  const up = await request.post(`${API}/studies`, {
    headers: auth,
    multipart: {
      patient_id: maria.id,
      image: { name: "ecg.jpg", mimeType: "image/jpeg", buffer: readFileSync("D:/Proyecto Ceti/ai/samples/dataset_MI_ejemplo.jpg") },
    },
  });
  const estudio = await up.json();
  console.log("estudio", up.status(), estudio.id, estudio.status);

  await page.goto("/");
  await page.waitForTimeout(1500);
  await page.screenshot({ path: OUT + "man-web-panel.png" });

  await page.goto(`/estudios/${estudio.id}`);
  await expect(page.getByRole("heading", { name: "Estudio de ECG" })).toBeVisible();
  await page.waitForTimeout(2500);
  await page.screenshot({ path: OUT + "man-web-estudio.png" });

  await page.goto("/pacientes/nuevo");
  await page.waitForTimeout(1200);
  await page.screenshot({ path: OUT + "man-web-nuevo.png" });

  await page.goto(`/pacientes/${maria.id}`);
  await page.waitForTimeout(1500);
  await page.screenshot({ path: OUT + "man-web-expediente.png" });
});
