// Genera los cuatro trípticos en carta (279.4 × 215.9 mm), dos caras cada uno, para oficina y para imprenta.
// Uso, desde la raíz del repositorio:  node docs/triptico/build.mjs
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath, pathToFileURL } from "node:url";
import { C, css, documento } from "./comun.mjs";
import * as publico from "./publico.mjs";
import * as ingenieria from "./ingenieria.mjs";
import * as posgrado from "./posgrado.mjs";
import * as costos from "./costos.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const { chromium } = createRequire(path.join(HERE, "../../web/frontend/package.json"))("playwright");

const TRIPTICOS = [
  { id: "1-Publico-general", titulo: "CardioDetect: tríptico para todo público", ac: C.red, at: C.redText, mod: publico },
  { id: "2-Ingenieria", titulo: "CardioDetect: ficha técnica de IA y ciberseguridad", ac: C.blue, at: C.blueText, mod: ingenieria },
  { id: "3-Posgrado", titulo: "CardioDetect: ficha metodológica", ac: C.navy, at: C.navy, mod: posgrado },
  { id: "4-Costos", titulo: "CardioDetect: costos del proyecto", ac: C.green, at: C.greenText, mod: costos },
];

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1400, height: 1000 } });
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "triptico-"));
fs.mkdirSync(path.join(HERE, "imprenta"), { recursive: true });
let problemas = 0;

for (const t of TRIPTICOS) {
  for (const modo of ["oficina", "imprenta"]) {
    const archivo = path.join(tmp, `${t.id}-${modo}.html`);
    fs.writeFileSync(archivo, documento(t.titulo, css(modo, t.ac, t.at) + t.mod.estilos, t.mod.hojas(modo)));
    await page.goto(pathToFileURL(archivo).href, { waitUntil: "networkidle" });
    await page.evaluate(() => document.fonts.ready);
    if (modo === "oficina") {
      const res = await page.evaluate(() => [...document.querySelectorAll(".safe")].map((s) => {
        const caja = s.getBoundingClientRect();
        const fondo = Math.max(...[...s.children].map((c) => c.getBoundingClientRect().bottom));
        const grow = [...s.querySelectorAll(":scope > .grow")].reduce((a, g) => a + g.getBoundingClientRect().height, 0);
        const anchoMal = [...s.querySelectorAll("*")].some((e) => e.getBoundingClientRect().right > caja.right + 1.5);
        return { p: s.dataset.p, sobra: +((caja.bottom - fondo) / 3.7795).toFixed(1), holgura: +(grow / 3.7795).toFixed(1), anchoMal };
      }));
      for (const r of res) {
        const mal = r.sobra < -0.2 || r.anchoMal;
        if (mal) problemas++;
        console.log(`${mal ? "!! " : "   "}${r.p.padEnd(24)} sobra ${String(r.sobra).padStart(6)} mm  holgura ${String(r.holgura).padStart(5)} mm${r.anchoMal ? "  ANCHO" : ""}`);
      }
    }
    const salida = modo === "oficina" ? path.join(HERE, `Triptico-${t.id}.pdf`) : path.join(HERE, "imprenta", `Triptico-${t.id}-imprenta.pdf`);
    await page.pdf({ path: salida, preferCSSPageSize: true, printBackground: true });
  }
}
await browser.close();
fs.rmSync(tmp, { recursive: true, force: true });
console.log(problemas ? `Con ${problemas} problemas.` : "Sin desbordes.");
