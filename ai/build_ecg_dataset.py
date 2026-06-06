"""
ECG Dataset Builder
===================

Procesa todas las imagenes clasificadas del dataset y genera un CSV
consolidado con la senal de cada derivacion en UNIDADES FISICAS
(segundos y milivoltios), listo para entrenar modelos de Machine Learning.

ENTRADA:
  Carpeta con subcarpetas clasificadas, ej:
    ecg_data_new_version/
      normal_ecg_images/      Normal(1).jpg, Normal(2).jpg, ...
      myocardial_infarction/  MI(1).jpg, MI(2).jpg, ...
      abnormal_heartbeat/     HB(1).jpg, HB(2).jpg, ...
      post_mi_history/        PMI(1).jpg, PMI(2).jpg, ...

  El label se extrae automaticamente del prefijo del archivo.

SALIDA:
  Un CSV consolidado con columnas:
    derivacion, sample_idx, t_seg, voltage_mV, label, image

  Cada imagen produce 13 derivaciones x 500 muestras = 6500 filas FIJAS,
  comparable entre cualquier imagen.

USO:
    python build_ecg_dataset.py --dataset "ecg data new version" \\
                                --output-dir dataset_v3

    # Solo unas pocas imagenes por clase (debug):
    python build_ecg_dataset.py --dataset ... --limit 5

    # Generar tambien visualizaciones de muestra:
    python build_ecg_dataset.py --dataset ... --save-viz --limit 3

DEPENDENCIAS:
    pip install numpy opencv-python Pillow matplotlib

Este script depende de:
    ecg_layered_analyzer.py  (deteccion del cuadriculado)
    ecg_physical.py          (deteccion del pulso + escala fisica)
    process_single_ecg.py    (pipeline por imagen + visualizaciones)
"""

from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

# Reusar el pipeline de procesamiento de una imagen
from process_single_ecg import process_one, N_SAMPLES_DEFAULT

from ecg_layered_analyzer import BLACK_THRESHOLD


SUPPORTED_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff")


# =============================================================================
# UTILIDADES
# =============================================================================

def label_from_filename(path) -> str:
    """
    Normal(1).jpg     -> "Normal"
    MI(45).jpg        -> "MI"
    HB(10).jpg        -> "HB"
    PMI(15).jpg       -> "PMI"
    """
    stem = Path(path).stem
    for sep in ("(", " ", "_", "-"):
        if sep in stem:
            stem = stem.split(sep)[0]
            break
    return stem.strip() or "unknown"


def iter_images(folder):
    folder = Path(folder)
    for ext in SUPPORTED_EXTS:
        yield from folder.rglob(f"*{ext}")


# =============================================================================
# PROCESAMIENTO POR IMAGEN (anade al CSV consolidado)
# =============================================================================

def process_image_to_csv(image_path, label, csv_writer, scale_csv_writer=None,
                          n_samples=N_SAMPLES_DEFAULT, viz_dir=None,
                          black_thresh=BLACK_THRESHOLD):
    """
    Procesa UNA imagen y escribe sus filas al csv_writer ya abierto.
    Si scale_csv_writer se da, registra tambien la escala fisica detectada.
    Si viz_dir se da, guarda visualizaciones (overlay+calibration+waveforms).
    Devuelve (n_filas_escritas, scale_dict, extra_label).
    """
    save_viz = viz_dir is not None
    result = process_one(
        image_path,
        output_dir=viz_dir if save_viz else "/tmp/ecg_unused",
        n_samples=n_samples,
        black_thresh=black_thresh,
        label=label,
        save_csv=False,             # no escribimos CSV individual; usamos el consolidado
        save_viz=save_viz,
        verbose=False,
    )

    image_name = Path(image_path).name
    n_rows = 0
    for lead, rows in result["signals"].items():
        for r in rows:
            csv_writer.writerow({
                "derivacion": lead,
                "sample_idx": r["sample_idx"],
                "t_seg":      round(r["t_seg"], 6),
                "voltage_mV": round(r["voltage_mV"], 6),
                "x_px":       r["x_px"],
                "y_px":       r["y_px"],
                "label":      label,
                "image":      image_name,
            })
            n_rows += 1

    if scale_csv_writer is not None:
        s = result["scale"]
        scale_csv_writer.writerow({
            "image":           image_name,
            "label":           label,
            "n_pulses":        s["n_pulses"],
            "pulse_height_px": s["pulse_height_px"],
            "pulse_width_px":  s["pulse_width_px"],
            "px_per_mm_y":     round(s["px_per_mm_y"], 4),
            "px_per_mm_x":     round(s["px_per_mm_x"], 4),
            "sec_per_px":      round(s["sec_per_px"], 8),
            "mv_per_px":       round(s["mv_per_px"], 8),
            "fallback":        s.get("fallback", False),
            "extra_label":     result["extra_label"],
        })

    return n_rows, result["scale"], result["extra_label"]


