"""Pruebas de integracion sobre las imagenes de muestra (ai/samples/).

Verifican que el pipeline completo corre de punta a punta y produce una
extraccion estructuralmente sana. Sirven de red de regresion: si una mejora
de robustez/precision rompe la estructura basica, estas pruebas fallan.

Los umbrales se calibraron contra el comportamiento real observado en las
muestras (ver baseline en docs / validate_dataset.py).
"""

import numpy as np
import pytest

from conftest import SAMPLES_DIR
from process_single_ecg import process_one
from ecg_inference import process_ecg_for_inference
from quality import score_extraction

SAMPLES = sorted(SAMPLES_DIR.glob("*.jpg"))

pytestmark = pytest.mark.skipif(not SAMPLES, reason="No hay imagenes en ai/samples/")


@pytest.fixture(scope="module", params=[p.name for p in SAMPLES])
def sample_result(request):
    path = SAMPLES_DIR / request.param
    result = process_one(path, output_dir=SAMPLES_DIR.parent / "outputs",
                         save_csv=False, save_viz=False, verbose=False)
    return request.param, result


def test_pipeline_runs_and_detects_structure(sample_result):
    name, result = sample_result
    assert result["grid_box"] is not None, f"{name}: no detecto el grid"
    assert len(result["h_bounds"]) == 5, f"{name}: filas incompletas"
    assert len(result["v_bounds"]) == 5, f"{name}: columnas incompletas"
    assert len(result["cells"]) == 13, f"{name}: se esperaban 13 derivaciones"


def test_quality_is_usable(sample_result):
    name, result = sample_result
    q = score_extraction(result)
    assert q.status in ("ok", "partial"), f"{name}: extraccion {q.status} ({q.reasons})"
    assert q.grid_detected
    # Al menos la mitad de las derivaciones deben traer senal real
    assert q.leads_with_signal >= 6, f"{name}: solo {q.leads_with_signal} con senal"


def test_pipeline_is_deterministic(sample_result):
    name, result = sample_result
    q1 = score_extraction(result)
    again = process_one(SAMPLES_DIR / name, output_dir=SAMPLES_DIR.parent / "outputs",
                        save_csv=False, save_viz=False, verbose=False)
    q2 = score_extraction(again)
    assert q1.as_dict() == q2.as_dict(), f"{name}: resultado no determinista"


def test_inference_matrix_shape(sample_result):
    name, _ = sample_result
    res = process_ecg_for_inference(SAMPLES_DIR / name, n_samples=500,
                                    do_preprocess=True)
    matrix = res["matrix"]
    assert matrix.ndim == 2
    assert matrix.shape[1] == 500, f"{name}: n_samples incorrecto"
    assert matrix.shape[0] >= 12, f"{name}: pocas derivaciones en la matriz"
    assert np.isfinite(matrix).all(), f"{name}: la matriz tiene NaN/inf"
