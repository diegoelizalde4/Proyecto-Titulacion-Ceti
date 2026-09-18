"""Pruebas unitarias del localizador de anomalias (EcgPredictor._anomalies).

No necesitan modelo ni imagen: se construye el predictor sin __init__ y se le
inyecta un baseline sintetico de la clase Normal (media 0.1 mV, desviacion 0.05).
"""

import math

import pytest

from predict import EcgPredictor


def _predictor(baseline: dict) -> EcgPredictor:
    p = object.__new__(EcgPredictor)
    p.baseline = baseline
    return p


BASE = {"V2_st_level": {"mean": 0.1, "std": 0.05},
        "II_r_amp": {"mean": 1.0, "std": 0.2}}
CELLS = {"V2": (100, 200, 350, 320), "II": (0, 200, 250, 320)}


def _feats(v2_z: float, ii_z: float) -> dict:
    return {"V2_st_level": 0.1 + v2_z * 0.05, "II_r_amp": 1.0 + ii_z * 0.2}


def test_reporta_solo_lo_que_supera_el_umbral():
    out = _predictor(BASE)._anomalies(_feats(3.1, 2.9), CELLS, z_thresh=3.0)
    assert [a["lead"] for a in out] == ["V2"]
    a = out[0]
    assert a["label"] == "Desnivel ST"
    assert a["z"] == pytest.approx(3.1, abs=0.01)
    assert a["direction"] == "alta"


def test_el_valor_frontera_cuenta_como_anomalia():
    # |z| >= umbral: exactamente 3.0 se reporta. Valores exactos en binario
    # (media 0, desviacion 0.5, valor 1.5) para que z no quede en 2.9999...
    base = {"V2_st_level": {"mean": 0.0, "std": 0.5}}
    out = _predictor(base)._anomalies({"V2_st_level": 1.5}, CELLS, z_thresh=3.0)
    assert len(out) == 1
    assert out[0]["z"] == 3.0


def test_detecta_desviaciones_hacia_abajo():
    out = _predictor(BASE)._anomalies(_feats(0.0, -4.0), CELLS, z_thresh=3.0)
    assert out[0]["lead"] == "II"
    assert out[0]["direction"] == "baja"


def test_recuadro_en_la_celda_de_la_derivacion():
    out = _predictor(BASE)._anomalies(_feats(3.5, 0.0), CELLS, z_thresh=3.0)
    # bbox = [x, y, ancho, alto] de la celda V2
    assert out[0]["bbox"] == [100, 200, 250, 120]


def test_ordena_de_mas_a_menos_anomalo():
    out = _predictor(BASE)._anomalies(_feats(3.2, -6.0), CELLS, z_thresh=3.0)
    assert [a["lead"] for a in out] == ["II", "V2"]


def test_sin_celdas_no_hay_recuadro_pero_si_anomalia():
    out = _predictor(BASE)._anomalies(_feats(5.0, 0.0), {}, z_thresh=3.0)
    assert out[0]["bbox"] is None


@pytest.mark.parametrize("valor", [math.nan, math.inf, None])
def test_ignora_valores_no_finitos_o_ausentes(valor):
    feats = {"V2_st_level": valor, "II_r_amp": 1.0}
    assert _predictor(BASE)._anomalies(feats, CELLS, z_thresh=3.0) == []


def test_ignora_baselines_con_desviacion_cero_o_sin_baseline():
    base = {"V2_st_level": {"mean": 0.1, "std": 0.0}}
    assert _predictor(base)._anomalies(_feats(50, 50), CELLS, z_thresh=3.0) == []
    assert _predictor({})._anomalies(_feats(50, 50), CELLS, z_thresh=3.0) == []
