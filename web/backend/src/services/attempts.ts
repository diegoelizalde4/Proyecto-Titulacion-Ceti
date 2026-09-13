// Límite de intentos para los códigos de verificación (autenticador y activación).
// Un código de 6 dígitos se adivina probando; tras varios fallos la clave queda
// bloqueada un rato. El backend corre en una sola réplica, así que basta memoria.
const MAX_FAILURES = 5;
const LOCK_MS = 15 * 60 * 1000;

const entries = new Map<string, { failures: number; lockedUntil: number }>();

export function isLocked(key: string, now = Date.now()): boolean {
  const e = entries.get(key);
  if (!e) return false;
  if (e.lockedUntil && e.lockedUntil <= now) {
    entries.delete(key);
    return false;
  }
  return e.lockedUntil > now;
}

export function registerFailure(key: string, now = Date.now()): void {
  const e = entries.get(key) ?? { failures: 0, lockedUntil: 0 };
  e.failures += 1;
  if (e.failures >= MAX_FAILURES) e.lockedUntil = now + LOCK_MS;
  entries.set(key, e);
}

export function clearFailures(key: string): void {
  entries.delete(key);
}
