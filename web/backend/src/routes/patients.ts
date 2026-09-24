import { Router, type Request, type Response } from "express";
import multer from "multer";
import { randomUUID } from "node:crypto";
import { z } from "zod";
import { store } from "../store/index.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";
import { serializeStudy } from "../services/studies.js";
import { ageFrom, patientCard, patientDetail } from "../services/patients.js";
import { isValidDate, localDate } from "../services/schedule.js";
import { storage } from "../services/storage.js";
import { PHONE_RE, clearableText, safeFileName, sniffType } from "../services/validation.js";
import { signResourceToken, verifyResourceToken } from "../auth/jwt.js";
import { newActivationCode, pendingPatientAccount } from "../services/mfa.js";
import { transferPatient } from "../services/transfer.js";
import type { AccountStatus, ClinicalNote, Patient, PatientFile, PatientUpdate } from "../types.js";

export const patientsRouter = Router();

const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: 15 * 1024 * 1024 } });
const FILE_TYPES = ["application/pdf", "image/jpeg", "image/png", "image/webp"];

/** Carga el paciente de la URL y comprueba que pertenece al médico autenticado. */
async function ownPatient(req: Request, res: Response): Promise<Patient | undefined> {
  const p = await store.findPatient(req.params.id);
  if (!p) {
    res.status(404).json({ message: "Paciente no encontrado." });
    return undefined;
  }
  if (!(await store.canAccessPatient(p.id, req.user!.id))) {
    res.status(403).json({ message: "Sin acceso a este paciente." });
    return undefined;
  }
  return p;
}

/** Estado de la cuenta de la app móvil del paciente. */
async function accountOf(p: Patient): Promise<{ account_status: AccountStatus; activation_expires_at?: string | null }> {
  const user = p.user_id ? await store.findUserById(p.user_id) : undefined;
  if (!user) return { account_status: "sin_cuenta" };
  if (user.passwordHash === "") return { account_status: "pendiente", activation_expires_at: user.activationExpiresAt };
  return { account_status: "activa" };
}

patientsRouter.get("/patients", requireAuth, requireDoctor, async (req, res) => {
  const search = String(req.query.search ?? "").toLowerCase();
  const page = Number(req.query.page ?? 1);
  const perPage = Math.min(200, Math.max(1, Number(req.query.per_page ?? 20)));
  let list = await store.patientsOf(req.user!.id);
  if (search) {
    list = list.filter((p) =>
      p.full_name.toLowerCase().includes(search) ||
      p.record_number.toLowerCase().includes(search));
  }
  const total = list.length;
  const start = (page - 1) * perPage;
  // Para la lista de pacientes: qué tiene pendiente cada uno (estudios sin
  // validar, mensajes sin leer) y si ya usa la app.
  const data = await Promise.all(list.slice(start, start + perPage).map(async (p) => {
    const [studies, msgs] = await Promise.all([store.studiesOf(p.id), store.messagesOf(p.id)]);
    return {
      ...patientCard(p),
      has_app: !!p.user_id,
      pending_studies: studies.filter((s) => s.status === "prediagnosticado" || s.status === "no_procesado").length,
      unread_messages: msgs.filter((m) => m.sender_role === "patient" && !m.read_at).length,
    };
  }));
  res.json({ data, page, per_page: perPage, total });
});

patientsRouter.get("/patients/:id", requireAuth, requireDoctor, async (req, res) => {
  const p = await ownPatient(req, res);
  if (!p) return;
  const studies = await store.studiesOf(p.id);
  res.json({
    ...patientDetail(p),
    ...(await accountOf(p)),
    doctors: await store.doctorsOfPatient(p.id),
    studies: studies.map((s) => {
      const view = serializeStudy(s);
      return {
        id: view.id, patient_id: view.patient_id, image_url: view.image_url,
        status: view.status, created_at: view.created_at,
        predicted_class: s.prediction?.predicted_class ?? null,
        final_class: s.validation?.final_class ?? null,
      };
    }),
  });
});

// ---------------------------------------------------------------------------
// PUT /patients/:id — edición de datos del paciente.
// El número de expediente no es editable: identifica al paciente.
// ---------------------------------------------------------------------------
const birthDate = z.string({ required_error: "La fecha de nacimiento es obligatoria." })
  .min(1, "La fecha de nacimiento es obligatoria.")
  .refine(isValidDate, "Fecha inválida (AAAA-MM-DD).")
  .refine((d) => d <= localDate(new Date()), "La fecha de nacimiento no puede ser futura.")
  .refine((d) => ageFrom(d) < 130, "La fecha de nacimiento está fuera de rango.");

