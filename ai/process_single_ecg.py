"""
Process Single ECG (debug + visualizacion)
============================================
Procesa UNA imagen de ECG y genera el CSV en unidades fisicas (segundos, mV)
mas tres visualizaciones de verificacion para revisar cada paso del pipeline:

  0. <name>_grid.jpg        - foto original con el marco de la cuadricula (solo si hubo que enderezar)
  1. <name>_overlay.jpg     - imagen (enderezada) con celdas detectadas + pulso
  2. <name>_calibration.jpg - zoom del pulso de calibracion (verifica escala)
  3. <name>_waveforms.jpg   - 13 mini-graficas con la senal en mV/segundos

USO:
    python process_single_ecg.py "Normal(1).jpg"
    python process_single_ecg.py "MI(3).jpg" --output-dir ./debug
    python process_single_ecg.py "HB(5).jpg" --no-resample   # sin resamplear

DEPENDENCIAS:
    pip install numpy opencv-python Pillow matplotlib

Este script depende de:
    ecg_layered_analyzer.py  (deteccion del cuadriculado)
    ecg_physical.py          (deteccion del pulso + escala fisica)
    ecg_grid.py              (capa 2: ubicar la cuadricula y enderezar la foto)
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ecg_layered_analyzer import (
    BLACK_THRESHOLD, LEAD_LAYOUT, ALL_LEADS_BASE, SECTION_COLORS,
    cap1_load_image, cap2_detect_grid_box, cap3_detect_baselines, refine_rows_with_traces,
    cap3b_detect_trace_rows,
    cap4_compute_row_dividers, cap5_compute_row_bounds,
    cap7_detect_column_dividers, cap8_detect_extra_lead, make_extra_label,
)
from ecg_grid import (CANON_ROWS, canonical_scale, draw_grid_location, layout_of, locate_grid,
                      manual_grid, scale_agrees, validate_layout)
from ecg_physical import (
    detect_calibration_scale, fallback_scale_from_grid,
    extract_signal_physical,
)


N_SAMPLES_DEFAULT = 500


# =============================================================================
# PIPELINE COMPLETO PARA UNA IMAGEN
# =============================================================================

def process_one(image_path, output_dir, n_samples=N_SAMPLES_DEFAULT,
                black_thresh=BLACK_THRESHOLD, label=None,
                save_csv=True, save_viz=True, verbose=True, layout=None):
    """
    Pipeline completo para UNA imagen. Con `layout` (ver ecg_grid.validate_layout)
    no se detecta nada: se usan las esquinas y divisiones que marco el medico.
    Devuelve dict con todos los resultados:
      - signals_physical: {lead: [{sample_idx, t_seg, voltage_mV, x_px, y_px}, ...]}
      - cells: {lead: (x0, y0, x1, y1)}
      - scale: dict con escala fisica
      - paths: lista de archivos generados
    """
    image_path = Path(image_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if verbose:
        print(f"\n{'='*70}\nProcesando: {image_path.name}\n{'='*70}")

    # === Capa 1: Cargar imagen ===
    rgb, gray = cap1_load_image(image_path)
    H, W = gray.shape
    if verbose:
        print(f"[1] Imagen cargada: {W} x {H} px")

    # === Capa 2: ubicar la cuadricula ANTES que nada ===
    # Todo lo demas (filas, columnas, pulso) se busca dentro de ella. En una foto
    # la cuadricula se endereza al lienzo del dataset; desde aqui se trabaja sobre
    # esa imagen y los recuadros se devuelven tambien en coordenadas de la foto.
    photo_rgb = rgb
    manual = validate_layout(layout, W, H) if layout is not None else None
    grid_loc = manual_grid(rgb, gray, manual["quad"]) if manual else locate_grid(rgb, gray, black_thresh)
    if grid_loc is not None:
        rgb, gray, grid_box = grid_loc.rgb, grid_loc.gray, grid_loc.grid_box
        grid_method = grid_loc.method
    else:
        grid_box = cap2_detect_grid_box(rgb, gray, black_thresh)
        grid_method = "estimada"
    if verbose:
        print(f"[2] Cuadricula: {grid_method}"
              + (f" (esquinas en la foto: {grid_loc.quad.astype(int).tolist()})"
                 if grid_loc is not None and grid_loc.quad is not None else ""))

    # === Capa 3-7: filas y columnas dentro de la cuadricula ===
    if manual:
        # Divisiones marcadas por el medico: nada que detectar.
        gx0, gy0, gx1, gy1 = grid_box
        h_bounds = [gy0] + [int(round(gy0 + f * (gy1 - gy0))) for f in manual["rows"]] + [gy1]
        v_bounds = [gx0] + [int(round(gx0 + f * (gx1 - gx0))) for f in manual["cols"]] + [gx1]
    elif grid_method == "marco":
        # Cuadricula conocida: las filas se buscan por los trazos DENTRO de ella
        # (fuera queda el encabezado, que no debe contarse como fila).
        gx0, gy0, gx1, gy1 = grid_box
        rows = cap3b_detect_trace_rows(gray[gy0:gy1, gx0:gx1], 4, black_thresh)
        if rows is not None:
            baselines = [gy0 + y for y in rows["baselines"]]
        else:
            baselines = [int(gy0 + f * (gy1 - gy0)) for f in CANON_ROWS]
    else:
        baselines = cap3_detect_baselines(gray, grid_box, black_thresh, expected=4)
        # Fotos de pantalla o impresiones sin rejilla rosa: ubicar las filas por los trazos.
        grid_box, baselines, rows_refined = refine_rows_with_traces(gray, grid_box, baselines, 4, black_thresh)
        if verbose and rows_refined:
            print(f"[3b] Filas corregidas por trazos: baselines={baselines}")
    if not manual:
        row_dividers = cap4_compute_row_dividers(baselines, grid_box)
        h_bounds = cap5_compute_row_bounds(grid_box, row_dividers)
        v_bounds = cap7_detect_column_dividers(gray, grid_box, h_bounds, black_thresh)
    if verbose:
        print(f"[2-5] Grid: x=[{grid_box[0]}, {grid_box[2]}] "
              f"y=[{grid_box[1]}, {grid_box[3]}]")
        print(f"      Filas (h_bounds): {h_bounds}")
        print(f"      Columnas (v_bounds): {v_bounds}")

    # === Capa NUEVA: detectar pulso de calibracion -> escala fisica ===
    grid_w = grid_box[2] - grid_box[0]
    pulse_search_x_left  = grid_box[0]
    pulse_search_x_right = grid_box[0] + int(grid_w * 0.12)

    scale = detect_calibration_scale(
        gray, h_bounds,
        x_left=pulse_search_x_left,
        x_right=pulse_search_x_right,
        black_thresh=black_thresh,
    )
    if grid_method in ("marco", "manual") and not scale_agrees(scale):
        # Foto enderezada al lienzo del dataset: si el pulso no se midio bien, la
        # escala es la del lienzo (la misma con que se entreno el modelo).
        if verbose:
            print("[CAL] Pulso no medible en la foto; escala de la cuadricula enderezada")
        scale = canonical_scale()
    elif scale is None:
        if verbose:
            print("[CAL] Pulso de calibracion NO detectado, usando fallback")
        scale = fallback_scale_from_grid(grid_box, h_bounds)
    else:
        if verbose:
            print(f"[CAL] Pulso de calibracion: "
                  f"{scale['pulse_height_px']:.1f} px alto x "
                  f"{scale['pulse_width_px']:.1f} px ancho "
                  f"({scale['n_pulses']} filas)")
            print(f"      Escala vertical:   {scale['px_per_mm_y']:.2f} px/mm "
                  f"({scale['mv_per_px']*1000:.2f} uV/px)")
            print(f"      Escala horizontal: {scale['px_per_mm_x']:.2f} px/mm "
                  f"({scale['sec_per_px']*1000:.2f} ms/px)")

    # === Capa 6 + 8: identificar las 12 derivaciones + extra ===
    extra_lead = cap8_detect_extra_lead(gray, h_bounds, v_bounds, black_thresh)
    extra_label = make_extra_label(extra_lead)

    cells = {}
    for lead, row_idx, col_idx in LEAD_LAYOUT:
        if row_idx + 1 < len(h_bounds) and col_idx + 1 < len(v_bounds):
            cells[lead] = (
                v_bounds[col_idx], h_bounds[row_idx],
                v_bounds[col_idx + 1], h_bounds[row_idx + 1],
            )
    if len(h_bounds) >= 5:
        cells[extra_label] = (
            grid_box[0], h_bounds[3], grid_box[2], h_bounds[4]
        )
    if verbose:
        print(f"[6+8] Derivaciones detectadas: {len(cells)} (extra={extra_label})")

    # === Capa 9: extraer senal en (t_seg, mV) por celda ===
    signals_physical = {}
    for lead, cell_box in cells.items():
        rows = extract_signal_physical(
            gray, cell_box, scale,
            black_thresh=black_thresh,
            n_samples=n_samples,
        )
        signals_physical[lead] = rows
    if verbose:
        for lead in list(cells.keys())[:5]:
            n_rows = len(signals_physical[lead])
            if n_rows > 0:
                t_max = signals_physical[lead][-1]["t_seg"]
                v_min = min(r["voltage_mV"] for r in signals_physical[lead])
                v_max = max(r["voltage_mV"] for r in signals_physical[lead])
                print(f"      {lead:11s}: {n_rows} samples, "
                      f"duracion={t_max:.2f}s, V=[{v_min:.2f}, {v_max:.2f}] mV")

    # === Salidas ===
    paths = {}

    if save_csv:
        csv_path = output_dir / f"{image_path.stem}_signals.csv"
        save_signals_csv(signals_physical, csv_path, label=label)
        paths["csv"] = csv_path
        if verbose:
            n_rows = sum(len(v) for v in signals_physical.values())
            print(f"\n[CSV] {n_rows:,} filas -> {csv_path}")

    if save_viz:
        if grid_loc is not None and grid_loc.quad is not None:
            viz0 = output_dir / f"{image_path.stem}_grid.jpg"
            Image.fromarray(draw_grid_location(photo_rgb, grid_loc)).save(str(viz0), quality=90)
            paths["grid"] = viz0
        viz1 = output_dir / f"{image_path.stem}_overlay.jpg"
        viz2 = output_dir / f"{image_path.stem}_calibration.jpg"
        viz3 = output_dir / f"{image_path.stem}_waveforms.jpg"

        render_overlay(rgb, grid_box, h_bounds, v_bounds, cells, scale, viz1)
        render_calibration_zoom(rgb, gray, scale, h_bounds,
                                pulse_search_x_left, pulse_search_x_right, viz2)
        render_waveforms(signals_physical, scale, viz3,
                          image_name=image_path.name)
        paths["overlay"] = viz1
        paths["calibration"] = viz2
        paths["waveforms"] = viz3

        if verbose:
            print(f"[VIZ] Overlay:     {viz1}")
            print(f"      Calibration: {viz2}")
            print(f"      Waveforms:   {viz3}")

    # Recuadros en la foto tal como se subio (la web los dibuja sobre ella).
    if grid_loc is not None:
        cells_photo = {lead: grid_loc.to_original(box) for lead, box in cells.items()}
    else:
        cells_photo = dict(cells)

    return {
        "signals": signals_physical,
        "cells": cells,
        "cells_photo": cells_photo,
        "grid_method": grid_method,
        "layout": layout_of(grid_loc, grid_box, h_bounds, v_bounds),
        "scale": scale,
        "extra_label": extra_label,
        "paths": paths,
        "grid_box": grid_box,
        "h_bounds": h_bounds,
        "v_bounds": v_bounds,
    }


# =============================================================================
# CSV
# =============================================================================

def save_signals_csv(signals_physical, csv_path, label=None):
    """
    Guarda CSV con columnas: derivacion, sample_idx, t_seg, voltage_mV, x_px, y_px
    [+ label si se da].
    """
    csv_path = Path(csv_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["derivacion", "sample_idx", "t_seg", "voltage_mV", "x_px", "y_px"]
    if label is not None:
        fieldnames.append("label")

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for lead, rows in signals_physical.items():
            for r in rows:
                row = {"derivacion": lead, **r}
                row["t_seg"] = round(r["t_seg"], 6)
                row["voltage_mV"] = round(r["voltage_mV"], 6)
                if label is not None:
                    row["label"] = label
                writer.writerow(row)


# =============================================================================
# VISUALIZACIONES
# =============================================================================

def _get_font(size):
    import os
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


def render_overlay(rgb, grid_box, h_bounds, v_bounds, cells, scale, output_path):
    """
    Visualizacion #1: imagen original con overlays:
      - Bbox del cuadriculado (rojo)
      - Bordes de fila (verde)
      - Bordes de columna (rojo)
      - Bbox + nombre de cada celda con su lead
      - Pulsos de calibracion resaltados (amarillo)
      - Banner con la escala fisica detectada
    """
    img = Image.fromarray(rgb.copy())
    draw = ImageDraw.Draw(img, "RGBA")
    font_label = _get_font(28)
    font_info  = _get_font(20)

    # Marco general
    x0, y0, x1, y1 = grid_box
    draw.rectangle([x0, y0, x1, y1], outline=(220, 30, 30, 255), width=4)

    # Bordes de fila
    for y in h_bounds[1:-1]:
        draw.line([(x0, y), (x1, y)], fill=(30, 180, 30, 220), width=2)

    # Bordes de columna (solo en filas estandar)
    for x in v_bounds[1:-1]:
        top = h_bounds[0]
        bot = h_bounds[3] if len(h_bounds) >= 4 else h_bounds[-1]
        draw.line([(x, top), (x, bot)], fill=(220, 30, 30, 220), width=3)

    # Pulsos de calibracion (amarillo brillante)
    if scale and scale.get("pulses_detail"):
        for p in scale["pulses_detail"]:
            px, py = p["x"], p["y"]
            pw, ph = p["width_px"], p["height_px"]
            draw.rectangle(
                [px - 3, py - 3, px + pw + 3, py + ph + 3],
                outline=(255, 200, 0, 255), width=4,
            )

    # Bbox y nombre por celda
    color_iter = list(SECTION_COLORS) * 3
    for i, (lead, (cx0, cy0, cx1, cy1)) in enumerate(cells.items()):
        color = color_iter[i % len(color_iter)]
        draw.rectangle(
            [cx0, cy0, cx1 - 1, cy1 - 1],
            outline=color + (255,), width=3,
        )
        draw.text((cx0 + 12, cy0 + 12), lead, fill=(0, 0, 0, 255), font=font_label)
        draw.text((cx0 + 10, cy0 + 10), lead, fill=color + (255,), font=font_label)

    # Banner de info
    info_lines = [f"Derivaciones: {len(cells)}"]
    if scale:
        if scale.get("fallback"):
            info_lines.append("Escala: FALLBACK (pulso no detectado)")
        elif scale.get("source") == "cuadricula":
            info_lines.append("Escala: la de la cuadricula enderezada")
            info_lines.append(f"px/mm vert: {scale['px_per_mm_y']:.1f}  "
                              f"horz: {scale['px_per_mm_x']:.1f}")
        else:
            info_lines.append(f"Pulso: {scale['pulse_height_px']:.0f} x "
                              f"{scale['pulse_width_px']:.0f} px ({scale['n_pulses']} filas)")
            info_lines.append(f"px/mm vert: {scale['px_per_mm_y']:.1f}  "
                              f"horz: {scale['px_per_mm_x']:.1f}")
            info_lines.append(f"1 px = {scale['mv_per_px']*1000:.2f} uV "
                              f"= {scale['sec_per_px']*1000:.2f} ms")

    pad = 8
    box_h = pad * 2 + len(info_lines) * 26
    box_w = 480
    draw.rectangle(
        [10, 10, 10 + box_w, 10 + box_h],
        fill=(255, 255, 255, 230),
        outline=(60, 60, 60, 255), width=1,
    )
    for i, line in enumerate(info_lines):
        draw.text((20, 18 + i * 26), line, fill=(0, 0, 0, 255), font=font_info)

    img.save(str(output_path), quality=92)


def render_calibration_zoom(rgb, gray, scale, h_bounds,
                              x_left, x_right, output_path):
    """
    Visualizacion #2: zoom de la columna izquierda mostrando los pulsos de
    calibracion detectados, con sus medidas.
    """
    H, W = gray.shape
    if not scale or not scale.get("pulses_detail"):
        # Sin pulsos detectados: solo guardamos la columna izquierda
        x0, x1 = max(0, x_left), min(W, x_right + 50)
        y0, y1 = h_bounds[0], h_bounds[-1]
        crop = rgb[y0:y1, x0:x1].copy()
        img = Image.fromarray(crop)
        draw = ImageDraw.Draw(img, "RGBA")
        font = _get_font(22)
        draw.text((10, 10), "Pulso de calibracion NO detectado",
                  fill=(220, 30, 30, 255), font=font)
        img.save(str(output_path), quality=92)
        return

    # Crop de la columna izquierda con un poco de margen
    x0_crop = max(0, x_left - 20)
    x1_crop = min(W, x_right + 80)
    y0_crop = h_bounds[0] - 20
    y1_crop = h_bounds[-1] + 20

    crop = rgb[max(0, y0_crop):min(H, y1_crop),
                max(0, x0_crop):min(W, x1_crop)].copy()
    img = Image.fromarray(crop)
    draw = ImageDraw.Draw(img, "RGBA")
    font = _get_font(20)

    offset_x = -max(0, x0_crop)
    offset_y = -max(0, y0_crop)

    # Resaltar cada pulso
    for p in scale["pulses_detail"]:
        px = p["x"] + offset_x
        py = p["y"] + offset_y
        pw, ph = p["width_px"], p["height_px"]
        draw.rectangle(
            [px - 2, py - 2, px + pw + 2, py + ph + 2],
            outline=(255, 200, 0, 255), width=3,
        )
        # Anotacion: alto x ancho
        text = f"{ph} x {pw} px"
        draw.text((px + pw + 8, py), text, fill=(220, 30, 30, 255), font=font)

    # Banner con escala
    info = [
        f"Pulso (mediana): {scale['pulse_height_px']:.1f} x "
        f"{scale['pulse_width_px']:.1f} px",
        f"Equivalencia: 1 mV x 200 ms",
        f"-> {scale['px_per_mm_y']:.2f} px/mm vertical",
        f"-> {scale['px_per_mm_x']:.2f} px/mm horizontal",
        f"-> {scale['mv_per_px']*1000:.2f} uV/px,  "
        f"{scale['sec_per_px']*1000:.2f} ms/px",
    ]
    pad = 6
    box_h = pad * 2 + len(info) * 24
    box_w = 380
    draw.rectangle(
        [5, 5, 5 + box_w, 5 + box_h],
        fill=(255, 255, 255, 230),
        outline=(60, 60, 60, 255), width=1,
    )
    for i, line in enumerate(info):
        draw.text((10, 10 + i * 24), line, fill=(0, 0, 0, 255), font=font)

    img.save(str(output_path), quality=92)


def render_waveforms(signals_physical, scale, output_path, image_name=""):
    """
    Visualizacion #3: grid de mini-graficas con la senal de cada derivacion
    en unidades fisicas (segundos en X, mV en Y).
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        # Fallback con PIL
        return _render_waveforms_pil(signals_physical, output_path, image_name)

    leads = list(signals_physical.keys())
    n = len(leads)
    n_cols = 4
    n_rows = (n + n_cols - 1) // n_cols

    fig, axes = plt.subplots(n_rows, n_cols,
                              figsize=(n_cols * 4.5, n_rows * 2.5),
                              squeeze=False)
    title = f"ECG Senales (mV vs segundos): {image_name}"
    if scale and not scale.get("fallback"):
        title += (f"  |  Pulso: {scale['pulse_height_px']:.0f}x"
                  f"{scale['pulse_width_px']:.0f}px"
                  f"  |  {scale['px_per_mm_y']:.1f} px/mm")
    fig.suptitle(title, fontsize=13, y=1.0)

    color_list = list(SECTION_COLORS) * 3
    for idx, lead in enumerate(leads):
        r, c = divmod(idx, n_cols)
        ax = axes[r][c]
        rows = signals_physical.get(lead, [])
        if not rows:
            ax.set_visible(False)
            continue
        t = np.array([row["t_seg"] for row in rows])
        v = np.array([row["voltage_mV"] for row in rows])
        col = tuple(c / 255.0 for c in color_list[idx % len(color_list)])

        ax.plot(t, v, color=col, linewidth=0.9)
        ax.axhline(0, color="#888", linewidth=0.5, linestyle="--")
        ax.set_title(lead, fontsize=11)
        ax.set_xlabel("tiempo (s)", fontsize=8)
        ax.set_ylabel("mV", fontsize=8)
        ax.tick_params(labelsize=8)
        ax.grid(True, alpha=0.25)

    # Ocultar ejes vacios
    for idx in range(n, n_rows * n_cols):
        r, c = divmod(idx, n_cols)
        axes[r][c].set_visible(False)

    fig.tight_layout()
    fig.savefig(str(output_path), dpi=110, bbox_inches="tight")
    plt.close(fig)


