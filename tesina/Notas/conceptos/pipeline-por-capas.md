---
tipo: concepto
titulo: Pipeline por capas (imagen de ECG → predicción)
estado: 🟡 borrador
tags: [ia, pipeline]
---

# Pipeline por capas

> Cadena de procesamiento que convierte una **foto de un ECG en papel** en un prediagnóstico,
> resolviendo cada problema en una capa independiente y verificable.

## Las seis capas
1. **Detección estructural** — localiza el cuadriculado y las 12 derivaciones + ritmo.
   Script: [`ai/ecg_layered_analyzer.py`](../../../ai/ecg_layered_analyzer.py).
2. **Calibración física** — pulso estándar (10 mm × 5 mm = 1 mV × 200 ms) → píxeles a mV/s.
   Ver [[calibracion-fisica]]. Script: [`ai/ecg_physical.py`](../../../ai/ecg_physical.py).
3. **Representación 1D** — cada derivación → serie de 500 muestras → matriz 13 × 500.
4. **Feature engineering clínico** — ver [[feature-engineering-clinico]].
5. **Clasificador** — [[xgboost]] sobre 4 clases (MI, HB, PMI, Normal).
6. **Localizador de anomalías** — z-score vs. población Normal; resalta `|z| ≥ 2`.

## Por qué importa en CardioDetect
Es la propuesta técnica central del módulo de IA: separar en capas hace cada paso
**auditable y depurable** (clave en un contexto clínico) frente a una caja negra extremo a extremo.

## Enlaces
- Capítulo: [[06-Desarrollo-IA]] · [[05-Diseno]]
- Relacionados: [[calibracion-fisica]] · [[feature-engineering-clinico]] · [[xgboost]]
