"""
ECG Inference Service  (P2.3 - servicio FastAPI)
================================================

Expone el nucleo de inferencia (predict.EcgPredictor) como microservicio HTTP,
conforme al CONTRATO CONGELADO en `docs/api/ia-service.md` + `docs/api/ia-openapi.yaml`.
Lo consume el backend Laravel: recibe la imagen, la reenvia aqui, persiste la prediccion.

ENDPOINTS:
  GET  /health    -> {"status":"ok","model_version":"1.0.0","model_loaded":true}
  POST /predict   -> multipart (campo "image" + "study_id" opcional) -> JSON del contrato

ARRANQUE LOCAL:
    uvicorn serve:app --host 0.0.0.0 --port 8000
    # docs interactivas en http://localhost:8000/docs

VARIABLES DE ENTORNO (opcionales):
    ECG_MODEL_PATH      (def outputs/model/model.pkl)
    ECG_BASELINE_PATH   (def outputs/model/baseline.json)
    ECG_SERVICE_KEY     si se define, /predict exige el header X-Service-Key con ese valor.

DEPENDENCIAS: fastapi, uvicorn[standard], python-multipart (+ las del modelo)
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, Header, UploadFile
from fastapi.responses import JSONResponse

from ecg_grid import LayoutError
from predict import EcgPredictor, NotAnEcg

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/bmp", "image/tiff"}
MAX_BYTES = 15 * 1024 * 1024  # 15 MB

app = FastAPI(title="CardioDetect — Servicio de IA",
              version="1.0.0",
              description="Clasificacion de ECG (HB/MI/Normal/PMI) + anomalias. "
                          "Contrato: docs/api/ia-service.md")

_predictor: EcgPredictor | None = None


def get_predictor() -> EcgPredictor:
    """Carga perezosa del modelo (una sola vez por proceso)."""
    global _predictor
    if _predictor is None:
        _predictor = EcgPredictor(
            model_path=Path(os.getenv("ECG_MODEL_PATH",
                                      "outputs/model/model.pkl")),
            baseline_path=Path(os.getenv("ECG_BASELINE_PATH",
                                         "outputs/model/baseline.json")),
        )
    return _predictor


def _error(status: int, code: str, message: str, detail: str | None = None,
           reason: str | None = None) -> JSONResponse:
    """Cuerpo de error uniforme del contrato: {error, message, detail?, reason?}."""
    body = {"error": code, "message": message}
    if detail is not None:
        body["detail"] = detail
    if reason is not None:
        body["reason"] = reason
    return JSONResponse(status_code=status, content=body)


@app.on_event("startup")
def _warmup() -> None:
    # Falla rapido al arrancar si el modelo no esta disponible.
    get_predictor()


@app.get("/health")
def health() -> dict:
    try:
        version = get_predictor().model_version
        loaded = True
    except Exception:
        version, loaded = None, False
    return {"status": "ok" if loaded else "degraded",
            "model_version": version, "model_loaded": loaded}


@app.post("/predict")
async def predict(image: UploadFile = File(...),
                  study_id: str | None = Form(None),
                  visuals: bool = Form(True),
                  layout: str | None = Form(None),
                  x_service_key: str | None = Header(default=None)):
    # Autenticacion de servicio (opcional, gated por env)
    expected = os.getenv("ECG_SERVICE_KEY")
    if expected and x_service_key != expected:
        return _error(401, "unauthorized", "X-Service-Key invalida o ausente.")

    if image.content_type not in ALLOWED_TYPES:
        return _error(415, "unsupported_media_type",
                      f"Tipo no soportado: {image.content_type}. Usa JPG/PNG/BMP/TIFF.")
    data = await image.read()
    if not data:
        return _error(400, "missing_image", "No se recibio ninguna imagen.")
    if len(data) > MAX_BYTES:
        return _error(413, "payload_too_large", "Imagen demasiado grande (>15MB).")

    # Distribucion manual de las derivaciones (el medico corrigio la cuadricula).
    manual_layout = None
    if layout:
        try:
            manual_layout = json.loads(layout)
        except ValueError:
            return _error(422, "invalid_layout", "La distribucion manual no es JSON valido.")

    # Modelo cargado?
    try:
        predictor = get_predictor()
    except Exception as e:
        return _error(503, "model_not_loaded", "El modelo no esta disponible.", str(e))

    suffix = Path(image.filename or "ecg.jpg").suffix or ".jpg"
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(data)
            tmp_path = Path(tmp.name)
        try:
            result = predictor.predict(tmp_path, visuals=visuals, layout=manual_layout)
        except LayoutError as e:
            return _error(422, "invalid_layout", "La distribucion manual no es valida.", str(e))
        except NotAnEcg as e:
            # Compuerta de validez: sin papel de ECG, sin filas de trazo, formato no
            # reconocido o sin latidos -> no hay prediagnostico.
            return _error(422, "signal_not_detected", e.message, e.detail or e.reason, reason=e.reason)
        return JSONResponse(result)
    except Exception as e:  # el pipeline no pudo procesar la imagen
        # Mapea al diseno de error "12-estudio-ia-error" del frontend.
        return _error(422, "signal_not_detected",
                      "No se detecto la senal del ECG en la imagen.", str(e))
    finally:
        if tmp_path and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
