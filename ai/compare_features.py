"""
Mide el desfase entre entrenamiento e inferencia.

El modelo en produccion se entreno con features.csv de junio. En cada prediccion,
predict.py recalcula las caracteristicas con el pipeline ACTUAL. Si el pipeline
cambio, el modelo recibe numeros distintos a los que vio al entrenar. Este script
evalua un modelo sobre las imagenes del holdout (mismo split que train_model.py)
usando dos juegos de caracteristicas: las de entrenamiento y las del pipeline actual.

    python compare_features.py --model outputs/model/model.pkl \
        --train-features outputs/model/features.csv \
        --current-features outputs/model_v4/features.csv
"""
from __future__ import annotations

import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, recall_score
from sklearn.model_selection import train_test_split

from train_model import CLASSES, RANDOM_STATE


def holdout_images(features: Path, test_size: float = 0.2) -> set[str]:
    df = pd.read_csv(features)
    df = df[df["label"].isin(CLASSES)].reset_index(drop=True)
    _, te = train_test_split(df, test_size=test_size, stratify=df["label"], random_state=RANDOM_STATE)
    return set(te["image"])


def evaluate(bundle: dict, features: Path, images: set[str]) -> dict:
    df = pd.read_csv(features)
    df = df[df["image"].isin(images)]
    X = pd.DataFrame({c: df[c] if c in df.columns else np.nan for c in bundle["feature_columns"]})
    classes = list(bundle["label_encoder_classes"])
    pred = [classes[i] for i in bundle["model"].predict(X)]
    rec = recall_score(df["label"], pred, labels=classes, average=None, zero_division=0)
    return {"n": len(df), "accuracy": accuracy_score(df["label"], pred),
            "recall": {c: round(float(r), 3) for c, r in zip(classes, rec)}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", type=Path, required=True)
    ap.add_argument("--train-features", type=Path, required=True)
    ap.add_argument("--current-features", type=Path, required=True)
    args = ap.parse_args()
    bundle = joblib.load(args.model)
    images = holdout_images(args.train_features)
    for name, feats in (("caracteristicas de entrenamiento", args.train_features),
                        ("caracteristicas del pipeline actual", args.current_features)):
        r = evaluate(bundle, feats, images)
        print(f"{name:38s} n={r['n']:3d} accuracy={r['accuracy']:.3f} recall={r['recall']}")


if __name__ == "__main__":
    main()
