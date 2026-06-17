# Contrato del Microservicio de IA — CardioDetect

> **Congelado en Sprint 0.** Define la interfaz HTTP del microservicio de IA (FastAPI)
> que consume el backend Laravel. Mantener sincronizado con `docs/api/openapi.yaml`
> (esquemas `Prediction` y `Anomaly`).

## Resumen

| | |
|---|---|
| **Tecnología** | Python · FastAPI · ONNX Runtime (CPU) |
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
  "confidence": { "MI": 0.88, "HB": 0.07, "PMI": 0.04, "Normal": 0.01 },
  "anomalies": [
    { "lead": "V1", "label": "Elevación ST", "bbox": [344, 196, 80, 68] },
    { "lead": "aVF", "label": "Onda Q patológica", "bbox": [580, 336, 86, 68] }
  ],
  "calibration": { "mm_per_s": 25, "mm_per_mV": 10, "ok": true },
  "processing_ms": 1840
}
```

**Reglas del contrato:**
- `predicted_class` ∈ `{MI, HB, PMI, Normal}` y es el `argmax` de `confidence`.
- `confidence` contiene **las 4 clases** y suma ≈ 1.0.
- `bbox` = `[x, y, w, h]` en **píxeles sobre la imagen original** recibida (el front la escala).
- `anomalies` puede venir vacío (p. ej. clase Normal sin regiones marcadas).

**Response `422`** — no se pudo procesar (sin señal válida). Mapea al diseño
[`12-estudio-ia-error.svg`](../../web/diseno-figma/12-estudio-ia-error.svg):
```json
{
  "error": "signal_not_detected",
  "message": "No se detectó la señal del ECG en la imagen.",
  "reasons": [
    "no_grid_detected",
    "blurry_or_glare",
    "not_12_lead_layout",
    "leads_cropped"
  ],
  "calibration": { "ok": false }
}
```

**Otros códigos:** `400` (imagen ausente/formato inválido), `401` (service key inválida), `503` (modelo no cargado).

---

## Versionado del modelo
- `model_version` (semver) viaja en cada respuesta y se **persiste** en la tabla `predictions`
  para trazabilidad y pruebas de no-regresión.
- Artefactos que acompañan cada versión: `model.onnx`, `baseline.json`
  (media/desv. por derivación·muestra de la clase Normal, para el z-score), y `metrics.json`.

## Pruebas mínimas del servicio
- Unitarias del pipeline (pytest) sobre imágenes de `ai/samples/`.
- Caso feliz `/predict` → 200 con las 4 clases.
- Caso de imagen inválida → 422 con `reasons`.
- Latencia < 5 s en CPU sobre muestra representativa (RNF-05).
