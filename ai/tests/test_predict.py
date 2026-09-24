"""Prueba de contrato del nucleo de inferencia (predict.EcgPredictor).

Es una prueba de integracion: requiere un modelo entrenado (outputs/model/model.pkl)
y una imagen de muestra. Si falta el modelo, se SALTA (no rompe CI antes de entrenar).
"""

from pathlib import Path

import pytest

AI_DIR = Path(__file__).resolve().parents[1]
MODEL = AI_DIR / "outputs" / "model" / "model.pkl"
SAMPLES = AI_DIR / "samples"


pytestmark = pytest.mark.skipif(
    not MODEL.exists(),
    reason="No hay model.pkl; corre build_features.py + train_model.py primero.")


def _any_sample() -> Path:
    for ext in ("*.jpg", "*.jpeg", "*.png"):
        hits = sorted(SAMPLES.glob(ext))
        if hits:
            return hits[0]
    pytest.skip("No hay imagenes en samples/.")


def test_predict_cumple_contrato():
    from predict import EcgPredictor
    pred = EcgPredictor(model_path=MODEL)
    result = pred.predict(_any_sample())

    # Estructura del contrato (plan §6.3)
    for key in ("model_version", "predicted_class", "confidence",
                "anomalies", "calibration", "quality", "processing_ms"):
        assert key in result, f"falta '{key}' en la respuesta"

    # Bloque de calidad/validez bien formado; una muestra real es un ECG
    q = result["quality"]
    assert {"is_ecg", "score", "n_valid_leads", "reasons"} <= set(q)
    assert q["is_ecg"] is True

    # La clase predicha es una de las 4 validas
    assert result["predicted_class"] in {"HB", "MI", "Normal", "PMI"}

    # Confianzas: 4 clases y suman ~1
    conf = result["confidence"]
    assert set(conf) == {"HB", "MI", "Normal", "PMI"}
    assert abs(sum(conf.values()) - 1.0) < 1e-3

    # Anomalias bien formadas
    for a in result["anomalies"]:
        assert {"lead", "label", "z"} <= set(a)

    assert result["processing_ms"] > 0


def test_predict_devuelve_imagenes_del_procesamiento():
    import base64
    from predict import EcgPredictor
    pred = EcgPredictor(model_path=MODEL)
    sin = pred.predict(_any_sample())
    assert "visuals" not in sin  # por defecto no se generan (build_features y validaciones)

    con = pred.predict(_any_sample(), visuals=True)
    assert set(con["visuals"]) == {"overlay", "calibration", "waveforms", "grid"}
    for b64 in con["visuals"].values():
        assert base64.b64decode(b64)[:3] == b"\xff\xd8\xff"  # JPEG
