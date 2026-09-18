"""
ECG Layered Analyzer
====================
Pipeline por capas para analisis de electrocardiogramas (12 derivaciones + extra).

Capas implementadas:
  Capa 1: Carga de la imagen del ECG.
  Capa 2: Deteccion del cuadriculado (bounding box).
  Capa 3: Deteccion de las lineas horizontales (baselines).
  Capa 4: Calculo de los divisores de fila (midpoints).
  Capa 5: Bordes verticales de las 4 filas.
  Capa 6: 12 derivaciones estandar (3x4) + fila Extra.
  Capa 7: Divisores verticales (columnas).
  Capa 8: Identificacion automatica de la derivacion de la fila Extra.
  Capa 9: Extraccion de pixeles de senal y guardado a CSV.

Uso:
  # Una sola imagen (label = prefijo de filename, viz ON por defecto)
  python ecg_layered_analyzer.py --image "Normal(1).jpg"

  # Carpeta completa (viz ON por defecto)
  python ecg_layered_analyzer.py --folder normal_ecg_images

  # Dataset completo con multiples subcarpetas (viz OFF por defecto)
  python ecg_layered_analyzer.py --dataset "ecg data new version"

  # Forzar visualizaciones / desactivarlas:
  ... --save-viz     (forzar ON)
  ... --no-viz       (forzar OFF)

Requisitos: numpy, opencv-python, Pillow
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# =============================================================================
# CONFIGURACION
# =============================================================================

BLACK_THRESHOLD = 80
SUPPORTED_EXTS  = (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff")

LEAD_LAYOUT = [
    ("I",   0, 0), ("aVR", 0, 1), ("V1", 0, 2), ("V4", 0, 3),
    ("II",  1, 0), ("aVL", 1, 1), ("V2", 1, 2), ("V5", 1, 3),
    ("III", 2, 0), ("aVF", 2, 1), ("V3", 2, 2), ("V6", 2, 3),
]
EXTRA_DEFAULT_LEAD = "II"


def make_extra_label(lead: str) -> str:
    return f"Extra({lead})"


ALL_LEADS_BASE = [n for n, *_ in LEAD_LAYOUT]

SECTION_COLORS = [
    (220,  50,  50), ( 30, 144, 255), ( 50, 205,  50), (255, 165,   0),
    (148,   0, 211), (  0, 206, 209), (255,  20, 147), (  0, 180,   0),
    (220, 180,   0), ( 70, 130, 180), (255, 100,  50), (  0, 210, 130),
    (199,  21, 133),
]

# =============================================================================
# UTILIDADES
# =============================================================================

def _collapse_runs(positions, gap=12):
    if not positions:
        return []
    merged, group = [], [positions[0]]
    for p in positions[1:]:
        if p - group[-1] <= gap:
            group.append(p)
        else:
            merged.append(int(np.mean(group)))
            group = [p]
    merged.append(int(np.mean(group)))
    return merged


def _ensure_dir(p: Path) -> None:
    p.mkdir(parents=True, exist_ok=True)


def label_from_filename(path) -> str:
    """
    Extrae el prefijo del nombre del archivo:
        Normal(1).jpg -> "Normal"
        MI(45).jpg    -> "MI"
        HB(10).jpg    -> "HB"
        PMI(15).jpg   -> "PMI"
    """
    stem = Path(path).stem
    for sep in ("(", " ", "_", "-"):
        if sep in stem:
            stem = stem.split(sep)[0]
            break
    return stem.strip() or "unknown"


@dataclass
class LayerResult:
    image_size: tuple
    grid_box: tuple
    baselines: list
    row_dividers: list
    h_bounds: list
    v_bounds: list


# =============================================================================
# CAPA 1: CARGA
# =============================================================================

def cap1_load_image(image_path):
    bgr = cv2.imread(str(image_path))
    if bgr is None:
        raise FileNotFoundError(f"No se pudo leer la imagen: {image_path}")
    rgb  = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    return rgb, gray


# =============================================================================
# CAPA 2: BBOX DEL CUADRICULADO
# =============================================================================

def cap2_detect_grid_box(rgb, gray, black_thresh=BLACK_THRESHOLD):
    H, W = gray.shape

    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    pinkish = (
        (R > 180) &
        (R.astype(int) - G.astype(int) > 20) &
        (R.astype(int) - B.astype(int) > 20) &
        (G < 220) & (B < 220)
    )
    rows_pink = pinkish.sum(axis=1)
    cols_pink = pinkish.sum(axis=0)

    row_thresh = max(50, int(0.30 * W))
    col_thresh = max(50, int(0.30 * H))

    pink_row_idx = np.where(rows_pink > row_thresh)[0]
    pink_col_idx = np.where(cols_pink > col_thresh)[0]

    if pink_row_idx.size > 5 and pink_col_idx.size > 5:
        y0, y1 = int(pink_row_idx[0]), int(pink_row_idx[-1])
        x0, x1 = int(pink_col_idx[0]), int(pink_col_idx[-1])
        if (y1 - y0) > H * 0.4 and (x1 - x0) > W * 0.4:
            return x0, y0, x1, y1

    dark = (gray < black_thresh)
    row_density = dark.mean(axis=1)
    col_density = dark.mean(axis=0)

    active_rows = np.where(row_density > 0.03)[0]
    active_cols = np.where(col_density > 0.03)[0]

    if active_rows.size and active_cols.size:
        y0, y1 = int(active_rows[0]), int(active_rows[-1])
        x0, x1 = int(active_cols[0]), int(active_cols[-1])
    else:
        y0, y1 = int(H * 0.10), int(H * 0.95)
        x0, x1 = int(W * 0.02), int(W * 0.98)

    return x0, y0, x1, y1


# =============================================================================
# CAPA 3: BASELINES HORIZONTALES
# =============================================================================

def cap3_detect_baselines(gray, grid_box, black_thresh=BLACK_THRESHOLD, expected=4):
    x0, y0, x1, y1 = grid_box
    roi = gray[y0:y1, x0:x1]
    h, w = roi.shape
    dark = (roi < black_thresh)

    row_frac = dark.mean(axis=1)
    kernel = np.ones(5) / 5
    smoothed = np.convolve(row_frac, kernel, mode="same")

    margin = max(15, h // 30)
    candidates = [y for y in range(margin, h - margin) if smoothed[y] > 0.20]
    groups = _collapse_runs(candidates, gap=15)

    if len(groups) >= expected:
        groups_sorted_y = sorted(groups)
        band_size = h / expected
        selected = []
        for b in range(expected):
            band_lo = int(b * band_size)
            band_hi = int((b + 1) * band_size)
            band_cands = [y for y in groups_sorted_y if band_lo <= y < band_hi]
            if band_cands:
                best = max(band_cands, key=lambda y: smoothed[y])
                selected.append(best)
            else:
                selected.append(int((band_lo + band_hi) / 2))
        baselines_local = sorted(selected)
    elif len(groups) > 0:
        baselines_local = sorted(groups)
        while len(baselines_local) < expected:
            extended = [0] + baselines_local + [h]
            gaps = [(extended[i+1] - extended[i], i) for i in range(len(extended) - 1)]
            biggest_gap, idx = max(gaps)
            new_y = (extended[idx] + extended[idx+1]) // 2
            baselines_local.append(new_y)
            baselines_local.sort()
        baselines_local = baselines_local[:expected]
    else:
        baselines_local = [int(h * (i + 0.5) / expected) for i in range(expected)]

    return [int(y) + y0 for y in baselines_local]


# =============================================================================
# CAPA 4: ROW DIVIDERS = MIDPOINTS
# =============================================================================

def cap4_compute_row_dividers(baselines, grid_box):
    if len(baselines) < 2:
        return []
    return [(baselines[i] + baselines[i+1]) // 2 for i in range(len(baselines) - 1)]


# =============================================================================
# CAPA 5: BORDES DE FILA
# =============================================================================

def cap5_compute_row_bounds(grid_box, row_dividers):
    _, y0, _, y1 = grid_box
    return [y0] + sorted(row_dividers) + [y1]


# =============================================================================
# CAPA 3b: FILAS DE TRAZO (independiente del color de la cuadricula)
# =============================================================================
#
# cap2/cap3 localizan la cuadricula por su color rosa y, si no lo encuentran, por
# densidad de tinta. En una foto de pantalla o una impresion en gris el rosa no
# existe, el encabezado del reporte entra en el recuadro y su doble linea cuenta
# como la primera "linea base": todas las derivaciones quedan desplazadas una fila
# (I se lee como II, aVR como aVL...). Esta capa busca las filas por los TRAZOS:
# curvas largas que cruzan casi todo el ancho. Las letras y los puntos de la
# rejilla son componentes pequenos, y las reglas horizontales se quitan antes.

def _trace_component_mask(gray, adaptive=False, black_thresh=BLACK_THRESHOLD):
    H, W = gray.shape
    if adaptive:
        dark = (cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                      cv2.THRESH_BINARY_INV, 31, 15) > 0).astype(np.uint8)
    else:
        dark = (gray < black_thresh).astype(np.uint8)
    rule_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (max(40, W // 6), 1))
    rules = cv2.morphologyEx(dark, cv2.MORPH_OPEN, rule_kernel)
    dark = dark & (1 - rules)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(dark, connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = stats[1:, cv2.CC_STAT_WIDTH] >= max(25, W // 40)
    return keep[labels].astype(np.uint8)


def _longest_run(flags):
    best, start, best_span = 0, None, (0, len(flags))
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            if i - start > best:
                best, best_span = i - start, (start, i)
            start = None
    return best_span


def cap3b_detect_trace_rows(gray, expected=4, black_thresh=BLACK_THRESHOLD, nbins=64):
    """
    Devuelve {"baselines", "spacing", "x0", "x1", "adaptive"} con las `expected`
    primeras filas de trazo, o None si no hay filas regulares claras. Prueba primero
    con el umbral fijo (imagenes limpias) y despues con umbral adaptativo (fotos).
    """
    from scipy.signal import find_peaks

    H, W = gray.shape
    for adaptive in (False, True):
        mask = _trace_component_mask(gray, adaptive, black_thresh)
        edges = np.linspace(0, W, nbins + 1).astype(int)
        colbins = np.stack([mask[:, edges[i]:edges[i + 1]].max(axis=1)
                            for i in range(nbins)], axis=1)
        band = max(2, H // 300)
        cover = cv2.dilate(colbins, np.ones((2 * band + 1, 1), np.uint8)).mean(axis=1)
        win = max(3, H // 100)
        cover = np.convolve(cover, np.ones(win) / win, mode="same")

        peaks, props = find_peaks(cover, distance=max(10, H // 14), prominence=0.08, height=0.3)
        if peaks.size < expected:
            continue
        heights = props["peak_heights"]
        strong = peaks[heights >= 0.6 * heights.max()]
        if strong.size < expected:
            continue
        rows = [int(y) for y in strong[:expected]]
        gaps = np.diff(rows)
        if gaps.min() <= 0 or gaps.max() / gaps.min() > 1.6:
            continue
        spacing = float(np.median(gaps))

        # Extension horizontal: columnas con trazo en al menos la mitad de las filas.
        half = int(spacing * 0.4)
        present = np.stack([mask[max(0, y - half):y + half].max(axis=0) for y in rows])
        frac = present.mean(axis=0)
        smooth = max(3, W // 50)
        frac = np.convolve(frac, np.ones(smooth) / smooth, mode="same")
        x0, x1 = _longest_run(frac >= 0.5)
        if x1 - x0 < W * 0.3:
            continue
        # El pulso de calibracion queda a la izquierda del primer trazo.
        x0 = max(0, int(x0 - 0.05 * (x1 - x0)))
        return {"baselines": rows, "spacing": spacing, "x0": int(x0), "x1": int(min(W - 1, x1)),
                "adaptive": adaptive}
    return None


def refine_rows_with_traces(gray, grid_box, baselines, expected=4, black_thresh=BLACK_THRESHOLD):
    """
    Si las lineas base de cap3 no coinciden con las filas de trazo, devuelve un
    recuadro y unas lineas base corregidos. Si coinciden (imagenes del dataset),
    los deja igual para no alterar las caracteristicas con que se entreno el modelo.
    Devuelve (grid_box, baselines, corregido: bool).
    """
    # ECG_ROWS_LEGACY=1 desactiva la correccion (comparar contra el pipeline anterior).
    if os.environ.get("ECG_ROWS_LEGACY") == "1":
        return grid_box, baselines, False
    rows = cap3b_detect_trace_rows(gray, expected, black_thresh)
    if rows is None or len(baselines) != expected:
        return grid_box, baselines, False
    sp = rows["spacing"]
    desvio = max(abs(a - b) for a, b in zip(sorted(baselines), rows["baselines"]))
    if desvio <= sp * 0.25:
        return grid_box, baselines, False
    H = gray.shape[0]
    b = rows["baselines"]
    new_box = (rows["x0"], max(0, int(b[0] - sp / 2)), rows["x1"], min(H - 1, int(b[-1] + sp / 2)))
    return new_box, b, True


# =============================================================================
# CAPA 6: 12 DERIVACIONES (layout fijo)
# =============================================================================

def cap6_identify_leads():
    return list(LEAD_LAYOUT)


# =============================================================================
# CAPA 7: DIVISORES VERTICALES
# =============================================================================

def cap7_detect_column_dividers(gray, grid_box, h_bounds, black_thresh=BLACK_THRESHOLD):
    """
    Detecta los 3 divisores verticales que separan las 4 columnas en las
    filas estandar (rows 0-2).

    Estrategia (en cascada):
      1) Buscar columnas con DENSIDAD ALTA (>=0.60) -> lineas verticales reales.
      2) Si hay >3, quedarse con las 3 de MAYOR densidad (NO por distribucion
         espacial). Esto evita que falsos positivos de etiquetas (densidad
         ~0.40) desplacen a las lineas reales (densidad ~0.74).
      3) Si hay <3, ampliar busqueda a umbral 0.40 y elegir top 3 por densidad.
      4) Sin candidatos: division uniforme (4 cuartos).
    """
    x0, y0, x1, y1 = grid_box
    search_y0 = h_bounds[0]
    search_y1 = h_bounds[3] if len(h_bounds) >= 4 else y1

    roi = gray[search_y0:search_y1, x0:x1]
    dark = (roi < black_thresh)
    h_roi, w_roi = roi.shape

    col_frac = dark.mean(axis=0)
    margin = max(20, w_roi // 20)

    def _candidates(thresh):
        cands = [x for x in range(w_roi) if col_frac[x] > thresh]
        groups = _collapse_runs(cands, gap=12)
        return [g for g in groups if margin < g < (w_roi - margin)]

    HIGH_THRESH = 0.60   # umbral de "linea vertical real"
    LOW_THRESH  = 0.40   # umbral de "candidato debil"
    target = 3

    # Candidatos por densidad (lineas verticales reales y, a veces, etiquetas).
    cands = sorted(set(_candidates(HIGH_THRESH)) | set(_candidates(LOW_THRESH)))

    # PRIOR GEOMETRICO: el layout estandar 3x4 tiene 4 columnas de ancho ~IGUAL,
    # asi que los 3 divisores caen cerca de 1/4, 2/4 y 3/4 del ancho. Anclamos la
    # busqueda a esas posiciones para que etiquetas/ruido (alta densidad pero mal
    # ubicados) no desplacen los divisores y colapsen columnas (bug observado en
    # fotos reales: dos columnas de 7-88 px y dos de 752 px).
    expected = [w_roi * (i + 1) / 4.0 for i in range(target)]
    tol = w_roi * 0.12   # ventana de busqueda alrededor de cada posicion teorica

    dividers_local = []
    for ex in expected:
        near = [c for c in cands if abs(c - ex) <= tol]
        if near:
            # el candidato de MAYOR densidad dentro de la ventana esperada
            dividers_local.append(max(near, key=lambda c: col_frac[c]))
        else:
            # sin linea visible cerca -> usar la posicion teorica (cuarto)
            dividers_local.append(int(round(ex)))
    dividers_local = sorted(dividers_local)

    # GUARDA DE DEGENERACION: ninguna columna debe quedar < 15% del ancho total.
    # Si la deteccion produce una columna aplastada, volver a cuartos uniformes.
    bounds = [0] + dividers_local + [w_roi]
    min_col_w = w_roi * 0.15
    if any(bounds[i + 1] - bounds[i] < min_col_w for i in range(target + 1)):
        dividers_local = [int(round(e)) for e in expected]

    dividers_global = [x0 + d for d in dividers_local]
    return [x0] + dividers_global + [x1]


# =============================================================================
# CAPA 8: IDENTIFICAR DERIVACION DE LA FILA EXTRA
# =============================================================================

def cap8_detect_extra_lead(gray, h_bounds, v_bounds, black_thresh=BLACK_THRESHOLD):
    if len(h_bounds) < 5 or len(v_bounds) < 2:
        return EXTRA_DEFAULT_LEAD

    extra_y0, extra_y1 = h_bounds[3], h_bounds[4]
    grid_x0 = v_bounds[0]
    label_x0 = grid_x0 + 100
    label_x1 = grid_x0 + 260

    H, W = gray.shape
    label_x0 = max(0, min(W - 1, label_x0))
    label_x1 = max(0, min(W,     label_x1))
    if label_x1 - label_x0 < 30:
        return EXTRA_DEFAULT_LEAD

    extra_label = gray[extra_y0:extra_y1, label_x0:label_x1]
    if extra_label.size == 0:
        return EXTRA_DEFAULT_LEAD

    candidates = [("I", 0), ("II", 1), ("III", 2)]
    best_lead, best_score = EXTRA_DEFAULT_LEAD, -1.0

    for lead_name, row_idx in candidates:
        y0, y1 = h_bounds[row_idx], h_bounds[row_idx + 1]
        ref = gray[y0:y1, label_x0:label_x1]
        if ref.size == 0:
            continue
        h_min = min(ref.shape[0], extra_label.shape[0])
        w_min = min(ref.shape[1], extra_label.shape[1])
        if h_min < 8 or w_min < 8:
            continue
        ref_resized    = cv2.resize(ref,         (w_min, h_min))
        target_resized = cv2.resize(extra_label, (w_min, h_min))

        ref_dark    = (ref_resized    < black_thresh).astype(np.float32)
        target_dark = (target_resized < black_thresh).astype(np.float32)

        intersection = float(np.logical_and(ref_dark, target_dark).sum())
        union        = float(np.logical_or (ref_dark, target_dark).sum())
        score = intersection / union if union > 0 else 0.0

        if score > best_score:
            best_score = score
            best_lead  = lead_name

    if best_score < 0.10:
        return EXTRA_DEFAULT_LEAD
    return best_lead


# =============================================================================
# CAPAS 8 + 9: EXTRACCION DE PIXELES
# =============================================================================

def extract_dark_pixels(gray, y0, y1, x0, x1, black_thresh=BLACK_THRESHOLD):
    if y0 >= y1 or x0 >= x1:
        return []
    roi = gray[y0:y1, x0:x1]
    ys, xs = np.where(roi < black_thresh)
    return [(int(x0 + lx), int(y0 + ly)) for lx, ly in zip(xs.tolist(), ys.tolist())]


def cap89_extract_signals(gray, layers, extra_lead=EXTRA_DEFAULT_LEAD,
                          black_thresh=BLACK_THRESHOLD):
    h_bounds = layers.h_bounds
    v_bounds = layers.v_bounds
    section_pixels = {}

    for lead_name, row_idx, col_idx in LEAD_LAYOUT:
        y_a, y_b = h_bounds[row_idx], h_bounds[row_idx + 1]
        x_a, x_b = v_bounds[col_idx], v_bounds[col_idx + 1]
        section_pixels[lead_name] = extract_dark_pixels(
            gray, y_a, y_b, x_a, x_b, black_thresh
        )

    extra_label = make_extra_label(extra_lead)
    if len(h_bounds) >= 5:
        y_a, y_b = h_bounds[3], h_bounds[4]
        x_a, x_b = layers.grid_box[0], layers.grid_box[2]
        section_pixels[extra_label] = extract_dark_pixels(
            gray, y_a, y_b, x_a, x_b, black_thresh
        )
    else:
        section_pixels[extra_label] = []

    return section_pixels, extra_label


# =============================================================================
# CSV
# =============================================================================

def save_signal_csv(section_pixels, output_path, label=None, append=False):
    output_path = Path(output_path)
    fieldnames = ["derivacion", "x", "y"]
    if label is not None:
        fieldnames.append("label")

    write_header = not (append and output_path.exists())
    mode = "a" if append and output_path.exists() else "w"

    rows_written = 0
    ordered_leads = ALL_LEADS_BASE[:] + [
        k for k in section_pixels.keys() if k.startswith("Extra(")
    ]
    with open(output_path, mode, newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(fieldnames)
        for lead in ordered_leads:
            for x, y in section_pixels.get(lead, []):
                row = [lead, x, y]
                if label is not None:
                    row.append(label)
                writer.writerow(row)
                rows_written += 1
    return rows_written


# =============================================================================
# VISUALIZACIONES
# =============================================================================

def _get_font(size):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_layered_visualization(rgb, layers, section_pixels, output_path,
                                  extra_label="Extra"):
    img = Image.fromarray(rgb.copy())
    draw = ImageDraw.Draw(img, "RGBA")
    font_label = _get_font(28)
    font_layer = _get_font(20)

    x0, y0, x1, y1 = layers.grid_box
    draw.rectangle([x0, y0, x1, y1], outline=(220, 30, 30, 255), width=4)

    for by in layers.baselines:
        draw.line([(x0, by), (x1, by)], fill=(220, 30, 30, 200), width=3)

    for dy in layers.row_dividers:
        draw.line([(x0, dy), (x1, dy)], fill=(30, 180, 30, 220), width=3)

    h_bounds = layers.h_bounds
    for i in range(len(h_bounds) - 1):
        ya, yb = h_bounds[i], h_bounds[i + 1]
        draw.rectangle([x0, ya, x1, yb], outline=(30, 180, 30, 255), width=2)

    v_bounds = layers.v_bounds
    if len(v_bounds) >= 2:
        for vx in v_bounds[1:-1]:
            top_y = h_bounds[0]
            bot_y = h_bounds[3] if len(h_bounds) >= 4 else h_bounds[-1]
            draw.line([(vx, top_y), (vx, bot_y)], fill=(220, 30, 30, 220), width=4)

    for (lead_name, row_idx, col_idx), color in zip(LEAD_LAYOUT, SECTION_COLORS):
        ya = h_bounds[row_idx]
        xa = v_bounds[col_idx]
        draw.text((xa + 12, ya + 12), lead_name, fill=(0, 0, 0, 255), font=font_label)
        draw.text((xa + 10, ya + 10), lead_name, fill=color + (255,), font=font_label)

    if len(h_bounds) >= 5:
        ya = h_bounds[3]
        draw.text((x0 + 12, ya + 12), extra_label, fill=(0, 0, 0, 255), font=font_label)
        draw.text((x0 + 10, ya + 10), extra_label,
                   fill=SECTION_COLORS[-1] + (255,), font=font_label)

    legend = [
        ("Capa 2: Cuadriculado (rojo)", (220, 30, 30)),
        ("Capa 3: Baselines (rojo)", (220, 30, 30)),
        ("Capa 4: Row dividers (verde)", (30, 180, 30)),
        ("Capa 5: Filas (verde)", (30, 180, 30)),
        ("Capa 7: Col dividers (rojo)", (220, 30, 30)),
        ("Capa 6+8: Derivaciones", (0, 0, 200)),
    ]
    pad = 8
    box_w = 380
    box_h = pad * 2 + len(legend) * 26
    lx = img.width - box_w - 10
    ly = 10
    draw.rectangle([lx, ly, lx + box_w, ly + box_h],
                   fill=(255, 255, 255, 220), outline=(60, 60, 60, 255), width=1)
    for i, (text, color) in enumerate(legend):
        cy = ly + pad + i * 26
        draw.rectangle([lx + 8, cy + 4, lx + 26, cy + 22], fill=color + (255,))
        draw.text((lx + 32, cy + 2), text, fill=(0, 0, 0, 255), font=font_layer)

    img.save(str(output_path), quality=92)


def render_signal_visualization(rgb, layers, section_pixels, output_path,
                                 extra_label="Extra"):
    overlay = rgb.copy()
    H, W = overlay.shape[:2]
    leads_to_color = ALL_LEADS_BASE[:] + [extra_label]
    for lead_name, color in zip(leads_to_color, SECTION_COLORS):
        for x, y in section_pixels.get(lead_name, []):
            if 0 <= x < W and 0 <= y < H:
                overlay[y, x] = color

    img = Image.fromarray(overlay)
    draw = ImageDraw.Draw(img, "RGBA")
    font = _get_font(28)

    h_bounds = layers.h_bounds
    v_bounds = layers.v_bounds

    for (lead_name, row_idx, col_idx), color in zip(LEAD_LAYOUT, SECTION_COLORS):
        ya, yb = h_bounds[row_idx], h_bounds[row_idx + 1]
        xa, xb = v_bounds[col_idx], v_bounds[col_idx + 1]
        draw.rectangle([xa, ya, xb - 1, yb - 1], outline=color + (255,), width=4)
        draw.text((xa + 12, ya + 12), lead_name, fill=(0, 0, 0, 255), font=font)
        draw.text((xa + 10, ya + 10), lead_name, fill=color + (255,), font=font)

    if len(h_bounds) >= 5:
        ya, yb = h_bounds[3], h_bounds[4]
        x0 = layers.grid_box[0]
        x1 = layers.grid_box[2]
        color = SECTION_COLORS[-1]
        draw.rectangle([x0, ya, x1 - 1, yb - 1], outline=color + (255,), width=4)
        draw.text((x0 + 12, ya + 12), extra_label, fill=(0, 0, 0, 255), font=font)
        draw.text((x0 + 10, ya + 10), extra_label, fill=color + (255,), font=font)

    img.save(str(output_path), quality=92)


# =============================================================================
# PIPELINE
# =============================================================================

def process_image(image_path, label=None, csv_output=None,
                  layered_viz_output=None, signal_viz_output=None,
                  black_thresh=BLACK_THRESHOLD, csv_append=False,
                  verbose=True, extra_lead=None):
    image_path = Path(image_path)
    if verbose:
        print(f"\n{'='*70}\nProcesando: {image_path.name}\n{'='*70}")

    rgb, gray = cap1_load_image(image_path)
    H, W = gray.shape
    if verbose:
        print(f"[Capa 1] Imagen cargada: {W} x {H} px")

    grid_box = cap2_detect_grid_box(rgb, gray, black_thresh)
    if verbose:
        print(f"[Capa 2] Cuadriculado: x=[{grid_box[0]}, {grid_box[2]}], "
              f"y=[{grid_box[1]}, {grid_box[3]}]")

    baselines = cap3_detect_baselines(gray, grid_box, black_thresh, expected=4)
    if verbose:
        print(f"[Capa 3] Baselines: {baselines}")

    row_dividers = cap4_compute_row_dividers(baselines, grid_box)
    if verbose:
        print(f"[Capa 4] Row dividers: {row_dividers}")

    h_bounds = cap5_compute_row_bounds(grid_box, row_dividers)
    if verbose:
        print(f"[Capa 5] H-bounds: {h_bounds}")
        print(f"[Capa 6] 12 derivaciones (3x4) + 1 Extra")

    v_bounds = cap7_detect_column_dividers(gray, grid_box, h_bounds, black_thresh)
    if verbose:
        print(f"[Capa 7] V-bounds: {v_bounds}")

    layers = LayerResult(
        image_size=(W, H),
        grid_box=grid_box,
        baselines=baselines,
        row_dividers=row_dividers,
        h_bounds=h_bounds,
        v_bounds=v_bounds,
    )

    if extra_lead is None:
        extra_lead_use = cap8_detect_extra_lead(gray, h_bounds, v_bounds, black_thresh)
        if verbose:
            print(f"[Capa 8] Derivacion Extra detectada: '{extra_lead_use}'")
    else:
        extra_lead_use = extra_lead
        if verbose:
            print(f"[Capa 8] Derivacion Extra (forzada): '{extra_lead_use}'")

    section_pixels, extra_label = cap89_extract_signals(
        gray, layers, extra_lead=extra_lead_use, black_thresh=black_thresh
    )
    if verbose:
        for lead in ALL_LEADS_BASE:
            print(f"  {lead:9s}: {len(section_pixels.get(lead, [])):>7,} px")
        print(f"  {extra_label:11s}: {len(section_pixels.get(extra_label, [])):>7,} px")

    if csv_output is not None:
        n = save_signal_csv(section_pixels, csv_output, label=label, append=csv_append)
        if verbose:
            print(f"[Capa 9] CSV: {n:,} filas -> {csv_output}")

    if layered_viz_output is not None:
        Path(layered_viz_output).parent.mkdir(parents=True, exist_ok=True)
        render_layered_visualization(
            rgb, layers, section_pixels, layered_viz_output, extra_label=extra_label
        )
        if verbose:
            print(f"[Viz capas]    -> {layered_viz_output}")

    if signal_viz_output is not None:
        Path(signal_viz_output).parent.mkdir(parents=True, exist_ok=True)
        render_signal_visualization(
            rgb, layers, section_pixels, signal_viz_output, extra_label=extra_label
        )
        if verbose:
            print(f"[Viz senales]  -> {signal_viz_output}")

    return layers, section_pixels, extra_label


# =============================================================================
# MODO LOTE
# =============================================================================

def iter_images(folder):
    for ext in SUPPORTED_EXTS:
        yield from folder.rglob(f"*{ext}")


def process_folder(folder, label, output_dir, csv_name="ecg_dataset.csv",
                   save_visualizations=False, black_thresh=BLACK_THRESHOLD,
                   limit=None, extra_lead=None, overwrite_csv=True):
    """
    Si label es None, se extrae el prefijo del filename de cada imagen.
    Si overwrite_csv es False, hace append (util desde process_dataset).
    """
    folder = Path(folder)
    output_dir = Path(output_dir)
    _ensure_dir(output_dir)
    csv_path = output_dir / csv_name

    if overwrite_csv and csv_path.exists():
        try:
            csv_path.unlink()
        except (PermissionError, OSError):
            with open(csv_path, "w") as _f:
                pass

    images = sorted([p for p in iter_images(folder) if not p.name.startswith(".")])
    if limit:
        images = images[:limit]

    if not images:
        print(f"[!] No se encontraron imagenes en: {folder}")
        return 0

    print(f"\nProcesando {len(images)} imagenes de {folder}")
    print(f"Etiqueta: {label if label else '(prefijo de filename)'}")
    print(f"CSV salida: {csv_path}\n")

    viz_dir = None
    if save_visualizations:
        viz_dir = output_dir / "visualizations"
        _ensure_dir(viz_dir)
        print(f"Visualizaciones: {viz_dir}\n")

    total = 0
    failed = 0
    for i, img_path in enumerate(images, 1):
        try:
            viz1 = viz2 = None
            if save_visualizations:
                viz1 = viz_dir / f"{img_path.stem}_layers.jpg"
                viz2 = viz_dir / f"{img_path.stem}_signals.jpg"

            img_label = label if label is not None else label_from_filename(img_path)
            _, sp, ex_lbl = process_image(
                img_path, label=img_label,
                csv_output=csv_path,
                layered_viz_output=viz1,
                signal_viz_output=viz2,
                black_thresh=black_thresh,
                csv_append=True, verbose=False,
                extra_lead=extra_lead,
            )
            n = sum(len(v) for v in sp.values())
            total += n
            print(f"  [{i:>4}/{len(images)}] {img_path.name:35s} -> "
                  f"{n:>7,} px ({ex_lbl})")
        except Exception as e:
            failed += 1
            print(f"  [{i:>4}/{len(images)}] {img_path.name:35s} -> ERROR: {e}")

    print(f"\nTotal pixeles: {total:,}")
    print(f"Procesadas: {len(images) - failed}, con error: {failed}")
    return total


def process_dataset(dataset_dir, output_dir, save_visualizations=False,
                    limit_per_class=None, extra_lead=None,
                    csv_name="ecg_consolidated.csv"):
    """
    Procesa un dataset con varias subcarpetas. El label se extrae del PREFIJO
    de cada filename (Normal, MI, HB, PMI...).
    """
    dataset_dir = Path(dataset_dir)
    output_dir = Path(output_dir)
    _ensure_dir(output_dir)

    subfolders = [p for p in dataset_dir.iterdir() if p.is_dir()]
    if not subfolders:
        subfolders = [dataset_dir]

    consolidated_csv = output_dir / csv_name
    if consolidated_csv.exists():
        try:
            consolidated_csv.unlink()
        except (PermissionError, OSError):
            with open(consolidated_csv, "w") as _f:
                pass

    grand_total = 0
    for idx, sub in enumerate(subfolders):
        print(f"\n>>> Subcarpeta: {sub.name}  (label = prefijo de filename)")
        n = process_folder(
            sub, label=None,
            output_dir=output_dir,
            csv_name=consolidated_csv.name,
            save_visualizations=save_visualizations,
            limit=limit_per_class,
            extra_lead=extra_lead,
            overwrite_csv=(idx == 0),
        )
        grand_total += n

    print(f"\n{'='*70}\nTOTAL pixeles en dataset: {grand_total:,}")
    print(f"CSV final: {consolidated_csv}")


# =============================================================================
# CLI
# =============================================================================

def build_argparser():
    p = argparse.ArgumentParser(
        description="ECG Layered Analyzer (12 derivaciones + Extra).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--image",   type=str, help="Procesar una sola imagen.")
    p.add_argument("--folder",  type=str, help="Procesar una carpeta de imagenes.")
    p.add_argument("--dataset", type=str, help="Procesar dataset con subcarpetas.")
    p.add_argument("--label",   type=str, default="unknown",
                   help="Label manual (si se omite se usa el prefijo del filename).")
    p.add_argument("--output-dir", type=str, default="ecg_output",
                   help="Carpeta de salida (default: ecg_output).")
    p.add_argument("--csv", type=str, default="ecg_dataset.csv",
                   help="Nombre del CSV.")
    p.add_argument("--threshold", type=int, default=BLACK_THRESHOLD,
                   help=f"Umbral 0-255 (default {BLACK_THRESHOLD}).")
    # Visualizaciones: ON por defecto en --image y --folder; OFF en --dataset.
    p.add_argument("--save-viz", dest="save_viz", action="store_true",
                   default=None,
                   help="Forzar generacion de visualizaciones.")
    p.add_argument("--no-viz", dest="save_viz", action="store_false",
                   help="Desactivar visualizaciones.")
    p.add_argument("--limit", type=int, default=None,
                   help="Limitar numero de imagenes (debug).")
    p.add_argument("--extra-lead", type=str, default=None,
                   help="Forzar derivacion de la fila Extra (II, I, V1, ...).")
    return p


def main(argv=None):
    args = build_argparser().parse_args(argv)

    if not (args.image or args.folder or args.dataset):
        print("Error: especifica --image, --folder o --dataset")
        print("Ejemplos:")
        print('  python ecg_layered_analyzer.py --image "Normal(1).jpg"')
        print('  python ecg_layered_analyzer.py --folder normal_ecg_images')
        print('  python ecg_layered_analyzer.py --dataset "ecg data new version"')
        return 2

    output_dir = Path(args.output_dir).resolve()
    _ensure_dir(output_dir)
    print(f"\nCarpeta de salida: {output_dir}")

    # ---- modo --image ----
    if args.image:
        img = Path(args.image)
        if not img.exists():
            print(f"[ERROR] No existe la imagen: {img}", file=sys.stderr)
            return 1

        # Visualizaciones ON por defecto en --image
        save_viz = True if args.save_viz is None else args.save_viz
        viz1 = output_dir / f"{img.stem}_layers.jpg"  if save_viz else None
        viz2 = output_dir / f"{img.stem}_signals.jpg" if save_viz else None

        lbl = args.label if args.label != "unknown" else label_from_filename(img)

        process_image(
            img, label=lbl,
            csv_output=output_dir / args.csv,
            layered_viz_output=viz1,
            signal_viz_output=viz2,
            black_thresh=args.threshold,
            csv_append=False, verbose=True,
            extra_lead=args.extra_lead,
        )
        print(f"\n=== ARCHIVOS GENERADOS ===")
        print(f"  CSV:        {output_dir / args.csv}")
        if save_viz:
            print(f"  Capas:      {viz1}")
            print(f"  Senales:    {viz2}")
        return 0

    # ---- modo --folder ----
    if args.folder:
        folder = Path(args.folder)
        if not folder.exists():
            print(f"[ERROR] No existe la carpeta: {folder}", file=sys.stderr)
            return 1

        # Visualizaciones ON por defecto en --folder
        save_viz = True if args.save_viz is None else args.save_viz
        lbl = args.label if args.label != "unknown" else None

        process_folder(
            folder, lbl, output_dir,
            csv_name=args.csv,
            save_visualizations=save_viz,
            black_thresh=args.threshold,
            limit=args.limit,
            extra_lead=args.extra_lead,
        )
        print(f"\n=== ARCHIVOS GENERADOS ===")
        print(f"  CSV:             {output_dir / args.csv}")
        if save_viz:
            print(f"  Visualizaciones: {output_dir / 'visualizations'}")
        return 0

    # ---- modo --dataset ----
    if args.dataset:
        ds = Path(args.dataset)
        if not ds.exists():
            print(f"[ERROR] No existe el dataset: {ds}", file=sys.stderr)
            return 1

        # Visualizaciones OFF por defecto en --dataset (genera miles de imagenes)
        save_viz = False if args.save_viz is None else args.save_viz

        process_dataset(
            ds, output_dir,
            save_visualizations=save_viz,
            limit_per_class=args.limit,
            extra_lead=args.extra_lead,
        )
        print(f"\n=== ARCHIVOS GENERADOS ===")
        print(f"  CSV consolidado: {output_dir / 'ecg_consolidated.csv'}")
        if save_viz:
            print(f"  Visualizaciones: {output_dir / 'visualizations'}")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
