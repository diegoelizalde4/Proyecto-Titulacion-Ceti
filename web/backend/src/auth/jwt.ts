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
// Tokens intermedios del acceso en dos pasos. No sirven como sesión: requireAuth
// sólo acepta type "access".
//
// - mfa: la contraseña ya se comprobó y falta el código del autenticador. Si el
//   usuario aún no tiene autenticador, lleva el secreto propuesto (`sec`); va
//   firmado, así que el cliente no puede cambiarlo.
// - activation: el paciente dado de alta por el médico ya demostró su código de
//   activación y está configurando contraseña y autenticador.
// ---------------------------------------------------------------------------
interface StepTokenPayload { sub: string; type: "mfa" | "activation"; sec?: string }

export function signMfaToken(userId: string, setupSecret?: string): string {
  const payload: StepTokenPayload = { sub: userId, type: "mfa", ...(setupSecret ? { sec: setupSecret } : {}) };
  return jwt.sign(payload, config.jwtSecret, { expiresIn: config.mfaTokenTtlSec });
}

export function signActivationToken(userId: string, secret: string): string {
  const payload: StepTokenPayload = { sub: userId, type: "activation", sec: secret };
  return jwt.sign(payload, config.jwtSecret, { expiresIn: config.mfaTokenTtlSec });
}

/** Devuelve el usuario y, si lo hay, el secreto propuesto; null si el token no vale. */
export function verifyStepToken(token: string, type: StepTokenPayload["type"]):
  { userId: string; secret: string | null } | null {
  try {
    const payload = jwt.verify(token, config.jwtSecret) as StepTokenPayload;
    if (payload.type !== type) return null;
    return { userId: payload.sub, secret: payload.sec ?? null };
  } catch {
    return null;
  }
}

// ---------------------------------------------------------------------------
// Enlaces firmados para archivos (imagen del ECG, adjuntos, foto de perfil).
//
// Una etiqueta <img> o un enlace de descarga no pueden enviar la cabecera
// Authorization, así que el acceso se concede con un token corto ligado a UN
// recurso, al estilo de las SAS de Azure Blob. No sustituye al RBAC: el token
// sólo se emite a quien ya demostró tener acceso al recurso.
// ---------------------------------------------------------------------------
export type ResourceKind = "image" | "file" | "avatar" | "announcement";

interface ResourceTokenPayload { sub: string; type: ResourceKind }

export function signResourceToken(kind: ResourceKind, id: string): string {
  return jwt.sign({ sub: id, type: kind },
    config.jwtSecret, { expiresIn: config.imageTokenTtlSec });
}

/** Devuelve el id del recurso si el token es válido para ese tipo; si no, null. */
export function verifyResourceToken(token: string, kind: ResourceKind): string | null {
  try {
    const payload = jwt.verify(token, config.jwtSecret) as ResourceTokenPayload;
    return payload.type === kind ? payload.sub : null;
  } catch {
    return null;
  }
}

export const signImageToken = (studyId: string) => signResourceToken("image", studyId);
export const verifyImageToken = (token: string) => verifyResourceToken(token, "image");
