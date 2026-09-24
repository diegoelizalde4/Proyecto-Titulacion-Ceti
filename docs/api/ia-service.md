# Contrato del Microservicio de IA — CardioDetect

> **Congelado en Sprint 0.** Define la interfaz HTTP del microservicio de IA (FastAPI)
> que consume el backend. Spec **machine-readable** (para generar mocks):
> [`ia-openapi.yaml`](ia-openapi.yaml). Implementación: [`ai/serve.py`](../../ai/serve.py) +
> [`ai/predict.py`](../../ai/predict.py). Este documento y el YAML están **sincronizados con el código**.

## Resumen

| | |
|---|---|
| **Tecnología** | Python · FastAPI · XGBoost (`model.pkl`) en CPU · ONNX opcional (futuro) |
| **Despliegue** | Docker → Azure Container Apps (scale-to-zero) |
| **Consumidor** | Backend Node/Express (red interna de Azure Container Apps, no expuesto a clientes) |
| **Autenticación** | Clave de servicio en header `X-Service-Key` (secreto en Key Vault) |
| **SLA de latencia** | < 5 s por imagen en CPU (RNF-05) |

El servicio es **stateless**: recibe una imagen, la lee guiado por el papel milimétrico
(`ecg_photo`: cuadrícula → filas → formato → calibración → derivaciones), mide FC, intervalos y ejes
(`ecg_measure`), calcula las características con `neurokit2`, clasifica con XGBoost y localiza las
anomalías por z-score. No persiste nada; el almacenamiento (Blob, BD) es responsabilidad del backend.
(Hasta el modelo 1.1.0 la lectura era el pipeline por capas `ecg_layered_analyzer` → `ecg_physical`.)

---

## Endpoints

### `GET /health`
Sonda de salud para orquestación.
```json
{ "status": "ok", "model_version": "1.0.0", "model_loaded": true }
```

### `POST /predict`
Procesa una imagen de ECG y devuelve el prediagnóstico.

**Request** — `multipart/form-data`:

| Campo | Tipo | Req. | Notas |
|---|---|---|---|
| `image` | file (JPG/PNG) | ✅ | Foto del ECG impreso: 3×4 (con 0 a 3 tiras de ritmo) o 6×2 (con 0 a 2), a 10, 5, 20 o 2.5 mm/mV. |
| `study_id` | string | ❌ | Para trazabilidad/log; el servicio no lo persiste. |
| `visuals` | bool | ❌ | `true` (por defecto) agrega las imágenes del procesamiento. |
| `layout` | JSON | ❌ | Distribución que corrigió el médico (3×4 + ritmo): `{quad, rows, cols}`. |

Desde el modelo **1.2.0** la foto se lee con `ai/ecg_photo.py`, guiado por el papel milimétrico
(ver `docs/cambios/2026-09-23-lector-de-fotos-y-mediciones.md`), y el modelo se entrenó con las
imágenes del dataset leídas por ese mismo lector.

**Response `200`** — predicción exitosa:
```json
{
  "model_version": "1.2.0",
  "predicted_class": "Normal",
  "confidence": { "MI": 0.001, "HB": 0.002, "Normal": 0.996, "PMI": 0.001 },
  "anomalies": [
    { "lead": "aVR", "label": "Desnivel ST", "z": -7.73, "bbox": [400, 0, 400, 276] }
  ],
  "calibration": { "mm_per_s": 25, "mm_per_mV": 10, "sec_per_px": 0.00723, "mv_per_px": 0.0176, "ok": true, "source": "cuadricula" },
  "quality": { "is_ecg": true, "score": 0.9, "n_leads": 13, "n_valid_leads": 13, "median_ptp_mV": 0.68,
               "calibration_ok": true, "reasons": [], "grid": "papel", "format": "6x2+1", "notes": ["..."] },
  "measurements": { "hr_bpm": 43, "rr_ms": 1388, "pr_ms": null, "qrs_ms": 72, "qt_ms": 406, "qtc_ms": 344,
                    "qtc_hodges_ms": 376, "qtc_fridericia_ms": 364, "p_axis": null, "qrs_axis": -18, "t_axis": 11,
                    "leads_measured": 12, "source": "foto" },
  "layout": null,
  "visuals": { "overlay": "<jpeg base64>", "grid": "...", "waveforms": "...", "calibration": "..." },
  "processing_ms": 4210.0
}
```

