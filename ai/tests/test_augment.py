"""Pruebas del modulo de degradaciones (augment).

Verifican que cada degradacion corre sin excepcion y devuelve una imagen valida
(misma forma, uint8, sin NaN/inf). Habria atrapado el bug de `ndarray.ptp()`
(eliminado en numpy 2.x) que hacia fallar la iluminacion.
"""

import numpy as np
import pytest

from augment import DEGRADATIONS


@pytest.fixture
def img():
    # Imagen sintetica tipo ECG: fondo claro con algunas lineas oscuras.
    rng = np.random.default_rng(0)
    a = np.full((120, 160, 3), 240, dtype=np.uint8)
    a[60, :, :] = 20            # trazo horizontal
    a[:, ::20, :] = 200         # cuadricula tenue
    a = np.clip(a.astype(int) + rng.integers(-5, 5, a.shape), 0, 255).astype(np.uint8)
    return a


def _cases():
    for name, (fn, severities) in DEGRADATIONS.items():
        for sev in severities:
            yield name, fn, sev


@pytest.mark.parametrize("name,fn,sev", list(_cases()),
                         ids=[f"{n}-{s}" for n, _, s in _cases()])
def test_degradation_returns_valid_image(img, name, fn, sev):
    out = fn(img, sev)
    assert out.shape == img.shape, f"{name}: cambio de forma"
    assert out.dtype == np.uint8, f"{name}: dtype != uint8"
    assert np.isfinite(out).all(), f"{name}: valores no finitos"
    assert out.min() >= 0 and out.max() <= 255
