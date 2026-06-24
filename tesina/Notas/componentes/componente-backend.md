---
tipo: componente
titulo: Componente — Backend / API REST
estado: 🔴 pendiente
tags: [componente, backend, laravel]
---

# Componente — Backend / API REST

> **Laravel (PHP) + PostgreSQL.** Orquesta el flujo completo, persiste datos y aplica
> seguridad/cumplimiento. Es el integrador del sistema.

## Responsabilidades
- API REST documentada (OpenAPI) por dominio: auth, pacientes/expedientes, estudios, inferencia,
  validación HITL, recetas (NOM-024), bitácora.
- Recibir imagen → subir a Blob → llamar al [[componente-ia]] → persistir predicción + anomalías.
- Auth JWT + RBAC (paciente/médico), cifrado ≥128 bits, bitácora de auditoría inmutable.

## Estado actual
🔴 No iniciado — sin proyecto, sin esquema de BD, sin API.

## Responsable
Diego Baca (Backend + Seguridad).

## Enlaces
- Capítulo: [[06-Desarrollo-Backend]] · Decisión: [[ADR-003-backend-laravel]]
- Relacionados: [[componente-seguridad]] · [[nom-024]] · Plan: [WS-3](../../../docs/PLAN_DESARROLLO.md)
