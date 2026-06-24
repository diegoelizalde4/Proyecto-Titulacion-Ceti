"""
Robustez de extraccion para imagenes de ECG de BAJA CALIDAD / no tan limpias.
=============================================================================

El pipeline fisico (process_single_ecg) asume imagenes limpias y con el layout
del dataset central (3x4 + ritmo, pulso de calibracion). En fotos reales o
imagenes de la web esto falla por: inclinacion, sombras/iluminacion irregular,
desenfoque, compresion, baja resolucion, o layout distinto.

Este modulo aporta DOS mejoras:

  1) PRE-PROCESAMIENTO robusto reutilizable (reusa las capas N1-N3 de
     ecg_inference): detectar/recortar el documento, enderezar (deskew) y
     limpiar (CLAHE + bilateral). Pensado para aplicarse ANTES del pipeline
     fisico -> recupera imagenes degradadas-pero-del-mismo-layout.

  2) EXTRACTOR DE TRAZA GENERICO (layout-agnostico): cuando la deteccion de
     layout completo falla, extrae igualmente la senal 1D de una banda/ROI por
     el centroide de pixeles oscuros por columna. Asi "se obtiene la senal"
     aunque la imagen no sea del dataset central.

USO CLI:
    python robust_preprocess.py data/web_ecg/ecg_001.jpg --out-dir outputs/robust
    python robust_preprocess.py img.jpg --assess        # solo metricas de calidad

USO COMO MODULO:
    from robust_preprocess import assess_quality, preprocess, extract_trace_generic
"""
from __future__ import annotations
import argparse
from pathlib import Path

import cv2
import numpy as np

# Reusar las capas de preprocesamiento ya implementadas (operan en RGB).
from ecg_inference import (
    cap_n1_detect_document,
    cap_n2_correct_skew,
    cap_n3_clean_image,
)


# =============================================================================
# EVALUACION DE CALIDAD
# =============================================================================

def assess_quality(image: "str | Path | np.ndarray") -> dict:
    """Metricas objetivas de calidad de una imagen de ECG (para decidir/medir)."""
    bgr = cv2.imread(str(image)) if not isinstance(image, np.ndarray) else image
    if bgr is None:
        raise FileNotFoundError(f"No se pudo leer {image}")
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    # Nitidez: varianza del Laplaciano (mas alto = mas nitido)
    sharp = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    # Ruido: desviacion del residuo tras un suavizado mediano
    noise = float(np.std(gray.astype(np.float32) -
                         cv2.medianBlur(gray, 3).astype(np.float32)))
    # Inclinacion estimada (deskew sobre RGB)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    _, skew = cap_n2_correct_skew(rgb)
    # Fraccion de tinta (pixeles oscuros) -> contraste de la traza
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    ink = float((binary > 0).mean())
    return {
        "resolucion": f"{w}x{h}",
        "megapixeles": round(w * h / 1e6, 2),
        "nitidez_laplaciano": round(sharp, 1),
        "contraste_std": round(float(gray.std()), 1),
        "ruido_residuo": round(noise, 2),
        "inclinacion_deg": round(float(skew), 2),
        "fraccion_tinta": round(ink, 4),
    }


# =============================================================================
# PRE-PROCESAMIENTO ROBUSTO (N1 documento -> N2 deskew -> N3 limpieza)
# =============================================================================

def preprocess(image: "str | Path | np.ndarray", upscale_min_width: int = 1400,
               steps: bool = False):
    """
    Devuelve la imagen RGB limpia lista para el pipeline. Si steps=True, devuelve
    ademas un dict con las etapas intermedias (para visualizar el antes/despues).
    """
    bgr = cv2.imread(str(image)) if not isinstance(image, np.ndarray) else image
    if bgr is None:
        raise FileNotFoundError(f"No se pudo leer {image}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    stages = {"original": rgb.copy()}

    # Upscale si la imagen es muy pequena (ayuda a la deteccion de grid)
    h, w = rgb.shape[:2]
    if w < upscale_min_width:
        f = upscale_min_width / w
        rgb = cv2.resize(rgb, (int(w * f), int(h * f)), interpolation=cv2.INTER_CUBIC)
        stages["upscaled"] = rgb.copy()

    cropped, bbox, was_cropped = cap_n1_detect_document(rgb)
    stages["documento"] = cropped.copy()
    deskewed, angle = cap_n2_correct_skew(cropped)
    stages["enderezado"] = deskewed.copy()
    cleaned, _gray = cap_n3_clean_image(deskewed)   # devuelve (rgb_limpio, gray)
    stages["limpio"] = cleaned.copy()

    meta = {"was_cropped": was_cropped, "deskew_angle": round(float(angle), 2),
            "bbox": bbox}
    if steps:
        return cleaned, stages, meta
    return cleaned


def preprocess_to_file(in_path: "str | Path", out_path: "str | Path") -> Path:
    """Preprocesa y guarda a archivo (para alimentar process_single_ecg.process_one)."""
    cleaned = preprocess(in_path)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), cv2.cvtColor(cleaned, cv2.COLOR_RGB2BGR))
    return out_path


