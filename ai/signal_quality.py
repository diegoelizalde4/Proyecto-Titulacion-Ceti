"""
Compuerta de calidad / validez de la señal de ECG  (mejora de robustez).
========================================================================

Problema que resuelve: el pipeline físico es tolerante y **casi nunca lanza una
excepción**. Ante una imagen que NO es un ECG (una foto en blanco, ruido, un
documento cualquiera), `process_one` igual devuelve 13 "derivaciones" con señal
degenerada, y el clasificador emite una clase con confianza arbitraria. En un
sistema clínico HITL eso es peligroso: se mostraría un prediagnóstico basura.

Esta compuerta evalúa la señal YA extraída (mV físicos) y decide si la entrada
es un ECG plausible, con umbrales **calibrados sobre datos reales vs. entradas
falsas** (ver notebook / tesina). Es intencionalmente simple e interpretable.

Reglas (validadas empíricamente):
  - Una derivación es "válida" si su rango pico-a-pico está en un rango
    fisiológico razonable: PTP ∈ [0.15, 8.0] mV.
  - La entrada es un ECG si: nº derivaciones válidas ≥ 6 (de 13)  Y
    mediana del PTP ≥ 0.30 mV.
  (ECG reales: n_valid 12-13, med_ptp 0.68-1.84. Falsos: planos n_valid=0,
   ruido med_ptp≈0.19 → se rechazan con >2x de margen.)
"""
from __future__ import annotations

import numpy as np

# --- Umbrales calibrados con datos (real vs. no-ECG); ver tesina ---
PHYSIO_PTP_MIN_MV = 0.15   # PTP mínimo para que una derivación cuente como válida
PHYSIO_PTP_MAX_MV = 8.0    # PTP máximo plausible (evita cuenta de artefactos enormes)
MIN_VALID_LEADS = 6        # nº mínimo de derivaciones válidas (de 13)
MIN_MEDIAN_PTP_MV = 0.30   # mediana mínima del PTP entre derivaciones

# Etiquetas de rechazo legibles (para el contrato / UI de error)
REASON_LABELS = {
    "no_leads_extracted": "No se extrajo ninguna derivación.",
    "few_valid_leads": "Muy pocas derivaciones con señal fisiológica.",
    "low_signal_amplitude": "Amplitud de señal demasiado baja (posible imagen sin ECG).",
}


def _lead_ptps(signals_physical: dict) -> np.ndarray:
    """Rango pico-a-pico (mV) de cada derivación con datos."""
    ptps = []
    for pts in signals_physical.values():
        if not pts:
            continue
        v = np.asarray([p["voltage_mV"] for p in pts], dtype=float)
        v = v[np.isfinite(v)]
        if v.size:
            ptps.append(float(np.ptp(v)))
    return np.asarray(ptps, dtype=float)


def assess_quality(signals_physical: dict, calibration_ok: bool = True) -> dict:
    """
    Evalúa si la señal extraída corresponde a un ECG plausible.

    Devuelve un dict (bloque `quality` del contrato):
      { is_ecg, score, n_leads, n_valid_leads, median_ptp_mV,
        calibration_ok, reasons: [str] }
    `reasons` lista SOLO causas de rechazo (vacío si is_ecg=True).
    """
    ptps = _lead_ptps(signals_physical)
    n_leads = int(ptps.size)
    reasons: list[str] = []

    if n_leads == 0:
        return {"is_ecg": False, "score": 0.0, "n_leads": 0, "n_valid_leads": 0,
                "median_ptp_mV": 0.0, "calibration_ok": bool(calibration_ok),
                "reasons": ["no_leads_extracted"]}

    valid = (ptps >= PHYSIO_PTP_MIN_MV) & (ptps <= PHYSIO_PTP_MAX_MV)
    n_valid = int(valid.sum())
    median_ptp = float(np.median(ptps))

    if n_valid < MIN_VALID_LEADS:
        reasons.append("few_valid_leads")
    if median_ptp < MIN_MEDIAN_PTP_MV:
        reasons.append("low_signal_amplitude")

    is_ecg = len(reasons) == 0
    # Score continuo 0..1 (interpretable), saturado en un ECG limpio.
    score = round(min(n_valid / 12.0, 1.0) * min(median_ptp / 0.8, 1.0), 3)

    return {"is_ecg": is_ecg, "score": score, "n_leads": n_leads,
            "n_valid_leads": n_valid, "median_ptp_mV": round(median_ptp, 3),
            "calibration_ok": bool(calibration_ok), "reasons": reasons}
