// Pruebas de punta a punta en el navegador (IP-07): web real + backend real en
// memoria. Playwright levanta ambos servidores y los apaga al terminar.
//   npx playwright test
// Si IA_URL apunta a un servicio de IA, el backend lo usa; si no, las pruebas
// trabajan con el estudio sembrado, que ya trae prediagnóstico.
import { defineConfig, devices } from "@playwright/test";

const BACKEND_PORT = 4200;
const WEB_PORT = 5273;

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  reporter: [["list"], ["html", { open: "never", outputFolder: "playwright-report" }]],
  use: {
    baseURL: `http://localhost:${WEB_PORT}`,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: [
    {
      command: "npx tsx src/server.ts",
      cwd: "../backend",
      url: `http://localhost:${BACKEND_PORT}/health`,
      env: { PORT: String(BACKEND_PORT), IA_URL: process.env.IA_URL ?? "http://127.0.0.1:9" },
      reuseExistingServer: false,
      timeout: 60_000,
    },
    {
      command: `npx vite --port ${WEB_PORT} --strictPort`,
      url: `http://localhost:${WEB_PORT}`,
      env: { VITE_BACKEND_URL: `http://localhost:${BACKEND_PORT}` },
      reuseExistingServer: false,
      timeout: 60_000,
    },
  ],
});
