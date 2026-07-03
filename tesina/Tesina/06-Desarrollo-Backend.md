---
tipo: capitulo
capitulo: 6
subcapitulo: b
titulo: Desarrollo — Backend y API
estado: 🟡 borrador
actualizado: 2026-07-02
---

# Capítulo 6b — Desarrollo: Backend y API

> Backend que orquesta el flujo clínico y aplica seguridad/cumplimiento, implementando el contrato
> congelado [`docs/api/openapi.yaml`](../../docs/api/openapi.yaml). Fuente: [WS-3 del Plan](../../docs/PLAN_DESARROLLO.md).

## 6b.1 Visión general
![[componente-backend]]

> **Nota de stack (ADR-006):** el plan definía **Laravel (PHP)**, pero se construyó una
> **implementación de referencia en Node/Express/TypeScript** que respeta el **mismo contrato
> OpenAPI**. Esto permitió tener un backend funcional y un entorno de pruebas local con la IA real; la
> versión Laravel puede reemplazarla detrás del mismo contrato. Ver [[ADR-006-backend-node-referencia]].

## 6b.2 Modelo de datos (store) y siembra
El estado vive tras una interfaz de repositorio (`store/`), **en memoria** para el entorno local
(sustituible por PostgreSQL en producción). Se siembra el **usuario especial** (médico), pacientes de
ejemplo, el subconjunto del **Cuadro Básico de Medicamentos** y un estudio ya prediagnosticado para
demostrar el flujo HITL.

## 6b.3 Autenticación y RBAC
JWT (access + refresh) con `scrypt` para el hash de contraseñas (stdlib, sin dependencias). Middleware
`requireAuth` + `requireDoctor` (RBAC, RNF-03). Cada paciente/estudio se filtra por `doctor_id`.

## 6b.4 Endpoints por dominio
Implementados todos los del contrato: `auth` (login/refresh/logout/me), `patients`
(lista + expediente, RBAC), `studies` (subida + detalle + **validación HITL**), `medications`
(catálogo), `prescriptions` (crear + **firmar** con segunda contraseña, NOM-024). Bitácora de auditoría
en cada acción sensible (login, validación, firma).

## 6b.5 Integración con el microservicio de IA
Al subir un estudio (`POST /studies`), el backend reenvía la imagen a `POST {IA_URL}/predict`
(`services/iaClient.ts`), recibe la predicción del [[compuerta-validez-senal|contrato de IA]] y la
**persiste** en el estudio (clase, confianzas, anomalías). Se verificó **end-to-end con la IA real**:
subir un ECG desde la web devolvió *MI* con confianza 0.92.

## 6b.6 Seguridad y cumplimiento
![[componente-seguridad]]
![[nom-024]]

## 6b.7 Pruebas (TDD + BDD) y CI/CD
- **TDD** (Vitest + supertest): autenticación, orquestación de IA (mockeada) y flujo HITL — 9 pruebas.
- **BDD** (Cucumber/Gherkin en español): `features/hitl.feature` describe el flujo clínico en lenguaje
  natural (autorizar/corregir prediagnóstico, emitir y firmar receta) — 3 escenarios, 19 pasos.
- **CI/CD** (`.github/workflows/ci.yml`): corre IA (pytest), backend (TDD+BDD), frontend (test+build),
  construye imágenes Docker y tiene un job de **despliegue a Azure gated** (activo al configurar el
  secreto `AZURE_CREDENTIALS`). Ver [[tdd-bdd]] y [[cicd-despliegue]].

## Referencias cruzadas
- Código: [`web/backend/`](../../web/backend/) · Entorno local: [`web/README.md`](../../web/README.md)
- Plan: [WS-3](../../docs/PLAN_DESARROLLO.md) · Contrato API: `docs/api/openapi.yaml`
- Decisiones: [[ADR-003-backend-laravel]] · [[ADR-006-backend-node-referencia]]
