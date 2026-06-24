---
tipo: componente
titulo: Componente — Infraestructura (Azure)
estado: 🔴 pendiente
tags: [componente, infra, azure, devops]
---

# Componente — Infraestructura (Azure)

> Nube y DevOps que sostienen el sistema. Despliegue en **Microsoft Azure** con CI/CD por componente.

## Recursos
- **App Service** — Backend Laravel.
- **Container Apps** (scale-to-zero) — microservicio de IA.
- **PostgreSQL Flexible Server** — base de datos.
- **Blob Storage** — imágenes de ECG.
- **Key Vault** — secretos. · **Container Registry** — imágenes Docker.

## Entornos y CI/CD
- Local (Docker Compose) → Staging → Producción.
- GitHub Actions: build + test + deploy por componente; secretos en Key Vault.
- IaC (Bicep/Terraform) si el tiempo lo permite; si no, scripts `az cli` documentados.

## Estado actual
🔴 No iniciado — sin recursos aprovisionados, sin CI/CD.

## Responsable
Diego Baca + Diego Elizalde.

## Enlaces
- Capítulo: [[08-Despliegue]] · Decisión: [[ADR-002-nube-azure]]
- Plan: [WS-6](../../../docs/PLAN_DESARROLLO.md) · [docker-compose.yml](../../../docker-compose.yml)
