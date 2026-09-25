import { Router } from "express";
import { z } from "zod";
import { store } from "../store/index.js";
import { requireAuth } from "../middleware/auth.js";
import { PHONE_RE, clearableText } from "../services/validation.js";
import { doctorIdsOf, notify } from "../services/notify.js";
import { patientStudyView } from "../services/studies.js";
import { patientDetail } from "../services/patients.js";
import { withDetails } from "../services/prescriptions.js";

export const meRouter = Router();

// Expediente resumido del paciente autenticado (para la app móvil).
meRouter.get("/me/profile", requireAuth, async (req, res) => {
  const p = await store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });
  res.json(patientDetail(p));
});

// ---------------------------------------------------------------------------
// PUT /me/profile — lo que el paciente puede corregir desde la app: cómo
// localizarlo, a quién llamar en una emergencia y sus alergias. Lo demás (nombre,
// fecha de nacimiento, CURP, antecedentes) lo mantiene su médico. Un cambio de
// alergias le llega al médico en su campana: es un dato que cambia una receta.
// ---------------------------------------------------------------------------
const selfUpdateSchema = z.object({
  phone: clearableText(z.string().trim().regex(PHONE_RE, "Teléfono inválido.")),
  emergency_contact_name: clearableText(z.string().trim().max(120)),
  emergency_contact_relationship: clearableText(z.string().trim().max(60)),
  emergency_contact_phone: clearableText(z.string().trim().regex(PHONE_RE, "Teléfono de emergencia inválido.")),
  allergies: z.array(z.string().trim().min(1).max(120)).max(30).optional(),
}).strict();

meRouter.put("/me/profile", requireAuth, async (req, res) => {
  const p = await store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });
  const parsed = selfUpdateSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });

  const before = p.allergies.join("|").toLowerCase();
  const updated = await store.updatePatient(p.id, parsed.data);
  await store.log(req.user!.email, "patient_self_updated", `patient:${p.id}`);
  const allergiesChanged = parsed.data.allergies !== undefined
    && parsed.data.allergies.join("|").toLowerCase() !== before;
  await notify(await doctorIdsOf(p.id), "patient_updated",
    allergiesChanged ? "Alergias actualizadas por el paciente" : "Datos actualizados por el paciente",
    allergiesChanged
      ? `${p.full_name} ahora reporta: ${parsed.data.allergies!.join(", ") || "sin alergias"}.`
      : `${p.full_name} actualizó sus datos de contacto.`,
    `/pacientes/${p.id}?tab=datos`);
  res.json(patientDetail(updated!));
});

// Estudios del paciente autenticado (con predicción).
meRouter.get("/me/studies", requireAuth, async (req, res) => {
  const p = await store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });
  const list = await store.studiesOf(p.id);
  // Sin el prediagnóstico de la IA: el paciente ve el resultado cuando su médico valida.
  res.json(list.map(patientStudyView));
});

// Recetas del paciente autenticado.
meRouter.get("/me/prescriptions", requireAuth, async (req, res) => {
  const p = await store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });
  res.json(await withDetails(await store.prescriptionsOf(p.id)));
});
