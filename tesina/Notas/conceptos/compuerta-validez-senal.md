---
tipo: concepto
titulo: Compuerta de validez de la señal (¿es un ECG?)
estado: 🟡 borrador
tags: [ia, robustez, seguridad, hitl]
---

# Compuerta de validez de la señal de ECG

> Mecanismo de **seguridad clínica** que evita que el sistema emita un prediagnóstico cuando la
> imagen **no es un ECG válido** (una foto en blanco, ruido, un documento cualquiera).

## El problema
El pipeline por capas ([[pipeline-por-capas]]) es **tolerante**: casi nunca lanza una excepción.
Ante una imagen que no es un ECG, igual devuelve 13 "derivaciones" con señal degenerada y el
clasificador emite una clase con confianza arbitraria. En un flujo [[hitl]] eso es **peligroso**:
al médico le aparecería un prediagnóstico basura con apariencia de válido.

## La solución
Tras extraer la señal (en mV físicos), una **compuerta** (`ai/signal_quality.py`) evalúa si la
entrada es un ECG plausible **antes** de confiar en la predicción:

- Una derivación es **válida** si su rango pico-a-pico (PTP) está en un rango fisiológico
  razonable: **0.15–8.0 mV**.
- La entrada es un ECG si: **≥ 6** derivaciones válidas (de 13) **y** mediana del PTP **≥ 0.30 mV**.

Si no lo cumple, el servicio `/predict` responde **`422` `signal_not_detected`** con la causa
(`few_valid_leads`, `low_signal_amplitude`, `no_leads_extracted`), en lugar de un prediagnóstico.
La respuesta `200` incluye además un bloque `quality` (`is_ecg`, `score`, `n_valid_leads`,
`median_ptp_mV`, `reasons`) para trazabilidad.

## Umbrales calibrados con datos (no a ojo)
Se midieron las métricas sobre **ECG reales vs. entradas falsas**:

| Entrada | n_valid_leads | mediana PTP (mV) | ¿es ECG? |
|---|---|---|---|
| ECG dataset (HB/MI/Normal/PMI) | 13 | 0.90 – 1.31 | ✅ |
| Foto real (Prueba3 / Prueba5) | 12–13 | 0.68 – 1.84 | ✅ |
| Imagen en blanco / negra / gradiente | 0 | 0.00 | ❌ |
| Ruido aleatorio | 13 | 0.19 | ❌ |

Los umbrales dejan **> 2× de margen** entre el peor ECG real (0.68 mV) y el mejor falso (0.19 mV).

## Casos de prueba (reproducibles)
- `ai/tests/test_signal_quality.py` — unitario sintético (ECG plausible, plano, baja amplitud,
  extracción vacía, pocas derivaciones).
- `ai/tests/test_serve.py` — HTTP: ECG real → 200 con `quality.is_ecg=true`; **blanco y ruido → 422**.

## Alcance y trabajo futuro
Distingue ECG de **no-ECG**, no valida el *layout* concreto ni detecta un ECG de mala calidad pero
real. La detección de layout y la calidad fina quedan como trabajo futuro (junto al escáner de
documento). Ver [[limitaciones-validez]].

## Enlaces
- [[pipeline-por-capas]] · [[hitl]] · [[limitaciones-validez]] · Contrato: `docs/api/ia-service.md`
- Código: [`ai/signal_quality.py`](../../../ai/signal_quality.py) · Capítulo: [[06-Desarrollo-IA]]
