"""
Generador del notebook de memoria tecnica del modelo de IA (CardioDetect).

Construye `notebooks/CardioDetect_Modelo_IA.ipynb` con nbformat: narrativa
academica (markdown) + celdas de codigo ejecutables que reproducen TODO el
pipeline y generan los CSV de analisis. Pensado para respaldar y defender el
proyecto de titulacion.

USO:
    python build_notebook.py            # genera el .ipynb (sin ejecutar)
    # luego, para embeber salidas:
    python -m nbconvert --to notebook --execute --inplace \\
        --ExecutePreprocessor.kernel_name=cardiodetect-venv \\
        --ExecutePreprocessor.timeout=600 notebooks/CardioDetect_Modelo_IA.ipynb
"""
from __future__ import annotations
from pathlib import Path
import nbformat as nbf

cells = []
def md(text): cells.append(nbf.v4.new_markdown_cell(text.strip("\n")))
def code(text): cells.append(nbf.v4.new_code_cell(text.strip("\n")))


# ============================================================ PORTADA
md(r"""
# CardioDetect — Desarrollo del Modelo de IA
### Memoria técnica del pipeline: de la imagen de ECG al pre-diagnóstico clasificado

**Proyecto de titulación** · Ing. Desarrollo de Software · Autor del módulo de IA: **Diego Elizalde**

**Modelo documentado: versión 1.1.0** (reentrenado el 17 de septiembre de 2026) · Notebook regenerado
el 21 de septiembre de 2026.

> Este notebook documenta **con detalle** todo el proceso de desarrollo del modelo de
> Inteligencia Artificial de CardioDetect: el problema clínico, los datos, la digitalización
> imagen→señal, la ingeniería de características, el modelado, la **evaluación crítica de la
> validez** (incluyendo un análisis de *shortcut learning* / sesgo de adquisición), la
> interpretabilidad, el servicio de inferencia y las limitaciones. Está pensado como
> documento **reproducible y defendible**.

---
**Qué cambió desde la versión de junio.**
1. **Capa 2 nueva (`ecg_grid.py`):** la IA ubica el marco de la cuadrícula en fotos sin rejilla rosa
   (por ejemplo, la foto de una pantalla) y endereza la imagen al lienzo del dataset (Sección 4).
2. **Desfase entre entrenamiento y servicio:** el modelo de junio recibía en producción
   características calculadas por una versión más nueva del código; se midió y se reentrenó como
   **modelo 1.1.0** (Sección 7b).
3. **Distribución manual de derivaciones:** si la IA ubica mal las filas, el médico las corrige y el
   servicio reanaliza la misma foto con esa distribución (Sección 12).
4. **Servicio desplegado** en Azure Container Apps detrás del backend Node.js (Sección 12).

**Cómo leer este notebook.** Cada sección combina (a) *narrativa* que explica el *por qué* de
cada decisión y (b) *código ejecutable* que produce los resultados y los CSV de respaldo.
Los artefactos pesados (dataset, modelos) están en `outputs/` (versionado ignorado); este
notebook los **regenera** o los **carga** según corresponda.
""")

# ============================================================ SETUP
md("## 0. Configuración del entorno y constantes")
code(r"""
import os, sys, json, time, warnings, tempfile, platform
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib, matplotlib.pyplot as plt
import seaborn as sns
warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", context="notebook")

# El pipeline (process_one con save_viz) hace matplotlib.use("Agg") internamente, lo que
# desactiva el render inline. Reactivamos el backend inline de IPython cuando haga falta.
def ensure_inline():
    # Reactiva el backend inline de IPython (por si el pipeline lo cambio a Agg).
    try:
        get_ipython().run_line_magic("matplotlib", "inline")
    except Exception:
        pass
ensure_inline()

# --- Rutas robustas: el notebook puede correr desde ai/ o ai/notebooks/ ---
AI_DIR = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
if str(AI_DIR) not in sys.path:
    sys.path.insert(0, str(AI_DIR))
# El modelo 1.1.0 se entrenó con dataset_v4 (código de septiembre); v3 queda como respaldo.
DATA_DIR   = next((AI_DIR / "outputs" / d for d in ("dataset_v4", "dataset_v3")
                   if (AI_DIR / "outputs" / d / "ecg_dataset_scale.csv").exists()),
                  AI_DIR / "outputs" / "dataset_v4")
MODEL_DIR  = AI_DIR / "outputs" / "model"
ANALYSIS   = MODEL_DIR / "analysis"
SPLITS     = ANALYSIS / "splits"
SAMPLES    = AI_DIR / "samples"
for d in (ANALYSIS, SPLITS):
    d.mkdir(parents=True, exist_ok=True)

CLASSES = ["HB", "MI", "Normal", "PMI"]
CLASS_NAMES = {"HB": "Latido anormal", "MI": "Infarto agudo (MI)",
               "Normal": "Normal", "PMI": "Historial de infarto (PMI)"}

# --- Grupos de features (clave para el analisis de validez) ---
# Sufijo del nombre de columna tras el prefijo de derivacion (ej. "V3_mean" -> "mean")
OFFSET_SUF = {"mean", "median", "min", "max"}          # nivel absoluto (offset de linea base / escaneo)
MORPH_SUF  = {"ptp", "rms", "std", "iqr", "skew", "kurt", "energy", "mean_abs",
              "zero_cross", "n_peaks", "hr", "n_beats", "rr_mean", "rr_std",
              "r_amp", "s_amp", "t_amp", "qrs_amp", "st_level"}   # forma / amplitud relativa
CAL_COLS   = ["n_pulses", "pulse_height_px", "pulse_width_px",
              "px_per_mm_y", "px_per_mm_x", "sec_per_px", "mv_per_px"]  # metadatos de adquisicion
RANDOM_STATE = 42

def suffix(col): return col.split("_", 1)[1] if "_" in col else col
print("AI_DIR:", AI_DIR)
print("Clases:", CLASSES)
""")

# ============================================================ 1. PROBLEMA
md(r"""
## 1. Contexto clínico y planteamiento del problema

Las enfermedades cardiovasculares son la **primera causa de muerte en el mundo** (WHO, 2021). El
**electrocardiograma (ECG)** es la herramienta de tamizaje de primera línea, pero su interpretación
requiere experiencia y es propensa a error y a variabilidad inter-observador (Cook et al., 2020). En
muchos centros de primer nivel el ECG se imprime **en papel** y no existe la señal digital cruda.

**CardioDetect** ataca ese escenario: a partir de una **fotografía de un ECG impreso**, un pipeline de
IA digitaliza la señal y emite un **pre-diagnóstico** entre 4 clases clínicas, que el médico
**autoriza, corrige o rechaza** (paradigma *Human-in-the-Loop*, HITL). La IA **no** sustituye al médico;
**prioriza y asiste**.

| Clase | Significado clínico |
|---|---|
| **Normal** | ECG sin alteraciones |
| **MI** | Infarto agudo de miocardio (*Myocardial Infarction*) |
| **PMI** | Historial / secuela de infarto (*Post-MI*) |
| **HB** | Latido anormal / arritmia (*abnormal Heartbeat*) |

**Tarea de ML:** clasificación supervisada **multiclase (4)** a partir de imágenes de ECG de 12
derivaciones + tira de ritmo. **Restricción de producto (RNF-05):** inferencia **< 5 s en CPU**.
""")

# ============================================================ 2. RELACIONADOS
md(r"""
## 2. Trabajos relacionados y datasets de referencia

**Digitalización de ECG en papel.** Convertir una imagen de ECG a señal 1D es un problema activo;
el *PhysioNet Challenge 2024* (Reyna et al., 2024) se dedicó justamente a digitalizar y clasificar
ECG a partir de imágenes, lo que confirma la relevancia y dificultad del enfoque.

**Clasificación sobre el dataset usado.** El dataset *ECG Images of Cardiac Patients*
(Khan, Hussain & Malik, 2021) es un *benchmark* público. Los trabajos sobre él reportan
**CNN con exactitud > 90 %** en las clases cardíacas. Nuestro enfoque difiere: en lugar de clasificar
*píxeles* con una CNN (caja negra), **digitalizamos la señal física (mV/s)** y clasificamos con
**características clínicas interpretables** + **XGBoost** (Chen & Guestrin, 2016). Esto da
**trazabilidad** (cada feature tiene sentido fisiológico) y se alinea con HITL.

**Datasets considerados.**

| Dataset | Modalidad | Tamaño | Rol en este proyecto |
|---|---|---|---|
| **Khan & Hussain (2021)** | Imágenes de ECG impreso (12 deriv.) | ~1.9k registros | **Entrenamiento** (modalidad correcta: foto de papel) |
| **PTB-XL** (Wagner et al., 2020) | Señal cruda 12-deriv. (500/100 Hz) | 21,799 registros | **Validación externa futura** a nivel de señal |
| **Fotos reales de celular** | Imágenes propias | por capturar | **Validación de despliegue** (riesgo R-05) |

> **Decisión de datos (justificada).** Añadir *otro* dataset de imágenes del mismo origen **no**
> mejora la validez; y PTB-XL es de **otra modalidad** (señal cruda, no foto de papel), por lo que no
> es un *drop-in*. La acción científicamente sólida no es apilar datos, sino **(1)** medir
> empíricamente si el modelo aprende atajos de adquisición (Sección 7) y **(2)** dejar trazada la
> validación externa con PTB-XL y fotos reales (Sección 13). Esto se documenta y se defiende.
""")

