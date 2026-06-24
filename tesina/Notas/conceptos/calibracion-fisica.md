---
tipo: concepto
titulo: Calibración física (píxeles → mV y segundos)
estado: 🟡 borrador
tags: [ia, pipeline, senal]
---

# Calibración física

> Paso que traduce las coordenadas en **píxeles** de la imagen a unidades clínicas reales:
> **milivoltios** (voltaje) y **segundos** (tiempo), usando el pulso de calibración estándar.

## Detalle
- Referencia estándar: **10 mm × 5 mm = 1 mV × 200 ms**; papel a **25 mm/s** y **10 mm/mV**.
- Detectar el tamaño real del cuadriculado/pulso permite normalizar imágenes tomadas con
  distintas cámaras, resoluciones y distancias.
- Implementación: [`ai/ecg_physical.py`](../../../ai/ecg_physical.py).

## Por qué importa en CardioDetect
Sin calibración, las amplitudes y duraciones medidas no son comparables entre imágenes y el
[[feature-engineering-clinico]] (intervalos PR, QRS, QT…) carecería de sentido clínico.

## Enlaces
- Parte de: [[pipeline-por-capas]] · Capítulo: [[06-Desarrollo-IA]]
