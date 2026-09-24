"""
validate_photo_reader.py — Que tan bien lee fotos el lector (ecg_photo + ecg_measure).

Genera hojas sinteticas con respuesta conocida (synth_ecg_paper), las
"fotografia" (perspectiva, giro, luz, desenfoque, JPEG y, en parte de los casos,
la hoja DOBLADA) y compara lo leido contra la verdad:

  * lectura: fotos leidas, formato correcto (3x4 / 6x2 / 12x1 y tiras de ritmo);
  * senal: correlacion de cada derivacion leida con la que se dibujo;
  * mediciones: error en FC, PR, QRS, QT y ejes.

Ademas corre las mediciones sobre la senal limpia (sin foto) para separar el
error del metodo de medicion del error de leer la foto.

USO:
    python validate_photo_reader.py --n 60 --seed 1
    python validate_photo_reader.py --n 30 --fold v       # solo hojas dobladas
"""

from __future__ import annotations

import argparse
import math
import time
from types import SimpleNamespace

import numpy as np

import ecg_measure as em
import ecg_photo as ep
from synth_ecg_paper import FS, make_case


def _clean_leads(case) -> tuple[dict, list]:
    """Las mismas ventanas que se dibujaron, pero de la senal limpia."""
    leads, rhythm = {}, []
    sig = case["signals"]
    for row in case["truth"]["rows"]:
        labs = row["leads"]
        seg = 10.0 / len(labs)
        for k, (lab, _, _) in enumerate(labs):
            a, b = int(k * seg * FS), int((k + 1) * seg * FS)
            v = sig[lab][a:b] - np.median(sig[lab][a:b])
            obj = SimpleNamespace(name=lab, t=np.arange(b - a) / FS, v=v, v_top=v, v_bot=v, start_s=k * seg)
            if len(labs) == 1 and len(case["truth"]["rows"]) > 0 and row is not case["truth"]["rows"][0] \
                    and case["truth"]["layout"] != "12x1":
                rhythm.append(obj)
            else:
                leads[lab] = obj
    return leads, rhythm


def _corr(read_lt, case) -> float | None:
    """Correlacion de la derivacion leida con la dibujada (mejor desfase de +-0.5 s)."""
    sig = case["signals"].get(read_lt.name)
    if sig is None:
        return None
    tr, vr = em._resample(np.asarray(read_lt.t), np.asarray(read_lt.v))
    start = int(round(read_lt.start_s * FS))
    best = None
    for lag in range(-int(0.5 * FS), int(0.5 * FS) + 1, 5):
        a = start + lag
        if a < 0 or a + len(vr) > len(sig):
            continue
        c = np.corrcoef(vr, sig[a:a + len(vr)])[0, 1]
        if np.isfinite(c) and (best is None or c > best):
            best = c
    return best


def _ang(a, b):
    if a is None or b is None:
        return None
    return abs((a - b + 180) % 360 - 180)


def run(n: int, seed: int, fold: str, severity: float, verbose: bool):
    rows = []
    t0 = time.time()
    for i in range(n):
        case = make_case(seed=seed * 1000 + i, fold=fold, severity=severity)
        tr = case["truth"]
        r = ep.read_photo(case["photo"])
        lay_ok = r.ok and r.layout == tr["layout"] and r.rhythm_rows == tr["rhythm_rows"]
        corrs = [c for c in (_corr(lt, case) for lt in r.leads.values()) if c is not None] if r.ok else []
        m = em.measure(r.leads, r.rhythm) if r.ok else {}
        cl, crh = _clean_leads(case)
        mc = em.measure(cl, crh)
        row = {"ok": r.ok, "reason": r.reason, "layout_ok": lay_ok, "corr": np.median(corrs) if corrs else None,
               "fold": tr["photo"]["fold"], "layout": tr["layout"], "rh": tr["rhythm_rows"]}
        for k in ("hr_bpm", "pr_ms", "qrs_ms", "qt_ms"):
            row[k] = None if m.get(k) is None else m[k] - tr[k]
            row[k + "_clean"] = None if mc.get(k) is None else mc[k] - tr[k]
        for k in ("p_axis", "qrs_axis", "t_axis"):
            row[k] = _ang(m.get(k), tr[k])
            row[k + "_clean"] = _ang(mc.get(k), tr[k])
        rows.append(row)
        if verbose:
            print(f"{i:3d} {tr['layout']}+{tr['rhythm_rows']} fold={tr['photo']['fold']} -> "
                  f"{'OK ' if r.ok else 'NO '}{r.layout}+{r.rhythm_rows} {r.reason or ''} "
                  f"corr={row['corr'] if row['corr'] is None else round(row['corr'], 2)} "
                  f"dHR={row['hr_bpm']} dQRS={row['qrs_ms']} dQT={row['qt_ms']} ejeQRS={row['qrs_axis']}")
    dt = time.time() - t0

    def stat(key):
        v = np.array([r[key] for r in rows if r[key] is not None and (r["layout_ok"] or key.endswith("_clean"))], float)
        if v.size == 0:
            return "sin datos"
        return f"n={v.size:3d}  |error| mediana {np.median(np.abs(v)):5.1f}  p90 {np.percentile(np.abs(v), 90):5.1f}"

    ok = sum(r["ok"] for r in rows)
    lay = sum(r["layout_ok"] for r in rows)
    corr = [r["corr"] for r in rows if r["corr"] is not None]
    print(f"\n{n} fotos sinteticas (fold={fold}, severidad={severity}) en {dt:.0f} s")
    print(f"  leidas:            {ok}/{n}")
    print(f"  formato correcto:  {lay}/{n}")
    if corr:
        print(f"  correlacion senal: mediana {np.median(corr):.3f}  p10 {np.percentile(corr, 10):.3f}")
    reasons = {}
    for r in rows:
        if not r["ok"]:
            reasons[r["reason"]] = reasons.get(r["reason"], 0) + 1
    if reasons:
        print(f"  no leidas por:     {reasons}")
    print("  mediciones (foto, formato correcto)      | (senal limpia, mismo metodo)")
    for k, unit in (("hr_bpm", "lpm"), ("pr_ms", "ms"), ("qrs_ms", "ms"), ("qt_ms", "ms"),
                    ("p_axis", "grados"), ("qrs_axis", "grados"), ("t_axis", "grados")):
        print(f"    {k:9s} {stat(k):40s} | {stat(k + '_clean')}  ({unit})")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--fold", default="random", choices=["random", "none", "v", "h"])
    ap.add_argument("--severity", type=float, default=1.0)
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    fold = None if a.fold == "none" else a.fold
    run(a.n, a.seed, fold, a.severity, a.verbose)


if __name__ == "__main__":
    main()