# ============================================================ 3. DATASET
md(r"""
## 3. El dataset y su distribución

Partimos de la señal **ya digitalizada** por el pipeline de visión (Sección 4) y consolidada en
`outputs/dataset_v4/` (regenerado en septiembre con el código actual):
- `ecg_dataset_physical.csv` — señal en **unidades físicas** (mV, s), formato largo (1 punto/muestra).
- `ecg_dataset_scale.csv` — **calibración por imagen** (px/mm, s/px, mV/px) obtenida del pulso patrón.

Y la **matriz de features** (1 fila/imagen) en `outputs/model/features.csv` (Sección 5).
""")
code(r"""
feat = pd.read_csv(MODEL_DIR / "features.csv")
feat = feat[feat["label"].isin(CLASSES)].reset_index(drop=True)
scale = pd.read_csv(DATA_DIR / "ecg_dataset_scale.csv")
scale = scale[scale["label"].isin(CLASSES)].reset_index(drop=True)

counts = feat["label"].value_counts().reindex(CLASSES)
counts.to_csv(ANALYSIS / "class_counts.csv", header=["n"])
print("Imágenes:", len(feat), "| Features:", feat.shape[1]-2)
print(counts.to_string())

fig, ax = plt.subplots(figsize=(6, 3.4))
sns.barplot(x=counts.index, y=counts.values, ax=ax, palette="viridis")
for i, v in enumerate(counts.values):
    ax.text(i, v + 3, str(v), ha="center")
ax.set_title("Distribución de clases (n=%d imágenes)" % len(feat))
ax.set_ylabel("nº de imágenes"); plt.tight_layout(); plt.show()
""")
md(r"""
**Observación.** Las clases están **moderadamente desbalanceadas** (Normal 284 ↔ PMI 172). No es
extremo, pero lo controlamos con (a) métricas **macro** (F1-macro, que pesa igual a cada clase),
(b) **estratificación** en *splits* y validación cruzada, y (c) matriz de confusión por clase.
""")

# ============================================================ 4. DIGITALIZACION
md(r"""
## 4. Digitalización imagen → señal (pipeline por capas)

Éste es el paso que hace **único** al proyecto: no clasificamos píxeles con una CNN, sino que
**reconstruimos la señal eléctrica real** (mV vs s) a partir de la foto del papel. El pipeline es
**por capas** (visión clásica, sin *deep learning*), por lo que cada paso es **inspeccionable y
trazable** — un requisito en contexto clínico. Implementado en `ecg_layered_analyzer.py` +
`ecg_physical.py` + `process_single_ecg.py`.

#### Las capas, una por una
| Capa | Qué hace | Cómo (técnica) |
|---|---|---|
| **1. Documento** | Localiza el papel del ECG en la imagen | Umbralización + mayor contorno |
| **2. Cuadrícula** (`ecg_grid.py`, sept.) | Ubica la rejilla. Con rejilla rosa no toca la imagen; sin ella busca el **marco**, lo endereza y lo lleva al lienzo del dataset (2213×1572) | Proyecciones, *deskew* por perfil y condición de esquinas; valida que las 4 filas caigan en 0.146, 0.390, 0.636 y 0.880 del alto (±0.06). Resultado en `quality.grid`: rosa, marco o estimada |
| **3. Líneas base** | 4 *baselines* (una por fila del layout 3×4) | Perfiles horizontales de tinta |
| **4–5. Filas** | Divisores y límites de cada fila | Picos en el perfil vertical |
| **3b. Filas por trazo** (sept.) | Corrige filas cuando el encabezado del reporte se contaba como fila | `refine_rows_with_traces`: usa dónde está la tinta de los trazos |
| **6. 12 derivaciones** | Asigna cada celda a su derivación (I, II, …, V6) | Layout fijo 3×4 conocido |
| **7. Columnas** | Divisores de columna dentro de cada fila | Perfiles verticales |
| **8. Tira de ritmo** | Identifica la derivación de ritmo (`Extra(X)`) | Fila inferior completa |
| **CAL. Pulso patrón** | Pulso de calibración 10 mm × 5 mm = **1 mV × 200 ms** | Detección del rectángulo patrón → **px→mV** y **px→s** |
| **9. Traza** | Extrae la curva de cada derivación | **Centroide** de píxeles oscuros por columna X |
| **G1–G5. Señal 1D** | Centra en *baseline*, invierte Y, normaliza y **remuestrea a 500** | Serie temporal comparable entre imágenes |

El pulso de calibración es la pieza clave: convierte **píxeles en milivoltios y segundos reales**, de
modo que las features (amplitudes, desnivel ST, intervalos) tienen **significado fisiológico** y son
comparables entre cualquier ECG. Si no se detecta el pulso, se usa un *fallback* basado en la rejilla.

**Capa 2 en números.** En 40 fotos de pantalla simuladas (sin rejilla rosa), la clase predicha coincidió
con la de la imagen limpia en **34 de 40** con la capa 2, contra **16 de 40** antes de ella. Con fotos
reales de celular sigue fallando la calibración: el pulso patrón se confunde con el borde de la hoja.

**Distribución manual.** Si aun así las derivaciones quedan mal ubicadas, el médico acomoda el cuadro y
las filas en la web y el servicio vuelve a analizar la misma foto con esa distribución (`layout`), sin
detectar nada.

Visualizamos el pipeline sobre una **imagen limpia del dataset** (overlay de detección + señal extraída):
""")
code(r"""
from process_single_ecg import process_one
import matplotlib.image as mpimg

# Imagen LIMPIA del dataset (referencia) y tu ECG REAL (foto de celular)
clean_img = next((p for p in [SAMPLES/"dataset_MI_ejemplo.jpg",
                              SAMPLES/"dataset_Normal_ejemplo.jpg"] if p.exists()), None)
real_img  = next((p for p in [SAMPLES/"Prueba3.jpg", SAMPLES/"Prueba5.jpg"]
                 if p.exists()), None)
demo_img = real_img  # se reutiliza más abajo (servicio /predict)

def digitize(path, save_viz_dir):
    return process_one(Path(path), output_dir=Path(save_viz_dir),
                      save_csv=False, save_viz=True, verbose=False)

if clean_img is not None:
    with tempfile.TemporaryDirectory() as tmp:
        res_clean = digitize(clean_img, tmp)   # save_viz=True -> el pipeline cambia a backend Agg
        ov = Path(tmp) / f"{clean_img.stem}_overlay.jpg"
        wf = Path(tmp) / f"{clean_img.stem}_waveforms.jpg"
        ensure_inline()                        # restaurar backend inline para embeber el plot
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        for ax, im, ttl in [(axes[0], ov, "Capas 1-8 + pulso (overlay de detección)"),
                            (axes[1], wf, "Capa 9 + G1-G5: señal extraída (mV vs s)")]:
            if im.exists():
                ax.imshow(mpimg.imread(im)); ax.set_title(ttl); ax.axis("off")
        sc = res_clean.get("scale", {})
        fig.suptitle(f"Digitalización por capas — {clean_img.name}  "
                     f"(calibración OK={not sc.get('fallback', True)}, "
                     f"{1000*sc.get('mv_per_px', float('nan')):.2f} µV/px)")
        plt.tight_layout(); plt.show()
else:
    print("No hay imagen limpia de dataset en samples/.")
""")