const listOfText = z.array(z.string().trim().min(1).max(120)).max(30);

// CURP: 4 letras, fecha AAMMDD, sexo H/M, 5 letras (entidad y consonantes), homoclave y dígito.
const CURP_RE = /^[A-Z]{4}\d{6}[HMX][A-Z]{5}[A-Z0-9]\d$/;
export const BLOOD_TYPES = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"] as const;
export const MARITAL_STATUSES = ["Soltero(a)", "Casado(a)", "Unión libre", "Divorciado(a)", "Viudo(a)"] as const;

/** Lista cerrada opcional: "" se guarda como null. */
const clearableEnum = <T extends readonly [string, ...string[]]>(values: T, message: string) =>
  z.union([z.enum(values, { errorMap: () => ({ message }) }), z.literal("")]).nullable().optional()
    .transform((v) => (v === "" ? null : v));

// Ficha de identificación y datos clínicos básicos, comunes al alta y a la edición.
const recordFields = {
  emergency_contact_name: clearableText(z.string().trim().max(120)),
  emergency_contact_relationship: clearableText(z.string().trim().max(60)),
  emergency_contact_phone: clearableText(z.string().trim().regex(PHONE_RE, "Teléfono de emergencia inválido.")),
  curp: clearableText(z.string().trim().toUpperCase().regex(CURP_RE, "CURP inválida: son 18 caracteres.")),
  blood_type: clearableEnum(BLOOD_TYPES, "Tipo de sangre inválido."),
  address: clearableText(z.string().trim().max(250)),
  occupation: clearableText(z.string().trim().max(80)),
  marital_status: clearableEnum(MARITAL_STATUSES, "Estado civil inválido."),
  weight_kg: z.number({ invalid_type_error: "Peso inválido." }).positive("Peso inválido.").max(499, "Peso inválido.")
    .nullable().optional(),
  height_cm: z.number({ invalid_type_error: "Talla inválida." }).int("La talla va en centímetros enteros.")
    .min(21, "Talla inválida.").max(259, "Talla inválida.").nullable().optional(),
  background: listOfText.optional(),
  family_history: listOfText.optional(),
  allergies: listOfText.optional(),
  current_medications: listOfText.optional(),
};

const patientUpdateSchema = z.object({
  full_name: z.string().trim().min(3, "El nombre es demasiado corto.").max(120).optional(),
  sex: z.enum(["M", "F"]).optional(),
  birth_date: z.union([birthDate, z.literal("")]).nullable().optional()
    .transform((v) => (v === "" ? null : v)),
  phone: clearableText(z.string().trim().regex(PHONE_RE, "Teléfono inválido.")),
  email: clearableText(z.string().trim().toLowerCase().email("Correo inválido.").max(120)),
  ...recordFields,
}).strict();

// ---------------------------------------------------------------------------
// POST /patients — alta de paciente por su médico.
// El correo es obligatorio: con él se crea la cuenta de la app móvil, pendiente
// de activar. La respuesta incluye el código de activación UNA sola vez (sólo se
// guarda su hash); el médico se lo entrega al paciente.
// ---------------------------------------------------------------------------
const patientCreateSchema = z.object({
  full_name: z.string({ required_error: "Escribe el nombre completo." }).trim()
    .min(3, "Escribe el nombre completo.").max(120),
  sex: z.enum(["M", "F"], { errorMap: () => ({ message: "Selecciona el sexo." }) }),
  birth_date: birthDate,
  email: z.string({ required_error: "El correo es obligatorio." }).trim().toLowerCase()
    .min(1, "El correo es obligatorio.").email("Correo inválido.").max(120),
  phone: z.string({ required_error: "El teléfono es obligatorio." }).trim()
    .min(1, "El teléfono es obligatorio.").regex(PHONE_RE, "Teléfono inválido."),
  ...recordFields,
}).strict();

