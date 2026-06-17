# Pruebas y validación del pipeline de IA

## Cómo correr

```bash
cd ai
# (una vez) instalar dependencias de prueba
.venv/Scripts/python.exe -m pip install -r requirements.txt

# Suite de pruebas (unitarias + integración sobre samples/)
.venv/Scripts/python.exe -m pytest -q

# Reporte de validación sobre el dataset (cuántas extrae bien vs. falla)
.venv/Scripts/python.exe validate_dataset.py --dataset data --limit 150
.venv/Scripts/python.exe validate_dataset.py --dataset data --all   # todo (lento)
```

## Qué cubre

| Archivo | Tipo | Qué valida |
|---|---|---|
| `tests/test_physical.py` | Unitaria | Escala física: `_interp_nans`, conversión px→mV (signo y amplitud), fallback de escala, detección de pulso de calibración. |
| `tests/test_quality.py` | Unitaria | Scoring de calidad (`quality.score_extraction`): ok/partial/failed y razones. |
| `tests/test_pipeline.py` | Integración | Pipeline completo sobre `samples/`: estructura (grid, 5 bounds, 13 celdas), señal utilizable, determinismo, forma de la matriz de inferencia (n_leads × 500). |
| `tests/test_augment.py` | Unitaria | Cada degradación (`augment.py`) corre sin excepción y devuelve imagen válida. |
| `quality.py` | Módulo | Puntúa una extracción; las `reasons` se alinean con el contrato `docs/api/ia-service.md` (422). |
| `validate_dataset.py` | Herramienta | Corre el pipeline sobre una muestra y reporta tasa de éxito, calibración, derivaciones y tiempos → `outputs/validation_report.csv`. |
| `augment.py` + `validate_robustness.py` | Herramienta | Degrada imágenes limpias (rotación/brillo/desenfoque/perspectiva/JPEG/baja-res/iluminación) y mide cuánto resiste el pipeline → `outputs/robustness_report.csv`. |

## Línea base (16 jun 2026)

**Dataset limpio** (`data/`, muestra de 150, seed 42):
- Extracción utilizable: **100%** · Calibración detectada: **100%** · Derivaciones: **13.0/13**
- Tiempo/imagen: **p50 ≈ 491 ms, p95 ≈ 534 ms** (presupuesto RNF-05 = 5 s ✔)

**Fotos reales** (`samples/`):
- `Prueba3.jpg` → *partial*: 8/13 derivaciones con señal (5 planas) → `weak_or_flat_signal` (**precisión**).
- `Prueba5.jpg` → *partial*: no detecta el pulso de calibración → `calibration_fallback` (**robustez**).

## Robustez a degradaciones (16 jun 2026)

`validate_robustness.py` sobre 12 imágenes limpias, aplicando cada degradación en
severidad creciente (camino completo con preprocesamiento N1–N3):

| Degradación | Utilizable (peor sev.) | Calibración |
|---|---|---|
| brillo (claro/oscuro), desenfoque, JPEG, perspectiva, baja-res, iluminación | **100%** | **100%** |
| rotación 2° / 5° / 8° | 100% | 100% / 83% / 92% |
| rotación 12° (extrema) | 100% | 0% (cae a *fallback*) |

**Mejoras de calibración aplicadas** (cierre vertical del pulso, altura mín. 20%→15%,
ventana de búsqueda 8%→12%):
- `Prueba5`: pasó de *fallback* a **calibración detectada**.
- Rotación ≤8°: calibración recuperada (antes 0% desde 8°).
- Dataset limpio: **100% sin regresión**.

> **Edge case conocido (trabajo futuro):** a rotación ≥~10° el pulso se distorsiona y
> sale de la ventana tras el deskew, por lo que la calibración cae a *fallback* (la
> extracción sigue siendo utilizable). El arreglo de fondo sería estimar la escala a
> partir del **espaciado de la cuadrícula** (invariante a rotación una vez nivelada),
> en lugar de depender de localizar el pulso.
