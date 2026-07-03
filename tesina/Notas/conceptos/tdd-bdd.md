---
tipo: concepto
titulo: TDD y BDD (estrategia de pruebas)
estado: 🟡 borrador
tags: [calidad, pruebas, backend]
---

# TDD y BDD en CardioDetect

> Dos enfoques de prueba complementarios que sostienen la calidad del backend y documentan el
> comportamiento esperado del sistema.

## TDD — Test-Driven Development (pruebas técnicas)
Pruebas **unitarias/de integración** escritas junto al código, centradas en unidades técnicas:
autenticación, RBAC, orquestación de la IA, validación de entradas. En el backend se usan **Vitest +
supertest** (`web/backend/tests/*.test.ts`): 9 pruebas que ejercitan el API directamente (login
correcto/incorrecto, `/me`, subida de estudio con IA mockeada, flujo de validación HITL). En el
frontend, **Vitest + Testing Library** (`Login.test.tsx`). Son rápidas y deterministas (la IA se
mockea; no requieren servicios externos).

## BDD — Behaviour-Driven Development (comportamiento clínico)
Describe el **comportamiento del sistema en lenguaje natural** (Gherkin, en español), legible por
personas no técnicas, y ejecutable. En `web/backend/tests/bdd/features/hitl.feature`:

```gherkin
Escenario: La IA prediagnostica y el médico autoriza
  Cuando subo una imagen de ECG del paciente
  Entonces el estudio queda "prediagnosticado" con una clase predicha
  Cuando autorizo el prediagnóstico
  Entonces el estudio queda "validado"
```

Se ejecuta con **Cucumber** (3 escenarios, 19 pasos): flujo HITL (autorizar/corregir) y emisión +
**firma** de receta (NOM-024). Los *step definitions* ejercitan el API real (compilado) con supertest.

## Por qué ambos
- **TDD** garantiza que las piezas técnicas funcionan y no se rompen (regresión).
- **BDD** documenta y verifica el **flujo clínico** como lo entiende el médico — sirve de puente entre
  requisitos y código, y de evidencia para la [[07-Pruebas-Resultados|validación]].

## Enlaces
- [[06-Desarrollo-Backend]] · [[cicd-despliegue]] · [[hitl]] · Plan §8 (estrategia de pruebas)
