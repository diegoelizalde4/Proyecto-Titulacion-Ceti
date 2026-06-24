---
tipo: capitulo
capitulo: 5
titulo: Diseño del sistema
estado: 🔴 pendiente
actualizado: 2026-06-22
---

# Capítulo 5 — Diseño del sistema

> Cómo está concebido el sistema antes de programarlo. Aquí viven los contratos de integración
> (Sprint 0), que son el núcleo del trabajo en paralelo.

## 5.1 Arquitectura general (4 componentes)
<!-- Diagrama de arquitectura → Recursos/. Microservicio IA + Backend + Web + Móvil sobre Azure.
     Ver sección "Arquitectura" del doc maestro. -->
- [[componente-ia]] · [[componente-backend]] · [[componente-web]] · [[componente-movil]] · [[componente-infraestructura]]

## 5.2 Diseño de la base de datos (ERD)
<!-- Entidades: users, doctors/patients, studies, predictions, validations, prescriptions,
     prescription_items, medications_catalog, audit_log. Ver §6.1 del Plan. Insertar ERD. -->

## 5.3 Contrato de la API REST (OpenAPI)
<!-- Endpoints mínimos (§6.2 del Plan). Enlazar a docs/api/openapi.yaml cuando exista. -->

## 5.4 Contrato del microservicio de IA
<!-- POST /predict request/response (§6.3 del Plan). -->

## 5.5 Diseño de la interfaz (UI/UX)
<!-- 22 pantallas web + 25 móvil (normal/error/carga/vacío). Design tokens. Insertar capturas. -->

## 5.6 Diseño del pipeline de IA
![[pipeline-por-capas]]

## Referencias cruzadas
- Contratos: [Plan §6](../../docs/PLAN_DESARROLLO.md) · [Sprint 0](../../docs/SPRINT-0.md)
- Decisiones: [[ADR-002-nube-azure]] · [[ADR-003-backend-laravel]] · [[ADR-004-contratos-primero]]
