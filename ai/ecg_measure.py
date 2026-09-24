"""
ecg_measure.py — Mediciones del ECG a partir de la senal digitalizada.

Calcula lo que imprime un electrocardiografo en el encabezado del reporte:

  * Frecuencia ventricular (lpm), por la mediana de los intervalos R-R.
  * Intervalo PR, duracion del QRS, intervalo QT y QT corregido (ms).
  * Ejes P / QRS / T (grados), por la amplitud neta en DI y aVF.

Como se mide
------------
1) Latidos. En la tira de ritmo (10 s) se buscan los QRS por la energia de la
   pendiente; si no hay tira, en la derivacion con QRS mas claros.
2) Latido promedio. En cada derivacion se toman sus propios latidos (dentro de
   la ventana de 2.5 o 5 s que le toco en la hoja) y se promedian alineados en
   el R: el promedio borra el grosor del trazo y el ruido de la foto.
3) Puntos del latido promedio:
     - QRS: inicio y fin donde la pendiente cae por debajo del 12 % de la maxima.
     - P: la onda mas grande entre 300 y 60 ms antes del QRS; su inicio es donde
       deja la linea base.
     - T: el pico despues del ST; su final, donde la onda vuelve al 20 % de su
       altura.
   Como un electrocardiografo, se reporta un valor global: el QRS y el QT mas
   largos entre las derivaciones que coinciden con la mediana (percentil 75, para
   que una derivacion mal leida no domine) y el PR de DII, DI y aVF. Un QT
   imposible para la frecuencia no se reporta.
4) QTc: Bazett (QT / raiz(RR)); tambien Hodges y Fridericia.
5) Ejes: angulo de (DI, aVF) con la amplitud neta de cada onda.

Son estimaciones sobre una foto: el grosor del trazo, la resolucion (1 px ~ 7 ms)
y la perspectiva limitan la precision: frente a lo impreso por el equipo en fotos
reales, FC +-3 lpm, QRS ~10 ms y QT 10-50 ms mas corto (el equipo mide un QT
global de las 12 derivaciones juntas). Lo impreso por el equipo,
cuando existe, es mas exacto.
"""

from __future__ import annotations

import math

import numpy as np

FS = 500.0            # Hz de trabajo (se remuestrea la senal de la foto)


def _resample(t: np.ndarray, v: np.ndarray, fs: float = FS):
    if len(t) < 4:
        return np.zeros(0), np.zeros(0)
    tn = np.arange(t[0], t[-1], 1.0 / fs)
    return tn, np.interp(tn, t, v)


def _smooth(v: np.ndarray, n: int) -> np.ndarray:
    n = max(1, int(n))
    return np.convolve(v, np.ones(n) / n, mode="same")


def extreme(v_top: np.ndarray, v_bot: np.ndarray) -> np.ndarray:
    """Senal con los picos completos: en cada columna, el extremo del trazo que
    mas se aleja de la linea base (el centro del trazo recorta los QRS)."""
    return np.where(np.abs(v_top) >= np.abs(v_bot), v_top, v_bot)


# -----------------------------------------------------------------------------
# Latidos
# -----------------------------------------------------------------------------

def detect_qrs(v: np.ndarray, fs: float = FS, min_rr: float = 0.25, rel: float = 0.3) -> np.ndarray:
    """Indices de los QRS: maximos de la energia de la pendiente."""
    if len(v) < fs * 0.8:
        return np.zeros(0, int)
    d = np.gradient(_smooth(v, fs * 0.01)) * fs
    e = _smooth(d ** 2, fs * 0.08)
    if e.max() <= 0:
        return np.zeros(0, int)
    from scipy.signal import find_peaks
    pk, _ = find_peaks(e, height=rel * float(np.percentile(e, 99.5)), distance=int(min_rr * fs))
    # R = la deflexion dominante cerca del maximo de energia.
    w = int(0.06 * fs)
    out = []
    for p in pk:
        a, b = max(0, p - w), min(len(v), p + w)
        seg = v[a:b] - np.median(v)
        out.append(a + int(np.argmax(np.abs(seg))))
    return np.asarray(sorted(set(out)), int)


