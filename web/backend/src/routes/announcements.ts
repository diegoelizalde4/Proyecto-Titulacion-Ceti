// Anuncios del administrador: pausas por mantenimiento, avisos y mensajes
// extendidos (texto largo, imágenes y enlaces; p. ej. publicidad de la clínica).
//
// Publicar uno crea una notificación para cada cuenta activa de la audiencia: la
// campana en la web y la notificación del teléfono en la app. El resumen es lo
// que se ve sin abrirlo; el mensaje extendido se abre al tocarla.
//
// El texto se guarda y se muestra como texto plano (sin HTML): nada de lo que
// escriba el administrador se interpreta como código en la web ni en la app.
// Los enlaces sólo pueden ser http(s).
import { Router, type Request } from "express";
import multer from "multer";
import { randomUUID } from "node:crypto";
import { z } from "zod";
import { store } from "../store/index.js";
import { requireAdmin, requireAuth } from "../middleware/auth.js";
import { storage, isSafeKey } from "../services/storage.js";
import { sniffType } from "../services/validation.js";
import { notify } from "../services/notify.js";
import { signResourceToken, verifyResourceToken } from "../auth/jwt.js";
import { config } from "../config.js";
import type { Announcement, AnnouncementAudience, Role } from "../types.js";

export const announcementsRouter = Router();

const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: 5 * 1024 * 1024 } });
const IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"];
const MAX_IMAGES = 4;

const reaches = (audience: AnnouncementAudience, role: Role) =>
  role === "admin" || audience === "todos"
  || (audience === "medicos" && role === "doctor") || (audience === "pacientes" && role === "patient");

export function serializeAnnouncement(a: Announcement) {
  return {
    ...a,
    images: a.images.map((_, i) =>
      `/api/announcements/${a.id}/images/${i}?t=${signResourceToken("announcement", `${a.id}:${i}`)}`),
  };
}

