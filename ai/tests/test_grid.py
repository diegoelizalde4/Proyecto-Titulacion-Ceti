"""Capa 2: ubicar la cuadricula antes de todo lo demas (ecg_grid.py).

Caso reportado el 2026-09-18: en una foto de un ECG mostrado en un monitor, el
marco negro de la pantalla contaba como tinta, el recuadro de la cuadricula
abarcaba la foto entera y las derivaciones quedaban corridas una fila hacia
arriba (el encabezado se leia como I, aVR, V1, V4). Se reproduce con la muestra
del dataset convertida en "foto": sin rosa, con poco contraste, dentro de un
marco oscuro y en perspectiva.
"""
from pathlib import Path

import cv2
import numpy as np
import pytest

import ecg_grid as eg
from ecg_layered_analyzer import cap1_load_image
from process_single_ecg import process_one

SAMPLES = Path(__file__).resolve().parents[1] / "samples"
SAMPLE = SAMPLES / "dataset_MI_ejemplo.jpg"

# Donde quedan las esquinas de la hoja en la foto simulada (perspectiva leve).
W_FOTO, H_FOTO = 2000, 1450
ESQUINAS_HOJA = np.float32([[70, 40], [1950, 60], [1930, 1400], [90, 1380]])


def _foto_de_pantalla(dst: Path) -> np.ndarray:
    """Guarda la foto simulada y devuelve la homografia lienzo -> foto."""
    bgr = cv2.imread(str(SAMPLE))
    h, w = bgr.shape[:2]
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    # Pantalla: sin rosa, papel gris azulado, trazo gris oscuro (poco contraste).
    gray = (70 + gray.astype(np.float32) * (175 - 70) / 255).astype(np.uint8)
    hoja = cv2.merge([np.clip(gray.astype(int) + 12, 0, 255).astype(np.uint8), gray, gray])
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    Hm = cv2.getPerspectiveTransform(src, ESQUINAS_HOJA)
    foto = cv2.warpPerspective(hoja, Hm, (W_FOTO, H_FOTO), flags=cv2.INTER_AREA,
                               borderMode=cv2.BORDER_CONSTANT, borderValue=(25, 25, 25))
    foto = cv2.GaussianBlur(foto, (3, 3), 0)
    cv2.imwrite(str(dst), foto, [cv2.IMWRITE_JPEG_QUALITY, 88])
    return Hm


def _a_foto(Hm, pts):
    return cv2.perspectiveTransform(np.float32(pts).reshape(-1, 1, 2), Hm).reshape(-1, 2)


