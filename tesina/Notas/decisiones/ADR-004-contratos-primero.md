---
tipo: ADR
id: ADR-004
titulo: "Contratos primero" antes de programar features
estado: aceptada
fecha: 2026-06-22
decididores: Diego Elizalde (PM)
---

# ADR-004 — "Contratos primero" antes de programar features

## Contexto
Tres integrantes deben trabajar en paralelo sobre 4 componentes interdependientes. Programar
features sin interfaces estables provocaría bloqueos mutuos y retrabajo.

## Opciones consideradas
1. **Congelar contratos en Sprint 0** (ERD + OpenAPI + contrato `/predict`) y trabajar contra *mocks*.
2. **Empezar a codificar features** e integrar al final ("big bang integration").

## Decisión
Adoptar **"contratos primero"**: en Sprint 0 se congelan (a) esquema de BD, (b) contrato de API REST
(OpenAPI) y (c) contrato del microservicio de IA. Con eso, cada quien avanza contra mocks.

## Consecuencias
- ✅ Desbloquea el trabajo en paralelo de los 3 integrantes desde el inicio.
- ✅ Reduce retrabajo de integración; habilita pruebas de contrato.
- ⚠️ Exige disciplina: cambiar un contrato congelado tiene costo y pasa por control de cambios.

## Enlaces
- Capítulo: [[03-Metodologia]] · Fuente: [Plan §2 y §6](../../../docs/PLAN_DESARROLLO.md) · [Sprint 0](../../../docs/SPRINT-0.md)
