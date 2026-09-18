import type { Request, Response, NextFunction } from "express";
import { verify } from "../auth/jwt.js";
import { store } from "../store/index.js";
import type { UserAuth } from "../types.js";

declare global {
  // eslint-disable-next-line @typescript-eslint/no-namespace
  namespace Express {
    interface Request { user?: UserAuth; }
  }
}

export async function requireAuth(req: Request, res: Response, next: NextFunction) {
  const header = req.header("authorization") ?? "";
  const token = header.startsWith("Bearer ") ? header.slice(7) : null;
  if (!token) return res.status(401).json({ message: "No autenticado." });
  try {
    const payload = verify(token);
    if (payload.type !== "access") throw new Error("wrong token type");
    const user = await store.findUserById(payload.sub);
    if (!user) return res.status(401).json({ message: "Usuario no encontrado." });
    if (user.active === false) return res.status(403).json({ message: "Cuenta desactivada." });
    req.user = user;
    next();
  } catch {
    return res.status(401).json({ message: "Token inválido o expirado." });
  }
}

export function requireAdmin(req: Request, res: Response, next: NextFunction) {
  if (req.user?.role !== "admin")
    return res.status(403).json({ message: "Requiere rol de administrador." });
  next();
}

export function requireDoctor(req: Request, res: Response, next: NextFunction) {
  if (req.user?.role !== "doctor")
    return res.status(403).json({ message: "Requiere rol médico." });
  next();
}
