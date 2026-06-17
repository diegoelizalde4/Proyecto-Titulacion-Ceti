"""Pruebas unitarias del modulo de calidad (quality.score_extraction).

Construyen resultados sinteticos tipo `process_one` para validar el scoring.
"""

import numpy as np

from quality import (
    score_extraction,
    REASON_NO_GRID, REASON_CALIB, REASON_FLAT,
    EXPECTED_LEADS,
)


def _signal(ptp_mv, n=500):
    """Genera una derivacion sintetica con amplitud pico-a-pico dada."""
    t = np.linspace(0, 1, n)
    v = (ptp_mv / 2.0) * np.sin(2 * np.pi * 5 * t)
    return [{"sample_idx": i, "t_seg": float(t[i]), "voltage_mV": float(v[i]),
             "x_px": i, "y_px": 0} for i in range(n)]


def _good_result(n_leads=EXPECTED_LEADS, ptp_mv=1.0, fallback=False, n_pulses=4):
    cells = {f"L{i}": (0, 0, 100, 100) for i in range(n_leads)}
    signals = {f"L{i}": _signal(ptp_mv) for i in range(n_leads)}
    return {
        "grid_box": (10, 10, 1000, 800),
        "h_bounds": [10, 210, 410, 610, 800],
        "v_bounds": [10, 260, 510, 760, 1000],
        "cells": cells,
        "scale": {"fallback": fallback, "n_pulses": n_pulses},
        "signals": signals,
    }


def test_good_extraction_is_ok():
    q = score_extraction(_good_result(), image_shape=(800, 1000))
    assert q.status == "ok"
    assert q.reasons == []
    assert q.grid_detected
    assert q.n_leads == EXPECTED_LEADS
    assert q.calibration_detected
    assert q.leads_with_signal == EXPECTED_LEADS


def test_no_grid_is_failed():
    res = _good_result()
    res["grid_box"] = None
    q = score_extraction(res)
    assert q.status == "failed"
    assert REASON_NO_GRID in q.reasons


def test_calibration_fallback_is_partial():
    q = score_extraction(_good_result(fallback=True, n_pulses=0),
                         image_shape=(800, 1000))
    assert q.status == "partial"
    assert REASON_CALIB in q.reasons
    assert not q.calibration_detected


def test_flat_signal_flagged():
    # Amplitud muy por debajo del umbral -> ninguna derivacion "con senal"
    q = score_extraction(_good_result(ptp_mv=0.001), image_shape=(800, 1000))
    assert REASON_FLAT in q.reasons
    assert q.leads_with_signal == 0
    assert q.status == "failed"


def test_grid_too_small_for_image_not_detected():
    res = _good_result()
    res["grid_box"] = (0, 0, 50, 50)  # cubre <10% de una imagen grande
    q = score_extraction(res, image_shape=(800, 1000))
    assert not q.grid_detected
    assert REASON_NO_GRID in q.reasons
