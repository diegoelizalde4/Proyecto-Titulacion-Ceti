"""
ECG Inference Service Module
============================

Pipeline en CAPAS para procesar UNA imagen de ECG (cualquier tamano, formato,
calidad) y devolver la senal electrica de cada derivacion como una
representacion de GRAFO normalizada e invariante al tamano de la imagen.

Arquitectura por capas:

  PRE-PROCESAMIENTO (nuevo)
    Capa N1:  Detectar el documento (papel del ECG) y recortar.
    Capa N2:  Corregir inclinacion (Hough lines + rotacion).
    Capa N3:  Limpiar la imagen (CLAHE + bilateral filter).

  ANALYZER (delegacion a ecg_layered_analyzer.py - NO se modifica)
    Capa 2:   Detectar cuadriculado.
    Capa 3-5: Detectar baselines, divisores y bordes de fila.
    Capa 6:   Identificar 12 derivaciones.
    Capa 7:   Divisores de columna.
    Capa 8:   Identificar derivacion de la fila Extra.
    Capa 9:   Extraccion de pixeles oscuros.

  TRANSFORMACION A GRAFO (nuevo)
    Capa G1:  Centroide de pixeles por columna X -> serie 1D (curva del ECG).
    Capa G2:  Centrar en baseline (mediana) e invertir Y.
    Capa G3:  Normalizar a [-1, 1] usando altura de celda.
    Capa G4:  Resamplear a N puntos fijos (default 500).
    Capa G5:  Construir grafo: nodos (lead, t, v) + aristas temporales.

USO COMO MODULO PYTHON (Azure ML, FastAPI, Flask, etc.):

    from ecg_inference import process_ecg_for_inference

    result = process_ecg_for_inference("imagen.jpg", save_viz_dir="./viz")

    # result['matrix']   -> np.ndarray (n_leads, n_samples) listo para ML
    # result['signals']  -> dict {lead: np.array(n_samples)}
    # result['graph']    -> {'nodes': [...], 'edges': [...]}
    # result['leads']    -> ['I', 'aVR', ..., 'Extra(II)']

USO COMO CLI:

    python ecg_inference.py imagen.jpg
    python ecg_inference.py imagen.jpg --output salida.csv --save-viz
    python ecg_inference.py imagen.jpg --no-preprocess  # imagenes ya limpias

DEPENDENCIAS:

    pip install numpy opencv-python Pillow
    pip install pandas matplotlib   # opcionales (CSV mas rapido + waveforms)
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Importamos el analyzer existente (NO se modifica, solo se usa)
from ecg_layered_analyzer import (
    BLACK_THRESHOLD,
    LEAD_LAYOUT,
    ALL_LEADS_BASE,
    SECTION_COLORS,
    LayerResult,
    cap2_detect_grid_box,
    cap3_detect_baselines,
    cap4_compute_row_dividers,
    cap5_compute_row_bounds,
    cap7_detect_column_dividers,
    cap8_detect_extra_lead,
    cap89_extract_signals,
)


N_SAMPLES_DEFAULT = 500


# =============================================================================
# CAPA N1: DETECCION DEL DOCUMENTO (papel del ECG)
# =============================================================================

def cap_n1_detect_document(rgb):
    """
    Detecta el papel del ECG como la region clara mas grande de la imagen.
    Si la imagen ya esta croppeada al papel (cubre >= 95% del area), no
    recorta nada.

    Devuelve: (rgb_recortado, bbox=(x0,y0,x1,y1) o None, was_cropped)
    """
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    H, W = gray.shape

    blur = cv2.GaussianBlur(gray, (9, 9), 0)
    _, mask = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Cerrar huecos pequenos
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL,
                                    cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return rgb.copy(), None, False

    largest = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(largest)

    # Si el contorno cubre casi toda la imagen, no hay borde recortable
    if area > 0.95 * H * W:
        return rgb.copy(), None, False
    if area < 0.20 * H * W:
        return rgb.copy(), None, False

    x, y, w, h = cv2.boundingRect(largest)
    margin = max(8, min(W, H) // 100)
    x0 = max(0, x - margin)
    y0 = max(0, y - margin)
    x1 = min(W, x + w + margin)
    y1 = min(H, y + h + margin)

    cropped = rgb[y0:y1, x0:x1].copy()
    return cropped, (x0, y0, x1, y1), True


# =============================================================================
# CAPA N2: CORRECCION DE INCLINACION
# =============================================================================

def cap_n2_correct_skew(rgb, max_angle_deg=15.0):
    """
    Detecta lineas dominantes con Hough y rota la imagen para que las lineas
    horizontales del grid queden verdaderamente horizontales.

    Devuelve: (rgb_corregido, angulo_aplicado_deg)
    """
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    H, W = gray.shape

    edges = cv2.Canny(gray, 50, 150, apertureSize=3)

    threshold = max(80, int(min(W, H) * 0.25))
    lines = cv2.HoughLines(edges, 1, np.pi / 180, threshold=threshold)
    if lines is None:
        return rgb.copy(), 0.0

    # Quedarse con las primeras 100 lineas mas fuertes
    horizontal_angles = []
    for line in lines[:100]:
        rho, theta = line[0]
        angle = np.degrees(theta) - 90.0   # 0 = horizontal
        if abs(angle) <= max_angle_deg:
            horizontal_angles.append(angle)

    if not horizontal_angles:
        return rgb.copy(), 0.0

    median_angle = float(np.median(horizontal_angles))
    if abs(median_angle) < 0.5:
        return rgb.copy(), median_angle

    # Rotar (background blanco para no introducir negros falsos)
    M = cv2.getRotationMatrix2D((W / 2.0, H / 2.0), -median_angle, 1.0)
    rotated = cv2.warpAffine(
        rgb, M, (W, H),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(255, 255, 255),
    )
    return rotated, median_angle


# =============================================================================
# CAPA N3: LIMPIEZA DE LA IMAGEN
# =============================================================================

def cap_n3_clean_image(rgb):
    """
    Mejora contraste (CLAHE en canal L de Lab) y reduce ruido manteniendo
    los bordes de la traza (bilateral filter).

    Devuelve: (rgb_limpio, gray_limpio)
    """
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l = clahe.apply(l)
    lab = cv2.merge([l, a, b])
    enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)

    smooth = cv2.bilateralFilter(enhanced, d=5, sigmaColor=50, sigmaSpace=50)
    gray = cv2.cvtColor(smooth, cv2.COLOR_RGB2GRAY)
    return smooth, gray


# =============================================================================
# RUNNER DEL ANALYZER (capas 1-9 del analyzer existente)
# =============================================================================

def run_analyzer_layers(rgb, gray, extra_lead_override=None,
                        black_thresh=BLACK_THRESHOLD):
    """
    Ejecuta secuencialmente las capas 2-9 del analyzer sobre arrays ya
    preparados (no requiere disco).

    Devuelve: (LayerResult, section_pixels, extra_label, lead_to_cell)
        section_pixels: {lead: [(x_global, y_global), ...]}
        lead_to_cell  : {lead: (x0, y0, x1, y1)} bbox de cada celda
    """
    grid_box = cap2_detect_grid_box(rgb, gray, black_thresh)
    baselines = cap3_detect_baselines(gray, grid_box, black_thresh, expected=4)
    row_dividers = cap4_compute_row_dividers(baselines, grid_box)
    h_bounds = cap5_compute_row_bounds(grid_box, row_dividers)
    v_bounds = cap7_detect_column_dividers(gray, grid_box, h_bounds, black_thresh)

    layers = LayerResult(
        image_size=(gray.shape[1], gray.shape[0]),
        grid_box=grid_box,
        baselines=baselines,
        row_dividers=row_dividers,
        h_bounds=h_bounds,
        v_bounds=v_bounds,
    )

    if extra_lead_override is None:
        extra_lead = cap8_detect_extra_lead(gray, h_bounds, v_bounds, black_thresh)
    else:
        extra_lead = extra_lead_override

    section_pixels, extra_label = cap89_extract_signals(
        gray, layers, extra_lead=extra_lead, black_thresh=black_thresh
    )

    # Construir lead_to_cell (necesario para la capa G1)
    lead_to_cell = {}
    for lead_name, row_idx, col_idx in LEAD_LAYOUT:
        if row_idx + 1 < len(h_bounds) and col_idx + 1 < len(v_bounds):
            lead_to_cell[lead_name] = (
                v_bounds[col_idx], h_bounds[row_idx],
                v_bounds[col_idx + 1], h_bounds[row_idx + 1],
            )
    if len(h_bounds) >= 5:
        lead_to_cell[extra_label] = (
            grid_box[0], h_bounds[3], grid_box[2], h_bounds[4]
        )

    return layers, section_pixels, extra_label, lead_to_cell


# =============================================================================
# CAPAS G1-G4: PIXEL -> SENAL 1D NORMALIZADA
# =============================================================================

def _interp_nans(arr):
    arr = np.array(arr, dtype=np.float64)
    nan_mask = np.isnan(arr)
    if nan_mask.all():
        return np.zeros_like(arr)
    if nan_mask.any():
        idx = np.arange(len(arr))
        arr[nan_mask] = np.interp(idx[nan_mask], idx[~nan_mask], arr[~nan_mask])
    return arr


def cap_g1_pixels_to_curve(pixels, cell_box):
    """
    Capa G1: por cada columna X de la celda, calcula el CENTROIDE Y de los
    pixeles oscuros. Devuelve un array de longitud (cell_w) con la curva
    del ECG en pixeles relativos a la celda.
    """
    if cell_box is None or not pixels:
        return np.array([], dtype=np.float32)
    x0, y0, x1, y1 = cell_box
    cell_w = max(0, x1 - x0)
    if cell_w < 2:
        return np.array([], dtype=np.float32)

    ys_per_x = {}
    for px, py in pixels:
        lx = int(px) - x0
        ly = int(py) - y0
        if 0 <= lx < cell_w:
            ys_per_x.setdefault(lx, []).append(ly)

    ys = np.full(cell_w, np.nan, dtype=np.float32)
    for x, lys in ys_per_x.items():
        ys[x] = float(np.mean(lys))
    return ys


def cap_g2_g3_normalize(ys_raw, cell_height):
    """
    Capa G2 + G3: centra en baseline (mediana), invierte Y, escala a [-1,1].
    """
    if ys_raw.size == 0 or cell_height <= 0:
        return ys_raw.astype(np.float32) if ys_raw.size else np.zeros(0, np.float32)
    ys = _interp_nans(ys_raw)
    baseline = float(np.median(ys))
    centered = -(ys - baseline)        # invertir Y (imagen Y crece hacia abajo)
    half = cell_height / 2.0
    if half > 0:
        ys = centered / half
    else:
        ys = centered
    return np.clip(ys, -3.0, 3.0).astype(np.float32)


def cap_g3_resample(ys, n_samples):
    """Capa G3: resamplea a n_samples puntos uniformes."""
    if ys.size == 0:
        return np.zeros(n_samples, dtype=np.float32)
    if ys.size == n_samples:
        return ys.astype(np.float32)
    x_orig = np.linspace(0, 1, ys.size)
    x_new = np.linspace(0, 1, n_samples)
    return np.interp(x_new, x_orig, ys).astype(np.float32)


def pixels_to_signals(section_pixels, lead_to_cell, n_samples=N_SAMPLES_DEFAULT):
    """
    Aplica G1+G2+G3 a todas las derivaciones.
    Devuelve dict {lead: np.array(n_samples)}.
    """
    signals = {}
    for lead, pixels in section_pixels.items():
        cell = lead_to_cell.get(lead)
        if cell is None:
            signals[lead] = np.zeros(n_samples, dtype=np.float32)
            continue
        cell_h = cell[3] - cell[1]
        curve = cap_g1_pixels_to_curve(pixels, cell)
        normalized = cap_g2_g3_normalize(curve, cell_h)
        resampled = cap_g3_resample(normalized, n_samples)
        signals[lead] = resampled
    return signals


def cap_g4_build_graph(signals):
    """
    Capa G4: construye grafo con nodos (lead, t, v) + aristas temporales.
    Listo para Graph Neural Networks o exportar a NetworkX.
    """
    nodes = []
    edges = []
    for lead, ys in signals.items():
        n = len(ys)
        if n == 0:
            continue
        for i, v in enumerate(ys):
            nid = f"{lead}_{i}"
            t_norm = i / max(n - 1, 1)
            nodes.append({
                "id": nid, "lead": lead, "sample_idx": i,
                "t": float(t_norm), "v": float(v),
            })
            if i > 0:
                edges.append({
                    "from": f"{lead}_{i-1}", "to": nid,
                    "type": "temporal", "weight": 1.0 / n,
                })
    return {"nodes": nodes, "edges": edges}


def signals_to_matrix(signals, leads_order):
    """Convierte dict {lead: np.array} en np.array (n_leads, n_samples)."""
    if not leads_order:
        return np.zeros((0, 0), dtype=np.float32)
    return np.stack([signals[lead] for lead in leads_order]).astype(np.float32)


# =============================================================================
# PIPELINE COMPLETO
# =============================================================================

def process_ecg_for_inference(image_path, n_samples=N_SAMPLES_DEFAULT,
                               do_preprocess=True, save_viz_dir=None,
                               extra_lead_override=None,
                               black_thresh=BLACK_THRESHOLD,
                               verbose=False):
    """
    Pipeline completo de inferencia.

    Parametros
    ----------
    image_path : str | Path  - imagen del ECG
    n_samples  : int         - longitud fija de la senal por derivacion (default 500)
    do_preprocess : bool     - aplicar capas N1+N2+N3. Si la imagen ya esta limpia
                                (dataset clasificado) puedes desactivarlo.
    save_viz_dir : Path|None - si se da, guarda overlay + waveforms ahi
    extra_lead_override : str | None - forzar derivacion de la fila extra
    black_thresh : int       - umbral del analyzer

    Returns
    -------
    dict con:
        'image_path', 'leads', 'signals', 'matrix', 'graph', 'cells',
        'n_samples', 'preprocess_info', 'overlay_path', 'waveforms_path'
    """
    image_path = Path(image_path)
    if not image_path.exists():
        raise FileNotFoundError(f"No existe: {image_path}")

    bgr = cv2.imread(str(image_path))
    if bgr is None:
        raise ValueError(f"No se pudo leer la imagen: {image_path}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

    preprocess_info = {"original_shape": rgb.shape[:2]}

    # ----- PRE-PROCESAMIENTO -----
    if do_preprocess:
        # Capa N1: detectar documento
        rgb_n1, doc_bbox, was_cropped = cap_n1_detect_document(rgb)
        preprocess_info["doc_bbox"] = doc_bbox
        preprocess_info["was_cropped"] = was_cropped
        if verbose:
            print(f"[N1] Documento: bbox={doc_bbox} cropped={was_cropped}")

        # Capa N2: corregir inclinacion
        rgb_n2, skew_angle = cap_n2_correct_skew(rgb_n1)
        preprocess_info["skew_angle_deg"] = skew_angle
        if verbose:
            print(f"[N2] Inclinacion corregida: {skew_angle:.2f} deg")

        # Capa N3: limpiar
        rgb_clean, gray_clean = cap_n3_clean_image(rgb_n2)
        if verbose:
            print(f"[N3] Imagen limpiada (CLAHE + bilateral filter)")
    else:
        rgb_clean = rgb
        gray_clean = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        preprocess_info.update({
            "doc_bbox": None, "was_cropped": False, "skew_angle_deg": 0.0
        })
        if verbose:
            print("[N1-N3] Pre-procesamiento DESACTIVADO")

    # ----- ANALYZER (capas 1-9, sin tocar) -----
    layers, section_pixels, extra_label, lead_to_cell = run_analyzer_layers(
        rgb_clean, gray_clean,
        extra_lead_override=extra_lead_override,
        black_thresh=black_thresh,
    )
    if verbose:
        print(f"[ANALYZER] grid_box={layers.grid_box}")
        print(f"[ANALYZER] {len(lead_to_cell)} celdas detectadas")
        for lead in sorted(section_pixels.keys()):
            print(f"  {lead:11s}: {len(section_pixels[lead]):>7,} px")

    # ----- TRANSFORMACION A GRAFO (capas G1-G4) -----
    signals = pixels_to_signals(section_pixels, lead_to_cell, n_samples=n_samples)
    leads_order = ALL_LEADS_BASE[:] + [extra_label]
    leads_order = [l for l in leads_order if l in signals]
    matrix = signals_to_matrix(signals, leads_order)
    graph = cap_g4_build_graph(signals)
    if verbose:
        print(f"[GRAFO] matriz: {matrix.shape}, nodos: {len(graph['nodes'])}")

    response = {
        "image_path": str(image_path),
        "leads": leads_order,
        "signals": signals,
        "matrix": matrix,
        "graph": graph,
        "cells": lead_to_cell,
        "n_samples": n_samples,
        "preprocess_info": preprocess_info,
        "extra_label": extra_label,
        "_rgb_clean": rgb_clean,
        "_layers": layers,
    }

    # ----- VISUALIZACIONES -----
    if save_viz_dir is not None:
        viz_dir = Path(save_viz_dir)
        viz_dir.mkdir(parents=True, exist_ok=True)
        stem = image_path.stem
        viz1 = viz_dir / f"{stem}_overlay.jpg"
        viz2 = viz_dir / f"{stem}_waveforms.jpg"
        render_overlay(rgb_clean, layers, lead_to_cell, viz1, extra_label=extra_label)
        render_waveforms(signals, leads_order, viz2, image_name=image_path.name)
        response["overlay_path"]   = str(viz1)
        response["waveforms_path"] = str(viz2)

    return response


# =============================================================================
# VISUALIZACIONES
# =============================================================================

def _get_font(size):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    import os
    for c in candidates:
        if os.path.exists(c):
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_overlay(rgb, layers, lead_to_cell, output_path, extra_label="Extra"):
    """
    Visualizacion #1: superpone bboxes de las 12 derivaciones + Extra sobre
    la imagen pre-procesada. Permite verificar la deteccion.
    """
    img = Image.fromarray(rgb.copy())
    draw = ImageDraw.Draw(img, "RGBA")
    font = _get_font(28)

    # Marco general
    x0, y0, x1, y1 = layers.grid_box
    draw.rectangle([x0, y0, x1, y1], outline=(220, 30, 30, 255), width=4)

    # Bordes horizontales
    for y in layers.h_bounds[1:-1]:
        draw.line([(x0, y), (x1, y)], fill=(30, 180, 30, 220), width=2)
    # Verticales
    for x in layers.v_bounds[1:-1]:
        # Solo en las 3 filas estandar
        top = layers.h_bounds[0]
        bot = layers.h_bounds[3] if len(layers.h_bounds) >= 4 else layers.h_bounds[-1]
        draw.line([(x, top), (x, bot)], fill=(220, 30, 30, 220), width=3)

    # Bbox + nombre por celda
    color_iter = list(SECTION_COLORS) * 3
    for i, (lead, (cx0, cy0, cx1, cy1)) in enumerate(lead_to_cell.items()):
        color = color_iter[i % len(color_iter)]
        draw.rectangle([cx0, cy0, cx1 - 1, cy1 - 1],
                       outline=color + (255,), width=3)
        draw.text((cx0 + 12, cy0 + 12), lead, fill=(0, 0, 0, 255), font=font)
        draw.text((cx0 + 10, cy0 + 10), lead, fill=color + (255,), font=font)

    # Banner de info
    info_font = _get_font(20)
    info = [
        f"Derivaciones: {len(lead_to_cell)}",
        f"Extra: {extra_label}",
    ]
    pad = 8
    h = pad * 2 + len(info) * 26
    draw.rectangle([10, 10, 320, 10 + h],
                   fill=(255, 255, 255, 220),
                   outline=(60, 60, 60, 255), width=1)
    for i, txt in enumerate(info):
        draw.text((20, 18 + i * 26), txt, fill=(0, 0, 0, 255), font=info_font)

    img.save(str(output_path), quality=92)


def render_waveforms(signals, leads_order, output_path, image_name=""):
    """
    Visualizacion #2: grid 4x3 con un subplot por derivacion mostrando la
    senal 1D extraida. Permite verificar que la senal capturada es coherente.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return _render_waveforms_pil(signals, leads_order, output_path, image_name)

    n = len(leads_order)
    n_cols = 4
    n_rows = (n + n_cols - 1) // n_cols
    fig, axes = plt.subplots(n_rows, n_cols,
                              figsize=(n_cols * 4.0, n_rows * 2.2),
                              squeeze=False)
    fig.suptitle(f"ECG signals: {image_name}", fontsize=14, y=1.0)

    color_list = list(SECTION_COLORS) * 3
    for idx, lead in enumerate(leads_order):
        r, c = divmod(idx, n_cols)
        ax = axes[r][c]
        ys = signals.get(lead)
        if ys is None or len(ys) == 0:
            ax.set_visible(False)
            continue
        xs = np.linspace(0, 1, len(ys))
        col = tuple(c / 255.0 for c in color_list[idx % len(color_list)])
        ax.plot(xs, ys, color=col, linewidth=1.0)
        ax.axhline(0, color="#888", linewidth=0.5, linestyle="--")
        ax.set_title(lead, fontsize=11)
        ax.set_ylim(-1.5, 1.5)
        ax.set_xlim(0, 1)
        ax.tick_params(labelsize=8)
        ax.grid(True, alpha=0.2)

    for idx in range(n, n_rows * n_cols):
        r, c = divmod(idx, n_cols)
        axes[r][c].set_visible(False)

    fig.tight_layout()
    fig.savefig(str(output_path), dpi=110, bbox_inches="tight")
    plt.close(fig)


