"""
ECG Dataset Builder
===================

Construye un dataset SUPERVISADO a partir de las carpetas clasificadas de ECG
(Normal, MI, HB, PMI, etc.).

ARQUITECTURA:
  - Usa el `ecg_layered_analyzer.py` ORIGINAL (sin modificaciones) para
    detectar el cuadriculado, las baselines, las columnas y los pixeles
    oscuros de cada derivacion.
  - Usa las capas G1-G4 de `ecg_inference.py` para convertir esos pixeles a
    una representacion 1D normalizada y un grafo invariante al tamano.

A diferencia de los CSV antiguos que guardaban coordenadas en pixeles, el
CSV generado por este script tiene una representacion COMPARABLE entre
imagenes de cualquier tamano:

    derivacion, sample_idx, t_norm, y_norm, label
    I, 0, 0.000000, 0.052, Normal
    I, 1, 0.002004, 0.041, Normal
    ...

Cada imagen produce 13 derivaciones x 500 muestras = 6500 filas FIJAS.
El label se extrae automaticamente del prefijo del filename:
  Normal(1).jpg -> "Normal"
  MI(45).jpg    -> "MI"
  HB(10).jpg    -> "HB"
  PMI(15).jpg   -> "PMI"

USO TIPICO:

    # Procesar todo el dataset clasificado:
    python ecg_dataset_builder.py --dataset "ecg data new version" \\
                                  --output-dir dataset_v3

    # Solo una subcarpeta:
    python ecg_dataset_builder.py --folder normal_ecg_images --label Normal

    # Una sola imagen (debug):
    python ecg_dataset_builder.py --image "Normal(1).jpg" --save-viz

    # Activar pre-procesamiento (N1+N2+N3) para imagenes con sesgos / fotos:
    python ecg_dataset_builder.py --dataset ... --preprocess

VISUALIZACIONES (--save-viz)
----------------------------
Por cada imagen procesada se crean 2 archivos en `<output_dir>/visualizations/`:

  - <name>_overlay.jpg    : muestra los bboxes detectados sobre la imagen.
                             Verifica que las 12 derivaciones se identificaron
                             en el lugar correcto.
  - <name>_waveforms.jpg  : grid 4x3 con un subplot por derivacion mostrando
                             la senal 1D extraida y normalizada. Verifica que
                             el contenido capturado es coherente.

DEPENDENCIAS:
    pip install numpy opencv-python Pillow
    pip install pandas matplotlib   # opcionales
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

# Importamos del modulo de inferencia (que a su vez importa del analyzer)
from ecg_inference import (
    process_ecg_for_inference,
    signals_to_rows,
    render_overlay,
    render_waveforms,
    N_SAMPLES_DEFAULT,
)

SUPPORTED_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff")


# =============================================================================
# UTILIDADES
# =============================================================================

def label_from_filename(path) -> str:
    """
    Extrae el prefijo del nombre del archivo:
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


