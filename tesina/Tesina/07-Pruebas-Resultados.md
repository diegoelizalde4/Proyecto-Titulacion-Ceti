---
tipo: capitulo
capitulo: 7
titulo: Pruebas y resultados
estado: 🔴 pendiente
actualizado: 2026-06-22
---

# Capítulo 7 — Pruebas y resultados

> Evidencia de que el sistema funciona y cumple los requerimientos. Estrategia: §8 del
> [Plan de Desarrollo](../../docs/PLAN_DESARROLLO.md).

## 7.1 Estrategia de pruebas
<!-- Niveles: unitarias, modelo (ML), integración, contrato, E2E, seguridad, rendimiento, UAT. -->

## 7.2 Resultados del modelo de IA
<!-- Métricas por versión: accuracy, F1 por clase, matriz de confusión, ROC. SHAP para
     interpretabilidad. Tabla de no-regresión por versión del modelo. INSERTAR tablas/figuras. -->

Resultados completos, reproducibles y con figuras embebidas en el notebook de memoria técnica
[`ai/notebooks/CardioDetect_Modelo_IA.ipynb`](../../ai/notebooks/CardioDetect_Modelo_IA.ipynb). Puntos clave:
- **Desempeño (datos limpios):** accuracy ≈ 0.97; ver la advertencia de [[limitaciones-validez]].
- **Validez / *shortcut learning*:** se probó que el modelo usa morfología (fisiología), no atajos de
  calibración (modelo solo-calibración ≈ azar).
- **Evaluación a gran escala:** validación cruzada **repetida 5×5** con **recall (sensibilidad) por
  clase con IC95%**. La sensibilidad de **MI ≈ 1.0** (no se omiten infartos en la evaluación).
- **Prioridad de recall:** decisión clínica con respaldo en investigación → [[ADR-005-prioridad-recall]].

## 7.3 Pruebas de integración y contrato
<!-- API ↔ BD ↔ IA ↔ Blob. Validación contra OpenAPI / contrato IA. -->

## 7.4 Pruebas E2E
<!-- Happy path: subir → inferir → validar → recetar. Playwright (web), Espresso (móvil). -->

## 7.5 Pruebas de seguridad y rendimiento
<!-- RBAC, OWASP Top 10, cifrado. Inferencia < 5 s CPU (RNF-05). -->

## 7.6 UAT / aceptación
<!-- Checklist de RF con asesor clínico. -->

## Referencias cruzadas
- Plan: [§8 Estrategia de pruebas](../../docs/PLAN_DESARROLLO.md)
- Desarrollo IA: [[06-Desarrollo-IA]]
