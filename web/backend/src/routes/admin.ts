// Panel de administración: alta y edición de médicos, y reparto de pacientes.
//
// Sólo la cuenta con rol «admin», que entra con contraseña y autenticador igual que
// un médico. Cada cambio queda en la bitácora con el correo del administrador.
import { Router } from "express";
import { randomUUID } from "node:crypto";
import { z } from "zod";
import { store } from "../store/index.js";
import { hashPassword } from "../auth/password.js";
import { requireAdmin, requireAuth } from "../middleware/auth.js";
import { patientCard } from "../services/patients.js";
import { transferPatient } from "../services/transfer.js";
import { serializeStudy } from "../services/studies.js";

export const adminRouter = Router();
adminRouter.use("/admin", requireAuth, requireAdmin);

const invalid = (res: any, error: z.ZodError) =>
  res.status(422).json({ message: "Datos inválidos.", errors: error.flatten().fieldErrors });

const password = z.string().min(10, "Mínimo 10 caracteres.")
  .regex(/[A-Za-z]/, "Debe incluir letras.").regex(/\d/, "Debe incluir números.");

async function doctorOr404(id: string, res: any) {
  const u = await store.findUserById(id);
  if (!u || u.role !== "doctor") {
    res.status(404).json({ message: "Médico no encontrado." });
    return undefined;
  }
  return u;
}

// ---- médicos --------------------------------------------------------------
adminRouter.get("/admin/doctors", async (_req, res) => {
  res.json(await store.listDoctors());
});

const newDoctorSchema = z.object({
  full_name: z.string().trim().min(3).max(120),
  email: z.string().trim().email(),
  password,
  signature_password: password,
  specialty: z.string().trim().max(80).optional(),
  license_number: z.string().trim().max(30).optional(),
  phone: z.string().trim().max(30).optional(),
});

adminRouter.post("/admin/doctors", async (req, res) => {
  const parsed = newDoctorSchema.safeParse(req.body);
  if (!parsed.success) return invalid(res, parsed.error);
  const d = parsed.data;
  if (d.password === d.signature_password)
    return res.status(422).json({ message: "Datos inválidos.",
      errors: { signature_password: ["Debe ser distinta de la contraseña de acceso."] } });
  if (await store.findUserByEmail(d.email))
    return res.status(409).json({ message: "Ya existe una cuenta con ese correo." });

  const id = randomUUID();
  await store.createUser({
    id, role: "doctor", full_name: d.full_name, email: d.email,
    passwordHash: hashPassword(d.password), signatureHash: hashPassword(d.signature_password),
    totpSecret: null, totpLastStep: null, activationCodeHash: null, activationExpiresAt: null, active: true,
  });
  await store.updateDoctorProfile(id, {
    specialty: d.specialty || null, license_number: d.license_number || null, phone: d.phone || null,
  });
  await store.log(req.user!.email, "admin_doctor_created", `user:${id}`);
  const created = (await store.listDoctors()).find((x) => x.id === id);
  res.status(201).json(created);
});

const updateDoctorSchema = z.object({
  full_name: z.string().trim().min(3).max(120).optional(),
  email: z.string().trim().email().optional(),
  specialty: z.string().trim().max(80).nullable().optional(),
  license_number: z.string().trim().max(30).nullable().optional(),
  phone: z.string().trim().max(30).nullable().optional(),
  active: z.boolean().optional(),
});

adminRouter.put("/admin/doctors/:id", async (req, res) => {
  const u = await doctorOr404(req.params.id, res);
  if (!u) return;
  const parsed = updateDoctorSchema.safeParse(req.body);
  if (!parsed.success) return invalid(res, parsed.error);
  const { active, ...profile } = parsed.data;
  if (profile.email && profile.email.toLowerCase() !== u.email.toLowerCase()
      && await store.findUserByEmail(profile.email))
    return res.status(409).json({ message: "Ese correo ya pertenece a otra cuenta." });
  await store.updateDoctorProfile(u.id, profile);
  if (active !== undefined) await store.setUserActive(u.id, active);
  await store.log(req.user!.email, active === false ? "admin_doctor_disabled" : "admin_doctor_updated", `user:${u.id}`);
  res.json((await store.listDoctors()).find((x) => x.id === u.id));
});

adminRouter.post("/admin/doctors/:id/password", async (req, res) => {
  const u = await doctorOr404(req.params.id, res);
  if (!u) return;
  const parsed = z.object({ password: password.optional(), signature_password: password.optional() })
    .refine((b) => b.password || b.signature_password, "Indica al menos una contraseña.")
    .safeParse(req.body);
  if (!parsed.success) return invalid(res, parsed.error);
  if (parsed.data.password) await store.setUserPassword(u.id, hashPassword(parsed.data.password));
  if (parsed.data.signature_password) await store.setSignaturePassword(u.id, hashPassword(parsed.data.signature_password));
  await store.log(req.user!.email, "admin_doctor_password", `user:${u.id}`);
  res.json({ ok: true });
});

