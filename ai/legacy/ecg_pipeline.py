"""
ECG Signal Pipeline (color-agnostico, listo para servicio de inferencia)
========================================================================

Pipeline que extrae la senal electrica del ECG sin depender del color del
fondo (funciona con grids rosa, blanco, gris, fotos torcidas con sombras).

A diferencia del approach anterior (que guardaba coordenadas de pixeles), este
modulo devuelve una senal 1D NORMALIZADA por derivacion. Esa senal es:
  - Invariante al tamano de la imagen (resamplea a N puntos fijos).
  - Invariante a la escala fisica (centrada en la linea base, normalizada).
  - Compacta (~500 muestras por derivacion vs. ~80 mil pixeles).

USO COMO MODULO (Azure ML, FastAPI, Flask, etc.)
-------------------------------------------------
    from ecg_pipeline import extract_ecg, signals_to_dataframe

    result = extract_ecg("paciente.jpg")
    df = signals_to_dataframe(result)
    # df.columns = ['derivacion', 'sample_idx', 't_norm', 'y_norm']
    # listo para alimentar al modelo de ML

USO COMO CLI
------------
    python ecg_pipeline.py imagen.jpg
    python ecg_pipeline.py imagen.jpg --output salida.csv
    python ecg_pipeline.py imagen.jpg --save-viz   # genera 2 imagenes de verificacion

Requisitos: numpy, opencv-python, Pillow, matplotlib (opcional para waveforms)
"""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


# =============================================================================
# CONFIGURACION
# =============================================================================

# Layout estandar (3 filas x 4 columnas + N filas de rhythm strip).
LEAD_LAYOUT_STD = [
    ("I",   0, 0), ("aVR", 0, 1), ("V1", 0, 2), ("V4", 0, 3),
    ("II",  1, 0), ("aVL", 1, 1), ("V2", 1, 2), ("V5", 1, 3),
    ("III", 2, 0), ("aVF", 2, 1), ("V3", 2, 2), ("V6", 2, 3),
]
N_STD_ROWS = 3
N_STD_COLS = 4
N_SAMPLES_DEFAULT = 500    # cuantos puntos por derivacion (fijo)

# Colores por derivacion (para visualizaciones)
LEAD_COLORS = {
    "I":   (220,  50,  50), "aVR": ( 30, 144, 255), "V1": ( 50, 205,  50), "V4": (255, 165,   0),
    "II":  (148,   0, 211), "aVL": (  0, 206, 209), "V2": (255,  20, 147), "V5": (  0, 180,   0),
    "III": (220, 180,   0), "aVF": ( 70, 130, 180), "V3": (255, 100,  50), "V6": (  0, 210, 130),
}
EXTRA_COLOR = (199, 21, 133)


# =============================================================================
# RESULT DATACLASS
# =============================================================================

@dataclass
class ECGExtractionResult:
    image_path: Path
    original_shape: tuple                 # (H, W) original
    canonical_image: np.ndarray           # RGB despues de correccion de perspectiva
    canonical_gray: np.ndarray            # gris correspondiente
    trace_mask: np.ndarray                # mascara binaria de la traza
    grid_box: tuple                       # (x0, y0, x1, y1) en canonical
    n_rows: int                           # 3, 4, 5, 6...
    row_bounds: list                      # bordes Y de las filas
    col_bounds: list                      # bordes X de las columnas
    cells: dict = field(default_factory=dict)      # {lead: (x0,y0,x1,y1)}
    signals: dict = field(default_factory=dict)    # {lead: np.array(N)}
    n_samples: int = N_SAMPLES_DEFAULT
    diagnostics: dict = field(default_factory=dict)


# =============================================================================
# CAPA 1: CARGA + CORRECCION DE PERSPECTIVA
# =============================================================================

