"""
ECG Extraction Quality Module
=============================
Puntua la calidad de una extraccion del pipeline (resultado de
`process_single_ecg.process_one`) con metricas objetivas y banderas de fallo.

Sirve para:
  - Reporte de validacion sobre el dataset (`validate_dataset.py`).
  - Pruebas automatizadas (`tests/`).
  - Decidir el `status` que el microservicio de IA devolvera al backend
    (mapea a las `reasons` del contrato `docs/api/ia-service.md`).

NO modifica el pipeline; solo lo evalua.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict

import numpy as np


# -----------------------------------------------------------------------------
# Umbrales (heuristicos, ajustables). Centralizados para tunear en un solo lugar.
# -----------------------------------------------------------------------------
EXPECTED_ROWS = 4            # 3 filas de derivaciones + 1 de ritmo
EXPECTED_COLS = 4            # layout 3x4
EXPECTED_LEADS = 13          # 12 derivaciones + 1 extra (ritmo)
MIN_LEADS_OK = 12            # minimo aceptable para considerar "ok"
MIN_LEADS_FAILED = 8         # por debajo de esto: extraccion fallida

MIN_PTP_MV = 0.05            # amplitud pico-a-pico minima para "lead con senal"
MAX_PTP_MV = 8.0             # por encima: amplitud implausible (escala mal calibrada)
MIN_LEADS_WITH_SIGNAL_OK = 10
MIN_LEADS_WITH_SIGNAL_FAILED = 6

# Razones de fallo (alineadas con docs/api/ia-service.md -> response 422)
REASON_NO_GRID = "no_grid_detected"
REASON_ROWS = "rows_incomplete"
REASON_COLS = "columns_incomplete"
REASON_LEADS = "not_12_lead_layout"
REASON_CALIB = "calibration_fallback"
REASON_FLAT = "weak_or_flat_signal"
REASON_AMPLITUDE = "implausible_amplitude"


@dataclass
class QualityScore:
    status: str                       # "ok" | "partial" | "failed"
    reasons: list = field(default_factory=list)
    grid_detected: bool = False
    n_rows: int = 0
    n_cols: int = 0
    n_leads: int = 0
    calibration_detected: bool = False
    n_pulses: int = 0
    leads_with_signal: int = 0
    median_ptp_mv: float = 0.0

    def as_dict(self):
        return asdict(self)


def _lead_ptp_mv(rows):
    """Amplitud pico-a-pico (mV) de una derivacion (lista de dicts con voltage_mV)."""
    if not rows:
        return 0.0
    v = np.array([r["voltage_mV"] for r in rows], dtype=np.float64)
    v = v[np.isfinite(v)]
    if v.size == 0:
        return 0.0
    return float(np.ptp(v))


def score_extraction(result, image_shape=None):
    """
    Evalua un resultado de `process_one`.

    Parametros
    ----------
    result : dict  - debe contener grid_box, h_bounds, v_bounds, cells, scale, signals
    image_shape : (H, W) | None  - opcional, para validar el area del grid

    Returns
    -------
    QualityScore
    """
    reasons = []

    grid_box = result.get("grid_box")
    h_bounds = result.get("h_bounds") or []
    v_bounds = result.get("v_bounds") or []
    cells = result.get("cells") or {}
    scale = result.get("scale") or {}
    signals = result.get("signals") or {}

    # --- Grid ---
    grid_detected = False
    if grid_box is not None:
        gw = grid_box[2] - grid_box[0]
        gh = grid_box[3] - grid_box[1]
        grid_detected = gw > 0 and gh > 0
        if grid_detected and image_shape is not None:
            H, W = image_shape
            # El grid deberia cubrir una fraccion razonable de la imagen
            if (gw * gh) < 0.10 * H * W:
                grid_detected = False
    if not grid_detected:
        reasons.append(REASON_NO_GRID)

    # --- Filas / columnas ---
    n_rows = max(0, len(h_bounds) - 1)
    n_cols = max(0, len(v_bounds) - 1)
    if n_rows < EXPECTED_ROWS:
        reasons.append(REASON_ROWS)
    if n_cols < EXPECTED_COLS:
        reasons.append(REASON_COLS)

    # --- Derivaciones ---
    n_leads = len(cells)
    if n_leads < MIN_LEADS_OK:
        reasons.append(REASON_LEADS)

    # --- Calibracion ---
    calibration_detected = bool(scale) and not scale.get("fallback", True)
    n_pulses = int(scale.get("n_pulses", 0) or 0)
    if not calibration_detected:
        reasons.append(REASON_CALIB)

    # --- Senal por derivacion ---
    ptps = [_lead_ptp_mv(rows) for rows in signals.values()]
    ptps = [p for p in ptps if p > 0]
    leads_with_signal = sum(1 for p in ptps if p >= MIN_PTP_MV)
    median_ptp = float(np.median(ptps)) if ptps else 0.0

    if leads_with_signal < MIN_LEADS_WITH_SIGNAL_OK:
        reasons.append(REASON_FLAT)
    if median_ptp > MAX_PTP_MV:
        reasons.append(REASON_AMPLITUDE)

    # --- Estado global ---
    failed = (
        REASON_NO_GRID in reasons
        or n_leads < MIN_LEADS_FAILED
        or leads_with_signal < MIN_LEADS_WITH_SIGNAL_FAILED
    )
    if failed:
        status = "failed"
    elif reasons:
        status = "partial"
    else:
        status = "ok"

    return QualityScore(
        status=status,
        reasons=reasons,
        grid_detected=grid_detected,
        n_rows=n_rows,
        n_cols=n_cols,
        n_leads=n_leads,
        calibration_detected=calibration_detected,
        n_pulses=n_pulses,
        leads_with_signal=leads_with_signal,
        median_ptp_mv=round(median_ptp, 4),
    )
