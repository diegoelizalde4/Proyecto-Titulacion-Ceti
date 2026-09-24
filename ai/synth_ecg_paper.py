"""
synth_ecg_paper.py — Hojas de ECG sinteticas y "fotos" de ellas, para probar el lector.

Casi no hay fotos reales etiquetadas (riesgo R-05), y ajustar el lector con dos
fotos es ajustarlo a esas dos fotos. Este modulo fabrica casos con respuesta
conocida:

  1) Senal. Un modelo de latido con ondas gaussianas (P, Q, R, S, T). Las seis
     derivaciones de los miembros salen de proyectar un vector cardiaco sobre sus
     ejes (DI 0, DII 60, DIII 120, aVR -150, aVL -30, aVF 90 grados), asi que los
     ejes P/QRS/T y los intervalos PR, QRS y QT se conocen por construccion. Las
     precordiales siguen la progresion habitual de la R (V1 rS ... V6 qR).
  2) Hoja. Papel milimetrico (rosa, rojo, naranja o gris; lineas finas continuas
     o punteadas), encabezado con texto, pulso de calibracion y el formato pedido:
     3x4 (+0 a 3 tiras de ritmo), 6x2 (+0 a 1) o 12x1. 25 mm/s y 10 mm/mV.
  3) Foto. La hoja sobre una mesa con otras hojas, en perspectiva y girada, con
     luz despareja, sombra, desenfoque, ruido y JPEG, y opcionalmente DOBLADA: las
     dos mitades con perspectiva distinta y la marca del pliegue.

Uso:
    from synth_ecg_paper import make_case
    case = make_case(seed=3)          # dict con "photo" (RGB), "truth", "sheet"
"""

from __future__ import annotations

import math

import cv2
import numpy as np

FS = 500.0
LIMB_ANGLES = {"I": 0.0, "II": 60.0, "III": 120.0, "aVR": -150.0, "aVL": -30.0, "aVF": 90.0}
LEADS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]
# (R, S) relativos de las precordiales: progresion de la R de V1 a V6.
PRECORDIAL_RS = {"V1": (0.25, 1.0), "V2": (0.45, 1.1), "V3": (0.8, 0.8),
                 "V4": (1.2, 0.45), "V5": (1.25, 0.25), "V6": (1.0, 0.15)}
PRECORDIAL_T = {"V1": 0.05, "V2": 0.35, "V3": 0.4, "V4": 0.35, "V5": 0.3, "V6": 0.25}

LAYOUT_ROWS = {
    "3x4": [["I", "aVR", "V1", "V4"], ["II", "aVL", "V2", "V5"], ["III", "aVF", "V3", "V6"]],
    "6x2": [["I", "V1"], ["II", "V2"], ["III", "V3"], ["aVR", "V4"], ["aVL", "V5"], ["aVF", "V6"]],
    "12x1": [[l] for l in LEADS],
}
RHYTHM_CHOICES = {"3x4": ["II", "V1", "V5"], "6x2": ["II"], "12x1": []}

GRID_STYLES = {
    "rosa": ((236, 170, 170), (246, 205, 205)),
    "rojo": ((215, 90, 90), (240, 175, 175)),
    "naranja": ((230, 150, 90), (245, 205, 170)),
    "gris": ((120, 120, 120), (185, 185, 185)),
}


# -----------------------------------------------------------------------------
# 1) Senal
# -----------------------------------------------------------------------------

def _g(t, c, s):
    return np.exp(-0.5 * ((t - c) / s) ** 2)


