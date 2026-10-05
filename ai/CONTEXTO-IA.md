# Contexto de sesión — Módulo de IA (CardioDetect)

> **Propósito:** handoff de trabajo del módulo de IA por si cortamos a media sesión.
> Responsable: **Diego Elizalde**. Última actualización: **2026-06-24**.
> Ver también: [`../docs/PLAN_DESARROLLO.md`](../docs/PLAN_DESARROLLO.md) (WS-2) y [`../docs/CardioDetect_Proyecto.md`](../docs/CardioDetect_Proyecto.md).

> **Estado vigente (2026-09-24, desplegado: IA `v4`).** Desde el modelo **1.2.0** toda imagen se lee con
> `ecg_photo.py` (lector guiado por el papel milimétrico: rechaza lo que no es un ECG, lee 3×4 y
> 6×2 con sus tiras de ritmo, distingue 3×4 + 3 ritmos de 6×2 por las marcas de cambio de derivación,
> mide la ganancia con el pulso de 10, 5, 20 o 2.5 mm/mV y tolera hojas dobladas). Se probó con las
> 20 fotos reales subidas desde la app (`ai/data/fotos_reales/`, fuera de git): 14 de 18 hojas leídas
> en su formato correcto, la cara y la captura rechazadas. El modelo se entrenó con el dataset leído
> por ese mismo lector (`build_photo_dataset.py` → `build_features.py` → `train_model.py
> --signal-source ecg_photo`). Mediciones FC/PR/QRS/QT/QTc/ejes en `ecg_measure.py`. Banco de
> prueba con hojas sintéticas fotografiadas: `synth_ecg_paper.py` + `validate_photo_reader.py`.
> Las capas 1–9 (`ecg_layered_analyzer.py`, `process_single_ecg.py`, `ecg_grid.py`) quedan como
> pipeline anterior (lo usa un modelo con `signal_source = "capas"`). Detalle y cifras en
> [`../docs/cambios/2026-09-23-lector-de-fotos-y-mediciones.md`](../docs/cambios/2026-09-23-lector-de-fotos-y-mediciones.md).
>
> **Cifras sin fuga (2026-09-27, `evaluate_model.py`).** El dataset repite archivos: 927 imágenes
> = 490 ECG distintos (MI: 239 imágenes = 30 archivos). Todas las métricas anteriores de este archivo
> y de junio (0.949, 0.968, 0.978, MI 1.000) partían por imagen y tienen fuga. Con cada ECG una sola
> vez: exactitud **0.903 ± 0.019** (RCV 5×5), OOF 0.904 (0.875–0.927), F1 macro 0.85, ROC-AUC 0.987,
> sensibilidad HB 0.95, **MI 0.60 (0.41–0.77)**, Normal 0.95, PMI 0.81. Control: sólo calibración
> 0.333, morfología 247 = 0.906 vs 299 = 0.903, permutación p = 0.02. Resultados en
> `outputs/model/evaluacion/*.json`; explicación completa en
> [`../docs/ia/CardioDetect_Modulo_IA.md`](../docs/ia/CardioDetect_Modulo_IA.md). El modelo desplegado
> (1.2.0) no se ha reentrenado; pendiente: partir por MD5 (`StratifiedGroupKFold`), quitar las columnas
> `median` y fijar el umbral de MI con validación anidada.
>
> Lo de abajo es el historial de junio.

---

## 0. La IA se divide en DOS partes

1. **Detección/escaneo del documento (ECG)** — recortar y enderezar la foto del ECG en papel,
   estilo el escáner de Google Classroom (detectar bordes del documento). Se aplica sobre todo en
   la **app móvil** al tomar la foto.
   - **Decisión:** se hará principalmente **on-device con Android ML Kit Document Scanner**
     (gratis, Google, es justo esa UI). Opción de respaldo en Python/OpenCV para el backend.
   - **Prioridad:** DESPUÉS del modelo. Importa cuando metamos fotos reales de celular (riesgo R-05).
   - **Estado:** 🔴 No iniciado.

2. **Pipeline del modelo** — de la señal extraída → features → entrenar/evaluar XGBoost →
   servicio `/predict` (FastAPI + ONNX). **Es la ruta crítica** (desbloquea backend y web vía el
   contrato `/predict`).
   - **Estado:** 🟡 En curso. **← TRABAJANDO EN ESTO AHORA.**

---

## 1. Qué YA existe (no rehacer)

