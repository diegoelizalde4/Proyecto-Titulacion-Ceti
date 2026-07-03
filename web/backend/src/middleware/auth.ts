import type { Request, Response, NextFunction } from "express";
import { verify } from "../auth/jwt.js";
import { store } from "../store/memory.js";
import type { UserAuth } from "../types.js";

declare global {
  // eslint-disable-next-line @typescript-eslint/no-namespace
  namespace Express {
    interface Request { user?: UserAuth; }
  }
}

export function requireAuth(req: Request, res: Response, next: NextFunction) {
  const header = req.header("authorization") ?? "";
  const token = header.startsWith("Bearer ") ? header.slice(7) : null;
  if (!token) return res.status(401).json({ message: "No autenticado." });
  try {
    const payload = verify(token);
    if (payload.type !== "access") throw new Error("wrong token type");
    const user = store.users.find((u) => u.id === payload.sub);
    if (!user) return res.status(401).json({ message: "Usuario no encontrado." });
    req.user = user;
    next();
  } catch {
    return res.status(401).json({ message: "Token inválido o expirado." });
  }
}

export function requireDoctor(req: Request, res: Response, next: NextFunction) {
  if (req.user?.role !== "doctor")
    return res.status(403).json({ message: "Requiere rol médico." });
  next();
}
