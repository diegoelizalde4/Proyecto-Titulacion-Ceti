# Contrato del Microservicio de IA — CardioDetect

> **Congelado en Sprint 0.** Define la interfaz HTTP del microservicio de IA (FastAPI)
> que consume el backend Laravel. Spec **machine-readable** (para generar mocks):
> [`ia-openapi.yaml`](ia-openapi.yaml). Implementación: [`ai/serve.py`](../../ai/serve.py) +
> [`ai/predict.py`](../../ai/predict.py). Este documento y el YAML están **sincronizados con el código**.

## Resumen

| | |
|---|---|
| **Tecnología** | Python · FastAPI · XGBoost (`model.pkl`) en CPU · ONNX opcional (futuro) |
| **Despliegue** | Docker → Azure Container Apps (scale-to-zero) |
| **Consumidor** | Backend Laravel (red interna, no expuesto a clientes) |
| **Autenticación** | Clave de servicio en header `X-Service-Key` (secreto en Key Vault) |
| **SLA de latencia** | < 5 s por imagen en CPU (RNF-05) |

El servicio es **stateless**: recibe una imagen, ejecuta el pipeline por capas
(`ecg_layered_analyzer` → `ecg_physical` → features `neurokit2` → clasificador XGBoost/ONNX
→ localizador de anomalías por z-score) y devuelve el resultado. No persiste nada;
el almacenamiento (Blob, BD) es responsabilidad del backend.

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
| `image` | file (JPG/PNG) | ✅ | Foto del ECG impreso (layout 3×4 + ritmo). |
| `study_id` | string | ❌ | Para trazabilidad/log; el servicio no lo persiste. |

**Response `200`** — predicción exitosa:
```json
{
  "model_version": "1.0.0",
  "predicted_class": "MI",
  "confidence": { "MI": 0.594, "HB": 0.313, "Normal": 0.082, "PMI": 0.011 },
  "anomalies": [
    { "lead": "aVR", "label": "Desnivel ST", "z": -7.73, "bbox": [400, 0, 400, 276] },
    { "lead": "V5", "label": "Onda T anomala", "z": 3.44, "bbox": [1199, 276, 400, 462] }
  ],
  "calibration": { "mm_per_s": 25, "mm_per_mV": 10, "sec_per_px": 0.00105, "mv_per_px": 0.00265, "ok": true },
  "quality": { "is_ecg": true, "score": 1.0, "n_leads": 13, "n_valid_leads": 13, "median_ptp_mV": 1.16, "calibration_ok": true, "reasons": [] },
  "processing_ms": 322.6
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
- `calibration.ok` = `true` si se detectó el pulso patrón; `false` si se usó fallback de rejilla.

**Response `422`** — imagen no procesable como ECG. Dos causas: (a) no decodificable,
o (b) decodifica pero la **compuerta de calidad** la marca como no-ECG
(`quality.is_ecg=false`; `detail` lista las causas: `few_valid_leads`, `low_signal_amplitude`,
`no_leads_extracted`). Mapea al diseño
[`12-estudio-ia-error.svg`](../../web/diseno-figma/12-estudio-ia-error.svg):
```json
{
  "error": "signal_not_detected",
  "message": "La imagen no parece ser un ECG valido.",
  "detail": "few_valid_leads, low_signal_amplitude"
}
```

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
