"""
Evaluacion extendida del modelo desplegado (1.2.0)
===================================================

Complementa las metricas de train_model.py con lo que se necesita para defender
el modelo ante un evaluador: intervalos de confianza, calibracion de las
probabilidades, validacion cruzada repetida con los mismos pesos que el modelo
final, ablaciones por grupo de caracteristicas, comparacion estadistica de
familias de modelos, sensibilidad a hiperparametros, curva de aprendizaje,
prueba de permutacion, SHAP, busqueda de duplicados entre particiones,
paridad entre entrenamiento y servicio y que detector de picos R se uso.

No cambia el modelo: carga outputs/model/model.pkl y outputs/model/features.csv
y escribe un JSON por seccion en outputs/model/evaluacion/.

USO (desde ai/):
  python evaluate_model.py                     # todas las secciones
  python evaluate_model.py holdout cv          # solo esas
  python evaluate_model.py --list              # nombres de las secciones

Secciones lentas (4 nucleos): permutation (~25 min), models y ablation (~15 min
cada una), hparams (~15 min). holdout, shap, parity y duplicates tardan 1-3 min.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

HERE = Path(__file__).resolve().parent
MODEL = HERE / "outputs/model/model.pkl"
FEATURES = HERE / "outputs/model/features.csv"
SIGNALS = HERE / "outputs/dataset_v5/ecg_dataset_physical.csv"
DATASET = HERE / "data/ecg_data_new_version/ecg data new version"
OUT = HERE / "outputs/model/evaluacion"

CLASSES = ["HB", "MI", "Normal", "PMI"]
SEED = 42
LEADS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6", "rhythm"]
LIMB = ["I", "II", "III", "aVR", "aVL", "aVF"]
PRECORDIAL = ["V1", "V2", "V3", "V4", "V5", "V6"]
STAT = ["mean", "std", "min", "max", "ptp", "rms", "median", "iqr", "skew", "kurt",
        "energy", "mean_abs", "zero_cross", "n_peaks"]
CLIN = ["hr", "rr_mean", "rr_std", "r_amp", "s_amp", "t_amp", "st_level", "qrs_amp", "n_beats"]
OFFSET = ["mean", "median", "min", "max"]
FOLDERS = {"HB": "abnormal_heartbeat_ecg_images", "MI": "myocardial_infarction_ecg_images",
           "Normal": "normal_ecg_images", "PMI": "post_mi_history_ecg_images"}


# ---------------------------------------------------------------------------
# utilidades
# ---------------------------------------------------------------------------
def save(name: str, data: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False, default=float),
                                      encoding="utf-8")
    print(f"  -> {OUT / (name + '.json')}")


def md5_of(df: pd.DataFrame) -> pd.Series:
    """MD5 de cada archivo del dataset (en cache: el dataset no cambia)."""
    cache = OUT / "md5.csv"
    if cache.exists():
        known = pd.read_csv(cache).set_index("image")["md5"].to_dict()
        if all(i in known for i in df["image"]):
            return df["image"].map(known)
    md5 = [hashlib.md5((DATASET / FOLDERS[lbl] / img).read_bytes()).hexdigest()
           for img, lbl in zip(df["image"], df["label"])]
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"image": df["image"], "label": df["label"], "md5": md5}).to_csv(cache, index=False)
    return pd.Series(md5, index=df.index)


def load(dedup: bool = False):
    """Datos y particion. Con dedup=True sólo queda una imagen por archivo distinto (MD5)
    y la particion 80/20 se hace sobre esas imagenes unicas."""
    import joblib
    from sklearn.model_selection import train_test_split
    bundle = joblib.load(MODEL)
    cols = list(bundle["feature_columns"])
    df = pd.read_csv(FEATURES)
    df = df[df["label"].isin(CLASSES)].reset_index(drop=True)
    df["md5"] = md5_of(df)
    if dedup:
        df = df.drop_duplicates("md5", keep="first").reset_index(drop=True)
    X = df[cols]
    y = df["label"].map({c: i for i, c in enumerate(CLASSES)}).to_numpy()
    idx = np.arange(len(df))
    i_tr, i_te = train_test_split(idx, test_size=0.2, stratify=y, random_state=SEED)
    return bundle, df, X, y, i_tr, i_te, cols


def xgb(**over):
    from xgboost import XGBClassifier
    params = dict(n_estimators=400, max_depth=4, learning_rate=0.05, subsample=0.8,
                  colsample_bytree=0.8, objective="multi:softprob", num_class=4,
                  eval_metric="mlogloss", tree_method="hist", random_state=SEED, n_jobs=-1)
    params.update(over)
    return XGBClassifier(**params)


def weights(y):
    from sklearn.utils.class_weight import compute_sample_weight
    return compute_sample_weight("balanced", y)


def wilson(k: int, n: int, z: float = 1.959964) -> list[float]:
    if n == 0:
        return [float("nan"), float("nan")]
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(c - h, 4), round(c + h, 4)]


def clopper_pearson(k: int, n: int, alpha: float = 0.05) -> list[float]:
    from scipy.stats import beta
    lo = 0.0 if k == 0 else beta.ppf(alpha / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - alpha / 2, k + 1, n - k)
    return [round(float(lo), 4), round(float(hi), 4)]


def fold_metrics(y_true, y_pred) -> dict:
    from sklearn.metrics import accuracy_score, f1_score, recall_score
    rec = recall_score(y_true, y_pred, average=None, labels=range(4), zero_division=0)
    return {"acc": accuracy_score(y_true, y_pred), "f1": f1_score(y_true, y_pred, average="macro"),
            **{f"rec_{c}": float(r) for c, r in zip(CLASSES, rec)}}


def summarize(rows: list[dict]) -> dict:
    df = pd.DataFrame(rows)
    return {k: {"mean": round(float(df[k].mean()), 4), "sd": round(float(df[k].std(ddof=1)), 4),
                "p2.5": round(float(df[k].quantile(0.025)), 4), "p97.5": round(float(df[k].quantile(0.975)), 4),
                "min": round(float(df[k].min()), 4)}
            for k in df.columns}


def repeated_cv(make, X, y, n_splits=5, n_repeats=5, weighted=True, fit_kwargs=None, groups=None,
                score_unique=None):
    """Validacion cruzada repetida estratificada; devuelve metricas por pliegue y predicciones fuera de pliegue.

    groups: si se da, los pliegues son StratifiedGroupKFold (todas las copias de un archivo
    caen en el mismo pliegue). score_unique: mascara booleana de las filas que cuentan en la
    metrica (una por archivo), para no contar ocho veces el mismo infarto.
    """
    from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedGroupKFold
    Xv = X.to_numpy() if hasattr(X, "to_numpy") else X
    if groups is None:
        splits = list(RepeatedStratifiedKFold(n_splits=n_splits, n_repeats=n_repeats,
                                              random_state=SEED).split(Xv, y))
    else:
        splits = []
        for r in range(n_repeats):
            splits += list(StratifiedGroupKFold(n_splits=n_splits, shuffle=True,
                                                random_state=SEED + r).split(Xv, y, groups))
    rows, oof = [], np.full((n_repeats, len(y)), -1)
    for f, (tr, te) in enumerate(splits):
        m = make()
        kw = dict(fit_kwargs or {})
        if weighted:
            kw[_weight_key(m)] = weights(y[tr])
        m.fit(Xv[tr], y[tr], **kw)
        p = m.predict(Xv[te])
        oof[f // n_splits, te] = p
        keep = te if score_unique is None else te[score_unique[te]]
        rows.append(fold_metrics(y[keep], oof[f // n_splits, keep]))
    return rows, oof


def _weight_key(model) -> str:
    """Nombre del argumento de pesos: directo o dentro de un Pipeline."""
    from sklearn.pipeline import Pipeline
    if isinstance(model, Pipeline):
        return f"{model.steps[-1][0]}__sample_weight"
    return "sample_weight"


# ---------------------------------------------------------------------------
# 1. holdout: el modelo desplegado sobre las 186 imagenes de prueba
# ---------------------------------------------------------------------------
def sec_holdout():
    from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score, matthews_corrcoef,
                                 cohen_kappa_score, confusion_matrix, log_loss, roc_auc_score,
                                 average_precision_score, precision_score, recall_score)
    bundle, df, X, y, i_tr, i_te, cols = load()
    model = bundle["model"]
    Xte, yte, Xtr, ytr = X.iloc[i_te], y[i_te], X.iloc[i_tr], y[i_tr]
    proba = model.predict_proba(Xte)
    pred = proba.argmax(1)
    n = len(yte)
    cm = confusion_matrix(yte, pred, labels=range(4))
    k = int((pred == yte).sum())

    per_class = {}
    for c, name in enumerate(CLASSES):
        tp = int(cm[c, c]); fn = int(cm[c].sum() - tp); fp = int(cm[:, c].sum() - tp); tn = int(n - tp - fn - fp)
        per_class[name] = {
            "n": tp + fn, "tp": tp, "fn": fn, "fp": fp, "tn": tn,
            "sensibilidad": round(tp / (tp + fn), 4), "sens_ic95_cp": clopper_pearson(tp, tp + fn),
            "especificidad": round(tn / (tn + fp), 4), "espec_ic95_cp": clopper_pearson(tn, tn + fp),
            "vpp": round(tp / (tp + fp), 4) if tp + fp else None,
            "vpn": round(tn / (tn + fn), 4) if tn + fn else None,
            "f1": round(2 * tp / (2 * tp + fp + fn), 4),
            "roc_auc": round(float(roc_auc_score(yte == c, proba[:, c])), 4),
            "pr_auc": round(float(average_precision_score(yte == c, proba[:, c])), 4),
            "prevalencia_prueba": round((tp + fn) / n, 4),
        }

    # Calibracion: Brier multiclase, log loss y ECE de la clase elegida (10 intervalos).
    onehot = np.eye(4)[yte]
    brier = float(np.mean(np.sum((proba - onehot) ** 2, axis=1)))
    conf = proba.max(1)
    bins = np.linspace(0, 1, 11)
    ece, rel = 0.0, []
    for lo, hi in zip(bins[:-1], bins[1:]):
        sel = (conf > lo) & (conf <= hi)
        if sel.sum() == 0:
            continue
        acc_b, conf_b = float((pred[sel] == yte[sel]).mean()), float(conf[sel].mean())
        ece += sel.mean() * abs(acc_b - conf_b)
        rel.append({"intervalo": f"({lo:.1f}, {hi:.1f}]", "n": int(sel.sum()),
                    "confianza_media": round(conf_b, 4), "exactitud": round(acc_b, 4)})

    # Bootstrap de 2000 remuestreos de las 186 imagenes.
    rng = np.random.default_rng(SEED)
    boots = {"acc": [], "f1": [], "auc": []}
    for _ in range(2000):
        b = rng.integers(0, n, n)
        if len(set(yte[b])) < 4:
            continue
        boots["acc"].append(accuracy_score(yte[b], pred[b]))
        boots["f1"].append(f1_score(yte[b], pred[b], average="macro"))
        boots["auc"].append(roc_auc_score(yte[b], proba[b], multi_class="ovr", average="macro"))
    boot_ci = {k2: [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]
               for k2, v in boots.items()}

    # Brecha de generalizacion y lineas base.
    ptr = model.predict_proba(Xtr)
    majority = float(np.mean(yte == np.bincount(ytr).argmax()))
    prior = np.bincount(ytr, minlength=4) / len(ytr)
    rand_acc = float(np.sum(prior * (np.bincount(yte, minlength=4) / n)))

    # Imagenes de prueba cuyo archivo identico (mismo MD5) quedo en entrenamiento.
    trm = set(df["md5"].iloc[i_tr])
    twin = np.array([df["md5"].iloc[i] in trm for i in i_te])
    sub = {}
    for label, mask in [("con_copia_en_entrenamiento", twin), ("sin_copia_en_entrenamiento", ~twin)]:
        yt, pt = yte[mask], pred[mask]
        kk = int((yt == pt).sum())
        sub[label] = {
            "n": int(mask.sum()), "exactitud": round(kk / max(1, len(yt)), 4), "exactitud_ic95_wilson": wilson(kk, len(yt)),
            "por_clase": {c: {"n": int((yt == i).sum()), "aciertos": int(((yt == i) & (pt == i)).sum()),
                              "sens_ic95_cp": clopper_pearson(int(((yt == i) & (pt == i)).sum()), int((yt == i).sum()))
                              if (yt == i).any() else None}
                          for i, c in enumerate(CLASSES)},
            "matriz_confusion": confusion_matrix(yt, pt, labels=range(4)).tolist(),
        }

    # Errores del conjunto de prueba.
    errors = []
    for j in np.where(pred != yte)[0]:
        errors.append({"imagen": df["image"].iloc[i_te[j]], "real": CLASSES[yte[j]], "predicha": CLASSES[pred[j]],
                       "probabilidades": {c: round(float(proba[j, i]), 4) for i, c in enumerate(CLASSES)}})

    # Umbral de MI: se predice MI si P(MI) >= t; si no, la mas probable de las otras.
    thr = []
    for t in [0.5, 0.4, 0.3, 0.2, 0.1, 0.05]:
        p2 = np.where(proba[:, 1] >= t, 1, np.argmax(np.where(np.arange(4) == 1, -1, proba), axis=1))
        tp = int(((p2 == 1) & (yte == 1)).sum()); fp = int(((p2 == 1) & (yte != 1)).sum())
        fn = int(((p2 != 1) & (yte == 1)).sum())
        thr.append({"umbral": t, "sens_MI": round(tp / (tp + fn), 4), "vpp_MI": round(tp / (tp + fp), 4) if tp + fp else None,
                    "falsos_positivos": fp, "exactitud_global": round(float((p2 == yte).mean()), 4)})
    # Menor probabilidad de MI entre los infartos reales, y mayor entre los que no lo son.
    mi_margin = {"min_P_MI_en_MI": round(float(proba[yte == 1, 1].min()), 4),
                 "max_P_MI_en_no_MI": round(float(proba[yte != 1, 1].max()), 4)}

    # Efecto de los pesos de clase: el mismo modelo sin pesos.
    m0 = xgb().fit(Xtr, ytr)
    p0 = m0.predict(Xte)

    # Estructura del modelo.
    booster = model.get_booster()
    tdf = booster.trees_to_dataframe()
    leaves = tdf[tdf.Feature == "Leaf"].groupby("Tree").size()

    def tree_depth(t: pd.DataFrame) -> int:
        kids = {r.ID: (r.Yes, r.No) for r in t.itertuples() if r.Feature != "Leaf"}
        stack, best = [(f"{int(t.Tree.iloc[0])}-0", 0)], 0
        while stack:
            node, d = stack.pop()
            best = max(best, d)
            for k in kids.get(node, ()):
                stack.append((k, d + 1))
        return best
    depth = tdf.groupby("Tree").apply(tree_depth)
    used = set(tdf[tdf.Feature != "Leaf"].Feature)
    cfg = json.loads(booster.save_config())
    tp_ = cfg["learner"]["gradient_booster"]["tree_train_param"]

    # Latencia del clasificador.
    one = Xte.iloc[[0]]
    t0 = time.perf_counter()
    for _ in range(50):
        model.predict_proba(one)
    lat_one = (time.perf_counter() - t0) / 50 * 1000
    t0 = time.perf_counter()
    model.predict_proba(X)
    lat_batch = (time.perf_counter() - t0) / len(X) * 1000

    # Valores faltantes.
    nan = X.isna()
    missing = {"fraccion_total": round(float(nan.values.mean()), 5),
               "columnas_con_faltantes": int((nan.sum() > 0).sum()),
               "imagenes_con_faltantes": int((nan.sum(1) > 0).sum()),
               "top": {c: int(v) for c, v in nan.sum().sort_values(ascending=False).head(12).items() if v}}

    save("holdout", {
        "n_train": int(len(i_tr)), "n_test": n,
        "train_por_clase": {c: int((ytr == i).sum()) for i, c in enumerate(CLASSES)},
        "test_por_clase": {c: int((yte == i).sum()) for i, c in enumerate(CLASSES)},
        "exactitud": round(k / n, 4), "exactitud_ic95_wilson": wilson(k, n), "aciertos": k,
        "exactitud_balanceada": round(float(balanced_accuracy_score(yte, pred)), 4),
        "f1_macro": round(float(f1_score(yte, pred, average="macro")), 4),
        "f1_ponderado": round(float(f1_score(yte, pred, average="weighted")), 4),
        "precision_macro": round(float(precision_score(yte, pred, average="macro")), 4),
        "sensibilidad_macro": round(float(recall_score(yte, pred, average="macro")), 4),
        "mcc": round(float(matthews_corrcoef(yte, pred)), 4),
        "kappa_cohen": round(float(cohen_kappa_score(yte, pred)), 4),
        "roc_auc_macro_ovr": round(float(roc_auc_score(yte, proba, multi_class="ovr", average="macro")), 4),
        "roc_auc_macro_ovo": round(float(roc_auc_score(yte, proba, multi_class="ovo", average="macro")), 4),
        "log_loss": round(float(log_loss(yte, proba, labels=range(4))), 4),
        "brier_multiclase": round(brier, 4),
        "ece_10": round(float(ece), 4), "diagrama_fiabilidad": rel,
        "confianza_media_aciertos": round(float(conf[pred == yte].mean()), 4),
        "confianza_media_errores": round(float(conf[pred != yte].mean()), 4) if (pred != yte).any() else None,
        "bootstrap_ic95": boot_ci, "bootstrap_n": len(boots["acc"]),
        "matriz_confusion": cm.tolist(), "por_clase": per_class,
        "entrenamiento": {"exactitud": round(float((ptr.argmax(1) == ytr).mean()), 4),
                          "log_loss": round(float(log_loss(ytr, ptr, labels=range(4))), 4)},
        "lineas_base": {"clase_mayoritaria": round(majority, 4), "azar_estratificado": round(rand_acc, 4)},
        "errores": errors, "umbral_MI": thr, "margen_MI": mi_margin, "fuga_por_duplicados": sub,
        "sin_pesos_de_clase": {**{k2: round(float(v), 4) for k2, v in fold_metrics(yte, p0).items()},
                               "matriz_confusion": confusion_matrix(yte, p0, labels=range(4)).tolist()},
        "pesos_balanced": {c: round(float(len(ytr) / (4 * (ytr == i).sum())), 4) for i, c in enumerate(CLASSES)},
        "estructura": {"arboles": int(tdf.Tree.nunique()), "nodos": int(len(tdf)), "hojas": int(leaves.sum()),
                       "hojas_por_arbol_media": round(float(leaves.mean()), 2),
                       "hojas_por_arbol_max": int(leaves.max()),
                       "profundidad_alcanzada_max": int(depth.max()),
                       "arboles_de_una_hoja": int((leaves == 1).sum()),
                       "caracteristicas_usadas": len(used), "caracteristicas_totales": len(cols),
                       "tamano_pkl_bytes": MODEL.stat().st_size,
                       "parametros_efectivos": {k2: tp_[k2] for k2 in
                                                ["eta", "gamma", "lambda", "alpha", "max_depth", "min_child_weight",
                                                 "subsample", "colsample_bytree", "colsample_bylevel",
                                                 "colsample_bynode", "max_bin", "grow_policy", "max_delta_step"]
                                                if k2 in tp_},
                       "base_score": cfg["learner"]["learner_model_param"]["base_score"]},
        "latencia_ms": {"una_imagen": round(lat_one, 2), "por_imagen_en_lote": round(lat_batch, 4)},
        "faltantes": missing,
    })


# ---------------------------------------------------------------------------
# 2. cv: validacion cruzada con los mismos pesos que el modelo final
# ---------------------------------------------------------------------------
def sec_cv():
    from sklearn.metrics import confusion_matrix
    bundle, df, X, y, i_tr, i_te, cols = load()
    Xtr, ytr = X.iloc[i_tr], y[i_tr]
    single_w, _ = repeated_cv(xgb, Xtr, ytr, 5, 1, weighted=True)
    single_nw, _ = repeated_cv(xgb, Xtr, ytr, 5, 1, weighted=False)
    rep, oof = repeated_cv(xgb, X, y, 5, 5, weighted=True)
    cm = sum(confusion_matrix(y, oof[r], labels=range(4)) for r in range(5))
    # Imagenes que se equivocan en las 5 repeticiones (errores estables).
    wrong_all = [df["image"].iloc[i] for i in range(len(y)) if all(oof[r, i] != y[i] for r in range(5))]
    save("cv", {
        "cv5_train_con_pesos": summarize(single_w), "cv5_train_sin_pesos": summarize(single_nw),
        "rcv5x5_todo_con_pesos": summarize(rep), "rcv5x5_por_pliegue": rep,
        "rcv5x5_matriz_confusion_acumulada": cm.tolist(),
        "errores_en_las_5_repeticiones": wrong_all,
    })


# ---------------------------------------------------------------------------
# 2b. dedup: el dataset tiene archivos repetidos; evaluacion sin fuga
# ---------------------------------------------------------------------------
def _probs_metrics(y_true, proba) -> dict:
    """Metricas completas a partir de probabilidades (una fila por imagen)."""
    from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score, matthews_corrcoef,
                                 confusion_matrix, log_loss, roc_auc_score, average_precision_score)
    pred = proba.argmax(1)
    n = len(y_true)
    k = int((pred == y_true).sum())
    cm = confusion_matrix(y_true, pred, labels=range(4))
    per = {}
    for c, name in enumerate(CLASSES):
        tp = int(cm[c, c]); fn = int(cm[c].sum() - tp); fp = int(cm[:, c].sum() - tp); tn = n - tp - fn - fp
        both = 0 < (y_true == c).sum() < n
        per[name] = {"n": tp + fn, "sensibilidad": round(tp / (tp + fn), 4) if tp + fn else None,
                     "sens_ic95_cp": clopper_pearson(tp, tp + fn) if tp + fn else None,
                     "especificidad": round(tn / max(1, tn + fp), 4), "espec_ic95_cp": clopper_pearson(tn, tn + fp),
                     "vpp": round(tp / (tp + fp), 4) if tp + fp else None,
                     "roc_auc": round(float(roc_auc_score(y_true == c, proba[:, c])), 4) if both else None,
                     "pr_auc": round(float(average_precision_score(y_true == c, proba[:, c])), 4) if both else None}
    conf = proba.max(1)
    ece = 0.0
    for lo, hi in zip(np.linspace(0, 1, 11)[:-1], np.linspace(0, 1, 11)[1:]):
        sel = (conf > lo) & (conf <= hi)
        if sel.any():
            ece += sel.mean() * abs(float((pred[sel] == y_true[sel]).mean()) - float(conf[sel].mean()))
    return {"n": n, "exactitud": round(k / n, 4), "exactitud_ic95_wilson": wilson(k, n),
            "exactitud_balanceada": round(float(balanced_accuracy_score(y_true, pred)), 4),
            "f1_macro": round(float(f1_score(y_true, pred, average="macro")), 4),
            "mcc": round(float(matthews_corrcoef(y_true, pred)), 4),
            "roc_auc_macro_ovr": round(float(roc_auc_score(y_true, proba, multi_class="ovr")), 4)
            if len(set(y_true)) == 4 else None,
            "clases_presentes": sorted(CLASSES[i] for i in set(y_true.tolist())),
            "log_loss": round(float(log_loss(y_true, proba, labels=range(4))), 4),
            "brier": round(float(np.mean(np.sum((proba - np.eye(4)[y_true]) ** 2, 1))), 4),
            "ece_10": round(float(ece), 4), "matriz_confusion": cm.tolist(), "por_clase": per}


def _oof_proba(make, X, y, seed=SEED, n_splits=5):
    from sklearn.model_selection import StratifiedKFold
    Xv = X.to_numpy()
    proba = np.zeros((len(y), 4))
    for tr, te in StratifiedKFold(n_splits, shuffle=True, random_state=seed).split(Xv, y):
        m = make().fit(Xv[tr], y[tr], sample_weight=weights(y[tr]))
        proba[te] = m.predict_proba(Xv[te])
    return proba


def sec_dedup():
    bundle, df, X, y, i_tr, i_te, cols = load()
    g = df.groupby("md5").agg(n=("image", "size"), clases=("label", "nunique"))
    per_class = {c: {"imagenes": int((df.label == c).sum()), "distintas": int(df[df.label == c].md5.nunique())}
                 for c in CLASSES}
    # Patron de las copias de MI: numeros de imagen que comparten archivo.
    mi = df[df.label == "MI"].assign(k=lambda d: d.image.str.extract(r"\((\d+)\)")[0].astype(int))
    mi_groups = sorted([sorted(v) for v in mi.groupby("md5").k.apply(list) if len(v) > 1])[:5]

    # Protocolo A: una imagen por archivo (490), validacion cruzada repetida 5x5 con pesos.
    _, du, Xu, yu, u_tr, u_te, _ = load(dedup=True)
    rows_a, oof_a = repeated_cv(xgb, Xu, yu, 5, 5, weighted=True)
    from sklearn.metrics import confusion_matrix
    cm_a = sum(confusion_matrix(yu, oof_a[r], labels=range(4)) for r in range(5))
    # Probabilidades fuera de pliegue (una corrida de 5 pliegues) para calibracion y umbral de MI.
    proba = _oof_proba(xgb, Xu, yu)
    oof_metrics = _probs_metrics(yu, proba)
    thr = []
    for t in [0.5, 0.4, 0.3, 0.2, 0.1, 0.05]:
        p2 = np.where(proba[:, 1] >= t, 1, np.argmax(np.where(np.arange(4) == 1, -1, proba), axis=1))
        tp = int(((p2 == 1) & (yu == 1)).sum()); fp = int(((p2 == 1) & (yu != 1)).sum()); fn = int(((p2 != 1) & (yu == 1)).sum())
        thr.append({"umbral": t, "sens_MI": round(tp / (tp + fn), 4), "sens_ic95_cp": clopper_pearson(tp, tp + fn),
                    "vpp_MI": round(tp / (tp + fp), 4) if tp + fp else None, "falsos_positivos": fp,
                    "exactitud_global": round(float((p2 == yu).mean()), 4)})
    mi_errors = [{"imagen": du.image.iloc[i], "predicha": CLASSES[int(proba[i].argmax())],
                  "P_MI": round(float(proba[i, 1]), 4)} for i in np.where((yu == 1) & (proba.argmax(1) != 1))[0]]

    # Protocolo B: las 927 con pliegues por archivo (como se entrena el modelo desplegado,
    # con las copias), contando en la metrica una fila por archivo.
    first = ~df.duplicated("md5").to_numpy()
    rows_b, _ = repeated_cv(xgb, X, y, 5, 5, weighted=True, groups=df.md5.to_numpy(), score_unique=first)

    # Protocolo C: particion 80/20 de las unicas; modelo entrenado en 392 y probado en 98 ineditas.
    m = xgb().fit(Xu.iloc[u_tr], yu[u_tr], sample_weight=weights(yu[u_tr]))
    held = _probs_metrics(yu[u_te], m.predict_proba(Xu.iloc[u_te]))

    # El modelo desplegado sobre los archivos que nunca vio (una fila por archivo).
    seen = set(df.md5.iloc[i_tr])
    unseen = du[~du.md5.isin(seen)].index.to_numpy()
    dep = _probs_metrics(yu[unseen], bundle["model"].predict_proba(Xu.iloc[unseen]))

    save("dedup", {
        "archivos_distintos": int(df.md5.nunique()), "imagenes": int(len(df)),
        "por_clase": per_class,
        "tamano_de_grupo": {int(k): int(v) for k, v in g.n.value_counts().sort_index().items()},
        "grupos_con_clases_distintas": int((g.clases > 1).sum()),
        "ejemplos_copias_MI": mi_groups,
        "A_unicas_rcv5x5": {"n": int(len(yu)), "por_clase": {c: int((yu == i).sum()) for i, c in enumerate(CLASSES)},
                            **summarize(rows_a), "matriz_confusion_acumulada": cm_a.tolist()},
        "A_unicas_oof_5pliegues": oof_metrics, "A_umbral_MI": thr, "A_infartos_perdidos": mi_errors,
        "B_927_pliegues_por_archivo_rcv5x5": summarize(rows_b),
        "C_particion_unicas_80_20": {"n_train": int(len(u_tr)), "n_test": int(len(u_te)),
                                     "test_por_clase": {c: int((yu[u_te] == i).sum()) for i, c in enumerate(CLASSES)},
                                     **held},
        "desplegado_en_archivos_no_vistos": dep,
    })


# ---------------------------------------------------------------------------
# 3. ablation: que grupo de caracteristicas sostiene la clasificacion
# ---------------------------------------------------------------------------
def groups(cols):
    def pick(leads, descs):
        return [c for c in cols if _lead(c) in leads and _desc(c) in descs]
    alld = STAT + CLIN
    return {
        "todas_299": cols,
        "morfologia_247": [c for c in cols if _desc(c) not in OFFSET],
        "nivel_absoluto_52": [c for c in cols if _desc(c) in OFFSET],
        "estadisticas_182": pick(LEADS, STAT),
        "clinicas_117": pick(LEADS, CLIN),
        "sin_tira_de_ritmo_276": pick(LEADS[:-1], alld),
        "solo_tira_de_ritmo_23": pick(["rhythm"], alld),
        "miembros_138": pick(LIMB, alld),
        "precordiales_138": pick(PRECORDIAL, alld),
        "solo_ritmo_y_frecuencia": [c for c in cols if _desc(c) in ("hr", "rr_mean", "rr_std", "n_beats")],
        "solo_st_level_13": [c for c in cols if _desc(c) == "st_level"],
    }


def _lead(c: str) -> str:
    for lead in sorted(LEADS, key=len, reverse=True):
        if c.startswith(lead + "_"):
            return lead
    return ""


def _desc(c: str) -> str:
    return c[len(_lead(c)) + 1:]


def sec_ablation():
    bundle, df, X, y, i_tr, i_te, cols = load(dedup=True)
    out = {}
    for name, g in groups(cols).items():
        t0 = time.time()
        rows, _ = repeated_cv(xgb, X[g], y, 5, 5, weighted=True)
        out[name] = {"n_caracteristicas": len(g), **summarize(rows)}
        print(f"  {name}: acc {out[name]['acc']['mean']:.3f} ({time.time() - t0:.0f}s)")
    save("ablation", {"protocolo": "RepeatedStratifiedKFold 5x5, semilla 42, pesos balanced, 490 imagenes unicas",
                      "grupos": out})


# ---------------------------------------------------------------------------
# 4. models: seis familias con las mismas particiones y prueba t corregida
# ---------------------------------------------------------------------------
def sec_models():
    from scipy import stats
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.neural_network import MLPClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.svm import SVC
    bundle, df, X, y, i_tr, i_te, cols = load(dedup=True)
    imp = lambda: SimpleImputer(strategy="median")
    fams = {
        "XGBoost": (xgb, True),
        "Random Forest": (lambda: make_pipeline(imp(), RandomForestClassifier(
            n_estimators=500, class_weight="balanced", random_state=SEED, n_jobs=-1)), False),
        "Regresion logistica": (lambda: make_pipeline(imp(), StandardScaler(), LogisticRegression(
            C=1.0, max_iter=5000, class_weight="balanced")), False),
        "SVM RBF": (lambda: make_pipeline(imp(), StandardScaler(), SVC(
            C=1.0, gamma="scale", class_weight="balanced")), False),
        "MLP": (lambda: make_pipeline(imp(), StandardScaler(), MLPClassifier(
            hidden_layer_sizes=(64,), alpha=1e-3, max_iter=2000, random_state=SEED)), False),
        "k-NN (k=5)": (lambda: make_pipeline(imp(), StandardScaler(), KNeighborsClassifier(5)), False),
    }
    res, per_fold = {}, {}
    for name, (make, weighted) in fams.items():
        t0 = time.time()
        rows, _ = repeated_cv(make, X, y, 5, 5, weighted=weighted)
        per_fold[name] = [r["acc"] for r in rows]
        res[name] = {**summarize(rows), "segundos": round(time.time() - t0, 1)}
        print(f"  {name}: acc {res[name]['acc']['mean']:.3f} ({time.time() - t0:.0f}s)")
    # Prueba t de remuestreo corregida (Nadeau y Bengio, 2003): k*r pliegues, n_test/n_train = 1/4.
    base = np.array(per_fold["XGBoost"])
    tests = {}
    for name, v in per_fold.items():
        if name == "XGBoost":
            continue
        d = np.array(v) - base
        J = len(d)
        var = np.var(d, ddof=1)
        t = d.mean() / np.sqrt((1 / J + 0.25) * var) if var > 0 else 0.0
        p = 2 * stats.t.sf(abs(t), df=J - 1)
        tests[name] = {"diferencia_media_vs_xgb": round(float(d.mean()), 4), "t": round(float(t), 3),
                       "p_valor": round(float(p), 4)}
    save("models", {"protocolo": "RepeatedStratifiedKFold 5x5 (mismas particiones), 490 imagenes unicas; "
                                 "imputacion por mediana y escalado ajustados dentro de cada pliegue",
                    "modelos": res, "prueba_t_corregida": tests})


# ---------------------------------------------------------------------------
# 5. hparams: sensibilidad a un hiperparametro a la vez y curva de rondas
# ---------------------------------------------------------------------------
def sec_hparams():
    bundle, df, X, y, i_tr, i_te, cols = load(dedup=True)
    Xtr, ytr = X, y
    grid = {
        "max_depth": [2, 3, 4, 6, 8],
        "learning_rate": [0.01, 0.03, 0.05, 0.1, 0.3],
        "n_estimators": [50, 100, 200, 400, 800],
        "subsample": [0.5, 0.8, 1.0],
        "colsample_bytree": [0.3, 0.5, 0.8, 1.0],
        "min_child_weight": [1, 3, 5],
        "reg_lambda": [0, 1, 10],
    }
    out = {}
    for param, values in grid.items():
        out[param] = []
        for v in values:
            rows, _ = repeated_cv(lambda: xgb(**{param: v}), Xtr, ytr, 5, 1, weighted=True)
            s = summarize(rows)
            out[param].append({"valor": v, "acc": s["acc"]["mean"], "acc_sd": s["acc"]["sd"],
                               "f1": s["f1"]["mean"], "rec_MI": s["rec_MI"]["mean"], "rec_HB": s["rec_HB"]["mean"]})
            print(f"  {param}={v}: {s['acc']['mean']:.3f}")
    # Curva de rondas: log loss y error de validacion por ronda, hasta 1600, en 5 pliegues del entrenamiento.
    from sklearn.model_selection import StratifiedKFold
    curves_ll, curves_err = [], []
    for tr, va in StratifiedKFold(5, shuffle=True, random_state=SEED).split(Xtr, ytr):
        m = xgb(n_estimators=1600, eval_metric=["mlogloss", "merror"])
        m.fit(Xtr.iloc[tr], ytr[tr], sample_weight=weights(ytr[tr]),
              eval_set=[(Xtr.iloc[va], ytr[va])], verbose=False)
        ev = m.evals_result()["validation_0"]
        curves_ll.append(ev["mlogloss"]); curves_err.append(ev["merror"])
    ll = np.mean(curves_ll, 0); er = np.mean(curves_err, 0)
    marks = [50, 100, 200, 300, 400, 600, 800, 1200, 1600]
    save("hparams", {
        "protocolo": "Un hiperparametro a la vez alrededor de la configuracion desplegada; "
                     "StratifiedKFold 5 sobre las 490 imagenes unicas (semilla 42), pesos balanced; curva de rondas con 5 pliegues",
        "desplegado": {"max_depth": 4, "learning_rate": 0.05, "n_estimators": 400, "subsample": 0.8,
                       "colsample_bytree": 0.8, "min_child_weight": 1, "reg_lambda": 1},
        "resultados": out,
        "curva_rondas": {"ronda_min_logloss": int(ll.argmin() + 1), "logloss_min": round(float(ll.min()), 4),
                         "ronda_min_error": int(er.argmin() + 1), "error_min": round(float(er.min()), 4),
                         "puntos": [{"ronda": r, "logloss": round(float(ll[r - 1]), 4),
                                     "exactitud": round(float(1 - er[r - 1]), 4)} for r in marks]},
    })


# ---------------------------------------------------------------------------
# 6. learning_curve: cuanto mejora con mas imagenes
# ---------------------------------------------------------------------------
def sec_learning_curve():
    from sklearn.model_selection import StratifiedShuffleSplit
    bundle, df, X, y, i_tr, i_te, cols = load(dedup=True)
    Xtr, ytr, Xte, yte = X.iloc[i_tr], y[i_tr], X.iloc[i_te], y[i_te]
    out = []
    for frac in [0.1, 0.2, 0.3, 0.5, 0.7, 0.85, 1.0]:
        rows = []
        reps = 1 if frac == 1.0 else 5
        for r in range(reps):
            if frac == 1.0:
                sub = np.arange(len(ytr))
            else:
                sss = StratifiedShuffleSplit(1, train_size=frac, random_state=SEED + r)
                sub = next(sss.split(Xtr, ytr))[0]
            m = xgb().fit(Xtr.iloc[sub], ytr[sub], sample_weight=weights(ytr[sub]))
            rows.append(fold_metrics(yte, m.predict(Xte)))
        s = summarize(rows) if reps > 1 else {k: {"mean": round(v, 4), "sd": 0.0} for k, v in rows[0].items()}
        out.append({"fraccion": frac, "n_imagenes": int(round(frac * len(ytr))), "acc": s["acc"]["mean"],
                    "acc_sd": s["acc"]["sd"], "f1": s["f1"]["mean"], "rec_MI": s["rec_MI"]["mean"],
                    "rec_HB": s["rec_HB"]["mean"], "rec_PMI": s["rec_PMI"]["mean"]})
        print(f"  {frac}: {out[-1]['acc']:.3f}")
    save("learning_curve", {"protocolo": "Submuestras estratificadas del entrenamiento (5 por tamano), "
                                         "evaluadas en las 98 unicas de prueba (particion 80/20 de las 490 unicas); pesos balanced", "puntos": out})


# ---------------------------------------------------------------------------
# 7. permutation: exactitud con etiquetas barajadas (hipotesis nula)
# ---------------------------------------------------------------------------
def sec_permutation(n_perm: int = 50):
    from sklearn.model_selection import StratifiedKFold
    bundle, df, X, y, i_tr, i_te, cols = load(dedup=True)
    Xv = X.to_numpy()
    skf = StratifiedKFold(3, shuffle=True, random_state=SEED)

    def cv_acc(labels):
        accs = []
        for tr, te in skf.split(Xv, labels):
            m = xgb().fit(Xv[tr], labels[tr], sample_weight=weights(labels[tr]))
            accs.append(float((m.predict(Xv[te]) == labels[te]).mean()))
        return float(np.mean(accs))

    real = cv_acc(y)
    rng = np.random.default_rng(SEED)
    null = []
    t0 = time.time()
    for i in range(n_perm):
        null.append(cv_acc(rng.permutation(y)))
        if (i + 1) % 10 == 0:
            print(f"  {i + 1}/{n_perm} ({time.time() - t0:.0f}s)")
    null = np.array(null)
    p = (np.sum(null >= real) + 1) / (n_perm + 1)
    save("permutation", {"protocolo": f"StratifiedKFold 3, {n_perm} permutaciones de las 490 etiquetas (imagenes unicas), pesos balanced",
                         "exactitud_real": round(real, 4), "nula_media": round(float(null.mean()), 4),
                         "nula_sd": round(float(null.std(ddof=1)), 4), "nula_max": round(float(null.max()), 4),
                         "p_valor": round(float(p), 5), "permutaciones": n_perm})


# ---------------------------------------------------------------------------
# 8. shap: contribucion de cada caracteristica, por clase, en el modelo desplegado
# ---------------------------------------------------------------------------
def sec_shap():
    import shap
    bundle, df, X, y, i_tr, i_te, cols = load(dedup=True)
    model = bundle["model"]
    expl = shap.TreeExplainer(model)
    Xte = X
    sv = np.asarray(expl.shap_values(Xte))  # (n, f, 4) en shap 0.52
    if sv.shape[0] == 4 and sv.shape[1] == len(Xte):
        sv = np.moveaxis(sv, 0, -1)
    mean_abs = np.abs(sv).mean(0)  # (f, 4)
    total = mean_abs.sum(1)
    order = np.argsort(-total)
    top = [{"caracteristica": cols[i], "media_abs_total": round(float(total[i]), 4),
            **{c: round(float(mean_abs[i, k]), 4) for k, c in enumerate(CLASSES)}} for i in order[:20]]
    by_class = {}
    for k, c in enumerate(CLASSES):
        o = np.argsort(-mean_abs[:, k])[:10]
        # Signo: correlacion entre el valor y su SHAP en esa clase (sube o baja la probabilidad).
        rows = []
        for i in o:
            v = Xte.iloc[:, i].to_numpy(); s = sv[:, i, k]
            ok = np.isfinite(v)
            rho = float(np.corrcoef(v[ok], s[ok])[0, 1]) if ok.sum() > 3 and np.std(v[ok]) > 0 else float("nan")
            rows.append({"caracteristica": cols[i], "media_abs": round(float(mean_abs[i, k]), 4),
                         "correlacion_valor_shap": round(rho, 3)})
        by_class[c] = rows
    lead_share = {}
    desc_share = {}
    for i, c in enumerate(cols):
        lead_share[_lead(c)] = lead_share.get(_lead(c), 0) + float(total[i])
        desc_share[_desc(c)] = desc_share.get(_desc(c), 0) + float(total[i])
    s = sum(lead_share.values())
    gain = pd.Series(model.get_booster().get_score(importance_type="total_gain"))
    gain = gain / gain.sum()
    save("shap", {
        "protocolo": "shap.TreeExplainer del modelo desplegado sobre las 490 imagenes unicas (valores en log-odds por clase)",
        "valor_esperado": [round(float(v), 4) for v in np.atleast_1d(expl.expected_value)],
        "top20": top, "top10_por_clase": by_class,
        "reparto_por_derivacion": {k: round(v / s, 4) for k, v in sorted(lead_share.items(), key=lambda x: -x[1])},
        "reparto_por_descriptor": {k: round(v / s, 4) for k, v in sorted(desc_share.items(), key=lambda x: -x[1])},
        "top10_total_gain": {k: round(float(v), 4) for k, v in gain.sort_values(ascending=False).head(10).items()},
    })


# ---------------------------------------------------------------------------
# 9. duplicates: imagenes casi iguales entre entrenamiento y prueba (fuga)
# ---------------------------------------------------------------------------
def sec_duplicates():
    from PIL import Image
    bundle, df, X, y, i_tr, i_te, cols = load()
    paths = [DATASET / FOLDERS[lbl] / img for img, lbl in zip(df["image"], df["label"])]
    md5, small = [], []
    for p in paths:
        b = p.read_bytes()
        md5.append(hashlib.md5(b).hexdigest())
        with Image.open(p) as im:
            small.append(np.asarray(im.convert("L").resize((128, 91), Image.BILINEAR), dtype=np.float32))
    A = np.stack(small).reshape(len(paths), -1)
    A = A - A.mean(0)                     # quita la plantilla comun (cuadricula y rotulos)
    A = A - A.mean(1, keepdims=True)
    A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-9
    C = A @ A.T
    np.fill_diagonal(C, -1)
    te_tr = C[np.ix_(i_te, i_tr)].max(1)
    tr_tr = C[np.ix_(i_tr, i_tr)].max(1)
    # Mismo analisis en el espacio de caracteristicas (z-score, faltantes a la mediana).
    Z = X.fillna(X.median())
    Z = ((Z - Z.mean()) / Z.std(ddof=0).replace(0, 1)).to_numpy()
    D = np.sqrt(((Z[:, None, :] - Z[None, :, :]) ** 2).sum(-1))
    np.fill_diagonal(D, np.inf)
    f_te_tr = D[np.ix_(i_te, i_tr)].min(1)
    f_tr_tr = D[np.ix_(i_tr, i_tr)].min(1)
    same_md5 = len(md5) - len(set(md5))
    pairs = [(df["image"].iloc[i], df["image"].iloc[i_tr[int(C[i, i_tr].argmax())]], round(float(C[i, i_tr].max()), 4))
             for i in i_te if C[i, i_tr].max() >= 0.95]
    # Casi duplicados: archivos distintos (otro MD5) con la imagen casi igual.
    M = np.array(md5)
    diff = M[:, None] != M[None, :]
    iu = np.triu_indices(len(M), 1)
    near_mask = (C[iu] >= 0.95) & diff[iu]
    near = [(df["image"].iloc[a], df["image"].iloc[b], round(float(C[a, b]), 4))
            for a, b in zip(iu[0][near_mask], iu[1][near_mask])]
    distinct_max = C[iu][diff[iu]]
    q = lambda v: {"min": round(float(np.min(v)), 4), "p5": round(float(np.percentile(v, 5)), 4),
                   "mediana": round(float(np.median(v)), 4), "max": round(float(np.max(v)), 4)}
    save("duplicates", {
        "protocolo": "MD5 del archivo; correlacion de la imagen en gris 128x91 menos la imagen media del dataset; "
                     "distancia euclidiana en las 299 caracteristicas estandarizadas",
        "archivos_identicos": same_md5,
        "correlacion_max_prueba_vs_entrenamiento": q(te_tr),
        "correlacion_max_entrenamiento_vs_entrenamiento": q(tr_tr),
        "pares_prueba_entrenamiento_con_correlacion_0_95_o_mas": len(pairs),
        "ejemplos_pares": pairs[:10],
        "casi_duplicados_con_md5_distinto": near,
        "correlacion_entre_archivos_distintos": {"p99": round(float(np.percentile(distinct_max, 99)), 4),
                                                 "max": round(float(distinct_max.max()), 4)},
        "distancia_min_prueba_vs_entrenamiento": q(f_te_tr),
        "distancia_min_entrenamiento_vs_entrenamiento": q(f_tr_tr),
    })


# ---------------------------------------------------------------------------
# 10. parity: la ruta de servicio da las mismas caracteristicas que el entrenamiento
# ---------------------------------------------------------------------------
def sec_parity(per_class: int = 5):
    import build_features as bf
    import ecg_photo as ep
    from predict import load_rgb
    bundle, df, X, y, i_tr, i_te, cols = load()
    model = bundle["model"]
    rng = np.random.default_rng(SEED)
    chosen = []
    for c in range(4):
        pool = [i for i in i_te if y[i] == c]
        chosen += list(rng.choice(pool, per_class, replace=False))
    rows = []
    for i in chosen:
        img, lbl = df["image"].iloc[i], df["label"].iloc[i]
        t0 = time.time()
        read = ep.read_photo(load_rgb(DATASET / FOLDERS[lbl] / img))
        sig = ep.to_model_signals(read)
        long = pd.DataFrame([{"derivacion": k, "sample_idx": p["sample_idx"], "t_seg": p["t_seg"],
                              "voltage_mV": p["voltage_mV"]} for k, pts in sig.items() for p in pts])
        f = bf.image_features(long)
        a = np.array([f.get(c, np.nan) for c in cols], dtype=float)
        b = X.iloc[i].to_numpy(dtype=float)
        both = np.isfinite(a) & np.isfinite(b)
        diff = np.abs(a[both] - b[both])
        pa = model.predict_proba(pd.DataFrame([a], columns=cols))[0]
        pb = model.predict_proba(X.iloc[[i]])[0]
        rows.append({"imagen": img, "max_dif_abs": float(diff.max()) if diff.size else 0.0,
                     "nan_distintos": int((np.isfinite(a) != np.isfinite(b)).sum()),
                     "misma_clase": bool(pa.argmax() == pb.argmax()),
                     "max_dif_prob": round(float(np.abs(pa - pb).max()), 6), "segundos": round(time.time() - t0, 2)})
        print(f"  {img}: dif {rows[-1]['max_dif_abs']:.2e}")
    save("parity", {"protocolo": f"{len(rows)} imagenes de prueba ({per_class} por clase) leidas con la ruta del servicio "
                                 "(ecg_photo.read_photo -> to_model_signals -> image_features) contra features.csv",
                    "imagenes": rows,
                    "max_dif_abs_global": max(r["max_dif_abs"] for r in rows),
                    "todas_misma_clase": all(r["misma_clase"] for r in rows),
                    "segundos_media": round(float(np.mean([r["segundos"] for r in rows])), 2)})


# ---------------------------------------------------------------------------
# 11. rpeaks: que detector de picos R se uso de verdad (NeuroKit2 o el respaldo de SciPy)
# ---------------------------------------------------------------------------
def sec_rpeaks():
    import neurokit2 as nk
    import build_features as bf
    sig = pd.read_csv(SIGNALS, usecols=["image", "label", "derivacion", "sample_idx", "t_seg", "voltage_mV"])
    sig = sig[sig["label"].isin(CLASSES)]
    stats_ = {}
    fs_seen = {}
    for (img, lead), g in sig.groupby(["image", "derivacion"], sort=False):
        g = g.sort_values("sample_idx")
        v, t = g["voltage_mV"].to_numpy(), g["t_seg"].to_numpy()
        fs = bf.estimate_fs(t)
        kind = "ritmo" if str(lead).startswith("Extra") else "derivacion"
        fs_seen.setdefault(kind, []).append(fs)
        path = "ninguno"
        try:
            clean = nk.ecg_clean(v, sampling_rate=fs)
            _, info = nk.ecg_peaks(clean, sampling_rate=fs)
            if len(info.get("ECG_R_Peaks", [])) >= 2:
                path = "neurokit2"
        except Exception as e:
            path = "error_neurokit2:" + type(e).__name__
        if path != "neurokit2":
            if bf.detect_rpeaks(v, fs).size >= 1:
                path = path + "->scipy"
        s = stats_.setdefault(kind, {})
        s[path] = s.get(path, 0) + 1
    save("rpeaks", {"conteo_por_tipo": stats_,
                    "fs_hz": {k: {"mediana": round(float(np.median(v)), 1), "min": round(float(np.min(v)), 1),
                                  "max": round(float(np.max(v)), 1)} for k, v in fs_seen.items()}})


SECTIONS = {
    "holdout": sec_holdout, "dedup": sec_dedup, "cv": sec_cv, "shap": sec_shap, "duplicates": sec_duplicates,
    "parity": sec_parity, "rpeaks": sec_rpeaks, "learning_curve": sec_learning_curve,
    "ablation": sec_ablation, "models": sec_models, "hparams": sec_hparams, "permutation": sec_permutation,
}


def main() -> None:
    ap = argparse.ArgumentParser(description="Evaluacion extendida del modelo desplegado.")
    ap.add_argument("sections", nargs="*", help="Secciones a correr (por omision, todas).")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    if args.list:
        print("\n".join(SECTIONS))
        return
    for name in args.sections or list(SECTIONS):
        if name not in SECTIONS:
            sys.exit(f"Seccion desconocida: {name}")
        t0 = time.time()
        print(f"[{name}]")
        SECTIONS[name]()
        print(f"  {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
