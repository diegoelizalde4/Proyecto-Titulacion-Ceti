---
tipo: ADR
id: ADR-003
titulo: Laravel + PostgreSQL para el backend
estado: aceptada
fecha: 2026-06-22
decididores: Diego Baca
---

# ADR-003 — Laravel + PostgreSQL para el backend

## Contexto
Se requiere un backend que exponga una API REST segura, orqueste la IA, gestione datos clínicos
relacionales y aplique cumplimiento (NOM-024, RBAC, auditoría) con la experiencia del equipo.

## Opciones consideradas
1. **Laravel (PHP) + PostgreSQL** — ecosistema maduro (auth, migraciones, validación), familiar.
2. **Node/NestJS** o **Django** — válidos, pero menor familiaridad o conveniencia para el equipo.

## Decisión
**Laravel + PostgreSQL**, con JWT + RBAC, migraciones/seeders (Cuadro Básico) y Swagger/OpenAPI.

## Consecuencias
- ✅ Productividad alta: auth, ORM, validación y testing (PHPUnit) integrados.
- ✅ PostgreSQL relacional encaja con el ERD (expedientes, recetas estructuradas, auditoría).
- ⚠️ El backend es el integrador → punto único de orquestación; cuidar su disponibilidad.

## Enlaces
- Componente: [[componente-backend]] · Capítulo: [[06-Desarrollo-Backend]] · Contrato API: §6.2 del Plan
