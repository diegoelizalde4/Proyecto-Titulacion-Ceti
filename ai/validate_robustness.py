"""
ECG Pipeline Robustness Report
==============================
Mide cuanto resiste el pipeline a degradaciones tipicas de fotos reales.

Toma imagenes LIMPIAS cuya extraccion es buena, les aplica cada degradacion
(rotacion, brillo, desenfoque, perspectiva, JPEG, baja resolucion, iluminacion)
en severidad creciente, corre el pipeline COMPLETO (preprocesamiento N1-N3 +
analyzer + calibracion + extraccion fisica) y reporta la tasa de extraccion
utilizable y de calibracion detectada por degradacion y severidad.

USO:
    python validate_robustness.py --dataset data --images 12
    python validate_robustness.py --dataset data --images 20 --seed 3

Sirve para localizar a que degradaciones es fragil el pipeline (riesgo R-05) y
como linea base para validar mejoras de robustez sin sobreajustar a 1 foto.
"""

from __future__ import annotations

import argparse
import csv
import random
import sys
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

from ecg_inference import (
    cap_n1_detect_document, cap_n2_correct_skew, cap_n3_clean_image,
)
from ecg_layered_analyzer import (
    BLACK_THRESHOLD, LEAD_LAYOUT, make_extra_label, cap1_load_image,
    cap2_detect_grid_box, cap3_detect_baselines, cap4_compute_row_dividers,
    cap5_compute_row_bounds, cap7_detect_column_dividers, cap8_detect_extra_lead,
)
from ecg_physical import (
    detect_calibration_scale, fallback_scale_from_grid, extract_signal_physical,
)
from quality import score_extraction
from augment import DEGRADATIONS

IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}
N_SAMPLES = 500


def extract(rgb, do_preprocess=True, black_thresh=BLACK_THRESHOLD):
    """Extraccion estructural + calibracion + senal fisica desde un array RGB.
    Replica el nucleo de process_one para poder controlar el preprocesamiento."""
    if do_preprocess:
        rgb1, _, _ = cap_n1_detect_document(rgb)
        rgb2, _ = cap_n2_correct_skew(rgb1)
        rgb_clean, gray = cap_n3_clean_image(rgb2)
    else:
        rgb_clean = rgb
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)

    gb = cap2_detect_grid_box(rgb_clean, gray, black_thresh)
    bl = cap3_detect_baselines(gray, gb, black_thresh, expected=4)
    rd = cap4_compute_row_dividers(bl, gb)
    hb = cap5_compute_row_bounds(gb, rd)
    vb = cap7_detect_column_dividers(gray, gb, hb, black_thresh)

    gw = gb[2] - gb[0]
    scale = detect_calibration_scale(
        gray, hb, x_left=gb[0], x_right=gb[0] + int(gw * 0.12),
        black_thresh=black_thresh,
    ) or fallback_scale_from_grid(gb, hb)

    extra = cap8_detect_extra_lead(gray, hb, vb, black_thresh)
    extra_label = make_extra_label(extra)
    cells = {}
    for lead, r, c in LEAD_LAYOUT:
        if r + 1 < len(hb) and c + 1 < len(vb):
            cells[lead] = (vb[c], hb[r], vb[c + 1], hb[r + 1])
    if len(hb) >= 5:
        cells[extra_label] = (gb[0], hb[3], gb[2], hb[4])

    signals = {
        lead: extract_signal_physical(gray, cb, scale, black_thresh, N_SAMPLES)
        for lead, cb in cells.items()
    }
    return {"grid_box": gb, "h_bounds": hb, "v_bounds": vb,
            "cells": cells, "scale": scale, "signals": signals}


def iter_images(folder):
    for p in sorted(Path(folder).rglob("*")):
        if p.is_file() and p.suffix.lower() in IMG_EXTS:
            yield p


def main(argv=None):
    ap = argparse.ArgumentParser(description="Reporte de robustez del pipeline ECG")
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--images", type=int, default=12, help="N imagenes limpias base")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--output", default="outputs/robustness_report.csv")
    args = ap.parse_args(argv)

    all_imgs = list(iter_images(args.dataset))
    random.seed(args.seed)
    random.shuffle(all_imgs)

    # Seleccionar imagenes base cuya extraccion (con preprocess) sea OK
    base_imgs = []
    print("Seleccionando imagenes base limpias (extraccion OK)...")
    for img in all_imgs:
        if len(base_imgs) >= args.images:
            break
        try:
            rgb, _ = cap1_load_image(img)
            q = score_extraction(extract(rgb, do_preprocess=True))
            if q.status == "ok":
                base_imgs.append((img, rgb))
        except Exception:
            continue
    print(f"Base: {len(base_imgs)} imagenes\n")
    if not base_imgs:
        print("No se pudieron seleccionar imagenes base.")
        return 1

    # agg[(deg, sev)] = [usable, calib, total]
    agg = defaultdict(lambda: [0, 0, 0])

    total_variants = sum(len(s) for _, s in DEGRADATIONS.values())
    print(f"Aplicando {total_variants} variantes a {len(base_imgs)} imagenes...\n")

    for deg_name, (fn, severities) in DEGRADATIONS.items():
        for sev in severities:
            for _, rgb in base_imgs:
                try:
                    degraded = fn(rgb, sev)
                    q = score_extraction(extract(degraded, do_preprocess=True))
                    usable = q.status in ("ok", "partial")
                    calib = q.calibration_detected
                except Exception:
                    usable = False
                    calib = False
                rec = agg[(deg_name, sev)]
                rec[0] += int(usable)
                rec[1] += int(calib)
                rec[2] += 1
            rec = agg[(deg_name, sev)]
            print(f"  {deg_name:18s} sev={str(sev):6s} "
                  f"utilizable={100*rec[0]/rec[2]:5.1f}%  calib={100*rec[1]/rec[2]:5.1f}%")

    # ---------------- Reporte ----------------
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["degradation", "severity", "n", "usable_pct", "calib_pct"])
        for (deg, sev), (usable, calib, total) in agg.items():
            w.writerow([deg, sev, total,
                        round(100 * usable / total, 1),
                        round(100 * calib / total, 1)])

    print("\n" + "=" * 60)
    print("RESUMEN POR DEGRADACION (peor severidad probada)")
    print("=" * 60)
    for deg_name, (_, severities) in DEGRADATIONS.items():
        worst = severities[-1]
        u, c, t = agg[(deg_name, worst)]
        flag = "  <-- FRAGIL" if (u / t) < 0.7 else ""
        print(f"  {deg_name:18s} @ sev={str(worst):6s}: utilizable={100*u/t:5.1f}%{flag}")
    print("=" * 60)
    print(f"\nReporte -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
