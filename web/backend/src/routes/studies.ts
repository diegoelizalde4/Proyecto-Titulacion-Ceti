import { Router } from "express";
import multer from "multer";
import { randomUUID } from "node:crypto";
import { z } from "zod";
import { store } from "../store/memory.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";
import { predictEcg } from "../services/iaClient.js";
import type { Study, Validation, EcgClass } from "../types.js";

export const studiesRouter = Router();
const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: 15 * 1024 * 1024 } });

// POST /studies — sube imagen, orquesta la IA y persiste la predicción.
// Médico: requiere patient_id. Paciente: usa su propio expediente vinculado.
studiesRouter.post("/studies", requireAuth, upload.single("image"), async (req, res) => {
  if (!req.file) return res.status(422).json({ message: "Falta la imagen (campo 'image')." });
  let patient;
  if (req.user!.role === "patient") {
    patient = store.patientByUser(req.user!.id);
    if (!patient) return res.status(422).json({ message: "Sin expediente vinculado." });
  } else {
    patient = store.patients.find((p) => p.id === req.body.patient_id);
    if (!patient || patient.doctor_id !== req.user!.id)
      return res.status(422).json({ message: "patient_id inválido o sin acceso." });
  }
  const patientId = patient.id;

  const study: Study = {
    id: randomUUID(), patient_id: patientId,
    image_url: `/uploads/${randomUUID()}.jpg`, status: "procesando",
    created_at: new Date().toISOString(), prediction: null, validation: null,
  };
  store.studies.push(study);

  // Llamada al microservicio de IA
  const result = await predictEcg(req.file.buffer, req.file.originalname || "ecg.jpg",
    req.file.mimetype || "image/jpeg");
  if (result.ok) {
    study.prediction = result.prediction;
    study.status = "prediagnosticado";
    patient.last_result = result.prediction.predicted_class;
    patient.last_study_at = study.created_at;
  } else {
    study.status = "no_procesado";
    store.log(req.user!.email, `ia_error:${result.error}`, `study:${study.id}`);
  }
  store.log(req.user!.email, "study_created", `study:${study.id}`);
  res.status(201).json(study);
});

// GET /studies/:id — detalle con predicción y validación (médico o paciente dueño).
studiesRouter.get("/studies/:id", requireAuth, (req, res) => {
  const s = store.studies.find((x) => x.id === req.params.id);
  if (!s) return res.status(404).json({ message: "Estudio no encontrado." });
  const patient = store.patients.find((p) => p.id === s.patient_id);
  const isDoctor = req.user!.role === "doctor" && patient?.doctor_id === req.user!.id;
  const isOwner = req.user!.role === "patient" && patient?.user_id === req.user!.id;
  if (!isDoctor && !isOwner)
    return res.status(403).json({ message: "Sin acceso a este estudio." });
  res.json(s);
});

const validateSchema = z.object({
  action: z.enum(["authorize", "deny", "correct"]),
  corrected_class: z.enum(["MI", "HB", "PMI", "Normal"]).optional(),
  note: z.string().optional(),
});

// POST /studies/:id/validate — decisión clínica (HITL) + bitácora.
studiesRouter.post("/studies/:id/validate", requireAuth, requireDoctor, (req, res) => {
  const s = store.studies.find((x) => x.id === req.params.id);
  if (!s) return res.status(404).json({ message: "Estudio no encontrado." });
  const patient = store.patients.find((p) => p.id === s.patient_id);
  if (patient?.doctor_id !== req.user!.id)
    return res.status(403).json({ message: "Sin acceso a este estudio." });

  const parsed = validateSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });
  const { action, corrected_class, note } = parsed.data;
  if (action === "correct" && !corrected_class)
    return res.status(422).json({ message: "corrected_class es requerido al corregir." });

  const predicted = s.prediction?.predicted_class ?? "Normal";
  const finalClass: EcgClass =
    action === "correct" ? corrected_class! :
    action === "deny" ? "Normal" : predicted;

  const validation: Validation = {
    id: randomUUID(), doctor_id: req.user!.id, action,
    final_class: finalClass, note, validated_at: new Date().toISOString(),
  };
  s.validation = validation;
  s.status = "validado";
  store.log(req.user!.email, `validate:${action}`, `study:${s.id}`);
  res.json(validation);
});