def heart_rate(beats: np.ndarray, fs: float = FS) -> tuple[float | None, float | None]:
    """(lpm, RR en s) por la mediana de los R-R."""
    if len(beats) < 3:
        return None, None
    rr = np.diff(beats) / fs
    rr = rr[(rr > 0.25) & (rr < 2.5)]
    if rr.size < 2:
        return None, None
    m = float(np.median(rr))
    return 60.0 / m, m


# -----------------------------------------------------------------------------
# Latido promedio y sus puntos
# -----------------------------------------------------------------------------

PRE, POST = 0.40, 0.65      # s antes y despues del R en el latido promedio


def template(v: np.ndarray, beats: np.ndarray, rr: float | None, fs: float = FS):
    """Latido mediano alineado en el R. Devuelve (senal, indice del R) o (None, None)."""
    pre = int(PRE * fs)
    post = int(min(POST, 0.85 * rr) * fs) if rr else int(POST * fs)
    segs = [v[b - pre:b + post] for b in beats if b - pre >= 0 and b + post <= len(v)]
    if not segs:
        return None, None
    tpl = np.median(np.stack(segs), axis=0)
    return tpl, pre


def _baseline(tpl: np.ndarray, qrs_on: int, fs: float) -> float:
    """Nivel isoelectrico: el tramo PR (justo antes del QRS)."""
    a = max(0, qrs_on - int(0.04 * fs))
    return float(np.median(tpl[a:qrs_on + 1])) if qrs_on > 0 else float(np.median(tpl))


def delineate(tpl: np.ndarray, r: int, rr: float | None, fs: float = FS) -> dict:
    """Inicio/fin del QRS, fin de T e inicio de P en un latido promedio (indices).

    `rr` (s) acota la busqueda: la T termina antes de ~0.62 RR y la P de este
    latido empieza despues de la T del anterior."""
    s = np.abs(np.gradient(_smooth(tpl, fs * 0.008))) * fs
    smax = float(s[max(0, r - int(0.08 * fs)):r + int(0.08 * fs)].max())
    thr = 0.12 * smax
    # QRS: desde el R hacia afuera hasta que la pendiente se queda baja 12 ms.
    hold = int(0.012 * fs)
    on = r
    while on > hold and not (s[on - hold:on] < thr).all():
        on -= 1
    off = r
    while off < len(s) - hold and not (s[off:off + hold] < thr).all():
        off += 1
    base = _baseline(tpl, on, fs)
    out = {"qrs_on": on, "qrs_off": off, "base": base}

    # T: pico despues del ST y antes de ~0.62 RR; fin donde la onda vuelve al 20 %
    # de su altura. (La tangente de mayor pendiente, el otro metodo clasico, dio QT
    # 5-25 ms mas cortos frente a lo que imprimio el equipo en las fotos reales, y
    # en una T baja se iba lejos.)
    a = off + int(0.06 * fs)
    b = min(len(tpl) - 1, r + int(min(0.62 * rr, 0.60) * fs)) if rr else len(tpl) - 1
    if b - a > int(0.08 * fs):
        seg = tpl[a:b] - base
        k = int(np.argmax(np.abs(seg)))
        amp = float(seg[k])
        if abs(amp) >= 0.05:
            t_peak = a + k
            sign = 1.0 if amp > 0 else -1.0
            end_lim = min(len(tpl) - 1, t_peak + int(0.30 * fs))
            after = _smooth((tpl[t_peak:end_lim] - base) * sign, fs * 0.01)
            low = np.flatnonzero(after < 0.2 * abs(amp))
            if low.size:
                out.update(t_peak=t_peak, t_end=t_peak + int(low[0]), t_amp=amp)

    # P: la onda mas grande entre 300 y 60 ms antes del QRS, despues de la T anterior.
    a = max(0, on - int(0.30 * fs))
    if rr and "t_end" in out:
        prev_t_end = out["t_end"] - int(rr * fs)
        a = max(a, prev_t_end + int(0.02 * fs))
    b = max(0, on - int(0.06 * fs))
    if b - a > int(0.05 * fs):
        seg = tpl[a:b] - base
        k = int(np.argmax(np.abs(seg)))
        amp = float(seg[k])
        # Una P de verdad es una onda: sube y vuelve a la linea base antes del QRS.
        back = abs(tpl[b] - base) < 0.5 * abs(amp)
        if abs(amp) >= 0.05 and back and 2 < k < len(seg) - 2:
            p_peak = a + k
            i = p_peak
            while i > a and abs(tpl[i] - base) > 0.15 * abs(amp):
                i -= 1
            if i > a:
                out.update(p_on=i, p_peak=p_peak, p_amp=amp)
    return out


