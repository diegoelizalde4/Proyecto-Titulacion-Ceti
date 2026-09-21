// Configuración por variables de entorno (con defaults para desarrollo local).
export const config = {
  port: Number(process.env.PORT ?? 4000),
  jwtSecret: process.env.JWT_SECRET ?? "dev-secret-cardiodetect-change-me",
  accessTtlSec: Number(process.env.ACCESS_TTL_SEC ?? 900), // 15 min
  refreshTtlSec: Number(process.env.REFRESH_TTL_SEC ?? 60 * 60 * 24 * 7),
  // URL del microservicio de IA (FastAPI). En docker-compose: http://ia:8000
  iaUrl: process.env.IA_URL ?? "http://localhost:8000",
  iaServiceKey: process.env.IA_SERVICE_KEY ?? "",
  // Espera máxima por la IA. El análisis tarda menos de 1 s; si no responde en este
  // tiempo el estudio queda "no_procesado" en lugar de dejar al médico esperando.
  iaTimeoutMs: Number(process.env.IA_TIMEOUT_MS ?? 20_000),
  // Persistencia: si hay DATABASE_URL se usa PostgreSQL; si no, almacén en memoria.
  databaseUrl: process.env.DATABASE_URL ?? "",
  // Directorio donde se guardan las imágenes y adjuntos cuando no hay Blob Storage.
  imageDir: process.env.IMAGE_DIR ?? "./data/uploads",
  // Azure Blob Storage (identidad administrada). Si se define, sustituye al disco.
  azureStorageAccount: process.env.AZURE_STORAGE_ACCOUNT ?? "",
  // Contenedor de las fotos de ECG (en Azure caducan a los 90 días) y del expediente.
  ecgContainer: process.env.ECG_CONTAINER ?? "ecg",
  filesContainer: process.env.FILES_CONTAINER ?? "expedientes",
  // Zona horaria del consultorio: el horario del médico y las citas se leen en ella.
  clinicTimeZone: process.env.CLINIC_TIMEZONE ?? "America/Mexico_City",
  // Vida del enlace firmado con el que el navegador descarga la imagen del ECG.
  imageTokenTtlSec: Number(process.env.IMAGE_TOKEN_TTL_SEC ?? 600), // 10 min
  // Autenticación en dos pasos (TOTP: Google Authenticator y similares).
  mfaIssuer: process.env.MFA_ISSUER ?? "CardioDetect",
  // Vida del token intermedio entre la contraseña y el código del autenticador.
  mfaTokenTtlSec: Number(process.env.MFA_TOKEN_TTL_SEC ?? 600), // 10 min
  // Clave para cifrar los secretos TOTP en la base. Vacía = se deriva de JWT_SECRET.
  mfaEncryptionKey: process.env.MFA_ENCRYPTION_KEY ?? "",
  // Vigencia del código con el que el paciente dado de alta por el médico activa su cuenta.
  activationTtlDays: Number(process.env.ACTIVATION_TTL_DAYS ?? 7),
  // Orígenes permitidos (CORS). Vacío = permitir todos (sólo desarrollo).
  corsOrigins: (process.env.CORS_ORIGINS ?? "").split(",").map((s) => s.trim()).filter(Boolean),
  // Usuario especial de acceso (sembrado al iniciar). Cambiable por entorno.
  specialUser: {
    email: process.env.SPECIAL_USER_EMAIL ?? "diego@cardiodetect.local",
    password: process.env.SPECIAL_USER_PASSWORD ?? "CardioDetect2026!",
    signaturePassword: process.env.SPECIAL_USER_SIGNATURE ?? "Firma2026!",
    fullName: process.env.SPECIAL_USER_NAME ?? "Dr. Diego Elizalde",
  },
  // Administrador: da de alta médicos y reparte pacientes. Accede con segundo factor.
  adminUser: {
    email: process.env.ADMIN_EMAIL ?? "admin@cardiodetect.local",
    password: process.env.ADMIN_PASSWORD ?? "Admin2026!",
    fullName: process.env.ADMIN_NAME ?? "Administración CardioDetect",
  },
  // Usuario paciente (para la app móvil). Vinculado a un expediente sembrado.
  patientUser: {
    email: process.env.PATIENT_USER_EMAIL ?? "paciente@cardiodetect.local",
    password: process.env.PATIENT_USER_PASSWORD ?? "Paciente2026!",
    fullName: process.env.PATIENT_USER_NAME ?? "María López Hernández",
  },
};
