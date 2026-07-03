import { Router } from "express";
import { randomUUID } from "node:crypto";
import { z } from "zod";
import { store } from "../store/memory.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";
import { verifyPassword } from "../auth/password.js";
import type { Prescription } from "../types.js";

export const prescriptionsRouter = Router();

const itemSchema = z.object({
  medication_key: z.string(),
  dose: z.string(),
  frequency: z.string(),
  route: z.string(),
  duration: z.string(),
});
const prescriptionSchema = z.object({
  patient_id: z.string(),
  study_id: z.string().nullable().optional(),
  general_instructions: z.string().optional(),
  diet_recommendations: z.string().optional(),
  items: z.array(itemSchema).min(1),
});

// POST /prescriptions — receta estructurada (borrador). NOM-024: solo claves del catálogo.
prescriptionsRouter.post("/prescriptions", requireAuth, requireDoctor, (req, res) => {
  const parsed = prescriptionSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Receta inválida.", errors: parsed.error.flatten().fieldErrors });
  const data = parsed.data;
  const patient = store.patients.find((p) => p.id === data.patient_id);
  if (!patient || patient.doctor_id !== req.user!.id)
    return res.status(422).json({ message: "patient_id inválido o sin acceso." });

  // Validar que cada fármaco exista en el Cuadro Básico (no texto libre).
  const invalid = data.items.filter((it) => !store.medications.some((m) => m.key === it.medication_key));
  if (invalid.length)
    return res.status(422).json({ message: "Claves de medicamento no válidas.",
      errors: { items: invalid.map((i) => `Clave desconocida: ${i.medication_key}`) } });

  const rx: Prescription = {
    id: randomUUID(), doctor_id: req.user!.id, patient_id: data.patient_id,
    study_id: data.study_id ?? null, general_instructions: data.general_instructions,
    diet_recommendations: data.diet_recommendations, items: data.items,
    status: "draft", signed_at: null, created_at: new Date().toISOString(),
  };
  store.prescriptions.push(rx);
  store.log(req.user!.email, "prescription_created", `rx:${rx.id}`);
  res.status(201).json(rx);
});

// POST /prescriptions/:id/sign — firma electrónica simple (segunda contraseña). NOM-024.
prescriptionsRouter.post("/prescriptions/:id/sign", requireAuth, requireDoctor, (req, res) => {
  const rx = store.prescriptions.find((r) => r.id === req.params.id);
  if (!rx) return res.status(404).json({ message: "Receta no encontrada." });
  if (rx.doctor_id !== req.user!.id)
    return res.status(403).json({ message: "Sin acceso a esta receta." });
  const pass = req.body?.signature_password;
  if (!pass || !verifyPassword(pass, req.user!.signatureHash)) {
    store.log(req.user!.email, "sign_failed", `rx:${rx.id}`);
    return res.status(401).json({ message: "Contraseña de firma incorrecta." });
  }
  rx.status = "signed";
  rx.signed_at = new Date().toISOString();
  store.log(req.user!.email, "prescription_signed", `rx:${rx.id}`);
  res.json(rx);
});

// GET /patients/:id/prescriptions
prescriptionsRouter.get("/patients/:id/prescriptions", requireAuth, requireDoctor, (req, res) => {
  const patient = store.patients.find((p) => p.id === req.params.id);
  if (!patient || patient.doctor_id !== req.user!.id)
    return res.status(403).json({ message: "Sin acceso." });
  res.json(store.prescriptions.filter((r) => r.patient_id === req.params.id));
});
