import { Router } from "express";
import { store } from "../store/index.js";
import { requireAuth } from "../middleware/auth.js";
import { serializeStudy } from "../services/studies.js";

export const meRouter = Router();

// Expediente resumido del paciente autenticado (para la app móvil).
meRouter.get("/me/profile", requireAuth, async (req, res) => {
  const p = await store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });
  res.json({
    id: p.id, full_name: p.full_name, record_number: p.record_number,
    age: p.age, sex: p.sex, background: p.background, allergies: p.allergies,
    last_result: p.last_result, last_study_at: p.last_study_at,
  });
});

// Estudios del paciente autenticado (con predicción).
meRouter.get("/me/studies", requireAuth, async (req, res) => {
  const p = await store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });
  const list = await store.studiesOf(p.id);
  res.json(list.map(serializeStudy));
});

// Recetas del paciente autenticado.
meRouter.get("/me/prescriptions", requireAuth, async (req, res) => {
  const p = await store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });
  res.json(await store.prescriptionsOf(p.id));
});
