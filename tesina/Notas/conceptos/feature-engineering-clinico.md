---
tipo: concepto
titulo: Feature engineering clínico (neurokit2)
estado: 🟡 borrador
tags: [ia, features, senal]
---

# Feature engineering clínico

> Extracción de **~360 características clínicamente interpretables** a partir de las señales 1D
> reconstruidas, usando la librería `neurokit2`.

## Detalle
- Variables como frecuencia cardiaca (FC) e intervalos **PR, QRS, QT** y segmento **ST**, entre otras.
- Se guarda un `baseline.json` con la **media y desviación** de la clase Normal, que alimenta el
  localizador de anomalías por **z-score** (`|z| ≥ 2`).

## Por qué importa en CardioDetect
Las features interpretables hacen que el modelo sea explicable ante un médico (vía SHAP) y dan
soporte directo al resaltado de anomalías que ve el especialista en el flujo [[hitl]].

## Enlaces
- Parte de: [[pipeline-por-capas]] · Alimenta: [[xgboost]] · Capítulo: [[06-Desarrollo-IA]]
