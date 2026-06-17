"""
ECG Dataset Validation Report
=============================
Corre el pipeline fisico (`process_single_ecg.process_one`) sobre una muestra
del dataset y reporta CUANTAS imagenes se extraen bien vs. fallan y POR QUE.

Genera:
  - outputs/validation_report.csv   (una fila por imagen, con metricas y razones)
  - resumen impreso en consola (tasa de exito, deteccion de calibracion,
    histograma de razones de fallo, promedio de derivaciones detectadas)

USO:
    python validate_dataset.py --dataset data/ecg_data_new_version --limit 100
    python validate_dataset.py --dataset <carpeta> --limit 300 --seed 7
    python validate_dataset.py --dataset <carpeta> --all          # todas (lento)

Mide el riesgo R-05 (compatibilidad con imagenes reales) de forma objetiva y
sirve de linea base / red de regresion para las mejoras de robustez y precision.
"""

from __future__ import annotations

import argparse
import csv
import random
import sys
import time
from collections import Counter
from pathlib import Path

from process_single_ecg import process_one
from quality import score_extraction

IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}


def iter_images(folder):
    folder = Path(folder)
    for p in sorted(folder.rglob("*")):
        if p.is_file() and p.suffix.lower() in IMG_EXTS:
            yield p


def label_from_filename(path):
    """Etiqueta tentativa a partir del nombre/carpeta (MI, HB, PMI, Normal)."""
    s = (str(path)).lower()
    if "abnormal" in s or "hb(" in s or "/hb" in s or "history of" not in s and "abnormal heartbeat" in s:
        if "abnormal" in s:
            return "HB"
    if "myocardial" in s and "history" in s:
        return "PMI"
    if "history of mi" in s or "pmi" in s or "recent" in s:
        return "PMI"
    if "myocardial" in s or "mi(" in s:
        return "MI"
    if "normal" in s:
        return "Normal"
    if "abnormal" in s or "hb(" in s:
        return "HB"
    return "?"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Reporte de validacion del pipeline ECG")
    ap.add_argument("--dataset", required=True, help="Carpeta con imagenes (recursivo)")
    ap.add_argument("--limit", type=int, default=100, help="Tamano de la muestra")
    ap.add_argument("--all", action="store_true", help="Procesar TODAS las imagenes")
    ap.add_argument("--seed", type=int, default=42, help="Semilla del muestreo")
    ap.add_argument("--output", default="outputs/validation_report.csv")
    ap.add_argument("--black-thresh", type=int, default=None)
    args = ap.parse_args(argv)

    all_imgs = list(iter_images(args.dataset))
    if not all_imgs:
        print(f"No se encontraron imagenes en {args.dataset}")
        return 1

    if args.all:
        sample = all_imgs
    else:
        random.seed(args.seed)
        sample = random.sample(all_imgs, min(args.limit, len(all_imgs)))

    print(f"Dataset: {args.dataset}")
    print(f"Imagenes totales: {len(all_imgs):,} | muestra: {len(sample):,}")
    print("Procesando...\n")

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "file", "label", "status", "grid_detected", "n_rows", "n_cols",
        "n_leads", "calibration_detected", "n_pulses", "leads_with_signal",
        "median_ptp_mv", "reasons", "elapsed_ms",
    ]

    status_counter = Counter()
    reason_counter = Counter()
    calib_ok = 0
    leads_sum = 0
    leads_signal_sum = 0
    errors = 0
    times = []

    kwargs = {}
    if args.black_thresh is not None:
        kwargs["black_thresh"] = args.black_thresh

    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()

        for i, img in enumerate(sample, 1):
            t0 = time.perf_counter()
            try:
                result = process_one(
                    img, output_dir=out_path.parent,
                    save_csv=False, save_viz=False, verbose=False, **kwargs,
                )
                # process_one no devuelve image_shape; lo tomamos del grid si hace falta
                q = score_extraction(result)
                elapsed = (time.perf_counter() - t0) * 1000
                times.append(elapsed)

                status_counter[q.status] += 1
                reason_counter.update(q.reasons)
                calib_ok += int(q.calibration_detected)
                leads_sum += q.n_leads
                leads_signal_sum += q.leads_with_signal

                writer.writerow({
                    "file": img.name,
                    "label": label_from_filename(img),
                    "status": q.status,
                    "grid_detected": q.grid_detected,
                    "n_rows": q.n_rows,
                    "n_cols": q.n_cols,
                    "n_leads": q.n_leads,
                    "calibration_detected": q.calibration_detected,
                    "n_pulses": q.n_pulses,
                    "leads_with_signal": q.leads_with_signal,
                    "median_ptp_mv": q.median_ptp_mv,
                    "reasons": ";".join(q.reasons),
                    "elapsed_ms": round(elapsed, 1),
                })
            except Exception as exc:  # noqa: BLE001
                errors += 1
                status_counter["error"] += 1
                reason_counter[f"exception:{type(exc).__name__}"] += 1
                writer.writerow({
                    "file": img.name,
                    "label": label_from_filename(img),
                    "status": "error",
                    "reasons": f"exception:{type(exc).__name__}",
                })

            if i % 25 == 0 or i == len(sample):
                print(f"  {i}/{len(sample)}  "
                      f"ok={status_counter['ok']} "
                      f"partial={status_counter['partial']} "
                      f"failed={status_counter['failed']} "
                      f"error={status_counter['error']}")

    # ---------------- Resumen ----------------
    n = len(sample)
    print("\n" + "=" * 60)
    print("RESUMEN DE VALIDACION")
    print("=" * 60)
    for st in ("ok", "partial", "failed", "error"):
        c = status_counter.get(st, 0)
        print(f"  {st:8s}: {c:>5}  ({100*c/n:5.1f}%)")
    print("-" * 60)
    ok_partial = status_counter.get("ok", 0) + status_counter.get("partial", 0)
    print(f"  Extraccion utilizable (ok+partial): {100*ok_partial/n:.1f}%")
    print(f"  Calibracion detectada (pulso real): {100*calib_ok/n:.1f}%")
    print(f"  Derivaciones detectadas (prom):     {leads_sum/n:.1f} / {13}")
    print(f"  Derivaciones con senal (prom):      {leads_signal_sum/n:.1f}")
    if times:
        times_sorted = sorted(times)
        p50 = times_sorted[len(times_sorted)//2]
        p95 = times_sorted[int(len(times_sorted)*0.95)-1]
        print(f"  Tiempo/imagen: p50={p50:.0f} ms  p95={p95:.0f} ms")
    print("-" * 60)
    print("  Razones de fallo mas comunes:")
    for reason, count in reason_counter.most_common(10):
        print(f"    {reason:28s}: {count}")
    print("=" * 60)
    print(f"\nReporte detallado -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
