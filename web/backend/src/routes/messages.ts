// Mensajes entre el paciente y su equipo médico.
//
// Un hilo por paciente. Escriben él y cualquier médico con acceso a su
// expediente —el principal y los compartidos—, y cada mensaje queda con el
// nombre de quien lo escribió. Se puede anclar a un estudio o a una receta del
// propio paciente, que es lo que se pregunta en la práctica.
//
// Lo que este canal NO es, y por eso lo dicen la web y la app:
//   - no es urgencias: ante dolor en el pecho se llama al 911;
//   - no se receta por aquí: la receta exige catálogo, firma y bitácora
//     (NOM-024-SSA3), y un mensaje no sustituye ninguna de las tres cosas.
//
// Los mensajes no se editan ni se borran: lo que el médico indica por escrito
// forma parte de la comunicación clínica y debe poder reconstruirse tal cual.
import { Router } from "express";
import { randomUUID } from "node:crypto";
import { z } from "zod";
import { store } from "../store/index.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";
import { threadView, unreadFor } from "../services/messages.js";
import { doctorIdsOf, notify } from "../services/notify.js";
import type { Message, Patient } from "../types.js";

export const messagesRouter = Router();

const bodySchema = z.object({
  body: z.string().trim().min(1, "Escribe un mensaje.").max(2000, "Máximo 2000 caracteres."),
  study_id: z.string().uuid().optional(),
  prescription_id: z.string().uuid().optional(),
});

/** Respuesta del hilo, con lo que el lector aún no ha visto. */
async function thread(patientId: string, readerRole: Message["sender_role"]) {
  const data = await threadView(patientId);
  return { unread: unreadFor(data, readerRole), data };
}

/**
 * Crea el mensaje. Comprueba que el anclaje sea de ESTE paciente: sin ello, un
 * id de otro expediente convertiría el hilo en una fuga de datos.
 */
async function postMessage(patient: Patient, senderId: string, senderRole: Message["sender_role"],
  raw: unknown): Promise<{ status: number; body: unknown }> {
  const parsed = bodySchema.safeParse(raw);
  if (!parsed.success)
    return { status: 422, body: { message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors } };

  const { body, study_id, prescription_id } = parsed.data;
  if (study_id && !(await store.studiesOf(patient.id)).some((s) => s.id === study_id))
    return { status: 404, body: { message: "Ese estudio no es de este paciente." } };
  if (prescription_id && !(await store.prescriptionsOf(patient.id)).some((r) => r.id === prescription_id))
    return { status: 404, body: { message: "Esa receta no es de este paciente." } };

  const message: Message = {
    id: randomUUID(), patient_id: patient.id, sender_id: senderId, sender_role: senderRole,
    body, study_id: study_id ?? null, prescription_id: prescription_id ?? null,
    created_at: new Date().toISOString(), read_at: null,
  };
  await store.createMessage(message);
  return { status: 201, body: message };
}

// ---------------------------------------------------------------------------
// Bandeja del médico (web): una conversación por paciente, la más reciente
// arriba, con el último mensaje y cuántos del paciente no ha leído.
// ---------------------------------------------------------------------------
messagesRouter.get("/messages/threads", requireAuth, requireDoctor, async (req, res) => {
  const patients = await store.patientsOf(req.user!.id);
  const threads = await Promise.all(patients.map(async (p) => {
    const msgs = await store.messagesOf(p.id);
    const last = msgs[msgs.length - 1] ?? null;
    return {
      patient_id: p.id, full_name: p.full_name, record_number: p.record_number,
      has_app: !!p.user_id, last_result: p.last_result ?? null,
      unread: msgs.filter((m) => m.sender_role === "patient" && !m.read_at).length,
      last: last ? { body: last.body, created_at: last.created_at, sender_role: last.sender_role } : null,
    };
  }));
  threads.sort((a, b) => (b.last?.created_at ?? "").localeCompare(a.last?.created_at ?? "")
    || a.full_name.localeCompare(b.full_name, "es"));
  res.json(threads);
});

// ---------------------------------------------------------------------------
// Lado del médico (web): /api/patients/:id/messages
// ---------------------------------------------------------------------------
messagesRouter.get("/patients/:id/messages", requireAuth, requireDoctor, async (req, res) => {
  if (!(await store.canAccessPatient(req.params.id, req.user!.id)))
    return res.status(404).json({ message: "Paciente no encontrado." });
  res.json(await thread(req.params.id, "doctor"));
});

messagesRouter.post("/patients/:id/messages", requireAuth, requireDoctor, async (req, res) => {
  const patient = await store.findPatient(req.params.id);
  if (!patient || !(await store.canAccessPatient(patient.id, req.user!.id)))
    return res.status(404).json({ message: "Paciente no encontrado." });

  const out = await postMessage(patient, req.user!.id, "doctor", req.body);
  if (out.status !== 201) return res.status(out.status).json(out.body);

  if (patient.user_id) {
    await notify([patient.user_id], "message", "Mensaje de tu médico",
      `${req.user!.full_name} te escribió.`, "/mensajes");
  }
  await store.log(req.user!.email, "message_sent", `patient:${patient.id}`);
  res.status(201).json(out.body);
});

messagesRouter.post("/patients/:id/messages/read", requireAuth, requireDoctor, async (req, res) => {
  if (!(await store.canAccessPatient(req.params.id, req.user!.id)))
    return res.status(404).json({ message: "Paciente no encontrado." });
  const read = await store.markMessagesRead(req.params.id, "doctor", new Date().toISOString());
  res.json({ read });
});

// ---------------------------------------------------------------------------
// Lado del paciente (app móvil): /api/me/messages
// ---------------------------------------------------------------------------
messagesRouter.get("/me/messages", requireAuth, async (req, res) => {
  const p = await store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });
  res.json(await thread(p.id, "patient"));
});

messagesRouter.post("/me/messages", requireAuth, async (req, res) => {
  const p = await store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });

  const out = await postMessage(p, req.user!.id, "patient", req.body);
  if (out.status !== 201) return res.status(out.status).json(out.body);

  // Avisa a todo el equipo: si el principal está de vacaciones, alguien lo lee.
  await notify(await doctorIdsOf(p.id), "message", "Mensaje de un paciente",
    `${p.full_name} te escribió.`, `/mensajes?paciente=${p.id}`);
  await store.log(req.user!.email, "message_sent", `patient:${p.id}`);
  res.status(201).json(out.body);
});

messagesRouter.post("/me/messages/read", requireAuth, async (req, res) => {
  const p = await store.patientByUser(req.user!.id);
  if (!p) return res.status(404).json({ message: "Sin expediente vinculado." });
  const read = await store.markMessagesRead(p.id, "patient", new Date().toISOString());
  res.json({ read });
});
