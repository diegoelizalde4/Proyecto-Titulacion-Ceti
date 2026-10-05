# -*- coding: utf-8 -*-
"""Figuras del documento 07 (visión artificial), calculadas con el lector real (ai/ecg_photo.py).

    ai/.venv/Scripts/python.exe docs/estudio/img/figuras_vision.py
"""
import os
import sys

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
AI = os.path.join(HERE, "..", "..", "..", "ai")
sys.path.insert(0, AI)
import ecg_photo as ep  # noqa: E402

plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans"})


def cargar(nombre):
    return cv2.cvtColor(cv2.imread(os.path.join(AI, "samples", nombre)), cv2.COLOR_BGR2RGB)


def preparar(rgb):
    w, f = ep.working_image(rgb)
    g = ep.find_grid(w)
    wr, M = ep.derotate(w, g.angle_deg)
    mr = cv2.warpAffine(g.mask, M, (wr.shape[1], wr.shape[0]), flags=cv2.INTER_NEAREST)
    pxx, pxy, _ = ep.estimate_px_per_mm(g, wr, mr)
    ink = ep.trace_ink(wr, mr, (pxx + pxy) / 2)
    return w, g, wr, mr, pxx, pxy, ink


def fig_autocorrelacion(w, g):
    """Bloque de 128 px del papel, su autocorrelación y los dos vectores de la cuadrícula."""
    chan = ep.grid_channel(w)
    hp = chan - cv2.GaussianBlur(chan, (0, 0), 6)
    cx, cy = g.tiles_xy[np.argmax(g.tile_score)]
    T = ep.TILE
    x0, y0 = int(cx - T / 2), int(cy - T / 2)
    tile = hp[y0:y0 + T, x0:x0 + T]
    win = np.outer(np.hanning(T), np.hanning(T))
    t = (tile - tile.mean()) * win
    F = np.fft.fft2(t)
    ac = np.fft.fftshift(np.real(np.fft.ifft2(F * np.conj(F))))
    ac /= ac[T // 2, T // 2]
    yy, xx = np.mgrid[-T // 2:T // 2, -T // 2:T // 2]
    ring = (np.hypot(yy, xx) >= ep.MIN_PERIOD) & (np.hypot(yy, xx) <= ep.MAX_PERIOD)
    s, h, v = ep._tile_lattice(tile.astype(np.float32), win.astype(np.float32), ring)
    fig, ax = plt.subplots(1, 3, figsize=(9.5, 3.2), dpi=170)
    ax[0].imshow(w[y0:y0 + T, x0:x0 + T])
    ax[0].set_title("Bloque de 128 × 128 px")
    ax[1].imshow(tile, cmap="gray")
    ax[1].set_title("Canal min(G, B) sin el fondo")
    ax[2].imshow(ac, cmap="magma", extent=(-T / 2, T / 2, T / 2, -T / 2), vmin=-0.3, vmax=1)
    for vec, col, lab in ((h, "#39d353", "h"), (v, "#4cc9f0", "v")):
        ax[2].annotate("", xy=(vec[0], vec[1]), xytext=(0, 0),
                       arrowprops=dict(arrowstyle="->", color=col, lw=1.6))
        ax[2].text(vec[0] * 1.15, vec[1] * 1.15, "%s = (%.1f, %.1f)" % (lab, vec[0], vec[1]),
                   color=col, fontsize=7.5)
    ax[2].set_xlim(-30, 30)
    ax[2].set_ylim(30, -30)
    ax[2].set_title("Autocorrelación (score %.2f)" % s)
    for a in ax[:2]:
        a.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "vision-autocorrelacion.png"))
    plt.close(fig)


def fig_tinta_y_fila(wr, ink, pxy):
    """Tinta del trazo y la fila seguida con Viterbi, en el primer tramo de la primera fila."""
    bases = ep.find_rows(ink, np.ones_like(ink), pxy)
    b = bases[0]
    lo = b - 25 * pxy
    hi = b + 0.8 * (bases[1] - b)
    tr = ep.track_row(ink, b, lo, hi, pxy)
    x0, x1 = int(tr.x0), int(tr.x0 + 60 * pxy)
    y0, y1 = int(np.nanmin(b[x0:x1]) - 14 * pxy), int(np.nanmax(b[x0:x1]) + 8 * pxy)
    fig, ax = plt.subplots(3, 1, figsize=(9.5, 6.6), dpi=170, sharex=True)
    ax[0].imshow(wr[y0:y1, x0:x1], extent=(x0, x1, y1, y0))
    ax[0].set_title("Imagen enderezada")
    ax[1].imshow(ink[y0:y1, x0:x1], cmap="gray_r", extent=(x0, x1, y1, y0))
    ax[1].set_title("Máscara de tinta (trace_ink): sin cuadrícula ni rectas largas")
    ax[2].imshow(ink[y0:y1, x0:x1], cmap="Greys", alpha=0.35, extent=(x0, x1, y1, y0))
    xs = np.arange(x0, x1)
    ax[2].plot(xs, tr.y[x0:x1], color="#e5484d", lw=1.1, label="centro del trazo seguido (Viterbi)")
    ax[2].plot(xs, b[x0:x1], color="#2f6bed", lw=1.0, ls="--", label="línea base de la fila")
    ax[2].legend(loc="lower right", fontsize=7)
    ax[2].set_title("Seguimiento de la fila (continuidad %.3f)" % tr.continuity)
    for a in ax:
        a.set_ylim(y1, y0)
        a.set_yticks([])
    ax[2].set_xlabel("columna (px de la imagen de trabajo)")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "vision-tinta-y-fila.png"))
    plt.close(fig)