def _render_waveforms_pil(signals_physical, output_path, image_name=""):
    """Fallback PIL si no hay matplotlib."""
    leads = list(signals_physical.keys())
    n = len(leads)
    n_cols = 4
    n_rows = (n + n_cols - 1) // n_cols
    cell_w, cell_h = 360, 180
    pad = 20
    W = n_cols * (cell_w + pad) + pad
    H = n_rows * (cell_h + pad) + pad + 50
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    font = _get_font(18)
    title_font = _get_font(22)
    draw.text((pad, 10), f"ECG (mV vs segundos): {image_name}",
              fill=(0, 0, 0), font=title_font)

    color_list = list(SECTION_COLORS) * 3
    for idx, lead in enumerate(leads):
        r, c = divmod(idx, n_cols)
        x0 = pad + c * (cell_w + pad)
        y0 = 50 + pad + r * (cell_h + pad)
        x1 = x0 + cell_w
        y1 = y0 + cell_h
        draw.rectangle([x0, y0, x1, y1], outline="black", width=1)
        draw.text((x0 + 6, y0 + 4), lead, fill=(0, 0, 0), font=font)

        rows = signals_physical.get(lead, [])
        if not rows:
            continue

        ts = [r["t_seg"] for r in rows]
        vs = [r["voltage_mV"] for r in rows]
        t_min, t_max = min(ts), max(ts)
        v_min, v_max = min(vs), max(vs)
        if t_max - t_min < 1e-9 or v_max - v_min < 1e-9:
            continue

        mid_y = (y0 + y1) // 2
        col = color_list[idx % len(color_list)]
        N = len(rows)
        prev = None
        for i, r in enumerate(rows):
            px = x0 + 4 + int((r["t_seg"] - t_min) / (t_max - t_min) * (cell_w - 8))
            v_norm = (r["voltage_mV"] - (v_min + v_max) / 2) / max((v_max - v_min) / 2, 1e-6)
            py = mid_y - int(v_norm * (cell_h * 0.4))
            py = max(y0 + 1, min(y1 - 1, py))
            if prev is not None:
                draw.line([prev, (px, py)], fill=col, width=2)
            prev = (px, py)

    img.save(str(output_path), quality=92)


