import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // Proxy al backend para el entorno local (evita CORS y simplifica).
    proxy: {
      "/api": { target: "http://localhost:4000", changeOrigin: true },
      "/samples": { target: "http://localhost:4000", changeOrigin: true },
    },
  },
  test: {
    globals: true,
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
  },
});