def _render_waveforms_pil(signals, leads_order, output_path, image_name=""):
    """Fallback PIL si no hay matplotlib."""
    n_cols = 4
    n = len(leads_order)
    n_rows = (n + n_cols - 1) // n_cols
    cell_w, cell_h = 360, 180
    pad = 20
    W = n_cols * (cell_w + pad) + pad
    H = n_rows * (cell_h + pad) + pad + 50
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    font = _get_font(18)
    title_font = _get_font(22)
    draw.text((pad, 10), f"ECG signals: {image_name}",
              fill=(0, 0, 0), font=title_font)

    color_list = list(SECTION_COLORS) * 3
    for idx, lead in enumerate(leads_order):
        r, c = divmod(idx, n_cols)
        x0 = pad + c * (cell_w + pad)
        y0 = 50 + pad + r * (cell_h + pad)
        x1 = x0 + cell_w
        y1 = y0 + cell_h
        draw.rectangle([x0, y0, x1, y1], outline="black", width=1)
        draw.text((x0 + 6, y0 + 4), lead, fill=(0, 0, 0), font=font)

        ys = signals.get(lead)
        if ys is None or len(ys) == 0:
            continue
        mid = (y0 + y1) // 2
        draw.line([(x0, mid), (x1, mid)], fill=(180, 180, 180), width=1)
        col = color_list[idx % len(color_list)]
        N = len(ys)
        prev = None
        for i, yv in enumerate(ys):
            px = x0 + int(i * (x1 - x0 - 1) / max(N - 1, 1))
            py = mid - int(yv * (cell_h * 0.4))
            py = max(y0 + 1, min(y1 - 1, py))
            if prev is not None:
                draw.line([prev, (px, py)], fill=col, width=2)
            prev = (px, py)
    img.save(str(output_path), quality=92)


