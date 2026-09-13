# Contexto de sesión — Plataforma Web (CardioDetect)

> **Propósito:** handoff del componente web (backend + frontend) por si cortamos a media sesión.
> Responsable: **Diego Elizalde** (construido como demo/referencia). Última actualización: **2026-09-13**.
> El estado actual del despliegue está en [`../docs/CONTEXTO-SESION.md`](../docs/CONTEXTO-SESION.md).
> Ver también: [`../ai/CONTEXTO-IA.md`](../ai/CONTEXTO-IA.md), [`README.md`](README.md),
> [`../docs/api/openapi.yaml`](../docs/api/openapi.yaml).

## 0. Qué se construyó y por qué
Plataforma web completa **backend + frontend**, lista para desplegar en Azure (sin desplegar aún),
con **entorno de pruebas local** que conecta la **IA real** (FastAPI) con la web, un **usuario especial**
de acceso, **CI/CD** con pruebas **TDD y BDD**, y todo documentado.

**Decisión de stack (clave):** el plan definía backend **Laravel (PHP)**, pero el entorno no tiene
PHP/Composer. Con aprobación del usuario, el backend se construyó en **Node/Express/TypeScript
implementando el MISMO contrato OpenAPI** (`docs/api/openapi.yaml`). Baca puede sustituirlo por
Laravel detrás del mismo contrato sin tocar el frontend. Ver ADR-006 en la tesina.

## 1. Estructura (`web/`)
- **`backend/`** — Node/Express/TS. Store **en memoria** (demo; swap a PostgreSQL en prod). JWT + RBAC.
  - `src/routes/` — auth, patients, studies, medications, prescriptions (todos los endpoints del contrato).
  - `src/services/iaClient.ts` — **orquesta la IA**: reenvía la imagen a `POST {IA_URL}/predict`.
  - `src/store/memory.ts` — **siembra el usuario especial** + pacientes + Cuadro Básico + 1 estudio.
  - `tests/` — TDD (Vitest+supertest): `auth.test.ts`, `studies.test.ts` (IA mockeada). **9 pass**.
  - `tests/bdd/` — BDD (Cucumber/Gherkin ES): `features/hitl.feature` + steps (importan `dist/`). **3 escenarios / 19 steps**.
  - `Dockerfile` (multi-stage), `.env.example`, `cucumber.mjs`, `vitest.config.ts`.
- **`frontend/`** — React + Vite + TS. Paleta extraída de `diseno-figma/*.svg` (`src/theme.css`).
  - Páginas: `Login`, `Dashboard`, `Patients`, `Record` (expediente + subir ECG), `Study` (**HITL**).
  - `src/api.ts` (cliente), `src/auth.tsx` (contexto JWT). TDD: `Login.test.tsx` (**3 pass**). Build OK (178 KB).
  - `Dockerfile` (nginx) + `nginx.conf.template` (proxy `/api` y `/samples` → `${BACKEND_URL}`; HTTP/1.1, 20 MB).
- **`docker-compose.yml`** — IA + backend + frontend (el entorno local).
- **`README.md`** — cómo levantar (Docker o 3 terminales), usuario especial, pruebas, notas Azure.
- **`.github/workflows/ci.yml`** (en raíz) — jobs: IA pytest, backend TDD+BDD, frontend test+build,
  docker-build, y **deploy a Azure GATED** (solo actúa con el secreto `AZURE_CREDENTIALS`).

## 2. 🔐 Usuario especial (sembrado)
`diego@cardiodetect.local` / `CardioDetect2026!` · contraseña de firma `Firma2026!` (rol doctor).
Configurable con `SPECIAL_USER_*` (ver `backend/.env.example`).

## 3. Verificado en esta sesión (funciona end-to-end)
- Backend `/health` → `ia_connected: true` con la IA real levantada.
- Login usuario especial → 200; panel con 3 pacientes + badges de clase.
- **Subir ECG real por la web → backend → IA real → prediagnóstico MI 0.92** persistido.
- Pantalla **HITL**: imagen, confianza por clase, anomalías (z-score), y Autorizar/Denegar/Corregir →
  "Estudio validado" con clase final. **Verificado con capturas del preview.**
