// Piezas del acceso en dos pasos compartidas por las rutas de autenticación y de
// alta de pacientes.
import { createHash, randomBytes, randomInt, randomUUID } from "node:crypto";
import QRCode from "qrcode";
import { store } from "../store/index.js";
import { config } from "../config.js";
import { hashPassword } from "../auth/password.js";
import { signAccess, signRefresh } from "../auth/jwt.js";
import { otpauthUrl } from "../auth/totp.js";
import type { User, UserAuth } from "../types.js";

export const publicUser = (u: User): User => ({
  id: u.id, role: u.role, full_name: u.full_name, email: u.email,
});

/** Respuesta de sesión iniciada (igual a la que existía antes del segundo factor). */
export const sessionResponse = (user: UserAuth) => ({
  access_token: signAccess(user),
  refresh_token: signRefresh(user),
  token_type: "Bearer" as const,
  expires_in: config.accessTtlSec,
  user: publicUser(user),
});

/** Datos para dar de alta el secreto en la app autenticadora. */
export async function authenticatorSetup(user: User, secret: string) {
  const url = otpauthUrl(secret, user.email, config.mfaIssuer);
  return {
    secret,
    otpauth_url: url,
    qr_data_url: await QRCode.toDataURL(url, { margin: 1, width: 220 }),
  };
}

// ---- dispositivos de confianza (app móvil) ----
const hashDeviceToken = (token: string) => createHash("sha256").update(token).digest("hex");

/** Registra el teléfono y devuelve el token que éste debe guardar. */
export async function trustDevice(userId: string, name?: string): Promise<string> {
  const token = randomBytes(32).toString("base64url");
  const now = new Date().toISOString();
  await store.addTrustedDevice({
    id: randomUUID(), user_id: userId, token_hash: hashDeviceToken(token),
    name: name?.trim() || null, created_at: now, last_used_at: now,
  });
  return token;
}

export async function isTrustedDevice(userId: string, token: string | undefined): Promise<boolean> {
  if (!token) return false;
  const device = await store.findTrustedDevice(userId, hashDeviceToken(token));
  if (!device) return false;
  await store.touchTrustedDevice(device.id, new Date().toISOString());
  return true;
}

// ---- código de activación de cuentas creadas por el médico ----
// Sin 0/O ni 1/I/L, que se confunden al dictarlo o copiarlo de una hoja.
const CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";

export const normalizeActivationCode = (code: string) => code.toUpperCase().replace(/[^A-Z0-9]/g, "");

export function newActivationCode() {
  let raw = "";
  for (let i = 0; i < 8; i++) raw += CODE_ALPHABET[randomInt(CODE_ALPHABET.length)];
  const expires = new Date(Date.now() + config.activationTtlDays * 86400e3);
  return {
    code: `${raw.slice(0, 4)}-${raw.slice(4)}`,
    hash: hashPassword(raw),
    expiresAt: expires.toISOString(),
  };
}

/** Usuario paciente sin contraseña, pendiente de activar con `activation`. */
export function pendingPatientAccount(fullName: string, email: string,
  activation: ReturnType<typeof newActivationCode>): UserAuth {
  return {
    id: randomUUID(), role: "patient", full_name: fullName, email,
    passwordHash: "", signatureHash: "",
    totpSecret: null, totpLastStep: null,
    activationCodeHash: activation.hash, activationExpiresAt: activation.expiresAt,
  };
}
