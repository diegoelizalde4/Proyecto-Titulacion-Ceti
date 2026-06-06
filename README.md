# CardioDetect

Plataforma de soporte clínico cardiológico que clasifica ECG (fotografías) bajo el
paradigma Human-in-the-Loop. Ver el contexto en [`CONTEXTO.md`](CONTEXTO.md) y el
documento formal en [`docs/CardioDetect_Proyecto.md`](docs/CardioDetect_Proyecto.md).

## Estructura del repositorio

```
Proyecto Ceti/
├── README.md                  ← este archivo
├── CONTEXTO.md                ← resumen del proyecto
├── .gitignore
│
├── docs/                      ← documentación del proyecto
│   ├── CardioDetect_Proyecto.md / .docx
│   └── legacy/                ← versiones anteriores del documento
│
├── ai/                        ← Módulo de IA (Python) — pipeline + clasificador
│   ├── ecg_layered_analyzer.py   ← detección de cuadriculado y derivaciones (capas 1–9)
│   ├── ecg_physical.py           ← calibración: píxeles → mV / segundos
│   ├── ecg_inference.py          ← servicio de inferencia (1 imagen → señal)
│   ├── process_single_ecg.py     ← procesa 1 ECG + visualizaciones de depuración
│   ├── build_ecg_dataset.py      ← construye el dataset supervisado (CSV físico)
│   ├── samples/                  ← imágenes de muestra pequeñas (versionadas)
│   ├── data/                     ← datasets crudos (NO versionado)
│   ├── outputs/                  ← CSVs/visualizaciones generadas (NO versionado)
│   └── legacy/                   ← scripts superados, solo referencia
│
├── web/                       ← Plataforma web para médicos (React) — en diseño
└── mobile/                    ← App Android para pacientes (Kotlin)
```

> **Nota:** `ai/data/`, `ai/outputs/`, los `.venv/` y los `__pycache__/` están en
> `.gitignore` y permanecen solo en tu disco local (no se suben al repositorio).

## Módulo de IA — uso rápido

```bash
cd ai
# Procesar una sola imagen (genera CSV + visualizaciones)
python process_single_ecg.py "samples/Prueba3.jpg" --output-dir outputs

# Construir el dataset supervisado completo
python build_ecg_dataset.py --dataset "data/ecg_data_new_version" --output-dir outputs/ecg_dataset_v3
```

## Convenciones

- **Ramas:** `main` (producción), `develop` (integración), `feature/*`, `hotfix/*`.
- **Estilo:** Python PEP 8 (`black`, `ruff`); PHP PSR-12 (`pint`); React ESLint + Prettier; Kotlin ktlint.
