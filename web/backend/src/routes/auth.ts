import { Router } from "express";
import { z } from "zod";
import { store } from "../store/index.js";
import { hashPassword, verifyPassword } from "../auth/password.js";
import { signActivationToken, signMfaToken, verify, verifyStepToken } from "../auth/jwt.js";
import { generateTotpSecret, matchTotp } from "../auth/totp.js";
import { seal, unseal } from "../auth/secretBox.js";
import { requireAuth } from "../middleware/auth.js";
import { clearFailures, isLocked, registerFailure } from "../services/attempts.js";
import {
  authenticatorSetup, isTrustedDevice, normalizeActivationCode, publicUser, sessionResponse, trustDevice,
} from "../services/mfa.js";

export const authRouter = Router();

const TOO_MANY = "Demasiados intentos fallidos. Espera 15 minutos e inténtalo de nuevo.";

// ---------------------------------------------------------------------------
// POST /auth/login — primer paso: correo y contraseña.
//
// Médicos: siempre piden el código del autenticador.
// Pacientes (app móvil): sólo en un teléfono nuevo. Tras pasar el segundo factor
// el teléfono recibe un device_token; si lo envía en el siguiente acceso, entra
// directo.
//
// Respuestas 200:
//   - sesión:            { access_token, refresh_token, user, ... }
//   - falta el código:   { mfa_required: true, mfa_token }
//   - sin autenticador:  { mfa_setup_required: true, mfa_token, secret, otpauth_url, qr_data_url }
// ---------------------------------------------------------------------------
const loginSchema = z.object({
  email: z.string().email(),
  password: z.string().min(1),
  device_token: z.string().max(200).optional(),
});

authRouter.post("/auth/login", async (req, res) => {
  const parsed = loginSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });

  const { email, password, device_token } = parsed.data;
  const user = await store.findUserByEmail(email);
  // Una cuenta creada por el médico no tiene contraseña hasta que se activa.
  if (!user || !user.passwordHash || !verifyPassword(password, user.passwordHash)) {
    await store.log(email, "login_failed", "auth");
    return res.status(401).json({ message: "Correo o contraseña incorrectos." });
  }
  if (user.active === false) {
    await store.log(email, "login_disabled", "auth");
    return res.status(403).json({ message: "Tu cuenta está desactivada. Contacta al administrador." });
  }

  if (user.role === "patient" && await isTrustedDevice(user.id, device_token)) {
    await store.log(user.email, "login", "auth:trusted_device");
    return res.json(sessionResponse(user));
  }

  if (user.totpSecret) {
    await store.log(user.email, "login_password_ok", "auth");
    return res.json({ mfa_required: true, mfa_token: signMfaToken(user.id) });
  }

  const secret = generateTotpSecret();
  await store.log(user.email, "mfa_setup_started", "auth");
  res.json({
    mfa_setup_required: true,
    mfa_token: signMfaToken(user.id, secret),
    ...(await authenticatorSetup(user, secret)),
  });
});

// ---------------------------------------------------------------------------
// POST /auth/mfa/verify — segundo paso: código de 6 dígitos del autenticador.
// Si el token trae un secreto propuesto, el código confirma el alta del
// autenticador. Los pacientes reciben además el device_token del teléfono.
// ---------------------------------------------------------------------------
const mfaSchema = z.object({
  mfa_token: z.string().min(1),
  code: z.string().trim().min(1, "Escribe el código.").max(12),
  device_name: z.string().trim().max(80).optional(),
});

authRouter.post("/auth/mfa/verify", async (req, res) => {
  const parsed = mfaSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });

  const { mfa_token, code, device_name } = parsed.data;
  const claim = verifyStepToken(mfa_token, "mfa");
  const user = claim ? await store.findUserById(claim.userId) : undefined;
  if (!claim || !user)
    return res.status(401).json({ message: "La verificación expiró. Vuelve a iniciar sesión." });

  const lockKey = `mfa:${user.id}`;
  if (isLocked(lockKey)) return res.status(429).json({ message: TOO_MANY });

  let accepted = false;
  if (claim.secret) {
    const step = matchTotp(claim.secret, code);
    if (step !== null) {
      accepted = await store.enrollTotp(user.id, seal(claim.secret), step);
      if (!accepted)
        return res.status(409).json({ message: "El autenticador ya estaba configurado. Vuelve a iniciar sesión." });
      await store.log(user.email, "mfa_enrolled", "auth");
    }
  } else if (user.totpSecret) {
    const step = matchTotp(unseal(user.totpSecret), code);
    accepted = step !== null && await store.consumeTotpStep(user.id, step);
  }

  if (!accepted) {
    registerFailure(lockKey);
    await store.log(user.email, "mfa_failed", "auth");
    return res.status(401).json({ message: "Código incorrecto o ya usado. Espera al siguiente código." });
  }

  clearFailures(lockKey);
  await store.log(user.email, "login", "auth:mfa");
  const body: Record<string, unknown> = sessionResponse(user);
  if (user.role === "patient") body.device_token = await trustDevice(user.id, device_name);
  res.json(body);
});