def simulate(hr=70.0, pr=0.16, qrs=0.09, qt=0.38, p_axis=50.0, qrs_axis=45.0, t_axis=40.0,
             duration=10.0, fs=FS, rng=None, noise=0.01, wander=0.04):
    """12 derivaciones (mV) de `duration` s con intervalos y ejes conocidos."""
    rng = rng or np.random.default_rng(0)
    n = int(duration * fs)
    t = np.arange(n) / fs
    rr = 60.0 / hr
    # Latidos con una variabilidad leve (sinusal).
    onsets = []
    x = rng.uniform(0.15, 0.6)
    while x < duration + rr:
        onsets.append(x)
        x += rr * rng.uniform(0.97, 1.03)
    out = {l: np.zeros(n) for l in LEADS}
    amp_qrs = rng.uniform(0.9, 1.6)
    amp_t = rng.uniform(0.25, 0.45)
    amp_p = rng.uniform(0.12, 0.2)
    for q0 in onsets:
        # tiempos (s) relativos al inicio del QRS
        p_c, p_s = -pr + 0.05, 0.02
        q_c, q_s = q0 + 0.10 * qrs, qrs / 14
        r_c, r_s = q0 + 0.42 * qrs, qrs / 9
        s_c, s_s = q0 + 0.74 * qrs, qrs / 12
        t_s = 0.055
        t_c = q0 + qt - 2.6 * t_s
        P = _g(t, q0 + p_c, p_s)
        Q, R, S = _g(t, q_c, q_s), _g(t, r_c, r_s), _g(t, s_c, s_s)
        T = _g(t, t_c, t_s)
        for lead, ang in LIMB_ANGLES.items():
            kp = math.cos(math.radians(ang - p_axis))
            kq = math.cos(math.radians(ang - qrs_axis))
            kt = math.cos(math.radians(ang - t_axis))
            # QRS proyectado: R, S y q son vectores del mismo dipolo, asi que las
            # derivaciones cumplen Einthoven (DII = DI + DIII) y Goldberger
            # (aVR + aVL + aVF = 0), como las que calcula un electrocardiografo.
            ks = math.cos(math.radians(ang - qrs_axis - 150.0))
            out[lead] += amp_p * kp * P
            out[lead] += amp_qrs * (kq * R + 0.3 * ks * S - 0.08 * kq * Q)
            out[lead] += amp_t * kt * T
        for lead, (ra, sa) in PRECORDIAL_RS.items():
            out[lead] += 0.6 * amp_p * P
            out[lead] += amp_qrs * (ra * R - sa * S) - 0.05 * Q
            out[lead] += amp_t * PRECORDIAL_T[lead] / 0.35 * T
    for lead in LEADS:
        ph = rng.uniform(0, 2 * np.pi)
        out[lead] += wander * np.sin(2 * np.pi * rng.uniform(0.1, 0.3) * t + ph)
        out[lead] += rng.normal(0, noise, n)
    truth = {"hr_bpm": hr, "pr_ms": pr * 1000, "qrs_ms": qrs * 1000, "qt_ms": qt * 1000,
             "p_axis": p_axis, "qrs_axis": qrs_axis, "t_axis": t_axis}
    return out, truth


# -----------------------------------------------------------------------------
# 2) Hoja
# -----------------------------------------------------------------------------

PAGE_MM = (297.0, 210.0)


