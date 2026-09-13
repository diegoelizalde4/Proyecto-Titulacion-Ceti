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
import type { ClinicalNote, Patient, PatientFile, PatientUpdate } from "../types.js";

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
  if (p.doctor_id !== req.user!.id) {
    res.status(403).json({ message: "Sin acceso a este paciente." });
    return undefined;
  }
  return p;
}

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
  const p = await ownPatient(req, res);
  if (!p) return;
  const studies = await store.studiesOf(p.id);
  res.json({
    ...patientDetail(p),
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
const birthDate = z.string()
  .refine(isValidDate, "Fecha inválida (AAAA-MM-DD).")
  .refine((d) => d <= localDate(new Date()), "La fecha de nacimiento no puede ser futura.")
  .refine((d) => ageFrom(d) < 130, "La fecha de nacimiento está fuera de rango.");

const listOfText = z.array(z.string().trim().min(1).max(120)).max(30);

const patientUpdateSchema = z.object({
  full_name: z.string().trim().min(3, "El nombre es demasiado corto.").max(120).optional(),
  sex: z.enum(["M", "F"]).optional(),
  birth_date: z.union([birthDate, z.literal("")]).nullable().optional()
    .transform((v) => (v === "" ? null : v)),
  phone: clearableText(z.string().trim().regex(PHONE_RE, "Teléfono inválido.")),
  email: clearableText(z.string().trim().toLowerCase().email("Correo inválido.").max(120)),
  emergency_contact_name: clearableText(z.string().trim().max(120)),
  emergency_contact_phone: clearableText(z.string().trim().regex(PHONE_RE, "Teléfono de emergencia inválido.")),
  background: listOfText.optional(),
  allergies: listOfText.optional(),
}).strict();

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
