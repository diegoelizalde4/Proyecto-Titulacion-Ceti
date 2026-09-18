import { createApp } from "./app.js";
import { config } from "./config.js";
import { initStore } from "./store/index.js";
import { assertSafeConfig } from "./configCheck.js";

// En producción, negarse a arrancar con secretos de desarrollo o CORS abierto.
assertSafeConfig();

// La persistencia se prepara ANTES de aceptar tráfico: si PostgreSQL no está
// disponible o el esquema falla, es preferible no arrancar que servir a medias.
const store = await initStore();

const app = createApp();
app.listen(config.port, () => {
  console.log(`[backend] CardioDetect API en http://localhost:${config.port}`);
  console.log(`[backend] IA esperada en ${config.iaUrl}`);
  // Qué almacén se usa de verdad, no el valor por defecto: al desplegar, este
  // renglón decía "./data/uploads" aunque las imágenes fueran a Blob Storage.
  console.log(`[backend] Imágenes de ECG en ${config.azureStorageAccount
    ? `Azure Blob Storage (cuenta ${config.azureStorageAccount})`
    : config.imageDir}`);
  console.log(`[backend] Usuario especial: ${config.specialUser.email}`);
});

for (const sig of ["SIGINT", "SIGTERM"] as const) {
  process.on(sig, async () => {
    await store.close();
    process.exit(0);
  });
}