def _net_qrs(tpl: np.ndarray, d: dict) -> float:
    seg = tpl[d["qrs_on"]:d["qrs_off"] + 1] - d["base"]
    return float(seg.max() + seg.min()) if seg.size else 0.0


def _axis(i_val: float | None, avf_val: float | None) -> int | None:
    if i_val is None or avf_val is None or (abs(i_val) < 1e-3 and abs(avf_val) < 1e-3):
        return None
    return int(round(math.degrees(math.atan2(avf_val, i_val))))


# -----------------------------------------------------------------------------
# Medicion completa
# -----------------------------------------------------------------------------

def _series(lt):
    """(t absoluto inicial, senal centro @FS, senal extremos @FS) de una derivacion."""
    t = np.asarray(lt.t, float)
    _, vc = _resample(t, np.asarray(lt.v, float))
    _, ve = _resample(t, extreme(np.asarray(lt.v_top, float), np.asarray(lt.v_bot, float)))
    return float(getattr(lt, "start_s", 0.0)), vc, ve


def _energy(v: np.ndarray) -> np.ndarray:
    d = np.gradient(_smooth(v, FS * 0.01)) * FS
    return _smooth(d ** 2, FS * 0.04)


def _lead_beats(ve: np.ndarray, start: float, ref_beats_s: np.ndarray | None,
                ref_energy: np.ndarray | None = None) -> np.ndarray:
    """Latidos de una derivacion: los de la tira de ritmo que caen en su ventana,
    ajustados al maximo local de pendiente; si no hay tira, los suyos.

    El inicio de cada fila en la foto se conoce con un error de unas decimas de
    segundo, asi que antes se alinea la derivacion con la tira de ritmo por la
    correlacion de sus energias (+-0.5 s)."""
    if ref_beats_s is None or ref_beats_s.size == 0:
        return detect_qrs(ve, rel=0.25)
    e = _energy(ve)
    shift = 0.0
    if ref_energy is not None and e.size > FS * 0.5:
        best = -np.inf
        en = (e - e.mean()) / (e.std() + 1e-12)
        for lag in range(-int(0.5 * FS), int(0.5 * FS) + 1, 2):
            a = int(round(start * FS)) + lag
            if a < 0 or a + len(e) > len(ref_energy):
                continue
            r = ref_energy[a:a + len(e)]
            c = float(np.dot(en, (r - r.mean()) / (r.std() + 1e-12)))
            if c > best:
                best, shift = c, lag / FS
    w = int(0.08 * FS)
    out = []
    for tb in ref_beats_s:
        i = int(round((tb - start - shift) * FS))
        if i < w or i >= len(ve) - w:
            continue
        j = i - w + int(np.argmax(e[i - w:i + w]))
        a, b = max(0, j - int(0.05 * FS)), min(len(ve), j + int(0.05 * FS))
        out.append(a + int(np.argmax(np.abs(ve[a:b] - np.median(ve)))))
    return np.asarray(out, int)


