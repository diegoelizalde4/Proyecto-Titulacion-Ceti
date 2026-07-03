# Contexto de sesión — App Móvil (CardioDetect)

> **Propósito:** handoff del prototipo móvil (paciente). Última actualización: **2026-07-03**.
> Ver también: [`expo-app/README.md`](expo-app/README.md), [`../web/CONTEXTO-WEB.md`](../web/CONTEXTO-WEB.md).

## 0. Qué se construyó
Prototipo móvil **del paciente** en **React Native + Expo (TypeScript)** (`mobile/expo-app/`), que
consume el **mismo backend** que la web. Ejecutado en web y **verificado conectando con el backend**.

**Decisión de stack (ADR-007):** el plan definía **Kotlin/Android**, pero el entorno no tiene
JDK/Gradle/Android SDK y se necesitaba *ejecutar y verificar* la conexión con el backend. Con
aprobación del usuario → **Expo/RN** (corre web/Android/iOS desde una base, testeable, CI-friendly). El
scaffold Kotlin en `mobile/app/` es solo el template vacío de Android Studio; queda como referencia.

## 1. App (`mobile/expo-app/`)
- Pantallas: `LoginScreen`, `HomeScreen` (Inicio), `StudiesScreen`, `StudyDetailScreen`,
  `PrescriptionsScreen`, `Profile` (en `App.tsx`). Navegación por estado + **tabs** inferiores.
- `src/api.ts` — cliente del backend (`API_BASE`: web→`localhost:4000/api`, native→`10.0.2.2`/env).
- `src/upload.ts` — `expo-image-picker` → `POST /studies` (compatible web File + native uri).
- `src/theme.ts` — paleta de `mobile/diseno-figma` (consistente con la web).
- Tests (Jest/jest-expo): `src/api.test.ts` (fetch mockeado) + `components/ClassBadge.test.tsx`
  (lógica de etiquetas). **6 pass.** Typecheck OK (tests excluidos del tsc).

## 2. Backend — soporte de paciente (añadido esta sesión)
Para que el móvil conecte de verdad, se extendió `web/backend`:
- **Usuario paciente** sembrado (`config.patientUser`) vinculado al expediente de María López (`Patient.user_id`).
- Rutas `routes/me.ts`: `GET /me/profile`, `GET /me/studies`, `GET /me/prescriptions` (rol paciente).
- `POST /studies` y `GET /studies/:id` ahora **role-aware**: el paciente sube/ve lo suyo sin `patient_id`.
- Tests: `tests/patient.test.ts` (login paciente, ver/subir estudios propios, RBAC). Backend total: **14 pass**.

## 3. 🔐 Usuario paciente
`paciente@cardiodetect.local` / `Paciente2026!`.

## 4. Verificado (2026-07-03)
Login del paciente en la app (web) → `POST /api/auth/login 200` + `GET /api/me/studies 200`; Inicio con
"Hola, María López" + último estudio **Infarto (MI)**; detalle con confianza por clase + hallazgos
(aVR/V5) — todo desde el backend. Capturas tomadas con el preview.

## 5. CI/CD
Job **mobile** en `.github/workflows/ci.yml` (npm ci → typecheck → jest). Incluido en `needs` del deploy.

## 6. Pendientes / siguientes pasos
1. Registro de paciente (pantalla `02-registro`), estados error/carga/vacío de los diseños.
2. Captura por **cámara** (además de galería) + recorte del documento (escáner).
3. Notificaciones cuando el médico valida el estudio.
4. Build nativo (EAS) para APK; y decisión final Kotlin vs Expo para producción.
5. Cuando haya credenciales: desplegar backend en Azure y apuntar `EXPO_PUBLIC_API_URL`.