# ============================================================ 4b. BRECHA DE DOMINIO
md(r"""
## 4b. El problema del dataset "demasiado limpio": brecha de dominio

> **Una de las limitaciones más importantes del proyecto — y la afrontamos de frente.**

El dataset de Khan & Hussain son **escaneos prístinos**: imágenes grandes, nítidas, con cuadriculado
perfecto, sin sombras ni perspectiva. Pero en el **uso real** (la app móvil) el médico fotografía un
ECG impreso con un **celular**: hay desenfoque, iluminación irregular, sombras, perspectiva y arrugas.
Esa diferencia entre los datos de entrenamiento y los de despliegue se llama **brecha de dominio**
(*domain gap*) y es la razón por la que CardioDetect se presenta como **prototipo**, no como producto
clínico cerrado.

Cuantificamos la brecha comparando una **imagen del dataset** contra **tu propio ECG fotografiado**
(`Prueba3.jpg`): mostramos los **originales**, la **señal extraída de cada uno** y métricas objetivas
de calidad de imagen.
""")
code(r"""
import cv2
ensure_inline()
def img_quality(path):
    bgr = cv2.imread(str(path)); gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    return {"archivo": Path(path).name,
            "resolución": f"{bgr.shape[1]}x{bgr.shape[0]}",
            "megapíxeles": round(bgr.shape[0]*bgr.shape[1]/1e6, 2),
            "nitidez (var. Laplaciano)": round(cv2.Laplacian(gray, cv2.CV_64F).var(), 1),
            "contraste (std gris)": round(float(gray.std()), 1)}

pair = [p for p in [clean_img, real_img] if p is not None]
if len(pair) == 2:
    # Originales lado a lado
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    for ax, p, tag in zip(axes, pair, ["DATASET (escaneo limpio)", "REAL (foto de celular)"]):
        ax.imshow(cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB))
        ax.set_title(f"{tag}\n{p.name}"); ax.axis("off")
    fig.suptitle("Originales: dataset vs foto real — misma tarea, calidad muy distinta")
    plt.tight_layout(); plt.show()

    qdf = pd.DataFrame([img_quality(p) for p in pair])
    qdf.to_csv(ANALYSIS / "domain_gap_image_quality.csv", index=False)
    display(qdf)
""")
code(r"""
# Señal extraída (lead II) de ambas imágenes, superpuesta -> ¿qué tan lejos están?
ensure_inline()
if len(pair) == 2:
    fig, axes = plt.subplots(2, 1, figsize=(11, 5.5), sharex=False)
    rows_gap = []
    for ax, p, tag, col in zip(axes, pair,
                               ["DATASET (limpio)", "REAL (Prueba3)"], ["navy", "crimson"]):
        with tempfile.TemporaryDirectory() as tmp:
            r = process_one(Path(p), output_dir=Path(tmp),
                            save_csv=False, save_viz=False, verbose=False)
        sc = r.get("scale", {}); II = r["signals"].get("II", [])
        t = [d["t_seg"] for d in II]; v = [d["voltage_mV"] for d in II]
        ax.plot(t, v, lw=0.9, color=col)
        ax.axhline(0, color="gray", lw=0.5, ls="--")
        ax.set_title(f"Lead II — {tag}  (calibración OK={not sc.get('fallback', True)})")
        ax.set_ylabel("mV")
        noise = float(np.std(np.diff(v))) if len(v) > 2 else float("nan")
        rows_gap.append({"imagen": tag, "derivaciones_extraídas":
                         sum(1 for s in r["signals"].values() if len(s) > 0),
                         "calibración_pulso_real": not sc.get("fallback", True),
                         "ruido_alta_frec_II": round(noise, 4)})
    axes[-1].set_xlabel("tiempo (s)")
    fig.suptitle("Señal digitalizada: dataset vs ECG real (la brecha de dominio se ve en la traza)")
    plt.tight_layout(); plt.show()
    gap = pd.DataFrame(rows_gap); gap.to_csv(ANALYSIS / "domain_gap_signal.csv", index=False)
    display(gap)
""")
md(r"""
**Lectura de la brecha (honesta).** El dataset es **~10× más nítido** y de mayor resolución que una
foto real. El pipeline **sí logra** digitalizar ambas (detecta calibración y las 13 derivaciones en
las fotos de prueba), lo que valida su robustez básica; pero el **modelo** se entrenó **solo** con las
imágenes limpias, así que **no ha aprendido** a lidiar con las degradaciones reales más severas. En
consecuencia, las métricas de las secciones siguientes son un **piso optimista** (techo de laboratorio).

**Medidas tomadas frente a la brecha:**
1. **Arnés de robustez** (`augment.py` + `validate_robustness.py`): degrada las imágenes con **8
   transformaciones × 4 severidades** (iluminación, rotación, desenfoque, ruido, compresión JPEG…) y
   **mide** cuánto cae la extracción, para corregir regresiones (p. ej. rotación 12° de 16.7%→0%).
2. **Escáner de documento** (Google ML Kit) en la app móvil para recortar/enderezar la foto **antes**
   del pipeline, acercando la foto real al dominio limpio.
3. **Validación externa planeada**: PTB-XL (señal cruda) + un set propio de **fotos reales** rotuladas.
""")

# ============================================================ 4c. CAPITULO BAJA CALIDAD
md(r"""
---
## 4c. Capítulo dedicado: extracción de señal en imágenes de **baja calidad**

> El pipeline central se diseñó para los escaneos **limpios** del dataset. Pero el objetivo real es
> funcionar con imágenes **imperfectas**. Este capítulo trata, de forma dedicada, **cómo se obtiene la
> señal cuando la imagen NO es limpia** ni necesariamente del mismo layout.

Para ello descargamos **ECG reales de la web** (Wikimedia Commons, licencias abiertas), con calidades y
formatos muy variados: fotos de papel, un **escaneo histórico de 1912**, ECG clínicos de distinta
resolución, etc. (script `download_web_ecg.py`; atribución en `data/web_ecg/SOURCES.md`). Sobre ellos
mostramos tres herramientas de robustez nuevas (`robust_preprocess.py`):
1. **Evaluación objetiva de calidad** de cada imagen.
2. **Pre-procesamiento robusto**: detectar/recortar documento → enderezar → realzar contraste/denoise.
3. **Extractor de traza genérico (layout-agnóstico)**: obtiene la señal 1D aunque falle la detección
   del layout completo del dataset.
""")
code(r"""
import glob
import robust_preprocess as rp
WEB_DIR = AI_DIR / "data" / "web_ecg"
web_imgs = sorted(glob.glob(str(WEB_DIR / "*.jpg"))) + sorted(glob.glob(str(WEB_DIR / "*.png")))
if not web_imgs:
    print("No hay imágenes en data/web_ecg/. Ejecuta primero:  python download_web_ecg.py")
else:
    print(f"{len(web_imgs)} imágenes de ECG de la web (baja calidad / no tan limpias):")
    for p in web_imgs: print("  -", Path(p).name)
""")
md("### 4c.1 Evaluación objetiva de calidad (web vs dataset)")
code(r"""
import cv2
ensure_inline()
if web_imgs:
    rows = []
    for p in web_imgs:
        q = rp.assess_quality(p); q = {"imagen": Path(p).name, **q}; rows.append(q)
    # referencia: una imagen limpia del dataset
    if clean_img is not None:
        qd = rp.assess_quality(clean_img); rows.append({"imagen": "[DATASET] " + clean_img.name, **qd})
    qweb = pd.DataFrame(rows)
    qweb.to_csv(ANALYSIS / "web_ecg_quality.csv", index=False)
    display(qweb[["imagen", "resolucion", "megapixeles", "nitidez_laplaciano",
                  "contraste_std", "ruido_residuo", "inclinacion_deg", "fraccion_tinta"]])

    # Galería de miniaturas
    n = len(web_imgs); cols = 4; rows_n = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows_n, cols, figsize=(15, 3.2 * rows_n))
    for ax, p in zip(np.atleast_1d(axes).ravel(), web_imgs):
        ax.imshow(cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB))
        ax.set_title(Path(p).name[:26], fontsize=8); ax.axis("off")
    for ax in np.atleast_1d(axes).ravel()[n:]: ax.axis("off")
    fig.suptitle("ECG reales de la web: calidades y formatos muy heterogéneos")
    plt.tight_layout(); plt.show()
""")
md(r"""
**Lectura.** Frente al dataset (nitidez ≈ 11 000), las imágenes web van de **~175** (escaneo de 1912,
muy degradado) a ~2 200, con resoluciones de **0.4 a 11 MP**, inclinaciones, y fracciones de tinta
dispares. Es justo la variabilidad del mundo real que el dataset limpio no contiene.

### 4c.2 Pre-procesamiento robusto (documento → enderezado → realce)
Antes de extraer, normalizamos la imagen reutilizando las capas N1–N3 (`robust_preprocess.preprocess`):
**(1)** detectar y recortar el papel, **(2)** enderezar por líneas del cuadriculado (Hough), **(3)**
realzar contraste local (CLAHE) y reducir ruido (filtro bilateral) preservando la traza.
""")
code(r"""
ensure_inline()
# Elegir una imagen retadora (baja nitidez) para ver las etapas del preprocesamiento
if web_imgs:
    challenging = min(web_imgs, key=lambda p: rp.assess_quality(p)["nitidez_laplaciano"])
    _, stages, meta = rp.preprocess(challenging, steps=True)
    keys = [k for k in ["original", "documento", "enderezado", "limpio"] if k in stages]
    fig, axes = plt.subplots(1, len(keys), figsize=(4*len(keys), 4))
    for ax, k in zip(np.atleast_1d(axes), keys):
        ax.imshow(stages[k]); ax.set_title(k); ax.axis("off")
    fig.suptitle(f"Pre-procesamiento robusto — {Path(challenging).name}  "
                 f"(deskew={meta['deskew_angle']}°, recortado={meta['was_cropped']})")
    plt.tight_layout(); plt.show()
""")
md(r"""
### 4c.3 Extractor de traza genérico (layout-agnóstico)
El pipeline físico completo necesita el **layout del dataset** (3×4 + ritmo + pulso de calibración).
Cuando la imagen no lo cumple, usamos un extractor **independiente del layout**: binariza la traza con
**umbral adaptativo** (tolera sombras), y por cada columna toma el **centroide** de los píxeles oscuros
→ señal 1D. Así *se obtiene la señal* de cualquiera de estas imágenes. Medimos la **cobertura** (% de
columnas con traza detectada) como indicador de éxito.
""")
code(r"""
ensure_inline()
if web_imgs:
    rows, traces = [], []
    for p in web_imgs:
        x, v, cov = rp.extract_trace_generic(p, do_preprocess=True)
        rows.append({"imagen": Path(p).name, "muestras": len(v),
                     "cobertura_columnas": round(cov, 3)})
        traces.append((Path(p).name, x, v))
    ext = pd.DataFrame(rows); ext.to_csv(ANALYSIS / "web_ecg_extraction.csv", index=False)
    display(ext)

    n = len(traces); cols = 2; rows_n = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows_n, cols, figsize=(13, 1.7 * rows_n))
    for ax, (name, x, v) in zip(np.atleast_1d(axes).ravel(), traces):
        ax.plot(x, v, lw=0.7, color="crimson"); ax.set_title(name[:30], fontsize=8)
        ax.set_yticks([]); ax.set_xticks([])
    for ax in np.atleast_1d(axes).ravel()[n:]: ax.axis("off")
    fig.suptitle("Señal 1D extraída de cada ECG web con el extractor genérico (layout-agnóstico)")
    plt.tight_layout(); plt.show()
""")
md(r"""
### 4c.4 Alcance honesto: qué funciona y qué no

- ✅ **Evaluación de calidad** y **pre-procesamiento** funcionan sobre todas las imágenes; el
  **extractor genérico** recupera una señal 1D con **cobertura ≈ 95–100 %** en las 8 imágenes web,
  pese a su diversidad (incluido el escaneo de **1912**). *La señal sí se obtiene.*
- ⚠️ El **pipeline físico completo** (mV calibrados + 12 derivaciones + localización por derivación)
  **depende del layout del dataset**. En imágenes con otro layout o sin pulso patrón, la calibración
  cae a *fallback* y la segmentación por derivación no es fiable: produce una señal **sin unidades
  físicas garantizadas**. Es una limitación real, no un fallo del extractor.
- 🔭 **Camino a la robustez total** (trabajo futuro): (a) **escáner de documento** (ML Kit) para
  normalizar la foto; (b) **detección de layout** (nº de filas/columnas, mm/s) para generalizar más
  allá del formato 3×4 del dataset; (c) re-entrenar con **fotos reales rotuladas**.

> En resumen: para imágenes de baja calidad **del mismo layout**, el pre-procesamiento extiende el
> rango operativo del pipeline; para imágenes **de cualquier origen**, el **extractor genérico**
> garantiza obtener al menos la forma de onda, que es la base para análisis posteriores.
""")

