import { test, expect } from "@playwright/test";
import { createHmac } from "node:crypto";
import { readFileSync } from "node:fs";
const OUT = "D:/Proyecto Ceti/docs/proyecto-doc/assets/png/";
const API = "http://localhost:4300/api";
function totp(base32: string, ms = Date.now()): string {
  const abc = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"; let bits = "";
  for (const c of base32.replace(/\s|=/g, "").toUpperCase()) bits += abc.indexOf(c).toString(2).padStart(5, "0");
  const key = Buffer.from(bits.match(/.{8}/g)!.map((b) => parseInt(b, 2)));
  const counter = Buffer.alloc(8); counter.writeBigUInt64BE(BigInt(Math.floor(ms / 30000)));
  const h = createHmac("sha1", key).update(counter).digest(); const off = h[h.length - 1] & 0xf;
  return String((h.readUInt32BE(off) & 0x7fffffff) % 1_000_000).padStart(6, "0");
}
test("capturas de la app", async ({ page, request }) => {
  test.setTimeout(300_000);
  // El médico sube un ECG para María y lo valida, para que la app muestre un estudio con resultado.
  const l = await (await request.post(`${API}/auth/login`, { data: { email: "diego@cardiodetect.local", password: "CardioDetect2026!" } })).json();
  const v = await (await request.post(`${API}/auth/mfa/verify`, { data: { mfa_token: l.mfa_token, code: totp(l.secret ?? l.mfa?.secret ?? l.totp_secret) } })).json();
  const auth = { Authorization: `Bearer ${v.access_token}` };
  const pats = await (await request.get(`${API}/patients`, { headers: auth })).json();
  const lista = Array.isArray(pats) ? pats : (pats.items ?? pats.data);
  const maria = lista.find((p: any) => /María/.test(p.full_name ?? ""));
  const up = await (await request.post(`${API}/studies`, { headers: auth, multipart: { patient_id: maria.id,
    image: { name: "ecg.jpg", mimeType: "image/jpeg", buffer: readFileSync("D:/Proyecto Ceti/ai/samples/dataset_MI_ejemplo.jpg") } } })).json();
  await request.post(`${API}/studies/${up.id}/validate`, { headers: auth, data: { action: "authorize" } });
  const meds = await (await request.get(`${API}/medications`, { headers: auth })).json();
  const cat = Array.isArray(meds) ? meds : (meds.items ?? meds.data);
  const rx = await (await request.post(`${API}/prescriptions`, { headers: auth, data: {
    patient_id: maria.id, study_id: up.id, general_instructions: "Control en dos semanas.",
    items: [
      { medication_key: cat[0].key, dose: "1 tableta", frequency: "Cada 24 horas", route: "Oral", duration: "30 días" },
      { medication_key: cat[1].key, dose: "1 tableta", frequency: "Cada 12 horas", route: "Oral", duration: "30 días" },
    ] } })).json();
  const firma = await request.post(`${API}/prescriptions/${rx.id}/sign`, { headers: auth, data: { signature_password: "Firma2026!" } });
  console.log("receta", rx.id, firma.status());

  await page.goto("/");
  await page.getByTestId("email").fill("paciente@cardiodetect.local");
  await page.getByTestId("password").fill("Paciente2026!");
  await page.waitForTimeout(500);
  await page.screenshot({ path: OUT + "man-mob-login.png" });
  await page.getByTestId("login-submit").click();
  const secret = (await page.getByTestId("totp-secret").textContent({ timeout: 20_000 }))!.replace(/\s/g, "");
  await page.getByTestId("mfa-code").fill(totp(secret));
  await page.getByTestId("mfa-submit").click();
  await page.waitForTimeout(3000);
  await page.screenshot({ path: OUT + "man-mob-inicio.png" });
  for (const [label, file] of [["Estudios", "man-mob-estudios"], ["Recetas", "man-mob-recetas"]]) {
    await page.getByRole("tab", { name: label }).click();
    await page.waitForTimeout(2500);
    await page.screenshot({ path: OUT + file + ".png" });
  }
});
