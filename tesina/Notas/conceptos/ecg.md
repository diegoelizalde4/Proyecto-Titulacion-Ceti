---
tipo: concepto
titulo: Electrocardiograma (ECG)
estado: 🟡 borrador
tags: [clinico, ecg]
---

# Electrocardiograma (ECG)

> Registro gráfico de la actividad eléctrica del corazón en el tiempo. El ECG estándar de
> 12 derivaciones (I, II, III, aVR, aVL, aVF, V1–V6) más una tira de ritmo es la herramienta
> de primera línea para detectar infartos y arritmias.

## Detalle
- Se imprime sobre papel **cuadriculado estándar**: 25 mm/s en el eje horizontal (tiempo) y
  10 mm/mV en el vertical (voltaje). Un cuadro grande = 0.2 s × 0.5 mV.
- Layout típico del dataset usado: **3×4 derivaciones + tira de ritmo**.

## Por qué importa en CardioDetect
CardioDetect parte de **fotografías de ECG impresos en papel** (no señal digital), por lo que
debe reconstruir la señal a partir de la imagen — de ahí el [[pipeline-por-capas]] y la
[[calibracion-fisica]].

## Enlaces
- Capítulo: [[02-Marco-Teorico]] · Relacionados: [[pipeline-por-capas]] · [[dataset-khan-hussain]]