const httpUrl = z.string().trim().url("Enlace inválido.").max(500)
  .refine((u) => /^https?:\/\//i.test(u), "El enlace debe empezar con http:// o https://.");

// Las imágenes se suben antes (POST /admin/announcements/images) y aquí sólo
// viajan sus claves; se aceptan únicamente claves de la carpeta de anuncios.
const imageKey = z.string().refine(
  (k) => isSafeKey(k) && k.startsWith(`${config.filesContainer}/anuncios/`), "Imagen inválida.");

const announcementSchema = z.object({
  kind: z.enum(["mantenimiento", "aviso", "promocion"], { errorMap: () => ({ message: "Elige el tipo." }) }),
  audience: z.enum(["todos", "medicos", "pacientes"], { errorMap: () => ({ message: "Elige a quién va." }) }),
  title: z.string({ required_error: "Escribe el título." }).trim().min(3, "Escribe el título.").max(120),
  summary: z.string({ required_error: "Escribe el resumen." }).trim()
    .min(3, "Escribe el resumen.").max(200, "El resumen es lo que se ve en la notificación: máximo 200 caracteres."),
  body: z.string().trim().max(5000, "Máximo 5000 caracteres.").optional().nullable(),
  images: z.array(imageKey).max(MAX_IMAGES, `Máximo ${MAX_IMAGES} imágenes.`).default([]),
  links: z.array(z.object({
    label: z.string().trim().min(1, "Escribe el texto del enlace.").max(60),
    url: httpUrl,
  })).max(5, "Máximo 5 enlaces.").default([]),
  starts_at: z.string().datetime({ offset: true, message: "Fecha inválida." }).optional().nullable(),
  ends_at: z.string().datetime({ offset: true, message: "Fecha inválida." }).optional().nullable(),
}).strict()
  .refine((a) => !a.starts_at || !a.ends_at || a.ends_at > a.starts_at,
    { path: ["ends_at"], message: "El fin debe ser posterior al inicio." })
  .refine((a) => a.kind === "mantenimiento" || (!a.starts_at && !a.ends_at),
    { path: ["ends_at"], message: "La ventana de fechas sólo aplica a mantenimiento." });

// ---- administrador ----------------------------------------------------------
announcementsRouter.post("/admin/announcements/images", requireAuth, requireAdmin, upload.single("image"),
  async (req, res) => {
    if (!req.file) return res.status(422).json({ message: "Falta la imagen (campo 'image')." });
    const type = sniffType(req.file.buffer);
    if (!type || !IMAGE_TYPES.includes(type))
      return res.status(415).json({ message: "La imagen debe ser JPG, PNG o WebP." });
    const key = await storage.save("announcements", req.file.buffer, type);
    await store.log(req.user!.email, "announcement_image_uploaded", key);
    res.status(201).json({ key });
  });

announcementsRouter.get("/admin/announcements", requireAuth, requireAdmin, async (_req, res) => {
  res.json((await store.announcements(50)).map(serializeAnnouncement));
});

announcementsRouter.post("/admin/announcements", requireAuth, requireAdmin, async (req, res) => {
  const parsed = announcementSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });
  const d = parsed.data;

  const roles: Array<"doctor" | "patient"> =
    d.audience === "medicos" ? ["doctor"] : d.audience === "pacientes" ? ["patient"] : ["doctor", "patient"];
  const doctorIds = roles.includes("doctor") ? await store.activeUserIds(["doctor"]) : [];
  const patientIds = roles.includes("patient") ? await store.activeUserIds(["patient"]) : [];

  const a: Announcement = {
    id: randomUUID(), kind: d.kind, audience: d.audience, title: d.title, summary: d.summary,
    body: d.body || null, images: d.images, links: d.links,
    starts_at: d.starts_at ? new Date(d.starts_at).toISOString() : null,
    ends_at: d.ends_at ? new Date(d.ends_at).toISOString() : null,
    created_by: req.user!.email, created_at: new Date().toISOString(),
    recipients: doctorIds.length + patientIds.length,
  };
  await store.createAnnouncement(a);
  // Mismo aviso, distinto destino: la web abre /anuncios/:id y la app su pantalla.
  await notify(doctorIds, "announcement", a.title, a.summary, `/anuncios/${a.id}`);
  await notify(patientIds, "announcement", a.title, a.summary, `app:announcement:${a.id}`);
  await store.log(req.user!.email, `announcement_published:${a.recipients}`, `announcement:${a.id}`);
  res.status(201).json(serializeAnnouncement(a));
});

// ---- médicos y pacientes ----------------------------------------------------

// Mantenimientos programados que aún no terminan: la franja de aviso.
announcementsRouter.get("/announcements/current", requireAuth, async (req, res) => {
  const now = new Date().toISOString();
  const list = (await store.announcements(50)).filter((a) =>
    a.kind === "mantenimiento" && a.ends_at !== null && a.ends_at > now && reaches(a.audience, req.user!.role));
  res.json(list.map(serializeAnnouncement));
});

async function visibleAnnouncement(req: Request) {
  const a = await store.findAnnouncement(req.params.id);
  return a && reaches(a.audience, req.user!.role) ? a : undefined;
}

announcementsRouter.get("/announcements/:id", requireAuth, async (req, res) => {
  const a = await visibleAnnouncement(req);
  if (!a) return res.status(404).json({ message: "Anuncio no encontrado." });
  res.json(serializeAnnouncement(a));
});

// Una etiqueta <img> no manda la cabecera Authorization: enlace firmado y corto.
announcementsRouter.get("/announcements/:id/images/:n", async (req, res) => {
  const { id, n } = req.params;
  if (verifyResourceToken(String(req.query.t ?? ""), "announcement") !== `${id}:${n}`)
    return res.status(401).json({ message: "Enlace de imagen inválido o expirado." });
  const a = await store.findAnnouncement(id);
  const key = a?.images[Number(n)];
  const object = key ? await storage.read(key) : undefined;
  if (!object) return res.status(404).json({ message: "Imagen no encontrada." });
  res.setHeader("Content-Type", object.contentType);
  res.setHeader("Cache-Control", "private, max-age=300");
  res.send(object.buffer);
});
