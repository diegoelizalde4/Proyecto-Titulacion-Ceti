import { notify, doctorIdsOf } from "../services/notify.js";
import { verifyResourceToken } from "../auth/jwt.js";
import { Router } from "express";
import multer from "multer";
import { randomUUID } from "node:crypto";
import { z } from "zod";
import { store } from "../store/index.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";
import { predictEcg } from "../services/iaClient.js";
import { storage } from "../services/storage.js";
import { serializeStudy } from "../services/studies.js";
import { verifyImageToken } from "../auth/jwt.js";
import type { Study, Validation, EcgClass, Patient } from "../types.js";

export const studiesRouter = Router();
const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: 15 * 1024 * 1024 } });

const ALLOWED_TYPES = ["image/jpeg", "image/jpg", "image/png", "image/webp"];

// POST /studies — sube imagen, la almacena, orquesta la IA y persiste la predicción.
// Médico: requiere patient_id. Paciente: usa su propio expediente vinculado.
studiesRouter.post("/studies", requireAuth, upload.single("image"), async (req, res) => {
  if (!req.file) return res.status(422).json({ message: "Falta la imagen (campo 'image')." });

  const contentType = (req.file.mimetype || "image/jpeg").toLowerCase();
  if (!ALLOWED_TYPES.includes(contentType))
    return res.status(415).json({ message: "Formato de imagen no soportado." });

  let patient: Patient | undefined;
  if (req.user!.role === "patient") {
    patient = await store.patientByUser(req.user!.id);
    if (!patient) return res.status(422).json({ message: "Sin expediente vinculado." });
  } else {
    patient = await store.findPatient(String(req.body.patient_id ?? ""));
    if (!patient || !(await store.canAccessPatient(patient.id, req.user!.id)))
      return res.status(422).json({ message: "patient_id inválido o sin acceso." });
  }

  // La imagen se guarda ANTES de llamar a la IA: aunque la inferencia falle, el
  // trazado queda disponible para revisarlo y reintentar.
  const imageKey = await storage.save("ecg", req.file.buffer, contentType);

  const study: Study = {
    id: randomUUID(), patient_id: patient.id,
    image_url: "", image_key: imageKey, status: "procesando",
    created_at: new Date().toISOString(), prediction: null, validation: null,
  };
  await store.createStudy(study);

  // Llamada al microservicio de IA
  const result = await predictEcg(req.file.buffer, req.file.originalname || "ecg.jpg", contentType);
  if (result.ok) {
    // Las imágenes del procesamiento se guardan junto a la foto y se sirven firmadas.
    const visuals: Record<string, string> = {};
    for (const [name, b64] of Object.entries(result.visuals ?? {})) {
      if (!/^[a-z_]{1,20}$/.test(name) || typeof b64 !== "string") continue;
      try {
        visuals[name] = await storage.save("ecg", Buffer.from(b64, "base64"), "image/jpeg");
      } catch (e) {
        console.warn(`[studies] No se pudo guardar la imagen ${name}:`, e);
      }
    }
    result.prediction.visuals = visuals;
    study.prediction = result.prediction;
    study.status = "prediagnosticado";
    await store.setStudyPrediction(study.id, result.prediction, "prediagnosticado");
    await store.updatePatientLastResult(patient.id, result.prediction.predicted_class, study.created_at);
  } else {
    study.status = "no_procesado";
    await store.setStudyPrediction(study.id, null, "no_procesado");
    await store.log(req.user!.email, `ia_error:${result.error}`, `study:${study.id}`);
  }
  await store.log(req.user!.email, "study_created", `study:${study.id}`);
  if (req.user!.role === "patient") {
    const cls = study.prediction ? ` Prediagnóstico: ${study.prediction.predicted_class}.` : "";
    await notify(await doctorIdsOf(patient.id), "study_uploaded", "Nuevo estudio de ECG",
      `${patient.full_name} subió un electrocardiograma.${cls}`, `/estudios/${study.id}`);
  }
  res.status(201).json(serializeStudy(study));
});

