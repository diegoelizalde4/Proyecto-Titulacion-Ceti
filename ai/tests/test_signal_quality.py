"""Pruebas unitarias de la compuerta de calidad/validez de señal (signal_quality).

Usan señales sintéticas (no dependen de imágenes ni del modelo): rápidas y
deterministas. Cubren ECG plausible, imagen plana, ruido de baja amplitud y
extracción vacía.
"""
import numpy as np
import pytest

import signal_quality as sq


def _signals(ptp_mV, n_leads=13, n=500):
    """Dict de señales sintéticas: cada derivación una onda de rango pico-a-pico dado."""
    t = np.linspace(0, 3, n)
    out = {}
    for i in range(n_leads):
        v = (ptp_mV / 2.0) * np.sin(2 * np.pi * 1.2 * t)  # PTP ≈ ptp_mV
        out[f"L{i}"] = [{"voltage_mV": float(x)} for x in v]
    return out


def test_ecg_plausible_es_aceptado():
    q = sq.assess_quality(_signals(1.0), calibration_ok=True)
    assert q["is_ecg"] is True
    assert q["reasons"] == []
    assert q["n_valid_leads"] == 13
    assert q["score"] > 0.8


def test_imagen_plana_es_rechazada():
    # PTP ~0 en todas las derivaciones (imagen en blanco/negra).
    q = sq.assess_quality(_signals(0.0), calibration_ok=False)
    assert q["is_ecg"] is False
    assert "few_valid_leads" in q["reasons"]
    assert q["score"] == 0.0


def test_baja_amplitud_es_rechazada():
    # Señal con amplitud por debajo del mínimo fisiológico (tipo ruido).
    q = sq.assess_quality(_signals(0.18), calibration_ok=True)
    assert q["is_ecg"] is False
    assert "low_signal_amplitude" in q["reasons"]


def test_extraccion_vacia_es_rechazada():
    q = sq.assess_quality({}, calibration_ok=True)
    assert q["is_ecg"] is False
    assert q["reasons"] == ["no_leads_extracted"]
    assert q["n_leads"] == 0


def test_pocas_derivaciones_validas_rechaza():
    # Solo 3 derivaciones con señal buena (< MIN_VALID_LEADS) -> rechazo.
    good = _signals(1.0, n_leads=3)
    q = sq.assess_quality(good, calibration_ok=True)
    assert q["n_valid_leads"] == 3
    assert q["is_ecg"] is False
    assert "few_valid_leads" in q["reasons"]


def test_umbral_frontera_median_ptp():
    # Justo por encima del umbral de amplitud -> aceptado.
    q = sq.assess_quality(_signals(sq.MIN_MEDIAN_PTP_MV + 0.05))
    assert q["is_ecg"] is True
