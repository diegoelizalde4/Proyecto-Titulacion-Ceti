import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    globals: true,
    environment: "node",
    include: ["tests/**/*.test.ts"],
    coverage: {
      provider: "v8",
      include: ["src/**"],
      exclude: ["src/server.ts"],
      reporter: ["text-summary", "html"],
      // Pisos medidos el 2026-09-17 (líneas 66.6 %, ramas 76.5 %, funciones 61.4 %),
      // redondeados hacia abajo: el CI falla si la cobertura retrocede. Subirlos
      // cuando se agreguen pruebas.
      thresholds: { lines: 65, statements: 65, branches: 75, functions: 60 },
    },
  },
});
