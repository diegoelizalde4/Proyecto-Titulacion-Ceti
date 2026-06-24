"""Pruebas del preprocesamiento robusto y el extractor de traza genérico
(robust_preprocess), pensados para imágenes de ECG de baja calidad.

Usan imágenes de muestra versionadas en samples/ (no dependen del dataset ni de
las descargas web). Si no hay imagen, se saltan.
"""
from pathlib import Path

import numpy as np
import pytest

AI_DIR = Path(__file__).resolve().parents[1]
SAMPLES = AI_DIR / "samples"


def _sample() -> Path:
    for name in ("dataset_MI_ejemplo.jpg", "Prueba3.jpg", "Prueba5.jpg"):
        p = SAMPLES / name
        if p.exists():
            return p
    pytest.skip("No hay imágenes en samples/.")


def test_assess_quality_keys():
    import robust_preprocess as rp
    q = rp.assess_quality(_sample())
    for k in ("nitidez_laplaciano", "contraste_std", "ruido_residuo",
              "inclinacion_deg", "fraccion_tinta"):
        assert k in q
    assert q["nitidez_laplaciano"] > 0


def test_preprocess_devuelve_imagen():
    import robust_preprocess as rp
    out = rp.preprocess(_sample())
    assert isinstance(out, np.ndarray) and out.ndim == 3 and out.size > 0


def test_preprocess_steps_incluye_etapas():
    import robust_preprocess as rp
    _, stages, meta = rp.preprocess(_sample(), steps=True)
    assert {"original", "limpio"} <= set(stages)
    assert "deskew_angle" in meta


def test_extractor_generico_obtiene_senal():
    import robust_preprocess as rp
    x, v, cov = rp.extract_trace_generic(_sample(), n_samples=500)
    # Debe obtener una señal del largo pedido y cubrir la mayoría de columnas
    assert len(v) == 500
    assert 0.0 <= cov <= 1.0 and cov > 0.5
    assert np.isfinite(v).all()
