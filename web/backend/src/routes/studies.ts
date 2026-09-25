import { notify, notifyPatient, doctorIdsOf, dayLabel } from "../services/notify.js";
import { verifyResourceToken } from "../auth/jwt.js";
import { Router } from "express";
import multer from "multer";
import { randomUUID } from "node:crypto";
import { z } from "zod";
import { store } from "../store/index.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";
import { predictEcg, type IaError } from "../services/iaClient.js";
import { storage } from "../services/storage.js";
import { patientStudyView, serializeStudy } from "../services/studies.js";
import { alertIfUrgent } from "../services/alerts.js";
import { verifyImageToken } from "../auth/jwt.js";
import { ECG_LEADS, type Study, type Validation, type EcgClass, type Patient, type Prediction,
  type IaRejection } from "../types.js";

export const studiesRouter = Router();
const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: 15 * 1024 * 1024 } });

const ALLOWED_TYPES = ["image/jpeg", "image/jpg", "image/png", "image/webp"];

/**
 * Por qué la IA no leyó la foto, en palabras para el médico y el paciente. Si la
 * IA no estaba disponible (5xx), no se muestra el detalle técnico (URL, plazo).
 */
function iaRejection(result: IaError): IaRejection {
  return {
    code: result.error,
    reason: result.reason ?? null,
    message: result.status >= 500
      ? "La IA no estaba disponible cuando se subió la foto. Se puede volver a analizar más tarde."
      : result.message,
  };
}

/** Las imágenes del procesamiento se guardan junto a la foto y se sirven firmadas. */
async function saveVisuals(encoded: Record<string, string> | undefined): Promise<Record<string, string>> {
  const visuals: Record<string, string> = {};
  for (const [name, b64] of Object.entries(encoded ?? {})) {
    if (!/^[a-z_]{1,20}$/.test(name) || typeof b64 !== "string") continue;
    try {
      visuals[name] = await storage.save("ecg", Buffer.from(b64, "base64"), "image/jpeg");
    } catch (e) {
      console.warn(`[studies] No se pudo guardar la imagen ${name}:`, e);
    }
  }
  return visuals;
}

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
    result.prediction.visuals = await saveVisuals(result.visuals);
    study.prediction = result.prediction;
    study.status = "prediagnosticado";
    await store.setStudyPrediction(study.id, result.prediction, "prediagnosticado");
    await store.updatePatientLastResult(patient.id, result.prediction.predicted_class, study.created_at);
  } else {
    study.status = "no_procesado";
    study.ia_error = iaRejection(result);
    await store.setStudyPrediction(study.id, null, "no_procesado");
    await store.setStudyIaError(study.id, study.ia_error);
    await store.log(req.user!.email, `ia_error:${result.reason ?? result.error}`, `study:${study.id}`);
  }
  await store.log(req.user!.email, "study_created", `study:${study.id}`);
  // Riesgo alto: alerta urgente a los médicos (en vez del aviso normal) y al paciente.
  const urgent = await alertIfUrgent(study, patient, req.user!);
  if (req.user!.role === "patient" && !urgent) {
    const cls = study.prediction ? ` Prediagnóstico: ${study.prediction.predicted_class}.` : "";
    await notify(await doctorIdsOf(patient.id), "study_uploaded", "Nuevo estudio de ECG",
      `${patient.full_name} subió un electrocardiograma.${cls}`, `/estudios/${study.id}`);
  }
  res.status(201).json(req.user!.role === "patient" ? patientStudyView(study) : serializeStudy(study));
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
  // El paciente no recibe el prediagnóstico de la IA (services/studies.ts).
  res.json(isOwner ? patientStudyView(s) : serializeStudy(s));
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

// ---------------------------------------------------------------------------
// DELETE /studies/:id — quita un estudio que no debió subirse: una foto que no es
// un ECG, una imagen indebida tomada con la cámara, la foto equivocada o un
// duplicado. Lo hace el médico con acceso al paciente o el administrador.
// Un estudio validado ya forma parte del expediente clínico y no se borra.
// Se borran también la foto y las imágenes del procesamiento; en la bitácora
// queda quién lo quitó, de qué paciente y por qué.
// ---------------------------------------------------------------------------
export const DELETE_REASONS = ["foto_indebida", "no_es_ecg", "foto_equivocada", "duplicado"] as const;

studiesRouter.delete("/studies/:id", requireAuth, async (req, res) => {
  const role = req.user!.role;
  if (role !== "doctor" && role !== "admin")
    return res.status(403).json({ message: "Sólo el médico o el administrador pueden eliminar un estudio." });
  const s = await store.findStudy(req.params.id);
  if (!s) return res.status(404).json({ message: "Estudio no encontrado." });
  const patient = await store.findPatient(s.patient_id);
  if (role === "doctor" && !(patient && await store.canAccessPatient(patient.id, req.user!.id)))
    return res.status(403).json({ message: "Sin acceso a este estudio." });
  if (s.status === "validado")
    return res.status(409).json({ message: "El estudio ya está validado y forma parte del expediente; no se puede eliminar." });
  const parsed = z.object({ reason: z.enum(DELETE_REASONS) }).safeParse(req.body ?? {});
  if (!parsed.success)
    return res.status(422).json({ message: "Indica por qué se elimina el estudio.", errors: parsed.error.flatten().fieldErrors });

  await store.deleteStudy(s.id);
  const keys = [s.image_key, ...Object.values(s.prediction?.visuals ?? {})].filter((k): k is string => !!k);
  for (const key of keys) await storage.remove(key).catch(() => undefined);
  await store.log(req.user!.email, `study_deleted:${parsed.data.reason}`, `study:${s.id} patient:${s.patient_id}`);
  if (patient)
    await notifyPatient(patient, "study_deleted", "Se quitó un electrocardiograma",
      `${role === "admin" ? "El administrador de la plataforma" : "Tu médico"} quitó de tu expediente la foto del ` +
      `electrocardiograma del ${dayLabel(s.created_at)}.`, null);
  res.status(204).end();
});