# =============================================================================
# EXTRACTOR DE TRAZA GENERICO (layout-agnostico)
# =============================================================================

def trace_mask(rgb: np.ndarray) -> np.ndarray:
    """Mascara binaria de la traza (tinta oscura) robusta a iluminacion irregular."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY) if rgb.ndim == 3 else rgb
    # Umbral adaptativo: tolera sombras/gradientes de iluminacion
    binv = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                 cv2.THRESH_BINARY_INV, blockSize=31, C=10)
    # Quitar la rejilla fina dejando la traza (apertura vertical corta)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
    binv = cv2.morphologyEx(binv, cv2.MORPH_OPEN, k)
    return binv


def extract_trace_generic(image: "str | Path | np.ndarray", roi=None,
                          n_samples: int = 500, do_preprocess: bool = True):
    """
    Extrae la senal 1D de una BANDA de ECG sin asumir el layout del dataset.
    Centroide de pixeles oscuros por columna -> serie temporal normalizada [-1,1].

    roi = (y0, y1) opcional para acotar a una fila/derivacion (en fraccion 0-1
    o en pixeles). Devuelve (x_norm[0..1], v_norm[-1..1], cobertura).
    """
    if do_preprocess:
        rgb = preprocess(image)
    else:
        bgr = cv2.imread(str(image)) if not isinstance(image, np.ndarray) else image
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    H, W = rgb.shape[:2]
    if roi is not None:
        y0, y1 = roi
        if 0 <= y0 <= 1 and 0 < y1 <= 1:   # fracciones
            y0, y1 = int(y0 * H), int(y1 * H)
        rgb = rgb[int(y0):int(y1)]
        H = rgb.shape[0]

    mask = trace_mask(rgb)
    ys = np.arange(H)
    centroids = np.full(W, np.nan)
    for x in range(W):
        col = mask[:, x]
        idx = np.where(col > 0)[0]
        if idx.size:
            centroids[x] = idx.mean()   # centroide del trazo en esa columna
    cobertura = float(np.isfinite(centroids).mean())

    # Interpolar huecos
    finite = np.isfinite(centroids)
    if finite.sum() < 5:
        return np.array([]), np.array([]), cobertura
    centroids = np.interp(np.arange(W), np.where(finite)[0], centroids[finite])

    # Invertir Y (imagen crece hacia abajo; voltaje hacia arriba), centrar y normalizar
    v = -(centroids - np.median(centroids))
    rng = np.percentile(np.abs(v), 99) or 1.0
    v = np.clip(v / rng, -1.5, 1.5)
    # Remuestrear a n_samples
    x_src = np.linspace(0, 1, W)
    x_dst = np.linspace(0, 1, n_samples)
    v_rs = np.interp(x_dst, x_src, v)
    return x_dst, v_rs, cobertura


# =============================================================================
# CLI
# =============================================================================

def main() -> None:
    ap = argparse.ArgumentParser(description="Preprocesamiento robusto de ECG de baja calidad.")
    ap.add_argument("image", type=Path)
    ap.add_argument("--out-dir", type=Path, default=Path("outputs/robust"))
    ap.add_argument("--assess", action="store_true", help="Solo metricas de calidad.")
    args = ap.parse_args()
    if not args.image.exists():
        raise SystemExit(f"No existe {args.image}")

    q = assess_quality(args.image)
    print("Calidad:", q)
    if args.assess:
        return
    args.out_dir.mkdir(parents=True, exist_ok=True)
    out = preprocess_to_file(args.image, args.out_dir / f"{args.image.stem}_clean.jpg")
    print("Imagen preprocesada ->", out)
    x, v, cov = extract_trace_generic(args.image)
    print(f"Traza generica: {len(v)} muestras, cobertura columnas = {cov:.1%}")


if __name__ == "__main__":
    main()
