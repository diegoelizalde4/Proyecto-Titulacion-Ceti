# Guía de Contribución — CardioDetect

Convenciones de trabajo del equipo. Acordadas en **Sprint 0**. Ver el plan completo en
[`docs/PLAN_DESARROLLO.md`](docs/PLAN_DESARROLLO.md).

## Estructura del monorepo

```
ai/        Microservicio de IA (Python · FastAPI · ONNX)        → Diego E.
backend/   API REST (Laravel · PHP · PostgreSQL)                → Diego B.
web/       Plataforma del médico (React SPA)                    → Roman
mobile/    App del paciente (Kotlin · Android)                  → Roman
shared/    Recursos compartidos (design tokens)
docs/      Documentación: plan, contratos (api/, db/), maestro
```

## Flujo de Git

- Rama por tarea desde `master`: `feat/…`, `fix/…`, `docs/…`, `chore/…`.
  Ej.: `feat/web-dashboard-triaje`, `feat/ia-predict-endpoint`.
- **Nunca** se hace push directo a `master`. Todo entra vía **Pull Request**.
- Un PR necesita: **CI en verde** + **1 revisión** de otro integrante.
- Mantén los PR pequeños y enfocados a una tarea/issue del tablero.

### Mensajes de commit
Formato corto tipo *Conventional Commits*, en español, en infinitivo/imperativo:

```
tipo(alcance): descripción breve

feat(web): agrega pantalla de validación HITL
fix(ia): corrige conversión de píxeles a mV en derivación V6
docs(api): congela contrato OpenAPI v0.1
```
Tipos: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`.

## Tablero

- Issues y backlog en **GitHub Projects**. Nada se programa sin issue asociado.
- Estados: `Backlog → Ready → In progress → In review → Done`.
- Una tarea pasa a *Ready* solo si cumple la **Definition of Ready** (contrato/diseño listo,
  criterios de aceptación claros, dependencias desbloqueadas).

## Definition of Done
- [ ] Cumple criterios de aceptación / RF asociado.
- [ ] Pruebas escritas y en verde (CI).
- [ ] Respeta contratos (`docs/api/openapi.yaml`, `docs/api/ia-service.md`, `docs/db/`) y los diseños (incl. estados error/carga/vacío).
- [ ] Sin secretos en el código; cumple seguridad aplicable (RBAC/cifrado).
- [ ] Documentación tocada actualizada.
- [ ] Revisado y mergeado; issue cerrado.

## Contratos = fuente de verdad
Antes de codificar una integración, consulta y respeta:
- **API REST:** [`docs/api/openapi.yaml`](docs/api/openapi.yaml)
- **Servicio de IA:** [`docs/api/ia-service.md`](docs/api/ia-service.md)
- **Base de datos:** [`docs/db/ERD.md`](docs/db/ERD.md) · [`docs/db/schema.sql`](docs/db/schema.sql)
- **Diseño:** [`shared/design-tokens/tokens.json`](shared/design-tokens/tokens.json) + `*/diseno-figma/`

Cambiar un contrato = PR a su archivo + aviso al equipo (control de cambios).

## Secretos y entornos
- **Nunca** subir secretos. Cada componente trae un `.env.example`; el `.env` real es local y va en `.gitignore`.
- En la nube, los secretos viven en **Azure Key Vault**.
- Entorno local reproducible con `docker-compose` (ver `docs/PLAN_DESARROLLO.md` §7).

## Estándares por componente
| Componente | Lint / Formato | Pruebas |
|---|---|---|
| `ai/` | ruff / black | pytest |
| `backend/` | Laravel Pint | PHPUnit |
| `web/` | ESLint + Prettier | Vitest + Playwright |
| `mobile/` | ktlint | JUnit + Espresso |
