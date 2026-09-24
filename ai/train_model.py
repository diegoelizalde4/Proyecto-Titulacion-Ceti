"""
ECG Model Trainer  (P2.2 del pipeline del modelo)
=================================================

Entrena y evalua el clasificador XGBoost de 4 clases (HB, MI, Normal, PMI)
sobre la matriz de features generada por build_features.py.

ENTRADA:
  outputs/model/features.csv   (1 fila por imagen: image, label, <features...>)

SALIDA (en --output-dir, por defecto outputs/model/):
  model.pkl        -> bundle {modelo, label_encoder, columnas, version, metricas}
  metrics.json     -> accuracy, F1 por clase, matriz de confusion, CV, etc.
  confusion.png    -> matriz de confusion del holdout
  importance.csv   -> top features por ganancia (gain)
  shap_summary.png -> (opcional, --shap) interpretabilidad

METODOLOGIA:
  - Split estratificado train/holdout (--test-size, def 0.2).
  - Validacion cruzada estratificada k-fold sobre train (dataset chico ~928).
  - XGBoost multiclase (maneja NaN de forma nativa -> no imputamos).
  - Gate de accuracy (R-02): falla si holdout < --min-accuracy.

USO:
  python train_model.py
  python train_model.py --shap --min-accuracy 0.75
  python train_model.py --features outputs/model/features.csv --output-dir outputs/model

DEPENDENCIAS: pandas, numpy, scikit-learn, xgboost, matplotlib, joblib (+ shap opcional)
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

MODEL_VERSION = "1.2.0"  # 1.2.0 (2026-09-23): senales leidas con ecg_photo (el mismo lector que las fotos)
#                           1.1.0 (2026-09-17): filas por trazos (capa 3b) y features del pipeline actual
CLASSES = ["HB", "MI", "Normal", "PMI"]
RANDOM_STATE = 42


def load_features(path: Path) -> tuple[pd.DataFrame, pd.Series, list[str], pd.Series]:
    df = pd.read_csv(path)
    if "label" not in df.columns:
        sys.exit("ERROR: features.csv no tiene columna 'label'.")
    df = df[df["label"].isin(CLASSES)].reset_index(drop=True)
    feat_cols = [c for c in df.columns if c not in ("image", "label")]
    X = df[feat_cols]
    y = df["label"]
    images = df["image"] if "image" in df.columns else pd.Series(range(len(df)))
    # Quitar columnas totalmente vacias (NaN en todo)
    keep = [c for c in feat_cols if X[c].notna().any()]
    dropped = sorted(set(feat_cols) - set(keep))
    if dropped:
        print(f"      Columnas vacias descartadas ({len(dropped)}): "
              f"{dropped[:6]}{'...' if len(dropped) > 6 else ''}")
    return X[keep], y, keep, images


def main() -> None:
    ap = argparse.ArgumentParser(description="Entrena XGBoost de ECG (4 clases).")
    ap.add_argument("--features", type=Path,
                    default=Path("outputs/model/features.csv"))
    ap.add_argument("--output-dir", type=Path, default=Path("outputs/model"))
    ap.add_argument("--test-size", type=float, default=0.2)
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--min-accuracy", type=float, default=0.0,
                    help="Gate R-02: error si holdout accuracy < umbral.")
    ap.add_argument("--shap", action="store_true",
                    help="Calcular SHAP (mas lento).")
    ap.add_argument("--signal-source", choices=["ecg_photo", "capas"], default="ecg_photo",
                    help="Con que se leyeron las senales de las features (lo usa predict.py).")
    ap.add_argument("--class-weight", choices=["none", "balanced"], default="none",
                    help="Pesos sensibles al costo (recall-aware). 'balanced' favorece "
                         "las clases minoritarias para priorizar sensibilidad (ver ADR-005).")
    args = ap.parse_args()

    if not args.features.exists():
        sys.exit(f"ERROR: no existe {args.features}. Corre build_features.py primero.")

    from sklearn.preprocessing import LabelEncoder
    from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
    from sklearn.metrics import (accuracy_score, f1_score, classification_report,
                                 confusion_matrix, roc_auc_score, recall_score)
    from sklearn.utils.class_weight import compute_sample_weight
    from xgboost import XGBClassifier
    import joblib

    t0 = time.time()
    print(f"[1/5] Cargando features: {args.features}")
    X, y, feat_cols, images = load_features(args.features)
    print(f"      {len(X)} muestras x {len(feat_cols)} features")
    print(f"      Clases:\n{y.value_counts().to_string()}")

    le = LabelEncoder().fit(CLASSES)
    y_enc = le.transform(y)

    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y_enc, test_size=args.test_size, stratify=y_enc,
        random_state=RANDOM_STATE)

    def make_model() -> "XGBClassifier":
        return XGBClassifier(
            n_estimators=400, max_depth=4, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8,
            objective="multi:softprob", num_class=len(CLASSES),
            eval_metric="mlogloss", tree_method="hist",
            random_state=RANDOM_STATE, n_jobs=-1)

    print(f"[2/5] Validacion cruzada estratificada ({args.folds}-fold) sobre train...")
    skf = StratifiedKFold(n_splits=args.folds, shuffle=True,
                          random_state=RANDOM_STATE)
    cv_acc = cross_val_score(make_model(), X_tr, y_tr, cv=skf, scoring="accuracy")
    cv_f1 = cross_val_score(make_model(), X_tr, y_tr, cv=skf,
                            scoring="f1_macro")
    print(f"      CV accuracy:  {cv_acc.mean():.3f} +/- {cv_acc.std():.3f}")
    print(f"      CV F1-macro:  {cv_f1.mean():.3f} +/- {cv_f1.std():.3f}")

    # Pesos sensibles al costo (recall-aware, ADR-005)
    cw = None if args.class_weight == "none" else "balanced"
    sw = compute_sample_weight(cw, y_tr) if cw else None
    if cw:
        print(f"      Pesos de clase: {cw} (prioriza sensibilidad de minoritarias).")

    print("[3/5] Entrenando modelo final y evaluando en holdout...")
    model = make_model().fit(X_tr, y_tr, sample_weight=sw)
    y_pred = model.predict(X_te)
    y_proba = model.predict_proba(X_te)
    acc = accuracy_score(y_te, y_pred)
    f1m = f1_score(y_te, y_pred, average="macro")
    rec_macro = recall_score(y_te, y_pred, average="macro")
    rec_per = recall_score(y_te, y_pred, average=None, labels=range(len(CLASSES)))
    print("      Recall (sensibilidad) por clase: " +
          ", ".join(f"{c}={r:.3f}" for c, r in zip(le.classes_, rec_per)))
    try:
        auc = roc_auc_score(y_te, y_proba, multi_class="ovr", average="macro")
    except Exception:
        auc = float("nan")
    print(f"      Holdout accuracy: {acc:.3f} | F1-macro: {f1m:.3f} | "
          f"ROC-AUC(ovr): {auc:.3f}")
    report = classification_report(y_te, y_pred, target_names=le.classes_,
                                   output_dict=True, zero_division=0)
    print(classification_report(y_te, y_pred, target_names=le.classes_,
                                zero_division=0))
    cm = confusion_matrix(y_te, y_pred)

    args.output_dir.mkdir(parents=True, exist_ok=True)

    # --- Matriz de confusion (PNG) ---
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(5, 4.2))
        im = ax.imshow(cm, cmap="Blues")
        ax.set_xticks(range(len(CLASSES))); ax.set_yticks(range(len(CLASSES)))
        ax.set_xticklabels(le.classes_); ax.set_yticklabels(le.classes_)
        ax.set_xlabel("Prediccion"); ax.set_ylabel("Real")
        ax.set_title(f"Matriz de confusion (acc={acc:.2f})")
        for i in range(len(CLASSES)):
            for j in range(len(CLASSES)):
                ax.text(j, i, cm[i, j], ha="center", va="center",
                        color="white" if cm[i, j] > cm.max() / 2 else "black")
        fig.colorbar(im, fraction=0.046)
        fig.tight_layout()
        fig.savefig(args.output_dir / "confusion.png", dpi=130)
        plt.close(fig)
    except Exception as e:
        print(f"      AVISO: no se pudo graficar matriz de confusion: {e}")

    # --- Importancia de features (gain) ---
    importance = (pd.Series(model.feature_importances_, index=feat_cols)
                  .sort_values(ascending=False))
    importance.to_csv(args.output_dir / "importance.csv",
                      header=["importance"])
    print(f"[4/5] Top 10 features (gain):")
    print(importance.head(10).to_string())

    # --- SHAP (opcional) ---
    if args.shap:
        try:
            import shap
            import matplotlib.pyplot as plt
            print("      Calculando SHAP...")
            expl = shap.TreeExplainer(model)
            sv = expl.shap_values(X_te)
            shap.summary_plot(sv, X_te, feature_names=feat_cols,
                              class_names=list(le.classes_), show=False)
            plt.tight_layout()
            plt.savefig(args.output_dir / "shap_summary.png", dpi=130,
                        bbox_inches="tight")
            plt.close()
            print("      Guardado shap_summary.png")
        except Exception as e:
            print(f"      AVISO: SHAP fallo: {e}")

    # --- Guardar bundle + metricas ---
    bundle = {
        "model": model,
        "label_encoder_classes": list(le.classes_),
        "feature_columns": feat_cols,
        "model_version": MODEL_VERSION,
        "class_weight": args.class_weight,
        "signal_source": args.signal_source,
    }
    joblib.dump(bundle, args.output_dir / "model.pkl")
    metrics = {
        "model_version": MODEL_VERSION,
        "n_samples": int(len(X)),
        "n_features": len(feat_cols),
        "classes": list(le.classes_),
        "class_weight": args.class_weight,
        "cv": {"accuracy_mean": float(cv_acc.mean()),
               "accuracy_std": float(cv_acc.std()),
               "f1_macro_mean": float(cv_f1.mean()),
               "f1_macro_std": float(cv_f1.std()),
               "folds": args.folds},
        "holdout": {"accuracy": float(acc), "f1_macro": float(f1m),
                    "recall_macro": float(rec_macro),
                    "recall_per_class": {c: float(r) for c, r
                                         in zip(le.classes_, rec_per)},
                    "roc_auc_ovr": float(auc) if np.isfinite(auc) else None,
                    "test_size": args.test_size,
                    "confusion_matrix": cm.tolist(),
                    "per_class": report},
        "trained_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    (args.output_dir / "metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[5/5] Guardado model.pkl + metrics.json en {args.output_dir}")
    print(f"\nListo en {time.time()-t0:.0f}s.")

    if args.min_accuracy > 0 and acc < args.min_accuracy:
        sys.exit(f"\nGATE FALLIDO (R-02): holdout accuracy {acc:.3f} "
                 f"< umbral {args.min_accuracy:.3f}")


if __name__ == "__main__":
    main()