- Pipeline de extracción de señal **funcionando** (`ecg_layered_analyzer.py` + `ecg_physical.py` +
  `process_single_ecg.py` + `build_ecg_dataset.py`).
- Dataset Khan & Hussain en `data/ecg_data_new_version/ecg data new version/` (gitignored), 4 clases:
  - Normal **285** · MI **239** · HB **233** · PMI **172** → ~**929** imágenes.
- **Señal extraída ya consolidada:** `outputs/dataset_v3/ecg_dataset_physical.csv`
  - Formato **largo**: `derivacion, sample_idx, t_seg, voltage_mV, x_px, y_px, label, image`.
  - **929 imágenes** × **13 derivaciones** (I, II, III, aVR, aVL, aVF, V1–V6 + Extra ritmo) × **500 muestras** fijas.
  - Unidades físicas reales (mV, s) gracias a la calibración por pulso.
- `outputs/dataset_v3/ecg_dataset_scale.csv` — calibración por imagen (px/mm, sec/px, mv/px).
- Arnés de pruebas: `tests/` (pytest) + `validate_robustness.py` + `augment.py` (8 degradaciones × 4 severidades).

## 2. Pipeline del modelo (Parte 2) — ESTADO

- [x] **P2.1 — Feature extraction** (`build_features.py`) ✅ — señal larga → **1 fila por imagen**,
      features estadísticas + clínicas por derivación vía neurokit2/scipy (FC, RR, amplitudes R/S/T,
      desnivel ST, etc.). Salida: `outputs/model/features.csv` = **928 × 299 features, 0% NaN** +
      `outputs/model/baseline.json` (media/desv clase Normal, para z-score). Filtra basura
      (`ecg_visualization.png`). ~88 s.
- [x] **P2.2 — Entrenamiento/eval** (`train_model.py`) ✅ — XGBoost 4 clases, split estratificado +
      CV 5-fold. **Resultados:** CV acc **0.949 ± 0.023**, F1-macro 0.944; holdout acc **0.978**,
      F1 0.979, ROC-AUC 1.000. Genera `model.pkl`, `metrics.json`, `confusion.png`, `importance.csv`.
      Gate de accuracy con `--min-accuracy`. SHAP opcional con `--shap`.
- [x] **P2.3 — Servicio** (`predict.py` + `serve.py` + `Dockerfile`) ✅ — núcleo `EcgPredictor`
      (imagen → contrato §6.3) reusando `process_one` (mV) + `image_features` para consistencia total
      con el entrenamiento. FastAPI `/predict` + `/health` probados (200 OK, ~300-870 ms, **< 5 s
      RNF-05**). Anomalías por z-score con bbox de la celda de la derivación.
- [ ] **P2.3-extra — Export ONNX** (pendiente, BAJA prioridad). Nota: solo el clasificador XGBoost es
      ONNX-able; la extracción de features es OpenCV/neurokit (no ONNX). El cuello de botella es la
      visión, no el árbol → el ONNX aporta poco. La **unidad desplegable es el servicio Docker**.
      Si se quiere, export con `onnxmltools`/`skl2onnx` en un `export_onnx.py` aparte.

### ⚠️ Caveat científico (clave para tesina y R-05)
Holdout acc 0.978 / ROC-AUC 1.000 son **sospechosamente altos**. No hay fuga a nivel de fila (el split
separa imágenes; 1 imagen = 1 fila), pero features top como `III_mean`/`V3_mean` (offsets de línea
base) sugieren posibles **atajos de adquisición** del dataset (cada clase pudo escanearse distinto).
**Antes de creer estos números: validar con fotos reales de celular** (riesgo R-05 → Parte 1).

### Pruebas
`tests/test_features.py` (unitario sintético) y `tests/test_predict.py` (contrato, se salta sin modelo).
Suite completa: **59 passed**.

## 3. Contrato `/predict` objetivo (del plan §6.3)
```json
{
  "model_version": "1.0.0",
  "predicted_class": "MI",
  "confidence": { "MI": 0.88, "HB": 0.07, "PMI": 0.04, "Normal": 0.01 },
  "anomalies": [ { "lead": "V1", "label": "Elevación ST", "bbox": [x,y,w,h] } ],
  "calibration": { "mm_per_s": 25, "mm_per_mV": 10, "ok": true },
  "processing_ms": 1840
}
```

## 4. Entorno / dependencias
- venv en `ai/.venv` (Windows → `.venv/Scripts/python.exe`).
- `requirements.txt` tiene comentadas las deps de modelo: **neurokit2, scikit-learn, xgboost**
  (y de servicio: fastapi, uvicorn, onnxruntime, python-multipart). **Hay que descomentarlas/instalarlas**
  al empezar P2.1/P2.2. También se usará `pandas` para manejar la matriz de features.