**Reglas del contrato:**
- `predicted_class` ∈ `{MI, HB, PMI, Normal}` y es el `argmax` de `confidence`.
- `confidence` contiene **las 4 clases** y suma ≈ 1.0.
- `quality` = **compuerta de validez** de la señal (umbrales calibrados con datos reales
  vs. no-ECG). En un `200`, `quality.is_ecg` es siempre `true`. Si la señal extraída **no**
  es un ECG plausible (imagen en blanco, ruido, documento cualquiera), el servicio responde
  **`422`** en vez de emitir un prediagnóstico basura (seguridad clínica HITL).
- `anomalies[].z` = z-score de la feature vs. la población Normal (`|z| ≥` umbral, def. 3).
- `anomalies[].bbox` = `[x, y, w, h]` en **píxeles sobre la imagen recibida** (el front la escala);
  puede ser `null` si no hay celda asociada.
- `anomalies` puede venir vacío (p. ej. clase Normal sin regiones marcadas).
- La escala sale del papel milimétrico (`calibration.source = "cuadricula"`): 1 mm = 40 ms. El voltaje
  sale del pulso de calibración de 1 mV, que se busca con las ganancias de 10, 5, 20 y 2.5 mm/mV
  (`calibration.mm_per_mV`); sin pulso, 10 mm/mV.
- `quality.grid`: `"papel"` (cuadrícula encontrada) o `"manual"` (distribución del médico).
  `quality.format`: formato leído (`3x4+1`, `3x4+2`, `6x2+1`…).
- `measurements`: FC, PR, QRS, QT, QTc (Bazett; también Hodges y Fridericia) y ejes P/QRS/T
  medidos sobre la foto (`ai/ecg_measure.py`). Cada valor puede ser `null` si no se pudo medir
  (p. ej. PR sin onda P clara). Frente a lo impreso por el equipo en fotos reales: FC ±3 lpm, QRS ~10 ms,
  QT 10–50 ms más corto.
- `layout`: esquinas y divisiones que usó el lector, sólo para 3×4 + 1 ritmo (el formato que la
  web sabe corregir a mano); `null` en los demás formatos.

**Response `422`** — imagen no procesable como ECG. **No hay prediagnóstico.** `reason` dice por
qué y `message` lo dice en palabras para el médico y el paciente (el backend lo guarda con el
estudio). Mapea al diseño [`12-estudio-ia-error.svg`](../../web/diseno-figma/12-estudio-ia-error.svg):
```json
{
  "error": "signal_not_detected",
  "reason": "no_grid",
  "message": "La foto no muestra el papel milimetrico de un electrocardiograma.",
  "detail": "No se encontro el papel milimetrico de un electrocardiograma."
}
```

| `reason` | Qué pasó |
|---|---|
| `no_grid` | No hay papel milimétrico (una cara, un chat, un paisaje, un documento). |
| `no_traces` | Hay cuadrícula pero no filas de trazo (papel en blanco, foto muy cortada). |
| `rows_irregular` | Las filas no están igual de espaciadas: falta leer alguna y las derivaciones saldrían corridas. |
| `rows_cut` | Ninguna fila se ve completa (10 s): una sombra, un dedo, un pliegue o el borde de la foto tapan un extremo. |
| `layout_unknown` | Formato no soportado (12×1) o ambiguo (6 filas que pueden ser 3×4 + 3 ritmos o 6×2). |
| `leads_incomplete` | No se leyeron las 12 derivaciones. |
| `no_beats` | No se distinguen latidos (frecuencia fuera de 25–250 lpm). |
| `low_signal_amplitude`, `few_valid_leads` | La señal leída no tiene amplitud de un ECG. |

**Otros códigos** (mismo cuerpo `{error, message, detail?}`): `400` `missing_image`,
`401` `unauthorized` (service key, si está habilitada), `413` `payload_too_large` (> 15 MB),
`415` `unsupported_media_type`, `503` `model_not_loaded`.

---

## Versionado del modelo
- `model_version` (semver) viaja en cada respuesta y se **persiste** en la tabla `predictions`
  para trazabilidad y pruebas de no-regresión.
- Artefactos que acompañan cada versión: `model.pkl` (bundle XGBoost + columnas + clases;
  ONNX opcional a futuro), `baseline.json` (media/desv. por feature de la clase Normal, para el
  z-score) y `metrics.json`. Se generan con `ai/build_features.py` + `ai/train_model.py`.

## Pruebas mínimas del servicio
- Unitarias del pipeline (pytest) sobre imágenes de `ai/samples/`.
- Caso feliz `/predict` → 200 con las 4 clases.
- Caso de imagen inválida → 422 con `reasons`.
- Latencia < 5 s en CPU sobre muestra representativa (RNF-05).