# ============================================================ 5. FEATURES
md(r"""
## 5. Ingeniería de características (299 features)

De cada imagen extraemos **299 características** = **23 descriptores × 13 derivaciones** (12 estándar +
tira de ritmo). Se calculan en `build_features.py` reutilizando la misma señal en mV (consistencia
total entre *dataset*, entrenamiento e inferencia). Dos familias:

- **Estadísticas de forma de onda** (siempre calculables): `mean, std, min, max, ptp, rms, median, iqr,
  skew, kurt, energy, mean_abs, zero_cross, n_peaks`.
- **Clínicas** (vía **NeuroKit2** + scipy; Makowski et al., 2021): `hr` (frec. cardíaca), `rr_mean/std`
  (variabilidad), `r_amp, s_amp, t_amp` (amplitudes de ondas), `qrs_amp`, **`st_level`** (desnivel del
  segmento ST, marcador de isquemia/MI), `n_beats`.

Cada feature se calcula **por derivación** (p. ej. `V2_st_level`), lo que permite **localizar**
anomalías (qué derivación es anómala) — esencial para el HITL y para el resaltado en la UI.
""")
code(r"""
feat_cols = [c for c in feat.columns if c not in ("image", "label")]
offset_cols = [c for c in feat_cols if suffix(c) in OFFSET_SUF]
morph_cols  = [c for c in feat_cols if suffix(c) in MORPH_SUF]
print(f"Total features: {len(feat_cols)}")
print(f"  · morfología (forma/amplitud): {len(morph_cols)}")
print(f"  · offset (nivel absoluto):     {len(offset_cols)}")
print(f"  · NaN global: {feat[feat_cols].isna().mean().mean():.3%}")
display(feat[["image", "label", "II_hr", "V2_st_level", "II_r_amp",
              "rhythm_rr_std"]].head())
""")

# ============================================================ 6. EDA
md(r"""
## 6. Análisis exploratorio de las características

Antes de modelar, exploramos si las features **clínicas** muestran diferencias coherentes con la
fisiología esperada (p. ej. desnivel ST elevado en MI).
""")
code(r"""
key_feats = ["V2_st_level", "II_hr", "II_r_amp", "V5_t_amp"]
key_feats = [f for f in key_feats if f in feat.columns]
fig, axes = plt.subplots(1, len(key_feats), figsize=(4*len(key_feats), 3.6))
for ax, f in zip(np.atleast_1d(axes), key_feats):
    sns.boxplot(data=feat, x="label", y=f, order=CLASSES, ax=ax, palette="Set2")
    ax.set_title(f); ax.set_xlabel(""); ax.set_ylabel("")
fig.suptitle("Distribución de features clínicas por clase")
plt.tight_layout(); plt.show()

# Resumen por clase (media) -> CSV de respaldo
summary = feat.groupby("label")[feat_cols].mean().T
summary.to_csv(ANALYSIS / "feature_summary_by_class.csv")
print("Guardado:", (ANALYSIS / "feature_summary_by_class.csv").name,
      "->", summary.shape)
""")
code(r"""
# Proyección PCA 2D: ¿se separan las clases en el espacio de features?
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
Xs = StandardScaler().fit_transform(feat[feat_cols].fillna(feat[feat_cols].median()))
pca = PCA(n_components=2, random_state=RANDOM_STATE)
pc = pca.fit_transform(Xs)
fig, ax = plt.subplots(figsize=(6.2, 5))
for c in CLASSES:
    m = feat["label"].values == c
    ax.scatter(pc[m, 0], pc[m, 1], s=12, alpha=0.6, label=c)
ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.0%})")
ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.0%})")
ax.set_title("PCA del espacio de features (coloreado por clase)")
ax.legend(); plt.tight_layout(); plt.show()
""")

