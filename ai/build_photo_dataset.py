"""
build_photo_dataset.py — Senales del dataset leidas con el lector de fotos.

Por que existe
--------------
Desde la version 1.2.0 del modelo, TODA imagen (foto de celular o imagen del
dataset) se lee con `ecg_photo.read_photo`. Para que el modelo vea en el
entrenamiento lo mismo que vera al predecir, el dataset se vuelve a leer con ese
mismo lector y se entrena sobre esas senales (en septiembre ya se encontro un
desfase entre lo que el modelo vio al entrenar y lo que recibia en servicio).

Salida: el mismo CSV largo que build_ecg_dataset.py
    derivacion, sample_idx, t_seg, voltage_mV, label, image
mas un CSV con las imagenes que el lector no pudo leer y por que.

USO:
    python build_photo_dataset.py --dataset "data/ecg_data_new_version/ecg data new version" \
                                  --output-dir outputs/dataset_v5 --workers 4
    python build_photo_dataset.py ... --limit 5         # prueba rapida
"""

from __future__ import annotations

import argparse
import csv
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

IMG_EXTS = {".jpg", ".jpeg", ".png"}


def label_from_filename(path: Path) -> str:
    """'MI(12).jpg' -> 'MI'; 'Normal(3).jpg' -> 'Normal'."""
    return path.stem.split("(")[0].strip()


def read_one(path: str) -> tuple[str, str, dict | None, str]:
    """Lee una imagen. Devuelve (ruta, formato, senales | None, motivo)."""
    import cv2

    import ecg_photo as ep

    bgr = cv2.imread(path, cv2.IMREAD_COLOR)
    if bgr is None:
        return path, "", None, "no se pudo abrir"
    r = ep.read_photo(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    if not r.ok:
        return path, "", None, f"{r.reason}: {r.detail}"
    return path, f"{r.layout}+{r.rhythm_rows}", ep.to_model_signals(r), ""


def main() -> None:
    ap = argparse.ArgumentParser(description="Lee el dataset con ecg_photo y guarda las senales.")
    ap.add_argument("--dataset", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, default=Path("outputs/dataset_v5"))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=None, help="max. imagenes por clase")
    a = ap.parse_args()

    images = []
    for folder in sorted(p for p in a.dataset.iterdir() if p.is_dir()):
        files = sorted(p for p in folder.iterdir() if p.suffix.lower() in IMG_EXTS)
        images += files[:a.limit] if a.limit else files
    a.output_dir.mkdir(parents=True, exist_ok=True)
    out_csv = a.output_dir / "ecg_dataset_physical.csv"
    fail_csv = a.output_dir / "no_leidas.csv"
    print(f"{len(images)} imagenes, {a.workers} procesos")

    t0 = time.time()
    done = ok = 0
    formats: dict[str, int] = {}
    with open(out_csv, "w", newline="", encoding="utf-8") as fo, \
            open(fail_csv, "w", newline="", encoding="utf-8") as ff, \
            ProcessPoolExecutor(max_workers=a.workers) as pool:
        w = csv.writer(fo)
        w.writerow(["derivacion", "sample_idx", "t_seg", "voltage_mV", "label", "image"])
        wf = csv.writer(ff)
        wf.writerow(["image", "label", "motivo"])
        futs = {pool.submit(read_one, str(p)): p for p in images}
        for fut in as_completed(futs):
            p = futs[fut]
            done += 1
            try:
                _, fmt, sig, why = fut.result()
            except Exception as e:  # una imagen rota no detiene todo
                sig, why, fmt = None, f"error: {e}", ""
            label = label_from_filename(p)
            if sig is None:
                wf.writerow([p.name, label, why])
            else:
                ok += 1
                formats[fmt] = formats.get(fmt, 0) + 1
                for lead, pts in sig.items():
                    for q in pts:
                        w.writerow([lead, q["sample_idx"], f"{q['t_seg']:.5f}", f"{q['voltage_mV']:.5f}", label, p.name])
            if done % 50 == 0 or done == len(images):
                el = time.time() - t0
                print(f"  {done}/{len(images)}  leidas {ok}  ({el:.0f} s, ~{el / done * (len(images) - done):.0f} s restantes)",
                      flush=True)
    print(f"Listo: {ok}/{len(images)} leidas. Formatos: {formats}")
    print(f"  senales: {out_csv}\n  no leidas: {fail_csv}")


if __name__ == "__main__":
    main()