## 5. Convenciones del repo
- Scripts vigentes en raíz de `ai/`; los superados viven en `ai/legacy/`.
- `data/` y `outputs/` están **gitignored** (no se versionan datasets ni salidas).
- Rutas por CLI (`--dataset`, `--output-dir`, etc.). Cada script con docstring de uso.
- Git: rama por feature → PR → CI. Commits descriptivos en español.

## 5b. Notebook de memoria técnica (defensa) — 2026-06-24
- **`notebooks/CardioDetect_Modelo_IA.ipynb`** (generado por `build_notebook.py`, ejecutado con
  nbconvert + kernel `cardiodetect-venv`): documenta TODO el pipeline (14 secciones) con narrativa
  académica + código ejecutable + citas APA verificadas.
- **Análisis de validez / shortcut learning** (lo más valioso para defender): se probó empíricamente
  el caveat de fuga con experimentos de control:
  - Solo-calibración → CV **0.315** (≈ azar 0.25) ⇒ el atajo NO está en la adquisición/calibración.
  - Solo-offset (nivel absoluto) → **0.919** (ambiguo, prescindible).
  - **Solo-morfología → 0.974 ≈ modelo completo 0.975** ⇒ hay señal diagnóstica genuina.
  - **Decisión:** modelo de producción = configuración **morfología** (igual de exacto, más robusto).
- **Datasets:** se decidió NO apilar datos a ciegas. PTB-XL (señal cruda, otra modalidad) + fotos
  reales = ruta de **validación externa** documentada (no descargado: ~3 GB, modalidad distinta).
- **CSVs por caso** generados en `outputs/model/analysis/` (gitignored): `class_counts.csv`,
  `feature_summary_by_class.csv`, `acquisition_bias_report.csv`, `model_comparison.csv`,
  `model_configs_metrics.csv`, `literature_comparison.csv`, `feature_importance_morphology.csv`,
  y `splits/{train,val,test}.csv` (estratificados, reproducibles).
- Deps añadidas: `nbformat, nbconvert, shap, seaborn`. Kernel Jupyter `cardiodetect-venv` registrado.

## 5c. Robustez del notebook + recall clínico — 2026-06-24 (2ª sesión)
Ampliación del notebook (`build_notebook.py` → `CardioDetect_Modelo_IA.ipynb`, **43 celdas, 10
gráficos embebidos, 2.2 MB**):
- **Extracción capa-por-capa** detallada + visualización overlay/waveforms sobre imagen del dataset.
- **Brecha de dominio** (dataset "demasiado limpio" vs ECG real): compara `samples/dataset_MI_ejemplo.jpg`
  (2213×1572, nitidez ~11400) vs `samples/Prueba3.jpg` (1600×1200, ~1100, **10× menos nítida**);
  muestra originales + señal lead II de ambos. CSVs: `domain_gap_image_quality.csv`, `domain_gap_signal.csv`.
- **Evaluación grande:** CV repetida **5×5 (25 folds)**, recall por clase con **IC95%**
  (`recall_repeated_cv.csv`): MI **1.000**, Normal 0.989, PMI 0.965, HB 0.921.
- **Prioridad de recall (clínico):** investigación citada (Araf, Idri & Chairi, 2024) + pesos
  `balanced` + ajuste de umbral MI (`mi_threshold_tuning.csv`). Modelo de producción ahora
  `--class-weight balanced` (recall_macro 0.979, MI recall 1.0).
- `train_model.py`: nueva opción `--class-weight {none,balanced}` + recall por clase en metrics.

**Tesina:** nota `conceptos/limitaciones-validez.md` (disclaimer médico: prototipo, no revisado por
especialistas), `decisiones/ADR-005-prioridad-recall.md`, ampliado `conceptos/dataset-khan-hussain.md`
(dataset limpio→prototipo), enlazado en cap. 06-Desarrollo-IA, 07-Pruebas y el índice MOC.

> **Gotcha (importante):** `process_single_ecg.render_waveforms` hace `matplotlib.use("Agg")`, que
> rompe el render inline del notebook. Solución: helper `ensure_inline()` con
> `get_ipython().run_line_magic("matplotlib","inline")` tras cada `process_one(save_viz=True)`.
> Además: NO usar docstrings `"""..."""` dentro de los bloques `code(r"""...""")` del builder.

