---
tipo: ADR
id: ADR-006
titulo: Backend de referencia en Node/Express (mismo contrato que Laravel)
estado: aceptada
fecha: 2026-07-02
decididores: Diego Elizalde (con aprobación del equipo)
---

# ADR-006 — Backend de referencia en Node/Express (mismo contrato que Laravel)

## Contexto
El plan y [[ADR-003-backend-laravel]] definen el backend en **Laravel (PHP)**. Al construir el
entorno de pruebas local (web + conexión con la IA), el entorno de desarrollo **no tenía PHP ni
Composer** instalados, pero sí Node y Docker. Se necesitaba un backend **funcional ya** para: (a)
demostrar la conexión real IA↔web, (b) montar CI/CD con TDD/BDD, y (c) desbloquear el frontend.

## Decisión
Construir una **implementación de referencia del backend en Node/Express/TypeScript** que respeta el
**mismo contrato OpenAPI congelado** (`docs/api/openapi.yaml`). No sustituye la decisión de Laravel:
como el contrato es la fuente de verdad, la versión Laravel de Baca puede **reemplazar** esta
implementación detrás del mismo contrato **sin tocar el frontend**.

## Opciones consideradas
1. **Node/Express + TS** (elegida) — corre nativo, rápido de iterar, TDD/BDD natural, listo para Azure.
2. **Laravel todo en Docker** — fiel al plan pero toda la tooling (composer/artisan/tests) dentro de
   contenedores; más lento de iterar y más pesado para el entorno local.
3. **Solo frontend + mock del API** (Prism) — no permite conexión real IA↔web ni usuario real.

## Consecuencias
- ✅ Backend funcional + entorno local con **IA real** verificado (subida de ECG → *MI* 0.92).
- ✅ El **contrato** sigue siendo la única fuente de verdad; el frontend es agnóstico del lenguaje.
- ✅ Base para TDD/BDD y CI/CD ([[tdd-bdd]], [[cicd-despliegue]]).
- ⚠️ Existen **dos posibles implementaciones** del backend (Node de referencia y Laravel objetivo);
  hay que decidir cuál va a producción y evitar divergencia — el contrato las mantiene alineadas.
- ⚠️ El store es **en memoria** (demo); producción requiere PostgreSQL (interfaz ya aislada).

## Enlaces
- [[componente-backend]] · [[ADR-003-backend-laravel]] · [[ADR-004-contratos-primero]]
- Código: [`web/backend/`](../../../web/backend/) · Contrato: `docs/api/openapi.yaml`
