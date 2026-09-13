import { Router } from "express";
import { store } from "../store/index.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";
import { serializeStudy } from "../services/studies.js";
import type { Patient } from "../types.js";

export const patientsRouter = Router();

const patientCard = (p: Patient) => ({
  id: p.id, full_name: p.full_name, record_number: p.record_number,
  age: p.age, sex: p.sex, last_study_at: p.last_study_at, last_result: p.last_result,
});

patientsRouter.get("/patients", requireAuth, requireDoctor, async (req, res) => {
  const search = String(req.query.search ?? "").toLowerCase();
  const page = Number(req.query.page ?? 1);
  const perPage = Number(req.query.per_page ?? 20);
  let list = await store.patientsOf(req.user!.id);
  if (search) {
    list = list.filter((p) =>
      p.full_name.toLowerCase().includes(search) ||
      p.record_number.toLowerCase().includes(search));
  }
  const total = list.length;
  const start = (page - 1) * perPage;
  res.json({
    data: list.slice(start, start + perPage).map(patientCard),
    page, per_page: perPage, total,
  });
});

patientsRouter.get("/patients/:id", requireAuth, requireDoctor, async (req, res) => {
  const p = await store.findPatient(req.params.id);
  if (!p) return res.status(404).json({ message: "Paciente no encontrado." });
  if (p.doctor_id !== req.user!.id)
    return res.status(403).json({ message: "Sin acceso a este paciente." });
  const studies = await store.studiesOf(p.id);
  res.json({
    ...patientCard(p),
    background: p.background,
    allergies: p.allergies,
    studies: studies.map((s) => {
      const view = serializeStudy(s);
      return {
        id: view.id, patient_id: view.patient_id, image_url: view.image_url,
        status: view.status, created_at: view.created_at,
      };
    }),
  });
});
