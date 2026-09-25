// Avisos en tiempo real y alertas urgentes del médico.
//
//   GET  /events            flujo Server-Sent Events: «notification» y «alert»
//   GET  /alerts            alertas de riesgo alto que el médico no ha visto
//   POST /alerts/:id/ack    el médico vio la alerta (queda en la bitácora)
import { Router } from "express";
import { verify } from "../auth/jwt.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";
import { subscribe } from "../services/events.js";
import { acknowledgeAlert, pendingAlerts } from "../services/alerts.js";

export const eventsRouter = Router();

/** Cada cuánto se manda un comentario vacío para que ningún proxy cierre la conexión. */
const HEARTBEAT_MS = 25_000;

eventsRouter.get("/events", requireAuth, (req, res) => {
  res.status(200);
  res.setHeader("Content-Type", "text/event-stream; charset=utf-8");
  res.setHeader("Cache-Control", "no-cache, no-transform");
  res.setHeader("Connection", "keep-alive");
  // nginx (la web en Azure) guarda las respuestas en búfer; este encabezado se lo impide.
  res.setHeader("X-Accel-Buffering", "no");
  res.flushHeaders();
  res.write("retry: 5000\n: conectado\n\n");

  const unsubscribe = subscribe(req.user!.id, res);
  const heartbeat = setInterval(() => res.write(": ping\n\n"), HEARTBEAT_MS);
  // La conexión vale lo que el token con que se abrió: al vencer se cierra y la
  // web se vuelve a conectar con uno renovado. Así una cuenta desactivada no
  // sigue recibiendo avisos.
  const token = (req.header("authorization") ?? "").slice(7);
  const exp = (verify(token) as { exp?: number }).exp;
  const expiry = setTimeout(() => res.end(), Math.max(1_000, (exp ?? 0) * 1000 - Date.now()));

  req.on("close", () => {
    clearInterval(heartbeat);
    clearTimeout(expiry);
    unsubscribe();
  });
});

eventsRouter.get("/alerts", requireAuth, requireDoctor, async (req, res) => {
  res.json(await pendingAlerts(req.user!));
});

eventsRouter.post("/alerts/:id/ack", requireAuth, requireDoctor, async (req, res) => {
  if (!(await acknowledgeAlert(req.user!, req.params.id)))
    return res.status(404).json({ message: "Alerta no encontrada." });
  res.status(204).send();
});
