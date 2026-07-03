---
tipo: capitulo
capitulo: 6
subcapitulo: a
titulo: Desarrollo — Módulo de Inteligencia Artificial
estado: 🟡 borrador
actualizado: 2026-06-22
---

# Capítulo 6a — Desarrollo: Módulo de IA

> El componente más maduro del proyecto. Documenta cómo se construyó el pipeline que convierte
> una foto de ECG en papel en un prediagnóstico. Código en [`ai/`](../../ai/).

## 6a.1 Visión general del módulo
![[componente-ia]]

## 6a.2 Pipeline por capas
![[pipeline-por-capas]]

### Detección estructural
<!-- Cuadriculado, 12 derivaciones. Script: ai/ecg_layered_analyzer.py -->

### Calibración física
![[calibracion-fisica]]
<!-- Script: ai/ecg_physical.py -->

### Representación 1D y feature engineering
![[feature-engineering-clinico]]

## 6a.3 Dataset supervisado
![[dataset-khan-hussain]]
<!-- Construcción con ai/build_ecg_dataset.py; auditoría de extracciones; balance de clases. -->

## 6a.4 El clasificador
![[xgboost]]
<!-- 4 clases: MI, HB, PMI, Normal. Localizador de anomalías por z-score (|z| >= 2). -->

Se entrena con **XGBoost** sobre 299 features (`ai/build_features.py` → `ai/train_model.py`). La
configuración de producción usa **features de morfología** (más robustas frente a artefactos de
adquisición) y **pesos sensibles al costo** (`--class-weight balanced`) para **priorizar la
sensibilidad** clínica. Ver [[ADR-005-prioridad-recall]].

## 6a.5 Servicio de inferencia
<!-- FastAPI /predict + export a ONNX + Dockerfile. Script base: ai/ecg_inference.py -->
![[onnx]]

El servicio se implementa en `ai/serve.py` (FastAPI `/predict`) sobre el núcleo `ai/predict.py`, que
reutiliza la **misma** ruta señal→features que el entrenamiento (consistencia total). Contrato §6.3.

## 6a.6 Robustez, brecha de dominio y degradaciones
El dataset es **demasiado limpio** respecto a una foto real de celular: hay una **brecha de dominio**
que se mide con el arnés `ai/augment.py` + `ai/validate_robustness.py` (8 degradaciones × 4
severidades). Esto enmarca al sistema como **prototipo**. Detalle y comparación dataset-vs-real en
[[dataset-khan-hussain]] y en el notebook de memoria técnica.

### Extracción en imágenes de baja calidad
Para imágenes **imperfectas o de otro origen** se añadió `ai/robust_preprocess.py`, con tres
herramientas: **(1)** evaluación objetiva de calidad (nitidez, ruido, inclinación, contraste);
**(2)** pre-procesamiento robusto (recorte de documento → enderezado por Hough → realce CLAHE +
denoise, reusando las capas N1–N3 de `ecg_inference.py`); y **(3)** un **extractor de traza
genérico (layout-agnóstico)** que obtiene la señal 1D por centroide de píxeles oscuros aunque falle
la detección del layout completo del dataset. Se validó descargando **ECG reales de la web**
(`ai/download_web_ecg.py`, Wikimedia/licencias abiertas; incluido un escaneo histórico de 1912):
el extractor genérico recupera la señal con **cobertura ≈ 95–100 %**. El pipeline físico completo
(mV calibrados + 12 derivaciones) sigue dependiendo del layout del dataset → robustez total =
escáner de documento + detección de layout (trabajo futuro). Capítulo 4c del notebook. Ver
[[limitaciones-validez]].

## 6a.7 Compuerta de validez de la señal
![[compuerta-validez-senal]]

## 6a.8 Limitaciones y validez
![[limitaciones-validez]]

## 6a.9 Notebook de memoria técnica
Todo el proceso (extracción capa-por-capa, brecha de dominio, EDA, validez/*shortcut learning*,
evaluación a gran escala, prioridad de recall, interpretabilidad SHAP) está documentado y **ejecutado**
en [`ai/notebooks/CardioDetect_Modelo_IA.ipynb`](../../ai/notebooks/CardioDetect_Modelo_IA.ipynb).

## Referencias cruzadas
- Código: [`ai/ecg_layered_analyzer.py`](../../ai/ecg_layered_analyzer.py) · [`ai/ecg_physical.py`](../../ai/ecg_physical.py) · [`ai/build_ecg_dataset.py`](../../ai/build_ecg_dataset.py) · [`ai/build_features.py`](../../ai/build_features.py) · [`ai/train_model.py`](../../ai/train_model.py)
- Plan: [WS-2 / F1+F3](../../docs/PLAN_DESARROLLO.md)
- Decisiones: [[ADR-001-clasificador-xgboost]] · [[ADR-005-prioridad-recall]]
- Validez: [[limitaciones-validez]]
- Resultados del modelo → [[07-Pruebas-Resultados]]
