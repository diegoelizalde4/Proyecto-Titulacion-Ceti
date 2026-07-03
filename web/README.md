# CardioDetect — Plataforma web (backend + frontend)

Panel clínico web (React) + API de referencia (Node/Express/TypeScript) que **orquesta el
microservicio de IA** (FastAPI en `../ai`). Implementa el contrato congelado
[`docs/api/openapi.yaml`](../docs/api/openapi.yaml).

> **Stack:** el plan definía Laravel; como el entorno de desarrollo no tiene PHP, el backend se
> construyó en **Node/Express/TS implementando el MISMO contrato OpenAPI**. Baca puede sustituirlo por
> Laravel detrás del mismo contrato sin tocar el frontend.

## Estructura
```
web/
  backend/    API Node/Express/TS (in-memory store, JWT, orquesta la IA)
  frontend/   SPA React + Vite + TS (login → panel → pacientes → estudio HITL → receta)
  docker-compose.yml   IA + backend + frontend
```

## 🔐 Usuario especial de acceso
| Campo | Valor |
|---|---|
| Correo | `diego@cardiodetect.local` |
| Contraseña | `CardioDetect2026!` |
| Contraseña de firma (recetas) | `Firma2026!` |

Configurable por entorno (`SPECIAL_USER_*`, ver `backend/.env.example`).

## ▶️ Entorno de pruebas local

### Opción A — Docker Compose (todo junto)
Requiere el modelo entrenado en `ai/outputs/model/` (`model.pkl`, `baseline.json`).
```bash
cd web
docker compose up --build
```
- Web: <http://localhost:5173>
- Backend: <http://localhost:4000/health> → `{"status":"ok","ia_connected":true}`
- IA: <http://localhost:8000/health>

### Opción B — Local sin Docker (3 terminales)
```bash
# 1) IA (FastAPI)
cd ai && .venv/Scripts/python -m uvicorn serve:app --port 8000

# 2) Backend (conecta con la IA)
cd web/backend && npm install && IA_URL=http://localhost:8000 npm run dev

# 3) Frontend
cd web/frontend && npm install && npm run dev   # abre http://localhost:5173
```
Entra con el usuario especial, abre un paciente → **Subir ECG** → verás el prediagnóstico **real**
que devuelve la IA y podrás **autorizar / denegar / corregir** (HITL).

## ✅ Pruebas (TDD + BDD)
```bash
cd web/backend
npm run test        # TDD — Vitest (auth, orquestación de IA, HITL)
npm run test:bdd    # BDD — Cucumber/Gherkin (features/hitl.feature)
cd ../frontend
npm run test        # TDD — Vitest + Testing Library (Login)
```
El pipeline de CI ([`.github/workflows/ci.yml`](../.github/workflows/ci.yml)) corre IA (pytest),
backend (TDD+BDD), frontend (test+build) y construye las imágenes Docker.

## ☁️ Despliegue a Azure (listo, pendiente de credenciales)
El job `deploy` del CI está **gated**: solo actúa cuando exista el secreto `AZURE_CREDENTIALS`.
Objetivo: **Azure Container Apps** (IA + backend, scale-to-zero) + **Static Web App / Storage** para el
frontend. Cuando tengas las credenciales:
1. Crea el secreto `AZURE_CREDENTIALS` en GitHub (Service Principal).
2. Completa los pasos `az containerapp up` en el job `deploy`.
3. En producción, sustituye el store en memoria por **PostgreSQL** y usa **Key Vault** para los secretos.
