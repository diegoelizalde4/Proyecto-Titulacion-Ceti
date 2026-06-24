---
tipo: capitulo
capitulo: 6
subcapitulo: b
titulo: Desarrollo — Backend y API
estado: 🔴 pendiente
actualizado: 2026-06-22
---

# Capítulo 6b — Desarrollo: Backend y API

> Backend Laravel + PostgreSQL que orquesta todo el flujo y aplica seguridad/cumplimiento.
> Fuente: [WS-3 del Plan](../../docs/PLAN_DESARROLLO.md).

## 6b.1 Visión general
![[componente-backend]]

## 6b.2 Esquema de base de datos y migraciones
<!-- Implementación del ERD (§6.1). Seeders del Cuadro Básico de Medicamentos. -->

## 6b.3 Autenticación y RBAC
<!-- JWT + roles paciente/médico. RNF-03. -->

## 6b.4 Endpoints por dominio
<!-- auth, pacientes/expedientes, estudios (upload a Blob), inferencia (orquesta IA),
     validación HITL, recetas (NOM-024) + firma, bitácora. -->

## 6b.5 Integración con el microservicio de IA
<!-- Laravel recibe imagen → Blob → llama FastAPI → persiste predicción + anomalías. -->

## 6b.6 Seguridad y cumplimiento
![[componente-seguridad]]
![[nom-024]]

## Referencias cruzadas
- Plan: [WS-3](../../docs/PLAN_DESARROLLO.md) · Contrato API: §6.2
- Decisión: [[ADR-003-backend-laravel]]
