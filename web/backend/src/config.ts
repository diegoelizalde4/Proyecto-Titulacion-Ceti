// Configuración por variables de entorno (con defaults para desarrollo local).
export const config = {
  port: Number(process.env.PORT ?? 4000),
  jwtSecret: process.env.JWT_SECRET ?? "dev-secret-cardiodetect-change-me",
  accessTtlSec: Number(process.env.ACCESS_TTL_SEC ?? 900), // 15 min
  refreshTtlSec: Number(process.env.REFRESH_TTL_SEC ?? 60 * 60 * 24 * 7),
  // URL del microservicio de IA (FastAPI). En docker-compose: http://ia:8000
  iaUrl: process.env.IA_URL ?? "http://localhost:8000",
  iaServiceKey: process.env.IA_SERVICE_KEY ?? "",
  // Usuario especial de acceso (sembrado al iniciar). Cambiable por entorno.
  specialUser: {
    email: process.env.SPECIAL_USER_EMAIL ?? "diego@cardiodetect.local",
    password: process.env.SPECIAL_USER_PASSWORD ?? "CardioDetect2026!",
    signaturePassword: process.env.SPECIAL_USER_SIGNATURE ?? "Firma2026!",
    fullName: process.env.SPECIAL_USER_NAME ?? "Dr. Diego Elizalde",
  },
  // Usuario paciente (para la app móvil). Vinculado a un expediente sembrado.
  patientUser: {
    email: process.env.PATIENT_USER_EMAIL ?? "paciente@cardiodetect.local",
    password: process.env.PATIENT_USER_PASSWORD ?? "Paciente2026!",
    fullName: process.env.PATIENT_USER_NAME ?? "María López Hernández",
  },
};