- Pruebas: backend 9 TDD + 3 BDD; frontend 3 TDD. Frontend compila.

## 4. Entorno / cómo correr
Ver [`README.md`](README.md). Local rápido: IA (`uvicorn serve:app --port 8000`) → backend
(`IA_URL=http://localhost:8000 npm run dev` en `web/backend`) → frontend (`npm run dev` en `web/frontend`).

## 4b. Explicabilidad en la pantalla de estudio (2026-07-03)
La pantalla `Study.tsx` **localiza y explica** los hallazgos:
- **Overlay sobre la imagen:** recuadros rojos con etiqueta (`lead · label`) posicionados con el
  `bbox` de cada anomalía (px→% usando el tamaño natural de la imagen).
- **Panel de análisis** debajo de la imagen (4 tarjetas): (1) *¿Dónde y qué es anómalo?* (valor medido
  vs. rango normal `mean±std`, dirección); (2) *¿Qué tan lejos de lo normal?* (barras de **z-score** con
  umbral |z|=3 + métricas de calidad); (3) *Señales obtenidas* (mini-gráficas SVG de las derivaciones
  anómalas + II de referencia, componente `SignalChart.tsx`); (4) *¿Cómo se reconoce el patrón?* (5 pasos).
- **IA:** `predict.py` ahora devuelve, además, `signals` (traza de las derivaciones anómalas + II) y
  campos por anomalía (`feature, value, normal_mean, normal_std, direction`). Aditivo al contrato.
  El backend (`iaClient.ts`, `types.ts`) los pasa; el estudio sembrado los trae sintéticos para la demo.

## 4c. Verificación en dos pasos y alta de pacientes (2026-09-13)
Detalle completo en [`../docs/cambios/2026-09-13-verificacion-y-alta-de-pacientes.md`](../docs/cambios/2026-09-13-verificacion-y-alta-de-pacientes.md).
- **Login del médico:** contraseña y después código de Google Authenticator en cada acceso. La primera
  vez `Login.tsx` muestra el QR y la clave. Backend: `auth/totp.ts`, `auth/secretBox.ts`,
  `services/mfa.ts`, `services/attempts.ts`, `routes/auth.ts`.
- **Nuevo paciente:** menú lateral → `pages/NewPatient.tsx` (`POST /api/patients`). Al terminar muestra
  el código de activación de la app; se regenera en «Datos del paciente» (`pages/record/PatientData.tsx`).
  Formulario compartido en `pages/record/patientForm.tsx`.
- **Visor de imágenes** del pipeline dentro de la página: `components/ImageViewer.tsx`.
- **Pruebas:** los helpers (`tests/helpers.ts`) firman la sesión directo; el flujo con TOTP está en
  `tests/auth.test.ts` y `tests/altaPaciente.test.ts`.
- **Preview local:** en Windows `tsx watch` se colgó sin salida; usar `web-backend-sinwatch` de
  `.claude/launch.json`.
- **Usuario especial:** en local, `diego@cardiodetect.local` configura su autenticador en el primer
  acceso (el almacén en memoria lo olvida al reiniciar).

## 5. Pendientes / siguientes pasos
1. ~~Desplegar en Azure~~ (hecho el 2026-09-12; ver `docs/CONTEXTO-SESION.md`).
2. ~~PostgreSQL~~ (hecho: `store/postgres.ts`).
3. Pantalla para restablecer el autenticador de un usuario (hoy se hace en la base, ver `docs/SEGURIDAD.md` §0.1).
4. Firma de recetas con TOTP y verificación de cédula (modelo de `docs/SEGURIDAD.md`).
5. Completar pantallas faltantes de los diseños (estados de error/carga/vacío).
6. Endurecer seguridad (rate limiting del paso de contraseña, Key Vault, refresh token store).