# ============================================================ 7. VALIDEZ / SHORTCUT
md(r"""
## 7. Validez científica: ¿aprende el modelo *atajos* en vez de fisiología?

> **Esta es la sección más importante para defender el proyecto.** Un modelo con exactitud muy alta en
> un dataset de imágenes médicas puede estar explotando **atajos de adquisición** (*shortcut learning*;
> Geirhos et al., 2020) — por ejemplo, que cada clase se haya escaneado/fotografiado en condiciones
> distintas — en lugar de aprender la **patología**. Esto provoca **fallos ocultos** al desplegar en
> datos nuevos (*hidden stratification*; Oakden-Rayner et al., 2020). Lo **medimos**, no lo asumimos.

Diseñamos tres *pruebas de control* progresivas:
1. **Solo-calibración**: ¿los metadatos de adquisición (px/mm, s/px…) predicen la clase? No deberían.
2. **Solo-offset**: ¿el nivel **absoluto** de voltaje (línea base) predice la clase? Es ambiguo
   (parte fisiología ST, parte deriva de línea base por escaneo).
3. **Solo-morfología**: ¿la **forma/amplitud** relativa de las ondas predice la clase? Esto **sí**
   es fisiología genuina y es lo que querríamos que use el modelo.
""")
code(r"""
from scipy.stats import kruskal
# --- Reporte de sesgo de adquisición: calibración por clase + Kruskal-Wallis ---
rows = []
for m in CAL_COLS:
    groups = [scale[scale.label == c][m].dropna() for c in CLASSES]
    try:    H, p = kruskal(*groups)
    except Exception: H, p = np.nan, np.nan
    row = {"metadato": m, "kruskal_p": p}
    for c in CLASSES:
        row[f"mediana_{c}"] = round(scale[scale.label == c][m].median(), 5)
    rows.append(row)
bias = pd.DataFrame(rows)
bias.to_csv(ANALYSIS / "acquisition_bias_report.csv", index=False)
print(f"% imágenes con calibración por fallback (no pulso real): {100*scale['fallback'].mean():.1f}%")
display(bias)
""")
code(r"""
# --- Comparación de modelos por grupo de features (la prueba decisiva) ---
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

y = LabelEncoder().fit(CLASSES).transform(feat["label"])
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
def quick_xgb():
    return XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05,
        subsample=0.8, colsample_bytree=0.8, objective="multi:softprob",
        num_class=4, eval_metric="mlogloss", tree_method="hist",
        random_state=RANDOM_STATE, n_jobs=-1)

scale_cal = scale.set_index("image").reindex(feat["image"])[CAL_COLS].reset_index(drop=True)
experiments = {
    "Solo-calibración":  scale_cal.fillna(scale_cal.median()),
    "Solo-offset":       feat[offset_cols],
    "Solo-morfología":   feat[morph_cols],
    "Todas (299)":       feat[feat_cols],
}
comp = []
for name, X in experiments.items():
    acc = cross_val_score(quick_xgb(), X, y, cv=cv, scoring="accuracy")
    comp.append({"modelo": name, "n_features": X.shape[1],
                 "cv_accuracy": round(acc.mean(), 3), "cv_std": round(acc.std(), 3)})
comp = pd.DataFrame(comp)
comp["vs_azar"] = (comp["cv_accuracy"] - 0.25).round(3)
comp.to_csv(ANALYSIS / "model_comparison.csv", index=False)
display(comp)

fig, ax = plt.subplots(figsize=(7, 3.6))
sns.barplot(data=comp, x="modelo", y="cv_accuracy", ax=ax, palette="rocket")
ax.axhline(0.25, color="red", ls="--", label="azar (0.25)")
for i, r in comp.iterrows():
    ax.text(i, r["cv_accuracy"]+0.01, f"{r['cv_accuracy']:.3f}", ha="center")
ax.set_ylim(0, 1.05); ax.set_ylabel("CV accuracy"); ax.set_xlabel("")
ax.set_title("Prueba de control: ¿de dónde viene la exactitud?")
ax.legend(); plt.tight_layout(); plt.show()
""")
code(r"""
# Interpretación con los valores de ESTA ejecución (no cifras escritas a mano).
acc = dict(zip(comp["modelo"], comp["cv_accuracy"]))
print(f"Solo-calibración: {acc['Solo-calibración']:.3f} (azar = 0.25)")
print(f"Solo-offset:      {acc['Solo-offset']:.3f}")
print(f"Solo-morfología:  {acc['Solo-morfología']:.3f}")
print(f"Todas (299):      {acc['Todas (299)']:.3f}")
print(f"Diferencia todas - morfología: {acc['Todas (299)'] - acc['Solo-morfología']:+.3f}")
""")
md(r"""
**Interpretación de los resultados (defensa).** Las cifras son las que imprime la celda anterior.

- **Solo-calibración, cerca del azar.** Los metadatos de adquisición (px/mm, s/px, pulso) son
  casi **idénticos entre clases** (ver tabla de medianas) y **no** predicen la patología. → El atajo
  **no** está en cómo se calibró/escaneó la imagen.
- **Solo-morfología, cerca del modelo completo.** La **forma y amplitud** de las ondas
  —fisiología genuina— **basta** para clasificar. → Existe **señal diagnóstica real**.
- **Solo-offset, alto pero prescindible.** El nivel absoluto de voltaje aporta, pero es
  **ambiguo** (mezcla desnivel ST real con deriva de línea base). Como la morfología ya alcanza
  casi el máximo, **no hace falta** depender de él.

> **Decisión de modelado derivada:** preferimos el **modelo de morfología** como configuración de
> producción (igual de exacto, más robusto frente a artefactos de adquisición). Esto convierte una
> *amenaza a la validez* en una **decisión de ingeniería trazable y defendible**.
""")

# ============================================================ 7b. DESFASE
md(r"""
## 7b. Desfase entre entrenamiento y servicio (hallazgo de septiembre)

> **El defecto más grave del módulo no producía ningún mensaje de error.** El modelo guardado en junio
> se entrenó con características calculadas por el código de junio. En producción, `predict.py`
> recalcula las características con el código **actual**, que había cambiado (capas de filas,
> calibración). El modelo recibía números distintos a los que vio al entrenar.

`compare_features.py` evalúa un modelo sobre el mismo *holdout* que `train_model.py` usando dos juegos de
características: las de entrenamiento y las del pipeline actual. La celda siguiente lo reproduce con el
modelo de junio (respaldado en `outputs/model_2026-06_respaldo/`) y con el modelo 1.1.0 desplegado.
""")
code(r"""
import joblib
from compare_features import holdout_images, evaluate
OLD_DIR = AI_DIR / "outputs" / "model_2026-06_respaldo"
cur_feats = MODEL_DIR / "features.csv"
rows_gap = []
def flat(tag, r):
    return {"modelo y características": tag, "n": r["n"], "exactitud": round(r["accuracy"], 3),
            **{f"recall_{k}": v for k, v in r["recall"].items()}}
if (OLD_DIR / "model.pkl").exists() and (OLD_DIR / "features.csv").exists():
    old = joblib.load(OLD_DIR / "model.pkl")
    imgs = holdout_images(OLD_DIR / "features.csv")
    for tag, fpath in [("junio + características de junio", OLD_DIR / "features.csv"),
                       ("junio + características actuales (lo que pasaba en producción)", cur_feats)]:
        r = evaluate(old, fpath, imgs); rows_gap.append(flat(tag, r))
new = joblib.load(MODEL_DIR / "model.pkl")
r = evaluate(new, cur_feats, holdout_images(cur_feats))
rows_gap.append(flat("1.1.0 + características actuales (desplegado)", r))
gapdf = pd.DataFrame(rows_gap)
gapdf.to_csv(ANALYSIS / "train_serve_skew.csv", index=False)
display(gapdf)
""")
md(r"""
**Lectura.** Con sus propias características, el modelo de junio clasificaba bien; con las del código
actual perdía exactitud y, sobre todo, **sensibilidad para infarto**: parte de los MI pasaban como otra
clase sin que nada lo advirtiera. El modelo **1.1.0** se reentrenó con el código actual y recupera la
sensibilidad. Desde entonces, **cualquier cambio en la extracción obliga a reentrenar**, y
`compare_features.py` se corre antes de desplegar.
""")

# ============================================================ 8. MODELADO
md(r"""
## 8. Modelado: particiones reproducibles + XGBoost

Generamos particiones **estratificadas y reproducibles** (semilla fija) `train / val / test` y las
guardamos como CSV (`outputs/model/analysis/splits/`) para que cualquier evaluación sea **auditable**.
Entrenamos **XGBoost** —robusto, maneja NaN de forma nativa, rápido en CPU (RNF-05) e
**interpretable** vía importancia y SHAP— en dos configuraciones: **completa (299)** y **morfología**.
""")
code(r"""
from sklearn.model_selection import train_test_split
idx = np.arange(len(feat))
tr, te = train_test_split(idx, test_size=0.20, stratify=y, random_state=RANDOM_STATE)
tr, va = train_test_split(tr, test_size=0.20, stratify=y[tr], random_state=RANDOM_STATE)
for name, ix in [("train", tr), ("val", va), ("test", te)]:
    feat.iloc[ix][["image", "label"]].to_csv(SPLITS / f"{name}.csv", index=False)
print(f"Particiones -> train={len(tr)}  val={len(va)}  test={len(te)}")
print("Estratificación (test):", feat.iloc[te]["label"].value_counts().reindex(CLASSES).to_dict())
""")
code(r"""
from sklearn.metrics import (accuracy_score, f1_score, classification_report,
                             confusion_matrix, roc_auc_score, recall_score)
from sklearn.utils.class_weight import compute_sample_weight
def train_eval(feature_cols, tag, class_weight=None):
    Xtr, Xte = feat.iloc[tr][feature_cols], feat.iloc[te][feature_cols]
    ytr, yte = y[tr], y[te]
    sw = compute_sample_weight(class_weight, ytr) if class_weight else None
    cvacc = cross_val_score(quick_xgb(), Xtr, ytr, cv=cv, scoring="accuracy")
    cvf1  = cross_val_score(quick_xgb(), Xtr, ytr, cv=cv, scoring="f1_macro")
    model = quick_xgb().fit(Xtr, ytr, sample_weight=sw)
    yp = model.predict(Xte); pr = model.predict_proba(Xte)
    out = {"tag": tag, "n_features": len(feature_cols),
           "cv_acc": cvacc.mean(), "cv_acc_std": cvacc.std(),
           "cv_f1": cvf1.mean(),
           "test_acc": accuracy_score(yte, yp),
           "test_f1": f1_score(yte, yp, average="macro"),
           "test_recall_macro": recall_score(yte, yp, average="macro"),
           "test_auc": roc_auc_score(yte, pr, multi_class="ovr", average="macro")}
    return model, out, (yte, yp, pr)

m_full,  r_full,  _      = train_eval(feat_cols,  "completa (299)")
m_bal,   r_bal,   _      = train_eval(feat_cols,  "completa (299) + balanced (= 1.1.0)",
                                      class_weight="balanced")
m_morph, r_morph, _      = train_eval(morph_cols, "morfología")
# Configuración de PRODUCCIÓN: morfología + pesos sensibles al costo (recall-aware, ADR-005)
m_prod,  r_prod,  ev_m   = train_eval(morph_cols, "morfología + balanced (recomendada)",
                                      class_weight="balanced")
res = pd.DataFrame([r_full, r_bal, r_morph, r_prod]).round(3)
res.to_csv(ANALYSIS / "model_configs_metrics.csv", index=False)
display(res)
""")