const validateSchema = z.object({
  action: z.enum(["authorize", "deny", "correct"]),
  // Una de las 4 clases del modelo o una categoría del catálogo (GET /categories).
  corrected_class: z.string().trim().min(1).max(60).optional(),
  note: z.string().optional(),
  // Derivaciones donde el médico ubicó el hallazgo.
  leads: z.array(z.enum(ECG_LEADS, { errorMap: () => ({ message: "Derivación desconocida." }) }))
    .max(ECG_LEADS.length).optional(),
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
  const category = action === "correct" ? (await store.categories()).find((c) => c.key === corrected_class) : undefined;
  if (action === "correct" && !category)
    return res.status(422).json({ message: "La categoría no existe. Agrégala primero al catálogo." });
  // Una categoría que agregaron los médicos no la conoce el modelo: para que el
  // caso sirva de ejemplo (y para el siguiente médico que lo lea) se indica en qué
  // derivaciones se vio.
  const leads = [...new Set(parsed.data.leads ?? [])];
  if (category && !category.builtin && leads.length === 0)
    return res.status(422).json({ message: "Marca en qué derivación viste el hallazgo.",
      errors: { leads: ["Marca al menos una derivación."] } });

  const predicted = s.prediction?.predicted_class ?? "Normal";
  const finalClass: string =
    action === "correct" ? corrected_class! :
    action === "deny" ? "Normal" : predicted;

  const validation: Validation = {
    id: randomUUID(), doctor_id: req.user!.id, action,
    final_class: finalClass, note, validated_at: new Date().toISOString(),
    ...(leads.length ? { leads } : {}),
  };
  await store.setStudyValidation(s.id, validation);
  await store.updatePatientLastResult(s.patient_id, finalClass, s.created_at);
  await store.log(req.user!.email, `validate:${action}`, `study:${s.id}`);
  // Sin el diagnóstico en el texto: una notificación se ve en la pantalla
  // bloqueada, y el resultado se lee dentro de la app.
  await notifyPatient(patient, "study_validated", "Tu médico revisó tu ECG",
    `Ya puedes ver el resultado de tu electrocardiograma del ${dayLabel(s.created_at)}.`, `app:study:${s.id}`);
  res.json(validation);
});

// ---------------------------------------------------------------------------
// POST /studies/:id/reanalyze — el médico corrige dónde están la cuadrícula y
// las 12 derivaciones y la IA vuelve a analizar la MISMA foto con esa
// distribución. Es opcional: sólo corre si el médico lo pide. La predicción
// anterior se reemplaza (queda en la bitácora que se reanalizó y por quién).
// No aplica a un estudio ya validado: la decisión se tomó sobre el análisis que
// había entonces.
// ---------------------------------------------------------------------------
const fraction = z.number().gt(0).lt(1);
const layoutSchema = z.object({
  quad: z.array(z.tuple([z.number().finite(), z.number().finite()])).length(4),
  rows: z.array(fraction).length(3),
  cols: z.array(fraction).length(3),
}).strict();

studiesRouter.post("/studies/:id/reanalyze", requireAuth, requireDoctor, async (req, res) => {
  const s = await store.findStudy(req.params.id);
  if (!s) return res.status(404).json({ message: "Estudio no encontrado." });
  const patient = await store.findPatient(s.patient_id);
  if (!patient || !(await store.canAccessPatient(patient.id, req.user!.id)))
    return res.status(403).json({ message: "Sin acceso a este estudio." });
  if (s.status === "validado")
    return res.status(409).json({ message: "El estudio ya está validado; no se puede volver a analizar." });
  const parsed = z.object({ layout: layoutSchema }).safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Distribución inválida.", errors: parsed.error.flatten().fieldErrors });

  const image = s.image_key ? await storage.read(s.image_key) : undefined;
  if (!image)
    return res.status(404).json({ message: "La foto ya no está disponible (se conservan 90 días)." });

  const result = await predictEcg(image.buffer, "ecg.jpg", image.contentType, parsed.data.layout);
  if (!result.ok) {
    await store.log(req.user!.email, `reanalyze_error:${result.error}`, `study:${s.id}`);
    // La predicción anterior se conserva.
    return res.status(result.status === 503 ? 503 : 422).json({ message: result.message, error: result.error });
  }
  const previous: Prediction | null | undefined = s.prediction;
  result.prediction.visuals = await saveVisuals(result.visuals);
  await store.setStudyPrediction(s.id, result.prediction, "prediagnosticado");
  await store.setStudyIaError(s.id, null);
  await store.updatePatientLastResult(patient.id, result.prediction.predicted_class, s.created_at);
  for (const key of Object.values(previous?.visuals ?? {})) await storage.remove(key).catch(() => undefined);
  await store.log(req.user!.email, "study_reanalyzed_manual_layout", `study:${s.id}`);
  res.json(serializeStudy({ ...s, status: "prediagnosticado", prediction: result.prediction, ia_error: null }));
});