patientsRouter.post("/patients", requireAuth, requireDoctor, async (req, res) => {
  const parsed = patientCreateSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Revisa los datos marcados.", errors: parsed.error.flatten().fieldErrors });
  const d = parsed.data;

  const emailTaken = { message: "Ya existe una cuenta con ese correo.", errors: { email: ["Ya existe una cuenta con ese correo."] } };
  if (await store.findUserByEmail(d.email)) return res.status(409).json(emailTaken);

  const activation = newActivationCode();
  const patient: Omit<Patient, "record_number"> = {
    id: randomUUID(), doctor_id: req.user!.id,
    full_name: d.full_name, sex: d.sex, birth_date: d.birth_date, age: ageFrom(d.birth_date),
    phone: d.phone, email: d.email,
    emergency_contact_name: d.emergency_contact_name ?? null,
    emergency_contact_relationship: d.emergency_contact_relationship ?? null,
    emergency_contact_phone: d.emergency_contact_phone ?? null,
    curp: d.curp ?? null, blood_type: d.blood_type ?? null, address: d.address ?? null,
    occupation: d.occupation ?? null, marital_status: d.marital_status ?? null,
    weight_kg: d.weight_kg ?? null, height_cm: d.height_cm ?? null,
    background: d.background ?? [], family_history: d.family_history ?? [],
    allergies: d.allergies ?? [], current_medications: d.current_medications ?? [],
    last_study_at: null,
  };

  let created: Patient;
  try {
    created = await store.createPatient(patient, pendingPatientAccount(d.full_name, d.email, activation));
  } catch (e) {
    // Otra alta con el mismo correo ganó la carrera (índice único de users.email).
    if ((e as { code?: string }).code === "23505") return res.status(409).json(emailTaken);
    throw e;
  }
  await store.log(req.user!.email, "patient_created", `patient:${created.id}`);
  res.status(201).json({
    ...patientDetail(created),
    account_status: "pendiente",
    activation: { code: activation.code, expires_at: activation.expiresAt },
  });
});

// POST /patients/:id/activation-code — nuevo código (el anterior deja de servir).
// Si el paciente aún no tenía cuenta, se crea con el correo de su expediente.
patientsRouter.post("/patients/:id/activation-code", requireAuth, requireDoctor, async (req, res) => {
  const p = await ownPatient(req, res);
  if (!p) return;
  const activation = newActivationCode();

  if (p.user_id) {
    const user = await store.findUserById(p.user_id);
    if (!user || user.passwordHash !== "")
      return res.status(409).json({ message: "El paciente ya activó su cuenta de la app." });
    await store.setActivationCode(user.id, activation.hash, activation.expiresAt);
  } else {
    if (!p.email)
      return res.status(422).json({ message: "Registra primero el correo del paciente en «Datos del paciente»." });
    if (await store.findUserByEmail(p.email))
      return res.status(409).json({ message: "Ese correo ya pertenece a otra cuenta." });
    await store.linkPatientAccount(p.id, pendingPatientAccount(p.full_name, p.email, activation));
  }

  await store.log(req.user!.email, "activation_code_issued", `patient:${p.id}`);
  res.json({
    account_status: "pendiente",
    activation_expires_at: activation.expiresAt,
    activation: { code: activation.code, expires_at: activation.expiresAt },
  });
});

patientsRouter.put("/patients/:id", requireAuth, requireDoctor, async (req, res) => {
  const p = await ownPatient(req, res);
  if (!p) return;
  const parsed = patientUpdateSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });

  const patch: PatientUpdate = { ...parsed.data };
  // La edad guardada se mantiene al día para quien lea la columna directamente.
  if (patch.birth_date) patch.age = ageFrom(patch.birth_date);

  const updated = await store.updatePatient(p.id, patch);
  await store.log(req.user!.email, "patient_updated", `patient:${p.id}`);
  res.json(patientDetail(updated!));
});

// ---------------------------------------------------------------------------
// Transferencia a otro médico titular. Sólo la hace el titular actual: un médico
// con acceso compartido puede consultar el expediente, no decidir quién lo lleva.
// ---------------------------------------------------------------------------

// Médicos registrados y activos, para elegir a quién transferir.
patientsRouter.get("/doctors/directory", requireAuth, requireDoctor, async (req, res) => {
  const list = (await store.listDoctors()).filter((d) => d.active && d.id !== req.user!.id);
  res.json(list.map((d) => ({ id: d.id, full_name: d.full_name, specialty: d.specialty })));
});

const transferSchema = z.object({
  to_doctor_id: z.string({ required_error: "Elige al médico." }).min(1, "Elige al médico."),
  keep_access: z.boolean().default(true),
  reason: z.string().trim().max(300).optional(),
}).strict();

patientsRouter.post("/patients/:id/transfer", requireAuth, requireDoctor, async (req, res) => {
  const p = await ownPatient(req, res);
  if (!p) return;
  if (p.doctor_id !== req.user!.id)
    return res.status(403).json({ message: "Sólo el médico titular puede transferir al paciente." });
  const parsed = transferSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });
  const { to_doctor_id, keep_access, reason } = parsed.data;
  const to = await store.findUserById(to_doctor_id);
  if (!to || to.role !== "doctor" || to.active === false)
    return res.status(422).json({ message: "Ese médico no existe o está desactivado.",
      errors: { to_doctor_id: ["Elige un médico registrado y activo."] } });
  if (to.id === req.user!.id)
    return res.status(422).json({ message: "Ya eres el médico titular.", errors: { to_doctor_id: ["Elige a otro médico."] } });

  await transferPatient(p, to.id, { keepAccess: keep_access, byName: req.user!.full_name, reason: reason || undefined });
  await store.log(req.user!.email, keep_access ? "patient_transferred" : "patient_transferred_no_access",
    `patient:${p.id}->user:${to.id}`);
  res.json({ doctors: await store.doctorsOfPatient(p.id), still_has_access: keep_access });
});

