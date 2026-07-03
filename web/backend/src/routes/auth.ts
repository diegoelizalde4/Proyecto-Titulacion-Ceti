import { Router } from "express";
import { z } from "zod";
import { store } from "../store/memory.js";
import { verifyPassword } from "../auth/password.js";
import { signAccess, signRefresh, verify } from "../auth/jwt.js";
import { requireAuth } from "../middleware/auth.js";
import { config } from "../config.js";
import type { User } from "../types.js";

export const authRouter = Router();

const publicUser = (u: User): User => ({
  id: u.id, role: u.role, full_name: u.full_name, email: u.email,
});

const loginSchema = z.object({
  email: z.string().email(),
  password: z.string().min(1),
});

authRouter.post("/auth/login", (req, res) => {
  const parsed = loginSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });

  const { email, password } = parsed.data;
  const user = store.users.find((u) => u.email.toLowerCase() === email.toLowerCase());
  if (!user || !verifyPassword(password, user.passwordHash)) {
    store.log(email, "login_failed", "auth");
    return res.status(401).json({ message: "Correo o contraseña incorrectos." });
  }
  store.log(user.email, "login", "auth");
  res.json({
    access_token: signAccess(user),
    refresh_token: signRefresh(user),
    token_type: "Bearer",
    expires_in: config.accessTtlSec,
    user: publicUser(user),
  });
});

authRouter.post("/auth/refresh", (req, res) => {
  const token = req.body?.refresh_token;
  if (!token) return res.status(401).json({ message: "Falta refresh_token." });
  try {
    const payload = verify(token);
    if (payload.type !== "refresh") throw new Error("bad type");
    const user = store.users.find((u) => u.id === payload.sub);
    if (!user) throw new Error("no user");
    res.json({
      access_token: signAccess(user),
      refresh_token: signRefresh(user),
      token_type: "Bearer",
      expires_in: config.accessTtlSec,
      user: publicUser(user),
    });
  } catch {
    res.status(401).json({ message: "Refresh token inválido." });
  }
});

authRouter.post("/auth/logout", (_req, res) => res.status(204).send());

authRouter.get("/me", requireAuth, (req, res) => {
  res.json(publicUser(req.user!));
});
