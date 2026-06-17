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
| `quality.py` | Módulo | Puntúa una extracción; las `reasons` se alinean con el contrato `docs/api/ia-service.md` (422). |
| `validate_dataset.py` | Herramienta | Corre el pipeline sobre una muestra y reporta tasa de éxito, calibración, derivaciones y tiempos → `outputs/validation_report.csv`. |

## Línea base (16 jun 2026)

**Dataset limpio** (`data/`, muestra de 150, seed 42):
- Extracción utilizable: **100%** · Calibración detectada: **100%** · Derivaciones: **13.0/13**
- Tiempo/imagen: **p50 ≈ 491 ms, p95 ≈ 534 ms** (presupuesto RNF-05 = 5 s ✔)

**Fotos reales** (`samples/`):
- `Prueba3.jpg` → *partial*: 8/13 derivaciones con señal (5 planas) → `weak_or_flat_signal` (**precisión**).
- `Prueba5.jpg` → *partial*: no detecta el pulso de calibración → `calibration_fallback` (**robustez**).

> **Lectura:** el núcleo de extracción es sólido en imágenes limpias; el trabajo de
> pulido se concentra en **robustez con fotos reales** y en **derivaciones que salen planas**.
> Como solo hay 2 fotos reales, el siguiente paso es generar casos degradados
> (rotación, brillo, desenfoque, perspectiva) sobre imágenes limpias para medir y
> endurecer la robustez de forma sistemática.
