// Comprobación de configuración para entornos expuestos.
//
// Los valores por defecto de config.ts existen para que `npm run dev` funcione
// sin ceremonia, pero varios de ellos son inseguros si el servicio se publica:
// un JWT_SECRET conocido permite falsificar sesiones, un CORS abierto deja que
// cualquier origen llame a la API, y sin IA_SERVICE_KEY el microservicio de IA
// queda sin autenticar. Antes se podía desplegar así sin que nada avisara.
//
// En producción (NODE_ENV=production) estos problemas **impiden arrancar**: es
// preferible un despliegue que falla ruidosamente a uno que sirve datos
// clínicos con la puerta abierta.
import { config } from "./config.js";

const DEV_JWT_SECRET = "dev-secret-cardiodetect-change-me";
const DEMO_PASSWORDS = ["CardioDetect2026!", "Paciente2026!", "Firma2026!", "Admin2026!"];

export interface ConfigIssue {
  variable: string;
  problema: string;
}

/** Devuelve los problemas de configuración detectados (vacío si todo correcto). */
export function findConfigIssues(): ConfigIssue[] {
  const issues: ConfigIssue[] = [];

  if (config.jwtSecret === DEV_JWT_SECRET)
    issues.push({ variable: "JWT_SECRET", problema: "usa el valor de desarrollo, que es público" });
  else if (config.jwtSecret.length < 32)
    issues.push({ variable: "JWT_SECRET", problema: "es demasiado corto (mínimo 32 caracteres)" });

  if (config.corsOrigins.length === 0)
    issues.push({ variable: "CORS_ORIGINS", problema: "sin definir: cualquier origen puede llamar a la API" });

  if (!config.iaServiceKey)
    issues.push({ variable: "IA_SERVICE_KEY", problema: "sin definir: la IA quedaría sin autenticación" });

  if (!config.databaseUrl)
    issues.push({ variable: "DATABASE_URL", problema: "sin definir: se usaría el almacén en memoria y se perderían los datos" });

  if (DEMO_PASSWORDS.includes(config.specialUser.password))
    issues.push({ variable: "SPECIAL_USER_PASSWORD", problema: "sigue siendo la credencial de demostración, publicada en la documentación" });

  if (DEMO_PASSWORDS.includes(config.specialUser.signaturePassword))
    issues.push({ variable: "SPECIAL_USER_SIGNATURE", problema: "sigue siendo la contraseña de firma de demostración" });

  if (DEMO_PASSWORDS.includes(config.patientUser.password))
    issues.push({ variable: "PATIENT_USER_PASSWORD", problema: "sigue siendo la credencial de demostración" });

  // El administrador crea médicos y reparte pacientes: con la contraseña de
  // demostración cualquiera que lea el repositorio se daría de alta como médico.
  if (DEMO_PASSWORDS.includes(config.adminUser.password))
    issues.push({ variable: "ADMIN_PASSWORD", problema: "sigue siendo la credencial de demostración" });

  return issues;
}

/**
 * En producción aborta el arranque si hay problemas; fuera de producción sólo
 * avisa, para no estorbar el desarrollo local.
 */
export function assertSafeConfig(env = process.env.NODE_ENV): void {
  const issues = findConfigIssues();
  if (issues.length === 0) return;

  const detalle = issues.map((i) => `  - ${i.variable}: ${i.problema}`).join("\n");

  if (env === "production") {
    throw new Error(
      `Configuración insegura para producción:\n${detalle}\n` +
      `Defínelas por entorno (en Azure, desde Key Vault) y vuelve a desplegar.`);
  }
  console.warn(`[config] Avisos de configuración (tolerados fuera de producción):\n${detalle}`);
}