def _geometria_pulso(ink, tr, p, g):
    """Repite los pasos de find_pulse para una ganancia y devuelve lo que se dibuja."""
    H, W = ink.shape
    a = int(max(0, tr.x0 - 15 * p))
    b = int(min(W, tr.x0 + 15 * p))
    base = float(np.nanmedian(tr.base[a:b]))
    y0, y1 = int(base - (1.3 * g + 1) * p), int(base + 1.5 * p)
    win = ink[y0:y1, a:b] > 0
    m0, m1 = int((base - 0.65 * g * p) - y0), int((base - 0.15 * g * p) - y0)
    tall = win[m0:m1].sum(axis=0) >= 0.8 * (m1 - m0)
    idx = np.flatnonzero(tall)
    splits = np.flatnonzero(np.diff(idx) > 1)
    groups = list(zip(np.r_[idx[0], idx[splits + 1]], np.r_[idx[splits], idx[-1]] + 1))
    groups = [gr for gr in groups if (gr[1] - gr[0]) <= 1.2 * p]
    found = ep._pulse_between(win, groups, base - y0, m1, p, g)
    return dict(a=a, b=b, base=base, y0=y0, y1=y1, m0=m0, m1=m1, groups=groups, found=found, win=win)


def fig_pulso(ink, rows, pxy, g, nombre, titulo):
    tr = rows[0]
    d = _geometria_pulso(ink, tr, pxy, g)
    win = d["win"]
    fig, ax = plt.subplots(figsize=(6.6, 3.9), dpi=170)
    ax.imshow(win, cmap="Greys", interpolation="nearest")
    ax.axhline(d["base"] - d["y0"], color="#2f6bed", ls="--", lw=1, label="línea base local")
    ax.axhspan(d["m0"], d["m1"], color="#f59e0b", alpha=0.18,
               label="franja de bordes (15 %% a 65 %% de %g mm)" % g)
    for gl, gr in d["groups"]:
        ax.axvspan(gl - 0.5, gr - 0.5, color="#16a34a", alpha=0.25)
    if d["found"]:
        ls, re_, h = d["found"]
        base_w = d["base"] - d["y0"]
        ax.annotate("", xy=(re_ + 2, base_w), xytext=(re_ + 2, base_w - h),
                    arrowprops=dict(arrowstyle="<->", color="#e5484d", lw=1.4))
        ax.text(re_ + 4, base_w - h / 2, "alto %.0f px = 1 mV\n(%.2f mm a %.2f px/mm)" % (h, h / pxy, pxy),
                color="#e5484d", fontsize=7.5, va="center")
        ax.annotate("", xy=(ls, base_w + 0.6 * pxy), xytext=(re_, base_w + 0.6 * pxy),
                    arrowprops=dict(arrowstyle="<->", color="#7c3aed", lw=1.2))
        ax.text((ls + re_) / 2, base_w + 1.3 * pxy, "%.1f mm" % ((re_ - ls) / pxy), color="#7c3aed",
                fontsize=7.5, ha="center", va="top")
    ax.set_title(titulo, fontsize=9)
    ax.legend(loc="upper right", fontsize=6.5)
    ax.set_xticks([])
    ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, nombre))
    plt.close(fig)


def main():
    rgb = cargar("dataset_MI_ejemplo.jpg")
    w, g, wr, mr, pxx, pxy, ink = preparar(rgb)
    fig_autocorrelacion(w, g)
    fig_tinta_y_fila(wr, ink, pxy)
    r = ep.read_photo(rgb)
    fig_pulso(ink, r.rows, pxy, 10.0, "vision-pulso-10.png",
              "Pulso de una imagen del conjunto de datos (10 mm/mV)")
    from synth_ecg_paper import render_sheet, simulate
    sig, _ = simulate(hr=70)
    sheet, _ = render_sheet(sig, layout="3x4", rhythm=("II",), gain=2.5, style="rosa")
    w2, g2, wr2, mr2, pxx2, pxy2, ink2 = preparar(sheet)
    r2 = ep.read_photo(sheet)
    fig_pulso(ink2, r2.rows, pxy2, 2.5, "vision-pulso-2_5.png",
              "Pulso de una hoja sintética impresa a 2.5 mm/mV")
    print("listo")


if __name__ == "__main__":
    main()