def load_image(image_path):
    bgr = cv2.imread(str(image_path))
    if bgr is None:
        raise FileNotFoundError(f"No se pudo leer la imagen: {image_path}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    return rgb


def detect_paper_corners(rgb):
    """
    Intenta detectar 4 esquinas del papel del ECG (la region clara mas grande).
    Devuelve un array (4,2) con las esquinas o None si no encontro un cuadrilatero
    confiable.
    """
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    H, W = gray.shape

    # Suavizar y umbral Otsu para separar papel claro del fondo oscuro
    blur = cv2.GaussianBlur(gray, (9, 9), 0)
    _, mask = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Cerrar huecos
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None

    largest = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(largest)

    # Si el contorno mayor cubre >= 95% del area, probablemente NO hay borde de papel
    # detectable (la imagen ya esta croppeada al papel).
    if area > 0.95 * H * W:
        return None
    # Si es < 25% del area, no es el papel
    if area < 0.25 * H * W:
        return None

    # Aproximar a poligono
    epsilon = 0.02 * cv2.arcLength(largest, True)
    approx = cv2.approxPolyDP(largest, epsilon, True)

    if len(approx) != 4:
        # No es un cuadrilatero limpio
        return None

    return approx.reshape(4, 2).astype(np.float32)


def _order_corners(pts):
    """Ordena 4 esquinas en orden: tl, tr, br, bl."""
    pts = np.array(pts, dtype=np.float32)
    s = pts.sum(axis=1)
    diff = np.diff(pts, axis=1).ravel()
    tl = pts[np.argmin(s)]
    br = pts[np.argmax(s)]
    tr = pts[np.argmin(diff)]
    bl = pts[np.argmax(diff)]
    return np.array([tl, tr, br, bl], dtype=np.float32)


def warp_to_canonical(rgb, corners, target=(2400, 1800)):
    """Aplica transformacion de perspectiva al rectangulo definido por corners."""
    src = _order_corners(corners)
    dst = np.array([
        [0, 0], [target[0]-1, 0], [target[0]-1, target[1]-1], [0, target[1]-1]
    ], dtype=np.float32)
    M = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(rgb, M, target)


def cap1_normalize_image(rgb):
    """
    Si se detecta un cuadrilatero claro (papel), corrige perspectiva. Si no,
    devuelve la imagen tal cual. Devuelve (rgb_canonical, was_warped).
    """
    corners = detect_paper_corners(rgb)
    if corners is None:
        return rgb, False
    # Calcular dimensiones aprox del papel
    src = _order_corners(corners)
    w_top    = np.linalg.norm(src[1] - src[0])
    w_bottom = np.linalg.norm(src[2] - src[3])
    h_left   = np.linalg.norm(src[3] - src[0])
    h_right  = np.linalg.norm(src[2] - src[1])
    target_w = int(max(w_top, w_bottom))
    target_h = int(max(h_left, h_right))
    if target_w < 800 or target_h < 600:
        return rgb, False
    return warp_to_canonical(rgb, corners, (target_w, target_h)), True


# =============================================================================
# CAPA 2: AISLAR LA TRAZA (color-agnostico)
# =============================================================================

def cap2_isolate_trace(rgb):
    """
    Devuelve una mascara binaria con solo la traza electrica (sin grid, sin
    texto, sin ruido). Funciona con cualquier color de grid.
    Estrategia: adaptive threshold + filtrado de componentes por forma para
    quedarnos solo con piezas que parecen senal de ECG (largas y horizontales)
    o pulsos de calibracion (altas y delgadas).
    """
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)

    # CLAHE para realzar contraste local (uniforma iluminacion)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)

    # Adaptive threshold (robusto a iluminacion no uniforme)
    binary = cv2.adaptiveThreshold(
        enhanced, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        blockSize=15, C=8
    )

    # Eliminar puntos pequenos del grid
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)

    # Filtrar componentes por forma: quedarnos con
    #  - piezas anchas (senal del ECG, w >= 40)
    #  - piezas altas y delgadas (pulsos de calibracion, h>=20 y h/w>=2)
    n_labels, labels, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=8)
    cleaned = np.zeros_like(binary)
    for i in range(1, n_labels):
        w = stats[i, cv2.CC_STAT_WIDTH]
        h = stats[i, cv2.CC_STAT_HEIGHT]
        area = stats[i, cv2.CC_STAT_AREA]
        if area < 30:
            continue
        is_signal = w >= 40
        is_pulse  = (h >= 20 and w >= 3 and h / max(w, 1) >= 2.0)
        if is_signal or is_pulse:
            cleaned[labels == i] = 255

    return cleaned, gray