def write_rows(rows, csv_path, append=False):
    """Escribe filas (list[dict]) al CSV. Devuelve cuantas filas escribio."""
    csv_path = Path(csv_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return 0
    fieldnames = list(rows[0].keys())
    write_header = not (append and csv_path.exists())
    mode = "a" if append and csv_path.exists() else "w"
    with open(csv_path, mode, newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        writer.writerows(rows)
    return len(rows)


# =============================================================================
# PROCESAMIENTO POR IMAGEN
# =============================================================================

def process_one_image(image_path, label, csv_path, viz_dir=None,
                       n_samples=N_SAMPLES_DEFAULT, do_preprocess=False,
                       extra_lead=None, verbose=False):
    """
    Procesa UNA imagen: corre analyzer + capas G1-G4, anade al CSV consolidado
    (modo append), opcionalmente genera visualizaciones de verificacion.
    """
    response = process_ecg_for_inference(
        image_path,
        n_samples=n_samples,
        do_preprocess=do_preprocess,
        save_viz_dir=viz_dir,            # genera ambas viz si no es None
        extra_lead_override=extra_lead,
        verbose=verbose,
    )

    rows = signals_to_rows(
        response["signals"], response["leads"],
        label=label,
    )
    n = write_rows(rows, csv_path, append=True)
    return n, len(response["leads"]), response.get("extra_label")


# =============================================================================
# PROCESAMIENTO POR CARPETA
# =============================================================================

def process_folder(folder, label, csv_path, viz_dir=None,
                    n_samples=N_SAMPLES_DEFAULT, do_preprocess=False,
                    limit=None, reset_csv=True):
    """
    Procesa todas las imagenes en una carpeta. Si label es None, se extrae
    de cada filename.
    """
    folder = Path(folder)
    images = sorted([p for p in iter_images(folder)
                     if not p.name.startswith(".")])
    if limit:
        images = images[:limit]

    if not images:
        print(f"[!] Sin imagenes en {folder}")
        return 0

    if reset_csv and Path(csv_path).exists():
        try:
            Path(csv_path).unlink()
        except (PermissionError, OSError):
            with open(csv_path, "w") as _f:
                pass

    print(f"\nProcesando {len(images)} imagenes de: {folder}")
    print(f"Label: {label if label else '(auto desde filename)'}")
    print(f"CSV consolidado: {csv_path}")
    if viz_dir:
        print(f"Visualizaciones: {viz_dir}")

    total_rows = 0
    failed = 0
    for i, img in enumerate(images, 1):
        try:
            lbl = label if label is not None else label_from_filename(img)
            n, n_leads, extra = process_one_image(
                img, lbl, csv_path,
                viz_dir=viz_dir, n_samples=n_samples,
                do_preprocess=do_preprocess, verbose=False,
            )
            total_rows += n
            print(f"  [{i:>4}/{len(images)}] {img.name:35s} -> "
                  f"{n_leads:>2} leads, {n:>5,} filas, label={lbl}, extra={extra}")
        except Exception as e:
            failed += 1
            print(f"  [{i:>4}/{len(images)}] {img.name:35s} -> ERROR: {e}")

    print(f"\nTotal filas: {total_rows:,}")
    print(f"Procesadas: {len(images) - failed} | Errores: {failed}")
    return total_rows


def process_dataset(dataset_dir, output_dir, save_viz=False,
                     n_samples=N_SAMPLES_DEFAULT, limit_per_class=None,
                     csv_name="ecg_dataset_signals.csv",
                     do_preprocess=False):
    """
    Procesa un dataset completo (carpeta con subcarpetas, una por clase).
    Genera UN solo CSV consolidado con todas las senales etiquetadas.
    """
    dataset_dir = Path(dataset_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    subfolders = [p for p in dataset_dir.iterdir() if p.is_dir()]
    if not subfolders:
        subfolders = [dataset_dir]

    csv_path = output_dir / csv_name
    if csv_path.exists():
        try:
            csv_path.unlink()
        except (PermissionError, OSError):
            with open(csv_path, "w") as _f:
                pass

    viz_dir = output_dir / "visualizations" if save_viz else None

    grand_total = 0
    for sub in subfolders:
        print(f"\n{'='*70}\n>>> Subcarpeta: {sub.name}\n{'='*70}")
        n = process_folder(
            sub, label=None,
            csv_path=csv_path,
            viz_dir=viz_dir,
            n_samples=n_samples,
            do_preprocess=do_preprocess,
            limit=limit_per_class,
            reset_csv=False,            # append al csv consolidado
        )
        grand_total += n

    print(f"\n{'='*70}")
    print(f"TOTAL filas en dataset: {grand_total:,}")
    print(f"CSV final: {csv_path}")
    if viz_dir:
        print(f"Visualizaciones: {viz_dir}")


# =============================================================================
# CLI
# =============================================================================

def build_argparser():
    p = argparse.ArgumentParser(
        description="ECG Dataset Builder (analyzer + grafo).",
    )
    p.add_argument("--image", type=str, help="Procesar una sola imagen.")
    p.add_argument("--folder", type=str,
                   help="Procesar una carpeta de imagenes.")
    p.add_argument("--dataset", type=str,
                   help="Procesar dataset (carpeta con subcarpetas).")
    p.add_argument("--label", type=str, default=None,
                   help="Etiqueta manual (si se omite, se extrae del filename).")
    p.add_argument("--output-dir", type=str, default="ecg_dataset_v3",
                   help="Carpeta de salida (default: ecg_dataset_v3).")
    p.add_argument("--csv-name", type=str, default="ecg_dataset_signals.csv",
                   help="Nombre del CSV consolidado.")
    p.add_argument("--n-samples", type=int, default=N_SAMPLES_DEFAULT,
                   help=f"Muestras por derivacion (default {N_SAMPLES_DEFAULT}).")
    p.add_argument("--save-viz", action="store_true",
                   help="Generar 2 imagenes de verificacion por archivo (overlay + waveforms).")
    p.add_argument("--preprocess", action="store_true",
                   help="Aplicar capas N1+N2+N3 (util para fotos sucias). "
                        "Desactivado por default porque el dataset clasificado ya esta limpio.")
    p.add_argument("--limit", type=int, default=None,
                   help="Limitar imagenes por clase (debug).")
    return p


def main(argv=None):
    args = build_argparser().parse_args(argv)

    if not (args.image or args.folder or args.dataset):
        print("Error: especifica --image, --folder o --dataset")
        return 2

    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Carpeta de salida: {output_dir}")
    print(f"Pre-procesamiento: {'ON' if args.preprocess else 'OFF'}")

    if args.image:
        img = Path(args.image)
        if not img.exists():
            print(f"[ERROR] No existe: {img}", file=sys.stderr)
            return 1
        lbl = args.label if args.label else label_from_filename(img)
        csv_path = output_dir / args.csv_name
        if csv_path.exists():
            csv_path.unlink()
        viz_dir = output_dir / "visualizations" if args.save_viz else None
        n, n_leads, extra = process_one_image(
            img, lbl, csv_path,
            viz_dir=viz_dir, n_samples=args.n_samples,
            do_preprocess=args.preprocess, verbose=True,
        )
        print(f"\n=== RESULTADO ===")
        print(f"  Derivaciones: {n_leads}")
        print(f"  Extra:        {extra}")
        print(f"  Filas en CSV: {n:,}")
        print(f"  CSV:          {csv_path}")
        if viz_dir:
            print(f"  Overlay:      {viz_dir}/{img.stem}_overlay.jpg")
            print(f"  Waveforms:    {viz_dir}/{img.stem}_waveforms.jpg")
        return 0

    if args.folder:
        folder = Path(args.folder)
        if not folder.exists():
            print(f"[ERROR] No existe: {folder}", file=sys.stderr)
            return 1
        csv_path = output_dir / args.csv_name
        viz_dir = output_dir / "visualizations" if args.save_viz else None
        process_folder(
            folder, args.label, csv_path,
            viz_dir=viz_dir, n_samples=args.n_samples,
            do_preprocess=args.preprocess,
            limit=args.limit, reset_csv=True,
        )
        print(f"\n=== ARCHIVOS GENERADOS ===")
        print(f"  CSV:             {csv_path}")
        if viz_dir:
            print(f"  Visualizaciones: {viz_dir}")
        return 0

    if args.dataset:
        ds = Path(args.dataset)
        if not ds.exists():
            print(f"[ERROR] No existe: {ds}", file=sys.stderr)
            return 1
        process_dataset(
            ds, output_dir,
            save_viz=args.save_viz,
            n_samples=args.n_samples,
            limit_per_class=args.limit,
            csv_name=args.csv_name,
            do_preprocess=args.preprocess,
        )
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
