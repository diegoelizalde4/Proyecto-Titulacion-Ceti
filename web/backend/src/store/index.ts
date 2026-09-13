// Factoría del almacén. Las rutas importan `store` desde aquí; gracias a los
// enlaces vivos de ESM, ven la implementación real tras initStore().
import { MemoryStore } from "./memory.js";
import { PostgresStore } from "./postgres.js";
import { config } from "../config.js";
import type { Store } from "./store.js";

// Por defecto, memoria: permite ejecutar pruebas y desarrollo sin base de datos.
export let store: Store = new MemoryStore();

export async function initStore(): Promise<Store> {
  if (config.databaseUrl) {
    const pgStore = new PostgresStore(config.databaseUrl);
    await pgStore.init();
    store = pgStore;
    console.log("[store] Persistencia: PostgreSQL");
  } else {
    await store.init();
    console.warn("[store] Persistencia: EN MEMORIA (sin DATABASE_URL). " +
      "Los datos se pierden al reiniciar; no usar para pruebas con evaluadores.");
  }
  return store;
}