# =============================================================================
# PROCESAMIENTO POR CARPETA / DATASET
# =============================================================================

def process_folder(folder, label, csv_writer, scale_writer=None,
                    n_samples=N_SAMPLES_DEFAULT, limit=None,
                    viz_dir=None, viz_n_samples_per_class=3,
                    black_thresh=BLACK_THRESHOLD):
    """
    Procesa todas las imagenes en una carpeta. Si label es None, se extrae
    de cada filename.
    Si viz_dir se da, solo guarda viz para las primeras viz_n_samples_per_class
    imagenes (no para todas, seria demasiado).
    """
    folder = Path(folder)
    images = sorted([p for p in iter_images(folder)
                     if not p.name.startswith(".")])
    if limit:
        images = images[:limit]

    if not images:
        print(f"[!] Sin imagenes en {folder}")
        return 0

    print(f"\nCarpeta: {folder.name}")
    print(f"Imagenes: {len(images)}")

    total_rows = 0
    failed = 0
    n_with_pulse = 0
    n_fallback = 0
    start = time.time()

    for i, img_path in enumerate(images, 1):
        try:
            lbl = label if label is not None else label_from_filename(img_path)
            # Solo guardar viz para las primeras N imagenes
            this_viz_dir = viz_dir if (viz_dir and i <= viz_n_samples_per_class) else None
            n, scale, extra = process_image_to_csv(
                img_path, lbl, csv_writer, scale_writer,
                n_samples=n_samples, viz_dir=this_viz_dir,
                black_thresh=black_thresh,
            )
            total_rows += n
            if scale.get("fallback"):
                n_fallback += 1
                pulse_str = "FALLBACK"
            else:
                n_with_pulse += 1
                pulse_str = f"pulso {scale['pulse_height_px']:.0f}x{scale['pulse_width_px']:.0f}px"
            if i % 50 == 0 or i == len(images):
                elapsed = time.time() - start
                rate = i / elapsed if elapsed > 0 else 0
                print(f"  [{i:>4}/{len(images)}] {img_path.name:30s} -> "
                      f"{n:>5}f, {extra}, {pulse_str} ({rate:.1f} img/s)")
        except Exception as e:
            failed += 1
            print(f"  [{i:>4}/{len(images)}] {img_path.name:30s} -> ERROR: {e}")

    elapsed = time.time() - start
    print(f"\n  Filas escritas:      {total_rows:,}")
    print(f"  Procesadas:          {len(images) - failed}")
    print(f"  Errores:             {failed}")
    print(f"  Con pulso detectado: {n_with_pulse}")
    print(f"  Con fallback:        {n_fallback}")
    print(f"  Tiempo:              {elapsed:.1f}s ({len(images)/max(elapsed,1):.1f} img/s)")

    return total_rows