// Autenticador perdido: el médico lo vuelve a configurar en su siguiente acceso.
adminRouter.post("/admin/doctors/:id/reset-authenticator", async (req, res) => {
  const u = await doctorOr404(req.params.id, res);
  if (!u) return;
  await store.resetTotp(u.id);
  await store.log(req.user!.email, "admin_doctor_mfa_reset", `user:${u.id}`);
  res.json({ ok: true });
});

// Pasa todos los pacientes de los que el médico es principal a otro médico.
adminRouter.post("/admin/doctors/:id/transfer", async (req, res) => {
  const from = await doctorOr404(req.params.id, res);
  if (!from) return;
  const parsed = z.object({ to_doctor_id: z.string(), keep_access: z.boolean().default(true) }).safeParse(req.body);
  if (!parsed.success) return invalid(res, parsed.error);
  const to = await doctorOr404(parsed.data.to_doctor_id, res);
  if (!to) return;
  if (to.id === from.id) return res.status(422).json({ message: "Elige un médico distinto." });

  const patients = (await store.allPatients()).filter((p) => p.doctor_id === from.id);
  for (const p of patients)
    await transferPatient(p, to.id, { keepAccess: parsed.data.keep_access, byName: "El administrador" });
  await store.log(req.user!.email, `admin_transfer:${patients.length}`, `user:${from.id}->user:${to.id}`);
  res.json({ transferred: patients.length });
});

// ---- pacientes ------------------------------------------------------------
adminRouter.get("/admin/patients", async (_req, res) => {
  const list = await store.allPatients();
  res.json(await Promise.all(list.map(async (p) => ({
    ...patientCard(p), doctors: await store.doctorsOfPatient(p.id),
  }))));
});

async function patientOr404(id: string, res: any) {
  const p = await store.findPatient(id);
  if (!p) res.status(404).json({ message: "Paciente no encontrado." });
  return p;
}

adminRouter.post("/admin/patients/:id/doctors", async (req, res) => {
  const p = await patientOr404(req.params.id, res);
  if (!p) return;
  const parsed = z.object({ doctor_id: z.string(), principal: z.boolean().default(false) }).safeParse(req.body);
  if (!parsed.success) return invalid(res, parsed.error);
  const d = await doctorOr404(parsed.data.doctor_id, res);
  if (!d) return;
  if (parsed.data.principal) await transferPatient(p, d.id, { keepAccess: true, byName: "El administrador" });
  else await store.sharePatient(p.id, d.id);
  await store.log(req.user!.email, parsed.data.principal ? "admin_patient_principal" : "admin_patient_shared",
    `patient:${p.id}->user:${d.id}`);
  res.json(await store.doctorsOfPatient(p.id));
});

adminRouter.delete("/admin/patients/:id/doctors/:doctorId", async (req, res) => {
  const p = await patientOr404(req.params.id, res);
  if (!p) return;
  if (!(await store.unsharePatient(p.id, req.params.doctorId)))
    return res.status(422).json({ message: "No se puede quitar al médico principal. Asigna otro principal primero." });
  await store.log(req.user!.email, "admin_patient_unshared", `patient:${p.id}->user:${req.params.doctorId}`);
  res.json(await store.doctorsOfPatient(p.id));
});

// ---- estudios sin validar -------------------------------------------------
// Para revisar fotos reportadas y quitar las que no debieron subirse (el borrado
// es DELETE /studies/:id). Sin las señales: la lista sólo muestra la foto.
adminRouter.get("/admin/studies", async (_req, res) => {
  const studies = await store.pendingStudies(100);
  const patients = new Map<string, Awaited<ReturnType<typeof store.findPatient>>>();
  for (const s of studies)
    if (!patients.has(s.patient_id)) patients.set(s.patient_id, await store.findPatient(s.patient_id));
  res.json(studies.map((s) => {
    const { prediction, ...rest } = serializeStudy(s);
    const p = patients.get(s.patient_id);
    return {
      ...rest,
      predicted_class: prediction?.predicted_class ?? null,
      patient_name: p?.full_name ?? "—", record_number: p?.record_number ?? "",
    };
  }));
});

adminRouter.get("/admin/audit", async (req, res) => {
  const limit = Math.min(200, Number(req.query.limit ?? 50));
  res.json(await store.auditEntries(limit));
});
