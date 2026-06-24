---
tipo: componente
titulo: Componente — Microservicio de IA
estado: 🟡 borrador
tags: [componente, ia, python]
---

# Componente — Microservicio de IA

> **Python (FastAPI + ONNX).** Recibe una imagen de ECG y devuelve clase predicha, confianza por
> clase y anomalías. Es el componente más maduro del proyecto. Código en [`ai/`](../../../ai/).

## Responsabilidades
- Ejecutar el [[pipeline-por-capas]] completo (detección → calibración → 1D → features → clasificación → anomalías).
- Exponer `POST /predict` según el contrato de IA (§6.3 del Plan).
- Servir el modelo [[xgboost]] exportado a [[onnx]] en < 5 s CPU (RNF-05).

## Estado actual
🟡 Parcial — scripts base vigentes (`ecg_layered_analyzer`, `ecg_physical`, `ecg_inference`,
`process_single_ecg`, `build_ecg_dataset`). Falta: dataset supervisado consolidado, modelo
entrenado, servicio FastAPI y export ONNX. Hay arnés de pruebas de degradación reciente.

## Responsable
Diego Elizalde (PM + IA).

## Enlaces
- Capítulo: [[06-Desarrollo-IA]] · Decisión: [[ADR-001-clasificador-xgboost]]
- Plan: [WS-2](../../../docs/PLAN_DESARROLLO.md)
