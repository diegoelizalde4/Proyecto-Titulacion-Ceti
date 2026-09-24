"""Pruebas de conformidad del servicio HTTP (serve.py) con el contrato
`docs/api/ia-service.md` + `docs/api/ia-openapi.yaml`.

Usa FastAPI TestClient. Requiere el modelo entrenado (outputs/model/model.pkl)
y una imagen de muestra; si faltan, se salta.
"""
import json
from pathlib import Path

import pytest

AI_DIR = Path(__file__).resolve().parents[1]
MODEL = AI_DIR / "outputs" / "model" / "model.pkl"
SAMPLES = AI_DIR / "samples"

pytestmark = pytest.mark.skipif(
    not MODEL.exists(), reason="No hay model.pkl; corre train_model.py primero.")


@pytest.fixture(scope="module")
def client():
    from fastapi.testclient import TestClient
    import serve
    return TestClient(serve.app)


def _sample() -> Path:
    for ext in ("*.jpg", "*.jpeg", "*.png"):
        hits = sorted(SAMPLES.glob(ext))
        if hits:
            return hits[0]
    pytest.skip("No hay imágenes en samples/.")


def test_health_contrato(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] in ("ok", "degraded")
    assert "model_version" in body and "model_loaded" in body


def test_predict_200_contrato(client):
    img = _sample()
    with open(img, "rb") as f:
        r = client.post("/predict", files={"image": (img.name, f, "image/jpeg")},
                        data={"study_id": "test-123"})
    assert r.status_code == 200, r.text
    body = r.json()
    for k in ("model_version", "predicted_class", "confidence", "anomalies",
              "calibration", "processing_ms"):
        assert k in body
    assert body["predicted_class"] in {"HB", "MI", "Normal", "PMI"}
    assert set(body["confidence"]) == {"HB", "MI", "Normal", "PMI"}
    assert abs(sum(body["confidence"].values()) - 1.0) < 1e-3
    for a in body["anomalies"]:
        assert {"lead", "label", "z"} <= set(a)
    assert {"mm_per_s", "mm_per_mV", "ok"} <= set(body["calibration"])
    # El backend guarda estas imagenes junto al estudio (galeria y "como se obtuvo la senal").
    assert set(body["visuals"]) == {"overlay", "calibration", "waveforms", "grid"}
    # Mediciones del trazo (FC, PR, QRS, QT/QTc, ejes) medidas sobre la foto.
    assert {"hr_bpm", "qrs_ms", "qt_ms", "qtc_ms", "qrs_axis"} <= set(body["measurements"])


def test_predict_sin_imagenes_si_se_piden_desactivadas(client):
    img = _sample()
    with open(img, "rb") as f:
        r = client.post("/predict", files={"image": (img.name, f, "image/jpeg")}, data={"visuals": "false"})
    assert r.status_code == 200
    assert "visuals" not in r.json()


def test_predict_415_tipo_no_soportado(client):
    r = client.post("/predict",
                    files={"image": ("x.txt", b"no soy imagen", "text/plain")})
    assert r.status_code == 415
    assert r.json()["error"] == "unsupported_media_type"


def test_predict_422_no_decodificable(client):
    # Bytes no decodificables como imagen -> el pipeline no obtiene señal -> 422.
    r = client.post("/predict",
                    files={"image": ("x.jpg", b"NOT_AN_IMAGE_garbage", "image/jpeg")})
    assert r.status_code == 422
    body = r.json()
    assert body["error"] == "signal_not_detected"
    assert "message" in body


def _jpeg_bytes(arr):
    import io
    from PIL import Image
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="JPEG")
    buf.seek(0)
    return buf


def test_predict_422_imagen_en_blanco(client):
    # Imagen válida (decodificable) pero que NO es un ECG -> compuerta de calidad -> 422.
    import numpy as np
    blank = np.full((1000, 1400, 3), 255, dtype=np.uint8)
    r = client.post("/predict", files={"image": ("blank.jpg", _jpeg_bytes(blank), "image/jpeg")})
    assert r.status_code == 422
    assert r.json()["error"] == "signal_not_detected"


def test_predict_422_ruido_aleatorio(client):
    # Ruido aleatorio (no ECG) -> baja amplitud -> compuerta de calidad -> 422.
    import numpy as np
    noise = np.random.default_rng(0).integers(0, 256, (1000, 1400, 3), dtype=np.uint8)
    r = client.post("/predict", files={"image": ("noise.jpg", _jpeg_bytes(noise), "image/jpeg")})
    assert r.status_code == 422
    assert r.json()["error"] == "signal_not_detected"


def test_predict_200_incluye_quality(client):
    # Un ECG real debe pasar la compuerta (is_ecg True) y traer el bloque quality.
    img = _sample()
    with open(img, "rb") as f:
        r = client.post("/predict", files={"image": (img.name, f, "image/jpeg")})
    assert r.status_code == 200
    q = r.json()["quality"]
    assert q["is_ecg"] is True and q["n_valid_leads"] >= 6


def test_predict_devuelve_la_distribucion_y_acepta_una_manual(client):
    img = SAMPLES / "dataset_MI_ejemplo.jpg"
    with open(img, "rb") as f:
        r = client.post("/predict", files={"image": (img.name, f, "image/jpeg")}, data={"visuals": "false"})
    layout = r.json()["layout"]
    assert len(layout["quad"]) == 4 and len(layout["rows"]) == 3 and len(layout["cols"]) == 3
    with open(img, "rb") as f:
        m = client.post("/predict", files={"image": (img.name, f, "image/jpeg")},
                        data={"visuals": "false", "layout": json.dumps(layout)})
    assert m.status_code == 200
    assert m.json()["quality"]["grid"] == "manual"
    assert m.json()["predicted_class"] == r.json()["predicted_class"]


@pytest.mark.parametrize("layout", ["no-es-json", json.dumps({"quad": [[0, 0]], "rows": [], "cols": []})])
def test_predict_422_distribucion_manual_invalida(client, layout):
    img = SAMPLES / "dataset_MI_ejemplo.jpg"
    with open(img, "rb") as f:
        r = client.post("/predict", files={"image": (img.name, f, "image/jpeg")},
                        data={"visuals": "false", "layout": layout})
    assert r.status_code == 422
    assert r.json()["error"] == "invalid_layout"
