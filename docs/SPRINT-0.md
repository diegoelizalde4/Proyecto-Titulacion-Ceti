# Sprint 0 — Cimientos

> Objetivo: dejar todo listo para programar en paralelo sin bloqueos. **No se construyen
> features todavía.** Ver el plan en [`PLAN_DESARROLLO.md`](PLAN_DESARROLLO.md) §5 y §11.

## Tablero de entregables

| # | Entregable | Estado | Responsable | Artefacto |
|---|---|---|---|---|
| 1 | Contrato de API (OpenAPI) congelado | ✅ | Diego B. / Diego E. | [`api/openapi.yaml`](api/openapi.yaml) |
| 2 | Contrato del servicio de IA | ✅ | Diego E. | [`api/ia-service.md`](api/ia-service.md) |
| 3 | Esquema de BD (ERD + SQL) | ✅ | Diego B. | [`db/ERD.md`](db/ERD.md) · [`db/schema.sql`](db/schema.sql) |
| 4 | Design tokens compartidos | ✅ | Roman | [`../shared/design-tokens/tokens.json`](../shared/design-tokens/tokens.json) |
| 5 | Convenciones de Git / contribución | ✅ | Diego E. | [`../CONTRIBUTING.md`](../CONTRIBUTING.md) |
| 6 | Entorno local (compose + .env) | ✅ | Diego B. | [`../docker-compose.yml`](../docker-compose.yml) · [`../.env.example`](../.env.example) |
| 7 | Carpeta/README del backend | ✅ | Diego B. | [`../backend/README.md`](../backend/README.md) |
| 8 | Scaffolds que compilan (4 repos) | ⬜ | cada uno | requiere toolchain local* |
| 9 | CI mínimo (lint + test) | ⬜ | Diego B. | `.github/workflows/*` |
| 10 | Tablero con backlog priorizado | ⬜ | Diego E. (PM) | GitHub Projects |
| 11 | Migraciones iniciales (Laravel) | ⬜ | Diego B. | a partir de `db/schema.sql` |
| 12 | Mocks de API para frontends | ⬜ | Roman | Prism/MSW desde `openapi.yaml` |

\* Requieren herramientas instaladas en cada máquina (composer/PHP, Node, Android Studio, Python) y se hacen en cada repo.

## Lo que queda (acciones del equipo)

Estos pasos necesitan ejecutar herramientas locales o servicios externos; quedan asignados:

- **Scaffolds (8):**
  - `backend/`: `composer create-project laravel/laravel .`
  - `web/`: `npm create vite@latest . -- --template react-ts`
  - `mobile/`: proyecto nuevo en Android Studio (Jetpack Compose).
  - `ai/`: ya tiene base; falta `Dockerfile` + app FastAPI (`main.py` con `/health` y `/predict`).
- **CI (9):** workflow por componente (lint + test) en `.github/workflows/`.
- **Tablero (10):** crear GitHub Project, cargar el backlog de F1–F8 como issues y planear Sprint 1.
- **Migraciones (11):** traducir `schema.sql` a migraciones de Laravel.
- **Mocks (12):** levantar mock server desde `openapi.yaml` para que web/móvil avancen sin backend real.

## Exit criteria del Sprint 0
Los 3 integrantes pueden trabajar sin bloquearse mutuamente: contratos congelados, tokens
compartidos, entorno local reproducible y backlog planeado para Sprint 1.
