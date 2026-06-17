"""
ECG Physical Scale Module
=========================
Detecta el pulso de calibracion del ECG y convierte coordenadas en pixeles
a unidades fisicas (segundos y milivoltios).

ESTANDAR INTERNACIONAL:
  - Velocidad horizontal: 25 mm/s   -> 1 mm = 0.04 s = 40 ms
  - Escala vertical:      10 mm/mV  -> 1 mm = 0.1 mV = 100 uV
  - Pulso de calibracion: 10 mm de alto x 5 mm de ancho = 1 mV x 200 ms
"""

from __future__ import annotations

import cv2
import numpy as np


PAPER_SPEED_MM_PER_SEC = 25.0
VOLTAGE_SCALE_MM_PER_MV = 10.0
PULSE_HEIGHT_MM = 10.0
PULSE_WIDTH_MM  = 5.0
DEFAULT_BLACK_THRESHOLD = 80


def detect_calibration_pulse_in_row(gray, y0, y1, x_left=0, x_right=None,
                                     black_thresh=DEFAULT_BLACK_THRESHOLD):
    """
    Busca el pulso de calibracion en UNA fila del ECG.
    El pulso es un rectangulo alto y delgado (forma de torre) al inicio.
    Devuelve dict {height_px, width_px, x, y, area, solidity} o None.
    """
    H, W = gray.shape
    if x_right is None:
        x_right = int(W * 0.10)
    x_left  = max(0, min(W - 1, x_left))
    x_right = max(0, min(W,     x_right))
    if x_right - x_left < 5:
        return None

    roi = gray[y0:y1, x_left:x_right]
    if roi.size == 0:
        return None

    binary = (roi < black_thresh).astype(np.uint8) * 255
    # Cierre vertical: reconecta las paredes del pulso fragmentadas por el umbral
    # o por ruido (frecuente en fotos reales y tras corregir la inclinacion).
    vkernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 9))
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, vkernel)
    n, _, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=8)
    if n <= 1:
        return None

    row_h = max(1, y1 - y0)
    h_min = int(row_h * 0.15)

    candidates = []
    for i in range(1, n):
        x = stats[i, cv2.CC_STAT_LEFT]
        y = stats[i, cv2.CC_STAT_TOP]
        w = stats[i, cv2.CC_STAT_WIDTH]
        h = stats[i, cv2.CC_STAT_HEIGHT]
        area = stats[i, cv2.CC_STAT_AREA]

        if h < h_min:
            continue
        if w == 0:
            continue
        if h / max(w, 1) < 1.5:
            continue
        if area < 50:
            continue

        bbox_area = w * h
        solidity = area / max(bbox_area, 1)
        # El pulso suele dibujarse como CONTORNO (paredes verticales + tapa
        # horizontal arriba). Su solidity tipica es 0.18-0.30.
        if solidity < 0.15:
            continue

        candidates.append({
            "height_px": int(h),
            "width_px":  int(w),
            "x":         int(x_left + x),
            "y":         int(y0 + y),
            "area":      int(area),
            "solidity":  float(solidity),
        })

    if not candidates:
        return None
    candidates.sort(key=lambda c: -c["height_px"])
    return candidates[0]


def detect_calibration_scale(gray, h_bounds, x_left=0, x_right=None,
                              black_thresh=DEFAULT_BLACK_THRESHOLD):
    """
    Detecta el pulso en cada fila del ECG y calcula la escala fisica usando
    la mediana (robusto a outliers).
    Devuelve dict con la escala o None si no se detecto ningun pulso.
    """
    pulses = []
    for i in range(len(h_bounds) - 1):
        y0, y1 = h_bounds[i], h_bounds[i + 1]
        p = detect_calibration_pulse_in_row(
            gray, y0, y1, x_left, x_right, black_thresh
        )
        if p is not None:
            pulses.append(p)

    if not pulses:
        return None

    heights = [p["height_px"] for p in pulses]
    widths  = [p["width_px"]  for p in pulses]
    h_med = float(np.median(heights))
    w_med = float(np.median(widths))

    px_per_mm_y = h_med / PULSE_HEIGHT_MM
    px_per_mm_x = w_med / PULSE_WIDTH_MM
    if px_per_mm_y <= 0 or px_per_mm_x <= 0:
        return None

    sec_per_px = (1.0 / px_per_mm_x) / PAPER_SPEED_MM_PER_SEC
    mv_per_px  = (1.0 / px_per_mm_y) / VOLTAGE_SCALE_MM_PER_MV

    return {
        "pulse_height_px": h_med,
        "pulse_width_px":  w_med,
        "px_per_mm_y":     px_per_mm_y,
        "px_per_mm_x":     px_per_mm_x,
        "sec_per_px":      sec_per_px,
        "mv_per_px":       mv_per_px,
        "n_pulses":        len(pulses),
        "pulses_detail":   pulses,
        "fallback":        False,
    }


