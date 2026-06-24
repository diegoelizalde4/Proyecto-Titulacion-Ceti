"""Pruebas unitarias del extractor de features (build_features).

Usan senales sinteticas: rapidas, deterministas, sin depender de imagenes.
"""

import numpy as np
import pandas as pd
import pytest

import build_features as bf


def _synthetic_ecg(fs=160.0, secs=3.0, hr=75.0):
    """Senal tipo ECG simple: picos R periodicos sobre linea de base ruidosa."""
    n = int(fs * secs)
    t = np.arange(n) / fs
    v = 0.05 * np.sin(2 * np.pi * 1.0 * t)  # ondulacion basal
    rr = 60.0 / hr
    for k in range(int(secs / rr) + 1):
        center = int(k * rr * fs)
        if 0 <= center < n:
            for j in range(-2, 3):  # pico estrecho
                if 0 <= center + j < n:
                    v[center + j] += 1.0 * (1 - abs(j) / 3)
    return v, t


# -------------------- statistical_features --------------------

def test_statistical_features_keys_and_finitud():
    v, _ = _synthetic_ecg()
    f = bf.statistical_features(v)
    assert {"mean", "std", "ptp", "rms", "skew", "kurt"} <= set(f)
    assert np.isfinite(f["ptp"]) and f["ptp"] > 0


def test_statistical_features_empty_returns_nan():
    f = bf.statistical_features(np.array([]))
    assert all(np.isnan(x) for x in f.values())


# -------------------- detect_rpeaks --------------------

def test_detect_rpeaks_cuenta_aprox_correcta():
    fs, secs, hr = 160.0, 6.0, 75.0
    v, _ = _synthetic_ecg(fs=fs, secs=secs, hr=hr)
    rp = bf.detect_rpeaks(v, fs)
    esperado = hr / 60.0 * secs  # ~7-8 latidos
    assert abs(len(rp) - esperado) <= 2


# -------------------- clinical_features --------------------

def test_clinical_features_hr_razonable():
    fs = 160.0
    v, _ = _synthetic_ecg(fs=fs, secs=6.0, hr=80.0)
    f = bf.clinical_features(v, fs)
    assert f["n_beats"] >= 4
    assert 50 <= f["hr"] <= 120  # cerca de 80 bpm


# -------------------- image_features (ensamblado) --------------------

def test_image_features_columnas_estables():
    """Una imagen sintetica con las 13 derivaciones -> fila con prefijos por lead."""
    fs = 160.0
    rows = []
    leads = bf.STANDARD_LEADS + ["Extra(II)"]
    for lead in leads:
        v, t = _synthetic_ecg(fs=fs)
        for i, (ti, vi) in enumerate(zip(t, v)):
            rows.append({"derivacion": lead, "sample_idx": i,
                         "t_seg": ti, "voltage_mV": vi})
    df = pd.DataFrame(rows)
    feats = bf.image_features(df)
    # Debe haber columnas por cada lead estandar y por el ritmo canonico
    assert any(k.startswith("II_") for k in feats)
    assert any(k.startswith(f"{bf.RHYTHM_KEY}_") for k in feats)
    assert np.isfinite(feats["II_ptp"])
