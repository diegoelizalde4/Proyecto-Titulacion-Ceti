"""
ECG Image Degradation / Augmentation
====================================
Aplica degradaciones controladas a una imagen de ECG limpia para SIMULAR
condiciones de fotos reales (rotacion, mala iluminacion, desenfoque,
perspectiva, compresion JPEG, baja resolucion).

Se usa para:
  - Medir la robustez del pipeline a escala (`validate_robustness.py`), ya que
    casi no hay fotos reales etiquetadas (riesgo R-05).
  - Generar data augmentation para el entrenamiento del modelo (riesgo R-01).

Cada funcion recibe y devuelve una imagen RGB uint8 (H, W, 3).
El fondo introducido por rotacion/perspectiva es BLANCO para no crear
pixeles negros falsos que confundan la extraccion del trazo.
"""

from __future__ import annotations

import cv2
import numpy as np

WHITE = (255, 255, 255)


def rotate(rgb, angle_deg):
    """Rota la imagen `angle_deg` grados (simula foto torcida)."""
    h, w = rgb.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle_deg, 1.0)
    return cv2.warpAffine(rgb, M, (w, h), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=WHITE)


def brightness(rgb, factor):
    """Escala el brillo. factor<1 oscurece, factor>1 aclara (trazo mas tenue)."""
    out = rgb.astype(np.float32) * float(factor)
    return np.clip(out, 0, 255).astype(np.uint8)


def blur(rgb, ksize):
    """Desenfoque gaussiano. ksize impar (3,5,7,9...) = mas borroso."""
    k = int(ksize)
    if k % 2 == 0:
        k += 1
    return cv2.GaussianBlur(rgb, (k, k), 0)


def jpeg(rgb, quality):
    """Recomprime como JPEG de baja calidad (artefactos de compresion)."""
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    ok, enc = cv2.imencode(".jpg", bgr, [int(cv2.IMWRITE_JPEG_QUALITY), int(quality)])
    if not ok:
        return rgb.copy()
    dec = cv2.imdecode(enc, cv2.IMREAD_COLOR)
    return cv2.cvtColor(dec, cv2.COLOR_BGR2RGB)


def perspective(rgb, strength):
    """Deforma la perspectiva (simula foto en angulo). strength en [0, ~0.15]."""
    h, w = rgb.shape[:2]
    d = float(strength)
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    # Jitter determinista de las esquinas, proporcional a strength
    dst = np.float32([
        [w * d,         h * d * 0.6],
        [w * (1 - d * 0.6), h * d],
        [w * (1 - d),   h * (1 - d * 0.6)],
        [w * d * 0.6,   h * (1 - d)],
    ])
    M = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(rgb, M, (w, h), flags=cv2.INTER_LINEAR,
                               borderMode=cv2.BORDER_CONSTANT, borderValue=WHITE)


def downscale(rgb, scale):
    """Baja la resolucion a `scale` y la regresa al tamano original (perdida)."""
    h, w = rgb.shape[:2]
    sw, sh = max(1, int(w * scale)), max(1, int(h * scale))
    small = cv2.resize(rgb, (sw, sh), interpolation=cv2.INTER_AREA)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)


def illumination_gradient(rgb, strength):
    """Sombra/gradiente de iluminacion diagonal (simula luz despareja)."""
    h, w = rgb.shape[:2]
    gx = np.linspace(-1, 1, w)
    gy = np.linspace(-1, 1, h)
    grad = np.outer(gy, gx)
    grad = 1.0 - float(strength) * (grad - grad.min()) / (np.ptp(grad) + 1e-6)
    out = rgb.astype(np.float32) * grad[:, :, None]
    return np.clip(out, 0, 255).astype(np.uint8)


# Catalogo: nombre -> (funcion, [severidades crecientes])
DEGRADATIONS = {
    "rotation":        (rotate,               [2, 5, 8, 12]),       # grados
    "brightness_dark": (brightness,           [0.8, 0.65, 0.5, 0.4]),
    "brightness_light":(brightness,           [1.25, 1.5, 1.8, 2.2]),
    "blur":            (blur,                  [3, 5, 7, 9]),        # kernel
    "jpeg":            (jpeg,                  [50, 30, 20, 10]),    # calidad
    "perspective":     (perspective,          [0.03, 0.06, 0.09, 0.12]),
    "downscale":       (downscale,            [0.75, 0.5, 0.4, 0.3]),
    "illumination":    (illumination_gradient,[0.2, 0.35, 0.5, 0.65]),
}
