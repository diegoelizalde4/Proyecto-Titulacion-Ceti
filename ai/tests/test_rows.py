"""Regresion: filas de derivaciones en imagenes sin rejilla rosa (capa 3b).

Caso reportado el 2026-09-17: una foto de pantalla de un ECG del dataset marcaba
las anomalias de la derivacion I como II, aVR como aVL, etc. Sin el color rosa,
cap2 incluia el encabezado del reporte y su doble linea contaba como la primera
linea base. Se reproduce convirtiendo la muestra del dataset a escala de grises.
"""
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from process_single_ecg import process_one

SAMPLE = Path(__file__).resolve().parents[1] / "samples" / "dataset_MI_ejemplo.jpg"


@pytest.fixture(scope="module")
def celdas(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("filas")
    gris = tmp / "gris.jpg"
    Image.open(SAMPLE).convert("L").convert("RGB").save(gris)
    color = process_one(SAMPLE, output_dir=tmp, save_csv=False, save_viz=False, verbose=False)
    sin_rosa = process_one(gris, output_dir=tmp, save_csv=False, save_viz=False, verbose=False)
    return color["cells"], sin_rosa["cells"]


@pytest.mark.parametrize("lead", ["I", "aVR", "V1", "V4", "II", "III", "V6"])
def test_cada_derivacion_queda_en_su_fila_sin_color(celdas, lead):
    color, sin_rosa = celdas
    alto = color["II"][3] - color["II"][1]
    centro_color = (color[lead][1] + color[lead][3]) / 2
    centro_gris = (sin_rosa[lead][1] + sin_rosa[lead][3]) / 2
    # Antes del arreglo el desplazamiento era de una fila completa.
    assert abs(centro_color - centro_gris) < alto * 0.25


def test_el_dataset_limpio_no_cambia(celdas):
    color, _ = celdas
    # Recuadros medidos antes de la capa 3b: la correccion no debe activarse aqui.
    assert color["I"][1::2] == (283, 610)
    assert color["III"][1::2] == (916, 1224)
