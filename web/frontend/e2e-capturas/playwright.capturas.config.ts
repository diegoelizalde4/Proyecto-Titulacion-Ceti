// Capturas del manual de usuario del enmaquetado (sección 17). Backend en memoria + IA local en :8011.
// Uso: levantar la IA (uvicorn serve:app --port 8011) y correr: npx playwright test -c playwright.capturas.config.ts
import { defineConfig, devices } from "@playwright/test";
export default defineConfig({
  testDir: ".",
  workers: 1,
  reporter: [["list"]],
  use: { baseURL: "http://localhost:5373", viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"], viewport: { width: 1440, height: 900 } } }],
  webServer: [
    { command: "npx tsx src/server.ts", cwd: "../../backend", url: "http://localhost:4300/health",
      env: { PORT: "4300", IA_URL: "http://127.0.0.1:8011" }, reuseExistingServer: false, timeout: 60_000 },
    { command: "npx vite --port 5373 --strictPort", cwd: "..", url: "http://localhost:5373",
      env: { VITE_BACKEND_URL: "http://localhost:4300" }, reuseExistingServer: false, timeout: 60_000 },
  ],
});