def fallback_scale_from_grid(grid_box, h_bounds):
    """Estimacion de escala cuando NO se detecta el pulso."""
    grid_w = grid_box[2] - grid_box[0]
    n_rows = max(1, len(h_bounds) - 1)
    avg_row_h = (h_bounds[-1] - h_bounds[0]) / n_rows if n_rows > 0 else 200
    px_per_mm_x = grid_w / 250.0
    px_per_mm_y = avg_row_h / 32.0
    if px_per_mm_x <= 0 or px_per_mm_y <= 0:
        px_per_mm_x = px_per_mm_y = 8.0
    return {
        "pulse_height_px": None,
        "pulse_width_px":  None,
        "px_per_mm_y":     px_per_mm_y,
        "px_per_mm_x":     px_per_mm_x,
        "sec_per_px":      (1.0 / px_per_mm_x) / PAPER_SPEED_MM_PER_SEC,
        "mv_per_px":       (1.0 / px_per_mm_y) / VOLTAGE_SCALE_MM_PER_MV,
        "n_pulses":        0,
        "pulses_detail":   [],
        "fallback":        True,
    }


def _interp_nans(arr):
    arr = np.array(arr, dtype=np.float64)
    nan_mask = np.isnan(arr)
    if nan_mask.all():
        return np.zeros_like(arr)
    if nan_mask.any():
        idx = np.arange(len(arr))
        arr[nan_mask] = np.interp(idx[nan_mask], idx[~nan_mask], arr[~nan_mask])
    return arr


def extract_signal_physical(gray, cell_box, scale,
                             black_thresh=DEFAULT_BLACK_THRESHOLD,
                             n_samples=None):
    """
    Extrae la senal y(x) del trazo dentro de una celda y la convierte a
    coordenadas fisicas (segundos, milivoltios).
    Devuelve list[dict] con sample_idx, t_seg, voltage_mV, x_px, y_px.
    """
    x0, y0, x1, y1 = cell_box
    cell_w = max(0, x1 - x0)
    cell_h = max(0, y1 - y0)
    if cell_w < 2 or cell_h < 2:
        return []

    cell = gray[y0:y1, x0:x1]
    dark = cell < black_thresh

    ys = np.full(cell_w, np.nan, dtype=np.float32)
    for lx in range(cell_w):
        col = np.where(dark[:, lx])[0]
        if col.size > 0:
            ys[lx] = float(np.mean(col))

    ys = _interp_nans(ys)
    baseline = float(np.median(ys))

    sec_per_px = scale["sec_per_px"]
    mv_per_px  = scale["mv_per_px"]

    rows = []
    for lx in range(cell_w):
        t_seg = lx * sec_per_px
        voltage_mV = (baseline - ys[lx]) * mv_per_px
        rows.append({
            "sample_idx": lx,
            "t_seg":      float(t_seg),
            "voltage_mV": float(voltage_mV),
            "x_px":       int(x0 + lx),
            "y_px":       int(y0 + ys[lx]),
        })

    if n_samples is not None and n_samples != len(rows):
        ot = np.array([r["t_seg"] for r in rows])
        ov = np.array([r["voltage_mV"] for r in rows])
        ox = np.array([r["x_px"] for r in rows])
        oy = np.array([r["y_px"] for r in rows])
        nt = np.linspace(ot[0], ot[-1], n_samples)
        nv = np.interp(nt, ot, ov)
        nx = np.interp(nt, ot, ox)
        ny = np.interp(nt, ot, oy)
        rows = [{
            "sample_idx": i,
            "t_seg":      float(nt[i]),
            "voltage_mV": float(nv[i]),
            "x_px":       int(round(nx[i])),
            "y_px":       int(round(ny[i])),
        } for i in range(n_samples)]

    return rows