def render_sheet(signals: dict, layout="3x4", rhythm=("II",), px_per_mm=8.0, style="rosa",
                 dotted=False, fs=FS, rng=None, pulse_w_mm=5.0, labels=True, gain=10.0):
    """Dibuja la hoja. Devuelve (imagen RGB, verdad: filas, cajas de derivaciones).
    `gain`: mm/mV (10 la normal; hay equipos que imprimen a 5 o 2.5)."""
    rng = rng or np.random.default_rng(0)
    W, H = int(PAGE_MM[0] * px_per_mm), int(PAGE_MM[1] * px_per_mm)
    img = np.full((H, W, 3), 252, np.uint8)
    img[:] = (252, 251, 249)
    major, minor = GRID_STYLES[style]
    gx0, gx1 = int(10 * px_per_mm), int(287 * px_per_mm)
    gy0, gy1 = int(38 * px_per_mm), int(203 * px_per_mm)
    # Cuadricula
    mm = px_per_mm
    for i in range(int((gx1 - gx0) / mm) + 1):
        x = int(round(gx0 + i * mm))
        if i % 5 == 0:
            cv2.line(img, (x, gy0), (x, gy1), major, max(1, int(round(mm / 6))))
        elif dotted:
            for y in np.arange(gy0, gy1, mm / 2):
                img[int(y), x] = minor
        else:
            cv2.line(img, (x, gy0), (x, gy1), minor, 1)
    for j in range(int((gy1 - gy0) / mm) + 1):
        y = int(round(gy0 + j * mm))
        if j % 5 == 0:
            cv2.line(img, (gx0, y), (gx1, y), major, max(1, int(round(mm / 6))))
        elif dotted:
            for x in np.arange(gx0, gx1, mm / 2):
                img[y, int(x)] = minor
        else:
            cv2.line(img, (gx0, y), (gx1, y), minor, 1)
    # Encabezado
    font = cv2.FONT_HERSHEY_SIMPLEX
    fscale = mm / 8.0
    for k, txt in enumerate(["ID: 2026092300%d  Nombre: PACIENTE DE PRUEBA" % rng.integers(0, 9),
                             "Frecuencia vent.  %d lpm   PR %d ms   QRS %d ms" % tuple(rng.integers(50, 200, 3)),
                             "25 mm/s   10 mm/mV   0.05-150 Hz   Diagnostico sin confirmar"]):
        cv2.putText(img, txt, (int(14 * mm), int((10 + 8 * k) * mm)), font, 0.9 * fscale, (30, 30, 30),
                    max(1, int(fscale * 1.5)), cv2.LINE_AA)
    cv2.putText(img, "25mm/s 10mm/mV 60Hz", (int(14 * mm), int(208 * mm)), font, 0.7 * fscale, (40, 40, 40),
                max(1, int(fscale)), cv2.LINE_AA)

    rows = [list(r) for r in LAYOUT_ROWS[layout]] + [[r] for r in rhythm]
    n_rows = len(rows)
    pitch = (gy1 - gy0) / (n_rows + 0.3)
    x_start_mm = 12 + 12            # pulso a los 12 mm del borde de la cuadricula
    thick = max(2, int(round(0.35 * mm)))
    truth_rows = []
    for r, labs in enumerate(rows):
        base = gy0 + pitch * (r + 0.75)
        xs0 = gx0 + (x_start_mm - 12) * mm
        # Pulso de calibracion: 1 mV de alto (10 mm con la ganancia normal).
        pw = pulse_w_mm * mm
        ph = gain * mm
        pts = [(xs0, base), (xs0 + 2 * mm, base), (xs0 + 2 * mm, base - ph),
               (xs0 + 2 * mm + pw, base - ph), (xs0 + 2 * mm + pw, base), (xs0 + 4 * mm + pw, base)]
        cv2.polylines(img, [np.int32(np.round(np.array(pts) * 16))], False, (20, 20, 20), thick,
                      cv2.LINE_AA, shift=4)
        x0 = gx0 + x_start_mm * mm
        seg_s = 10.0 / len(labs)
        boxes = []
        for k, lab in enumerate(labs):
            sig = signals[lab]
            a, b = int(k * seg_s * fs), int((k + 1) * seg_s * fs)
            tt = np.arange(a, b) / fs
            xs = x0 + tt * 25 * mm
            ys = base - sig[a:b] * gain * mm
            poly = np.stack([xs, ys], 1)
            cv2.polylines(img, [np.int32(np.round(poly * 16))], False, (15, 15, 15), thick, cv2.LINE_AA, shift=4)
            if labels:
                cv2.putText(img, lab, (int(xs[0] + 1.5 * mm), int(base - 7 * mm)), font, 0.7 * fscale,
                            (20, 20, 20), max(1, int(fscale)), cv2.LINE_AA)
            if k > 0:
                cv2.line(img, (int(xs[0]), int(base - 4 * mm)), (int(xs[0]), int(base + 4 * mm)), (20, 20, 20), 1)
            boxes.append((lab, float(xs[0]), float(xs[-1])))
        truth_rows.append({"base_y": float(base), "leads": boxes})
    truth = {"layout": layout if layout != "12x1" else "12x1", "rhythm_rows": len(rhythm),
             "n_rows": n_rows, "rows": truth_rows, "px_per_mm": px_per_mm, "style": style, "dotted": dotted,
             "gain": gain}
    return img, truth


# -----------------------------------------------------------------------------
# 3) Foto
# -----------------------------------------------------------------------------

def _crease(img, p0, p1, width, strength):
    """Oscurece una banda estrecha a lo largo de la linea p0-p1 (marca del pliegue)."""
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) + 1e-6
    d = np.abs((y1 - y0) * xx - (x1 - x0) * yy + x1 * y0 - y1 * x0) / L
    f = 1.0 - strength * np.exp(-0.5 * (d / width) ** 2)
    return np.clip(img.astype(np.float32) * f[..., None], 0, 255).astype(np.uint8)