md(r"""
**Modelo desplegado vs configuración recomendada.** El modelo **1.1.0** que corre en producción se
entrenó con `train_model.py --class-weight balanced` sobre las **299** características. El análisis de
la Sección 7 recomienda la configuración de **morfología** (sin las características de *offset*), igual
de exacta y más robusta. `train_model.py` todavía no tiene una opción para excluir el offset; adoptar la
recomendación exige agregarla, reentrenar y redesplegar. Es una **decisión abierta** del proyecto.

Métricas registradas por `train_model.py` para el modelo desplegado (`outputs/model/metrics.json`):
""")
code(r"""
mj = json.loads((MODEL_DIR / "metrics.json").read_text(encoding="utf-8"))
print(f"Versión: {mj['model_version']} · muestras: {mj['n_samples']} · características: {mj['n_features']}"
      f" · class_weight: {mj['class_weight']}")
print(f"CV ({mj['cv']['folds']} folds): exactitud {mj['cv']['accuracy_mean']:.3f} ± {mj['cv']['accuracy_std']:.3f}"
      f" · F1 macro {mj['cv']['f1_macro_mean']:.3f}")
h = mj["holdout"]
print(f"Holdout ({int(h['test_size']*100)} %): exactitud {h['accuracy']:.3f} · F1 macro {h['f1_macro']:.3f}"
      f" · ROC-AUC {h['roc_auc_ovr']:.4f}")
display(pd.Series(h["recall_per_class"], name="recall por clase").round(3).to_frame())
""")

# ============================================================ 9. EVALUACION
md(r"""
## 9. Evaluación del modelo (configuración de morfología, sobre *test* retenido)

Reportamos sobre la partición **test** que el modelo **no** vio. Métricas: matriz de confusión,
*precision/recall/F1* por clase y ROC-AUC (one-vs-rest).
""")
code(r"""
yte, yp, pr = ev_m
le_names = CLASSES
print(classification_report(yte, yp, target_names=le_names, zero_division=0))
cm = confusion_matrix(yte, yp)

fig, axes = plt.subplots(1, 2, figsize=(12, 4.4))
# Matriz de confusión
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=le_names,
            yticklabels=le_names, ax=axes[0])
axes[0].set_xlabel("Predicción"); axes[0].set_ylabel("Real")
axes[0].set_title("Matriz de confusión (test, acc=%.3f)" % (yp == yte).mean())
# Curvas ROC OvR
from sklearn.preprocessing import label_binarize
from sklearn.metrics import roc_curve, auc
Yb = label_binarize(yte, classes=[0,1,2,3])
for i, c in enumerate(le_names):
    fpr, tpr, _ = roc_curve(Yb[:, i], pr[:, i]); axes[1].plot(fpr, tpr,
        label=f"{c} (AUC={auc(fpr,tpr):.2f})")
axes[1].plot([0,1],[0,1],"k--",lw=0.8); axes[1].set_xlabel("FPR"); axes[1].set_ylabel("TPR")
axes[1].set_title("ROC one-vs-rest"); axes[1].legend()
plt.tight_layout(); plt.show()
""")

# ============================================================ 9b. EVALUACION GRANDE
md(r"""
## 9b. Evaluación robusta a gran escala (validación cruzada repetida)

Una sola partición *test* puede ser optimista o pesimista por azar. Para una estimación **fiable** y
con **incertidumbre**, repetimos validación cruzada estratificada **5 folds × 5 repeticiones = 25
evaluaciones** y reportamos el **recall (sensibilidad) por clase con intervalo de confianza al 95 %**.
Esto es lo que sostiene las afirmaciones de desempeño del modelo.
""")
code(r"""
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.metrics import recall_score
Xm = feat[morph_cols]
rcv = RepeatedStratifiedKFold(n_splits=5, n_repeats=5, random_state=RANDOM_STATE)
rec_runs = {c: [] for c in CLASSES}; acc_runs = []
for tr_i, te_i in rcv.split(Xm, y):
    sw = compute_sample_weight("balanced", y[tr_i])
    mdl = quick_xgb().fit(Xm.iloc[tr_i], y[tr_i], sample_weight=sw)
    yp_i = mdl.predict(Xm.iloc[te_i])
    acc_runs.append((yp_i == y[te_i]).mean())
    r = recall_score(y[te_i], yp_i, average=None, labels=range(4), zero_division=0)
    for k, c in enumerate(CLASSES): rec_runs[c].append(r[k])

def ci95(a):
    a = np.array(a); m = a.mean(); h = 1.96 * a.std(ddof=1) / np.sqrt(len(a))
    return m, h
rows = []
for c in CLASSES:
    m, h = ci95(rec_runs[c])
    rows.append({"clase": c, "recall_medio": round(m, 3), "IC95_±": round(h, 3),
                 "min": round(min(rec_runs[c]), 3)})
rec_df = pd.DataFrame(rows); rec_df.to_csv(ANALYSIS / "recall_repeated_cv.csv", index=False)
am, ah = ci95(acc_runs)
print(f"Accuracy global (25 corridas): {am:.3f} ± {ah:.3f}")
display(rec_df)

fig, ax = plt.subplots(figsize=(7, 3.8))
ax.bar(rec_df["clase"], rec_df["recall_medio"],
       yerr=rec_df["IC95_±"], capsize=6,
       color=["#d62728" if c == "MI" else "#4c72b0" for c in rec_df["clase"]])
ax.set_ylim(0.7, 1.02); ax.set_ylabel("Recall (sensibilidad)")
ax.set_title("Recall por clase con IC95% (CV repetida 5×5) — MI resaltado")
for i, r in rec_df.iterrows():
    ax.text(i, r["recall_medio"]+r["IC95_±"]+0.005, f"{r['recall_medio']:.3f}", ha="center")
plt.tight_layout(); plt.show()
""")

# ============================================================ 9c. RECALL CLINICO
md(r"""
## 9c. Prioridad clínica: por qué optimizamos **recall (sensibilidad)**

> **Decisión de diseño con respaldo en investigación.** En una herramienta de **tamizaje** médico, no
> todos los errores cuestan igual. Un **falso negativo** —decir "Normal" a quien sí tiene un infarto—
> puede ser **mortal**; un **falso positivo** —mandar a revisión a un sano— solo cuesta una segunda
> mirada del médico. Por eso en medicina se prioriza el **recall**, que es exactamente la
> **sensibilidad**: la fracción de enfermos que el modelo **sí** detecta.

La literatura de *machine learning* clínico es consistente en esto. La revisión de **Araf, Idri y
Chairi (2024)** sobre *cost-sensitive learning* (CSL) en datos médicos desbalanceados concluye que,
cuando los errores tienen **costos asimétricos**, los métodos **sensibles al costo** (pesos de clase)
y el **ajuste de umbral** (*threshold moving*) son el enfoque dominante y recomendado. Nuestro diseño
**HITL** encaja de forma natural: como el médico revisa cada predicción, el sistema puede permitirse
**más falsos positivos** a cambio de **no perder ningún infarto** (ver `ADR-005`).

**Medidas implementadas:**
1. **Métrica de gobierno = recall por clase** (no solo accuracy), reportado con IC95% (Sección 9b).
2. **Pesos sensibles al costo** (`class_weight="balanced"`) en la configuración de producción.
3. **Ajuste de umbral para MI**: bajamos el umbral de decisión de MI para **garantizar sensibilidad
   ≈ 1.0**, cuantificando el precio en precisión. Lo mostramos a continuación.
""")
code(r"""
from sklearn.model_selection import cross_val_predict
from sklearn.metrics import precision_score
# Probabilidades out-of-fold para MI (sin fuga), config de producción
proba_oof = cross_val_predict(quick_xgb(), Xm, y, cv=5, method="predict_proba", n_jobs=1)
mi = CLASSES.index("MI"); true_mi = (y == mi).astype(int)
rows = []
for thr in [0.50, 0.40, 0.30, 0.20, 0.10]:
    pred = (proba_oof[:, mi] >= thr).astype(int)
    rows.append({"umbral_MI": thr,
                 "recall_MI (sensibilidad)": round(recall_score(true_mi, pred), 3),
                 "precision_MI": round(precision_score(true_mi, pred, zero_division=0), 3),
                 "falsos_positivos": int(((pred == 1) & (true_mi == 0)).sum())})
thr_df = pd.DataFrame(rows); thr_df.to_csv(ANALYSIS / "mi_threshold_tuning.csv", index=False)
display(thr_df)
print("Interpretación: al bajar el umbral, la sensibilidad de MI se mantiene/garantiza alta;\n"
      "el costo es más falsos positivos, que el médico filtra (HITL). Clínicamente, preferible\n"
      "a perder un infarto (falso negativo).")
""")