## 5d. Extracción robusta en imágenes de baja calidad — 2026-06-24 (3ª sesión)
- **`download_web_ecg.py`**: baja 8 ECG reales de Wikimedia Commons (licencias abiertas; incl. scan de
  1912) a `data/web_ecg/` (gitignored; las imágenes de terceros NO se versionan, el script las
  reproduce + `SOURCES.md` con atribución). Requiere User-Agent con contacto (Wikimedia bloquea genéricos).
- **`robust_preprocess.py`** (mejora del extractor): (1) `assess_quality()` (nitidez/ruido/inclinación/
  contraste); (2) `preprocess()` robusto reusando N1–N3 de `ecg_inference.py` (recorte doc → deskew
  Hough → CLAHE+bilateral); (3) **`extract_trace_generic()` layout-agnóstico** (centroide de píxeles
  oscuros por columna con umbral adaptativo) → obtiene señal 1D aunque falle el layout del dataset.
- **Hallazgo honesto:** el extractor genérico recupera señal con **cobertura 95–100%** en las 8 web.
  El pipeline físico (mV calibrados, 12-deriv) depende del layout del dataset → en otros layouts cae a
  fallback. Robustez total = escáner de documento + detección de layout (futuro). NO se vendió una
  mejora de fidelidad del pipeline físico que los datos no respaldaban (la corr. por-lead es inestable).
- **Notebook:** nuevo **Capítulo 4c** "Extracción de señal en imágenes de baja calidad" (52 celdas):
  galería + calidad de web vs dataset, etapas de preprocesamiento, extractor genérico con cobertura.
  CSVs: `web_ecg_quality.csv`, `web_ecg_extraction.csv`.
- **Tesina:** ampliado 06-Desarrollo-IA §6a.6 con la extracción en baja calidad.

## 5e. Comparación de modelos ML + ML-vs-DL — 2026-06-24 (4ª sesión)
- **Notebook §11b** "Comparación de modelos de ML": entrena 6 familias (XGBoost, Random Forest,
  Regresión Logística, SVM-RBF, MLP, k-NN) sobre features de morfología con la misma CV; mide
  accuracy/F1/recall + **tiempo de entrenamiento, latencia de inferencia y tamaño del modelo**.
  Tabla + barras + scatter exactitud-vs-costo. CSV: `model_ml_comparison.csv`. Justifica XGBoost.
- **Notebook §11c** "¿Por qué ML y no Deep Learning?": tabla comparativa (datos/params/HW/latencia/
  interpretabilidad/costo nube) + **benchmark real** del modelo de producción (tamaño MB, nº árboles,
  latencia ms/muestra en CPU). Argumento de **menor consumo de procesamiento** (CPU sin GPU, RNF-05,
  scale-to-zero, R-03). DL = trabajo futuro condicionado (CNN 1D sobre señal, no píxeles).
- **Tests:** `tests/test_robust.py` (4 pruebas de robust_preprocess). Suite total: **71 passed**.
- **Tesina:** nueva nota `conceptos/ml-vs-deep-learning.md` (ML clásico vs DL + costo de cómputo),
  ampliado `ADR-001` (consecuencia: bajo consumo/sin GPU), enlazado en índice MOC.
- Cuidado sklearn 1.8: `LogisticRegression` ya NO acepta `multi_class` (se quitó).

## 5f. Contrato `/predict` congelado — 2026-06-24 (5ª sesión)
- **`docs/api/ia-openapi.yaml`** (NUEVO): spec OpenAPI 3.0.3 **machine-readable** del microservicio de
  IA (mockable con Prism). Schemas: Health, Prediction, Confidence, Anomaly, Calibration, ServiceError.
- **`docs/api/ia-service.md`** reconciliado con la implementación real (anomalías con `z`, error 422
  `{error,message,detail}`, model.pkl en vez de ONNX, códigos 400/401/413/415/422/503).
- **`serve.py` ahora CONFORMA al contrato**: campo `image` (antes `file`) + `study_id` opcional, auth
  opcional `X-Service-Key` (env `ECG_SERVICE_KEY`), `/health` con `model_loaded`, cuerpos de error
  uniformes (JSONResponse, sin el wrapper `detail` de FastAPI).
- **`tests/test_serve.py`** (NUEVO, FastAPI TestClient): health, 200 contrato, 415, 422. Suite: **75 passed**.
- **Hallazgo honesto:** el pipeline rara vez lanza 422 — una imagen válida sin ECG cae a calibración
  fallback y devuelve 200 con baja confianza; el 422 se reserva a entradas no decodificables. Detección
  fiable de "no es un ECG" = trabajo futuro (validez de entrada).