def find_ecg_region(trace_mask):
    """
    Encuentra el bounding box del area del ECG mediante dilatacion agresiva
    seguida de la componente conectada mas grande. Devuelve (y_top, y_bottom,
    x_left, x_right).
    """
    H, W = trace_mask.shape
    kw = max(80, W // 20)
    kh = max(40, H // 30)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (kw, kh))
    dilated = cv2.dilate(trace_mask, kernel)

    n, _, stats, _ = cv2.connectedComponentsWithStats(dilated, connectivity=8)
    if n <= 1:
        return 0, H, 0, W

    areas = stats[1:, cv2.CC_STAT_AREA]
    idx = int(np.argmax(areas)) + 1
    x = int(stats[idx, cv2.CC_STAT_LEFT])
    y = int(stats[idx, cv2.CC_STAT_TOP])
    w = int(stats[idx, cv2.CC_STAT_WIDTH])
    h = int(stats[idx, cv2.CC_STAT_HEIGHT])

    margin_y = max(10, H // 100)
    margin_x = max(10, W // 100)
    return (max(0, y - margin_y), min(H, y + h + margin_y),
            max(0, x - margin_x), min(W, x + w + margin_x))


# =============================================================================
# CAPA 3: DETECTAR PULSOS DE CALIBRACION (= numero y posicion de filas)
# =============================================================================

def detect_baselines_in_region(trace_mask, y_top, y_bottom, x_left=0, x_right=None,
                                  n_rows_hint=None):
    """
    Detecta las baselines (centros Y de cada fila del ECG) por peak detection
    sobre la proyeccion horizontal de la mascara dentro del area ECG.
    Si n_rows_hint se da, fuerza ese numero de filas. Si no, prueba 3..7 y
    elige la N que da espaciado mas regular.
    """
    H, W = trace_mask.shape
    if x_right is None:
        x_right = W
    region = trace_mask[y_top:y_bottom, x_left:x_right]
    h, w = region.shape
    if h < 20:
        return []

    row_density = region.sum(axis=1) / 255.0
    window = max(5, h // 100)
    if window < 3:
        smooth = row_density
    else:
        smooth = np.convolve(row_density, np.ones(window) / window, mode="same")

    if smooth.max() < 1.0:
        return []

    min_dist = max(15, h // 14)
    threshold = max(smooth.max() * 0.15, smooth.mean() * 1.1)

    # Todos los maximos locales por encima del umbral
    peaks_with_amp = []
    for i in range(1, h - 1):
        if smooth[i] < threshold:
            continue
        lo = max(0, i - min_dist)
        hi = min(h, i + min_dist + 1)
        if smooth[i] >= smooth[lo:hi].max() - 1e-6:
            peaks_with_amp.append((i, float(smooth[i])))

    if not peaks_with_amp:
        return []

    # Filtrar peaks demasiado cercanos (greedy por amplitud)
    peaks_with_amp.sort(key=lambda p: -p[1])
    kept = []
    for p, amp in peaks_with_amp:
        if all(abs(p - s[0]) >= min_dist for s in kept):
            kept.append((p, amp))

    if len(kept) <= 2 and n_rows_hint is None:
        return sorted([p + y_top for p, _ in kept])

    # Si se especifico n_rows_hint, tomar top N por amplitud
    if n_rows_hint is not None:
        top = sorted([p for p, _ in kept[:n_rows_hint]])
        return [p + y_top for p in top]

    # Encontrar el mejor SUBCONJUNTO CONTIGUO de peaks con espaciado regular.
    # Esto descarta peaks espurios al inicio/final (header / footer noise).
    peaks_sorted = sorted([p for p, _ in kept])

    def score_subset(subset):
        if len(subset) < 3:
            return -1.0
        diffs = [subset[i+1] - subset[i] for i in range(len(subset) - 1)]
        m = float(np.mean(diffs))
        s = float(np.std(diffs))
        if m <= 0:
            return -1.0
        regularity = 1.0 - min(1.0, s / m)
        # Premiar tamanos mayores
        return regularity * (len(subset) ** 0.7)

    n = len(peaks_sorted)
    best_subset = peaks_sorted
    best_score = -2.0
    # Probar todos los subconjuntos contiguos de 3..n
    for size in range(3, n + 1):
        for start in range(n - size + 1):
            sub = peaks_sorted[start:start + size]
            sc = score_subset(sub)
            if sc > best_score:
                best_score = sc
                best_subset = sub

    return [p + y_top for p in best_subset]


def rows_from_baselines(baselines, y_top, y_bottom):
    """
    Convierte una lista de baselines (Y centrados) en bordes de fila:
    [y_top, midpoint01, midpoint12, ..., y_bottom].
    """
    if not baselines:
        return []
    bounds = [y_top]
    for i in range(len(baselines) - 1):
        bounds.append((baselines[i] + baselines[i + 1]) // 2)
    bounds.append(y_bottom)
    return bounds


def cap3_detect_calibration_pulses(trace_mask):
    """
    Detecta pulsos de calibracion (rectangulos altos y delgados) - opcional.
    Solo se usa si la deteccion principal por proyeccion falla.
    """
    H, W = trace_mask.shape
    left = trace_mask[:, : int(W * 0.10)]

    n_labels, labels, stats, _ = cv2.connectedComponentsWithStats(left, connectivity=8)
    pulses = []
    for i in range(1, n_labels):
        x = stats[i, cv2.CC_STAT_LEFT]
        y = stats[i, cv2.CC_STAT_TOP]
        w = stats[i, cv2.CC_STAT_WIDTH]
        h = stats[i, cv2.CC_STAT_HEIGHT]
        if h < 25 or w > 60:
            continue
        if h / max(w, 1) < 2.0:
            continue
        pulses.append((y + h // 2, x + w // 2, h, w))

    pulses.sort(key=lambda p: p[0])
    return pulses


# =============================================================================
# CAPA 4: DETECTAR DIVISORES DE COLUMNA (en filas estandar 0-2)
# =============================================================================

def cap4_detect_column_dividers(trace_mask, row_bounds, n_std_rows=3, n_cols=4):
    """
    Encuentra los 3 divisores verticales que separan las 4 columnas en las
    filas estandar (rows 0..n_std_rows-1).
    Estrategia: en esas filas, contar fraccion de pixeles oscuros por columna.
    Las lineas verticales reales tienen fraccion >> que las senales.
    """
    if len(row_bounds) < 2:
        return [0, trace_mask.shape[1]]

    # Region de las filas estandar
    y0 = row_bounds[0]
    y1 = row_bounds[min(n_std_rows, len(row_bounds) - 1)]
    region = trace_mask[y0:y1, :]
    H_r, W_r = region.shape

    col_frac = region.mean(axis=0) / 255.0    # [0,1]

    # Considerar candidatos en el rango central de la imagen (excluir bordes)
    margin = max(40, W_r // 25)
    candidates = []
    for x in range(margin, W_r - margin):
        if col_frac[x] > 0.40:
            candidates.append(x)

    # Agrupar candidatos cercanos
    groups = []
    if candidates:
        cur = [candidates[0]]
        for x in candidates[1:]:
            if x - cur[-1] <= 12:
                cur.append(x)
            else:
                groups.append(int(np.mean(cur)))
                cur = [x]
        groups.append(int(np.mean(cur)))

    target = n_cols - 1   # divisores internos
    if len(groups) == target:
        dividers = sorted(groups)
    elif len(groups) > target:
        # Quedarse con los mejor distribuidos
        groups.sort()
        dividers = [groups[round(i * (len(groups) - 1) / max(target - 1, 1))]
                    for i in range(target)]
        dividers = sorted(set(dividers))
        while len(dividers) < target:
            dividers.append(W_r * (len(dividers) + 1) // n_cols)
        dividers = sorted(dividers[:target])
    elif len(groups) > 0:
        # Llenar con divisiones uniformes
        dividers = sorted(groups)
        while len(dividers) < target:
            extended = [0] + dividers + [W_r]
            gaps = [(extended[i+1] - extended[i], i) for i in range(len(extended) - 1)]
            _, idx = max(gaps)
            dividers.append((extended[idx] + extended[idx+1]) // 2)
            dividers.sort()
        dividers = dividers[:target]
    else:
        # Sin candidatos: division uniforme
        dividers = [W_r * (i + 1) // n_cols for i in range(target)]

    return [0] + sorted(dividers) + [W_r]


# =============================================================================
# CAPA 5: EXTRACCION DE LA SENAL 1D POR CELDA
# =============================================================================

def extract_signal_1d(trace_mask, x0, y0, x1, y1):
    """
    Extrae la senal y(x) del trazo en una celda. Para cada x dentro de la
    celda, calcula el centroide vertical de los pixeles oscuros (o NaN si
    no hay).
    Devuelve un array de longitud (x1 - x0).
    """
    cell = trace_mask[y0:y1, x0:x1]
    h, w = cell.shape
    ys = np.full(w, np.nan, dtype=np.float32)
    for x in range(w):
        col = cell[:, x]
        idx = np.where(col > 0)[0]
        if idx.size > 0:
            ys[x] = float(np.mean(idx))
    return ys


def _interp_nans(arr):
    """Rellena NaN por interpolacion lineal."""
    arr = np.array(arr, dtype=np.float64)
    nan_mask = np.isnan(arr)
    if nan_mask.all():
        return np.zeros_like(arr)
    if nan_mask.any():
        idx = np.arange(len(arr))
        arr[nan_mask] = np.interp(idx[nan_mask], idx[~nan_mask], arr[~nan_mask])
    return arr


def normalize_signal(ys, cell_height):
    """
    Normaliza la senal:
    - Centrar en baseline (mediana)
    - Invertir Y (porque en imagenes Y crece hacia abajo, queremos hacia arriba)
    - Escalar a unidades de "media celda" (rango aprox [-1, 1])
    """
    ys = _interp_nans(ys)
    baseline = np.median(ys)
    ys_centered = ys - baseline
    ys_centered = -ys_centered            # invertir Y
    half = cell_height / 2.0
    if half > 0:
        ys_normalized = ys_centered / half
    else:
        ys_normalized = ys_centered
    # Clipear outliers extremos (>3 desviaciones)
    ys_normalized = np.clip(ys_normalized, -3.0, 3.0)
    return ys_normalized


def resample_to_n(ys, n):
    """Resamplea ys a n puntos uniformemente."""
    if len(ys) == n:
        return ys.astype(np.float32)
    x_orig = np.linspace(0, 1, len(ys))
    x_new = np.linspace(0, 1, n)
    return np.interp(x_new, x_orig, ys).astype(np.float32)


# =============================================================================
# IDENTIFICACION DE LEAD EN FILAS DE RHYTHM (Extra)
# =============================================================================

def identify_extra_lead(trace_mask, row_y0, row_y1, ref_label_crops):
    """
    Identifica que derivacion es la fila Extra comparando su etiqueta inicial
    con las etiquetas conocidas de las filas estandar (I, II, III).
    Si no se encuentra match confiable, devuelve "II" como default.
    """
    H, W = trace_mask.shape
    label_x0 = int(W * 0.08)
    label_x1 = int(W * 0.16)
    label_x0 = max(0, min(W - 1, label_x0))
    label_x1 = max(0, min(W,     label_x1))
    target = trace_mask[row_y0:row_y1, label_x0:label_x1]
    if target.size == 0:
        return "II"

    best_lead = "II"
    best_score = -1.0
    for lead_name, ref in ref_label_crops.items():
        if ref.size == 0:
            continue
        h_min = min(ref.shape[0], target.shape[0])
        w_min = min(ref.shape[1], target.shape[1])
        if h_min < 8 or w_min < 8:
            continue
        ref_r = cv2.resize(ref, (w_min, h_min))
        tar_r = cv2.resize(target, (w_min, h_min))
        ref_b = (ref_r > 0).astype(np.float32)
        tar_b = (tar_r > 0).astype(np.float32)
        inter = float(np.logical_and(ref_b, tar_b).sum())
        union = float(np.logical_or (ref_b, tar_b).sum())
        score = inter / union if union > 0 else 0.0
        if score > best_score:
            best_score = score
            best_lead = lead_name

    if best_score < 0.10:
        return "II"
    return best_lead


# =============================================================================
# PIPELINE COMPLETO
# =============================================================================

def extract_ecg(image_path, n_samples=N_SAMPLES_DEFAULT, verbose=False):
    """
    Pipeline completo. Devuelve un ECGExtractionResult con la senal 1D
    normalizada por derivacion, lista para entrenar/inferir.
    """
    image_path = Path(image_path)
    rgb = load_image(image_path)
    original_shape = rgb.shape[:2]
    if verbose:
        print(f"[1] Imagen original: {rgb.shape[1]} x {rgb.shape[0]}")

    # --- Capa 1: perspectiva ---
    canonical, was_warped = cap1_normalize_image(rgb)
    if verbose:
        if was_warped:
            print(f"[1] Perspectiva corregida: {canonical.shape[1]} x {canonical.shape[0]}")
        else:
            print(f"[1] Imagen ya canonical (sin warp)")

    # --- Capa 2: aislar traza ---
    trace_mask, gray = cap2_isolate_trace(canonical)
    if verbose:
        n_dark = int((trace_mask > 0).sum())
        print(f"[2] Pixeles de traza: {n_dark:,}")

    # --- Capa 3a: encontrar el area del ECG (bbox completo) ---
    y_top, y_bottom, x_left, x_right = find_ecg_region(trace_mask)
    if verbose:
        print(f"[3a] ECG region: y=[{y_top}, {y_bottom}], x=[{x_left}, {x_right}]")

    # --- Capa 3b: baselines por peak detection en horizontal projection ---
    baselines = detect_baselines_in_region(trace_mask, y_top, y_bottom, x_left, x_right)
    if verbose:
        print(f"[3b] Baselines detectadas: {len(baselines)} -> {baselines}")

    if len(baselines) < N_STD_ROWS:
        # Fallback: usar pulsos de calibracion
        pulses = cap3_detect_calibration_pulses(trace_mask[y_top:y_bottom, :])
        if pulses:
            baselines = [p[0] + y_top for p in pulses]
            if verbose:
                print(f"[3b fallback pulsos] -> {baselines}")
        else:
            # Ultimo recurso: 4 filas uniformes
            n = 4
            step = (y_bottom - y_top) / n
            baselines = [int(y_top + (i + 0.5) * step) for i in range(n)]
            if verbose:
                print(f"[3b fallback uniforme] -> {baselines}")

    n_rows = len(baselines)
    row_bounds = rows_from_baselines(baselines, y_top, y_bottom)
    if verbose:
        print(f"[3] {n_rows} filas, bounds: {row_bounds}")

    # --- Capa 4: divisores de columna ---
    col_bounds = cap4_detect_column_dividers(
        trace_mask, row_bounds, n_std_rows=N_STD_ROWS, n_cols=N_STD_COLS
    )
    if verbose:
        print(f"[4] Col bounds: {col_bounds}")

    # --- Capa 5: definir celdas y extraer senales ---
    H, W = trace_mask.shape
    grid_box = (col_bounds[0], row_bounds[0], col_bounds[-1], row_bounds[-1])

    cells = {}
    signals = {}

    # Celdas de las 12 derivaciones estandar (filas 0-2 x columnas 0-3)
    for lead_name, row_idx, col_idx in LEAD_LAYOUT_STD:
        if row_idx + 1 >= len(row_bounds) or col_idx + 1 >= len(col_bounds):
            continue
        x0, x1 = col_bounds[col_idx], col_bounds[col_idx + 1]
        y0, y1 = row_bounds[row_idx], row_bounds[row_idx + 1]
        cells[lead_name] = (x0, y0, x1, y1)
        ys_raw = extract_signal_1d(trace_mask, x0, y0, x1, y1)
        ys_norm = normalize_signal(ys_raw, cell_height=(y1 - y0))
        signals[lead_name] = resample_to_n(ys_norm, n_samples)

    # Crops de etiquetas de las filas std (para identificar las extras)
    ref_label_crops = {}
    label_x0 = int(W * 0.08)
    label_x1 = int(W * 0.16)
    label_x0 = max(0, min(W - 1, label_x0))
    label_x1 = max(0, min(W,     label_x1))
    for lead_name, row_idx in [("I", 0), ("II", 1), ("III", 2)]:
        if row_idx + 1 < len(row_bounds):
            ref_label_crops[lead_name] = trace_mask[
                row_bounds[row_idx]:row_bounds[row_idx + 1], label_x0:label_x1
            ]

    # Filas extra (rhythm strips)
    extra_idx = N_STD_ROWS
    extra_count = 0
    while extra_idx + 1 < len(row_bounds):
        y0 = row_bounds[extra_idx]
        y1 = row_bounds[extra_idx + 1]
        x0 = col_bounds[0]
        x1 = col_bounds[-1]
        detected = identify_extra_lead(trace_mask, y0, y1, ref_label_crops)
        # Para evitar collision si hay 2 extras con la misma deteccion, sufijo
        extra_count += 1
        suffix = "" if extra_count == 1 else f"_{extra_count}"
        lead_name = f"Extra({detected}){suffix}"
        cells[lead_name] = (x0, y0, x1, y1)
        ys_raw = extract_signal_1d(trace_mask, x0, y0, x1, y1)
        ys_norm = normalize_signal(ys_raw, cell_height=(y1 - y0))
        signals[lead_name] = resample_to_n(ys_norm, n_samples)
        extra_idx += 1
        if verbose:
            print(f"[5] Fila extra detectada -> {lead_name}")

    diagnostics = {
        "was_warped": was_warped,
        "trace_pixels": int((trace_mask > 0).sum()),
        "n_baselines": len(baselines),
        "ecg_region": (int(y_top), int(y_bottom)),
    }

    return ECGExtractionResult(
        image_path=image_path,
        original_shape=original_shape,
        canonical_image=canonical,
        canonical_gray=gray,
        trace_mask=trace_mask,
        grid_box=grid_box,
        n_rows=n_rows,
        row_bounds=row_bounds,
        col_bounds=col_bounds,
        cells=cells,
        signals=signals,
        n_samples=n_samples,
        diagnostics=diagnostics,
    )


# =============================================================================
# DATAFRAME / CSV
# =============================================================================

def signals_to_rows(result, label=None):
    """Genera filas (dicts) listas para CSV / DataFrame."""
    rows = []
    for lead_name, ys in result.signals.items():
        for i, y in enumerate(ys):
            t_norm = i / max(len(ys) - 1, 1)
            row = {
                "derivacion": lead_name,
                "sample_idx": i,
                "t_norm": round(float(t_norm), 6),
                "y_norm": round(float(y), 6),
            }
            if label is not None:
                row["label"] = label
            rows.append(row)
    return rows


def signals_to_dataframe(result, label=None):
    """Devuelve un pandas.DataFrame (si pandas esta disponible) o list[dict]."""
    rows = signals_to_rows(result, label=label)
    try:
        import pandas as pd
        return pd.DataFrame(rows)
    except ImportError:
        return rows


def save_signals_csv(result, output_path, label=None, append=False):
    """Guarda la senal a CSV. Devuelve numero de filas escritas."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rows = signals_to_rows(result, label=label)
    if not rows:
        return 0
    fieldnames = list(rows[0].keys())
    write_header = not (append and output_path.exists())
    mode = "a" if append and output_path.exists() else "w"
    with open(output_path, mode, newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        writer.writerows(rows)
    return len(rows)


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


def render_overlay_visualization(result, output_path):
    """
    Visualizacion #1: superpone sobre la imagen canonica los bboxes de cada
    celda con su nombre de derivacion. Permite verificar que el algoritmo
    encontro las 12 derivaciones donde corresponde.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.fromarray(result.canonical_image.copy())
    draw = ImageDraw.Draw(img, "RGBA")
    font = _get_font(28)

    # Marco general
    x0, y0, x1, y1 = result.grid_box
    draw.rectangle([x0, y0, x1, y1], outline=(220, 30, 30, 255), width=4)

    # Bordes horizontales (filas)
    for y in result.row_bounds:
        draw.line([(x0, y), (x1, y)], fill=(30, 180, 30, 220), width=3)

    # Divisores verticales (columnas, solo en filas std)
    if len(result.row_bounds) > N_STD_ROWS:
        top_y = result.row_bounds[0]
        bot_y = result.row_bounds[N_STD_ROWS]
        for x in result.col_bounds[1:-1]:
            draw.line([(x, top_y), (x, bot_y)], fill=(220, 30, 30, 220), width=4)

    # Bbox y nombre de cada celda
    for lead_name, (cx0, cy0, cx1, cy1) in result.cells.items():
        # Color: si el lead esta en LEAD_COLORS usar ese, si no extra color
        base = lead_name.split("(")[0]
        color = LEAD_COLORS.get(lead_name, EXTRA_COLOR if "Extra" in lead_name
                                else LEAD_COLORS.get(base, (60, 60, 60)))
        draw.rectangle([cx0, cy0, cx1 - 1, cy1 - 1],
                       outline=color + (255,), width=3)
        # Etiqueta
        draw.text((cx0 + 12, cy0 + 12), lead_name, fill=(0, 0, 0, 255), font=font)
        draw.text((cx0 + 10, cy0 + 10), lead_name, fill=color + (255,), font=font)

    # Leyenda en esquina
    draw.rectangle([10, 10, 380, 100], fill=(255, 255, 255, 220),
                   outline=(60, 60, 60, 255), width=1)
    info = [
        f"Filas detectadas: {result.n_rows}",
        f"Derivaciones: {len(result.cells)}",
        f"Muestras/derivacion: {result.n_samples}",
    ]
    small_font = _get_font(20)
    for i, line in enumerate(info):
        draw.text((20, 18 + i * 26), line, fill=(0, 0, 0, 255), font=small_font)

    img.save(str(output_path), quality=92)


def render_waveforms_grid(result, output_path):
    """
    Visualizacion #2: grid con un subplot por derivacion mostrando la senal
    1D extraida (resampleada). Permite verificar que el contenido extraido
    corresponde a la senal del ECG (no al grid ni al ruido).
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        # Fallback: dibujar con PIL
        return _render_waveforms_pil(result, output_path)

    leads_ordered = [n for n, *_ in LEAD_LAYOUT_STD] + [
        k for k in result.cells if k not in [n for n, *_ in LEAD_LAYOUT_STD]
    ]

    n = len(leads_ordered)
    n_cols = N_STD_COLS
    n_rows_plot = (n + n_cols - 1) // n_cols

    fig, axes = plt.subplots(n_rows_plot, n_cols,
                              figsize=(n_cols * 4.0, n_rows_plot * 2.2),
                              squeeze=False)
    fig.suptitle(f"ECG signals: {result.image_path.name}", fontsize=14, y=1.0)

    for idx, lead in enumerate(leads_ordered):
        r, c = divmod(idx, n_cols)
        ax = axes[r][c]
        ys = result.signals.get(lead)
        if ys is None:
            ax.set_visible(False)
            continue
        xs = np.linspace(0, 1, len(ys))
        base = lead.split("(")[0]
        rgb_color = LEAD_COLORS.get(lead, EXTRA_COLOR if "Extra" in lead
                                     else LEAD_COLORS.get(base, (60, 60, 60)))
        color = tuple(c / 255.0 for c in rgb_color)
        ax.plot(xs, ys, color=color, linewidth=1.0)
        ax.axhline(0, color="#888", linewidth=0.5, linestyle="--")
        ax.set_title(lead, fontsize=11)
        ax.set_ylim(-1.5, 1.5)
        ax.set_xlim(0, 1)
        ax.tick_params(labelsize=8)
        ax.grid(True, alpha=0.2)

    # Apagar ejes vacios
    for idx in range(n, n_rows_plot * n_cols):
        r, c = divmod(idx, n_cols)
        axes[r][c].set_visible(False)

    fig.tight_layout()
    fig.savefig(str(output_path), dpi=110, bbox_inches="tight")
    plt.close(fig)


def _render_waveforms_pil(result, output_path):
    """Fallback PIL-only para waveforms (si no hay matplotlib)."""
    n_cols = N_STD_COLS
    leads = [n for n, *_ in LEAD_LAYOUT_STD] + [
        k for k in result.cells if k not in [n for n, *_ in LEAD_LAYOUT_STD]
    ]
    n_rows = (len(leads) + n_cols - 1) // n_cols
    cell_w, cell_h = 360, 180
    pad = 20
    W = n_cols * (cell_w + pad) + pad
    H = n_rows * (cell_h + pad) + pad + 50
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    font = _get_font(18)
    title_font = _get_font(22)
    draw.text((pad, 10), f"ECG signals: {result.image_path.name}",
              fill=(0, 0, 0), font=title_font)

    for idx, lead in enumerate(leads):
        r, c = divmod(idx, n_cols)
        x0 = pad + c * (cell_w + pad)
        y0 = 50 + pad + r * (cell_h + pad)
        x1 = x0 + cell_w
        y1 = y0 + cell_h
        draw.rectangle([x0, y0, x1, y1], outline="black", width=1)
        draw.text((x0 + 6, y0 + 4), lead, fill=(0, 0, 0), font=font)

        ys = result.signals.get(lead)
        if ys is None or len(ys) == 0:
            continue
        # Mid line
        mid = (y0 + y1) // 2
        draw.line([(x0, mid), (x1, mid)], fill=(180, 180, 180), width=1)

        base = lead.split("(")[0]
        color = LEAD_COLORS.get(lead, EXTRA_COLOR if "Extra" in lead
                                 else LEAD_COLORS.get(base, (60, 60, 60)))
        N = len(ys)
        prev = None
        for i, yv in enumerate(ys):
            px = x0 + int(i * (x1 - x0 - 1) / max(N - 1, 1))
            py = mid - int(yv * (cell_h * 0.4))
            py = max(y0 + 1, min(y1 - 1, py))
            if prev is not None:
                draw.line([prev, (px, py)], fill=color, width=2)
            prev = (px, py)

    img.save(str(output_path), quality=92)


# =============================================================================
# CLI
# =============================================================================

def build_argparser():
    p = argparse.ArgumentParser(
        description="ECG Signal Pipeline - extrae senales 1D normalizadas.",
    )
    p.add_argument("image", type=str, help="Ruta a la imagen del ECG.")
    p.add_argument("--output", "-o", type=str, default=None,
                   help="CSV de salida (default: <image>_signals.csv).")
    p.add_argument("--n-samples", type=int, default=N_SAMPLES_DEFAULT,
                   help=f"Muestras por derivacion (default {N_SAMPLES_DEFAULT}).")
    p.add_argument("--label", type=str, default=None,
                   help="Etiqueta de enfermedad (opcional, para entrenar).")
    p.add_argument("--save-viz", action="store_true",
                   help="Guardar 2 imagenes de verificacion visual.")
    p.add_argument("--quiet", action="store_true")
    return p


def main(argv=None):
    args = build_argparser().parse_args(argv)
    image_path = Path(args.image).resolve()
    if not image_path.exists():
        print(f"[ERROR] No existe: {image_path}", file=sys.stderr)
        return 1

    out_csv = Path(args.output).resolve() if args.output \
              else image_path.parent / f"{image_path.stem}_signals.csv"
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    if not args.quiet:
        print(f"Procesando: {image_path}")

    result = extract_ecg(image_path, n_samples=args.n_samples,
                         verbose=not args.quiet)

    n = save_signals_csv(result, out_csv, label=args.label)
    if not args.quiet:
        print(f"\nCSV: {n:,} filas -> {out_csv}")

    if args.save_viz:
        viz1 = out_csv.parent / f"{image_path.stem}_overlay.jpg"
        viz2 = out_csv.parent / f"{image_path.stem}_waveforms.jpg"
        render_overlay_visualization(result, viz1)
        render_waveforms_grid(result, viz2)
        if not args.quiet:
            print(f"Overlay:    {viz1}")
            print(f"Waveforms:  {viz2}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
