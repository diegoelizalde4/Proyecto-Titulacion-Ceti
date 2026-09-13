// "Mi perfil" del médico: datos de contacto, cédula y foto.
import { Router } from "express";
import multer from "multer";
import { z } from "zod";
import { store } from "../store/index.js";
import { requireAuth, requireDoctor } from "../middleware/auth.js";
import { storage } from "../services/storage.js";
import { PHONE_RE, clearableText, sniffType } from "../services/validation.js";
import { signResourceToken, verifyResourceToken } from "../auth/jwt.js";
import type { DoctorProfile } from "../types.js";

export const profileRouter = Router();

const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: 5 * 1024 * 1024 } });
const PHOTO_TYPES = ["image/jpeg", "image/png", "image/webp"];

export function serializeProfile(p: DoctorProfile) {
  const { photo_key, ...rest } = p;
  return {
    ...rest,
    photo_url: photo_key ? `/api/doctor/profile/photo?t=${signResourceToken("avatar", p.user_id)}` : null,
  };
}

const profileSchema = z.object({
  full_name: z.string().trim().min(3, "El nombre es demasiado corto.").max(120).optional(),
  email: z.string().trim().toLowerCase().email("Correo inválido.").max(120).optional(),
  phone: clearableText(z.string().trim().regex(PHONE_RE, "Teléfono inválido.")),
  emergency_phone: clearableText(z.string().trim().regex(PHONE_RE, "Teléfono de emergencia inválido.")),
  specialty: clearableText(z.string().trim().max(80)),
  license_number: clearableText(z.string().trim().regex(/^\d{7,8}$/, "La cédula profesional tiene 7 u 8 dígitos.")),
  clinic_address: clearableText(z.string().trim().max(200)),
}).strict();

profileRouter.get("/doctor/profile", requireAuth, requireDoctor, async (req, res) => {
  const profile = await store.findDoctorProfile(req.user!.id);
  if (!profile) return res.status(404).json({ message: "Perfil no encontrado." });
  res.json(serializeProfile(profile));
});

profileRouter.put("/doctor/profile", requireAuth, requireDoctor, async (req, res) => {
  const parsed = profileSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });

  if (parsed.data.email) {
    const other = await store.findUserByEmail(parsed.data.email);
    if (other && other.id !== req.user!.id)
      return res.status(409).json({ message: "Ese correo ya lo usa otra cuenta." });
  }
  const updated = await store.updateDoctorProfile(req.user!.id, parsed.data);
  await store.log(req.user!.email, "profile_updated", `user:${req.user!.id}`);
  res.json(serializeProfile(updated!));
});

profileRouter.post("/doctor/profile/photo", requireAuth, requireDoctor, upload.single("photo"), async (req, res) => {
  if (!req.file) return res.status(422).json({ message: "Falta la foto (campo 'photo')." });
  const type = sniffType(req.file.buffer);
  if (!type || !PHOTO_TYPES.includes(type))
    return res.status(415).json({ message: "La foto debe ser JPG, PNG o WebP." });

  const before = await store.findDoctorProfile(req.user!.id);
  const key = await storage.save("avatars", req.file.buffer, type);
  const updated = await store.updateDoctorProfile(req.user!.id, { photo_key: key });
  if (before?.photo_key) await storage.remove(before.photo_key).catch(() => undefined);
  await store.log(req.user!.email, "profile_photo_updated", `user:${req.user!.id}`);
  res.json(serializeProfile(updated!));
});

profileRouter.get("/doctor/profile/photo", async (req, res) => {
  const userId = verifyResourceToken(String(req.query.t ?? ""), "avatar");
  if (!userId) return res.status(401).json({ message: "Enlace de foto inválido o expirado." });
  const profile = await store.findDoctorProfile(userId);
  const object = profile?.photo_key ? await storage.read(profile.photo_key) : undefined;
  if (!object) return res.status(404).json({ message: "Foto no encontrada." });
  res.setHeader("Content-Type", object.contentType);
  res.setHeader("Cache-Control", "private, max-age=300");
  res.send(object.buffer);
});
