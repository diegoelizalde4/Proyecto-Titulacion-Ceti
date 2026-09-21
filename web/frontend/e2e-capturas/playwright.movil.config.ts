// Capturas de la app del paciente para el manual. Requiere cambiar temporalmente "web.output" a "single"
// en mobile/expo-app/app.json (Expo web) y revertirlo al terminar.
import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: ".", testMatch: /movil\.spec\.ts/, workers: 1, reporter: [["list"]],
  use: { baseURL: "http://localhost:8082", viewport: { width: 400, height: 860 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  webServer: [
    { command: "npx tsx src/server.ts", cwd: "../../backend", url: "http://localhost:4300/health",
      env: { PORT: "4300", IA_URL: "http://127.0.0.1:8011" }, reuseExistingServer: false, timeout: 60_000 },
    { command: "npx expo start --web --port 8082", cwd: "../../../mobile/expo-app", url: "http://localhost:8082",
      env: { EXPO_PUBLIC_API_URL: "http://localhost:4300/api", CI: "1", BROWSER: "none" }, reuseExistingServer: false, timeout: 240_000 },
  ],
});
