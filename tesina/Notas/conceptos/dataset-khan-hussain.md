---
tipo: concepto
titulo: Dataset ECG (Khan & Hussain, 2021)
estado: 🟡 borrador
tags: [ia, datos]
---

# Dataset — ECG Images of Cardiac Patients

> *ECG Images Dataset of Cardiac Patients* (Khan & Hussain, 2021, Mendeley Data): imágenes de
> ECG impresos etiquetadas por condición cardiaca. Base del entrenamiento del clasificador.

## Detalle
- Layout fijo **3×4 + tira de ritmo**; estándar **25 mm/s** y **10 mm/mV**.
- Clases relevantes para el proyecto: **MI, HB (abnormal heartbeat), PMI (historial de MI), Normal**.
- El dataset crudo vive en `ai/data/` (no versionado); el CSV físico supervisado se construye con
  [`ai/build_ecg_dataset.py`](../../../ai/build_ecg_dataset.py).

## Por qué importa en CardioDetect
Es la fuente de verdad para entrenar y validar el modelo. Su layout fijo y estandarizado es lo que
hace viable el [[pipeline-por-capas]] de detección + [[calibracion-fisica]].

## El dataset es "demasiado limpio" → estatus de prototipo
El dataset son **escaneos prístinos** de ECG impresos: imágenes de **~2213×1572 px** con nitidez muy
alta (varianza del Laplaciano ≈ **11 400**), cuadriculado perfecto, sin sombras, perspectiva ni
arrugas. En contraste, una **foto real de celular** del equipo (`ai/samples/Prueba3.jpg`) es de
**1600×1200 px** y **~10× menos nítida** (varianza del Laplaciano ≈ **1 100**).

Consecuencias para la validez:
- El modelo entrenado solo con datos limpios **no ha visto** las condiciones difíciles del mundo real
  (iluminación irregular, sombras, perspectiva, desenfoque, arrugas del papel). Hay una **brecha de
  dominio** (*domain gap*) entre el entrenamiento y el despliegue (riesgo **R-05**).
- Por eso el sistema se presenta como **prototipo / prueba de concepto**, no como producto clínico
  terminado. Las métricas altísimas (≈0.97) deben leerse **en ese contexto**: son sobre datos
  limpios, no sobre fotos reales.

Medidas tomadas frente a esto:
- **Arnés de robustez** (`ai/augment.py` + `ai/validate_robustness.py`): degrada artificialmente las
  imágenes (8 degradaciones × 4 severidades: iluminación, rotación, desenfoque, ruido, JPEG…) para
  **medir** cuánto cae la extracción y cerrar regresiones (p. ej. rotación@12° de 16.7%→0%).
- **Escáner de documento** (ML Kit) en la app móvil para normalizar la foto antes del pipeline.
- **Validación externa** planeada con [[dataset-khan-hussain]] + PTB-XL (señal cruda) y **fotos
  reales propias** como trabajo futuro.

Ver [[limitaciones-validez]].

## Enlaces
- Capítulo: [[06-Desarrollo-IA]] · Pruebas: [[07-Pruebas-Resultados]] · Anexos: [[10-Referencias-Anexos]]
