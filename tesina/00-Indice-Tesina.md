---
tipo: MOC
titulo: Índice de la Tesina — CardioDetect
estado: 🟡 borrador
actualizado: 2026-06-22
---

# 📑 Índice de la Tesina — CardioDetect

> Mapa de contenido (MOC) navegable de la memoria recepcional. Punto de entrada del vault.
> Documento maestro de referencia: [CardioDetect_Proyecto.md](../docs/CardioDetect_Proyecto.md) ·
> Plan de desarrollo: [PLAN_DESARROLLO.md](../docs/PLAN_DESARROLLO.md)

## Capítulos

| # | Capítulo | Estado |
|---|---|---|
| 0 | [[00-Preliminares]] — resumen, abstract, palabras clave | 🟢 |
| 1 | [[01-Introduccion]] — contexto, problemática, justificación, objetivos | 🟢 |
| 2 | [[02-Marco-Teorico]] — ECG, ML, HITL, NOM-024, estado del arte | 🟢 |
| 3 | [[03-Metodologia]] — metodología, stack, arquitectura, seguridad, QA | 🟢 |
| 4 | [[04-Analisis-Requerimientos]] — RF/RNF, casos de uso, factibilidad | 🔴 |
| 5 | [[05-Diseno]] — arquitectura, ERD, contratos, UI/UX, pipeline | 🔴 |
| 6a | [[06-Desarrollo-IA]] — pipeline por capas, modelo, FastAPI/ONNX | 🟡 |
| 6b | [[06-Desarrollo-Backend]] — Laravel, API, BD, seguridad | 🔴 |
| 6c | [[06-Desarrollo-Web-Movil]] — React (médico) + Kotlin (paciente) | 🔴 |
| 7 | [[07-Pruebas-Resultados]] — QA, métricas del modelo, UAT | 🔴 |
| 8 | [[08-Despliegue]] — Azure, CI/CD | 🔴 |
| 9 | [[09-Conclusiones]] — logros, trabajo futuro | 🔴 |
| 10 | [[10-Referencias-Anexos]] — bibliografía y anexos | 🔴 |

## Notas de conocimiento

### Conceptos
- [[ecg]] · [[hitl]] · [[pipeline-por-capas]] · [[calibracion-fisica]]
- [[feature-engineering-clinico]] · [[xgboost]] · [[onnx]] · [[dataset-khan-hussain]] · [[nom-024]]
- [[limitaciones-validez]] · [[ml-vs-deep-learning]] · [[compuerta-validez-senal]]
- [[tdd-bdd]] · [[cicd-despliegue]]

### Decisiones de arquitectura (ADR)
- [[ADR-001-clasificador-xgboost]] · [[ADR-002-nube-azure]]
- [[ADR-003-backend-laravel]] · [[ADR-004-contratos-primero]] · [[ADR-005-prioridad-recall]]
- [[ADR-006-backend-node-referencia]] · [[ADR-007-movil-expo-referencia]]

### Componentes
- [[componente-ia]] · [[componente-backend]] · [[componente-web]] · [[componente-movil]]
- [[componente-infraestructura]] · [[componente-seguridad]]

## Proceso
- 📓 [[Bitacora/README|Bitácora de desarrollo]] — diario por sprint.

## Leyenda de estados
🔴 pendiente · 🟡 borrador · 🟢 revisado
