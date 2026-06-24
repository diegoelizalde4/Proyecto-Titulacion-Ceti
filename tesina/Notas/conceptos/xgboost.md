---
tipo: concepto
titulo: XGBoost (clasificador)
estado: 🟡 borrador
tags: [ia, ml, modelo]
---

# XGBoost

> Algoritmo de **gradient boosting** sobre árboles de decisión, eficaz en datos tabulares como
> el vector de ~360 features clínicas de CardioDetect. Es el clasificador base del proyecto.

## Detalle
- Salida: 4 clases con confianza por clase —
  **MI** (infarto de miocardio), **HB** (latidos anormales), **PMI** (historial de infarto/post-MI),
  **Normal**.
- Interpretabilidad con **SHAP**; opción de **CNN 1D** complementaria si la accuracy queda
  por debajo del umbral.

## Por qué importa en CardioDetect
Sobre features interpretables, XGBoost ofrece buen desempeño con poca data y explicabilidad —
ambas críticas en un contexto clínico bajo [[hitl]]. Ver decisión [[ADR-001-clasificador-xgboost]].

## Enlaces
- Parte de: [[pipeline-por-capas]] · Resultados: [[07-Pruebas-Resultados]] · Export: [[onnx]]
