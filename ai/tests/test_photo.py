"""Lector de fotos (ecg_photo) y mediciones (ecg_measure).

Lo que se prueba es lo que fallaba en septiembre:
  * una cara, un chat o un paisaje salian como ECG con prediagnostico;
  * las fotos reales (6x2 + ritmo, 3x4 + 2 ritmos) salian con las derivaciones
    cruzadas porque la foto entera se partia en 12 recuadros fijos;
  * una hoja doblada movia las derivaciones y metia el pliegue como trazo.
Y lo nuevo: FC, PR, QRS, QT/QTc y ejes, comparados con lo que imprimio el
electrocardiografo en las dos fotos reales del repositorio.
"""
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

import ecg_measure as em
import ecg_photo as ep

AI_DIR = Path(__file__).resolve().parents[1]
SAMPLES = AI_DIR / "samples"


def _rgb(path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"))


@pytest.fixture(scope="module")
def prueba3():
    return ep.read_photo(_rgb(SAMPLES / "Prueba3.jpg"))


@pytest.fixture(scope="module")
def prueba5():
    return ep.read_photo(_rgb(SAMPLES / "Prueba5.jpg"))


# ---------------------------------------------------------------------------
# Lo que no es un ECG no se lee
# ---------------------------------------------------------------------------

def _no_ecg_images():
    import matplotlib.cbook as cbook
    from sklearn.datasets import load_sample_image
    rng = np.random.default_rng(0)
    with cbook.get_sample_data("grace_hopper.jpg") as f:
        retrato = np.asarray(Image.open(f).convert("RGB"))
    texto = np.full((1200, 1600, 3), 250, np.uint8)
    import cv2
    for i in range(30):
        cv2.putText(texto, "Paciente consciente, cooperador, sin ruidos agregados %d" % i,
                    (40, 40 + 38 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (30, 30, 30), 2)
    return {
        "retrato": retrato,
        "paisaje": load_sample_image("china.jpg"),
        "ruido": rng.integers(0, 255, (900, 1200, 3), dtype=np.uint8),
        "hoja_en_blanco": np.full((900, 1200, 3), 245, np.uint8),
        "documento_de_texto": texto,
    }


@pytest.mark.parametrize("nombre", list(_no_ecg_images()))
def test_lo_que_no_es_ecg_se_rechaza(nombre):
    r = ep.read_photo(_no_ecg_images()[nombre])
    assert not r.ok
    assert r.reason in {"no_grid", "no_traces", "rows_irregular", "layout_unknown"}
    assert r.detail


def test_papel_milimetrico_sin_trazo_no_es_ecg():
    """La cuadricula sola no basta: sin filas de trazo no hay ECG."""
    from synth_ecg_paper import render_sheet, simulate
    sig, _ = simulate(rng=np.random.default_rng(1))
    hoja, _ = render_sheet({k: np.zeros_like(v) for k, v in sig.items()}, layout="3x4", rhythm=("II",))
    r = ep.read_photo(hoja)
    assert not r.ok


# ---------------------------------------------------------------------------
# Fotos reales: formato y derivaciones en su lugar
# ---------------------------------------------------------------------------

def test_prueba3_es_6x2_con_ritmo(prueba3):
    assert prueba3.ok, prueba3.detail
    assert (prueba3.layout, prueba3.rhythm_rows) == ("6x2", 1)
    assert set(prueba3.leads) == {"I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"}
    # 6x2: las de miembros a la izquierda y las precordiales a la derecha, 5 s cada una.
    assert prueba3.leads["I"].box_work[0] < prueba3.leads["V1"].box_work[0]
    assert prueba3.leads["aVF"].box_work[1] > prueba3.leads["I"].box_work[1]
    assert 4.5 < prueba3.leads["V1"].t[-1] < 5.5


def test_prueba5_es_3x4_con_dos_ritmos(prueba5):
    assert prueba5.ok, prueba5.detail
    assert (prueba5.layout, prueba5.rhythm_rows) == ("3x4", 2)
    assert 2.2 < prueba5.leads["aVR"].t[-1] < 2.8


def test_imagen_del_dataset_con_sus_pulsos():
    r = ep.read_photo(_rgb(SAMPLES / "dataset_MI_ejemplo.jpg"))
    assert r.ok and (r.layout, r.rhythm_rows) == ("3x4", 1)
    assert all(r.pulses)                       # el pulso de 1 mV de cada fila
    # La escala sale del papel: el lienzo del dataset tiene 7.94 px/mm (a 0.9 de escala).
    assert abs(r.px_per_mm[0] - 7.94 * r.factor) < 0.35


# ---------------------------------------------------------------------------
# Mediciones contra lo que imprimio el electrocardiografo
# ---------------------------------------------------------------------------

def test_mediciones_prueba3(prueba3):
    """Impreso: FC 44, QRS 84, QT/QTc 434/406 (Hodges), ejes 20/0/11."""
    m = em.measure(prueba3.leads, prueba3.rhythm)
    assert abs(m["hr_bpm"] - 44) <= 3
    assert abs(m["qrs_ms"] - 84) <= 25
    assert abs(m["qt_ms"] - 434) <= 50
    assert abs(m["qtc_hodges_ms"] - 406) <= 50
    assert m["t_axis"] is not None and abs(m["t_axis"] - 11) <= 25


def test_mediciones_prueba5(prueba5):
    """Impreso: RR 536 ms (FC 112), QT/QTc 318/434 (Bazett), eje QRS 43.

    El equipo mide un QT global (del QRS mas temprano a la T mas tardia de las 12
    derivaciones juntas); medido derivacion por derivacion en la foto sale 20-50 ms
    mas corto (lo mismo en las hojas del hospital, 2026-09-24)."""
    m = em.measure(prueba5.leads, prueba5.rhythm)
    assert abs(m["hr_bpm"] - 112) <= 5
    assert abs(m["qt_ms"] - 318) <= 55
    assert abs(m["qtc_ms"] - 434) <= 70


# ---------------------------------------------------------------------------
# Hojas sinteticas con respuesta conocida (incluida una DOBLADA)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("seed,layout,fold", [(11, "3x4", None), (12, "6x2", None), (13, "3x4", "v"), (14, "3x4", "h")])
def test_hoja_sintetica_se_lee_en_su_formato(seed, layout, fold):
    from synth_ecg_paper import make_case
    case = make_case(seed=seed, layout=layout, fold=fold)
    tr = case["truth"]
    r = ep.read_photo(case["photo"])
    if not r.ok:
        # Rechazar es aceptable (se pide otra foto); nombrar mal las derivaciones no.
        assert r.reason in {"rows_irregular", "layout_unknown", "rows_cut", "leads_incomplete"}
        return
    assert (r.layout, r.rhythm_rows) == (tr["layout"], tr["rhythm_rows"])
    m = em.measure(r.leads, r.rhythm)
    assert abs(m["hr_bpm"] - tr["hr_bpm"]) <= 6


@pytest.mark.parametrize("seed", [41, 47, 51])
def test_hoja_a_2_5_mm_por_mv_con_tres_tiras_de_ritmo(seed):
    """El electrocardiografo del hospital (Mindray) imprime 3x4 con 3 tiras de
    ritmo y a 2.5 mm/mV: el pulso de calibracion mide 2.5 mm. Con 6 filas el
    formato no sale del numero de filas, y la ganancia sale del pulso (con la de
    10 mm/mV los voltajes saldrian 4 veces mas chicos)."""
    from synth_ecg_paper import make_case
    case = make_case(seed=seed, layout="3x4", fold=None, rhythm=("II", "V1", "V5"), gain=2.5)
    r = ep.read_photo(case["photo"])
    assert r.ok, r.reason
    assert (r.layout, r.rhythm_rows, r.gain) == ("3x4", 3, 2.5)
    assert abs(em.measure(r.leads, r.rhythm)["hr_bpm"] - case["truth"]["hr_bpm"]) <= 5


def test_pulso_de_calibracion_de_cada_ganancia():
    from synth_ecg_paper import simulate, render_sheet
    sig, _ = simulate(hr=70)
    for gain in (2.5, 5.0, 10.0):
        sheet, _ = render_sheet(sig, layout="3x4", rhythm=("II",), gain=gain, style="rosa")
        r = ep.read_photo(sheet)
        assert r.ok, (gain, r.reason)
        assert r.gain == gain
        assert sum(1 for pu in r.pulses if pu and pu[3] == gain) >= 3


def test_hoja_doblada_se_lee_con_sus_derivaciones_en_su_lugar():
    """Hojas dobladas a la mitad: las dos mitades con perspectiva distinta y la
    marca del pliegue cruzando todas las filas. Se leen en su formato, con la
    frecuencia correcta y con senales que se parecen a las dibujadas."""
    from synth_ecg_paper import FS, make_case
    medias = []
    for seed in (21, 22, 23, 24):
        case = make_case(seed=seed, layout="3x4", fold="v", rhythm=("II",))
        r = ep.read_photo(case["photo"])
        assert r.ok, (seed, r.reason)
        assert (r.layout, r.rhythm_rows) == ("3x4", 1)
        assert abs(em.measure(r.leads, r.rhythm)["hr_bpm"] - case["truth"]["hr_bpm"]) <= 5
        corrs = []
        for name, lt in r.leads.items():
            _, v = em._resample(np.asarray(lt.t), np.asarray(lt.v))
            sig = case["signals"][name]
            start = int(round(lt.start_s * FS))
            corrs.append(max(np.corrcoef(v, sig[a:a + len(v)])[0, 1]
                             for a in range(max(0, start - 250), min(len(sig) - len(v), start + 250), 5)))
        medias.append(np.median(corrs))
    assert np.median(medias) > 0.4


# ---------------------------------------------------------------------------
# Distribucion manual (el medico corrige la cuadricula) y senales del modelo
# ---------------------------------------------------------------------------

def test_la_distribucion_detectada_sirve_como_manual():
    from ecg_grid import validate_layout
    rgb = _rgb(SAMPLES / "dataset_MI_ejemplo.jpg")
    r = ep.read_photo(rgb)
    lay = ep.layout_for_web(r)
    assert lay is not None and len(lay["rows"]) == 3 and len(lay["cols"]) == 3
    r2 = ep.read_photo(rgb, manual=validate_layout(lay, rgb.shape[1], rgb.shape[0]))
    assert r2.ok and set(r2.leads) == set(r.leads)
    # La misma derivacion leida de las dos maneras (con un desfase de unos ms, porque
    # el inicio de la fila se ubica distinto).
    _, a = em._resample(np.asarray(r.leads["II"].t), np.asarray(r.leads["II"].v))
    _, b = em._resample(np.asarray(r2.leads["II"].t), np.asarray(r2.leads["II"].v))
    n = min(len(a), len(b)) - 200
    best = max(np.corrcoef(a[100:100 + n], b[100 + k:100 + k + n])[0, 1] for k in range(-100, 101, 2))
    assert best > 0.9


def test_formato_sin_ajuste_manual_no_trae_distribucion(prueba3):
    """La web solo sabe acomodar a mano un 3x4 + ritmo."""
    assert ep.layout_for_web(prueba3) is None


def test_senales_para_el_modelo(prueba5):
    sig = ep.to_model_signals(prueba5)
    assert len(sig) == 13 and "Extra(II)" in sig
    assert all(len(v) == ep.N_MODEL_SAMPLES for v in sig.values())
    assert sig["Extra(II)"][-1]["t_seg"] > 9.0            # la tira de ritmo son 10 s
