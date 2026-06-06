"""
ECG Signal Inference (modulo de servicio)
==========================================
Modulo para usar en Azure ML / FastAPI / Flask / cualquier backend: toma UNA
imagen de ECG (cualquier formato, tamano, fondo blanco/rosa, foto torcida,
con sombras) y devuelve la senal electrica detectada de cada derivacion como
un DataFrame normalizado, listo para enviar al modelo de ML.

A diferencia de los scripts antiguos, este modulo:
  - NO depende del color rosa del grid (funciona con fondo blanco tambien).
  - NO devuelve coordenadas de pixeles (devuelve senal 1D normalizada).
  - Es invariante al tamano y formato de la imagen.

USO COMO MODULO PYTHON
----------------------
    # En el endpoint de tu servicio:
    from ecg_signal_inference import process_ecg_image

    result = process_ecg_image("/tmp/uploaded.jpg")
    # result['dataframe']  -> pandas.DataFrame listo para enviar al modelo
    # result['leads']      -> lista de derivaciones detectadas
    # result['n_rows']     -> 4, 5, 6 segun el ECG

    # Si el modelo espera un array 2D (n_leads, n_samples):
    import numpy as np
    matrix = np.stack([result['signals'][lead] for lead in result['leads']])
    prediction = mi_modelo.predict(matrix.reshape(1, *matrix.shape))

USO COMO CLI
------------
    python ecg_signal_inference.py imagen.jpg
    python ecg_signal_inference.py imagen.jpg --output salida.csv
    python ecg_signal_inference.py imagen.jpg --save-viz
        # genera 2 imagenes:
        #   <name>_overlay.jpg    (verifica deteccion de las 12 derivaciones)
        #   <name>_waveforms.jpg  (verifica las senales 1D extraidas)

CSV de salida (mismo formato que el dataset, sin la columna 'label')
--------------------------------------------------------------------
    derivacion, sample_idx, t_norm, y_norm
    I, 0, 0.000000, 0.052
    I, 1, 0.002000, 0.041
    ...
    Extra(II), 499, 1.000000, -0.012

Requisitos: numpy, opencv-python, Pillow
            (pandas opcional, matplotlib opcional para waveforms)
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

# Importamos el pipeline de procesamiento (debe estar en el mismo directorio
# o en el PYTHONPATH al desplegar)
from ecg_pipeline import (
    extract_ecg,
    signals_to_rows,
    render_overlay_visualization,
    render_waveforms_grid,
    N_SAMPLES_DEFAULT,
)


# =============================================================================
# API PRINCIPAL (la funcion que se importa desde un servicio)
# =============================================================================

def process_ecg_image(image_path, n_samples=N_SAMPLES_DEFAULT,
                      return_dataframe=True, save_viz_dir=None):
    """
    Procesa una imagen de ECG y devuelve la senal electrica detectada.

    Parametros
    ----------
    image_path : str | Path
        Ruta a la imagen (.jpg, .png, .bmp, etc.).
    n_samples : int
        Numero de muestras por derivacion (default 500). Es el tamano fijo de
        la senal de salida, independiente del tamano de la imagen.
    return_dataframe : bool
        Si True (default), incluye un pandas.DataFrame en la respuesta.
        Si False, solo devuelve los arrays.
    save_viz_dir : Path | str | None
        Si se especifica, guarda en ese directorio dos imagenes de
        verificacion (overlay + waveforms) para que el cliente pueda revisar.

    Returns
    -------
    dict con las claves:
        'leads'      : list[str], derivaciones detectadas en orden
        'signals'    : dict {lead -> np.array(n_samples)}, senales 1D normalizadas
        'cells'      : dict {lead -> (x0,y0,x1,y1)}, bbox de cada derivacion
        'n_rows'     : int, numero de filas detectadas
        'n_samples'  : int, longitud de cada senal
        'dataframe'  : pandas.DataFrame con columnas
                       ['derivacion','sample_idx','t_norm','y_norm']
                       (solo si return_dataframe=True)
        'image_path' : str, ruta de la imagen procesada
        'diagnostics': dict con info del pipeline (was_warped, etc.)
    """
    image_path = Path(image_path)
    if not image_path.exists():
        raise FileNotFoundError(f"No existe: {image_path}")

    result = extract_ecg(image_path, n_samples=n_samples, verbose=False)

    leads_ordered = list(result.cells.keys())
    response = {
        "image_path": str(image_path),
        "leads": leads_ordered,
        "signals": dict(result.signals),
        "cells": dict(result.cells),
        "n_rows": result.n_rows,
        "n_samples": result.n_samples,
        "diagnostics": dict(result.diagnostics),
    }

    if return_dataframe:
        try:
            import pandas as pd
            rows = signals_to_rows(result, label=None)
            response["dataframe"] = pd.DataFrame(rows)
        except ImportError:
            response["dataframe"] = signals_to_rows(result, label=None)

    # Visualizaciones opcionales
    if save_viz_dir is not None:
        viz_dir = Path(save_viz_dir)
        viz_dir.mkdir(parents=True, exist_ok=True)
        stem = image_path.stem
        viz1 = viz_dir / f"{stem}_overlay.jpg"
        viz2 = viz_dir / f"{stem}_waveforms.jpg"
        render_overlay_visualization(result, viz1)
        render_waveforms_grid(result, viz2)
        response["overlay_path"]   = str(viz1)
        response["waveforms_path"] = str(viz2)

    return response


# =============================================================================
# Helpers para guardar a disco
# =============================================================================

def save_signals_csv(response, output_path):
    """
    Guarda el resultado de process_ecg_image en CSV (sin label de enfermedad).
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if "dataframe" in response:
        try:
            import pandas as pd
            if isinstance(response["dataframe"], pd.DataFrame):
                response["dataframe"].to_csv(output_path, index=False)
                return len(response["dataframe"])
        except ImportError:
            pass

    # Fallback: regenerar las filas
    leads = response["leads"]
    signals = response["signals"]
    rows = []
    for lead in leads:
        ys = signals.get(lead, [])
        for i, y in enumerate(ys):
            t_norm = i / max(len(ys) - 1, 1)
            rows.append({
                "derivacion": lead, "sample_idx": i,
                "t_norm": round(float(t_norm), 6),
                "y_norm": round(float(y), 6),
            })

    if not rows:
        return 0

    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["derivacion", "sample_idx", "t_norm", "y_norm"]
        )
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


