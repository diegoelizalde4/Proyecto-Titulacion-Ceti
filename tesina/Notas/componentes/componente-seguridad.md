---
tipo: componente
titulo: Componente — Seguridad y cumplimiento (transversal)
estado: 🔴 pendiente
tags: [componente, seguridad, cumplimiento]
---

# Componente — Seguridad y cumplimiento (transversal)

> Línea transversal que atraviesa todos los componentes. No es un módulo aparte sino un conjunto
> de controles aplicados en backend, web, móvil e infraestructura.

## Controles
- **RBAC** (paciente/médico) + **JWT** corto con refresh.
- **Cifrado** en tránsito (HTTPS) y de campos sensibles/recetas (**≥128 bits**).
- **Firma electrónica simple** (segunda contraseña) para recetas — [[nom-024]].
- **Bitácora de auditoría inmutable** (`audit_log`) que registra cada acción HITL.
- Revisión **OWASP Top 10** como *gate* previo al despliegue.

## Estado actual
🔴 No iniciado — se diseña desde el día 1 (principio del plan), se implementa con el backend.

## Responsable
Diego Baca (Backend + Seguridad).

## Enlaces
- Capítulos: [[06-Desarrollo-Backend]] · [[08-Despliegue]]
- Relacionados: [[nom-024]] · [[hitl]] · Plan: [WS-7](../../../docs/PLAN_DESARROLLO.md)
