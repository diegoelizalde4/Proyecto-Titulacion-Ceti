// Imprime a PDF las páginas HTML que prepara build.py.
// Uso (lo llama build.py): node print.mjs "<html>|<pdf>|<título>" ...
// Usa el Playwright instalado en web/frontend (dependencia de sus pruebas e2e).
import { createRequire } from "node:module";
import { fileURLToPath, pathToFileURL } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.join(here, "../../web/frontend/package.json"));
const { chromium } = require("playwright");

const footer = (title) => `
  <div style="width:100%; font-size:7.5pt; color:#6b7890; padding:0 16mm; display:flex;
              justify-content:space-between; font-family:'Segoe UI',Arial,sans-serif;">
    <span>CardioDetect · ${title}</span>
    <span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span>
  </div>`;

const browser = await chromium.launch();
let failed = 0;
for (const job of process.argv.slice(2)) {
  const [htmlFile, pdfFile, title] = job.split("|");
  const page = await browser.newPage();
  const errors = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto(pathToFileURL(htmlFile).href, { waitUntil: "load" });
  await page.waitForFunction(() => window.__listo === true, null, { timeout: 120_000 });
  const mermaidError = await page.evaluate(() => window.__mermaidError ?? null);
  const pending = await page.evaluate(() => document.querySelectorAll("pre.mermaid:not([data-processed])").length);
  await page.pdf({
    path: pdfFile, format: "A4", printBackground: true,
    displayHeaderFooter: true, headerTemplate: "<span></span>", footerTemplate: footer(title),
    margin: { top: "18mm", bottom: "20mm", left: "16mm", right: "16mm" },
  });
  const status = mermaidError || pending ? `AVISO diagramas: ${mermaidError ?? ""} sin dibujar=${pending}` : "ok";
  if (mermaidError || pending) failed++;
  console.log(`${path.basename(pdfFile)}: ${status}${errors.length ? ` | consola: ${errors.slice(0, 3).join(" / ")}` : ""}`);
  await page.close();
}
await browser.close();
process.exit(failed ? 1 : 0);