// GET /studies/:id — detalle con predicción y validación (médico o paciente dueño).
studiesRouter.get("/studies/:id", requireAuth, async (req, res) => {
  const s = await store.findStudy(req.params.id);
  if (!s) return res.status(404).json({ message: "Estudio no encontrado." });
  const patient = await store.findPatient(s.patient_id);
  const isDoctor = req.user!.role === "doctor" && !!patient && await store.canAccessPatient(patient.id, req.user!.id);
  const isOwner = req.user!.role === "patient" && patient?.user_id === req.user!.id;
  if (!isDoctor && !isOwner)
    return res.status(403).json({ message: "Sin acceso a este estudio." });
  res.json(serializeStudy(s));
});

// GET /studies/:id/image?t=<token> — sirve la imagen del ECG.
//
// Acepta dos vías de autorización: la cabecera Authorization (clientes que la
// envían) o el token corto firmado que se entrega en image_url, porque una
// etiqueta <img> no puede enviar cabeceras. El token está ligado a un estudio
// concreto y caduca.
studiesRouter.get("/studies/:id/image", async (req, res) => {
  const studyId = req.params.id;
  const token = String(req.query.t ?? "");
  if (verifyImageToken(token) !== studyId)
    return res.status(401).json({ message: "Enlace de imagen inválido o expirado." });

  const study = await store.findStudy(studyId);
  if (!study?.image_key) return res.status(404).json({ message: "Imagen no encontrada." });

  const image = await storage.read(study.image_key);
  if (!image)
    return res.status(404).json({ message: "Imagen no encontrada. Las fotos de ECG se conservan 90 días." });

  res.setHeader("Content-Type", image.contentType);
  res.setHeader("Cache-Control", "private, max-age=300");
  res.send(image.buffer);
});

// GET /studies/:id/visuals/:name?t=<token> — imágenes del procesamiento del estudio.
studiesRouter.get("/studies/:id/visuals/:name", async (req, res) => {
  const { id, name } = req.params;
  if (verifyResourceToken(String(req.query.t ?? ""), "image") !== `${id}:${name}`)
    return res.status(401).json({ message: "Enlace de imagen inválido o expirado." });
  const study = await store.findStudy(id);
  const key = study?.prediction?.visuals?.[name];
  const image = key ? await storage.read(key) : undefined;
  if (!image) return res.status(404).json({ message: "Imagen no disponible." });
  res.setHeader("Content-Type", image.contentType);
  res.setHeader("Cache-Control", "private, max-age=300");
  res.send(image.buffer);
});

const validateSchema = z.object({
  action: z.enum(["authorize", "deny", "correct"]),
  // Una de las 4 clases del modelo o una categoría del catálogo (GET /categories).
  corrected_class: z.string().trim().min(1).max(60).optional(),
  note: z.string().optional(),
});

// POST /studies/:id/validate — decisión clínica (HITL) + bitácora.
studiesRouter.post("/studies/:id/validate", requireAuth, requireDoctor, async (req, res) => {
  const s = await store.findStudy(req.params.id);
  if (!s) return res.status(404).json({ message: "Estudio no encontrado." });
  const patient = await store.findPatient(s.patient_id);
  if (!patient || !(await store.canAccessPatient(patient.id, req.user!.id)))
    return res.status(403).json({ message: "Sin acceso a este estudio." });

  const parsed = validateSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });
  const { action, corrected_class, note } = parsed.data;
  if (action === "correct" && !corrected_class)
    return res.status(422).json({ message: "corrected_class es requerido al corregir." });
  if (action === "correct" && !(await store.categories()).some((c) => c.key === corrected_class))
    return res.status(422).json({ message: "La categoría no existe. Agrégala primero al catálogo." });

  const predicted = s.prediction?.predicted_class ?? "Normal";
  const finalClass: string =
    action === "correct" ? corrected_class! :
    action === "deny" ? "Normal" : predicted;

  const validation: Validation = {
    id: randomUUID(), doctor_id: req.user!.id, action,
    final_class: finalClass, note, validated_at: new Date().toISOString(),
  };
  await store.setStudyValidation(s.id, validation);
  await store.updatePatientLastResult(s.patient_id, finalClass, s.created_at);
  await store.log(req.user!.email, `validate:${action}`, `study:${s.id}`);
  res.json(validation);
});
