---
tipo: ADR
id: ADR-001
titulo: XGBoost como clasificador base
estado: aceptada
fecha: 2026-06-22
decididores: Diego Elizalde
---

# ADR-001 — XGBoost como clasificador base

## Contexto
El clasificador opera sobre un vector de ~360 **features clínicas tabulares** (FC, PR, QRS, QT, ST…)
extraídas con neurokit2, con un dataset relativamente pequeño y la necesidad de **explicabilidad**
ante el médico (contexto [[hitl]]).

## Opciones consideradas
1. **XGBoost** — fuerte en datos tabulares, robusto con poca data, explicable vía SHAP.
2. **CNN 1D extremo a extremo** — potente pero exige más datos y es menos interpretable.
3. **Modelos lineales / SVM** — más simples pero menor capacidad.

## Decisión
Usar **XGBoost** como modelo base, con **CNN 1D opcional** como complemento solo si la accuracy
queda por debajo del umbral definido.

## Consecuencias
- ✅ Buen desempeño con pocos datos + interpretabilidad (SHAP) apta para contexto clínico.
- ✅ Export sencillo a [[onnx]] para servir en CPU < 5 s.
- ✅ **Bajo consumo de procesamiento**: modelo de pocos MB, inferencia en CPU en ms, **sin GPU** →
  menor costo/energía en la nube (Azure Container Apps *scale-to-zero*, mitiga R-03). Contraste con
  *deep learning* en [[ml-vs-deep-learning]].
- ⚠️ Depende de la calidad del [[feature-engineering-clinico]]; si las features fallan, el modelo no compensa.

## Enlaces
- Componente: [[componente-ia]] · Concepto: [[xgboost]] · [[ml-vs-deep-learning]] · Requerimiento: RNF-05
