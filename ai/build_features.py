"""
ECG Feature Builder  (P2.1 del pipeline del modelo)
===================================================

Convierte la SENAL extraida (formato largo, un punto de voltaje por muestra)
en una MATRIZ DE FEATURES: **una fila por imagen** lista para entrenar XGBoost.

ENTRADA:
  outputs/dataset_v3/ecg_dataset_physical.csv
    columnas: derivacion, sample_idx, t_seg, voltage_mV, x_px, y_px, label, image
    929 imagenes x 13 derivaciones (12 estandar + 1 ritmo "Extra(X)") x 500 muestras.

SALIDA (en --output-dir, por defecto outputs/model/):
  features.csv   -> 1 fila por imagen: [image, label, <features...>]
  baseline.json  -> media/desv de cada feature para la clase Normal
                    (alimenta el localizador de anomalias por z-score)

ESTRATEGIA (hibrida y robusta):
  - Features ESTADISTICAS por derivacion: siempre se calculan (numpy/scipy).
  - Features CLINICAS por derivacion: best-effort con neurokit2 + scipy
    (FC, RR, amplitud R/S/T, desnivel ST). Si una derivacion falla -> NaN
    (XGBoost maneja NaN de forma nativa).
  - ~25 features x 13 derivaciones + globales  ~= 325+ columnas.

USO:
  python build_features.py
  python build_features.py --signals outputs/dataset_v3/ecg_dataset_physical.csv \
                           --output-dir outputs/model --limit 20   # debug
  python build_features.py --baseline-from outputs/model/features.csv  # solo baseline.json

DEPENDENCIAS: numpy, pandas, scipy, neurokit2
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import signal as sp_signal
from scipy import stats as sp_stats

warnings.filterwarnings("ignore")  # neurokit2/scipy son ruidosos en senales cortas

try:
    import neurokit2 as nk
    HAVE_NK = True
except Exception:  # pragma: no cover - neurokit2 deberia estar instalado
    HAVE_NK = False


# Las 12 derivaciones estandar, en orden clinico fijo (columnas estables).
STANDARD_LEADS = ["I", "II", "III", "aVR", "aVL", "aVF",
                  "V1", "V2", "V3", "V4", "V5", "V6"]
VALID_LABELS = {"HB", "MI", "Normal", "PMI"}  # 4 clases reales; descarta basura (ej. visualizaciones)
RHYTHM_KEY = "rhythm"          # nombre canonico para la derivacion de ritmo Extra(X)
DEFAULT_FS = 160.0             # Hz, fallback si no se puede estimar
ST_OFFSET_S = 0.06            # 60 ms tras el punto J para medir desnivel ST
J_OFFSET_S = 0.04             # punto J ~40 ms tras el pico R


# =============================================================================
# FEATURES POR DERIVACION
# =============================================================================

def _safe(x: float) -> float:
    """Convierte a float finito o NaN."""
    try:
        x = float(x)
        return x if np.isfinite(x) else np.nan
    except Exception:
        return np.nan


def estimate_fs(t_seg: np.ndarray) -> float:
    """Frecuencia de muestreo a partir del paso temporal mediano."""
    if t_seg.size < 2:
        return DEFAULT_FS
    dt = np.median(np.diff(t_seg))
    if not np.isfinite(dt) or dt <= 0:
        return DEFAULT_FS
    return float(1.0 / dt)


def statistical_features(v: np.ndarray) -> dict:
    """Descriptores de forma de onda que SIEMPRE se pueden calcular."""
    v = v[np.isfinite(v)]
    if v.size == 0:
        return {k: np.nan for k in
                ("mean", "std", "min", "max", "ptp", "rms", "median", "iqr",
                 "skew", "kurt", "energy", "mean_abs", "zero_cross", "n_peaks")}
    baseline = np.median(v)
    vc = v - baseline
    zero_cross = int(np.sum(np.diff(np.sign(vc)) != 0))
    # picos prominentes (densidad de actividad)
    try:
        pk, _ = sp_signal.find_peaks(v, prominence=0.1)
        n_peaks = int(pk.size)
    except Exception:
        n_peaks = np.nan
    return {
        "mean": _safe(np.mean(v)),
        "std": _safe(np.std(v)),
        "min": _safe(np.min(v)),
        "max": _safe(np.max(v)),
        "ptp": _safe(np.ptp(v)),
        "rms": _safe(np.sqrt(np.mean(v ** 2))),
        "median": _safe(baseline),
        "iqr": _safe(np.subtract(*np.percentile(v, [75, 25]))),
        "skew": _safe(sp_stats.skew(v)),
        "kurt": _safe(sp_stats.kurtosis(v)),
        "energy": _safe(np.sum(v ** 2)),
        "mean_abs": _safe(np.mean(np.abs(vc))),
        "zero_cross": float(zero_cross),
        "n_peaks": float(n_peaks) if np.isfinite(n_peaks) else np.nan,
    }


def detect_rpeaks(v: np.ndarray, fs: float) -> np.ndarray:
    """R-peaks via neurokit2; fallback a scipy.find_peaks."""
    if HAVE_NK:
        try:
            clean = nk.ecg_clean(v, sampling_rate=fs)
            _, info = nk.ecg_peaks(clean, sampling_rate=fs)
            rp = np.asarray(info.get("ECG_R_Peaks", []), dtype=int)
            if rp.size >= 2:
                return rp
        except Exception:
            pass
    # Fallback robusto: picos separados >=250 ms, prominencia sobre la mediana
    vc = v - np.median(v)
    try:
        dist = max(1, int(0.25 * fs))
        prom = max(0.05, 0.3 * np.std(vc))
        pk, _ = sp_signal.find_peaks(vc, distance=dist, prominence=prom)
        return pk.astype(int)
    except Exception:
        return np.array([], dtype=int)


def clinical_features(v: np.ndarray, fs: float) -> dict:
    """FC, variabilidad RR, amplitudes R/S/T y desnivel ST (best-effort)."""
    out = {k: np.nan for k in
           ("hr", "rr_mean", "rr_std", "r_amp", "s_amp", "t_amp",
            "st_level", "qrs_amp", "n_beats")}
    rp = detect_rpeaks(v, fs)
    out["n_beats"] = float(rp.size)
    if rp.size == 0:
        return out
    baseline = np.median(v)
    # Amplitud R = mediana del voltaje en los picos (sobre la linea de base)
    out["r_amp"] = _safe(np.median(v[rp]) - baseline)
    if rp.size >= 2:
        rr = np.diff(rp) / fs  # segundos
        out["rr_mean"] = _safe(np.mean(rr))
        out["rr_std"] = _safe(np.std(rr))
        out["hr"] = _safe(60.0 / np.mean(rr))

    j_off = int(J_OFFSET_S * fs)
    st_off = int(ST_OFFSET_S * fs)
    win_s = int(0.05 * fs)   # ventana onda S tras R
    win_t = int(0.30 * fs)   # ventana onda T tras R
    s_amps, t_amps, st_levels, qrs_amps = [], [], [], []
    for r in rp:
        # Onda S: minimo en ~50 ms tras R
        s_end = min(v.size, r + win_s)
        if s_end > r + 1:
            s_min = np.min(v[r:s_end])
            s_amps.append(s_min - baseline)
            qrs_amps.append(v[r] - s_min)
        # Punto J + 60 ms -> desnivel ST
        j = r + j_off + st_off
        if j < v.size:
            st_levels.append(v[j] - baseline)
        # Onda T: maximo en ventana 100-300 ms tras R
        t_start = min(v.size, r + int(0.10 * fs))
        t_end = min(v.size, r + win_t)
        if t_end > t_start + 1:
            t_amps.append(np.max(v[t_start:t_end]) - baseline)
    if s_amps:
        out["s_amp"] = _safe(np.median(s_amps))
        out["qrs_amp"] = _safe(np.median(qrs_amps))
    if t_amps:
        out["t_amp"] = _safe(np.median(t_amps))
    if st_levels:
        out["st_level"] = _safe(np.median(st_levels))
    return out


def lead_features(v: np.ndarray, t: np.ndarray) -> dict:
    """Vector de features de UNA derivacion."""
    fs = estimate_fs(t)
    feats = {}
    feats.update(statistical_features(v))
    feats.update(clinical_features(v, fs))
    return feats


# =============================================================================
# ENSAMBLADO POR IMAGEN
# =============================================================================

def image_features(group: pd.DataFrame) -> dict:
    """Une las features de las 12 derivaciones + la de ritmo en una fila."""
    row: dict = {}
    leads = {d: g for d, g in group.groupby("derivacion")}

    # 12 derivaciones estandar (columnas estables aunque falte alguna)
    for lead in STANDARD_LEADS:
        g = leads.get(lead)
        if g is not None and len(g) > 0:
            g = g.sort_values("sample_idx")
            f = lead_features(g["voltage_mV"].to_numpy(),
                              g["t_seg"].to_numpy())
        else:
            f = {k: np.nan for k in lead_features(np.array([0.0, 0.0]),
                                                  np.array([0.0, 1.0]))}
        for k, val in f.items():
            row[f"{lead}_{k}"] = val

    # Derivacion de ritmo: Extra(X), nombre variable -> canonico "rhythm"
    rhythm = next((g for d, g in leads.items()
                   if re.match(r"Extra\(", str(d))), None)
    if rhythm is not None and len(rhythm) > 0:
        rhythm = rhythm.sort_values("sample_idx")
        f = lead_features(rhythm["voltage_mV"].to_numpy(),
                          rhythm["t_seg"].to_numpy())
    else:
        f = {k: np.nan for k in lead_features(np.array([0.0, 0.0]),
                                              np.array([0.0, 1.0]))}
    for k, val in f.items():
        row[f"{RHYTHM_KEY}_{k}"] = val

    return row


def build(signals_csv: Path, out_dir: Path, limit: int | None) -> None:
    t0 = time.time()
    print(f"[1/4] Leyendo senales: {signals_csv}")
    df = pd.read_csv(signals_csv)
    needed = {"derivacion", "sample_idx", "t_seg", "voltage_mV", "label", "image"}
    missing = needed - set(df.columns)
    if missing:
        sys.exit(f"ERROR: faltan columnas en el CSV: {missing}")

    # Descartar filas con labels no validos (ej. visualizaciones coladas al build)
    invalid = set(df["label"].unique()) - VALID_LABELS
    if invalid:
        n0 = df["image"].nunique()
        df = df[df["label"].isin(VALID_LABELS)]
        print(f"      Descartados labels no validos {invalid}: "
              f"{n0 - df['image'].nunique()} imagen(es) fuera.")

    images = list(df["image"].drop_duplicates())
    if limit:
        images = images[:limit]
    print(f"      {len(images)} imagenes a procesar "
          f"({df['label'].nunique()} clases).")

    # groupby una sola vez es mas rapido que filtrar por imagen en bucle
    df = df[df["image"].isin(images)]
    rows = []
    print("[2/4] Extrayendo features por imagen...")
    for i, (image, g) in enumerate(df.groupby("image", sort=False), 1):
        feats = image_features(g)
        feats["image"] = image
        feats["label"] = g["label"].iloc[0]
        rows.append(feats)
        if i % 50 == 0 or i == len(images):
            print(f"      {i}/{len(images)}  ({(time.time()-t0):.0f}s)")

    feat_df = pd.DataFrame(rows)
    # Orden de columnas: image, label, luego features
    cols = ["image", "label"] + [c for c in feat_df.columns
                                 if c not in ("image", "label")]
    feat_df = feat_df[cols]

    out_dir.mkdir(parents=True, exist_ok=True)
    feat_path = out_dir / "features.csv"
    feat_df.to_csv(feat_path, index=False)
    n_feat = len(cols) - 2
    print(f"[3/4] Guardado {feat_path}  ->  {len(feat_df)} filas x {n_feat} features")

    write_baseline(feat_df, out_dir)
    print(f"\nListo en {time.time()-t0:.0f}s. "
          f"Distribucion de clases:\n{feat_df['label'].value_counts().to_string()}")


def write_baseline(feat_df: pd.DataFrame, out_dir: Path) -> Path:
    """baseline.json: media/desv por feature de la clase Normal."""
    print("[4/4] Calculando baseline (clase Normal) -> baseline.json")
    normal = feat_df[feat_df["label"] == "Normal"]
    feat_cols = [c for c in feat_df.columns if c not in ("image", "label")]
    if len(normal) == 0:
        print("      AVISO: no hay filas 'Normal'; baseline vacio.")
        baseline = {}
    else:
        baseline = {
            "class": "Normal",
            "n_samples": int(len(normal)),
            "features": {
                c: {"mean": _safe(normal[c].mean()),
                    "std": _safe(normal[c].std())}
                for c in feat_cols
            },
        }
    out_dir.mkdir(parents=True, exist_ok=True)
    base_path = out_dir / "baseline.json"
    base_path.write_text(json.dumps(baseline, indent=2, ensure_ascii=False),
                         encoding="utf-8")
    print(f"      Guardado {base_path}")
    return base_path


def main() -> None:
    ap = argparse.ArgumentParser(description="Construye la matriz de features de ECG.")
    ap.add_argument("--signals", type=Path,
                    default=Path("outputs/dataset_v3/ecg_dataset_physical.csv"),
                    help="CSV de senales en formato largo.")
    ap.add_argument("--output-dir", type=Path, default=Path("outputs/model"),
                    help="Carpeta de salida (features.csv, baseline.json).")
    ap.add_argument("--limit", type=int, default=None,
                    help="Procesar solo N imagenes (debug).")
    ap.add_argument("--baseline-from", type=Path, default=None,
                    help="Solo genera baseline.json desde un features.csv existente, "
                         "sin extraer senales (lo usa el Dockerfile de la IA).")
    args = ap.parse_args()
    if args.baseline_from:
        if not args.baseline_from.exists():
            sys.exit(f"ERROR: no existe {args.baseline_from}")
        write_baseline(pd.read_csv(args.baseline_from), args.output_dir)
        return
    if not args.signals.exists():
        sys.exit(f"ERROR: no existe {args.signals}")
    if not HAVE_NK:
        print("AVISO: neurokit2 no disponible; solo features estadisticas + scipy.")
    build(args.signals, args.output_dir, args.limit)


if __name__ == "__main__":
    main()
