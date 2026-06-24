---
tipo: capitulo
capitulo: 8
titulo: Despliegue e infraestructura
estado: 🔴 pendiente
actualizado: 2026-06-22
---

# Capítulo 8 — Despliegue e infraestructura

> Cómo se lleva el sistema a la nube. Fuente: [WS-6 del Plan](../../docs/PLAN_DESARROLLO.md).

## 8.1 Infraestructura en Azure
![[componente-infraestructura]]
<!-- App Service (Laravel), Container Apps (IA, scale-to-zero), PostgreSQL Flexible Server,
     Blob Storage, Key Vault, Container Registry. -->

## 8.2 Entornos
<!-- Local (Docker Compose) → Staging → Producción. Ver §7 del Plan. -->

## 8.3 CI/CD
<!-- GitHub Actions: build + test + deploy por componente. Secretos en Key Vault. -->

## 8.4 Endurecimiento de seguridad
<!-- Revisión OWASP previa, HTTPS, rate limiting. -->

## Referencias cruzadas
- Plan: [WS-6 / F7](../../docs/PLAN_DESARROLLO.md) · [docker-compose.yml](../../docker-compose.yml)
- Decisión: [[ADR-002-nube-azure]]