# =============================================================================
# CSV / EXPORTACION
# =============================================================================

def signals_to_rows(signals, leads_order, label=None, image_name=None):
    """Genera filas (dicts) listas para CSV."""
    rows = []
    for lead in leads_order:
        ys = signals.get(lead)
        if ys is None:
            continue
        n = len(ys)
        for i, v in enumerate(ys):
            t_norm = i / max(n - 1, 1)
            row = {
                "derivacion": lead,
                "sample_idx": i,
                "t_norm": round(float(t_norm), 6),
                "y_norm": round(float(v), 6),
            }
            if label is not None:
                row["label"] = label
            if image_name is not None:
                row["image"] = image_name
            rows.append(row)
    return rows


def save_inference_csv(response, output_path):
    """Guarda el resultado de process_ecg_for_inference en CSV (sin label)."""
    rows = signals_to_rows(response["signals"], response["leads"])
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return 0
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["derivacion", "sample_idx", "t_norm", "y_norm"]
        )
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def save_graph_json(response, output_path):
    """Guarda la representacion de grafo a JSON."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "image_path": response["image_path"],
        "leads": response["leads"],
        "n_samples": response["n_samples"],
        "graph": response["graph"],
        "preprocess_info": response.get("preprocess_info", {}),
    }
    with open(output_path, "w") as f:
        json.dump(payload, f, indent=2)


# =============================================================================
# CLI
# =============================================================================

def build_argparser():
    p = argparse.ArgumentParser(
        description="ECG Inference: imagen -> grafo de senales.",
    )
    p.add_argument("image", type=str, help="Ruta a la imagen.")
    p.add_argument("--output", "-o", type=str, default=None,
                   help="CSV de salida (default: junto a la imagen).")
    p.add_argument("--graph-json", type=str, default=None,
                   help="Tambien guardar grafo a JSON.")
    p.add_argument("--n-samples", type=int, default=N_SAMPLES_DEFAULT,
                   help=f"Muestras por derivacion (default {N_SAMPLES_DEFAULT}).")
    p.add_argument("--no-preprocess", action="store_true",
                   help="Saltarse las capas N1-N3 (para imagenes ya limpias del dataset).")
    p.add_argument("--save-viz", action="store_true",
                   help="Generar 2 imagenes de verificacion (overlay + waveforms).")
    p.add_argument("--extra-lead", type=str, default=None,
                   help="Forzar derivacion de la fila Extra.")
    p.add_argument("--quiet", action="store_true")
    return p


def main(argv=None):
    args = build_argparser().parse_args(argv)
    image_path = Path(args.image).resolve()
    if not image_path.exists():
        print(f"[ERROR] No existe: {image_path}", file=sys.stderr)
        return 1

    out_csv = (Path(args.output).resolve() if args.output
               else image_path.parent / f"{image_path.stem}_signals.csv")
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    viz_dir = out_csv.parent if args.save_viz else None

    if not args.quiet:
        print(f"Procesando: {image_path}")

    response = process_ecg_for_inference(
        image_path,
        n_samples=args.n_samples,
        do_preprocess=not args.no_preprocess,
        save_viz_dir=viz_dir,
        extra_lead_override=args.extra_lead,
        verbose=not args.quiet,
    )

    n = save_inference_csv(response, out_csv)
    if not args.quiet:
        print(f"\n=== RESULTADO ===")
        print(f"  Derivaciones: {len(response['leads'])} -> {response['leads']}")
        print(f"  Matriz:       {response['matrix'].shape}")
        print(f"  Nodos grafo:  {len(response['graph']['nodes'])}")
        print(f"  CSV:          {out_csv}")
        if args.save_viz:
            print(f"  Overlay:      {response['overlay_path']}")
            print(f"  Waveforms:    {response['waveforms_path']}")

    if args.graph_json:
        save_graph_json(response, args.graph_json)
        if not args.quiet:
            print(f"  Grafo JSON:   {args.graph_json}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
