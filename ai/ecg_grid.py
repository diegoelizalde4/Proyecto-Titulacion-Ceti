"""
ecg_grid.py — Capa 2: ubicar la cuadricula ANTES de cualquier otra cosa.

Las capas 3-9 suponen que ya saben donde esta la cuadricula: buscan las filas de
trazo, los divisores y el pulso de calibracion DENTRO de ese recuadro. Si el
recuadro esta mal, todo lo demas se desplaza (en fotos de pantalla el marco
negro del monitor contaba como tinta, el recuadro abarcaba la foto entera y el
encabezado del reporte se leia como la fila de I, aVR, V1, V4).

Este modulo encuentra la cuadricula por su MARCO: las dos lineas horizontales y
las dos verticales largas que la encierran. No depende del color (en una foto
de pantalla el rosa se pierde) y tolera la perspectiva: con las cuatro esquinas
se endereza la imagen y se lleva al lienzo de las imagenes del dataset
(2213 x 1572, cuadricula en x 68-2176, y 283-1517). A partir de ahi el resto del
pipeline trabaja en la misma geometria con que se entreno el modelo.

Cascada:
  1) "rosa"   — imagenes limpias del dataset: la rejilla rosa se ve tal cual.
                 Se devuelve el recuadro sin tocar la imagen (no cambia nada
                 respecto a como se entreno el modelo).
  2) "marco"  — el marco de la cuadricula se encuentra por lineas largas; se
                 endereza y se normaliza el contraste. Un candidato solo se
                 acepta si, ya enderezado, las cuatro filas de trazo caen donde
                 las pone el formato.
  3) None     — no se encontro: el pipeline sigue con el metodo anterior.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from itertools import combinations

import cv2
import numpy as np

# Geometria del lienzo del dataset (Khan & Hussain): todas las imagenes miden lo
# mismo y la cuadricula esta siempre en el mismo lugar.
CANON_SIZE = (2213, 1572)            # (ancho, alto)
CANON_GRID = (68, 283, 2176, 1517)   # (x0, y0, x1, y1)
CANON_ASPECT = (CANON_GRID[2] - CANON_GRID[0]) / (CANON_GRID[3] - CANON_GRID[1])  # ~1.71
# Linea base de cada fila de trazo, como fraccion del alto de la cuadricula
# (medido en 40 imagenes del dataset: desviacion <= 0.002).
CANON_ROWS = (0.146, 0.390, 0.636, 0.880)
ROW_TOLERANCE = 0.06   # una fila mide ~0.245: mas de un cuarto de fila de error es otra fila
# Pulso de calibracion en el lienzo (108 x 37 px en las imagenes del dataset):
# 10 mm = 1 mV de alto y 5 mm = 200 ms de ancho.
CANON_PX_PER_MM = (7.4, 10.8)   # (horizontal, vertical)


@dataclass
class GridLocation:
    method: str                      # "rosa" | "marco"
    grid_box: tuple                  # recuadro en la imagen con que sigue el pipeline
    rgb: np.ndarray                  # imagen con que sigue el pipeline (enderezada si method="marco")
    gray: np.ndarray
    homography: np.ndarray | None = None   # foto -> lienzo; None si no se endereza
    quad: np.ndarray | None = None          # esquinas del marco en la foto (sup-izq, sup-der, inf-der, inf-izq)
    notes: list = field(default_factory=list)

    def to_original(self, box):
        """Recuadro (x0, y0, x1, y1) del lienzo -> recuadro que lo contiene en la foto original."""
        if self.homography is None:
            return tuple(int(v) for v in box)
        x0, y0, x1, y1 = box
        pts = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]).reshape(-1, 1, 2)
        back = cv2.perspectiveTransform(pts, np.linalg.inv(self.homography)).reshape(-1, 2)
        return (int(back[:, 0].min()), int(back[:, 1].min()),
                int(np.ceil(back[:, 0].max())), int(np.ceil(back[:, 1].max())))


# -----------------------------------------------------------------------------
# 1) Rejilla rosa (imagenes del dataset)
# -----------------------------------------------------------------------------

def pink_grid_box(rgb):
    """Mismo criterio que usaba cap2: filas y columnas con mucho rosa. None si no hay."""
    H, W = rgb.shape[:2]
    R, G, B = (rgb[..., i].astype(int) for i in range(3))
    pinkish = (R > 180) & (R - G > 20) & (R - B > 20) & (G < 220) & (B < 220)
    rows = np.where(pinkish.sum(axis=1) > max(50, int(0.30 * W)))[0]
    cols = np.where(pinkish.sum(axis=0) > max(50, int(0.30 * H)))[0]
    if rows.size > 5 and cols.size > 5:
        y0, y1, x0, x1 = int(rows[0]), int(rows[-1]), int(cols[0]), int(cols[-1])
        if (y1 - y0) > H * 0.4 and (x1 - x0) > W * 0.4:
            return x0, y0, x1, y1
    return None


# -----------------------------------------------------------------------------
# 2) Marco de la cuadricula por lineas largas
# -----------------------------------------------------------------------------

def _ink(gray):
    """Lo que es mas oscuro que su entorno inmediato (lineas y trazo), sin la iluminacion."""
    H, W = gray.shape
    k = max(3, int(round(min(H, W) / 150))) | 1
    bh = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_RECT, (k, k)))
    thr = max(4.0, float(np.percentile(bh, 85)))
    return (bh > thr).astype(np.uint8)


def _skew_angle(ink, max_deg=6.0, step=0.25):
    """
    Inclinacion de la hoja (grados) por perfil de proyeccion: girada al angulo
    correcto, las lineas horizontales caen cada una en una sola fila y la suma
    por fila se vuelve "picuda" (maxima suma de cuadrados).
    """
    f = 800 / max(ink.shape)
    small = cv2.resize(ink, None, fx=f, fy=f, interpolation=cv2.INTER_AREA).astype(np.float32)
    h, w = small.shape
    best, best_a = -1.0, 0.0
    for a in np.arange(-max_deg, max_deg + 1e-9, step):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), a, 1.0)
        prof = cv2.warpAffine(small, M, (w, h), flags=cv2.INTER_LINEAR).sum(axis=1)
        score = float((prof ** 2).sum())
        if score > best:
            best, best_a = score, float(a)
    return best_a


def _line_maps(gray):
    """Mapas binarios de lineas finas horizontales y verticales largas (hoja ya derecha)."""
    H, W = gray.shape
    ink = _ink(gray)
    # Un pixel de hueco no debe partir una linea: cierre corto en cada direccion.
    h_ink = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (9, 1)))
    v_ink = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 9)))
    # Tramos cortos: la perspectiva deja los lados del marco ligeramente
    # inclinados aun con la hoja derecha. Los tramos se unen despues.
    hl = cv2.morphologyEx(h_ink, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (max(20, W // 25), 1)))
    vl = cv2.morphologyEx(v_ink, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(20, H // 25))))
    return hl, vl


def _fit_segments(mask, horizontal, min_len):
    """Ajusta una recta a cada componente largo. Devuelve [(p0, p1, largo)] en coordenadas (x, y)."""
    # Une tramos de una misma linea cortados por el trazo o por reflejos.
    k = (41, 3) if horizontal else (3, 41)
    joined = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_RECT, k))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(joined, connectivity=8)
    segs = []
    for i in range(1, n):
        length = stats[i, cv2.CC_STAT_WIDTH] if horizontal else stats[i, cv2.CC_STAT_HEIGHT]
        if length < min_len:
            continue
        x, y, w, h = (stats[i, j] for j in (cv2.CC_STAT_LEFT, cv2.CC_STAT_TOP,
                                            cv2.CC_STAT_WIDTH, cv2.CC_STAT_HEIGHT))
        ys, xs = np.where((labels[y:y + h, x:x + w] == i) & (mask[y:y + h, x:x + w] > 0))
        xs, ys = xs + x, ys + y
        if xs.size < min_len * 0.5:
            continue
        if horizontal:
            a, b = np.polyfit(xs, ys, 1)          # y = a x + b
            x0, x1 = xs.min(), xs.max()
            segs.append(((x0, a * x0 + b), (x1, a * x1 + b), float(length)))
        else:
            a, b = np.polyfit(ys, xs, 1)          # x = a y + b
            y0, y1 = ys.min(), ys.max()
            segs.append(((a * y0 + b, y0), (a * y1 + b, y1), float(length)))
    return segs


def _intersect(h, v):
    """Interseccion de la recta horizontal h con la vertical v."""
    (x1, y1), (x2, y2), _ = h
    (x3, y3), (x4, y4), _ = v
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(d) < 1e-9:
        return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
    return np.array([x1 + t * (x2 - x1), y1 + t * (y2 - y1)], dtype=np.float64)


def _mid_y(seg, x):
    (x1, y1), (x2, y2), _ = seg
    return y1 + (y2 - y1) * (x - x1) / (x2 - x1) if x2 != x1 else (y1 + y2) / 2


def _mid_x(seg, y):
    (x1, y1), (x2, y2), _ = seg
    return x1 + (x2 - x1) * (y - y1) / (y2 - y1) if y2 != y1 else (x1 + x2) / 2


WORK_SIDE = 1600   # lado mayor con que se buscan las lineas del marco
EDGE_LINES = 5     # lineas mas externas de cada lado que pueden ser el marco


def _candidate_quads(gray, max_candidates=12):
    """Rectangulos formados por dos lineas horizontales y dos verticales, del que mejor parece marco al peor."""
    # Las lineas se buscan a una resolucion de trabajo fija: en una foto chica la
    # textura de la rejilla se vuelve "lineas" y en una grande sobran pixeles.
    H0, W0 = gray.shape
    f = WORK_SIDE / max(H0, W0)
    small = cv2.resize(gray, (round(W0 * f), round(H0 * f)),
                       interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)
    # Enderezar la inclinacion global antes de buscar lineas: una linea girada
    # 2-3 grados no sobrevive a un filtro de lineas horizontales.
    angle = _skew_angle(_ink(small))
    H, W = small.shape
    R = cv2.getRotationMatrix2D((W / 2, H / 2), angle, 1.0)
    if angle != 0.0:
        small = cv2.warpAffine(small, R, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    hl, vl = _line_maps(small)
    hsegs = sorted(_fit_segments(hl, True, W * 0.35), key=lambda s: _mid_y(s, W / 2))
    vsegs = sorted(_fit_segments(vl, False, H * 0.30), key=lambda s: _mid_x(s, H / 2))
    # Las verticales largas son pocas (el marco, los divisores de columna, el
    # borde de un monitor) salvo cuando la rejilla se ve nitida: entonces cada
    # linea gruesa tambien es "larga". El marco es la MAS EXTERNA de la rejilla,
    # asi que de cada lado bastan las mas externas.
    xs = [_mid_x(s, H / 2) for s in vsegs]
    lefts = [s for s, x in zip(vsegs, xs) if x < W / 2][:EDGE_LINES]
    rights = [s for s, x in zip(vsegs, xs) if x > W / 2][-EDGE_LINES:]
    # Arriba y abajo hay mas lineas largas que no son la cuadricula (la doble
    # raya y los renglones del encabezado, el pie). Las del marco son las que
    # llegan a donde terminan las verticales: se buscan cerca de sus extremos.
    tol = 0.03 * H
    out = []
    for left in lefts:
        for right in rights:
            y_top = min(left[0][1], right[0][1])
            y_bot = max(left[1][1], right[1][1])
            tops = [h for h in hsegs if abs(_mid_y(h, W / 2) - y_top) < tol
                    or abs(_mid_y(h, W / 2) - max(left[0][1], right[0][1])) < tol]
            bots = [h for h in hsegs if abs(_mid_y(h, W / 2) - y_bot) < tol
                    or abs(_mid_y(h, W / 2) - min(left[1][1], right[1][1])) < tol]
            for top in tops:
                for bot in bots:
                    q = _quad_if_frame(top, bot, left, right, W, H)
                    if q is not None:
                        out.append(q)
    out.sort(key=lambda t: t[0])
    Rinv = cv2.invertAffineTransform(R)
    back = lambda q: (np.hstack([q, np.ones((4, 1))]) @ Rinv.T) / f
    return [back(q) for _, q in out[:max_candidates]]


def _quad_if_frame(top, bot, left, right, W, H):
    """(puntaje, esquinas) si las cuatro lineas forman un marco verosimil; None si no."""
    corners = [_intersect(top, left), _intersect(top, right),
               _intersect(bot, right), _intersect(bot, left)]
    if any(c is None for c in corners):
        return None
    q = np.array(corners)
    # Las esquinas deben caer dentro de la foto (con un poco de holgura).
    if (q[:, 0] < -0.02 * W).any() or (q[:, 0] > 1.02 * W).any() \
            or (q[:, 1] < -0.02 * H).any() or (q[:, 1] > 1.02 * H).any():
        return None
    wtop, wbot = np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[3])
    hleft, hright = np.linalg.norm(q[3] - q[0]), np.linalg.norm(q[2] - q[1])
    # La cuadricula ocupa la mayor parte de la hoja (en el dataset, 95 % del
    # ancho y 78 % del alto); con menos, el rectangulo es de media hoja.
    if min(wtop, wbot) < 0.55 * W or min(hleft, hright) < 0.45 * H:
        return None
    aspect = ((wtop + wbot) / 2) / ((hleft + hright) / 2)
    # La perspectiva deforma, pero no tanto: una hoja completa (~1.41) o el
    # marco de un monitor no deben pasar por la cuadricula (~1.71).
    if not (1.45 <= aspect <= 2.05):
        return None
    # Un marco es un rectangulo cuyas cuatro lineas llegan justo a las
    # esquinas: ni se quedan cortas (un trazo plano, un divisor de columna)
    # ni se pasan de largo (el borde de un monitor que sigue mas alla).
    fit = [top[2] / wtop, bot[2] / wbot, left[2] / hleft, right[2] / hright]
    if min(fit) < 0.6:
        return None
    # Esquinas: cada linea debe terminar cerca de donde cruza a las otras dos.
    ends = [(top[0], q[0]), (top[1], q[1]), (bot[0], q[3]), (bot[1], q[2]),
            (left[0], q[0]), (left[1], q[3]), (right[0], q[1]), (right[1], q[2])]
    corner = np.mean([np.hypot(e[0] - c[0], e[1] - c[1]) for e, c in ends]) / min(W, H)
    score = (sum(abs(f - 1) for f in fit) + abs(np.log(aspect / CANON_ASPECT))
             + 10 * corner)
    return score, q


def normalize_ink(gray):
    """
    Lleva una foto al contraste de las imagenes del dataset: papel en 255 y trazo
    oscuro, para que el umbral fijo de las capas 3-9 (80) separe el trazo de la
    rejilla. Divide entre el fondo (quita sombras y el brillo de una pantalla) y
    estira para que el trazo quede cerca de negro.
    """
    H, W = gray.shape
    small = cv2.resize(gray, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bg = cv2.morphologyEx(small, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15)))
    bg = cv2.medianBlur(bg, 21)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    ratio = np.clip(gray.astype(np.float32) / np.maximum(bg, 1.0), 0, 1)
    ink = 1.0 - ratio                     # 0 = papel, 1 = negro
    # El trazo es lo mas oscuro de la hoja (~1-3 % de los pixeles): su percentil
    # alto se lleva a casi negro. La rejilla, mucho mas tenue, queda clara.
    ref = float(np.percentile(ink, 99.3))
    if ref <= 0.05:
        return gray
    ink = np.clip(ink * (0.93 / ref), 0, 1)
    return (255 * (1 - ink)).astype(np.uint8)


def _homography(quad, scale=1.0):
    x0, y0, x1, y1 = (v * scale for v in CANON_GRID)
    dst = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    return cv2.getPerspectiveTransform(quad.astype(np.float32), dst)


def _warp(rgb, gray, quad):
    Hm = _homography(quad)
    rgb_w = cv2.warpPerspective(rgb, Hm, CANON_SIZE, flags=cv2.INTER_CUBIC,
                                borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
    gray_w = cv2.warpPerspective(gray, Hm, CANON_SIZE, flags=cv2.INTER_CUBIC,
                                 borderMode=cv2.BORDER_CONSTANT, borderValue=255)
    return rgb_w, normalize_ink(gray_w), Hm


VALIDATION_SCALE = 0.5   # validar a media resolucion: cuatro veces menos pixeles, mismas filas


def _row_error(gray, quad, black_thresh):
    """
    Validacion: ya enderezado, ¿caen las cuatro filas de trazo donde las pone el
    formato? Devuelve el mayor desvio (fraccion del alto) o None si no hay cuatro
    filas. Un rectangulo que empieza en el encabezado, o en la primera fila de
    trazo, deja las filas corridas y se descarta aqui.
    """
    from ecg_layered_analyzer import cap3b_detect_trace_rows
    sc = VALIDATION_SCALE
    size = (int(CANON_SIZE[0] * sc), int(CANON_SIZE[1] * sc))
    gray_w = cv2.warpPerspective(gray, _homography(quad, sc), size, flags=cv2.INTER_AREA,
                                 borderMode=cv2.BORDER_CONSTANT, borderValue=255)
    gray_w = normalize_ink(gray_w)
    x0, y0, x1, y1 = (int(v * sc) for v in CANON_GRID)
    rows = cap3b_detect_trace_rows(gray_w[y0:y1, x0:x1], expected=4, black_thresh=black_thresh)
    if rows is None:
        return None
    h = y1 - y0
    return max(abs(y / h - e) for y, e in zip(rows["baselines"], CANON_ROWS))


def locate_grid(rgb, gray, black_thresh=80):
    """Capa 2. Devuelve GridLocation o None si no se reconoce la cuadricula."""
    box = pink_grid_box(rgb)
    if box is not None:
        return GridLocation("rosa", box, rgb, gray)
    # ECG_GRID_LEGACY=1 desactiva el enderezado (comparar contra el pipeline anterior).
    if os.environ.get("ECG_GRID_LEGACY") == "1":
        return None

    # Se miden los mejores candidatos y gana el que deja las filas mas cerca de
    # su sitio: el borde de un monitor pegado a la cuadricula tambien "pasa",
    # pero corre las filas un poco; el marco verdadero las deja casi exactas.
    notes, best = [], None
    for q in _candidate_quads(gray, max_candidates=8):
        err = _row_error(gray, q, black_thresh)
        if err is None or err > ROW_TOLERANCE:
            notes.append(f"marco descartado ({'sin 4 filas' if err is None else f'filas corridas {err:.2f}'})")
        elif best is None or err < best[0]:
            best = (err, q)
            if err <= 0.015:   # filas practicamente exactas: no hay mejor candidato
                break
    if best is None:
        return None
    rgb_w, gray_w, Hm = _warp(rgb, gray, best[1])
    return GridLocation("marco", CANON_GRID, rgb_w, gray_w, Hm, best[1], notes)


# -----------------------------------------------------------------------------
# 3) Distribucion manual (la marca el medico cuando la deteccion fallo)
# -----------------------------------------------------------------------------

class LayoutError(ValueError):
    """La distribucion manual no se puede usar (esquinas fuera de la foto, lineas cruzadas...)."""


def validate_layout(layout, width, height):
    """
    Revisa la distribucion que manda la web y la devuelve normalizada:
      quad: 4 esquinas [x, y] de la cuadricula en la foto (sup-izq, sup-der, inf-der, inf-izq)
      rows: 3 fracciones (0-1) del alto donde terminan las filas 1, 2 y 3
      cols: 3 fracciones (0-1) del ancho donde terminan las columnas 1, 2 y 3
    """
    try:
        quad = np.array(layout["quad"], dtype=np.float64).reshape(4, 2)
        rows = [float(v) for v in layout["rows"]]
        cols = [float(v) for v in layout["cols"]]
    except (KeyError, TypeError, ValueError) as e:
        raise LayoutError(f"Formato invalido: {e}") from e
    if len(rows) != 3 or len(cols) != 3:
        raise LayoutError("Se esperan 3 divisiones de fila y 3 de columna.")
    for name, fr in (("filas", rows), ("columnas", cols)):
        pos = [0.0] + fr + [1.0]
        # Cada franja debe medir al menos 5 % del total: si no, dos lineas se encimaron.
        if any(b - a < 0.05 for a, b in zip(pos, pos[1:])):
            raise LayoutError(f"Las divisiones de {name} deben ir en orden y separadas.")
    slack = 0.05
    if ((quad[:, 0] < -slack * width) | (quad[:, 0] > (1 + slack) * width)
            | (quad[:, 1] < -slack * height) | (quad[:, 1] > (1 + slack) * height)).any():
        raise LayoutError("Una esquina de la cuadricula queda fuera de la foto.")
    area = cv2.contourArea(quad.astype(np.float32))
    if not cv2.isContourConvex(quad.astype(np.float32).reshape(-1, 1, 2)) or area < 0.05 * width * height:
        raise LayoutError("Las cuatro esquinas no forman un recuadro valido.")
    return {"quad": quad, "rows": rows, "cols": cols}


def manual_grid(rgb, gray, quad):
    """
    Endereza con las esquinas que marco el medico, sin buscar nada.

    Una imagen limpia del dataset (rejilla rosa visible) no se retoca: si las
    esquinas ya son las del lienzo se usa tal cual, y si hay que enderezarla no se
    le normaliza el contraste. Cualquier retoque cambia las amplitudes finas con
    que se entreno el modelo (medido: MI 0.998 -> HB 0.52 en la muestra del dataset).
    """
    quad = np.asarray(quad, dtype=np.float64)
    H, W = gray.shape
    x0, y0, x1, y1 = CANON_GRID
    canon = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], dtype=np.float64)
    clean = pink_grid_box(rgb) is not None
    if (W, H) == CANON_SIZE and np.abs(quad - canon).max() <= 3:
        return GridLocation("manual", CANON_GRID, rgb, gray, None, quad)
    Hm = _homography(quad)
    rgb_w = cv2.warpPerspective(rgb, Hm, CANON_SIZE, flags=cv2.INTER_CUBIC,
                                borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
    gray_w = cv2.warpPerspective(gray, Hm, CANON_SIZE, flags=cv2.INTER_CUBIC,
                                 borderMode=cv2.BORDER_CONSTANT, borderValue=255)
    return GridLocation("manual", CANON_GRID, rgb_w, gray_w if clean else normalize_ink(gray_w), Hm, quad)


def layout_of(grid_loc, grid_box, h_bounds, v_bounds):
    """
    La distribucion que uso el pipeline, en los mismos terminos que la manual:
    esquinas en la foto y divisiones como fraccion. Es lo que la web dibuja para
    que el medico la corrija.
    """
    x0, y0, x1, y1 = grid_box
    if grid_loc is not None and grid_loc.quad is not None:
        quad = grid_loc.quad
    else:
        quad = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], dtype=np.float64)
    h, w = max(1, y1 - y0), max(1, x1 - x0)
    return {
        "quad": [[round(float(x), 1), round(float(y), 1)] for x, y in quad],
        "rows": [round((y - y0) / h, 4) for y in h_bounds[1:4]],
        "cols": [round((x - x0) / w, 4) for x in v_bounds[1:4]],
    }


def draw_grid_location(rgb, loc: GridLocation):
    """Foto original con el marco de la cuadricula encontrado (para la vista de depuracion)."""
    img = rgb.copy()
    if loc.quad is not None:
        t = max(3, img.shape[1] // 500)
        cv2.polylines(img, [loc.quad.astype(np.int32).reshape(-1, 1, 2)], True, (0, 170, 90), t)
    return img


def canonical_scale():
    """
    Escala fisica del lienzo del dataset. Una foto enderezada a ese lienzo tiene
    la misma escala que las imagenes con que se entreno el modelo; se usa cuando
    el pulso de la foto no se puede medir bien (tapa cortada, reflejo).
    """
    from ecg_physical import PAPER_SPEED_MM_PER_SEC, VOLTAGE_SCALE_MM_PER_MV
    px_x, px_y = CANON_PX_PER_MM
    return {
        "pulse_height_px": 10 * px_y, "pulse_width_px": 5 * px_x,
        "px_per_mm_y": px_y, "px_per_mm_x": px_x,
        "sec_per_px": (1.0 / px_x) / PAPER_SPEED_MM_PER_SEC,
        "mv_per_px": (1.0 / px_y) / VOLTAGE_SCALE_MM_PER_MV,
        "n_pulses": 0, "pulses_detail": [], "fallback": False, "source": "cuadricula",
    }


def scale_agrees(scale, tol=0.25):
    """¿La escala medida por el pulso coincide con la del lienzo (±25 %)?"""
    if not scale or scale.get("fallback"):
        return False
    px_x, px_y = CANON_PX_PER_MM
    return (abs(scale["px_per_mm_x"] / px_x - 1) <= tol
            and abs(scale["px_per_mm_y"] / px_y - 1) <= tol)