// ---------------------------------------------------------------------------
// Activación de la cuenta de un paciente dado de alta por el médico (app móvil).
//   1) POST /auth/activation/start    { email, code }  -> activation_token + datos del autenticador
//   2) POST /auth/activation/complete { activation_token, password, code } -> sesión + device_token
// ---------------------------------------------------------------------------
const activationStartSchema = z.object({
  email: z.string().trim().toLowerCase().email("Correo inválido."),
  code: z.string().trim().min(4, "Escribe el código de activación.").max(20),
});

authRouter.post("/auth/activation/start", async (req, res) => {
  const parsed = activationStartSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });

  const { email, code } = parsed.data;
  const lockKey = `activation:${email}`;
  if (isLocked(lockKey)) return res.status(429).json({ message: TOO_MANY });

  const user = await store.findUserByEmail(email);
  const valid = !!user && user.role === "patient" && user.passwordHash === ""
    && !!user.activationCodeHash && !!user.activationExpiresAt
    && new Date(user.activationExpiresAt).getTime() > Date.now()
    && verifyPassword(normalizeActivationCode(code), user.activationCodeHash);

  if (!valid) {
    registerFailure(lockKey);
    await store.log(email, "activation_failed", "auth");
    return res.status(401).json({
      message: "El correo o el código no coinciden, o el código ya venció. Pide uno nuevo a tu médico.",
    });
  }

  clearFailures(lockKey);
  const secret = generateTotpSecret();
  res.json({
    activation_token: signActivationToken(user!.id, secret),
    full_name: user!.full_name,
    ...(await authenticatorSetup(user!, secret)),
  });
});

const newPasswordSchema = z.string()
  .min(8, "La contraseña debe tener al menos 8 caracteres.")
  .max(128, "La contraseña es demasiado larga.")
  .regex(/[A-Za-z]/, "Incluye al menos una letra.")
  .regex(/\d/, "Incluye al menos un número.");

const activationCompleteSchema = z.object({
  activation_token: z.string().min(1),
  password: newPasswordSchema,
  code: z.string().trim().min(1, "Escribe el código del autenticador.").max(12),
  device_name: z.string().trim().max(80).optional(),
});

authRouter.post("/auth/activation/complete", async (req, res) => {
  const parsed = activationCompleteSchema.safeParse(req.body);
  if (!parsed.success)
    return res.status(422).json({ message: "Datos inválidos.", errors: parsed.error.flatten().fieldErrors });

  const { activation_token, password, code, device_name } = parsed.data;
  const claim = verifyStepToken(activation_token, "activation");
  const user = claim ? await store.findUserById(claim.userId) : undefined;
  if (!claim?.secret || !user)
    return res.status(401).json({ message: "La activación expiró. Vuelve a escribir tu código de activación." });
  if (user.passwordHash !== "")
    return res.status(409).json({ message: "Esta cuenta ya está activada. Inicia sesión." });

  const lockKey = `mfa:${user.id}`;
  if (isLocked(lockKey)) return res.status(429).json({ message: TOO_MANY });

  const step = matchTotp(claim.secret, code);
  if (step === null) {
    registerFailure(lockKey);
    return res.status(401).json({ message: "El código del autenticador no es correcto." });
  }

  const activated = await store.activateAccount(user.id, hashPassword(password), seal(claim.secret), step);
  if (!activated)
    return res.status(409).json({ message: "Esta cuenta ya está activada. Inicia sesión." });

  clearFailures(lockKey);
  await store.log(user.email, "account_activated", "auth");
  const fresh = (await store.findUserById(user.id))!;
  res.json({ ...sessionResponse(fresh), device_token: await trustDevice(user.id, device_name) });
});

// ---------------------------------------------------------------------------
authRouter.post("/auth/refresh", async (req, res) => {
  const token = req.body?.refresh_token;
  if (!token) return res.status(401).json({ message: "Falta refresh_token." });
  try {
    const payload = verify(token);
    if (payload.type !== "refresh") throw new Error("bad type");
    const user = await store.findUserById(payload.sub);
    if (!user) throw new Error("no user");
    res.json(sessionResponse(user));
  } catch {
    res.status(401).json({ message: "Refresh token inválido." });
  }
});

authRouter.post("/auth/logout", (_req, res) => res.status(204).send());

authRouter.get("/me", requireAuth, (req, res) => {
  res.json(publicUser(req.user!));
});