# =============================================================================
# CLI
# =============================================================================

def build_argparser():
    p = argparse.ArgumentParser(
        description="ECG Signal Inference (modulo de servicio).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("image", type=str, help="Ruta a la imagen ECG.")
    p.add_argument("--output", "-o", type=str, default=None,
                   help="CSV de salida (default: <image>_signals.csv).")
    p.add_argument("--n-samples", type=int, default=N_SAMPLES_DEFAULT,
                   help=f"Muestras por derivacion (default {N_SAMPLES_DEFAULT}).")
    p.add_argument("--save-viz", action="store_true",
                   help="Generar 2 imagenes de verificacion (overlay + waveforms).")
    p.add_argument("--quiet", action="store_true",
                   help="No imprimir progreso.")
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

    if not args.quiet:
        print(f"Procesando: {image_path}")

    viz_dir = out_csv.parent if args.save_viz else None
    response = process_ecg_image(
        image_path,
        n_samples=args.n_samples,
        return_dataframe=False,         # no requerimos pandas
        save_viz_dir=viz_dir,
    )

    n = save_signals_csv(response, out_csv)
    if not args.quiet:
        print(f"\n=== RESULTADO ===")
        print(f"  Derivaciones detectadas: {len(response['leads'])} -> {response['leads']}")
        print(f"  Filas (n_samples x derivaciones): {n:,}")
        print(f"  CSV: {out_csv}")
        if args.save_viz:
            print(f"  Overlay:    {response['overlay_path']}")
            print(f"  Waveforms:  {response['waveforms_path']}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