// ---------------------------------------------------------------------------
// Notas clínicas: sólo el médico tratante. Autor, fecha y hora las pone el
// servidor; las notas no se editan ni se borran (trazabilidad del expediente).
// ---------------------------------------------------------------------------
const noteSchema = z.object({
  body: z.string().trim().min(1, "La nota está vacía.").max(5000, "La nota supera 5000 caracteres."),
});

patientsRouter.get("/patients/:id/notes", requireAuth, requireDoctor, async (req, res) => {
  const p = await ownPatient(req, res);
  if (!p) return;
  res.json(await store.notesOf(p.id));
});

patientsRouter.post("/patients/:id/notes", requireAuth, requireDoctor, async (req, res) => {
  const p = await ownPatient(req, res);
  if (!p) return;
  const parsed = noteSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Nota inválida.", errors: parsed.error.flatten().fieldErrors });

  const note: ClinicalNote = {
    id: randomUUID(), patient_id: p.id, doctor_id: req.user!.id,
    body: parsed.data.body, created_at: new Date().toISOString(),
  };
  await store.createNote(note);
  await store.log(req.user!.email, "note_created", `patient:${p.id}`);
  res.status(201).json({ ...note, doctor_name: req.user!.full_name });
});

// ---------------------------------------------------------------------------
// Archivos del expediente (PDF e imágenes). Se descargan con enlace firmado.
// ---------------------------------------------------------------------------
const fileView = (f: PatientFile) => ({
  id: f.id, patient_id: f.patient_id, file_name: f.file_name,
  content_type: f.content_type, size_bytes: f.size_bytes, description: f.description,
  uploaded_by_name: f.uploaded_by_name ?? null, created_at: f.created_at,
  download_url: `/api/patients/${f.patient_id}/files/${f.id}/download?t=${signResourceToken("file", f.id)}`,
});

patientsRouter.get("/patients/:id/files", requireAuth, requireDoctor, async (req, res) => {
  const p = await ownPatient(req, res);
  if (!p) return;
  res.json((await store.filesOf(p.id)).map(fileView));
});

patientsRouter.post("/patients/:id/files", requireAuth, requireDoctor, upload.single("file"), async (req, res) => {
  const p = await ownPatient(req, res);
  if (!p) return;
  if (!req.file) return res.status(422).json({ message: "Falta el archivo (campo 'file')." });

  const type = sniffType(req.file.buffer);
  if (!type || !FILE_TYPES.includes(type))
    return res.status(415).json({ message: "Sólo se admiten PDF, JPG, PNG o WebP." });

  const description = String(req.body.description ?? "").trim().slice(0, 300) || null;
  const key = await storage.save("files", req.file.buffer, type);
  const file: PatientFile = {
    id: randomUUID(), patient_id: p.id, uploaded_by: req.user!.id,
    file_name: safeFileName(req.file.originalname), content_type: type,
    size_bytes: req.file.size, description, storage_key: key,
    created_at: new Date().toISOString(),
  };
  await store.createPatientFile(file);
  await store.log(req.user!.email, "file_uploaded", `patient:${p.id}`);
  res.status(201).json(fileView({ ...file, uploaded_by_name: req.user!.full_name }));
});

patientsRouter.get("/patients/:id/files/:fileId/download", async (req, res) => {
  if (verifyResourceToken(String(req.query.t ?? ""), "file") !== req.params.fileId)
    return res.status(401).json({ message: "Enlace de descarga inválido o expirado." });

  const file = await store.findPatientFile(req.params.fileId);
  if (!file || file.patient_id !== req.params.id)
    return res.status(404).json({ message: "Archivo no encontrado." });

  const object = await storage.read(file.storage_key);
  if (!object) return res.status(404).json({ message: "Archivo no encontrado." });

  res.setHeader("Content-Type", file.content_type);
  res.setHeader("Content-Disposition", `inline; filename*=UTF-8''${encodeURIComponent(file.file_name)}`);
  res.setHeader("Cache-Control", "private, max-age=300");
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.send(object.buffer);
});
