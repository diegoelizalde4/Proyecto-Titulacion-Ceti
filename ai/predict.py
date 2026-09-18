"""
ECG Predict  (P2.3 - nucleo de inferencia)
==========================================

Inferencia de UNA imagen de ECG -> JSON del CONTRATO /predict (plan §6.3).
Reutiliza EXACTAMENTE la misma ruta de senal y features que el entrenamiento
(process_single_ecg.process_one -> mV fisicos -> build_features.image_features),
de modo que las features de servicio coinciden con las de train_model.py.

Salida (contrato):
  {
    "model_version": "1.0.0",
    "predicted_class": "MI",
    "confidence": {"MI":0.88, "HB":0.07, "PMI":0.04, "Normal":0.01},
    "anomalies": [{"lead":"V1","label":"Desnivel ST","z":3.4,"bbox":[x,y,w,h]}],
    "calibration": {"mm_per_s":25, "mm_per_mV":10, "ok": true},
    "quality": {"is_ecg": true, "score": 1.0, "n_valid_leads": 13, "reasons": []},
    "processing_ms": 1840
  }

USO CLI:
    python predict.py samples/Prueba3.jpg
    python predict.py samples/Prueba3.jpg --model outputs/model/model.pkl

USO COMO MODULO (lo importa serve.py):
    from predict import EcgPredictor
    pred = EcgPredictor()                 # carga modelo + baseline una vez
    result = pred.predict("imagen.jpg")
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

import build_features as bf
import signal_quality as sq
from process_single_ecg import process_one

# Features clinicas que vigila el localizador de anomalias y su etiqueta legible.
ANOMALY_FEATURES = {
    "st_level": "Desnivel ST",
    "r_amp": "Amplitud R anomala",
    "t_amp": "Onda T anomala",
    "qrs_amp": "QRS anomalo",
}
DEFAULT_MODEL = Path("outputs/model/model.pkl")
DEFAULT_BASELINE = Path("outputs/model/baseline.json")


def _signals_to_long_df(signals_physical: dict) -> pd.DataFrame:
    """Convierte {lead: [{sample_idx,t_seg,voltage_mV,...}]} a DataFrame largo."""
    rows = []
    for lead, pts in signals_physical.items():
        for p in pts:
            rows.append({"derivacion": lead,
                         "sample_idx": p["sample_idx"],
                         "t_seg": p["t_seg"],
                         "voltage_mV": p["voltage_mV"]})
    return pd.DataFrame(rows)


# Imagenes que genera process_one y nombre con que viajan en la respuesta.
VISUALS = {"overlay": "overlay", "calibration": "calibration", "waveforms": "waveforms", "grid": "grid"}
VISUAL_MAX_WIDTH = 1600


def _encode_visuals(paths: dict) -> dict:
    """Lee las imagenes del procesamiento, las reduce y las devuelve en JPEG base64."""
    from PIL import Image
    out = {}
    for key, name in VISUALS.items():
        p = paths.get(key)
        if not p or not Path(p).exists():
            continue
        with Image.open(p) as im:
            im = im.convert("RGB")
            if im.width > VISUAL_MAX_WIDTH:
                im = im.resize((VISUAL_MAX_WIDTH, round(im.height * VISUAL_MAX_WIDTH / im.width)))
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=82, optimize=True)
        out[name] = base64.b64encode(buf.getvalue()).decode("ascii")
    return out


class EcgPredictor:
    """Carga el modelo + baseline una sola vez y predice imagenes."""

    def __init__(self, model_path: Path = DEFAULT_MODEL,
                 baseline_path: Path = DEFAULT_BASELINE):
        import joblib
        if not Path(model_path).exists():
            raise FileNotFoundError(
                f"No existe el modelo {model_path}. Corre train_model.py primero.")
        bundle = joblib.load(model_path)
        self.model = bundle["model"]
        self.classes = bundle["label_encoder_classes"]
        self.feature_columns = bundle["feature_columns"]
        self.model_version = bundle.get("model_version", "0.0.0")
        self.baseline = {}
        if Path(baseline_path).exists():
            data = json.loads(Path(baseline_path).read_text(encoding="utf-8"))
            self.baseline = data.get("features", {})

    # -- features -----------------------------------------------------------
    def _features_row(self, signals_physical: dict) -> dict:
        """Mismas features que en entrenamiento (build_features.image_features)."""
        df = _signals_to_long_df(signals_physical)
        return bf.image_features(df)

    # -- anomalias por z-score ---------------------------------------------
    def _anomalies(self, feats: dict, cells: dict, z_thresh: float) -> list[dict]:
        out = []
        for lead in bf.STANDARD_LEADS:
            for fkey, flabel in ANOMALY_FEATURES.items():
                col = f"{lead}_{fkey}"
                base = self.baseline.get(col)
                if not base:
                    continue
                val = feats.get(col)
                mean, std = base.get("mean"), base.get("std")
                if val is None or mean is None or not std or std == 0:
                    continue
                if not np.isfinite(val):
                    continue
                z = (val - mean) / std
                if abs(z) >= z_thresh:
                    bbox = None
                    cell = cells.get(lead) if cells else None
                    if cell is not None:
                        x0, y0, x1, y1 = cell
                        bbox = [int(x0), int(y0), int(x1 - x0), int(y1 - y0)]
                    out.append({
                        "lead": lead, "label": flabel, "feature": fkey,
                        "z": round(float(z), 2),
                        "value": round(float(val), 4),
                        "normal_mean": round(float(mean), 4),
                        "normal_std": round(float(std), 4),
                        "direction": "alta" if z > 0 else "baja",
                        "bbox": bbox,
                    })
        # mas anomalo primero
        out.sort(key=lambda a: abs(a["z"]), reverse=True)
        return out

    # -- prediccion ---------------------------------------------------------
    def predict(self, image_path, z_thresh: float = 3.0, visuals: bool = False,
                layout: dict | None = None) -> dict:
        """
        visuals=True agrega las imagenes del procesamiento de ESTA imagen (JPEG en base64).
        layout: distribucion manual de las derivaciones (ecg_grid.validate_layout).
        """
        t0 = time.time()
        with tempfile.TemporaryDirectory() as tmp:
            result = process_one(Path(image_path), output_dir=Path(tmp),
                                 save_csv=False, save_viz=visuals, verbose=False, layout=layout)
            images = _encode_visuals(result.get("paths", {})) if visuals else {}
        signals = result["signals"]
        scale = result.get("scale", {}) or {}
        # Recuadros en coordenadas de la foto subida (si se enderezo, ya vienen
        # de vuelta desde el lienzo del dataset).
        cells = result.get("cells_photo") or result.get("cells", {}) or {}

        calibration_ok = not bool(scale.get("fallback", True))
        # Compuerta de validez: ¿la señal extraída es un ECG plausible?
        quality = sq.assess_quality(signals, calibration_ok=calibration_ok)
        # Como se ubico la cuadricula: "rosa" (imagen limpia), "marco" (foto
        # enderezada por su marco) o "estimada" (no se encontro: revisar las derivaciones).
        quality["grid"] = result.get("grid_method", "estimada")

        feats = self._features_row(signals)
        X = pd.DataFrame([{c: feats.get(c, np.nan)
                           for c in self.feature_columns}])
        proba = self.model.predict_proba(X)[0]
        idx = int(np.argmax(proba))
        confidence = {self.classes[i]: round(float(proba[i]), 4)
                      for i in range(len(self.classes))}

        anomalies = self._anomalies(feats, cells, z_thresh)
        # Senal obtenida de las derivaciones anomalas + II de referencia (para graficar).
        focus = list(dict.fromkeys([a["lead"] for a in anomalies] + ["II"]))
        signals_out = {}
        for lead in focus:
            pts = signals.get(lead) or []
            if not pts:
                continue
            signals_out[lead] = {
                "t": [round(p["t_seg"], 3) for p in pts],
                "v": [round(p["voltage_mV"], 4) for p in pts],
            }

        return {
            "model_version": self.model_version,
            "predicted_class": self.classes[idx],
            "confidence": confidence,
            "anomalies": anomalies,
            "signals": signals_out,
            "calibration": {
                "mm_per_s": 25,
                "mm_per_mV": 10,
                "sec_per_px": scale.get("sec_per_px"),
                "mv_per_px": scale.get("mv_per_px"),
                "ok": calibration_ok,
            },
            "quality": quality,
            # Donde quedaron el marco y las divisiones: la web lo dibuja para corregirlo.
            "layout": result.get("layout"),
            **({"visuals": images} if visuals else {}),
            "processing_ms": round((time.time() - t0) * 1000, 1),
        }


def main() -> None:
    ap = argparse.ArgumentParser(description="Predice la clase de una imagen de ECG.")
    ap.add_argument("image", type=Path, help="Ruta a la imagen de ECG.")
    ap.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    ap.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE)
    ap.add_argument("--z-thresh", type=float, default=3.0,
                    help="Umbral |z| para marcar una anomalia.")
    args = ap.parse_args()
    if not args.image.exists():
        sys.exit(f"ERROR: no existe la imagen {args.image}")
    pred = EcgPredictor(args.model, args.baseline)
    result = pred.predict(args.image, z_thresh=args.z_thresh)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
