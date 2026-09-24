"""
ecg_photo.py — Lector de FOTOS de un ECG impreso, guiado por la cuadricula.

Por que existe
--------------
El pipeline original (capas 1-9) se escribio para las imagenes del dataset:
siempre el mismo lienzo, el mismo formato 3x4 + ritmo y una rejilla rosa en el
mismo lugar. Con una foto de celular fallaba de tres maneras:
  * si no encontraba la cuadricula, partia la FOTO ENTERA en 12 recuadros fijos
    y promediaba todo lo oscuro de cada uno: una cara, un chat o el texto del
    encabezado salian como "derivaciones" con prediagnostico;
  * otros formatos (6x2 + ritmo, 3x4 + 2 ritmos) quedaban con las derivaciones
    cruzadas;
  * un pliegue de la hoja (o su sombra) se leia como parte del trazo.

Este modulo lee la foto con la referencia que trae todo ECG impreso: el papel
milimetrico (lineas cada 1 mm y lineas gruesas cada 5 mm; a 25 mm/s y 10 mm/mV,
5 mm = 200 ms = 0.5 mV).

  1) Cuadricula. Por bloques de la imagen se busca un patron periodico con dos
     direcciones perpendiculares y el mismo paso (autocorrelacion). Una cara, un
     paisaje o una captura de pantalla no lo tienen: sin cuadricula, no es un ECG.
     Su angulo endereza la hoja y su paso da la escala (px por mm).
  2) Trazos. El trazo se separa de la cuadricula por contraste RELATIVO al papel
     (una sombra oscurece papel y lineas por igual) y por forma: las rectas
     largas (cuadricula gruesa, pliegues, bordes) se quitan. Cada fila se SIGUE
     de izquierda a derecha como una linea continua (Viterbi): en cada columna se
     toma el tramo de tinta conectado con el de la anterior, no el promedio de
     todo lo oscuro. Un renglon de texto no pasa: no es continuo.
  3) Formato. Por el numero de filas (y, con 6 filas, por si el latido cambia a
     1/4 y 3/4 de la hoja) se reconoce 3x4 (+0 a 3 tiras de ritmo) o 6x2 (+0 a 2)
     y se asigna cada tramo a su derivacion. Si hay duda, se rechaza la foto:
     nombrar mal las derivaciones es peor que pedir otra.
  4) Escalas. Cada fila abarca 10 s: su largo (igualado entre filas) confirma la
     escala del tiempo, y la cuadricula medida a lo largo de la fila corrige la
     perspectiva y el quiebre de un pliegue. El voltaje sale del pulso de
     calibracion (1 mV = 10 mm) o, si no hay, de la cuadricula.

Devuelve las senales en el formato de `process_one` (t en s, mV) y, con
`to_model_signals`, lo que consume el modelo. Desde el modelo 1.2.0 las imagenes
del dataset tambien se leen con este modulo para entrenar (build_photo_dataset.py).
La precision se mide con hojas sinteticas fotografiadas (validate_photo_reader.py).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import cv2
import numpy as np

# -----------------------------------------------------------------------------
# Constantes del papel
# -----------------------------------------------------------------------------
MM_PER_S = 25.0          # velocidad del papel
MM_PER_MV = 10.0         # ganancia
SHEET_SECONDS = 10.0     # un ECG de 12 derivaciones impreso cubre 10 s
SHEET_MM = SHEET_SECONDS * MM_PER_S   # 250 mm

WORK_SIDE = 2000         # lado mayor de la imagen de trabajo (px)
TILE = 128               # bloque para buscar la cuadricula
TILE_STEP = 64
MIN_PERIOD, MAX_PERIOD = 4, 60     # paso de la cuadricula buscado en un bloque (px)
TILE_MIN_SCORE = 0.22              # autocorrelacion minima en las dos direcciones
MIN_GRID_TILES = 12                # bloques con cuadricula para decir "hay papel de ECG"
MIN_GRID_FRACTION = 0.08           # ... y fraccion minima de la imagen que cubren


@dataclass
class GridField:
    """Cuadricula encontrada: donde esta, como esta girada y su paso en cada zona."""
    angle_deg: float                 # giro de la cuadricula (lineas horizontales), en grados
    tiles_xy: np.ndarray             # centros de los bloques con cuadricula (N, 2), imagen de trabajo
    tile_score: np.ndarray           # (N,)
    tile_period: np.ndarray          # paso de la cuadricula en cada bloque (N, 2): |h|, |v| en px
    mask: np.ndarray                 # zona con cuadricula (uint8, imagen de trabajo)
    fraction: float                  # fraccion de la imagen cubierta
    notes: list = field(default_factory=list)


# -----------------------------------------------------------------------------
# 0) Imagen de trabajo
# -----------------------------------------------------------------------------

def working_image(rgb: np.ndarray, side: int = WORK_SIDE):
    """Escala la foto a un lado mayor de `side` px. Devuelve (rgb, factor trabajo/original)."""
    h, w = rgb.shape[:2]
    f = side / float(max(h, w))
    if abs(f - 1.0) < 1e-3:
        return rgb.copy(), 1.0
    interp = cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC
    return cv2.resize(rgb, (int(round(w * f)), int(round(h * f))), interpolation=interp), f


def grid_channel(rgb: np.ndarray) -> np.ndarray:
    """Canal donde mejor se ven las lineas de la cuadricula (rosa, roja, naranja o gris).

    El rosa sobre blanco baja el verde y el azul; una cuadricula gris baja los tres.
    El minimo de G y B las muestra a todas."""
    return np.minimum(rgb[..., 1], rgb[..., 2]).astype(np.float32)


# -----------------------------------------------------------------------------
# 1) Cuadricula por bloques
# -----------------------------------------------------------------------------

def _tile_lattice(tile_hp: np.ndarray, win: np.ndarray, ring: np.ndarray):
    """Autocorrelacion de un bloque y el mejor par de vectores perpendiculares.

    Devuelve (score, v1, v2): v1 casi horizontal (x > 0) y v2 casi vertical (y > 0),
    o (0, None, None) si no hay un patron de cuadricula."""
    T = tile_hp.shape[0]
    t = (tile_hp - tile_hp.mean()) * win
    F = np.fft.fft2(t)
    ac = np.fft.fftshift(np.real(np.fft.ifft2(F * np.conj(F))))
    c = T // 2
    ac /= ac[c, c] + 1e-9
    dil = cv2.dilate(ac, np.ones((3, 3), np.uint8))
    ys, xs = np.nonzero((ac >= dil) & ring & (ac > TILE_MIN_SCORE * 0.8))
    if len(ys) < 2:
        return 0.0, None, None
    vals = ac[ys, xs]
    order = np.argsort(-vals)
    vecs = np.stack([xs - c, ys - c], axis=1).astype(np.float64)
    best = (0.0, None, None)
    for i in order[:8]:
        v1 = vecs[i]
        L1 = np.hypot(*v1)
        a1 = np.arctan2(v1[1], v1[0])
        for j in order:
            if j == i:
                continue
            v2 = vecs[j]
            L2 = np.hypot(*v2)
            # La cuadricula es cuadrada, pero en perspectiva o en la mitad doblada de
            # una hoja se ve achatada: se tolera hasta 35 % de diferencia.
            if abs(L2 - L1) > 0.35 * L1:
                continue
            d = abs(((np.arctan2(v2[1], v2[0]) - a1) + np.pi) % np.pi - np.pi / 2)
            if d > np.radians(8):
                continue
            s = float(min(vals[i], vals[j]))
            if s > best[0]:
                best = (s, v1, v2)
            break
    s, v1, v2 = best
    if v1 is None:
        return 0.0, None, None
    # Ordenar: h = el mas horizontal, apuntando a +x; v = el otro, apuntando a +y.
    h, v = (v1, v2) if abs(v1[0]) >= abs(v2[0]) else (v2, v1)
    if h[0] < 0:
        h = -h
    if v[1] < 0:
        v = -v
    return s, h, v


def find_grid(rgb: np.ndarray) -> GridField | None:
    """Busca el papel milimetrico. None si la imagen no tiene cuadricula de ECG."""
    chan = grid_channel(rgb)
    hp = chan - cv2.GaussianBlur(chan, (0, 0), 6)
    H, W = chan.shape
    T = TILE
    win = np.outer(np.hanning(T), np.hanning(T)).astype(np.float32)
    yy, xx = np.mgrid[-T // 2:T // 2, -T // 2:T // 2]
    rr = np.hypot(yy, xx)
    ring = (rr >= MIN_PERIOD) & (rr <= MAX_PERIOD)

    centers, scores, angles, periods = [], [], [], []
    n_tiles = 0
    for y in range(0, H - T + 1, TILE_STEP):
        for x in range(0, W - T + 1, TILE_STEP):
            n_tiles += 1
            tile = hp[y:y + T, x:x + T]
            if float(tile.std()) < 1.0:       # zona lisa (pared, fondo)
                continue
            s, h, v = _tile_lattice(tile, win, ring)
            if s >= TILE_MIN_SCORE:
                centers.append((x + T / 2, y + T / 2))
                scores.append(s)
                angles.append(np.degrees(np.arctan2(h[1], h[0])))
                periods.append((np.hypot(*h), np.hypot(*v)))
    if len(centers) < MIN_GRID_TILES:
        return None
    centers = np.asarray(centers)
    scores = np.asarray(scores)
    angles = np.asarray(angles)
    periods = np.asarray(periods)

    # Los bloques de papel comparten orientacion; los sueltos (texto, tramas) no.
    ang = float(np.median(angles))
    keep = np.abs(angles - ang) <= 6.0
    centers, scores, angles, periods = centers[keep], scores[keep], angles[keep], periods[keep]

    mask = np.zeros((H, W), np.uint8)
    half = TILE_STEP // 2 + TILE // 4
    for cx, cy in centers:
        cv2.rectangle(mask, (int(cx - half), int(cy - half)), (int(cx + half), int(cy + half)), 1, -1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((TILE, TILE), np.uint8))
    # La hoja es una sola zona: la mayor componente.
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask)
    if n <= 1:
        return None
    big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    mask = (lab == big).astype(np.uint8)
    inside = mask[centers[:, 1].astype(int).clip(0, H - 1), centers[:, 0].astype(int).clip(0, W - 1)] > 0
    centers, scores, angles, periods = centers[inside], scores[inside], angles[inside], periods[inside]
    # El papel de ECG tiene UN paso en toda la hoja (salvo la perspectiva): los
    # bloques con otro paso (renglones de texto, tramas) no cuentan.
    base = _dominant_period(periods[:, 0])
    rel = periods[:, 0] / base
    same = np.min(np.abs(np.log(rel[:, None] / np.array([0.2, 0.5, 1.0, 2.0, 5.0])[None, :])), axis=1) < np.log(1.2)
    centers, scores, angles, periods = centers[same], scores[same], angles[same], periods[same]
    fraction = float(mask.mean())
    if len(centers) < MIN_GRID_TILES or fraction < MIN_GRID_FRACTION:
        return None
    return GridField(angle_deg=float(np.median(angles)), tiles_xy=centers, tile_score=scores,
                     tile_period=periods, mask=mask, fraction=fraction)


def _dominant_period(values: np.ndarray) -> float:
    """Moda de los pasos medidos (en escala logaritmica, tolerante a la perspectiva)."""
    lv = np.log(np.asarray(values, float))
    hist, edges = np.histogram(lv, bins=np.arange(np.log(MIN_PERIOD) - 0.05, np.log(MAX_PERIOD) + 0.1, 0.08))
    k = int(np.argmax(hist))
    sel = (lv >= edges[k] - 0.08) & (lv <= edges[k + 1] + 0.08)
    return float(np.exp(np.median(lv[sel])))


# -----------------------------------------------------------------------------
# 2) Enderezar y medir el paso de la cuadricula
# -----------------------------------------------------------------------------

def derotate(rgb: np.ndarray, angle_deg: float):
    """Gira la imagen para que las lineas de la cuadricula queden horizontales.

    Devuelve (imagen girada, matriz 2x3 trabajo -> girada). El fondo nuevo es
    blanco para no crear tinta falsa."""
    h, w = rgb.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle_deg, 1.0)
    cos, sin = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(np.ceil(w * cos + h * sin)), int(np.ceil(w * sin + h * cos))
    M[0, 2] += nw / 2.0 - w / 2.0
    M[1, 2] += nh / 2.0 - h / 2.0
    out = cv2.warpAffine(rgb, M, (nw, nh), flags=cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
    return out, M


def _profile_period(profile: np.ndarray, lo: float, hi: float) -> tuple[float, float]:
    """Periodo dominante (px) de un perfil en [lo, hi] y la fuerza del pico (0-1)."""
    p = profile - np.convolve(profile, np.ones(31) / 31.0, mode="same")
    n = len(p)
    if n < 4 * hi:
        return 0.0, 0.0
    F = np.abs(np.fft.rfft(p * np.hanning(n), 16 * n))
    fr = np.fft.rfftfreq(16 * n)
    band = (fr >= 1.0 / hi) & (fr <= 1.0 / lo)
    if not band.any():
        return 0.0, 0.0
    k = int(np.argmax(np.where(band, F, 0)))
    strength = float(F[k] / (np.sqrt((F[band] ** 2).mean()) * 6 + 1e-9))
    return 1.0 / fr[k], min(1.0, strength)




# -----------------------------------------------------------------------------
# 3) Tinta del trazo
# -----------------------------------------------------------------------------

def trace_ink(rgb_r: np.ndarray, mask_r: np.ndarray, px_per_mm: float) -> np.ndarray:
    """Mascara del trazo: oscuro respecto al papel, sin cuadricula ni rectas largas."""
    gray = cv2.cvtColor(rgb_r, cv2.COLOR_RGB2GRAY).astype(np.float32)
    k = int(max(7, round(2.2 * px_per_mm))) | 1
    bg = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    # Contraste RELATIVO al papel: una sombra oscurece el papel y las lineas en la
    # misma proporcion, asi que en la zona sombreada la cuadricula no pasa por trazo.
    bg = cv2.GaussianBlur(bg, (0, 0), 2)
    d = np.clip((bg - gray) / np.maximum(bg, 40.0) * 255.0, 0, 255)
    inside = cv2.dilate(mask_r, np.ones((15, 15), np.uint8)) > 0
    vals = d[inside & (d > 6)]
    if vals.size < 100:
        return np.zeros(gray.shape, np.uint8)
    thr, _ = cv2.threshold(np.clip(vals, 0, 255).astype(np.uint8).reshape(-1, 1), 0, 255,
                           cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    # Que tan oscuras estan impresas las lineas de la cuadricula: son las rectas
    # largas del mapa de contraste bajo. El trazo tiene que ser mas oscuro que ellas
    # (en algunos papeles la cuadricula gruesa sale casi negra en la foto).
    low = ((d > 12) & inside).astype(np.uint8)
    # 30 mm: las lineas de la cuadricula cruzan la hoja; un QRS alto (15-20 mm) o
    # un tramo plano del trazo no llegan a eso y no deben contar como cuadricula.
    Lg = int(round(30 * px_per_mm))
    hl = cv2.morphologyEx(cv2.morphologyEx(low, cv2.MORPH_CLOSE, np.ones((1, 5), np.uint8)),
                          cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (Lg, 1)))
    vl = cv2.morphologyEx(cv2.morphologyEx(low, cv2.MORPH_CLOSE, np.ones((5, 1), np.uint8)),
                          cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, Lg)))
    on_lines = ((hl | vl) > 0) & (low > 0)
    # El trazo es lo mas oscuro de la hoja. Sobre una recta larga tambien caen
    # pedazos de trazo (un tramo plano apoyado en una linea): para medir la
    # cuadricula se descartan los pixeles casi tan oscuros como el trazo.
    trace_level = float(np.percentile(vals, 99.5))
    gl = d[on_lines & (d < 0.8 * trace_level)]
    grid_level = float(np.percentile(gl, 85)) if gl.size > 500 else 0.0
    # Umbral: por encima de las lineas gruesas, a un tercio del camino hacia el trazo.
    thr = max(float(thr), 1.15 * grid_level, grid_level + 0.35 * (trace_level - grid_level), 18.0)
    ink = ((d > thr) & inside).astype(np.uint8)
    # Rectas largas: cuadricula gruesa, pliegues, bordes de la hoja, separadores.
    # 35 mm: mas largo que cualquier tramo plano de un trazo (1.4 s), mas corto que
    # las lineas de la cuadricula, que cruzan la hoja.
    L = int(round(35 * px_per_mm))
    hl = cv2.morphologyEx(ink, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (L, 1)))
    vl = cv2.morphologyEx(ink, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, L)))
    lines = cv2.dilate(hl | vl, np.ones((3, 3), np.uint8))
    # Donde el trazo cruza una linea de la cuadricula, el pedazo de linea pegado al
    # trazo pasa el umbral y deja un pico falso. En el mapa de contraste bajo esas
    # lineas se ven continuas de un lado a otro de la hoja: se quitan de ahi (el
    # hueco de 1-2 px que queda en el trazo lo cruza el seguimiento).
    # Solo las lineas GRUESAS (las mas oscuras) y solo las verticales: una
    # horizontal continua puede ser el propio trazo en su linea base, y si la
    # cuadricula fina tambien es continua, quitarla cortaria el trazo cada 1 mm.
    Lv = int(round(30 * px_per_mm))
    strong = ((d > max(12.0, 0.8 * grid_level)) & inside).astype(np.uint8)
    strong = cv2.morphologyEx(strong, cv2.MORPH_CLOSE, np.ones((3, 1), np.uint8))
    grid_v = cv2.morphologyEx(strong, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, Lv)))
    cols_hit = grid_v.any(axis=0).sum() / max(1, inside.any(axis=0).sum())
    if cols_hit <= 0.3:
        lines |= cv2.dilate(grid_v, np.ones((1, 3), np.uint8))
    ink = ink & (1 - lines)
    # Motas (puntos de la cuadricula fina, ruido): componentes de menos de ~1 mm.
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    small = np.maximum(st[:, cv2.CC_STAT_WIDTH], st[:, cv2.CC_STAT_HEIGHT]) < max(3, 1.0 * px_per_mm)
    small[0] = False
    ink[small[lab]] = 0
    return ink


# -----------------------------------------------------------------------------
# 4) Filas de trazo
# -----------------------------------------------------------------------------

@dataclass
class TraceRow:
    """Una fila de trazo seguida de izquierda a derecha (imagen enderezada)."""
    base: np.ndarray        # linea base (isoelectrica) por columna, px
    y: np.ndarray           # centro del trazo por columna (NaN = sin tinta)
    top: np.ndarray         # extremo superior del tramo elegido
    bot: np.ndarray         # extremo inferior
    x0: int                 # primera columna con trazo
    x1: int                 # ultima columna con trazo (exclusiva)
    continuity: float = 0.0  # fraccion de columnas cuyo tramo toca al de la anterior


def _smooth(v: np.ndarray, k: int) -> np.ndarray:
    k = max(1, int(k))
    return np.convolve(v, np.ones(k) / k, mode="same")


def find_rows(ink: np.ndarray, mask_r: np.ndarray, px_per_mm: float, n_strips: int = 8):
    """Lineas base de las filas de trazo.

    Devuelve una lista de arreglos (y de la linea base en cada columna) de arriba
    abajo. En cada franja vertical la linea base es donde mas tinta hay (el
    trazo pasa la mayor parte del tiempo en la isoelectrica); unir las franjas
    sigue la inclinacion que deja la perspectiva y el quiebre de un pliegue."""
    from scipy.signal import find_peaks

    H, W = ink.shape
    cols = np.nonzero(mask_r.any(axis=0))[0]
    if cols.size == 0:
        return []
    gx0, gx1 = int(cols[0]), int(cols[-1]) + 1
    prof = _smooth(ink[:, gx0:gx1].sum(axis=1).astype(float), 1.5 * px_per_mm)
    if prof.max() <= 0:
        return []
    peaks, _ = find_peaks(prof, height=0.18 * prof.max(), distance=max(3, int(7 * px_per_mm)))
    if len(peaks) == 0:
        return []
    peaks = np.sort(peaks)
    spacing = float(np.median(np.diff(peaks))) if len(peaks) > 1 else 20 * px_per_mm

    edges = np.linspace(gx0, gx1, n_strips + 1).astype(int)
    centers = (edges[:-1] + edges[1:]) / 2.0
    xs_all = np.arange(W)
    rows = []
    for py in peaks:
        ys_strip, xs_strip = [], []
        for a, b, c in zip(edges[:-1], edges[1:], centers):
            lo = int(max(0, py - 0.45 * spacing))
            hi = int(min(H, py + 0.45 * spacing))
            h = _smooth(ink[lo:hi, a:b].sum(axis=1).astype(float), 0.6 * px_per_mm)
            if h.size == 0 or h.max() < 0.5 * px_per_mm:
                continue
            ys_strip.append(lo + float(np.argmax(h)))
            xs_strip.append(c)
        if len(ys_strip) < max(2, n_strips // 3):
            continue
        ys_strip = np.asarray(ys_strip)
        # Una franja con un QRS grande puede dar un maximo fuera de la base: se
        # descartan las que se alejan de la mediana mas de medio espacio entre filas.
        med = np.median(ys_strip)
        ok = np.abs(ys_strip - med) < 0.3 * spacing
        if ok.sum() < 2:
            continue
        rows.append(np.interp(xs_all, np.asarray(xs_strip)[ok], ys_strip[ok]))
    return rows


def _runs(col: np.ndarray, merge_gap: int = 2):
    """Tramos de tinta de una columna: [(top, bot)] con huecos cortos unidos."""
    idx = np.flatnonzero(col)
    if idx.size == 0:
        return []
    splits = np.flatnonzero(np.diff(idx) > merge_gap + 1)
    starts = np.r_[idx[0], idx[splits + 1]]
    ends = np.r_[idx[splits], idx[-1]]
    return list(zip(starts.tolist(), ends.tolist()))


def track_row(ink: np.ndarray, base: np.ndarray, lo: np.ndarray, hi: np.ndarray,
              px_per_mm: float) -> TraceRow | None:
    """Sigue el trazo de una fila con programacion dinamica (Viterbi).

    En cada columna los candidatos son los tramos de tinta entre `lo` y `hi`; el
    costo de pasar de un tramo al siguiente es el hueco vertical entre ellos (un
    trazo continuo no deja huecos) mas una penalizacion leve por alejarse de la
    linea base. Un estado "sin tinta" permite cruzar huecos (tinta borrada por
    quitar una recta de la cuadricula o un reflejo) sin saltar a otra fila."""
    H, W = ink.shape
    GAP = 1.2                 # costo por columna sin tinta (px equivalentes)
    BASE_W = 0.01             # peso de la distancia a la linea base (solo desempata)
    cand = []
    for x in range(W):
        a, b = int(max(0, lo[x])), int(min(H, hi[x]))
        rs = [(a + t, a + u) for t, u in _runs(ink[a:b, x])] if b > a else []
        cand.append(rs)
    has = np.array([len(c) > 0 for c in cand])
    if has.sum() < 20 * px_per_mm:
        return None
    # Extension horizontal del trazo: de la primera a la ultima zona densa.
    dens = _smooth(has.astype(float), 3 * px_per_mm)
    xs = np.flatnonzero(dens > 0.35)
    if xs.size == 0:
        return None
    x0, x1 = int(xs[0]), int(xs[-1]) + 1

    INF = 1e18
    prev_cost = None
    prev_pos = None           # (top, bot) de cada estado; el ultimo es "sin tinta"
    back = []
    for x in range(x0, x1):
        rs = cand[x]
        n = len(rs)
        cost = np.full(n + 1, INF)
        arg = np.zeros(n + 1, int)
        pos = [(t, u) for t, u in rs] + [None]
        basec = [BASE_W * abs((t + u) / 2.0 - base[x]) for t, u in rs]
        if prev_cost is None:
            for i in range(n):
                cost[i] = basec[i]
            cost[n] = GAP
            pos[n] = (base[x], base[x])
        else:
            for i, (t, u) in enumerate(rs):
                best, bj = INF, 0
                for j, pp in enumerate(prev_pos):
                    if prev_cost[j] >= INF:
                        continue
                    pt, pu = pp
                    jump = max(0.0, t - pu - 1, pt - u - 1)
                    c = prev_cost[j] + jump + basec[i]
                    if c < best:
                        best, bj = c, j
                cost[i], arg[i] = best, bj
            j = int(np.argmin(prev_cost))
            cost[n], arg[n] = prev_cost[j] + GAP, j
            pos[n] = prev_pos[j]           # "sin tinta" conserva la ultima posicion
        back.append((arg, pos, n))
        prev_cost, prev_pos = cost, pos
    # Retroceso
    L = x1 - x0
    y = np.full(W, np.nan)
    top = np.full(W, np.nan)
    bot = np.full(W, np.nan)
    j = int(np.argmin(prev_cost))
    for k in range(L - 1, -1, -1):
        arg, pos, n = back[k]
        if j < n:
            t, u = pos[j]
            y[x0 + k] = (t + u) / 2.0
            top[x0 + k], bot[x0 + k] = t, u
        j = int(arg[j]) if k > 0 else j
    # Un trazo es una linea continua; un renglon de texto son letras sueltas.
    t_, b_ = top[x0:x1], bot[x0:x1]
    both = ~np.isnan(t_[1:]) & ~np.isnan(t_[:-1])
    touch = both & (t_[1:] <= b_[:-1] + 2) & (b_[1:] >= t_[:-1] - 2)
    continuity = float(touch.sum() / max(1, (~np.isnan(t_)).sum()))
    return TraceRow(base=base, y=y, top=top, bot=bot, x0=x0, x1=x1, continuity=continuity)


def estimate_px_per_mm(grid: GridField, rgb_r: np.ndarray, mask_r: np.ndarray,
                       prior: float | None = None) -> tuple[float, float, str]:
    """Pixeles por milimetro (x, y) en la imagen enderezada y como se decidio.

    Los bloques miden el paso de las lineas finas (1 mm), de las gruesas (5 mm) o
    a veces el doble de las finas. Cual es cual lo decide un tamano conocido:
    `prior` (px/mm aproximados, p. ej. por el largo de las filas de trazo, que
    miden 10 s = 250 mm) o, si no se da, el ancho de la zona con cuadricula
    (~250-290 mm en un ECG de 12 derivaciones). Despues se afina con el espectro."""
    cols = np.nonzero(mask_r.any(axis=0))[0]
    paper_w = float(cols[-1] - cols[0] + 1) if cols.size else float(rgb_r.shape[1])
    from_rows = prior is not None
    if prior is None:
        prior = paper_w / 275.0
    base = _dominant_period(grid.tile_period[:, 0])
    # Un bloque puede medir 1, 2, 3 o 4 lineas finas, o una gruesa (5).
    cands = [base / k for k in (1.0, 2.0, 3.0, 4.0, 5.0) if base / k >= 2.5]
    guess = min(cands, key=lambda c: abs(np.log(c / prior)))
    if from_rows and abs(np.log(guess / prior)) > np.log(1.15):
        guess = prior        # el largo de las filas manda; el espectro afina
    how = f"bloques {base:.1f}px -> 1 mm = {guess:.2f}px (hoja {paper_w / guess:.0f} mm)"

    chan = grid_channel(rgb_r)
    ys, xs = np.nonzero(mask_r)
    sub = chan[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    m = mask_r[ys.min():ys.max() + 1, xs.min():xs.max() + 1] > 0
    out = []
    for axis in (0, 1):
        prof = (sub * m).sum(axis=axis) / np.maximum(m.sum(axis=axis), 1)
        # Primero las lineas finas; si no se resuelven, las gruesas / 5.
        p1, s1 = _profile_period(prof, guess * 0.88, guess * 1.12)
        p5, s5 = _profile_period(prof, guess * 5 * 0.9, guess * 5 * 1.1)
        if p1 > 0 and s1 >= 0.5 * s5:
            out.append(p1)
        elif p5 > 0:
            out.append(p5 / 5.0)
        else:
            out.append(guess)
    return float(out[0]), float(out[1]), how


def trace_extent(tr: TraceRow, px_per_mm: float) -> tuple[int, int] | None:
    """Donde de verdad hay trazo en la fila: el tramo mas largo en que casi todas
    las columnas tienen un trazo delgado. Fuera quedan los margenes, donde el
    seguimiento solo encuentra pedazos sueltos de cuadricula."""
    t, b = tr.top, tr.bot
    c = (t + b) / 2.0
    has = ~np.isnan(t) & ((b - t) <= 12 * px_per_mm)
    # Un trazo vuelve a su linea base en cada latido; una linea de la cuadricula
    # (que en una zona sombreada puede pasar por tinta) se queda lejos de ella.
    near = has & (np.abs(c - tr.base) <= 3.0 * px_per_mm)
    # Tramos planos borrados junto con las rectas de la cuadricula: si antes y
    # despues del hueco el trazo esta a la misma altura, el hueco es trazo.
    good = has.copy()
    idx = np.flatnonzero(has)
    if idx.size > 1:
        jumps = np.flatnonzero(np.diff(idx) > 1)
        for j in jumps:
            a, b2 = idx[j], idx[j + 1]
            if (b2 - a) <= 40 * px_per_mm and abs(c[b2] - c[a]) <= 1.5 * px_per_mm \
                    and abs(c[a] - tr.base[a]) <= 3.0 * px_per_mm:
                good[a:b2] = True
                near[a:b2] = True
    good[:tr.x0] = False
    good[tr.x1:] = False
    near_d = _smooth(near.astype(float), 12 * px_per_mm) >= 0.15
    on = (_smooth(good.astype(float), 5 * px_per_mm) >= 0.6) & near_d
    idx = np.flatnonzero(on)
    if idx.size == 0:
        return None
    # Tramos, uniendo huecos de hasta 15 mm (el cambio de derivacion, una marca
    # impresa o un reflejo pueden cortar el trazo un poco).
    splits = np.flatnonzero(np.diff(idx) > 15 * px_per_mm)
    starts = np.r_[idx[0], idx[splits + 1]]
    ends = np.r_[idx[splits], idx[-1]] + 1
    k = int(np.argmax(ends - starts))
    return int(starts[k]), int(ends[k])


def _comb_period(profile: np.ndarray, g: float) -> tuple[float, float]:
    """Paso de la cuadricula en un perfil, cerca de `g` (px por mm).

    Autocorrelacion del perfil evaluada en los multiplos de cada paso candidato
    (1, 2, 3... mm y las lineas gruesas cada 5 mm): el paso verdadero hace
    coincidir todos los multiplos a la vez, asi que la estimacion es fina aunque
    las lineas de 1 mm casi no se vean. Devuelve (paso, confianza 0-1)."""
    n = len(profile)
    if n < 20 * g:
        return g, 0.0
    # Quitar solo lo que varia mas lento que las lineas gruesas (5 mm).
    k = max(3, int(round(8 * g))) | 1
    p = profile - np.convolve(profile, np.ones(k) / k, mode="same")
    p = p[k // 2:-(k // 2)] if n > 2 * k else p
    n = len(p)
    F = np.fft.rfft(p - p.mean(), 2 * n)
    ac = np.fft.irfft(F * np.conj(F))[:n]
    if ac[0] <= 0:
        return g, 0.0
    ac /= ac[0]
    idx = np.arange(n)
    best, best_s = g, -1.0
    for P in np.linspace(0.85 * g, 1.15 * g, 241):
        minor = np.arange(1, int(0.6 * n / P) + 1) * P
        major = np.arange(1, int(0.6 * n / (5 * P)) + 1) * 5 * P
        s_minor = float(np.interp(minor, idx, ac).mean()) if minor.size >= 5 else -1.0
        s_major = float(np.interp(major, idx, ac).mean()) if major.size >= 2 else -1.0
        s = max(s_minor, s_major)
        if s > best_s:
            best, best_s = P, s
    return float(best), max(0.0, best_s)


def row_time_axis(rgb_r: np.ndarray, tr: TraceRow, xa: int, xb: int, g: float, half: float,
                  seconds: float | None) -> tuple[np.ndarray, list]:
    """Segundo de la fila en cada columna xa..xb.

    La escala horizontal se mide en varios puntos de la fila (la perspectiva la
    hace crecer o bajar a lo largo de la hoja) y se ajusta una recta. Si
    `seconds` viene dado (la fila abarca 10 s), el eje se reescala para sumarlos."""
    chan = grid_channel(rgb_r)
    H = chan.shape[0]
    xs, ps = [], []
    n_win = 6
    for i in range(n_win):
        a = int(xa + i * (xb - xa) / n_win)
        b = int(xa + (i + 1) * (xb - xa) / n_win)
        y0 = int(max(0, np.nanmedian(tr.base[a:b]) - half))
        y1 = int(min(H, np.nanmedian(tr.base[a:b]) + half))
        sub = chan[y0:y1, a:b].copy()
        # Sin el trazo: se reemplaza por el papel para que no aporte al perfil.
        paper = float(np.percentile(sub, 90)) if sub.size else 0.0
        for x in range(a, b):
            if not np.isnan(tr.top[x]):
                t0, t1 = int(tr.top[x]) - y0 - 2, int(tr.bot[x]) - y0 + 3
                sub[max(0, t0):max(0, t1), x - a] = paper
        P, conf = _comb_period(sub.mean(axis=0), g)
        if conf > 0.15:
            xs.append((a + b) / 2.0)
            ps.append(P)
    xcols = np.arange(xa, xb, dtype=float)
    if len(xs) >= 3:
        # Interpolacion entre los puntos medidos (no una recta): en una hoja doblada
        # la escala cambia de golpe en el pliegue. Fuera los puntos que se apartan
        # de sus vecinos (una medicion mala).
        xs, ps = np.asarray(xs), np.asarray(ps)
        med = np.array([np.median(ps[max(0, i - 1):i + 2]) for i in range(len(ps))])
        ok = np.abs(ps - med) <= 0.04 * g
        pp = np.clip(np.interp(xcols, xs[ok], ps[ok]), 0.8 * g, 1.2 * g) if ok.sum() >= 2 \
            else np.full(xcols.shape, float(np.median(ps)))
    else:
        pp = np.full(xcols.shape, g)
    dt = 1.0 / (pp * MM_PER_S)
    t = np.concatenate([[0.0], np.cumsum(dt)[:-1]])
    if seconds:
        t *= seconds / (t[-1] + dt[-1])
    return t, list(zip(np.round(xs, 1).tolist() if len(xs) else [], np.round(ps, 3).tolist() if len(ps) else []))




def row_quality(tr: TraceRow, mask_r: np.ndarray, px_per_mm: float) -> dict:
    """Cobertura del trazo seguido, cuanto cae dentro del papel y que tan delgado es.

    Un renglon de texto puede verse continuo, pero sus letras miden 2-3 mm de alto
    en casi todas las columnas; un trazo es una linea fina salvo en los QRS."""
    xs = np.arange(tr.x0, tr.x1)
    got = ~np.isnan(tr.y[tr.x0:tr.x1])
    ys = np.clip(np.nan_to_num(tr.base[tr.x0:tr.x1]).astype(int), 0, mask_r.shape[0] - 1)
    inside = mask_r[ys, np.clip(xs, 0, mask_r.shape[1] - 1)] > 0
    h = (tr.bot - tr.top)[tr.x0:tr.x1]
    h = h[~np.isnan(h)]
    thin = float((h <= 1.0 * px_per_mm).mean()) if h.size else 0.0
    # Excursion maxima respecto a la base (mm): los QRS llegan a varios mm; las
    # letras de un renglon de texto se quedan en ~2.5 mm.
    exc = np.abs(np.r_[tr.top[tr.x0:tr.x1], tr.bot[tr.x0:tr.x1]] - np.r_[tr.base[tr.x0:tr.x1], tr.base[tr.x0:tr.x1]])
    exc = exc[~np.isnan(exc)]
    reach = float(np.percentile(exc, 99.5) / px_per_mm) if exc.size else 0.0
    return {"coverage": float(got.mean()) if got.size else 0.0,
            "inside": float(inside.mean()) if inside.size else 0.0,
            "thin": thin, "reach_mm": reach}




# -----------------------------------------------------------------------------
# 5) Pulso de calibracion y formato de la hoja
# -----------------------------------------------------------------------------

GAINS_MM_PER_MV = (10.0, 5.0, 20.0, 2.5)   # ganancias que imprimen los equipos


def find_pulse(ink: np.ndarray, tr: TraceRow, px_per_mm: float) -> tuple | None:
    """Pulso de calibracion al inicio de la fila: un rectangulo de 1 mV de alto y
    2-7 mm de ancho sobre la linea base. Mide 10 mm con la ganancia normal, pero
    hay equipos que imprimen a 5, 20 o 2.5 mm/mV (el Mindray del hospital, a
    2.5). Se busca por su forma en la tinta, entre 15 mm antes y 15 mm despues del
    inicio del trazo, probando cada ganancia.

    Devuelve (x_inicio, x_fin, alto en px, ganancia en mm/mV) o None."""
    H, W = ink.shape
    p = px_per_mm
    a = int(max(0, tr.x0 - 15 * p))
    b = int(min(W, tr.x0 + 15 * p))
    if b - a < 4 * p:
        return None
    # Linea base AQUI (con perspectiva la fila no esta a la misma altura en toda la
    # hoja, y un pulso de 2.5 mm no tolera ni 2 mm de error).
    base = float(np.nanmedian(tr.base[a:b]))
    for g in GAINS_MM_PER_MV:
        y0, y1 = int(base - (1.3 * g + 1) * p), int(base + 1.5 * p)
        if y0 < 0:
            continue
        win = ink[y0:y1, a:b] > 0
        # Bordes: columnas con tinta casi continua entre el 65 % y el 15 % del alto.
        m0, m1 = int((base - 0.65 * g * p) - y0), int((base - 0.15 * g * p) - y0)
        if m1 - m0 < 2:
            continue
        tall = win[m0:m1].sum(axis=0) >= 0.8 * (m1 - m0)
        idx = np.flatnonzero(tall)
        if idx.size < 2:
            continue
        splits = np.flatnonzero(np.diff(idx) > 1)
        groups = list(zip(np.r_[idx[0], idx[splits + 1]], np.r_[idx[splits], idx[-1]] + 1))
        groups = [gr for gr in groups if (gr[1] - gr[0]) <= 1.2 * p]
        found = _pulse_between(win, groups, base - y0, m1, p, g)
        if found is not None:
            ls, re, height = found
            return a + int(ls), a + int(re), height, g
    return None


def _pulse_between(win, groups, base_w, m1, p, g):
    """Primer par de bordes que forma un pulso de `g` mm: misma altura, meseta
    arriba y hueco por dentro. Devuelve (x_izq, x_der, alto en px) o None."""
    def top_of(x0_, x1_):
        rows_ = np.flatnonzero(win[:m1, x0_:x1_].any(axis=1))
        return int(rows_[0]) if rows_.size else None

    band = max(1, int(round(min(1.0, 0.25 * g) * p)))
    for (ls, le), (rs, re) in zip(groups[:-1], groups[1:]):
        width = (re - ls) / p
        if not (1.5 <= width <= 7.5):
            continue
        tl, trt = top_of(ls, le), top_of(rs, re)
        if tl is None or trt is None or abs(tl - trt) > max(2, 0.2 * g * p):
            continue
        # La meseta: la fila con mas tinta entre los dos bordes, cerca de sus puntas.
        lo_, hi_ = max(0, min(tl, trt) - band), max(tl, trt) + band + 1
        counts = win[lo_:hi_, le:rs].sum(axis=1)
        if counts.size == 0:
            continue
        ytop = lo_ + int(np.argmax(counts))
        height = (base_w - ytop) / p
        if not (0.7 * g <= height <= 1.2 * g):
            continue
        # Meseta arriba entre los dos bordes, y hueco por dentro.
        # (la mitad basta: quitar las rectas verticales de la cuadricula le abre
        # huecos a la meseta cuando cae sobre una)
        mid = win[max(0, ytop - band):ytop + band + 1, le:rs]
        if mid.shape[1] == 0 or mid.any(axis=0).mean() < 0.5:
            continue
        # (sin la columna pegada a cada borde: las lineas del pulso miden 2-3 px)
        inner = win[ytop + max(2, int(0.15 * g * p)):m1, le + 1:rs - 1]
        if inner.size and inner.mean() > 0.25:
            continue
        # Alto del pulso: de la meseta al pie de los bordes.
        feet = [np.flatnonzero(win[:, x0_:x1_].any(axis=1)) for x0_, x1_ in ((ls, le), (rs, re))]
        bottom = float(np.median([f[-1] for f in feet if f.size])) if any(f.size for f in feet) else base_w
        return ls, re, float(bottom - ytop)
    return None


# Formatos por numero de filas. Cada fila: lista de derivaciones que se reparten
# el ancho en partes iguales (el tiempo avanza de izquierda a derecha).
LAYOUTS = {
    "3x4": [["I", "aVR", "V1", "V4"], ["II", "aVL", "V2", "V5"], ["III", "aVF", "V3", "V6"]],
    "6x2": [["I", "V1"], ["II", "V2"], ["III", "V3"], ["aVR", "V4"], ["aVL", "V5"], ["aVF", "V6"]],
    "12x1": [[l] for l in ("I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6")],
}


def choose_layout(n_rows: int, switch_quarters: float) -> tuple[str, int] | None:
    """(formato, filas de ritmo) segun el numero de filas.

    Con 6 filas hay dos lecturas posibles (3x4 + 3 ritmos o 6x2): decide si las
    primeras filas cambian de derivacion en 1/4 y 3/4 del ancho."""
    if n_rows == 6:
        # switch_quarters = (cambio de latido a 1/4 y 3/4 en las 3 filas de arriba)
        #                 - (cambio a la mitad en las 3 de abajo).
        # En 3x4 + 3 ritmos arriba cambia de derivacion y abajo son tiras continuas;
        # en 6x2 al reves. Umbrales medidos en 24 hojas sinteticas de 6 filas. En la
        # franja de en medio no se adivina: nombrar mal las derivaciones es peor
        # que pedir otra foto.
        if switch_quarters >= 0.45:
            return ("3x4", 3)
        if switch_quarters <= -0.3:
            return ("6x2", 0)
        return None
    # 12x1 (una derivacion por fila) no se lee: las filas quedan tan juntas que los
    # QRS se enciman y cualquier fila perdida cambiaria el nombre de las demas.
    table = {3: ("3x4", 0), 4: ("3x4", 1), 5: ("3x4", 2), 7: ("6x2", 1), 8: ("6x2", 2)}
    return table.get(n_rows)


def morphology_switch(rows: list, px_per_mm: float, fracs=(0.25, 0.75)) -> float:
    """Que tanto cambia la forma del trazo en 1/4 y 3/4 del ancho de las primeras filas.

    En 3x4 la fila de DI pasa a aVR a los 2.5 s (y DII a aVL, DIII a aVF): la
    amplitud de los QRS cambia de golpe. En 6x2 la misma derivacion sigue hasta los 5 s."""
    from scipy.signal import find_peaks

    mm = px_per_mm

    def beat(seg):
        """Latido mediano de un tramo (px): alineado en el maximo de pendiente."""
        if seg.size < 12 * mm:
            return None
        d = np.gradient(_smooth(seg, max(1, int(0.3 * mm))))
        e = _smooth(d ** 2, max(1, int(2 * mm)))
        pk, _ = find_peaks(e, height=0.3 * e.max(), distance=int(6 * mm))
        pre, post = int(4 * mm), int(8 * mm)
        segs = [seg[p - pre:p + post] for p in pk if p - pre >= 0 and p + post <= seg.size]
        return np.median(np.stack(segs), axis=0) if segs else None

    votes = []
    for tr in rows:
        W = tr.x1 - tr.x0
        sig = np.nan_to_num(tr.base - tr.y)
        for fr in fracs:
            c = tr.x0 + int(fr * W)
            w = int(min(0.22 * W, 55 * mm))
            left, right = beat(sig[c - w:c - int(1.5 * mm)]), beat(sig[c + int(1.5 * mm):c + w])
            if left is None or right is None:
                continue
            r = float(np.corrcoef(left, right)[0, 1])
            ratio = float(np.ptp(left) / max(1e-6, np.ptp(right)))
            ratio = max(ratio, 1 / max(ratio, 1e-6))
            # La misma derivacion da latidos casi identicos; otra, no (aVR sale
            # invertida respecto a DI aunque tenga la misma amplitud).
            votes.append((r < 0.7) or (ratio > 1.8))
    return float(np.mean(votes)) if votes else 0.0


def lead_marks(ink: np.ndarray, rows: list, starts: list, ends: list, px_per_mm: float,
               fracs=(0.25, 0.75)) -> float:
    """Fraccion de las posiciones `fracs` (del largo de la fila) donde hay una marca
    de cambio de derivacion: la raya vertical o el nombre ("aVR", "V1") que los
    equipos imprimen donde empieza cada derivacion, fuera del trazo.

    Una tira de ritmo no tiene marcas en medio. Se compara con la tinta fuera del
    trazo en 1/8, 3/8, 5/8 y 7/8 del largo, donde ningun formato cambia de
    derivacion. No depende de la amplitud del trazo (a 2.5 mm/mV los latidos
    miden 2-3 mm y su forma casi no distingue una derivacion de otra)."""
    p = px_per_mm
    H, W = ink.shape

    def off_trace(tr, xc):
        base = _row_y(tr)
        a, b = int(max(0, xc - 2 * p)), int(min(W, xc + 5 * p))
        y0, y1 = int(max(0, base - 9 * p)), int(min(H, base + 5 * p))
        win = ink[y0:y1, a:b] > 0
        if win.size == 0:
            return 0.0
        win = win.copy()
        for x in range(a, b):
            t_, b_ = tr.top[x], tr.bot[x]
            if np.isnan(t_):
                t_ = b_ = base
            win[max(0, int(t_ - 0.7 * p) - y0):max(0, int(b_ + 0.7 * p) - y0 + 1), x - a] = False
        return float(win.sum()) / p          # mm de raya (o de letra) fuera del trazo

    votes = []
    for tr, xa, xb in zip(rows, starts, ends):
        span = xb - xa
        if span < MIN_ROW_MM * p:
            continue
        ctrl = float(np.median([off_trace(tr, xa + f * span) for f in (0.125, 0.375, 0.625, 0.875)]))
        for f in fracs:
            votes.append(off_trace(tr, xa + f * span) >= max(6.0, 4.0 * ctrl))
    return float(np.mean(votes)) if votes else 0.0




# -----------------------------------------------------------------------------
# 6) Lectura completa
# -----------------------------------------------------------------------------

MIN_ROW_MM = 20.0          # tramo minimo seguido (el largo final se iguala entre filas)
MIN_COVERAGE = 0.5
MIN_CONTINUITY = 0.93      # trazos 0.94-1.00; renglones de texto 0.84-0.89 (medido)
MIN_INSIDE = 0.3
MIN_THIN = 0.4             # fraccion de columnas con trazo de <= 1 mm de grueso
MIN_REACH_MM = 1.2         # algun QRS de la fila se aleja al menos 1.2 mm de la base
ROW_GAP = 0.8              # dos filas a menos de 0.8 veces la separacion normal: una sobra
                           # (filas reales medidas: 0.9-1.0 de la separacion mediana)


@dataclass
class LeadTrace:
    """Una derivacion leida de la foto, en unidades reales (s, mV) a resolucion nativa."""
    name: str
    t: np.ndarray            # s desde el inicio de la derivacion
    v: np.ndarray            # mV (centro del trazo, respecto a la mediana)
    v_top: np.ndarray        # mV del extremo superior del trazo (picos)
    v_bot: np.ndarray        # mV del extremo inferior
    box_work: tuple          # (x0, y0, x1, y1) en la imagen enderezada
    row: int
    start_s: float = 0.0     # segundo de la hoja en que empieza (reloj comun a todas las filas)
    v_center: np.ndarray | None = None   # alias de v (centro del trazo), para mediciones de tiempo
    px_per_mm: tuple = (0.0, 0.0)        # escala local de la zona de esta derivacion


@dataclass
class PhotoRead:
    ok: bool
    reason: str | None = None
    detail: str = ""
    layout: str | None = None
    rhythm_rows: int = 0
    px_per_mm: tuple = (0.0, 0.0)
    angle_deg: float = 0.0
    leads: dict = field(default_factory=dict)       # nombre -> LeadTrace
    rhythm: list = field(default_factory=list)      # [LeadTrace] tiras de ritmo (10 s)
    rows: list = field(default_factory=list)        # [TraceRow]
    pulses: list = field(default_factory=list)      # [(x0, x1, alto px, mm/mV) | None]
    gain: float = MM_PER_MV                         # mm/mV de la hoja (por los pulsos)
    grid: GridField | None = None
    work_rgb: np.ndarray | None = None              # imagen enderezada
    M: np.ndarray | None = None                     # trabajo -> enderezada
    factor: float = 1.0                             # trabajo / original
    notes: list = field(default_factory=list)
    candidates: list = field(default_factory=list)  # filas candidatas y sus medidas (diagnostico)
    H: np.ndarray | None = None                     # foto original -> imagen de trabajo (3x3)
    manual: dict | None = None                      # distribucion que marco el medico

    def points_to_original(self, pts) -> np.ndarray:
        """Puntos (x, y) de la imagen de trabajo -> puntos de la foto original."""
        pts = np.asarray(pts, np.float64).reshape(-1, 1, 2)
        return cv2.perspectiveTransform(pts, np.linalg.inv(self.H)).reshape(-1, 2)

    def to_original(self, box):
        """Recuadro en la imagen de trabajo -> recuadro que lo contiene en la foto original."""
        x0, y0, x1, y1 = box
        back = self.points_to_original([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
        return (int(back[:, 0].min()), int(back[:, 1].min()),
                int(np.ceil(back[:, 0].max())), int(np.ceil(back[:, 1].max())))


def _interp_nan(a: np.ndarray) -> np.ndarray:
    a = a.astype(float).copy()
    ok = ~np.isnan(a)
    if ok.sum() == 0:
        return np.zeros_like(a)
    if ok.sum() < len(a):
        idx = np.arange(len(a))
        a[~ok] = np.interp(idx[~ok], idx[ok], a[ok])
    return a


def _seen(tr: TraceRow, px_per_mm: float) -> np.ndarray:
    """Columnas donde la fila tiene trazo. Un hueco entre dos puntos a la misma
    altura y cerca de la linea base es un tramo plano que se borro junto con las
    rectas largas (una pausa de un bloqueo AV mide mas de 35 mm): cuenta como trazo
    si no pasa de 50 mm (2 s). Una derivacion tapada de verdad (una sombra de mas
    de 2 s, un dedo) queda sin trazo."""
    has = ~np.isnan(tr.y)
    good = has.copy()
    idx = np.flatnonzero(has)
    if idx.size > 1:
        for j in np.flatnonzero(np.diff(idx) > 1):
            a, b = idx[j], idx[j + 1]
            if (b - a) <= 50 * px_per_mm and abs(tr.y[b] - tr.y[a]) <= 1.5 * px_per_mm                     and abs(tr.y[a] - tr.base[a]) <= 3.0 * px_per_mm:
                good[a:b] = True
        # Lo mismo al final o al inicio de la fila (la pausa cae en la orilla).
        L, F, n = int(idx[-1]), int(idx[0]), int(50 * px_per_mm)
        if abs(tr.y[L] - tr.base[L]) <= 1.5 * px_per_mm:
            good[L:L + n] = True
        if abs(tr.y[F] - tr.base[F]) <= 1.5 * px_per_mm:
            good[max(0, F - n):F] = True
    return good


def _row_y(tr: TraceRow) -> float:
    return float(np.nanmedian(tr.base[tr.x0:tr.x1]))


def _select_rows(rows: list, quals: list, px_per_mm: float) -> list:
    """Filas de trazo verdaderas, de arriba abajo.

    Fuera: las cortas, las que son texto (poca continuidad), las que caen fuera
    del papel y, de dos filas demasiado juntas, la de peor cobertura."""
    keep = []
    for tr, q in zip(rows, quals):
        ext = (tr.x1 - tr.x0) / px_per_mm
        why = ("corta" if ext < MIN_ROW_MM else "cobertura" if q["coverage"] < MIN_COVERAGE
               else "fuera" if q["inside"] < MIN_INSIDE else "continuidad" if tr.continuity < MIN_CONTINUITY
               else "gruesa" if q["thin"] < MIN_THIN else "plana" if q["reach_mm"] < MIN_REACH_MM else "")
        q["why"] = why
        if not why:
            keep.append((tr, q))
    if len(keep) < 2:
        return [tr for tr, _ in keep]
    keep.sort(key=lambda z: _row_y(z[0]))
    ys = np.array([_row_y(tr) for tr, _ in keep])
    # Separacion entre filas: dos candidatas pueden haber seguido el MISMO trazo
    # (quedan a pocos px); esas diferencias no cuentan para la separacion normal.
    diffs = np.diff(ys)
    big = diffs[diffs > 10 * px_per_mm]
    pitch = float(np.median(big)) if big.size else float(np.median(diffs))
    def score(tr, q):
        # De dos filas encimadas gana la que parece trazo: larga, seguida y con QRS
        # (un renglon de texto o el borde de la cuadricula no tienen QRS).
        ext = min((tr.x1 - tr.x0) / px_per_mm, SHEET_MM)
        return q["coverage"] * tr.continuity * ext * min(q["reach_mm"], 5.0)

    out = [keep[0]]
    for (tr, q), y in zip(keep[1:], ys[1:]):
        if y - _row_y(out[-1][0]) < ROW_GAP * pitch:
            if score(tr, q) > score(*out[-1]):
                out[-1][1]["why"] = "duplicada"
                out[-1] = (tr, q)
            else:
                q["why"] = "duplicada"
            continue
        out.append((tr, q))
    # Fuera solo las MUY cortas: una fila real en su lugar puede haber quedado
    # cortada (su extension se iguala despues a la de las demas filas). Perder una
    # fila correria los nombres de todas las derivaciones de abajo.
    widths = np.array([tr.x1 - tr.x0 for tr, _ in out])
    wmed = float(np.median(widths))
    reach_med = float(np.median([q["reach_mm"] for _, q in out]))
    for k, (tr, q) in enumerate(out):
        w = tr.x1 - tr.x0
        # En el borde (arriba o abajo) una fila mucho mas corta que las demas es un
        # renglon del encabezado o del pie ("25 mm/s 10 mm/mV ..."), no un trazo.
        # (Una fila real del borde puede salir partida en una hoja doblada: por eso
        # solo cuando es MUY corta, o corta y sin QRS; el renglon del pie suele caer
        # ademas demasiado cerca de la ultima fila y ya lo quita ROW_GAP.)
        edge = k in (0, len(out) - 1) and len(out) > 3
        flat = q["reach_mm"] < 0.4 * reach_med
        if w < 0.15 * wmed or (edge and (w < 0.4 * wmed or (w < 0.6 * wmed and flat))):
            q["why"] = "mas corta que las demas"
    return [tr for tr, q in out if not q["why"]]


def _row_spans(rows: list, pulses: list, n_lead_rows: int, px_per_mm: float):
    """Inicio y fin del trazo de cada fila.

    El trazo empieza despues del pulso de calibracion y no puede empezar antes de
    que terminen los pulsos de las otras filas. Los equipos imprimen las filas
    alineadas: la que se sale mas de 4 mm de la mediana de su bloque se lleva a
    la mediana."""
    gap = int(round(1.0 * px_per_mm))
    starts = [pu[1] + gap if pu else tr.x0 for tr, pu in zip(rows, pulses)]
    ends = [tr.x1 for tr in rows]
    pulse_ends = [pu[1] + gap for pu in pulses if pu]
    if pulse_ends:
        floor = int(np.median(pulse_ends))
        starts = [max(s, floor) if pu is None else s for s, pu in zip(starts, pulses)]
    # Entre el pulso y el trazo suele haber un hueco en blanco (a veces con el
    # nombre de la derivacion encima): la fila empieza en la primera tinta real.
    win = max(3, int(3 * px_per_mm))
    for i, tr in enumerate(rows):
        s = starts[i]
        # Si despues del pulso hay un "pie" corto y luego un hueco, el trazo
        # empieza despues del hueco.
        seg = np.isnan(tr.top[s:s + int(8 * px_per_mm)])
        gap_len = int(0.8 * px_per_mm)
        runs = np.flatnonzero(np.convolve(seg.astype(int), np.ones(gap_len, int), "valid") == gap_len)
        if runs.size:
            s = s + int(runs[0])
        lim = min(tr.x1 - win, s + int(12 * px_per_mm))
        while s < lim and np.mean(~np.isnan(tr.top[s:s + win])) < 0.6:
            s += 1
        starts[i] = s
    tol = 4 * px_per_mm
    # Por bloques (derivaciones, ritmo), porque con perspectiva las filas de abajo
    # pueden salir mas largas que las de arriba. Pero si un bloque no se pone de
    # acuerdo consigo mismo (dos de sus tres filas se alargaron sobre el borde curvo
    # de la hoja), manda la mediana de toda la hoja.
    sheet_s, sheet_e = float(np.median(starts)), float(np.median(ends))
    for block in (range(0, min(n_lead_rows, len(rows))), range(n_lead_rows, len(rows))):
        block = list(block)
        if len(block) < 2:
            continue
        bs, be = [starts[i] for i in block], [ends[i] for i in block]
        ms = float(np.median(bs)) if np.ptp(bs) <= 2 * tol or len(block) < 3 else sheet_s
        me = float(np.median(be)) if np.ptp(be) <= 2 * tol or len(block) < 3 else sheet_e
        for i in block:
            if abs(starts[i] - ms) > tol:
                starts[i] = int(ms)
            if abs(ends[i] - me) > tol:
                ends[i] = int(me)
    # Filas partidas (una sombra, un dedo, un pliegue): el tramo mas largo no llega
    # a los 10 s de la hoja, y cortarlo por tiempo correria las derivaciones. En la
    # hoja todas las filas empiezan y terminan a la misma altura del papel: la fila
    # partida toma el inicio y el fin de la fila completa mas cercana (su trazo
    # sigue ahi aunque tenga huecos; si falta de verdad, la derivacion sale vacia).
    full_len = SHEET_MM * px_per_mm
    spans = np.array(ends, float) - np.array(starts, float)
    full = np.flatnonzero(np.abs(spans / full_len - 1) < 0.12)
    if full.size:
        for i in range(len(rows)):
            if i not in full:
                j = int(full[np.argmin(np.abs(full - i))])
                starts[i], ends[i] = starts[j], ends[j]
    return starts, ends


def read_photo(rgb: np.ndarray, manual: dict | None = None, _prior: float | None = None) -> PhotoRead:
    """Lee una foto (RGB uint8) de un ECG impreso. Ver el docstring del modulo.

    `manual`: distribucion que marco el medico (ecg_grid.validate_layout): esquinas
    de la cuadricula en la foto y divisiones de filas y columnas de un 3x4 + ritmo."""
    if manual is not None:
        return _read_manual(rgb, manual)
    w, f = working_image(rgb)
    grid = find_grid(w)
    if grid is None:
        return PhotoRead(ok=False, reason="no_grid",
                         detail="No se encontro el papel milimetrico de un electrocardiograma.")
    wr, M = derotate(w, grid.angle_deg)
    mr = cv2.warpAffine(grid.mask, M, (wr.shape[1], wr.shape[0]), flags=cv2.INTER_NEAREST)
    pxx, pxy, how = estimate_px_per_mm(grid, wr, mr, prior=_prior)
    Hw = np.vstack([M, [0.0, 0.0, 1.0]]) @ np.diag([f, f, 1.0])
    res = PhotoRead(ok=False, grid=grid, work_rgb=wr, M=M, factor=f, angle_deg=grid.angle_deg,
                    px_per_mm=(pxx, pxy), notes=[how], H=Hw)
    ink = trace_ink(wr, mr, (pxx + pxy) / 2.0)
    bases = find_rows(ink, mr, pxy)
    tracked, quals = [], []
    for i, b in enumerate(bases):
        up = bases[i - 1] if i > 0 else b - 40 * pxy
        dn = bases[i + 1] if i + 1 < len(bases) else b + 40 * pxy
        lo = np.maximum(b - 0.8 * (b - up), b - 25 * pxy)
        hi = np.minimum(b + 0.8 * (dn - b), b + 25 * pxy)
        tr = track_row(ink, b, lo, hi, pxy)
        if tr is None:
            continue
        ext = trace_extent(tr, pxy)
        if ext is None:
            continue
        tr.x0, tr.x1 = ext
        tracked.append(tr)
        quals.append(row_quality(tr, mr, pxy))
    rows = _select_rows(tracked, quals, pxx)
    res.candidates = [{"y": round(_row_y(tr)), "mm": round((tr.x1 - tr.x0) / pxx), "cont": round(tr.continuity, 2),
                       **{k: (round(v, 2) if isinstance(v, float) else v) for k, v in q.items()}}
                      for tr, q in zip(tracked, quals)]
    res.rows = rows
    if len(rows) < 3:
        res.reason = "no_traces"
        res.detail = f"Se encontraron {len(rows)} filas de trazo; un ECG de 12 derivaciones tiene al menos 3."
        return res

    # Comprobacion de escala: en los formatos que se leen cada fila abarca 10 s
    # (250 mm). Si la escala de la cuadricula no cuadra con el largo de las filas
    # (se tomo la linea gruesa por la fina, o solo se vio parte de la hoja), se
    # vuelve a leer con la escala que dan las filas.
    # Solo si las filas se leyeron enteras: si salieron partidas (una hoja doblada),
    # su largo no dice nada de la escala.
    lens = np.array([tr.x1 - tr.x0 for tr in rows], float)
    whole = np.abs(lens / np.median(lens) - 1) < 0.05
    row_prior = float(np.median(lens[whole])) / 255.0 if whole.sum() >= 3 else None
    # ...y solo si con esa escala el papel milimetrico mide lo que mide una hoja
    # de ECG (la cuadricula no pasa de ~330 mm de ancho).
    cols = np.nonzero(mr.any(axis=0))[0]
    if row_prior and cols.size and (cols[-1] - cols[0]) / row_prior > 340:
        row_prior = None
    if _prior is None and row_prior and abs(np.log(row_prior / pxx)) > np.log(1.3):
        again = read_photo(rgb, _prior=row_prior)
        again.notes.insert(0, f"escala corregida por el largo de las filas ({pxx:.2f} -> {again.px_per_mm[0]:.2f} px/mm)")
        return again
    gaps = np.diff([_row_y(tr) for tr in rows])
    # Filas igual de espaciadas (las de ritmo pueden estar un poco mas separadas).
    # Si no, falta alguna y los nombres de las derivaciones saldrian corridos.
    if gaps.max() > 1.6 * gaps.min():
        res.reason = "rows_irregular"
        res.detail = "Las filas de trazo no estan igual de espaciadas: falta leer alguna."
        return res
    # Con 6 filas deciden el formato las marcas impresas donde cambia la derivacion
    # y la forma del latido: en 3x4 + 3 ritmos las filas de arriba cambian en 1/4 y
    # 3/4 y las de abajo son tiras continuas; en 6x2 todas cambian solo a la mitad.
    # Solo si las filas se leyeron enteras: en filas partidas las posiciones de
    # 1/4, 1/2 y 3/4 no caen donde deben y la pista no vale (queda en 0 = ambiguo
    # = se rechaza).
    switch = 0.0
    full = lens >= 0.85 * SHEET_MM * pxx
    if len(rows) == 6 and full.sum() < 2:
        res.reason = "rows_cut"
        res.detail = (f"Solo {int(full.sum())} de 6 filas se ven completas (10 s): algo tapa, dobla "
                      "o corta la hoja y no se distingue el formato.")
        return res
    if len(rows) == 6:
        starts, ends = _row_spans(rows, [find_pulse(ink, tr, pxy) for tr in rows], len(rows), pxx)
        marks = (lead_marks(ink, rows[:3], starts[:3], ends[:3], pxx, (0.25, 0.75))
                 - lead_marks(ink, rows[3:], starts[3:], ends[3:], pxx, (0.5,)))
        shape = morphology_switch(rows[:3], pxx, (0.25, 0.75)) - morphology_switch(rows[3:], pxx, (0.5,))
        switch = marks + shape
        res.notes.append(f"6 filas: marcas {marks:+.2f}, forma del latido {shape:+.2f}")
    lay = choose_layout(len(rows), switch)
    # 7 u 8 filas se leen como 6x2 + ritmo. Si las filas de arriba traen las marcas
    # de un 3x4 (cambio de derivacion en 1/4 y 3/4), sobra una fila (un renglon del
    # pie que paso por trazo) y los nombres saldrian cruzados: no se adivina.
    if lay is not None and lay[0] == "6x2" and len(rows) in (7, 8):
        starts, ends = _row_spans(rows, [find_pulse(ink, tr, pxy) for tr in rows], len(rows), pxx)
        if lead_marks(ink, rows[:3], starts[:3], ends[:3], pxx, (0.25, 0.75)) >= 0.5:
            res.notes.append("las filas de arriba tienen marcas de 3x4")
            lay = None
    if lay is None:
        res.reason = "layout_unknown"
        res.detail = (f"Con {len(rows)} filas la hoja puede ser 3x4 con 3 tiras de ritmo o 6x2, y no se "
                      "distingue con seguridad." if len(rows) == 6 else
                      f"No se reconoce un formato con {len(rows)} filas de trazo (se leen 3x4 y 6x2).")
        return res
    return _assemble(res, ink, rows, pxx, pxy, lay)


def _assemble(res: PhotoRead, ink: np.ndarray, rows: list, pxx: float, pxy: float,
              lay: tuple, col_cuts: list | None = None) -> PhotoRead:
    """Escalas, inicio/fin de cada fila y corte en derivaciones.

    `col_cuts`: posiciones x (imagen de trabajo) donde cambian de derivacion las
    filas 3x4, cuando las marco el medico; si no, se corta por tiempo."""
    wr = res.work_rgb
    pitch = float(np.median(np.diff([_row_y(tr) for tr in rows])))
    pulses = [find_pulse(ink, tr, pxy) for tr in rows]
    res.pulses = pulses
    name, n_rhythm = lay
    res.layout, res.rhythm_rows = name, n_rhythm

    grid_rows = LAYOUTS[name]
    starts, ends = _row_spans(rows, pulses, len(grid_rows), pxx)
    # Escala del TIEMPO: en estos formatos cada fila abarca 10 s, asi que el largo
    # de las filas (ya igualado entre filas) da los px por segundo, y ya incluye
    # la perspectiva a lo largo de la fila. La cuadricula queda de respaldo si las
    # filas no coinciden entre si.
    spans = np.array([ends[i] - starts[i] for i in range(len(rows))], float)
    pps_rows = spans / SHEET_SECONDS
    pps_med = float(np.median(pps_rows))
    ext_ok = bool(pps_med > 0 and np.std(pps_rows) / pps_med < 0.06 and abs(pps_med / (pxx * MM_PER_S) - 1) < 0.2)
    if ext_ok:
        pps = [p if abs(p / pps_med - 1) < 0.05 else pps_med for p in pps_rows]
        res.notes.append(f"tiempo por el largo de las filas: {pps_med / MM_PER_S:.2f} px/mm "
                         f"(cuadricula {pxx:.2f})")
    else:
        pps = [pxx * MM_PER_S] * len(rows)
        pps_med = pxx * MM_PER_S
        res.notes.append(f"tiempo por la cuadricula: {pxx:.2f} px/mm")
    # Las filas de derivaciones abarcan 10 s. Si se leyo bastante menos (una sombra,
    # un dedo o el borde de la foto tapan un extremo), no se sabe donde empieza cada
    # derivacion: cortar por tiempo desde donde empieza lo visible las correria.
    # (Si el medico marco las divisiones, mandan sus marcas.)
    lead_span = float(np.median(spans[:len(grid_rows)])) / (pxx * MM_PER_S)
    if col_cuts is None and lead_span < 0.88 * SHEET_SECONDS:
        res.reason = "rows_cut"
        res.detail = (f"Las filas de trazo se ven de {lead_span:.1f} s y deben abarcar {SHEET_SECONDS:.0f} s: "
                      "algo tapa o corta la hoja.")
        return res
    # Escala del VOLTAJE: el pulso de calibracion mide 1 mV. La ganancia (mm/mV) es
    # la de la mayoria de los pulsos; una distinta de 10 mm/mV necesita al menos dos
    # pulsos que coincidan (un solo "pulso" chico puede ser una onda T). Sin pulsos,
    # 10 mm/mV y la cuadricula (que es cuadrada: si la vertical difiere mucho de la
    # horizontal, la estimacion vertical fallo y se usa la horizontal).
    y_ref = pxy if abs(pxy / (pps_med / MM_PER_S) - 1) < 0.12 else pps_med / MM_PER_S
    fits = [pu for pu in pulses if pu and abs(pu[2] / pu[3] / y_ref - 1) < 0.25]
    gains = [pu[3] for pu in fits]
    gain = max(set(gains), key=gains.count) if gains else MM_PER_MV
    if gain != MM_PER_MV and gains.count(gain) < 2:
        gain = MM_PER_MV
    mv_px = [pu[2] for pu in fits if pu[3] == gain]
    if mv_px:
        mv_rows = [pu[2] if pu in fits and pu[3] == gain else float(np.median(mv_px)) for pu in pulses]
        res.notes.append(f"voltaje por el pulso de calibracion: {gain:g} mm/mV, "
                         f"{np.median(mv_px) / gain:.2f} px/mm")
    else:
        mv_rows = [y_ref * gain] * len(rows)
        res.notes.append(f"voltaje por la cuadricula: {y_ref:.2f} px/mm")
    res.gain = gain
    res.px_per_mm = (pps_med / MM_PER_S, float(np.median(mv_rows)) / gain)

    for r, tr in enumerate(rows):
        xa, xb = starts[r], ends[r]
        if xb - xa < MIN_ROW_MM * pxx:
            continue
        seen = _seen(tr, pxx)
        labels = grid_rows[r] if r < len(grid_rows) else None
        # Eje de tiempo de la fila, con la escala que cambia a lo largo de la hoja.
        half = 0.5 * pitch
        t_row, samples = row_time_axis(wr, tr, xa, xb, pps[r] / MM_PER_S, 0.9 * half,
                                       SHEET_SECONDS if ext_ok else None)
        total = float(t_row[-1] + (t_row[-1] - t_row[-2])) if len(t_row) > 1 else SHEET_SECONDS
        names = labels or ["Extra(II)" if r == len(rows) - 1 else f"Ritmo{r + 1}"]
        n = len(names)
        # Cada derivacion ocupa el mismo TIEMPO (2.5 s en 3x4, 5 s en 6x2), no los
        # mismos pixeles: con perspectiva, el lado lejano de la hoja es mas corto.
        # Si el medico marco donde cambia la derivacion, manda lo que marco.
        if col_cuts is not None and labels is not None and n == len(col_cuts) + 1:
            cuts = [xa] + [int(np.clip(c, xa + 10, xb - 10)) for c in col_cuts] + [xb]
        else:
            cuts = [xa + int(np.searchsorted(t_row, k * total / n)) for k in range(n)] + [xb]
        for k, lab in enumerate(names):
            a, b = cuts[k], cuts[k + 1]
            if b - a < 10:
                continue
            # Derivacion con poco trazo seguido: se avisa en las notas. (No se
            # rechaza: en imagenes limpias del dataset pasa cuando el seguimiento se
            # pierde tras una raya separadora, y el modelo se entreno asi. Las fotos
            # tapadas de verdad ya salieron como rows_cut.)
            cov = float(np.mean(seen[a:b]))
            if cov < 0.4:
                res.notes.append(f"{lab}: poco trazo visible ({cov:.0%})")
            box = (a, int(np.nanmin(tr.base[a:b]) - half), b, int(np.nanmax(tr.base[a:b]) + half))
            ly = mv_rows[r] / gain
            to_mv = 1.0 / mv_rows[r]
            y = _interp_nan(tr.y[a:b])
            top = _interp_nan(np.where(np.isnan(tr.top[a:b]), tr.y[a:b], tr.top[a:b]))
            bot = _interp_nan(np.where(np.isnan(tr.bot[a:b]), tr.y[a:b], tr.bot[a:b]))
            base = tr.base[a:b]
            v = (base - y) * to_mv
            off = float(np.median(v))
            tt = t_row[a - xa:b - xa] - t_row[a - xa]
            lx = (b - a) / max(1e-6, (tt[-1] if tt.size else 1.0) * MM_PER_S)
            lt = LeadTrace(name=lab, t=tt, v=v - off,
                           v_top=(base - top) * to_mv - off, v_bot=(base - bot) * to_mv - off,
                           box_work=box, row=r, start_s=k * SHEET_SECONDS / n,
                           px_per_mm=(lx, ly))
            lt.v_center = lt.v
            if labels is None:
                res.rhythm.append(lt)
            else:
                res.leads[lab] = lt
    if len(res.leads) < 12:
        res.reason = "leads_incomplete"
        res.detail = f"Solo se leyeron {len(res.leads)} de 12 derivaciones."
        return res
    res.ok = True
    return res


# -----------------------------------------------------------------------------
# 7) Senales para el modelo
# -----------------------------------------------------------------------------

N_MODEL_SAMPLES = 500


def to_model_signals(read: PhotoRead, n_samples: int = N_MODEL_SAMPLES) -> dict:
    """Senales en el formato que consume el modelo (el mismo de process_one):
    {derivacion: [{sample_idx, t_seg, voltage_mV, x_px, y_px}]}, 500 muestras por
    derivacion y la tira de ritmo de abajo como "Extra(II)".

    Es la MISMA conversion para entrenar (imagenes del dataset leidas con este
    modulo) y para predecir (fotos): asi el modelo ve lo mismo en los dos casos."""
    out = {}
    items = list(read.leads.items())
    if read.rhythm:
        items.append(("Extra(II)", read.rhythm[-1]))
    for name, lt in items:
        t = np.asarray(lt.t, float)
        if t.size < 4:
            continue
        tn = np.linspace(t[0], t[-1], n_samples)
        v = np.interp(tn, t, np.asarray(lt.v, float))
        x0, y0, x1, y1 = lt.box_work
        xs = np.linspace(x0, x1, n_samples)
        out[name] = [{"sample_idx": i, "t_seg": float(tn[i]), "voltage_mV": float(v[i]),
                      "x_px": int(xs[i]), "y_px": int((y0 + y1) / 2)} for i in range(n_samples)]
    return out


# -----------------------------------------------------------------------------
# 8) Distribucion manual (el medico acomoda la cuadricula y las divisiones)
# -----------------------------------------------------------------------------

def _band_base(ink: np.ndarray, y0: int, y1: int, px_per_mm: float, n_strips: int = 8) -> np.ndarray:
    """Linea base de la fila que va entre y0 y y1: donde mas tinta hay en cada franja."""
    H, W = ink.shape
    y0, y1 = max(0, y0), min(H, y1)
    edges = np.linspace(0, W, n_strips + 1).astype(int)
    xs, ys = [], []
    for a, b in zip(edges[:-1], edges[1:]):
        h = _smooth(ink[y0:y1, a:b].sum(axis=1).astype(float), 0.6 * px_per_mm)
        if h.size and h.max() > 0.5 * px_per_mm:
            xs.append((a + b) / 2.0)
            ys.append(y0 + float(np.argmax(h)))
    if len(xs) < 2:
        return np.full(W, (y0 + y1) / 2.0)
    return np.interp(np.arange(W), xs, ys)


def _read_manual(rgb: np.ndarray, manual: dict) -> PhotoRead:
    """Lectura con la distribucion que marco el medico (formato 3x4 + ritmo).

    La foto se endereza con las cuatro esquinas; cada fila se sigue dentro de la
    franja que marco y las derivaciones cambian donde puso las divisiones."""
    quad = np.asarray(manual["quad"], np.float64).reshape(4, 2)
    rows_fr, cols_fr = [float(v) for v in manual["rows"]], [float(v) for v in manual["cols"]]
    top, bot = np.linalg.norm(quad[1] - quad[0]), np.linalg.norm(quad[2] - quad[3])
    left, right = np.linalg.norm(quad[3] - quad[0]), np.linalg.norm(quad[2] - quad[1])
    Wq = WORK_SIDE
    Hq = int(round(Wq * (left + right) / max(1e-6, top + bot)))
    Hm = cv2.getPerspectiveTransform(np.float32(quad), np.float32([[0, 0], [Wq, 0], [Wq, Hq], [0, Hq]]))
    wr = cv2.warpPerspective(rgb, Hm, (Wq, Hq), flags=cv2.INTER_CUBIC,
                             borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
    mr = np.ones((Hq, Wq), np.uint8)
    grid = find_grid(wr)
    if grid is not None:
        pxx, pxy, how = estimate_px_per_mm(grid, wr, mr)
    else:
        # Sin cuadricula visible: el recuadro de la cuadricula mide ~265 mm de ancho.
        pxx = pxy = Wq / 265.0
        how = "cuadricula no visible: escala por el ancho del recuadro marcado"
    res = PhotoRead(ok=False, grid=grid, work_rgb=wr, factor=1.0, px_per_mm=(pxx, pxy),
                    notes=["distribucion marcada por el medico", how], H=Hm, manual=manual)
    ink = trace_ink(wr, mr, (pxx + pxy) / 2.0)
    edges = [0.0] + rows_fr + [1.0]
    rows = []
    for i in range(4):
        y0, y1 = int(edges[i] * Hq), int(edges[i + 1] * Hq)
        base = _band_base(ink, y0, y1, pxy)
        pad = 0.1 * (y1 - y0)
        tr = track_row(ink, base, np.full(Wq, y0 - pad), np.full(Wq, y1 + pad), pxy)
        if tr is None:
            res.reason = "no_traces"
            res.detail = f"No se encontro trazo en la fila {i + 1} que se marco."
            return res
        ext = trace_extent(tr, pxy)
        if ext is not None:
            tr.x0, tr.x1 = ext
        rows.append(tr)
    res.rows = rows
    return _assemble(res, ink, rows, pxx, pxy, ("3x4", 1), col_cuts=[c * Wq for c in cols_fr])


def layout_for_web(read: PhotoRead) -> dict | None:
    """Distribucion en los terminos que dibuja la web (esquinas en la foto y
    divisiones como fraccion), para que el medico la corrija. Solo existe para
    3x4 + 1 ritmo, el formato que la web sabe acomodar a mano."""
    if read.manual is not None:
        q = np.asarray(read.manual["quad"], float).reshape(4, 2)
        return {"quad": [[round(float(x), 1), round(float(y), 1)] for x, y in q],
                "rows": [round(float(v), 4) for v in read.manual["rows"]],
                "cols": [round(float(v), 4) for v in read.manual["cols"]]}
    if not read.ok or read.layout != "3x4" or read.rhythm_rows != 1:
        return None
    ys = [_row_y(tr) for tr in read.rows]
    pitch = float(np.median(np.diff(ys)))
    xl = min(lt.box_work[0] for lt in read.leads.values()) - 15 * read.px_per_mm[0]
    xr = max(lt.box_work[2] for lt in read.leads.values())
    yt, yb = ys[0] - 0.55 * pitch, ys[-1] + 0.55 * pitch
    quad = read.points_to_original([[xl, yt], [xr, yt], [xr, yb], [xl, yb]])
    return {"quad": [[round(float(x), 1), round(float(y), 1)] for x, y in quad],
            "rows": [round(((ys[i] + ys[i + 1]) / 2 - yt) / (yb - yt), 4) for i in range(3)],
            "cols": [round((read.leads[n].box_work[0] - xl) / (xr - xl), 4) for n in ("aVR", "V1", "V4")]}


# -----------------------------------------------------------------------------
# 9) Imagenes del procesamiento (las muestra la pantalla del estudio)
# -----------------------------------------------------------------------------

LEAD_COLORS = [(229, 72, 77), (245, 158, 11), (47, 107, 237), (124, 58, 237), (14, 165, 233), (22, 163, 74)]


def render_visuals(read: PhotoRead, rgb: np.ndarray) -> dict:
    """{nombre: imagen RGB}: overlay (derivaciones sobre la foto), grid (papel y
    filas encontrados), waveforms (senal en mV contra s) y calibration (escala)."""
    out = {}
    H, W = rgb.shape[:2]
    t = max(2, int(round(max(H, W) / 700)))
    font = cv2.FONT_HERSHEY_SIMPLEX
    fs = max(0.6, max(H, W) / 1600)

    # Derivaciones detectadas: el recuadro de cada una y el trazo seguido.
    ov = rgb.copy()
    for tr in read.rows:
        xs = np.arange(tr.x0, tr.x1, 2)
        ok = ~np.isnan(tr.y[xs])
        if ok.sum() > 2:
            pts = read.points_to_original(np.stack([xs[ok], tr.y[xs][ok]], 1))
            cv2.polylines(ov, [np.int32(pts).reshape(-1, 1, 2)], False, (0, 150, 70), max(1, t - 1), cv2.LINE_AA)
    for k, lt in enumerate(list(read.leads.values()) + read.rhythm):
        x0, y0, x1, y1 = lt.box_work
        poly = read.points_to_original([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
        c = LEAD_COLORS[k % len(LEAD_COLORS)]
        cv2.polylines(ov, [np.int32(poly).reshape(-1, 1, 2)], True, c, t, cv2.LINE_AA)
        name = "Ritmo" if lt.name.startswith("Extra") else lt.name
        cv2.putText(ov, name, tuple(int(v) for v in poly[0] + [6, 26 * fs]), font, fs, c, t, cv2.LINE_AA)
    out["overlay"] = ov

    # Cuadricula ubicada: el borde del papel milimetrico y la linea base de cada fila.
    gr = rgb.copy()
    if read.manual is not None:
        q = np.asarray(read.manual["quad"], float).reshape(-1, 1, 2)
        cv2.polylines(gr, [np.int32(q)], True, (0, 170, 90), t + 1, cv2.LINE_AA)
    elif read.grid is not None and read.M is not None:
        cnts, _ = cv2.findContours(read.grid.mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in cnts:
            pts = c.reshape(-1, 2).astype(np.float64) / read.factor
            cv2.polylines(gr, [np.int32(pts).reshape(-1, 1, 2)], True, (0, 170, 90), t + 1, cv2.LINE_AA)
    for tr in read.rows:
        xs = np.linspace(tr.x0, tr.x1 - 1, 40).astype(int)
        pts = read.points_to_original(np.stack([xs, tr.base[xs]], 1))
        cv2.polylines(gr, [np.int32(pts).reshape(-1, 1, 2)], False, (47, 107, 237), t, cv2.LINE_AA)
    if read.layout:
        txt = f"Formato {read.layout}" + (f" + {read.rhythm_rows} ritmo" if read.rhythm_rows else "")
        cv2.putText(gr, txt, (int(20 * fs), int(40 * fs)), font, fs * 1.2, (0, 120, 60), t + 1, cv2.LINE_AA)
    out["grid"] = gr

    out["waveforms"] = _plot_waveforms(read)

    # Calibracion: inicio de la primera fila, con la escala que se uso.
    if read.rows and read.work_rgb is not None:
        tr = read.rows[0]
        px, py = read.px_per_mm
        y = int(np.nanmedian(tr.base[tr.x0:tr.x1]))
        x0 = int(max(0, tr.x0 - 18 * px))
        ytop = max(0, int(y - 14 * py))
        crop = read.work_rgb[ytop:int(y + 6 * py), x0:int(x0 + 60 * px)].copy()
        if crop.size:
            if read.pulses and read.pulses[0]:
                a, b, h = read.pulses[0][:3]
                cv2.rectangle(crop, (a - x0, int(y - h) - ytop), (b - x0, y - ytop), (229, 72, 77), 2)
            big = cv2.resize(crop, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
            for j, line in enumerate([f"1 mm = {px:.1f} px (tiempo): 1 s = {25 * px:.0f} px",
                                      f"{read.gain:g} mm/mV (voltaje): 1 mV = {read.gain * py:.0f} px"]):
                cv2.putText(big, line, (12, 34 + 34 * j), font, 0.9, (20, 20, 20), 2, cv2.LINE_AA)
            out["calibration"] = big
    return out


def _plot_waveforms(read: PhotoRead) -> np.ndarray:
    """Las 12 derivaciones (y la tira de ritmo) como senal en mV contra segundos."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    order = ["I", "aVR", "V1", "V4", "II", "aVL", "V2", "V5", "III", "aVF", "V3", "V6"]
    n_rows = 4 if read.rhythm else 3
    fig = plt.figure(figsize=(16, 2.3 * n_rows), dpi=90)
    for i, name in enumerate(order):
        lt = read.leads.get(name)
        ax = fig.add_subplot(n_rows, 4, i + 1)
        if lt is not None:
            ax.plot(lt.t, lt.v, color="#1f2937", lw=0.9)
        ax.set_title(name, fontsize=10, loc="left")
        ax.grid(True, color="#f3b4b4", lw=0.5)
        ax.set_ylim(-1.6, 1.6)
        ax.tick_params(labelsize=7)
    if read.rhythm:
        lt = read.rhythm[-1]
        ax = fig.add_subplot(n_rows, 1, n_rows)
        ax.plot(lt.t, lt.v, color="#1f2937", lw=0.8)
        ax.set_title("Ritmo (10 s)", fontsize=10, loc="left")
        ax.grid(True, color="#f3b4b4", lw=0.5)
        ax.set_ylim(-1.6, 1.6)
        ax.set_xlabel("s", fontsize=8)
        ax.tick_params(labelsize=7)
    fig.tight_layout()
    fig.canvas.draw()
    img = np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()
    plt.close(fig)
    return img