@pytest.fixture(scope="module")
def foto(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("cuadricula")
    ruta = tmp / "foto_pantalla.jpg"
    Hm = _foto_de_pantalla(ruta)
    limpia = process_one(SAMPLE, output_dir=tmp, save_csv=False, save_viz=False, verbose=False)
    res = process_one(ruta, output_dir=tmp, save_csv=False, save_viz=True, verbose=False)
    return ruta, Hm, limpia, res


def test_ubica_el_marco_de_la_cuadricula(foto):
    ruta, Hm, _, _ = foto
    rgb, gray = cap1_load_image(ruta)
    loc = eg.locate_grid(rgb, gray)
    assert loc is not None and loc.method == "marco"
    x0, y0, x1, y1 = eg.CANON_GRID
    esperadas = _a_foto(Hm, [[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    # Cada esquina a menos de 1 % del ancho de la foto de donde esta de verdad.
    assert np.abs(loc.quad - esperadas).max() < 0.01 * W_FOTO


@pytest.mark.parametrize("lead", ["I", "aVR", "V1", "V4", "II", "aVL", "III", "V6"])
def test_cada_derivacion_cae_en_su_lugar_de_la_foto(foto, lead):
    _, Hm, limpia, res = foto
    assert res["grid_method"] == "marco"
    cx0, cy0, cx1, cy1 = limpia["cells"][lead]
    centro_real = _a_foto(Hm, [[(cx0 + cx1) / 2, (cy0 + cy1) / 2]])[0]
    fx0, fy0, fx1, fy1 = res["cells_photo"][lead]
    alto_fila = (ESQUINAS_HOJA[3, 1] - ESQUINAS_HOJA[0, 1]) * (303 / 1572)
    # Antes del arreglo el centro caia una fila completa mas arriba.
    assert abs((fy0 + fy1) / 2 - centro_real[1]) < alto_fila * 0.2
    assert fx0 <= centro_real[0] <= fx1


def test_la_foto_enderezada_da_la_misma_senal(foto):
    _, _, limpia, res = foto
    # Mismas filas que en la imagen limpia (h_bounds en el lienzo del dataset).
    assert np.abs(np.array(res["h_bounds"]) - np.array(limpia["h_bounds"])).max() <= 12
    assert "grid" in res["paths"]


def test_el_dataset_limpio_no_se_endereza():
    rgb, gray = cap1_load_image(SAMPLE)
    loc = eg.locate_grid(rgb, gray)
    assert loc.method == "rosa" and loc.homography is None
    assert loc.grid_box == (68, 283, 2176, 1517)


@pytest.mark.parametrize("nombre", ["Prueba3.jpg", "Prueba5.jpg"])
def test_otro_formato_de_hoja_no_se_fuerza(nombre):
    # 6x2 y GE de 5 filas: su marco existe, pero las filas no caen donde el
    # formato 3x4 + ritmo las pone. Mejor "no ubicada" que un molde equivocado.
    rgb, gray = cap1_load_image(SAMPLES / nombre)
    assert eg.locate_grid(rgb, gray) is None


# -----------------------------------------------------------------------------
# Distribucion manual: el medico corrige el marco y las divisiones.
# -----------------------------------------------------------------------------

def test_la_distribucion_detectada_sirve_como_manual_sin_cambiar_el_resultado(foto, tmp_path):
    ruta, _, _, res = foto
    manual = process_one(ruta, output_dir=tmp_path, save_csv=False, save_viz=False, verbose=False,
                         layout=res["layout"])
    assert manual["grid_method"] == "manual"
    assert np.abs(np.array(manual["h_bounds"]) - np.array(res["h_bounds"])).max() <= 2
    assert np.abs(np.array(manual["v_bounds"]) - np.array(res["v_bounds"])).max() <= 2


def test_el_dataset_limpio_no_se_retoca_con_la_distribucion_manual(tmp_path):
    limpia = process_one(SAMPLE, output_dir=tmp_path, save_csv=False, save_viz=False, verbose=False)
    manual = process_one(SAMPLE, output_dir=tmp_path, save_csv=False, save_viz=False, verbose=False,
                         layout=limpia["layout"])
    lead = "II"
    a = [p["voltage_mV"] for p in limpia["signals"][lead]]
    b = [p["voltage_mV"] for p in manual["signals"][lead]]
    assert np.allclose(a, b, atol=1e-6)


def test_mover_una_division_mueve_la_derivacion(foto, tmp_path):
    ruta, _, _, res = foto
    layout = dict(res["layout"])
    layout["cols"] = [0.20, 0.50, 0.75]    # la primera columna, mas angosta
    manual = process_one(ruta, output_dir=tmp_path, save_csv=False, save_viz=False, verbose=False, layout=layout)
    x0, x1 = eg.CANON_GRID[0], eg.CANON_GRID[2]
    assert manual["cells"]["I"][2] == int(round(x0 + 0.20 * (x1 - x0)))
    assert manual["cells"]["aVR"][0] == manual["cells"]["I"][2]


@pytest.mark.parametrize("malo, motivo", [
    ({"rows": [0.5, 0.4, 0.9]}, "orden"),
    ({"cols": [0.1, 0.12, 0.8]}, "separadas"),
    ({"quad": [[0, 0], [10, 0], [10, 10], [0, 10]]}, "recuadro"),
    ({"quad": [[-900, 0], [1990, 0], [1990, 1400], [0, 1400]]}, "fuera"),
])
def test_rechaza_una_distribucion_imposible(foto, malo, motivo):
    _, _, _, res = foto
    with pytest.raises(eg.LayoutError, match=motivo):
        eg.validate_layout({**res["layout"], **malo}, W_FOTO, H_FOTO)