def photograph(sheet: np.ndarray, rng, out_size=(2000, 1500), fold=None, severity=1.0):
    """Simula una foto de celular de la hoja. `fold`: None, "v" o "h" (pliegue vertical/horizontal)."""
    Wo, Ho = out_size
    Hs, Ws = sheet.shape[:2]
    # Mesa y otras hojas detras.
    bg = np.full((Ho, Wo, 3), rng.integers(40, 110, 3), np.float32)
    bg = np.clip(bg + rng.normal(0, 6, bg.shape), 0, 255).astype(np.uint8)
    for _ in range(rng.integers(0, 3)):
        c = rng.integers(0, Wo), rng.integers(0, Ho)
        rect = ((float(c[0]), float(c[1])), (float(rng.integers(400, 1200)), float(rng.integers(300, 900))),
                float(rng.uniform(0, 90)))
        cv2.fillPoly(bg, [np.int32(cv2.boxPoints(rect))], (235, 235, 230))
    # Donde cae la hoja: rectangulo centrado, girado y en perspectiva.
    scale = rng.uniform(0.78, 0.95) * min(Wo / Ws, Ho / Hs)
    w, h = Ws * scale, Hs * scale
    cx, cy = Wo / 2 + rng.uniform(-0.05, 0.05) * Wo, Ho / 2 + rng.uniform(-0.05, 0.05) * Ho
    ang = math.radians(rng.uniform(-7, 7) * severity)
    j = 0.06 * severity
    base_q = np.array([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]])
    base_q += rng.uniform(-j, j, (4, 2)) * np.array([w, h])
    R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
    dst = base_q @ R.T + np.array([cx, cy])
    src = np.float32([[0, 0], [Ws, 0], [Ws, Hs], [0, Hs]])

    def paste(canvas, src_q, dst_q, light=1.0):
        M = cv2.getPerspectiveTransform(np.float32(src_q), np.float32(dst_q))
        warped = cv2.warpPerspective(sheet, M, (Wo, Ho), flags=cv2.INTER_AREA,
                                     borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        mask = cv2.warpPerspective(np.full((Hs, Ws), 255, np.uint8), M, (Wo, Ho),
                                   flags=cv2.INTER_NEAREST)
        # recortar a la parte de la hoja que corresponde (src_q)
        sub = np.zeros((Hs, Ws), np.uint8)
        cv2.fillPoly(sub, [np.int32(src_q)], 255)
        mask = cv2.warpPerspective(sub, M, (Wo, Ho), flags=cv2.INTER_NEAREST) & mask
        warped = np.clip(warped.astype(np.float32) * light, 0, 255).astype(np.uint8)
        canvas[mask > 0] = warped[mask > 0]
        return canvas

    photo = bg.copy()
    info = {"fold": fold}
    if fold is None:
        photo = paste(photo, src, dst)
    else:
        # Pliegue: la hoja se parte en dos mitades que comparten la linea del
        # pliegue; la segunda se inclina (se acorta y se desplaza) como una hoja
        # doblada que no queda plana.
        f = rng.uniform(0.35, 0.65)
        tilt = rng.uniform(0.04, 0.12) * severity
        shift = rng.uniform(-0.04, 0.04) * severity
        if fold == "v":
            s1 = np.float32([[0, 0], [f * Ws, 0], [f * Ws, Hs], [0, Hs]])
            s2 = np.float32([[f * Ws, 0], [Ws, 0], [Ws, Hs], [f * Ws, Hs]])
            top = dst[0] + f * (dst[1] - dst[0])
            bot = dst[3] + f * (dst[2] - dst[3])
            d1 = np.float32([dst[0], top, bot, dst[3]])
            far_t = dst[1] - tilt * (dst[1] - top) + np.array([0, shift * h])
            far_b = dst[2] - tilt * (dst[2] - bot) - np.array([0, shift * h])
            d2 = np.float32([top, far_t, far_b, bot])
            line = (top, bot)
        else:
            s1 = np.float32([[0, 0], [Ws, 0], [Ws, f * Hs], [0, f * Hs]])
            s2 = np.float32([[0, f * Hs], [Ws, f * Hs], [Ws, Hs], [0, Hs]])
            lft = dst[0] + f * (dst[3] - dst[0])
            rgt = dst[1] + f * (dst[2] - dst[1])
            d1 = np.float32([dst[0], dst[1], rgt, lft])
            far_r = dst[2] - tilt * (dst[2] - rgt) + np.array([shift * w, 0])
            far_l = dst[3] - tilt * (dst[3] - lft) - np.array([shift * w, 0])
            d2 = np.float32([lft, rgt, far_r, far_l])
            line = (lft, rgt)
        photo = paste(photo, s1, d1, 1.0)
        photo = paste(photo, s2, d2, rng.uniform(0.8, 0.97))
        photo = _crease(photo, line[0], line[1], rng.uniform(1.5, 5.0), rng.uniform(0.1, 0.35) * severity)
        info.update(fold_at=f, tilt=tilt)

    # Luz despareja, sombra, desenfoque, ruido, JPEG.
    gy, gx = np.mgrid[0:Ho, 0:Wo].astype(np.float32)
    grad = 1.0 - 0.25 * severity * rng.uniform(0, 1) * ((gx / Wo) * rng.choice([-1, 1]) + 0.5)
    sx, sy = rng.uniform(0, Wo), rng.uniform(0, Ho)
    shadow = 1.0 - 0.3 * severity * rng.uniform(0, 1) * np.exp(-(((gx - sx) / (0.35 * Wo)) ** 2 + ((gy - sy) / (0.3 * Ho)) ** 2))
    photo = np.clip(photo.astype(np.float32) * (grad * shadow)[..., None], 0, 255)
    sig = rng.uniform(0, 1.2) * severity
    if sig > 0.2:
        photo = cv2.GaussianBlur(photo, (0, 0), sig)
    photo = np.clip(photo + rng.normal(0, rng.uniform(1, 5) * severity, photo.shape), 0, 255).astype(np.uint8)
    q = int(rng.uniform(55, 92))
    ok, enc = cv2.imencode(".jpg", cv2.cvtColor(photo, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q])
    photo = cv2.cvtColor(cv2.imdecode(enc, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
    info.update(jpeg=q, blur=round(float(sig), 2))
    return photo, info


def make_case(seed=0, layout=None, fold="random", severity=1.0, style=None, rhythm=None, gain=10.0):
    """Un caso completo: senal, hoja y foto, con su verdad. `rhythm`: tiras de ritmo
    (p. ej. ("II",)); si no se da, se sortean. `gain`: mm/mV de la hoja."""
    rng = np.random.default_rng(seed)
    layout = layout or rng.choice(["3x4", "3x4", "3x4", "6x2"])
    choices = RHYTHM_CHOICES[layout]
    n_rh = int(rng.integers(0, len(choices) + 1)) if layout == "3x4" else (int(rng.integers(0, 2)) if layout == "6x2" else 0)
    rhythm = tuple(choices[:n_rh]) if rhythm is None else tuple(rhythm)
    hr = float(rng.uniform(45, 120))
    rr = 60 / hr
    qt = float(np.clip(0.40 * math.sqrt(rr) + rng.uniform(-0.03, 0.04), 0.30, 0.50))
    sig, truth = simulate(hr=hr, pr=float(rng.uniform(0.13, 0.22)), qrs=float(rng.uniform(0.07, 0.12)), qt=qt,
                          p_axis=float(rng.uniform(20, 70)), qrs_axis=float(rng.uniform(-40, 100)),
                          t_axis=float(rng.uniform(0, 80)), rng=rng)
    style = style or rng.choice(list(GRID_STYLES))
    sheet, sheet_truth = render_sheet(sig, layout=layout, rhythm=rhythm, style=style,
                                      dotted=bool(rng.random() < 0.4), rng=rng,
                                      pulse_w_mm=float(rng.choice([2.5, 5.0])), gain=gain)
    if fold == "random":
        fold = rng.choice([None, None, "v", "h"])
    photo, info = photograph(sheet, rng, fold=fold, severity=severity)
    return {"photo": photo, "sheet": sheet, "signals": sig,
            "truth": {**truth, **sheet_truth, "photo": info}}