def measure(leads: dict, rhythm: list | None = None) -> dict:
    """Mediciones globales.

    `leads`: {nombre: derivacion} y `rhythm`: [derivacion], donde cada derivacion
    tiene t (s), v (centro del trazo, mV), v_top, v_bot y start_s (segundo de la
    hoja en que empieza, reloj comun a todas las filas).
    Devuelve lpm/ms/grados (None si no se pudo medir)."""
    out: dict = {"hr_bpm": None, "rr_ms": None, "pr_ms": None, "qrs_ms": None, "qt_ms": None,
                 "qtc_ms": None, "qtc_hodges_ms": None, "qtc_fridericia_ms": None,
                 "p_axis": None, "qrs_axis": None, "t_axis": None, "leads_measured": 0}

    # 1) Frecuencia por consenso. Los R-R de las 12 derivaciones (2-4 latidos cada
    # una) dan una mediana dificil de enganar; la tira de ritmo (10 s, mas latidos)
    # se usa si coincide con ella. Un pliegue o un salto del trazo en una sola fila
    # puede contarse como latido, pero no cambia la mediana de todas.
    lead_rr = []
    for lt in leads.values():
        _, vc, ve = _series(lt)
        b = detect_qrs(ve)
        if len(b) >= 2:
            d = np.diff(b) / FS
            lead_rr.extend(d[(d > 0.25) & (d < 2.5)].tolist())
    rr_leads = float(np.median(lead_rr)) if len(lead_rr) >= 3 else None
    ref = None
    for lt in reversed(rhythm or []):
        start, vc, ve = _series(lt)
        beats = detect_qrs(ve)
        hr, rr = heart_rate(beats)
        if hr is None:
            continue
        if rr_leads is None or abs(rr / rr_leads - 1) < 0.15:
            ref = (hr, rr, start + beats / FS, True, _energy(ve))
            break
    if ref is None and rr_leads is not None:
        ref = (60.0 / rr_leads, rr_leads, None, False, None)
    if ref is None:
        return out
    hr, rr, ref_beats_s, from_rhythm, ref_energy = ref
    out["hr_bpm"] = int(round(hr))
    out["rr_ms"] = int(round(rr * 1000))

    # 2) Latido promedio de cada derivacion y sus puntos.
    qrs, qt, pr = [], [], []
    tpls = {}
    for name, lt in leads.items():
        start, vc, ve = _series(lt)
        beats = _lead_beats(vc, start, ref_beats_s if from_rhythm else None, ref_energy)
        tc, r = template(vc, beats, rr) if len(beats) else (None, None)
        if tc is None and from_rhythm:
            # Los latidos de la tira no cayeron completos en la ventana de esta
            # derivacion (inicio de fila mal estimado): se usan los suyos.
            beats = detect_qrs(ve, rel=0.25)
            tc, r = template(vc, beats, rr) if len(beats) else (None, None)
        if tc is None:
            continue
        te, _ = template(ve, beats, rr)
        d = delineate(tc, r, rr)
        tpls[name] = (tc, te, d)
        q = (d["qrs_off"] - d["qrs_on"]) / FS * 1000
        if 40 <= q <= 200:
            qrs.append(q)
        if "t_end" in d and abs(d.get("t_amp", 0)) >= 0.1:
            qt_ms = (d["t_end"] - d["qrs_on"]) / FS * 1000
            if 200 <= qt_ms <= 650:
                qt.append(qt_ms)
        if "p_on" in d and name in ("II", "I", "aVF", "III"):
            p = (d["qrs_on"] - d["p_on"]) / FS * 1000
            if 80 <= p <= 320:
                pr.append(p)
    out["leads_measured"] = len(tpls)

    def global_value(vals, tol):
        """Valor global: percentil 75 de las derivaciones que coinciden con la
        mediana (+-tol ms). Una derivacion mal delineada no lo arrastra."""
        v = np.asarray(vals, float)
        near = v[np.abs(v - np.median(v)) <= tol]
        if near.size == 0:          # dos grupos lejanos: la de en medio
            near = v[[int(np.argmin(np.abs(v - np.median(v))))]]
        return float(np.percentile(near, 75))

    if qrs:
        out["qrs_ms"] = int(round(global_value(qrs, 40)))
    if qt:
        q = global_value(qt, 60)
    # QT imposible para la frecuencia (la T no puede acabar despues del siguiente
    # latido, ni el QTc salir del rango humano): no se reporta.
    if qt and q < 0.9 * rr * 1000 and 280 <= q / math.sqrt(rr) <= 620:
        out["qt_ms"] = int(round(q))
        out["qtc_ms"] = int(round(q / math.sqrt(rr)))
        out["qtc_hodges_ms"] = int(round(q + 1.75 * (hr - 60)))
        out["qtc_fridericia_ms"] = int(round(q / rr ** (1 / 3)))
    # PR solo si la P aparece en al menos dos de DI, DII, DIII, aVF (ritmo con P).
    if len(pr) >= 2:
        out["pr_ms"] = int(round(np.median(pr)))

    # 3) Ejes: amplitud neta en DI y aVF (con los picos completos del trazo).
    def net(name, key):
        if name not in tpls:
            return None
        tc, te, d = tpls[name]
        if key == "qrs":
            # Si el QRS de esta derivacion salio muy distinto del global, su inicio o
            # fin estan mal y el area se come la P o la T: se usa el QRS global
            # centrado en el latido.
            dur = (d["qrs_off"] - d["qrs_on"]) / FS * 1000
            if out["qrs_ms"] and abs(dur - out["qrs_ms"]) > 40:
                r_ = int(PRE * FS)
                half = int(out["qrs_ms"] / 2000 * FS)
                d = {**d, "qrs_on": r_ - half, "qrs_off": r_ + half}
            return _net_qrs(te, d)
        return d.get(f"{key}_amp")

    out["qrs_axis"] = _axis(net("I", "qrs"), net("aVF", "qrs"))
    out["t_axis"] = _axis(net("I", "t"), net("aVF", "t"))
    if out["pr_ms"] is not None:
        out["p_axis"] = _axis(net("I", "p"), net("aVF", "p"))
    return out


