import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// El proxy apunta al backend local; las pruebas de Playwright lo mueven a otro puerto.
const backend = process.env.VITE_BACKEND_URL ?? "http://localhost:4000";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // Proxy al backend para el entorno local (evita CORS y simplifica).
    proxy: {
      "/api": { target: backend, changeOrigin: true },
      "/samples": { target: backend, changeOrigin: true },
    },
  },
  test: {
    globals: true,
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    // e2e/ y e2e-capturas/ son de Playwright, no de Vitest.
    exclude: ["node_modules/**", "e2e/**", "e2e-capturas/**"],
    coverage: {
      provider: "v8",
      include: ["src/**"],
      exclude: ["src/test/**", "src/main.tsx", "**/*.test.tsx"],
      reporter: ["text-summary", "html"],
      // Pisos medidos el 2026-09-17 (líneas 49.5 %, ramas 69 %, funciones 44.7 %),
      // redondeados hacia abajo para que el CI detecte retrocesos.
      thresholds: { lines: 45, statements: 45, branches: 65, functions: 40 },
    },
  },
});
