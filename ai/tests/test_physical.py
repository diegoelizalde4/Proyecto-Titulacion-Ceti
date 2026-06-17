"""Pruebas unitarias del modulo de escala fisica (ecg_physical).

Usan datos sinteticos: no dependen de imagenes reales, son rapidas y deterministas.
"""

import numpy as np
import pytest

from ecg_physical import (
    _interp_nans,
    fallback_scale_from_grid,
    extract_signal_physical,
    detect_calibration_pulse_in_row,
)


# -------------------- _interp_nans --------------------

def test_interp_nans_all_nan_returns_zeros():
    arr = np.full(5, np.nan)
    out = _interp_nans(arr)
    assert np.allclose(out, 0.0)


def test_interp_nans_interpolates_interior():
    arr = np.array([0.0, np.nan, 2.0])
    out = _interp_nans(arr)
    assert out[1] == pytest.approx(1.0)


def test_interp_nans_no_nan_unchanged():
    arr = np.array([1.0, 2.0, 3.0])
    out = _interp_nans(arr)
    assert np.allclose(out, arr)


# -------------------- fallback_scale_from_grid --------------------

def test_fallback_scale_is_positive_and_flagged():
    grid_box = (0, 0, 1000, 800)
    h_bounds = [0, 200, 400, 600, 800]
    scale = fallback_scale_from_grid(grid_box, h_bounds)
    assert scale["fallback"] is True
    assert scale["sec_per_px"] > 0
    assert scale["mv_per_px"] > 0
    assert scale["n_pulses"] == 0


# -------------------- extract_signal_physical --------------------

def _synthetic_scale(mv_per_px=0.01, sec_per_px=0.002):
    return {"sec_per_px": sec_per_px, "mv_per_px": mv_per_px, "fallback": False}


def test_extract_signal_sign_convention_and_amplitude():
    """Un pico hacia ARRIBA (y menor) debe dar voltaje POSITIVO y proporcional."""
    H, W = 80, 100
    gray = np.full((H, W), 255, dtype=np.uint8)
    baseline_y = 40
    bump_y = 20
    # Trazo plano en baseline_y, con un escalon hacia arriba en x=[40,60)
    for x in range(W):
        y = bump_y if 40 <= x < 60 else baseline_y
        gray[y, x] = 0

    mv_per_px = 0.01
    scale = _synthetic_scale(mv_per_px=mv_per_px)
    rows = extract_signal_physical(gray, (0, 0, W, H), scale, black_thresh=80)

    assert len(rows) == W
    voltages = np.array([r["voltage_mV"] for r in rows])
    # El maximo debe estar en la zona del pico y ser positivo
    assert voltages.max() > 0
    # Amplitud aprox = (baseline_y - bump_y) * mv_per_px = 20 * 0.01 = 0.2 mV
    assert voltages.max() == pytest.approx((baseline_y - bump_y) * mv_per_px, abs=0.05)


def test_extract_signal_resamples_to_n_samples():
    H, W = 60, 120
    gray = np.full((H, W), 255, dtype=np.uint8)
    gray[30, :] = 0  # linea plana
    rows = extract_signal_physical(gray, (0, 0, W, H), _synthetic_scale(),
                                   black_thresh=80, n_samples=500)
    assert len(rows) == 500


def test_extract_signal_empty_cell_returns_empty():
    gray = np.full((50, 50), 255, dtype=np.uint8)
    assert extract_signal_physical(gray, (0, 0, 1, 1), _synthetic_scale()) == []


# -------------------- detect_calibration_pulse_in_row --------------------

def test_detect_calibration_pulse_tall_thin_rect():
    """Un rectangulo alto y delgado a la izquierda debe detectarse como pulso."""
    H, W = 100, 400
    gray = np.full((H, W), 255, dtype=np.uint8)
    # Pulso: 50 px alto x 8 px ancho cerca del borde izquierdo
    gray[25:75, 10:18] = 0
    pulse = detect_calibration_pulse_in_row(gray, 0, H, x_left=0, x_right=40,
                                            black_thresh=80)
    assert pulse is not None
    assert pulse["height_px"] == pytest.approx(50, abs=4)
    assert pulse["height_px"] > pulse["width_px"]