# -----------------------------------------------------------------------------
# Coherencia de las derivaciones de los miembros (Einthoven y Goldberger)
# -----------------------------------------------------------------------------

def _shift_to(ref_e: np.ndarray, e: np.ndarray, max_s: float = 0.3) -> int:
    """Desfase (muestras) que alinea la energia `e` con la de referencia."""
    best, lag_best = -np.inf, 0
    n = min(len(ref_e), len(e))
    a = (ref_e[:n] - ref_e[:n].mean()) / (ref_e[:n].std() + 1e-12)
    for lag in range(-int(max_s * FS), int(max_s * FS) + 1, 2):
        if lag >= 0:
            x, y = a[lag:], e[:n - lag]
        else:
            x, y = a[:n + lag], e[-lag:n]
        if len(x) < FS * 0.5:
            continue
        c = float(np.dot(x, (y - y.mean()) / (y.std() + 1e-12))) / len(x)
        if c > best:
            best, lag_best = c, lag
    return lag_best


def limb_consistency(leads: dict) -> dict | None:
    """Que tanto cumplen las derivaciones de los miembros DII = DI + DIII (Einthoven)
    y aVR + aVL + aVF = 0 (Goldberger).

    El electrocardiografo CALCULA DIII, aVR, aVL y aVF a partir de DI y DII, asi
    que en una hoja real las dos igualdades se cumplen. Si la lectura cruzo las
    derivaciones (formato equivocado, una fila perdida), fallan. Se comparan los
    latidos promedio tomados en los MISMOS instantes (los latidos de una derivacion
    llevados a las otras de su columna con el desfase entre filas).

    Devuelve {"einthoven_r": correlacion de DII con DI + DIII,
              "goldberger": |aVR + aVL + aVF| / (|aVR| + |aVL| + |aVF|)} o None."""
    need = ("I", "II", "III", "aVR", "aVL", "aVF")
    if any(k not in leads for k in need):
        return None
    series = {k: _series(leads[k])[2] for k in need}

    def group(names):
        ref = max(names, key=lambda k: np.ptp(series[k]))
        beats = detect_qrs(series[ref], rel=0.3)
        if len(beats) < 1:
            return None
        e_ref = _energy(series[ref])
        pre, post = int(0.25 * FS), int(0.45 * FS)
        out = {}
        for k in names:
            lag = 0 if k == ref else _shift_to(e_ref, _energy(series[k]))
            segs = [series[k][b - lag - pre:b - lag + post] for b in beats
                    if b - lag - pre >= 0 and b - lag + post <= len(series[k])]
            if not segs:
                return None
            t = np.median(np.stack(segs), axis=0)
            out[k] = t - np.median(t[:int(0.1 * FS)])
        return out

    a, b = group(("I", "II", "III")), group(("aVR", "aVL", "aVF"))
    if a is None or b is None:
        return None
    ein = max(float(np.corrcoef(np.roll(a["I"] + a["III"], s), a["II"])[0, 1]) for s in range(-10, 11, 2))
    g = b["aVR"] + b["aVL"] + b["aVF"]
    gold = float(np.linalg.norm(g) / (sum(np.linalg.norm(b[k]) for k in ("aVR", "aVL", "aVF")) + 1e-9))
    return {"einthoven_r": round(ein, 3), "goldberger": round(gold, 3)}
