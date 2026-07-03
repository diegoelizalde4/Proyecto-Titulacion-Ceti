import { Router } from "express";
import { store } from "../store/memory.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";

export const patientsRouter = Router();

const patientCard = (p: any) => ({
  id: p.id, full_name: p.full_name, record_number: p.record_number,
  age: p.age, sex: p.sex, last_study_at: p.last_study_at, last_result: p.last_result,
});

patientsRouter.get("/patients", requireAuth, requireDoctor, (req, res) => {
  const search = String(req.query.search ?? "").toLowerCase();
  const page = Number(req.query.page ?? 1);
  const perPage = Number(req.query.per_page ?? 20);
  let list = store.patientsOf(req.user!.id);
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

patientsRouter.get("/patients/:id", requireAuth, requireDoctor, (req, res) => {
  const p = store.patients.find((x) => x.id === req.params.id);
  if (!p) return res.status(404).json({ message: "Paciente no encontrado." });
  if (p.doctor_id !== req.user!.id)
    return res.status(403).json({ message: "Sin acceso a este paciente." });
  res.json({
    ...patientCard(p),
    background: p.background,
    allergies: p.allergies,
    studies: store.studiesOf(p.id).map((s) => ({
      id: s.id, patient_id: s.patient_id, image_url: s.image_url,
      status: s.status, created_at: s.created_at,
    })),
  });
});