# =============================================================================
# CLI
# =============================================================================

def build_argparser():
    p = argparse.ArgumentParser(
        description="Procesa UNA imagen de ECG y genera CSV + visualizaciones.",
    )
    p.add_argument("image", type=str, help="Ruta a la imagen del ECG.")
    p.add_argument("--output-dir", "-o", type=str, default=None,
                   help="Carpeta de salida (default: junto a la imagen, en /debug/).")
    p.add_argument("--n-samples", type=int, default=N_SAMPLES_DEFAULT,
                   help=f"Muestras por derivacion (default {N_SAMPLES_DEFAULT}). "
                        "Pasa --no-resample para no resamplear.")
    p.add_argument("--no-resample", action="store_true",
                   help="No resamplear, usar tantas muestras como pixeles tenga la celda.")
    p.add_argument("--label", type=str, default=None,
                   help="Etiqueta a guardar en el CSV (opcional).")
    p.add_argument("--no-csv", action="store_true",
                   help="No guardar CSV.")
    p.add_argument("--no-viz", action="store_true",
                   help="No guardar visualizaciones.")
    p.add_argument("--threshold", type=int, default=BLACK_THRESHOLD,
                   help=f"Umbral de pixeles oscuros (default {BLACK_THRESHOLD}).")
    p.add_argument("--quiet", action="store_true")
    return p


def main(argv=None):
    args = build_argparser().parse_args(argv)
    image_path = Path(args.image).resolve()
    if not image_path.exists():
        print(f"[ERROR] No existe: {image_path}", file=sys.stderr)
        return 1

    if args.output_dir:
        output_dir = Path(args.output_dir).resolve()
    else:
        output_dir = image_path.parent / "debug"

    n_samples = None if args.no_resample else args.n_samples

    process_one(
        image_path, output_dir,
        n_samples=n_samples,
        black_thresh=args.threshold,
        label=args.label,
        save_csv=not args.no_csv,
        save_viz=not args.no_viz,
        verbose=not args.quiet,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
