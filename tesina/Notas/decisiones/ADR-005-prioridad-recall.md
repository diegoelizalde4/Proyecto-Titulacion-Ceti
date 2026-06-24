---
tipo: ADR
id: ADR-005
titulo: Priorizar recall (sensibilidad) en el clasificador
estado: aceptada
fecha: 2026-06-24
decididores: Diego Elizalde
---

# ADR-005 — Priorizar recall (sensibilidad) en el clasificador

## Contexto
CardioDetect es una herramienta de **tamizaje** (*screening*) clínico bajo [[hitl]]. En medicina, el
costo de un **falso negativo** (declarar "Normal" a un paciente que sí tiene un infarto) es **mucho
mayor** que el de un falso positivo (mandar a revisión a un sano). El **recall** —llamado
**sensibilidad** en medicina— mide exactamente la fracción de enfermos que el modelo **sí** detecta.

La literatura de *machine learning* médico es consistente: cuando el costo del falso negativo es alto,
se debe **priorizar la sensibilidad**, incluso a costa de algo de precisión, usando *cost-sensitive
learning* (CSL) y **ajuste de umbral** (*threshold moving*). La revisión de **Araf, Idri y Chairi
(2024)** sobre CSL en datos médicos desbalanceados confirma que los métodos sensibles al costo y el
*thresholding* son el enfoque dominante para mitigar el desbalance cuando los errores tienen costos
asimétricos. El paradigma [[hitl]] **absorbe** los falsos positivos: uno solo genera una revisión
médica adicional, que es justamente el flujo de validación previsto.

## Opciones consideradas
1. **Optimizar accuracy** a secas — riesgo de "esconder" falsos negativos en clases peligrosas (MI).
2. **Priorizar recall con enfoque sensible al costo** — pesos de clase + ajuste de umbral, reportando
   sensibilidad por clase con intervalos de confianza.
3. Ignorar el desbalance — descartado: penaliza a las clases minoritarias.

## Decisión
**Priorizar recall (sensibilidad)**, en especial para **MI** (la clase cuya omisión es más peligrosa):
- **Métrica de gobierno:** recall por clase (sensibilidad) + F1-macro, no solo accuracy.
- **Pesos sensibles al costo:** entrenar con `class_weight="balanced"` (opción `--class-weight` en
  `ai/train_model.py`) para no sacrificar las clases minoritarias.
- **Ajuste de umbral para MI:** se permite bajar el umbral de decisión de MI para **garantizar
  sensibilidad ≈ 1.0**, aceptando más falsos positivos que el médico filtra (HITL).
- **Evaluación grande:** validación cruzada **repetida** (k-fold × repeticiones) con **intervalos de
  confianza** del recall por clase, en vez de una sola partición.

## Consecuencias
- ✅ Sobre el dataset (limpio) la sensibilidad de **MI = 1.000** y la del resto ≥ 0.92; el infarto
  **nunca** se omite en la evaluación.
- ✅ Marco clínicamente correcto y defendible; alineado con HITL.
- ⚠️ Menor **precisión** en MI al bajar el umbral (más falsos positivos) — aceptable porque el médico
  revisa. Debe monitorearse el volumen de falsos positivos para no saturar al especialista.
- ⚠️ La sensibilidad real en **fotos de campo** será menor que en el dataset limpio (ver
  [[limitaciones-validez]]); estos números son un **piso optimista**.

## Enlaces
- Componente: [[componente-ia]] · [[limitaciones-validez]] · [[xgboost]] · Pruebas: [[07-Pruebas-Resultados]]
