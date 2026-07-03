import { Router } from "express";
import { store } from "../store/memory.js";
import { requireAuth } from "../middleware/auth.js";

export const meRouter = Router();

// Expediente resumido del paciente autenticado (para la app móvil).
meRouter.get("/me/profile", requireAuth, (req, res) => {
  const p = store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });
  res.json({
    id: p.id, full_name: p.full_name, record_number: p.record_number,
    age: p.age, sex: p.sex, background: p.background, allergies: p.allergies,
    last_result: p.last_result, last_study_at: p.last_study_at,
  });
});

// Estudios del paciente autenticado (con predicción).
meRouter.get("/me/studies", requireAuth, (req, res) => {
  const p = store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });
  const list = store.studiesOf(p.id)
    .sort((a, b) => b.created_at.localeCompare(a.created_at));
  res.json(list);
});

// Recetas del paciente autenticado.
meRouter.get("/me/prescriptions", requireAuth, (req, res) => {
  const p = store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });
  res.json(store.prescriptions.filter((r) => r.patient_id === p.id));
});