# ============================================================ 10. SHAP
md(r"""
## 10. Interpretabilidad (SHAP)

Para que el pre-diagnóstico sea **defendible y auditable** (clave en HITL y en cumplimiento), usamos
**SHAP** (Lundberg & Lee, 2017): atribuye a cada feature su contribución a la predicción. Esperamos que
las features más influyentes sean **clínicamente plausibles** (desnivel ST, amplitudes, ritmo).
""")
code(r"""
try:
    import shap
    sub = feat.iloc[te][morph_cols]
    sub = sub.sample(min(150, len(sub)), random_state=RANDOM_STATE)
    explainer = shap.TreeExplainer(m_prod)
    sv = explainer.shap_values(sub)
    shap.summary_plot(sv, sub, plot_type="bar", class_names=CLASSES,
                      max_display=15, show=False)
    plt.title("Importancia global de features (SHAP)"); plt.tight_layout(); plt.show()
    # Importancia tabular de respaldo
    imp = (pd.Series(m_prod.feature_importances_, index=morph_cols)
           .sort_values(ascending=False))
    imp.to_csv(ANALYSIS / "feature_importance_morphology.csv", header=["gain"])
    print("Top 10 features (gain):"); print(imp.head(10).to_string())
except Exception as e:
    print("SHAP no disponible:", e)
""")

# ============================================================ 11. LITERATURA
md(r"""
## 11. Comparación con la literatura
""")
code(r"""
lit = pd.DataFrame([
    {"trabajo": "Khan & Hussain (2021) — CNN", "enfoque": "CNN sobre píxeles",
     "interpretable": "No", "accuracy_aprox": ">0.90", "fuente": "Data in Brief"},
    {"trabajo": "CardioDetect — XGBoost (completa)", "enfoque": "Señal física + features clínicas",
     "interpretable": "Sí", "accuracy_aprox": f"{r_full['cv_acc']:.3f}", "fuente": "este trabajo"},
    {"trabajo": "CardioDetect — XGBoost (morfología)", "enfoque": "Señal física, features robustas",
     "interpretable": "Sí", "accuracy_aprox": f"{r_morph['cv_acc']:.3f}", "fuente": "este trabajo"},
])
lit.to_csv(ANALYSIS / "literature_comparison.csv", index=False)
display(lit)
print("Nota: las cifras de CNN se reportan en su publicación; no se reentrenaron aquí.\n"
      "La comparación es de contexto, no un benchmark pareado (distinta partición/protocolo).")
""")

# ============================================================ 11b. COMPARACION DE MODELOS ML
md(r"""
## 11b. Comparación de modelos de ML (¿por qué XGBoost?)

La elección del clasificador no fue arbitraria: comparamos **6 familias de modelos** sobre las mismas
features de morfología y la misma validación cruzada, midiendo no solo la **exactitud**, sino también
el **costo de cómputo** (tiempo de entrenamiento, **latencia de inferencia** y **tamaño del modelo**),
que es decisivo para servir en CPU < 5 s (RNF-05).
""")
code(r"""
import time, pickle
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import cross_val_score
from sklearn.metrics import recall_score

Xc = feat[morph_cols]; yc = y
# Modelos no-arbóreos necesitan imputación + escalado; XGBoost/RF no.
def piped(est): return make_pipeline(SimpleImputer(strategy="median"),
                                     StandardScaler(), est)
candidates = {
    "XGBoost":             quick_xgb(),
    "Random Forest":       make_pipeline(SimpleImputer(strategy="median"),
                              RandomForestClassifier(n_estimators=300, random_state=RANDOM_STATE, n_jobs=-1)),
    "Regresión Logística": piped(LogisticRegression(max_iter=1000)),
    "SVM (RBF)":           piped(SVC(probability=False, random_state=RANDOM_STATE)),
    "MLP (red pequeña)":   piped(MLPClassifier(hidden_layer_sizes=(64, 32), max_iter=400,
                                               random_state=RANDOM_STATE)),
    "k-NN":                piped(KNeighborsClassifier(n_neighbors=7)),
}
rows = []
for name, est in candidates.items():
    accs = cross_val_score(est, Xc, yc, cv=cv, scoring="accuracy")
    f1s  = cross_val_score(est, Xc, yc, cv=cv, scoring="f1_macro")
    t0 = time.perf_counter(); est.fit(Xc, yc); fit_ms = (time.perf_counter()-t0)*1000
    t0 = time.perf_counter(); _ = est.predict(Xc.iloc[:200]); inf_us = (time.perf_counter()-t0)/200*1e6
    size_kb = len(pickle.dumps(est)) / 1024
    rows.append({"modelo": name, "cv_accuracy": round(accs.mean(), 3),
                 "cv_acc_std": round(accs.std(), 3), "cv_f1_macro": round(f1s.mean(), 3),
                 "fit_ms": round(fit_ms, 0), "inferencia_us/muestra": round(inf_us, 1),
                 "tamaño_KB": round(size_kb, 1)})
mlcmp = pd.DataFrame(rows).sort_values("cv_accuracy", ascending=False).reset_index(drop=True)
mlcmp.to_csv(ANALYSIS / "model_ml_comparison.csv", index=False)
display(mlcmp)
""")
code(r"""
ensure_inline()
fig, axes = plt.subplots(1, 2, figsize=(13, 4.2))
order = mlcmp.sort_values("cv_accuracy")
axes[0].barh(order["modelo"], order["cv_accuracy"],
             xerr=order["cv_acc_std"], color="#4c72b0", capsize=3)
axes[0].set_xlim(0.6, 1.0); axes[0].set_xlabel("CV accuracy"); axes[0].set_title("Exactitud por modelo")
for i, r in order.reset_index().iterrows():
    axes[0].text(r["cv_accuracy"]+0.005, i, f"{r['cv_accuracy']:.3f}", va="center", fontsize=8)
# Exactitud vs latencia de inferencia (coste de cómputo)
axes[1].scatter(mlcmp["inferencia_us/muestra"], mlcmp["cv_accuracy"], s=60, color="crimson")
for _, r in mlcmp.iterrows():
    axes[1].annotate(r["modelo"], (r["inferencia_us/muestra"], r["cv_accuracy"]),
                     fontsize=8, xytext=(5, 3), textcoords="offset points")
axes[1].set_xscale("log"); axes[1].set_xlabel("inferencia µs/muestra (log)")
axes[1].set_ylabel("CV accuracy"); axes[1].set_title("Exactitud vs costo de inferencia")
plt.tight_layout(); plt.show()
""")
md(r"""
**Por qué XGBoost.** Queda en el **mejor grupo de exactitud** y combina ventajas decisivas para este
proyecto: maneja **valores faltantes de forma nativa** (no requiere imputar), es **rápido en CPU**
(inferencia en microsegundos, modelo de pocos KB/MB), es **robusto con pocos datos** y es
**interpretable** vía importancia/SHAP — todo alineado con HITL y el RNF-05. Modelos lineales/k-NN son
más simples pero pierden exactitud; SVM/MLP compiten en exactitud pero exigen escalado y son menos
transparentes. Ver [[ADR-001-clasificador-xgboost]].
""")

# ============================================================ 11c. ML vs DEEP LEARNING
md(r"""
## 11c. ¿Por qué ML clásico y **no** Deep Learning? (consumo de procesamiento)

Un camino alternativo sería una **CNN sobre los píxeles** de la imagen. Lo descartamos como enfoque
principal por **datos, interpretabilidad y, sobre todo, costo de procesamiento**:

| Criterio | **CardioDetect (XGBoost + features)** | CNN de imagen (típica) |
|---|---|---|
| Datos necesarios | Funciona con ~**900** ejemplos | Suele requerir **decenas de miles** |
| Parámetros / tamaño | **miles** / pocos **KB–MB** | **millones** / **decenas–cientos de MB** |
| Hardware de inferencia | **CPU**, sin GPU | GPU recomendada para baja latencia |
| Latencia | **ms** (cumple RNF-05 < 5 s) | mayor en CPU |
| Interpretabilidad | **Alta** (SHAP, features clínicas) | Baja (caja negra) |
| Costo en la nube | **Container Apps scale-to-zero** (CPU) | Instancias con GPU (caras) |

Medimos el costo **real** de nuestro modelo de producción:
""")
code(r"""
import pickle, time, joblib
mp = MODEL_DIR / "model.pkl"
if mp.exists():
    bundle = joblib.load(mp); model = bundle["model"]
    cols_prod = bundle["feature_columns"]
    size_mb = mp.stat().st_size / 1e6
    Xp = feat[cols_prod].iloc[:300]
    # warm-up + medición de latencia por muestra
    _ = model.predict(Xp.iloc[:5])
    t0 = time.perf_counter(); _ = model.predict(Xp); per = (time.perf_counter()-t0)/len(Xp)*1000
    n_params = int(getattr(model, "n_estimators", 0))
    print(f"Modelo de producción (XGBoost):")
    print(f"  • Tamaño en disco:           {size_mb:.2f} MB")
    print(f"  • Nº de árboles:             {n_params}")
    print(f"  • Latencia clasificador:     {per:.3f} ms/muestra (CPU, sin GPU)")
    print(f"  • Inferencia extremo-a-extremo (imagen→clase): ~0.3–0.9 s en CPU (ver Sección 12)")
    print(f"\nUna CNN de imagen comparable tendría millones de parámetros y decenas–cientos de MB,")
    print(f"con GPU recomendada: ~10²–10³× más cómputo para una ganancia no garantizada en este dataset.")
else:
    print("No hay model.pkl; corre train_model.py.")
""")
md(r"""
**Conclusión.** Para este problema (dataset pequeño, features clínicas con sentido fisiológico,
despliegue en CPU y exigencia de explicabilidad clínica), el **ML clásico es la opción correcta**:
igual o mejor exactitud que las CNN publicadas sobre este dataset, con **una fracción del cómputo,
energía y costo** y con **interpretabilidad**. El *deep learning* queda como **trabajo futuro
condicionado** —una **CNN 1D sobre la señal ya digitalizada** (no sobre la imagen), solo si un dataset
grande de fotos reales lo justifica— preservando el bajo costo. Detalle en la tesina:
`ml-vs-deep-learning` y `ADR-001`.
""")

