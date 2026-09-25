import express from "express";
import cors from "cors";
import path from "node:path";
import { authRouter } from "./routes/auth.js";
import { patientsRouter } from "./routes/patients.js";
import { studiesRouter } from "./routes/studies.js";
import { medicationsRouter } from "./routes/medications.js";
import { prescriptionsRouter } from "./routes/prescriptions.js";
import { meRouter } from "./routes/me.js";
import { profileRouter } from "./routes/profile.js";
import { appointmentsRouter } from "./routes/appointments.js";
import { adminRouter } from "./routes/admin.js";
import { clinicalRouter } from "./routes/clinical.js";
import { messagesRouter } from "./routes/messages.js";
import { announcementsRouter } from "./routes/announcements.js";
import { eventsRouter } from "./routes/events.js";
import { iaHealth } from "./services/iaClient.js";
import { config } from "./config.js";

export function createApp() {
  const app = express();
  // No anunciar la tecnología del servidor (encabezado X-Powered-By: Express).
  app.disable("x-powered-by");

  // CORS restringido a los origenes declarados. Sin CORS_ORIGINS (desarrollo)
  // se permite cualquier origen; en produccion debe definirse siempre.
  app.use(config.corsOrigins.length > 0 ? cors({ origin: config.corsOrigins }) : cors());
  app.use(express.json({ limit: "2mb" }));

  // Salud del backend + conectividad con la IA (para el entorno local).
  app.get("/health", async (_req, res) => {
    res.json({ status: "ok", ia_connected: await iaHealth() });
  });

  // Sirve imágenes de muestra (ECG del dataset) para la demo local.
  const samplesDir = process.env.SAMPLES_DIR ?? path.resolve(process.cwd(), "../../ai/samples");
  app.use("/samples", express.static(samplesDir));

  app.use("/api", authRouter);
  app.use("/api", meRouter);
  app.use("/api", patientsRouter);
  app.use("/api", studiesRouter);
  app.use("/api", medicationsRouter);
  app.use("/api", prescriptionsRouter);
  app.use("/api", profileRouter);
  app.use("/api", appointmentsRouter);
  app.use("/api", clinicalRouter);
  app.use("/api", messagesRouter);
  app.use("/api", announcementsRouter);
  app.use("/api", eventsRouter);
  app.use("/api", adminRouter);

  app.use((_req, res) => res.status(404).json({ message: "Ruta no encontrada." }));
  return app;
}
