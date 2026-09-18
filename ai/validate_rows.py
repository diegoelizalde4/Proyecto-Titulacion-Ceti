"""
Verifica la capa 3b (filas por trazos) sobre el dataset de entrenamiento.

La correccion solo debe activarse cuando cap3 se equivoca de fila. En el dataset
limpio cap3 acierta, asi que la correccion no deberia activarse en ninguna imagen:
si lo hiciera, cambiarian las caracteristicas con las que se entreno el modelo.

    python validate_rows.py --dataset data --limit 0
"""
from __future__ import annotations

import argparse
from pathlib import Path

from ecg_layered_analyzer import (
    BLACK_THRESHOLD, SUPPORTED_EXTS, cap1_load_image, cap2_detect_grid_box,
    cap3_detect_baselines, refine_rows_with_traces,
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", type=Path, default=Path("data"))
    ap.add_argument("--limit", type=int, default=0, help="0 = todas")
    args = ap.parse_args()

    imgs = sorted(p for p in args.dataset.rglob("*") if p.suffix.lower() in SUPPORTED_EXTS
                  and "web_ecg" not in p.parts and "legacy" not in p.parts)
    if args.limit:
        imgs = imgs[: args.limit]
    activadas, sin_filas = [], 0
    for i, p in enumerate(imgs, 1):
        rgb, gray = cap1_load_image(p)
        box = cap2_detect_grid_box(rgb, gray, BLACK_THRESHOLD)
        base = cap3_detect_baselines(gray, box, BLACK_THRESHOLD, expected=4)
        _, nuevas, corregido = refine_rows_with_traces(gray, box, base, 4, BLACK_THRESHOLD)
        if corregido:
            activadas.append((p, base, nuevas))
        if i % 100 == 0:
            print(f"{i}/{len(imgs)} revisadas, correcciones: {len(activadas)}", flush=True)
    print(f"\nImagenes: {len(imgs)} · correcciones activadas: {len(activadas)}")
    for p, a, b in activadas[:20]:
        print(f"  {p.relative_to(args.dataset)}: cap3={a} trazos={b}")


if __name__ == "__main__":
    main()