def process_dataset(dataset_dir, output_dir, save_viz=False,
                     n_samples=N_SAMPLES_DEFAULT, limit_per_class=None,
                     csv_name="ecg_dataset_physical.csv",
                     scale_csv_name="ecg_dataset_scale.csv",
                     black_thresh=BLACK_THRESHOLD):
    """
    Procesa el dataset completo (carpeta con subcarpetas) y escribe DOS CSV:
      - csv_name:         senales completas (derivacion, sample_idx, t_seg, mV, label, image)
      - scale_csv_name:   escala fisica detectada por imagen (auditoria)
    """
    dataset_dir = Path(dataset_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    subfolders = [p for p in dataset_dir.iterdir() if p.is_dir()]
    if not subfolders:
        subfolders = [dataset_dir]

    csv_path = output_dir / csv_name
    scale_csv_path = output_dir / scale_csv_name
    viz_dir = (output_dir / "visualizations") if save_viz else None
    if viz_dir:
        viz_dir.mkdir(parents=True, exist_ok=True)

    print(f"{'='*70}")
    print(f"Carpeta de salida: {output_dir}")
    print(f"CSV principal:     {csv_path}")
    print(f"CSV escala:        {scale_csv_path}")
    if viz_dir:
        print(f"Visualizaciones:   {viz_dir} (3 muestras por clase)")
    print(f"Muestras x deriv:  {n_samples}")
    print(f"{'='*70}")

    grand_total = 0
    csv_fields = ["derivacion", "sample_idx", "t_seg", "voltage_mV",
                  "x_px", "y_px", "label", "image"]
    scale_fields = ["image", "label", "n_pulses",
                    "pulse_height_px", "pulse_width_px",
                    "px_per_mm_y", "px_per_mm_x",
                    "sec_per_px", "mv_per_px",
                    "fallback", "extra_label"]

    with open(csv_path, "w", newline="") as f, \
         open(scale_csv_path, "w", newline="") as f_scale:
        writer = csv.DictWriter(f, fieldnames=csv_fields)
        writer.writeheader()
        scale_writer = csv.DictWriter(f_scale, fieldnames=scale_fields)
        scale_writer.writeheader()

        for sub in subfolders:
            print(f"\n{'='*70}\n>>> Subcarpeta: {sub.name}\n{'='*70}")
            n = process_folder(
                sub, label=None,
                csv_writer=writer,
                scale_writer=scale_writer,
                n_samples=n_samples,
                limit=limit_per_class,
                viz_dir=viz_dir,
                black_thresh=black_thresh,
            )
            grand_total += n

    print(f"\n{'='*70}")
    print(f"DATASET COMPLETO")
    print(f"  Filas totales:  {grand_total:,}")
    print(f"  CSV:            {csv_path}")
    print(f"  CSV escala:     {scale_csv_path}")
    if viz_dir:
        print(f"  Visualizaciones: {viz_dir}")
    print(f"{'='*70}")


# =============================================================================
# CLI
# =============================================================================

def build_argparser():
    p = argparse.ArgumentParser(
        description="Genera dataset supervisado con senales ECG en mV/segundos.",
    )
    p.add_argument("--dataset", type=str, required=False,
                   help="Carpeta del dataset (con subcarpetas clasificadas).")
    p.add_argument("--folder", type=str, required=False,
                   help="Una sola carpeta (alternativa a --dataset).")
    p.add_argument("--output-dir", type=str, default="ecg_dataset_v3",
                   help="Carpeta de salida (default: ecg_dataset_v3).")
    p.add_argument("--csv-name", type=str, default="ecg_dataset_physical.csv",
                   help="Nombre del CSV principal.")
    p.add_argument("--n-samples", type=int, default=N_SAMPLES_DEFAULT,
                   help=f"Muestras por derivacion (default {N_SAMPLES_DEFAULT}).")
    p.add_argument("--save-viz", action="store_true",
                   help="Generar visualizaciones para 3 muestras por clase.")
    p.add_argument("--limit", type=int, default=None,
                   help="Limitar imagenes por clase (debug).")
    p.add_argument("--threshold", type=int, default=BLACK_THRESHOLD,
                   help=f"Umbral de pixeles oscuros (default {BLACK_THRESHOLD}).")
    return p


def main(argv=None):
    args = build_argparser().parse_args(argv)

    if not (args.dataset or args.folder):
        print("Error: especifica --dataset o --folder")
        return 2

    if args.dataset:
        ds = Path(args.dataset)
        if not ds.exists():
            print(f"[ERROR] No existe: {ds}", file=sys.stderr)
            return 1
        process_dataset(
            ds, Path(args.output_dir),
            save_viz=args.save_viz,
            n_samples=args.n_samples,
            limit_per_class=args.limit,
            csv_name=args.csv_name,
            black_thresh=args.threshold,
        )

    elif args.folder:
        folder = Path(args.folder)
        if not folder.exists():
            print(f"[ERROR] No existe: {folder}", file=sys.stderr)
            return 1
        # Tratar como dataset con una sola subcarpeta
        process_dataset(
            folder.parent, Path(args.output_dir),
            save_viz=args.save_viz,
            n_samples=args.n_samples,
            limit_per_class=args.limit,
            csv_name=args.csv_name,
            black_thresh=args.threshold,
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
