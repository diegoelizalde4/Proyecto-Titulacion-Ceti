import { createApp } from "./app.js";
import { config } from "./config.js";

const app = createApp();
app.listen(config.port, () => {
  console.log(`[backend] CardioDetect API en http://localhost:${config.port}`);
  console.log(`[backend] IA esperada en ${config.iaUrl}`);
  console.log(`[backend] Usuario especial: ${config.specialUser.email}`);
});
