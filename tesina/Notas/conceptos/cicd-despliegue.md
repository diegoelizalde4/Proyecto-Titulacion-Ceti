---
tipo: concepto
titulo: CI/CD y despliegue
estado: 🟡 borrador
tags: [devops, ci, azure, despliegue]
---

# CI/CD y despliegue

> Integración y entrega continuas: cada cambio se prueba automáticamente y queda listo para desplegar.

## Pipeline de CI (`.github/workflows/ci.yml`)
En cada *push*/PR a `master` corren en paralelo:
1. **IA** — `pytest` del pipeline de Python.
2. **Backend** — typecheck + **TDD** (Vitest) + **BDD** (Cucumber) — ver [[tdd-bdd]].
3. **Frontend** — typecheck + test + build de producción.
4. **docker-build** — construye las imágenes Docker del backend y frontend (verifica que compilan).

Nada se integra a `master` sin que estos jobs estén en verde (Definition of Done del plan §9).

## Entorno de pruebas local (`web/docker-compose.yml`)
Levanta **IA + backend + frontend** juntos (`docker compose up --build`), o en 3 terminales sin
Docker. El backend expone `/health` con `ia_connected`, confirmando la **conexión real IA↔web**. Se
verificó el flujo completo: login → subir ECG → prediagnóstico real de la IA → validación HITL.

## Despliegue a Azure (listo, gated)
El job `deploy` está **preparado pero no se ejecuta** hasta que exista el secreto `AZURE_CREDENTIALS`
(Service Principal). Objetivo (según el plan, WS-6):
- **Azure Container Apps** (scale-to-zero, CPU) para **IA** y **backend** — coherente con el bajo costo
  de [[ml-vs-deep-learning|ML clásico sobre CPU]].
- **Static Web App / Blob Storage** para el **frontend**.
- **PostgreSQL Flexible Server** (sustituye el store en memoria) y **Key Vault** para secretos.

Cuando lleguen las credenciales, basta crear el secreto y completar los pasos `az containerapp up`.

## Enlaces
- [[06-Desarrollo-Backend]] · [[tdd-bdd]] · [[componente-infraestructura]] · Plan WS-6/WS-8
