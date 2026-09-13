import request from "supertest";
import { createApp } from "../src/app.js";
import { config } from "../src/config.js";
import { store } from "../src/store/index.js";
import { signAccess } from "../src/auth/jwt.js";

export const app = createApp();

/** Primer paso del acceso (correo y contraseña). */
export async function login(email = config.specialUser.email, password = config.specialUser.password) {
  const res = await request(app).post("/api/auth/login").send({ email, password });
  return res;
}

// El acceso completo (contraseña + autenticador) se prueba en auth.test.ts. El
// resto de las pruebas parte de una sesión ya iniciada: firmar el token evita
// repetir el segundo factor, cuyos códigos no pueden reutilizarse en 30 s.
async function sessionFor(email: string): Promise<string> {
  const user = await store.findUserByEmail(email);
  if (!user) throw new Error(`Usuario sembrado no encontrado: ${email}`);
  return signAccess(user);
}

/** Sesión del médico sembrado. */
export const authToken = () => sessionFor(config.specialUser.email);

/** Sesión del paciente sembrado (app móvil). */
export const patientToken = () => sessionFor(config.patientUser.email);
