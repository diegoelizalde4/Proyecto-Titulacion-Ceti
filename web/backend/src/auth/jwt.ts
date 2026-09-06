import jwt from "jsonwebtoken";
import { config } from "../config.js";
import type { User } from "../types.js";

export interface TokenPayload {
  sub: string;
  role: string;
  type: "access" | "refresh";
}

export function signAccess(user: User): string {
  return jwt.sign({ sub: user.id, role: user.role, type: "access" },
    config.jwtSecret, { expiresIn: config.accessTtlSec });
}

export function signRefresh(user: User): string {
  return jwt.sign({ sub: user.id, role: user.role, type: "refresh" },
    config.jwtSecret, { expiresIn: config.refreshTtlSec });
}

export function verify(token: string): TokenPayload {
  return jwt.verify(token, config.jwtSecret) as TokenPayload;
}

// ---------------------------------------------------------------------------
// Enlace firmado para la imagen del ECG.
//
// Una etiqueta <img> no puede enviar la cabecera Authorization, así que el
// acceso a la imagen se concede con un token corto ligado a UN estudio, al
// estilo de las SAS de Azure Blob. No sustituye al RBAC: el token sólo se emite
// a quien ya demostró tener acceso al estudio.
// ---------------------------------------------------------------------------
interface ImageTokenPayload { sub: string; type: "image" }

export function signImageToken(studyId: string): string {
  return jwt.sign({ sub: studyId, type: "image" },
    config.jwtSecret, { expiresIn: config.imageTokenTtlSec });
}

/** Devuelve el id de estudio si el token es válido para ese estudio; si no, null. */
export function verifyImageToken(token: string): string | null {
  try {
    const payload = jwt.verify(token, config.jwtSecret) as ImageTokenPayload;
    return payload.type === "image" ? payload.sub : null;
  } catch {
    return null;
  }
}