## 5g. Compuerta de validez de señal (¿es un ECG?) — 2026-06-24 (6ª sesión)
Mejora de IA + seguridad clínica: antes el servicio ante una imagen que NO es un ECG caía a fallback
y devolvía 200 con predicción basura (gap de §5f). Ahora:
- **`signal_quality.py`** (NUEVO): `assess_quality(signals, calibration_ok)` → bloque `quality`
  `{is_ecg, score, n_leads, n_valid_leads, median_ptp_mV, calibration_ok, reasons}`.
  Regla **calibrada con datos**: derivación válida si PTP ∈ [0.15, 8] mV; es ECG si n_valid ≥ 6 y
  mediana PTP ≥ 0.30 mV. (Reales: n_valid 12-13, med_ptp 0.68-1.84; falsos: planos n_valid=0,
  ruido med_ptp 0.19 → rechazados con >2× margen.) `calibration_ok` NO discrimina (queda informativo).
- **`predict.py`**: añade bloque `quality` a la respuesta.
- **`serve.py`**: si `quality.is_ecg=false` → **422 signal_not_detected** con las causas.
- **Contrato actualizado**: `ia-openapi.yaml` (schema `Quality`, `quality` requerido en `Prediction`,
  422 ampliado) + `ia-service.md`. YAML validado.
- **Casos de prueba (reproducibles):** `tests/test_signal_quality.py` (6 unitarios) +
  `tests/test_serve.py` (blanco→422, ruido→422, real→200 con quality) + `test_predict.py` (bloque quality).
  Suite total: **84 passed**.
- **Tesina:** nota `conceptos/compuerta-validez-senal.md` (con tabla de umbrales calibrados y casos de
  prueba), enlazada en 06-Desarrollo-IA §6a.7 y el índice MOC.

## 5h. Plataforma web + conexión IA↔web — 2026-07-02 (7ª sesión)
Se construyó la **plataforma web** (`web/`): backend Node/Express/TS + frontend React, que **consume la
IA** de este módulo vía `POST /predict`. Verificado end-to-end: subir un ECG desde la web → backend →
IA real → *MI* 0.92 → validación HITL. La IA no cambió; se validó como microservicio consumible.
Detalle y handoff en **[`../web/CONTEXTO-WEB.md`](../web/CONTEXTO-WEB.md)**. Para el entorno local, la IA
se levanta con `uvicorn serve:app --port 8000` y el backend apunta con `IA_URL`.

## 6. Bitácora de sesión (ir actualizando)
- **2026-06-24:** Decisión: empezar por la **Parte 2 (modelo)**. Completado el pipeline del modelo
  **end-to-end**: P2.1 (features) + P2.2 (XGBoost, métricas fuertes) + P2.3 (predict.py + FastAPI
  `/predict` + Dockerfile), todo probado (59 tests verde). Instaladas deps (neurokit2, xgboost,
  fastapi…) y actualizado `requirements.txt`. Archivos nuevos: `build_features.py`, `train_model.py`,
  `predict.py`, `serve.py`, `Dockerfile`, `tests/test_features.py`, `tests/test_predict.py`.
  Artefactos en `outputs/model/` (gitignored): `features.csv`, `model.pkl`, `metrics.json`,
  `baseline.json`, `confusion.png`, `importance.csv`.

---
### ⏭️ SIGUIENTES PASOS (a elegir)
1. **Validar con fotos reales de celular** (R-05) — la prueba de fuego de las métricas. Enlaza con la
   **Parte 1** (escáner de documento) para preprocesar la foto antes del pipeline.
2. **Parte 1 — detección/escaneo de documento** (Android ML Kit Document Scanner on-device; respaldo
   OpenCV en Python). Recorta/endereza la foto del ECG.
3. **Export ONNX** del clasificador (opcional, baja prioridad — ver §2).
4. ~~Congelar el contrato `/predict`~~ ✅ HECHO (§5f): `docs/api/ia-openapi.yaml` + `ia-service.md` +
   `serve.py` conforme + tests. **Baca y Roman ya pueden mockear contra el OpenAPI.**
5. ~~Detección de validez de entrada~~ ✅ HECHO (§5g): compuerta `signal_quality.py` → 422 para no-ECG.
6. **Validar con fotos reales** (R-05) + **detección de layout** (para generalizar más allá del 3×4).