# ============================================================ 12. SERVICIO
md(r"""
## 12. Servicio de inferencia y contrato `/predict`

El modelo se sirve como microservicio **FastAPI** (`serve.py`) que consume el backend Node.js/Express
del proyecto. Corre en **Azure Container Apps** (`ca-cardio-ia`, región México Central), sin entrada
desde internet: sólo el backend lo alcanza por la red interna y debe enviar `X-Service-Key`. El backend
espera como máximo 20 s (`IA_TIMEOUT_MS`); si no hay respuesta, el estudio queda como no procesado.
`/predict` acepta además un `layout` opcional con la distribución de derivaciones que corrigió el médico. El
núcleo `predict.py::EcgPredictor` reutiliza **exactamente** la misma ruta señal→features que el
entrenamiento, garantizando consistencia. Devuelve el **contrato** acordado (clase, confianza por
clase, anomalías localizadas por z-score, calibración y latencia). Demostración end-to-end:
""")
code(r"""
try:
    from predict import EcgPredictor
    if (MODEL_DIR / "model.pkl").exists() and demo_img is not None:
        pred = EcgPredictor(model_path=MODEL_DIR / "model.pkl",
                            baseline_path=MODEL_DIR / "baseline.json")
        out = pred.predict(demo_img)
        out["anomalies"] = out["anomalies"][:3]  # recortar para mostrar
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print("Falta model.pkl o imagen de muestra; corre train_model.py primero.")
except Exception as e:
    print("Demo de inferencia no ejecutada:", e)
""")

# ============================================================ 13. LIMITACIONES
md(r"""
## 13. Limitaciones, amenazas a la validez y trabajo futuro

**Limitaciones reconocidas (honestas).**
- **Origen único del dataset.** Todo proviene de Khan & Hussain (un parque de equipos / un protocolo).
  Aunque la Sección 7 muestra que el atajo **no** está en la calibración y que la **morfología** porta
  la señal, **no podemos descartar** sesgos sutiles de origen sin **validación externa**.
- **Tiras cortas (~3 s/derivación).** Limita métricas de variabilidad (HRV) de largo plazo.
- **Digitalización dependiente de calidad de imagen.** Fotos reales de celular (perspectiva, sombras,
  arrugas) son más difíciles que los escaneos del dataset → riesgo **R-05**.
- **Fotos reales de celular.** La capa 2 resolvió las fotos de pantalla simuladas (34 de 40), pero en
  fotos reales de papel la calibración todavía falla cuando el pulso patrón se confunde con el borde de
  la hoja; el servicio responde 422 en lugar de inventar una predicción.
- **Modelo desplegado vs recomendado.** El modelo 1.1.0 usa las 299 características; este notebook
  recomienda la configuración de morfología (Sección 8). La decisión sigue abierta.
- **No es dispositivo médico certificado.** Uso académico y de asistencia bajo HITL.

**Trabajo futuro (ruta de validación, ya trazada).**
1. **Validación externa con PTB-XL** (Wagner et al., 2020): contrastar las features clínicas extraídas
   contra señal cruda de referencia para confirmar su validez independientemente del origen.
2. **Fotos reales de celular** + el **escáner de documento** (ML Kit) para cerrar el *gap* de
   despliegue (R-05).
3. **Calibración de probabilidades** (Platt/isotónica) para que la "confianza" sea fiable en HITL.
4. **Modelo de producción = configuración de morfología** (más robusta), con monitoreo de *drift*.
""")

# ============================================================ 14. REPRODUCIBILIDAD
md("## 14. Reproducibilidad y entorno")
code(r"""
import sklearn, xgboost, scipy
try: import neurokit2 as _nk; nkv=_nk.__version__
except Exception: nkv="n/d"
print("Python      :", platform.python_version())
print("numpy       :", np.__version__)
print("pandas      :", pd.__version__)
print("scikit-learn:", sklearn.__version__)
print("xgboost     :", xgboost.__version__)
print("scipy       :", scipy.__version__)
print("neurokit2   :", nkv)
print("\nArtefactos de análisis generados en:", ANALYSIS)
for p in sorted(ANALYSIS.rglob("*.csv")):
    print("  -", p.relative_to(MODEL_DIR))
""")
md(r"""
### Cómo reproducir todo el pipeline (CLI)
```bash
# 0) (opcional) Descargar ECG de baja calidad de la web para el Cap. 4c
python download_web_ecg.py
# 1) Señal física desde imágenes (dataset Khan & Hussain)
python build_ecg_dataset.py --dataset "ecg data new version" --output-dir outputs/dataset_v4
# 2) Matriz de features (299) + baseline para z-score
python build_features.py
# 3) Entrenar y evaluar el modelo (gate de accuracy opcional)
python train_model.py --class-weight balanced --min-accuracy 0.85 --shap
# 3b) Comprobar que no hay desfase entre entrenamiento y servicio
python compare_features.py --model outputs/model/model.pkl --train-features outputs/model/features.csv --current-features outputs/model/features.csv
# 4) Servir el contrato /predict
uvicorn serve:app --host 0.0.0.0 --port 8000
# 5) Regenerar este notebook con salidas embebidas
python build_notebook.py
python -m nbconvert --to notebook --execute --inplace \
    --ExecutePreprocessor.kernel_name=cardiodetect-venv \
    notebooks/CardioDetect_Modelo_IA.ipynb
```
""")

# ============================================================ REFERENCIAS
md(r"""
## Referencias (APA 7)

- Araf, I., Idri, A., & Chairi, I. (2024). Cost-sensitive learning for imbalanced medical data: a
  review. *Artificial Intelligence Review, 57*, 80. https://doi.org/10.1007/s10462-023-10652-8
- Chen, T., & Guestrin, C. (2016). *XGBoost: A scalable tree boosting system.* En **Proceedings of the
  22nd ACM SIGKDD** (pp. 785–794). https://doi.org/10.1145/2939672.2939785
- Cook, D. A., Oh, S.-Y., & Pusic, M. V. (2020). Accuracy of physicians' electrocardiogram
  interpretations: A systematic review and meta-analysis. *JAMA Internal Medicine, 180*(11), 1461–1471.
- Geirhos, R., Jacobsen, J.-H., Michaelis, C., Zemel, R., Brendel, W., Bethge, M., & Wichmann, F. A.
  (2020). Shortcut learning in deep neural networks. *Nature Machine Intelligence, 2*(11), 665–673.
- Khan, A. H., Hussain, M., & Malik, M. K. (2021). ECG images dataset of cardiac and COVID-19 patients.
  *Data in Brief, 34*, 106762. https://doi.org/10.1016/j.dib.2021.106762
- Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. En
  **Advances in Neural Information Processing Systems 30** (NeurIPS).
- Makowski, D., Pham, T., Lau, Z. J., Brammer, J. C., Lespinasse, F., Pham, H., Schölzel, C., & Chen,
  S. H. A. (2021). NeuroKit2: A Python toolbox for neurophysiological signal processing.
  *Behavior Research Methods, 53*(4), 1689–1696.
- Oakden-Rayner, L., Dunnmon, J., Carneiro, G., & Ré, C. (2020). Hidden stratification causes clinically
  meaningful failures in medical imaging. En **Proceedings of the ACM CHIL** (pp. 151–159).
- Reyna, M. A., et al. (2024). Digitization and classification of ECG images: The George B. Moody
  PhysioNet Challenge 2024. *Computing in Cardiology.*
- Wagner, P., Strodthoff, N., Bousseljot, R.-D., Kreiseler, D., Lunze, F. I., Samek, W., & Schaeffter,
  T. (2020). PTB-XL, a large publicly available electrocardiography dataset. *Scientific Data, 7*, 154.
- World Health Organization. (2021). *Cardiovascular diseases (CVDs).* WHO.

> *Nota:* las listas completas de coautores de Reyna et al. (2024) deben completarse antes de la entrega
> final de la memoria (pendiente ya registrado en la tesina).
""")

# ============================================================ ESCRIBIR
nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {"display_name": "CardioDetect (.venv)",
                   "language": "python", "name": "cardiodetect-venv"},
    "language_info": {"name": "python"},
}
out = Path("notebooks"); out.mkdir(exist_ok=True)
path = out / "CardioDetect_Modelo_IA.ipynb"
nbf.write(nb, path)
print(f"Notebook generado: {path}  ({len(cells)} celdas)")
