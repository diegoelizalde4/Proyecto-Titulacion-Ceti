// Capturas de la app del paciente para el reporte de titulación (docs/reporte-titulacion), con el
// comportamiento desde el 24 de septiembre: el paciente no ve el prediagnóstico de la IA, sólo «En
// revisión», «Requiere atención» o el diagnóstico del médico, y la alerta de riesgo alto.
// Misma configuración que movil.spec.ts (backend en memoria :4300, IA local :8011, Expo web :8082,
// "web.output" en "single" mientras corre). Uso:
//   npx playwright test -c e2e-capturas/playwright.movil.config.ts reporte-movil
import { test, expect } from "@playwright/test";
import { createHmac } from "node:crypto";
import { readFileSync } from "node:fs";
const OUT = "D:/Proyecto Ceti/docs/proyecto-doc/assets/png/";
const API = "http://localhost:4300/api";
const MUESTRAS = "D:/Proyecto Ceti/ai/samples/";
function totp(base32: string, ms = Date.now()): string {
  const abc = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"; let bits = "";
  for (const c of base32.replace(/\s|=/g, "").toUpperCase()) bits += abc.indexOf(c).toString(2).padStart(5, "0");
  const key = Buffer.from(bits.match(/.{8}/g)!.map((b) => parseInt(b, 2)));
  const counter = Buffer.alloc(8); counter.writeBigUInt64BE(BigInt(Math.floor(ms / 30000)));
  const h = createHmac("sha1", key).update(counter).digest(); const off = h[h.length - 1] & 0xf;
  return String((h.readUInt32BE(off) & 0x7fffffff) % 1_000_000).padStart(6, "0");
}
test("capturas de la app para el reporte", async ({ page, request }) => {
  test.setTimeout(400_000);
  // El médico sube dos estudios de María: valida uno (Normal) y deja el otro en revisión.
  const l = await (await request.post(`${API}/auth/login`, { data: { email: "diego@cardiodetect.local", password: "CardioDetect2026!" } })).json();
  const v = await (await request.post(`${API}/auth/mfa/verify`, { data: { mfa_token: l.mfa_token, code: totp(l.secret ?? l.mfa?.secret ?? l.totp_secret) } })).json();
  const auth = { Authorization: `Bearer ${v.access_token}` };
  const pats = await (await request.get(`${API}/patients`, { headers: auth })).json();
  const lista = Array.isArray(pats) ? pats : (pats.items ?? pats.data);
  const maria = lista.find((p: any) => /María/.test(p.full_name ?? ""));
  const subir = async (archivo: string) => (await request.post(`${API}/studies`, { headers: auth, multipart: { patient_id: maria.id,
    image: { name: "ecg.jpg", mimeType: "image/jpeg", buffer: readFileSync(MUESTRAS + archivo) } } })).json();
  const validado = await subir("dataset_Normal_ejemplo.jpg");
  await request.post(`${API}/studies/${validado.id}/validate`, { headers: auth, data: { action: "authorize" } });
  await subir("dataset_Normal_ejemplo.jpg");
  const meds = await (await request.get(`${API}/medications`, { headers: auth })).json();
  const cat = Array.isArray(meds) ? meds : (meds.items ?? meds.data);
  const rx = await (await request.post(`${API}/prescriptions`, { headers: auth, data: {
    patient_id: maria.id, study_id: validado.id, general_instructions: "Control en dos semanas.",
    items: [
      { medication_key: cat[0].key, dose: "1 tableta", frequency: "Cada 24 horas", route: "Oral", duration: "30 días" },
      { medication_key: cat[1].key, dose: "1 tableta", frequency: "Cada 12 horas", route: "Oral", duration: "30 días" },
    ] } })).json();
  const firma = await request.post(`${API}/prescriptions/${rx.id}/sign`, { headers: auth, data: { signature_password: "Firma2026!" } });
  console.log("receta", rx.id, firma.status());

  await page.goto("/");
  await page.getByTestId("email").fill("paciente@cardiodetect.local");
  await page.getByTestId("password").fill("Paciente2026!");
  await page.getByTestId("login-submit").click();
  const secret = (await page.getByTestId("totp-secret").textContent({ timeout: 20_000 }))!.replace(/\s/g, "");
  await page.getByTestId("mfa-code").fill(totp(secret));
  await page.getByTestId("mfa-submit").click();
  await page.waitForTimeout(3000);

  // La paciente sube desde la app un ECG del conjunto de datos con infarto: riesgo alto.
  const elegir = page.waitForEvent("filechooser");
  await page.getByTestId("upload-btn").click();
  await (await elegir).setFiles(MUESTRAS + "dataset_MI_ejemplo.jpg");
  await expect(page.getByTestId("alerta-grave-modal")).toBeVisible({ timeout: 90_000 });
  await page.waitForTimeout(1000);
  await page.screenshot({ path: OUT + "rep-mob-alerta.png" });
  await page.getByTestId("alerta-entendido").click();
  await page.waitForTimeout(2500);
  await page.screenshot({ path: OUT + "rep-mob-detalle.png" });

  for (const [label, file] of [["Estudios", "rep-mob-estudios"], ["Recetas", "rep-mob-recetas"], ["Inicio", "rep-mob-inicio"]]) {
    await page.getByRole("tab", { name: label }).click();
    await page.waitForTimeout(2500);
    await page.screenshot({ path: OUT + file + ".png" });
  }
});
