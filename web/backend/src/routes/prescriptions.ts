import { Router } from "express";
import { randomUUID } from "node:crypto";
import { z } from "zod";
import { store } from "../store/index.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";
import { verifyPassword } from "../auth/password.js";
import { OTHER_MEDICATION_KEY, type Prescription } from "../types.js";
import { withDetails } from "../services/prescriptions.js";
import { notifyPatient } from "../services/notify.js";

export const prescriptionsRouter = Router();

const itemSchema = z.object({
  medication_key: z.string(),
  // Obligatorio sólo con medication_key = OTRO (medicamento fuera del cuadro básico).
  medication_name: z.string().trim().max(120).optional(),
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
prescriptionsRouter.post("/prescriptions", requireAuth, requireDoctor, async (req, res) => {
  const parsed = prescriptionSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Receta inválida.", errors: parsed.error.flatten().fieldErrors });
  const data = parsed.data;
  const patient = await store.findPatient(data.patient_id);
  if (!patient || !(await store.canAccessPatient(patient.id, req.user!.id)))
    return res.status(422).json({ message: "patient_id inválido o sin acceso." });

  // Validar que cada fármaco exista en el Cuadro Básico (no texto libre).
  const invalid: string[] = [];
  for (const it of data.items) {
    if (!(await store.hasMedication(it.medication_key)))
      invalid.push(`Clave desconocida: ${it.medication_key}`);
    else if (it.medication_key === OTHER_MEDICATION_KEY && (it.medication_name ?? "").length < 2)
      invalid.push("Escribe el nombre del medicamento que no está en el cuadro básico.");
  }
  if (invalid.length)
    return res.status(422).json({ message: "Claves de medicamento no válidas.", errors: { items: invalid } });

  const rx: Prescription = {
    id: randomUUID(), doctor_id: req.user!.id, patient_id: data.patient_id,
    study_id: data.study_id ?? null, general_instructions: data.general_instructions,
    diet_recommendations: data.diet_recommendations,
    items: data.items.map((it) => ({ ...it,
      medication_name: it.medication_key === OTHER_MEDICATION_KEY ? it.medication_name : undefined })),
    status: "draft", signed_at: null, created_at: new Date().toISOString(),
  };
  await store.createPrescription(rx);
  await store.log(req.user!.email, "prescription_created", `rx:${rx.id}`);
  res.status(201).json((await withDetails([rx]))[0]);
});

// POST /prescriptions/:id/sign — firma electrónica simple (segunda contraseña). NOM-024.
prescriptionsRouter.post("/prescriptions/:id/sign", requireAuth, requireDoctor, async (req, res) => {
  const rx = await store.findPrescription(req.params.id);
  if (!rx) return res.status(404).json({ message: "Receta no encontrada." });
  if (rx.doctor_id !== req.user!.id)
    return res.status(403).json({ message: "Sin acceso a esta receta." });
  const pass = req.body?.signature_password;
  if (!pass || !verifyPassword(pass, req.user!.signatureHash)) {
    await store.log(req.user!.email, "sign_failed", `rx:${rx.id}`);
    return res.status(401).json({ message: "Contraseña de firma incorrecta." });
  }
  const signedAt = new Date().toISOString();
  await store.markPrescriptionSigned(rx.id, signedAt);
  await store.log(req.user!.email, "prescription_signed", `rx:${rx.id}`);
  const patient = await store.findPatient(rx.patient_id);
  if (patient) await notifyPatient(patient, "prescription_signed", "Tienes una receta nueva",
    `${req.user!.full_name} firmó tu receta. Ábrela para ver tus medicamentos y programar alarmas.`,
    `app:prescription:${rx.id}`);
  res.json((await withDetails([{ ...rx, status: "signed", signed_at: signedAt }]))[0]);
});

// GET /patients/:id/prescriptions
prescriptionsRouter.get("/patients/:id/prescriptions", requireAuth, requireDoctor, async (req, res) => {
  const patient = await store.findPatient(req.params.id);
  if (!patient || !(await store.canAccessPatient(patient.id, req.user!.id)))
    return res.status(403).json({ message: "Sin acceso." });
  res.json(await withDetails(await store.prescriptionsOf(req.params.id)));
});
