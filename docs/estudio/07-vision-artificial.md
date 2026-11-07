# CardioDetect: módulo de visión artificial

> **Nivel 2 de 3: ingeniería.** Este es el documento técnico del tema. El mismo tema está explicado para cualquier persona, con analogías, en `docs/niveles/basico/16-vision-artificial.md`, y analizado para maestría y doctorado en `docs/niveles/posgrado/16-vision-artificial.md`. **Estado al 6 de noviembre de 2026:** el lector del 24 de septiembre sigue en servicio sin cambios.

Documento técnico del lector de fotografías de electrocardiogramas, `ai/ecg_photo.py`, al 5 de
octubre de 2026. Es el código que convierte la foto de una hoja impresa en doce señales en milivoltios
y segundos, y el que encuentra el **pulso de calibración** con el que se mide el voltaje. Está
desplegado en Azure dentro del servicio de IA (`cardio-ia:v4`, modelo 1.2.0) desde el 24 de septiembre.

El documento explica cada etapa con las funciones que la implementan, las librerías que usa, los
fragmentos de código que deciden y las cifras medidas al correr el lector sobre imágenes reales. La
sección 9, la más larga, trata el pulso de calibración. El 7 de octubre se amplió la sección 2 con las
clases y cada una de las funciones del lector, para qué se usa y qué librería aprovecha. El documento 01 (módulo de IA) cubre lo que
pasa después: mediciones, características, XGBoost y evaluación.

| Pregunta | Respuesta corta |
|---|---|
| ¿Dónde está? | `ai/ecg_photo.py`, 1 563 líneas y 41 funciones y métodos; lo llama `ai/predict.py` |
| ¿Con qué? | OpenCV 4.13, NumPy 2.4.4 y SciPy 1.17.1; sin redes neuronales |
| ¿Qué recibe? | Una foto RGB de cualquier tamaño; trabaja a 2 000 px de lado mayor |
| ¿Qué formatos lee? | 3 × 4 con 0 a 3 tiras de ritmo y 6 × 2 con 0 a 2 |
| ¿Cómo mide el voltaje? | Con el pulso de calibración, buscado a 10, 5, 20 y 2.5 mm/mV |
| ¿Qué entrega? | 12 derivaciones y las tiras de ritmo en mV contra s; 500 muestras por derivación al modelo |
| ¿Cuánto tarda? | 3.1 s de media por foto en la PC de desarrollo; la cuadrícula es la etapa más cara |
| ¿Cuándo se niega? | Sin papel milimétrico, sin filas, filas cortadas, formato dudoso o derivaciones incompletas |
| ¿Cómo se probó? | 23 pruebas de `tests/test_photo.py` (cobertura del módulo: 95 %), 120 hojas sintéticas y 20 fotos reales |

## Contenido

1. Qué hace el módulo y dónde vive
2. Librerías, clases y funciones
3. El recorrido completo
4. Imagen de trabajo
5. La cuadrícula, por autocorrelación
6. Enderezar la hoja y medir la escala
7. La tinta del trazo
8. Las filas de trazo y el algoritmo de Viterbi
9. El pulso de calibración
10. El formato de la hoja
11. Inicio, fin y escala del tiempo
12. Voltaje y corte en derivaciones
13. Cuándo se niega a leer
14. Distribución manual
15. Imágenes del procesamiento
16. Cómo se probó
17. El lector anterior y por qué se reemplazó
18. Limitaciones y mejoras posibles
19. Referencias

---

## 1. Qué hace el módulo y dónde vive

Un electrocardiógrafo imprime sobre papel milimétrico: líneas finas cada 1 mm y gruesas cada 5 mm. A la
velocidad estándar de 25 mm/s y la ganancia de 10 mm/mV, 1 mm horizontal son 40 ms y 1 mm vertical son
0.1 mV. El papel es la regla con la que se mide todo, y el lector se guía por él: lo busca, endereza
la hoja según sus líneas, mide cuántos píxeles ocupa un milímetro, sigue cada fila de trazo y usa el
pulso de calibración para saber cuántos milímetros mide un milivoltio en esa hoja.

| Archivo | Papel |
|---|---|
| `ai/ecg_photo.py` | El lector: cuadrícula, tinta, filas, pulso, formato, escalas y derivaciones |
| `ai/predict.py` | Llama a `read_photo`, rechaza con `NotAnEcg` si `ok` es falso y pasa las señales al modelo |
| `ai/ecg_measure.py` | Mide frecuencia, PR, QRS, QT, QTc y ejes sobre las derivaciones que entrega el lector |
| `ai/ecg_grid.py` | Valida la distribución que marca el médico a mano (`validate_layout`) |
| `ai/build_photo_dataset.py` | Lee las imágenes del dataset con el mismo lector para entrenar |
| `ai/synth_ecg_paper.py` | Genera hojas sintéticas fotografiadas con respuesta conocida |
| `ai/validate_photo_reader.py` | Lee el banco sintético y compara con la verdad |
| `ai/tests/test_photo.py` | Pruebas del lector |

La función de entrada es una sola:

```python
def read_photo(rgb: np.ndarray, manual: dict | None = None, _prior: float | None = None) -> PhotoRead:
```

Recibe la foto en RGB (`uint8`) y devuelve un `PhotoRead`. Si `ok` es verdadero trae las derivaciones;
si es falso trae un motivo (`reason`) y una explicación (`detail`) que el backend guarda y la web y la
app muestran en palabras.

```python
@dataclass
class PhotoRead:
    ok: bool
    reason: str | None = None
    detail: str = ""
    layout: str | None = None
    rhythm_rows: int = 0
    px_per_mm: tuple = (0.0, 0.0)
    angle_deg: float = 0.0
    leads: dict = field(default_factory=dict)       # nombre -> LeadTrace
    rhythm: list = field(default_factory=list)      # [LeadTrace] tiras de ritmo (10 s)
    rows: list = field(default_factory=list)        # [TraceRow]
    pulses: list = field(default_factory=list)      # [(x0, x1, alto px, mm/mV) | None]
    gain: float = MM_PER_MV                         # mm/mV de la hoja (por los pulsos)
    ...
```

En `predict.py` el lector es la primera compuerta: si no lee, no hay predicción.

```python
read = ep.read_photo(rgb, manual=manual)
if not read.ok:
    raise NotAnEcg(read.reason or "no_ecg", read.detail)
measurements = em.measure(read.leads, read.rhythm)
...
signals = ep.to_model_signals(read)
```

## 2. Librerías, clases y funciones

El lector usa visión por computadora clásica: filtros, morfología, transformadas de Fourier y
programación dinámica. No tiene parámetros aprendidos; sus umbrales se fijaron midiendo hojas reales y
sintéticas, y cada uno está comentado en el código con la medición que lo justifica.

| Librería | Versión | Función | Para qué la usa el lector |
|---|---|---|---|
| OpenCV | 4.13.0 | `cv2.resize` (`INTER_AREA`, `INTER_CUBIC`) | Llevar la foto a 2 000 px de lado mayor |
| OpenCV | | `cv2.GaussianBlur` | Quitar el fondo lento del canal de la cuadrícula y suavizar el papel |
| OpenCV | | `cv2.cvtColor` (`COLOR_RGB2GRAY`) | Gris para medir el contraste del trazo |
| OpenCV | | `cv2.morphologyEx` (`MORPH_CLOSE`, `MORPH_OPEN`) | Estimar el papel sin trazo; quitar rectas largas; unir la zona con cuadrícula |
| OpenCV | | `cv2.getStructuringElement` (`MORPH_ELLIPSE`, `MORPH_RECT`) | Elementos estructurantes de 2.2 mm, 30 mm y 35 mm |
| OpenCV | | `cv2.dilate` | Máximos locales de la autocorrelación; engrosar máscaras |
| OpenCV | | `cv2.threshold` (`THRESH_OTSU`) | Primer umbral de la tinta (Otsu, 1979) |
| OpenCV | | `cv2.connectedComponentsWithStats` | Zona mayor con cuadrícula; quitar motas menores a 1 mm |
| OpenCV | | `cv2.getRotationMatrix2D`, `cv2.warpAffine` | Enderezar la hoja según el ángulo de la cuadrícula |
| OpenCV | | `cv2.getPerspectiveTransform`, `cv2.warpPerspective`, `cv2.perspectiveTransform` | Distribución manual y vuelta de los recuadros a la foto original |
| NumPy | 2.4.4 | `np.fft.fft2`, `ifft2`, `fftshift` | Autocorrelación 2D de cada bloque |
| NumPy | | `np.fft.rfft`, `irfft`, `rfftfreq` | Periodo de las líneas en un perfil; autocorrelación 1D |
| NumPy | | `np.hanning`, `np.outer` | Ventana de Hann 1D y 2D |
| NumPy | | `np.interp`, `np.median`, `np.percentile`, `np.histogram`, `np.convolve` | Interpolación, estadísticos robustos y suavizado |
| NumPy | | `np.gradient` | Pendiente del trazo para alinear latidos al decidir el formato |
| NumPy | | `np.linalg.inv`, `np.linalg.norm` | Invertir la homografía para volver a la foto original; largo de los lados en la distribución manual |
| SciPy | 1.17.1 | `scipy.signal.find_peaks` | Picos del perfil de tinta (filas) y de la energía de la pendiente (latidos) |
| OpenCV | | `cv2.polylines`, `cv2.rectangle`, `cv2.putText`, `cv2.findContours` | Dibujar recuadros, trazos, nombres de derivación y el contorno del papel en las imágenes del procesamiento |
| matplotlib | 3.10.8 | `pyplot.figure` con el motor `Agg` (sin pantalla) | Dibujar las 12 derivaciones en mV contra segundos (imagen `waveforms`) |
| Pillow | 12.2.0 | `ImageOps.exif_transpose` (en `predict.load_rgb`, antes del lector) | Girar la foto como la tomó el teléfono |
| Python | 3.12 en el contenedor, 3.14 en desarrollo | `dataclasses` | `GridField`, `TraceRow`, `LeadTrace`, `PhotoRead` |

### 2.1 Las clases del lector

El lector se escribió con funciones y cuatro clases de datos. Las clases no tienen lógica de visión;
llevan los resultados de una etapa a la siguiente y, al final, a `predict.py`.

| Clase | Qué guarda | Quién la crea | Quién la usa |
|---|---|---|---|
| `GridField` | Ángulo de la cuadrícula, centro, puntaje y paso de cada bloque con cuadrícula, máscara de la zona con papel y fracción de la imagen que cubre | `find_grid` | `derotate` (ángulo), `estimate_px_per_mm` (pasos), la imagen `grid` |
| `TraceRow` | Una fila seguida: línea base, centro y extremos del trazo en cada columna (`NaN` donde no hay tinta), primera y última columna, y continuidad (fracción de columnas cuyo tramo toca al de la anterior) | `track_row` | `trace_extent`, `row_quality`, `_select_rows`, `find_pulse` y `_assemble` |
| `LeadTrace` | Una derivación en unidades reales: tiempo en s, voltaje en mV del centro y de los extremos del trazo, recuadro en la imagen enderezada, fila, segundo de la hoja en que empieza y escala local | `_assemble` | `ecg_measure.measure` y `to_model_signals` |
| `PhotoRead` | La lectura completa: `ok`, motivo y explicación del rechazo, formato, filas de ritmo, píxeles por milímetro, ángulo, derivaciones, tiras de ritmo, filas, pulsos, ganancia, la imagen enderezada y las matrices entre la foto y la imagen de trabajo | `read_photo` | `predict.py`, `layout_for_web`, `render_visuals` |

`PhotoRead` tiene dos métodos. `points_to_original` lleva puntos de la imagen de trabajo a la foto
original con la inversa de la homografía `H` (`cv2.perspectiveTransform`), y `to_original` hace lo
mismo con un recuadro. La web los necesita para dibujar los recuadros de las derivaciones y de los
hallazgos sobre la foto que subió el paciente, no sobre la imagen enderezada.

### 2.2 Las funciones del lector, en el orden en que trabajan

`read_photo` es la única función que llaman los demás archivos y la que ordena a las otras. Si llega
una distribución manual, pasa todo a `_read_manual`. Si no, reduce la foto, busca la cuadrícula,
endereza, mide la escala, separa la tinta y sigue cada fila. Antes de decidir el formato compara la
escala de la cuadrícula con el largo de las filas (cada fila mide 10 s, 250 mm): si difieren más de
30 %, se llama a sí misma con la escala que dan las filas (`_prior`). Es la corrección para cuando la
cuadrícula midió las líneas gruesas como si fueran las finas.

Las funciones que empiezan con guion bajo son internas del archivo. La columna «Usa» dice qué
funciones externas de la sección 2 aprovecha cada una.

| Función | Sección | Para qué se usa | Usa |
|---|---|---|---|
| `working_image(rgb, side=2000)` | 4 | Llevar la foto a 2 000 px de lado mayor y devolver el factor de escala respecto a la original | `cv2.resize` |
| `grid_channel(rgb)` | 5.1 | El canal donde mejor se ven las líneas: el mínimo de verde y azul, que muestra cuadrículas rosas, rojas, naranjas y grises | NumPy |
| `_tile_lattice(tile_hp, win, ring)` | 5.2 y 5.3 | Autocorrelación de un bloque de 128 px y el mejor par de vectores perpendiculares con el mismo paso; devuelve el puntaje y los dos vectores | `np.fft.fft2`, `ifft2`, `fftshift`, `cv2.dilate` |
| `find_grid(rgb)` | 5.4 | Recorrer la imagen en bloques, quedarse con los que tienen cuadrícula, unir la zona mayor y decidir si hay papel de ECG (12 bloques o más y 8 % de la imagen o más) | `cv2.GaussianBlur`, `np.hanning`, `np.outer`, `cv2.morphologyEx`, `cv2.connectedComponentsWithStats` |
| `_dominant_period(values)` | 6.2 | Moda de los pasos medidos en escala logarítmica, tolerante a la perspectiva | `np.histogram` |
| `derotate(rgb, angle_deg)` | 6.1 | Girar la hoja para que las líneas queden horizontales, con fondo blanco para no crear tinta falsa | `cv2.getRotationMatrix2D`, `cv2.warpAffine` |
| `estimate_px_per_mm(grid, rgb_r, mask_r, prior)` | 6.2 | Píxeles por milímetro en x y en y, decidiendo si el paso medido es de las líneas finas, de las gruesas o el doble de las finas | `_profile_period`, `_dominant_period` |
| `_profile_period(profile, lo, hi)` | 6.2 | Periodo dominante de un perfil y la fuerza de su pico | `np.fft.rfft`, `rfftfreq`, `np.hanning`, `np.convolve` |
| `trace_ink(rgb_r, mask_r, px_per_mm)` | 7 | La máscara del trazo: oscuro respecto al papel de alrededor, sin las rectas largas de la cuadrícula ni de los pliegues y sin motas | `cv2.cvtColor`, `cv2.morphologyEx`, `cv2.getStructuringElement`, `cv2.threshold` (Otsu), `cv2.connectedComponentsWithStats`, `cv2.dilate`, `np.percentile` |
| `find_rows(ink, mask_r, px_per_mm, n_strips)` | 8.1 | La línea base de cada fila de trazo: en cada franja vertical, la altura con más tinta; las franjas se unen para seguir la inclinación | `find_peaks`, `np.interp`, `_smooth` |
| `_runs(col, merge_gap)` | 8.2 | Tramos de tinta de una columna, con los huecos cortos unidos; son los estados de Viterbi | Python |
| `track_row(ink, base, lo, hi, px_per_mm)` | 8.2 | Seguir el trazo de una fila con programación dinámica (Viterbi): en cada columna elige el tramo que menos salta respecto al anterior; un estado «sin tinta» cruza huecos | `_runs`, `_smooth` |
| `trace_extent(tr, px_per_mm)` | 8.3 | El tramo más largo de la fila con trazo delgado en casi todas las columnas; quita los márgenes | `_smooth` |
| `row_quality(tr, mask_r, px_per_mm)` | 8.3 | Cobertura, fracción dentro del papel y grosor del trazo; separa un trazo de un renglón de texto | `np.percentile` |
| `_select_rows(rows, quals, px_per_mm)` | 8.3 | Quedarse con las filas verdaderas: fuera las cortas, las de texto, las que caen fuera del papel y la peor de dos filas demasiado juntas | `_row_y` |
| `find_pulse(ink, tr, px_per_mm)` | 9.2 a 9.5 | Buscar el pulso de calibración al inicio de la fila probando 10, 5, 20 y 2.5 mm/mV; devuelve inicio, fin, alto y ganancia | `_pulse_between` |
| `_pulse_between(win, groups, base_w, m1, p, g)` | 9.5 | El primer par de bordes que forma un pulso de la altura esperada: mismo alto, meseta arriba y hueco por dentro | Python |
| `morphology_switch(rows, px_per_mm, fracs)` | 10 | Cuánto cambia la forma del latido a 1/4 y 3/4 del ancho; distingue 3 × 4 de 6 × 2 cuando hay 6 filas | `find_peaks`, `np.gradient` |
| `lead_marks(ink, rows, starts, ends, px_per_mm, fracs)` | 10 | Si hay rayas o nombres impresos donde cambia la derivación, comparados con la tinta fuera del trazo en posiciones donde ningún formato cambia | `_row_y` |
| `choose_layout(n_rows, switch_quarters)` | 10 | El formato y las filas de ritmo según el número de filas | Python |
| `_row_spans(rows, pulses, n_lead_rows, px_per_mm)` | 11 | Inicio y fin del trazo de cada fila: después del pulso y alineados con las demás filas de su bloque | `np.convolve` |
| `_seen(tr, px_per_mm)` | 11 | Columnas con trazo; un hueco plano de hasta 2 s cerca de la línea base cuenta como trazo (una pausa de un bloqueo) | Python |
| `row_time_axis(rgb_r, tr, xa, xb, g, half, seconds)` | 11 | El segundo de cada columna: mide la escala horizontal en varios puntos de la fila, ajusta una recta y reescala para sumar 10 s | `_comb_period`, `np.interp` |
| `_comb_period(profile, g)` | 11 | El paso de la cuadrícula cerca de un valor esperado, evaluando la autocorrelación en todos los múltiplos a la vez | `np.fft.rfft`, `irfft`, `np.interp` |
| `_assemble(res, ink, rows, pxx, pxy, lay, col_cuts)` | 9.7, 11 y 12 | Juntar todo: ganancia de la hoja por los pulsos, escalas de tiempo y voltaje, inicio y fin de cada fila y corte en derivaciones; crea los `LeadTrace` | `find_pulse`, `_row_spans`, `row_time_axis`, `_interp_nan` |
| `_interp_nan(a)` | 12 | Rellenar por interpolación las columnas sin trazo | `np.interp` |
| `to_model_signals(read, n_samples=500)` | 12 | Las señales en el formato que consume el modelo: 500 muestras por derivación y la tira de ritmo como `Extra(II)`; la misma conversión al entrenar y al predecir | `np.interp` |
| `_read_manual(rgb, manual)` | 14 | Leer con la distribución que marcó el médico: endereza con las cuatro esquinas y sigue cada fila dentro de la franja marcada | `cv2.getPerspectiveTransform`, `cv2.warpPerspective`, `_band_base`, `track_row`, `_assemble` |
| `_band_base(ink, y0, y1, px_per_mm, n_strips)` | 14 | La línea base de una franja marcada a mano | `np.interp`, `_smooth` |
| `layout_for_web(read)` | 14 | La distribución que usó el lector, en las coordenadas de la foto, para que el médico la corrija en la web (sólo 3 × 4 + 1 ritmo) | `points_to_original` |
| `render_visuals(read, rgb)` | 15 | Las cuatro imágenes del procesamiento: derivaciones sobre la foto, papel y filas, señales y escala | `cv2.polylines`, `cv2.rectangle`, `cv2.putText`, `cv2.findContours`, `cv2.resize` |
| `_plot_waveforms(read)` | 15 | La gráfica de las 12 derivaciones y la tira de ritmo en mV contra segundos | matplotlib |
| `_smooth(v, k)`, `_row_y(tr)` | | Promedio móvil de un perfil; altura media de una fila | `np.convolve` |

Dentro de algunas funciones hay auxiliares locales: `top_of` en `_pulse_between`, `beat` (latido
mediano alineado en la pendiente máxima) en `morphology_switch`, `off_trace` en `lead_marks` y `score`
en `_select_rows`. Con ellas y los dos métodos de `PhotoRead` suman las 41 funciones y métodos del
archivo.

### 2.3 Visión fuera del lector

Tres piezas más tocan la imagen antes o después de `ecg_photo.py`.

| Pieza | Dónde | Tecnología | Para qué se usa |
|---|---|---|---|
| Escáner de documentos | App, `mobile/expo-app/src/upload.ts` (`escanear`, `elegirEcg`) | Google ML Kit Document Scanner por `@infinitered/react-native-mlkit-document-scanner` 5.0.0, modo `FULL`, una página, salida JPEG | Detectar los bordes de la hoja en el teléfono, enderezarla y recortar sólo el ECG antes de subirlo. Si el teléfono no tiene el servicio, `elegirEcg` cae a la cámara con recorte 4:3 de `expo-image-picker` |
| Homografía de la web | `web/frontend/src/lib/homography.ts` | TypeScript propio, sin librerías | `homography(src, dst)` resuelve el sistema de 8 ecuaciones por eliminación gaussiana con pivoteo parcial (`solve`); `apply` transforma un punto y `gridMaps(quad)` da la ida y la vuelta entre la foto y el recuadro unitario. `LeadsDialog.tsx` la usa para dibujar rectas las divisiones de filas y columnas sobre una foto en perspectiva y para traducir cada clic del médico a la fracción de la cuadrícula que recibe la IA |
| Validación de la distribución | `ai/ecg_grid.py`, `validate_layout` y `LayoutError` | NumPy, `cv2.contourArea`, `cv2.isContourConvex` | Antes de leer con `_read_manual`, revisar que lleguen 3 divisiones de fila y 3 de columna en orden y separadas al menos 5 %, que las esquinas caigan dentro de la foto (con 5 % de holgura) y que formen un cuadrilátero convexo de al menos 5 % del área. Si no, el servicio responde 422 `invalid_layout` |

El banco de prueba sintético (`ai/synth_ecg_paper.py`, sección 16) también es visión, pero al revés:
`render_sheet` dibuja la hoja con `cv2.line`, `cv2.polylines` y `cv2.putText`, y `photograph` la
fotografía con `cv2.warpPerspective`, `cv2.GaussianBlur` y `cv2.imencode` (compresión JPEG) para
probar el lector con respuestas conocidas. Las figuras de este documento salen de
`docs/estudio/img/figuras_vision.py`, que corre el lector sobre las imágenes de muestra y grafica sus
pasos intermedios con matplotlib.

## 3. El recorrido completo

```mermaid
flowchart TD
  A[Foto RGB] --> B[0. Imagen de trabajo<br/>2 000 px]
  B --> C{1. Cuadrícula<br/>autocorrelación por bloques}
  C -- no hay --> X1[no_grid]
  C --> D[2. Enderezar y medir<br/>píxeles por milímetro]
  D --> E[3. Tinta del trazo<br/>contraste relativo y morfología]
  E --> F[4. Filas: línea base<br/>y seguimiento con Viterbi]
  F -- menos de 3 --> X2[no_traces / rows_irregular]
  F --> G{5. Formato por<br/>número de filas}
  G -- dudoso --> X3[layout_unknown / rows_cut]
  G --> H[6. Pulso de calibración<br/>y ganancia de la hoja]
  H --> I[7. Inicio, fin y<br/>escala del tiempo]
  I --> J[8. Voltaje y corte<br/>en derivaciones]
  J -- menos de 12 --> X4[leads_incomplete]
  J --> K[PhotoRead ok<br/>12 derivaciones + ritmo]
```

Las cifras de este documento salen de correr el lector el 5 de octubre sobre las imágenes de
`ai/samples/` y sobre hojas sintéticas, con el script de figuras de `docs/estudio/img/`. La tabla resume
lo que reportó en cada caso; las secciones siguientes las usan como ejemplos.

| Imagen | Cuadrícula | px/mm (x, y) | Filas | Formato | Pulsos | Voltaje medido con |
|---|---|---|---|---|---|---|
| `dataset_MI_ejemplo.jpg` (2 213 × 1 572) | 287 bloques, 82 % de la imagen, 0° | 7.14, 7.30 | 4 | 3 × 4 + 1 | 4 de 4 a 10 mm/mV | Pulso |
| `Prueba3.jpg` (foto, 1 600 × 1 200) | 197 bloques, 51 %, 2.05° | 5.54, 5.70 | 7 | 6 × 2 + 1 | 1 de 7, a 5 mm/mV (descartado) | Cuadrícula |
| `Prueba5.jpg` (foto, 1 600 × 1 200) | 204 bloques, 51 %, 0° | 5.40, 5.18 | 5 | 3 × 4 + 2 | 0 de 5 | Cuadrícula |
| Hoja sintética a 2.5 mm/mV | 425 bloques, 86 %, 0° | 6.76, 8.00 | 4 | 3 × 4 + 1 | 4 de 4 a 2.5 mm/mV | Pulso |
| Hoja sintética a 10 mm/mV | 337 bloques, 86 %, 0° | 6.73, 7.10 | 4 | 3 × 4 + 1 | 4 de 4 a 10 mm/mV | Pulso |

## 4. Imagen de trabajo

Las fotos llegan de cualquier tamaño. Todas se escalan a 2 000 px de lado mayor: los umbrales del
lector se expresan en milímetros, pero las ventanas de búsqueda de la cuadrícula se expresan en
píxeles, y un tamaño fijo las deja en el rango correcto. Se reduce con `INTER_AREA`, que promedia y
no crea dientes, y se amplía con `INTER_CUBIC`.

```python
WORK_SIDE = 2000         # lado mayor de la imagen de trabajo (px)

def working_image(rgb: np.ndarray, side: int = WORK_SIDE):
    h, w = rgb.shape[:2]
    f = side / float(max(h, w))
    if abs(f - 1.0) < 1e-3:
        return rgb.copy(), 1.0
    interp = cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC
    return cv2.resize(rgb, (int(round(w * f)), int(round(h * f))), interpolation=interp), f
```

El factor `f` se guarda: con él y la matriz de giro se arma `H`, la homografía de la foto original a la
imagen de trabajo, que sirve para devolver cada recuadro de derivación a la foto que vio el médico.

## 5. La cuadrícula, por autocorrelación

### 5.1 El canal de la cuadrícula

Las cuadrículas son rosas, rojas, naranjas o grises. Sobre papel blanco, el rosa y el rojo bajan el
verde y el azul; una cuadrícula gris baja los tres canales. El mínimo de G y B muestra a todas:

```python
def grid_channel(rgb: np.ndarray) -> np.ndarray:
    return np.minimum(rgb[..., 1], rgb[..., 2]).astype(np.float32)
```

A ese canal se le resta su versión desenfocada (`GaussianBlur` con σ = 6 px), un filtro pasa altas
que quita la iluminación despareja y deja las líneas.

### 5.2 Autocorrelación de un bloque

La imagen se recorre en bloques de 128 × 128 px que avanzan de 64 en 64. En cada bloque se calcula la
autocorrelación, que mide cuánto se parece el bloque a sí mismo desplazado. Un patrón periódico, como
una cuadrícula, se parece a sí mismo cada vez que el desplazamiento es un múltiplo de su paso, y eso
produce picos regulares. Una cara, un paisaje o un chat no tienen esos picos.

La autocorrelación se calcula con la transformada de Fourier (teorema de Wiener-Khinchin): es la
transformada inversa del espectro de potencia. Antes se resta la media y se multiplica por una ventana
de Hann en dos dimensiones, para que los bordes del bloque no creen frecuencias falsas:

$$
R(\Delta x, \Delta y) = \mathcal{F}^{-1}\left\{ \left| \mathcal{F}\{ (b - \bar b)\, w \} \right|^2 \right\},
\qquad w(x, y) = \text{hann}(x)\,\text{hann}(y)
$$

```python
T = tile_hp.shape[0]
t = (tile_hp - tile_hp.mean()) * win
F = np.fft.fft2(t)
ac = np.fft.fftshift(np.real(np.fft.ifft2(F * np.conj(F))))
c = T // 2
ac /= ac[c, c] + 1e-9                       # normalizada: R(0, 0) = 1
dil = cv2.dilate(ac, np.ones((3, 3), np.uint8))
ys, xs = np.nonzero((ac >= dil) & ring & (ac > TILE_MIN_SCORE * 0.8))
```

`cv2.dilate` con un núcleo de 3 × 3 marca los máximos locales: un píxel es máximo si es igual a su
dilatación. `ring` limita la búsqueda a desplazamientos de 4 a 60 px, el rango en que puede caer el
paso de la cuadrícula en la imagen de trabajo.

![Bloque del papel, su canal filtrado y su autocorrelación con los dos vectores de la cuadrícula](img/vision-autocorrelacion.png)

En el bloque de mejor puntaje de `dataset_MI_ejemplo.jpg` los picos caen cada 7 px en las dos
direcciones: el paso de las líneas finas (1 mm = 7 px en la imagen de trabajo).

### 5.3 El par de vectores perpendiculares

De los máximos se busca el mejor par de vectores con tres condiciones: largos parecidos (hasta 35 % de
diferencia, porque en perspectiva o en la mitad doblada de una hoja la cuadrícula se ve achatada),
perpendiculares (a 8° como máximo) y con picos altos. El puntaje del bloque es el menor de los dos
picos, y el bloque cuenta como papel si pasa de 0.22.

```python
for i in order[:8]:
    v1 = vecs[i]; L1 = np.hypot(*v1); a1 = np.arctan2(v1[1], v1[0])
    for j in order:
        if j == i:
            continue
        v2 = vecs[j]; L2 = np.hypot(*v2)
        if abs(L2 - L1) > 0.35 * L1:
            continue
        d = abs(((np.arctan2(v2[1], v2[0]) - a1) + np.pi) % np.pi - np.pi / 2)
        if d > np.radians(8):
            continue
        s = float(min(vals[i], vals[j]))
        if s > best[0]:
            best = (s, v1, v2)
        break
```

El vector más horizontal da el ángulo de la cuadrícula y su largo, el paso en píxeles.

### 5.4 De los bloques a la hoja

`find_grid` junta los bloques con cuadrícula y limpia en tres pasos:

1. **Orientación común.** Los bloques de la hoja comparten ángulo; los que se alejan más de 6° de la
   mediana (texto, tramas de la mesa) se descartan.
2. **Una sola zona.** Los bloques se pintan en una máscara, se cierran con un elemento de 128 × 128 y se
   queda la mayor componente conexa (`cv2.connectedComponentsWithStats`).
3. **Un solo paso.** El papel tiene un paso en toda la hoja, salvo la perspectiva. El paso dominante es
   la moda del histograma de los logaritmos de los pasos (barras de 0.08); se aceptan los bloques que
   miden 0.2, 0.5, 1, 2 o 5 veces ese paso con 20 % de tolerancia, porque un bloque puede medir las
   líneas finas, las gruesas o sólo algunas líneas finas.

Si quedan menos de 12 bloques o cubren menos del 8 % de la imagen, la foto no tiene papel de ECG y el
lector responde `no_grid`. Con esta compuerta se rechazan rostros, capturas de pantalla y fotos sin
hoja, que el pipeline anterior leía como electrocardiogramas.

| Constante | Valor | Motivo |
|---|---|---|
| `TILE`, `TILE_STEP` | 128 y 64 px | Un bloque contiene varias líneas gruesas a la escala de trabajo |
| `MIN_PERIOD`, `MAX_PERIOD` | 4 y 60 px | Rango del paso de 1 mm o de 5 mm en la imagen de trabajo |
| `TILE_MIN_SCORE` | 0.22 | Autocorrelación mínima en las dos direcciones |
| `MIN_GRID_TILES` | 12 | Bloques mínimos para afirmar que hay papel |
| `MIN_GRID_FRACTION` | 0.08 | Fracción mínima de la imagen cubierta por papel |

## 6. Enderezar la hoja y medir la escala

### 6.1 Enderezar

La imagen se gira el ángulo de la cuadrícula con una transformación afín. La matriz de
`cv2.getRotationMatrix2D` gira alrededor del centro; se corrige su traslación para que quepa la imagen
girada entera, y el fondo nuevo se pinta blanco para no crear tinta falsa:

$$
M = \begin{bmatrix} \cos\theta & \sin\theta & (1 - \cos\theta)\,c_x - \sin\theta\, c_y + \Delta_x \\
-\sin\theta & \cos\theta & \sin\theta\, c_x + (1 - \cos\theta)\, c_y + \Delta_y \end{bmatrix}
$$

```python
M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle_deg, 1.0)
cos, sin = abs(M[0, 0]), abs(M[0, 1])
nw, nh = int(np.ceil(w * cos + h * sin)), int(np.ceil(w * sin + h * cos))
M[0, 2] += nw / 2.0 - w / 2.0
M[1, 2] += nh / 2.0 - h / 2.0
out = cv2.warpAffine(rgb, M, (nw, nh), flags=cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
```

`Prueba3.jpg` venía girada 2.05°; después de este paso sus líneas quedan horizontales.

### 6.2 Píxeles por milímetro

Un bloque puede haber medido el paso de 1 mm, de 2, 3 o 4 mm, o el de las líneas gruesas de 5 mm.
`estimate_px_per_mm` decide cuál con un tamaño conocido: el ancho de la zona con cuadrícula, que en un
ECG de 12 derivaciones mide unos 275 mm. De los candidatos `paso / k` con `k` de 1 a 5 se queda el más
cercano a `ancho / 275`. Después lo afina en cada eje con el espectro del perfil promedio del papel: el
periodo dominante entre 0.88 y 1.12 veces el candidato, o el de las líneas gruesas entre cinco.

```python
base = _dominant_period(grid.tile_period[:, 0])
cands = [base / k for k in (1.0, 2.0, 3.0, 4.0, 5.0) if base / k >= 2.5]
guess = min(cands, key=lambda c: abs(np.log(c / prior)))
...
p1, s1 = _profile_period(prof, guess * 0.88, guess * 1.12)      # líneas finas
p5, s5 = _profile_period(prof, guess * 5 * 0.9, guess * 5 * 1.1)  # líneas gruesas
```

`_profile_period` calcula el espectro con relleno de ceros a 16 veces el largo, lo que interpola el
espectro y da el periodo con precisión de décimas de píxel. En `Prueba5.jpg` los bloques midieron 5 px y
la primera estimación dio 5.21 px/mm; después, el largo de las filas (sección 11) la llevó a 5.40.

## 7. La tinta del trazo

`trace_ink` separa el trazo del papel y de la cuadrícula. Es la etapa que más decide la calidad de la
lectura, y tiene cinco pasos.

**1. Papel estimado.** Un cierre morfológico con una elipse de 2.2 mm borra el trazo, que es más
delgado, y deja el papel con su sombra. Se suaviza con σ = 2 px.

**2. Contraste relativo.** El trazo se mide contra el papel que lo rodea, en proporción:

$$
d(x, y) = 255 \cdot \frac{\max\{0,\ b(x, y) - g(x, y)\}}{\max\{b(x, y),\ 40\}}
$$

donde `g` es el gris y `b` el papel estimado. Una sombra oscurece el papel y las líneas en la misma
proporción, así que dentro de ella la cuadrícula no pasa por trazo.

```python
k = int(max(7, round(2.2 * px_per_mm))) | 1
bg = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
bg = cv2.GaussianBlur(bg, (0, 0), 2)
d = np.clip((bg - gray) / np.maximum(bg, 40.0) * 255.0, 0, 255)
```

**3. Umbral.** El primer umbral es el de Otsu sobre los valores de contraste de la zona con papel. Pero
en algunas fotos la cuadrícula gruesa sale casi negra. Por eso se mide el nivel de las líneas largas
(las que cruzan la hoja: aperturas morfológicas con rectas de 30 mm) y el del trazo (percentil 99.5), y
el umbral final queda por encima de las líneas, a un tercio del camino hacia el trazo:

```python
thr = max(float(thr), 1.15 * grid_level, grid_level + 0.35 * (trace_level - grid_level), 18.0)
ink = ((d > thr) & inside).astype(np.uint8)
```

**4. Rectas largas fuera.** Una apertura con un segmento de 35 mm horizontal y otro vertical encuentra
lo que es más largo que cualquier tramo plano de un trazo (35 mm son 1.4 s): cuadrícula gruesa,
pliegues, bordes de la hoja y separadores. Se quitan. Si las líneas gruesas verticales son continuas en
el mapa de contraste bajo, también se quitan, porque donde el trazo las cruza dejaban picos falsos.

**5. Motas fuera.** Las componentes conexas de menos de 1 mm (puntos de la cuadrícula fina, ruido) se
borran.

En `dataset_MI_ejemplo.jpg` la máscara final tiene 52 290 píxeles, el 1.84 % de la imagen.

![Imagen enderezada, máscara de tinta y fila seguida](img/vision-tinta-y-fila.png)

## 8. Las filas de trazo y el algoritmo de Viterbi

### 8.1 Dónde hay filas

`find_rows` suma la tinta por renglón y busca picos con `scipy.signal.find_peaks`: altura de al menos 18 %
del máximo y separación de al menos 7 mm. Cada pico es una fila candidata. Como la perspectiva y los
pliegues inclinan las filas, la línea base no es una recta: la hoja se parte en 8 franjas verticales, en
cada una la base es el renglón con más tinta (el trazo pasa la mayor parte del tiempo en la línea
isoeléctrica) y se interpola entre franjas. Las franjas cuya base se aleja más de 0.3 veces la
separación entre filas, porque un QRS grande les movió el máximo, se descartan.

### 8.2 Seguir el trazo como una línea continua

El pipeline anterior promediaba todo lo oscuro de cada columna, y una letra o una línea de la
cuadrícula cerca del trazo lo movían. El lector actual sigue cada fila de izquierda a derecha con
programación dinámica, el algoritmo de Viterbi (1967).

En cada columna `x`, los estados posibles son los tramos de tinta de esa columna dentro de la franja de
la fila, más un estado «sin tinta». El costo de llegar al tramo `i` desde el tramo `j` de la columna
anterior es el hueco vertical entre los dos tramos, más un peso pequeño por alejarse de la línea base:

$$
C_x(i) = \min_j \Big[ C_{x-1}(j) + \max\{0,\ t_i - u_j - 1,\ t_j - u_i - 1\} \Big] + \lambda \left| \tfrac{t_i + u_i}{2} - b(x) \right|
$$

con `t` y `u` los extremos superior e inferior de cada tramo y λ = 0.01. Un trazo continuo no deja
huecos, así que su costo crece poco; una letra suelta obliga a saltos. El estado «sin tinta» cuesta 1.2
por columna y conserva la última posición, para cruzar los huecos que dejan las rectas borradas o un
reflejo sin saltar a otra fila. Al final se recorre hacia atrás el camino de menor costo.

```python
for i, (t, u) in enumerate(rs):
    best, bj = INF, 0
    for j, pp in enumerate(prev_pos):
        if prev_cost[j] >= INF:
            continue
        pt, pu = pp
        jump = max(0.0, t - pu - 1, pt - u - 1)
        c = prev_cost[j] + jump + basec[i]
        if c < best:
            best, bj = c, j
    cost[i], arg[i] = best, bj
j = int(np.argmin(prev_cost))
cost[n], arg[n] = prev_cost[j] + GAP, j      # estado "sin tinta"
pos[n] = prev_pos[j]
```

### 8.3 Qué es una fila de verdad

Del seguimiento sale la **continuidad**: la fracción de columnas cuyo tramo toca al de la anterior. Las
filas del dataset dan 0.997; las de las fotos, de 0.96 a 0.99; los renglones de texto, de 0.84 a 0.89.
`_select_rows` conserva una candidata si pasa todas estas pruebas:

| Prueba | Umbral | Qué descarta |
|---|---|---|
| Largo | 20 mm | Pedazos sueltos |
| Cobertura | 50 % de columnas con trazo | Filas casi vacías |
| Dentro del papel | 30 % | Lo que cae fuera de la cuadrícula |
| Continuidad | 0.93 | Renglones de texto |
| Delgadez | 40 % de columnas con trazo de 1 mm o menos | Letras de 2 a 3 mm de alto |
| Alcance | Algún QRS a 1.2 mm o más de la base | Líneas planas |
| Separación | Dos filas a menos de 0.8 veces la separación normal | Duplicadas: gana la de más cobertura, continuidad, largo y alcance |

Si quedan menos de tres filas, el lector responde `no_traces`. Si la separación mayor entre filas pasa
de 1.6 veces la menor, falta leer alguna y los nombres de las derivaciones saldrían corridos:
`rows_irregular`.

## 9. El pulso de calibración

### 9.1 Qué es y por qué importa

Al inicio de cada fila el electrocardiógrafo imprime un pulso: un rectángulo de **1 mV de alto** y unos
200 ms de ancho, dibujado como contorno. Es la regla del voltaje de esa hoja. Con la ganancia normal de
10 mm/mV mide 10 mm de alto, pero hay equipos que imprimen a 5, 20 o 2.5 mm/mV para que las ondas
grandes no se salgan de la fila. El electrocardiógrafo Mindray del hospital de donde vienen las fotos
reales imprime a **2.5 mm/mV**. Si el lector supusiera 10 mm/mV, todos los voltajes de esas hojas
saldrían cuatro veces más chicos y el modelo vería un electrocardiograma casi plano.

El pulso no es la única referencia posible: la cuadrícula también da milímetros. Pero la cuadrícula no
dice cuántos milímetros mide un milivoltio; sólo el pulso lo dice. Por eso el lector lo busca en cada
fila y, cuando no lo encuentra, supone 10 mm/mV y lo anota.

```python
GAINS_MM_PER_MV = (10.0, 5.0, 20.0, 2.5)   # ganancias que imprimen los equipos
```

Las ganancias se prueban en ese orden, de la más común a la menos común. Cada prueba cuesta poco y la
primera que encuentra un pulso válido gana para esa fila.

### 9.2 Dónde se busca

El pulso está al inicio de la fila, antes del trazo o encimado con su primer milímetro. `find_pulse`
abre una ventana de 15 mm antes y 15 mm después de la primera columna con trazo (`tr.x0`) y toma la
línea base **en esa ventana**, no la de toda la fila: con perspectiva la fila no está a la misma altura
en toda la hoja, y un pulso de 2.5 mm no tolera ni 2 mm de error.

```python
p = px_per_mm
a = int(max(0, tr.x0 - 15 * p))
b = int(min(W, tr.x0 + 15 * p))
if b - a < 4 * p:
    return None
base = float(np.nanmedian(tr.base[a:b]))
```

### 9.3 La geometría de la búsqueda para cada ganancia

Para una ganancia `g` (mm/mV) y una escala `p` (px/mm), el pulso debería medir `g · p` píxeles. El lector
recorta de la máscara de tinta una ventana vertical algo más alta que el pulso esperado y define una
**franja de bordes** entre el 15 % y el 65 % de su alto:

$$
y_0 = \text{base} - (1.3\,g + 1)\,p, \qquad y_1 = \text{base} + 1.5\,p
$$

$$
m_0 = \text{base} - 0.65\,g\,p, \qquad m_1 = \text{base} - 0.15\,g\,p
$$

La franja deja fuera la línea base, donde el trazo pasa todo el tiempo, y la parte de arriba, donde el
pulso puede estar cortado o pegado a la meseta. Dentro de ella sólo los dos lados verticales del pulso
tienen tinta continua.

### 9.4 Los bordes

Una columna es borde si tiene tinta en al menos el 80 % de la franja. Las columnas vecinas se agrupan, y
un grupo de más de 1.2 mm de ancho se descarta: un borde del pulso mide 2 o 3 px, y un bloque ancho de
tinta es un QRS o una letra.

```python
win = ink[y0:y1, a:b] > 0
m0, m1 = int((base - 0.65 * g * p) - y0), int((base - 0.15 * g * p) - y0)
if m1 - m0 < 2:
    continue
tall = win[m0:m1].sum(axis=0) >= 0.8 * (m1 - m0)
idx = np.flatnonzero(tall)
if idx.size < 2:
    continue
splits = np.flatnonzero(np.diff(idx) > 1)
groups = list(zip(np.r_[idx[0], idx[splits + 1]], np.r_[idx[splits], idx[-1]] + 1))
groups = [gr for gr in groups if (gr[1] - gr[0]) <= 1.2 * p]
found = _pulse_between(win, groups, base - y0, m1, p, g)
```

### 9.5 El par de bordes que forma un pulso

`_pulse_between` revisa los grupos de dos en dos, de izquierda a derecha, y se queda con el primer par
que cumple todo lo siguiente. Cada condición existe porque algo la violó en una hoja real o sintética:

| Condición | Umbral | Qué descarta |
|---|---|---|
| Separación entre bordes | 1.5 a 7.5 mm | Dos lados de un QRS (muy juntos) o dos latidos (muy separados) |
| Puntas a la misma altura | Diferencia de a lo sumo max(2 px, 0.2 · g · p) | Una onda R junto a un borde de la cuadrícula |
| Meseta arriba | La fila con más tinta entre los bordes, cerca de sus puntas | Dos rectas verticales sin techo |
| Alto | 0.7 a 1.2 veces `g` milímetros | Una onda T pequeña tomada como pulso de otra ganancia |
| Cobertura de la meseta | Al menos la mitad del ancho | Huecos que deja quitar las rectas verticales de la cuadrícula |
| Interior vacío | A lo sumo 25 % de tinta | Un complejo QRS, que es tinta llena por dentro |

```python
def _pulse_between(win, groups, base_w, m1, p, g):
    def top_of(x0_, x1_):
        rows_ = np.flatnonzero(win[:m1, x0_:x1_].any(axis=1))
        return int(rows_[0]) if rows_.size else None

    band = max(1, int(round(min(1.0, 0.25 * g) * p)))
    for (ls, le), (rs, re) in zip(groups[:-1], groups[1:]):
        width = (re - ls) / p
        if not (1.5 <= width <= 7.5):
            continue
        tl, trt = top_of(ls, le), top_of(rs, re)
        if tl is None or trt is None or abs(tl - trt) > max(2, 0.2 * g * p):
            continue
        lo_, hi_ = max(0, min(tl, trt) - band), max(tl, trt) + band + 1
        counts = win[lo_:hi_, le:rs].sum(axis=1)
        if counts.size == 0:
            continue
        ytop = lo_ + int(np.argmax(counts))
        height = (base_w - ytop) / p
        if not (0.7 * g <= height <= 1.2 * g):
            continue
        mid = win[max(0, ytop - band):ytop + band + 1, le:rs]
        if mid.shape[1] == 0 or mid.any(axis=0).mean() < 0.5:
            continue
        inner = win[ytop + max(2, int(0.15 * g * p)):m1, le + 1:rs - 1]
        if inner.size and inner.mean() > 0.25:
            continue
        feet = [np.flatnonzero(win[:, x0_:x1_].any(axis=1)) for x0_, x1_ in ((ls, le), (rs, re))]
        bottom = float(np.median([f[-1] for f in feet if f.size])) if any(f.size for f in feet) else base_w
        return ls, re, float(bottom - ytop)
    return None
```

`band` es la tolerancia vertical con que se busca la meseta: un milímetro, o la cuarta parte del pulso
si el pulso es pequeño (a 2.5 mm/mV la meseta se busca en ±0.6 mm).

### 9.6 El alto del pulso

El alto que se guarda no es el teórico `g · p`, sino el medido: de la meseta al pie de los bordes, con
la mediana de los dos pies. Así el voltaje sale de lo que el equipo imprimió en esa hoja, aunque la
escala vertical de la foto no sea idéntica a la horizontal por la perspectiva. `find_pulse` devuelve
cuatro valores: columna inicial, columna final, alto en píxeles y ganancia.

```python
found = _pulse_between(win, groups, base - y0, m1, p, g)
if found is not None:
    ls, re, height = found
    return a + int(ls), a + int(re), height, g
```

![Pulso de una imagen del conjunto de datos, con la franja de bordes y el alto medido](img/vision-pulso-10.png)

En `dataset_MI_ejemplo.jpg` el lector encontró los cuatro pulsos (uno por fila) entre las columnas 94 y
112 de la imagen de trabajo: 72 a 73 px de alto, que a 7.18 px/mm son 10.0 a 10.2 mm, es decir 1 mV a
10 mm/mV.

![Pulso de una hoja sintética impresa a 2.5 mm/mV](img/vision-pulso-2_5.png)

En una hoja sintética a 2.5 mm/mV, las tres primeras ganancias fallan (no hay bordes que llenen el 80 %
de su franja) y la cuarta encuentra cuatro pulsos de 20 a 21 px: 3.0 mm a 6.73 px/mm. El pulso mide
2.5 mm en la hoja; los 0.5 mm de más son el grosor del trazo en la meseta y en el pie.

### 9.7 De los pulsos de cada fila a la ganancia de la hoja

Cada fila puede tener su pulso, no tenerlo o tener uno falso. `_assemble` decide la ganancia de toda la
hoja con cuatro reglas:

1. **Coherencia con la cuadrícula.** Se descartan los pulsos cuyo alto, dividido entre su ganancia, se
   aleja más de 25 % de la escala vertical de referencia. La referencia es la escala vertical de la
   cuadrícula si coincide a 12 % con la horizontal medida por el largo de las filas; si no, la
   horizontal.
2. **Mayoría.** Gana la ganancia que más pulsos coherentes tiene.
3. **Dos testigos para lo raro.** Una ganancia distinta de 10 mm/mV necesita al menos dos pulsos que
   coincidan. Un solo «pulso» pequeño puede ser una onda T o un trozo de letra.
4. **Respaldo.** Sin pulsos coherentes, la ganancia es 10 mm/mV y el milivoltio se mide con la
   cuadrícula: `y_ref · 10` píxeles.

```python
y_ref = pxy if abs(pxy / (pps_med / MM_PER_S) - 1) < 0.12 else pps_med / MM_PER_S
fits = [pu for pu in pulses if pu and abs(pu[2] / pu[3] / y_ref - 1) < 0.25]
gains = [pu[3] for pu in fits]
gain = max(set(gains), key=gains.count) if gains else MM_PER_MV
if gain != MM_PER_MV and gains.count(gain) < 2:
    gain = MM_PER_MV
mv_px = [pu[2] for pu in fits if pu[3] == gain]
if mv_px:
    mv_rows = [pu[2] if pu in fits and pu[3] == gain else float(np.median(mv_px)) for pu in pulses]
else:
    mv_rows = [y_ref * gain] * len(rows)
res.gain = gain
```

`mv_rows` guarda cuántos píxeles mide 1 mV **en cada fila**: el alto de su propio pulso si lo tuvo, o la
mediana de los pulsos de las demás filas. Con perspectiva, las filas de abajo pueden medir más que las
de arriba, y cada una usa su escala.

### 9.8 Los ejemplos medidos

| Imagen | Pulsos encontrados | Alto | Decisión | Nota que deja el lector |
|---|---|---|---|---|
| `dataset_MI_ejemplo.jpg` | 4 de 4 a 10 mm/mV | 72 a 73 px | 10 mm/mV por los pulsos | «voltaje por el pulso de calibracion: 10 mm/mV, 7.30 px/mm» |
| Hoja sintética a 10 mm/mV | 4 de 4 a 10 mm/mV | 70 a 71 px | 10 mm/mV por los pulsos | «… 10 mm/mV, 7.10 px/mm» |
| Hoja sintética a 2.5 mm/mV | 4 de 4 a 2.5 mm/mV | 20 a 21 px | 2.5 mm/mV por los pulsos | «… 2.5 mm/mV, 8.00 px/mm» |
| `Prueba3.jpg` | 1 de 7, a 5 mm/mV (fila 4, 1.8 mm de ancho, 34.5 px) | — | Descartado por la regla de dos testigos; 10 mm/mV por la cuadrícula | «voltaje por la cuadricula: 5.70 px/mm» |
| `Prueba5.jpg` | 0 de 5 | — | 10 mm/mV por la cuadrícula | «voltaje por la cuadricula: 5.18 px/mm» |

El caso de `Prueba3.jpg` muestra por qué existe la regla 3: en la cuarta fila apareció un rectángulo que
cumplía la forma de un pulso a 5 mm/mV. Si se hubiera aceptado, todos los voltajes de la hoja se habrían
duplicado. Como ninguna otra fila lo confirmó, se ignoró.

### 9.9 Lo que se probó del pulso

```python
def test_pulso_de_calibracion_de_cada_ganancia():
    from synth_ecg_paper import simulate, render_sheet
    sig, _ = simulate(hr=70)
    for gain in (2.5, 5.0, 10.0):
        sheet, _ = render_sheet(sig, layout="3x4", rhythm=("II",), gain=gain, style="rosa")
        r = ep.read_photo(sheet)
        assert r.ok, (gain, r.reason)
        assert r.gain == gain
        assert sum(1 for pu in r.pulses if pu and pu[3] == gain) >= 3
```

Otras dos pruebas lo tocan: `test_imagen_del_dataset_con_sus_pulsos` exige que la imagen del dataset se
lea con sus pulsos a 10 mm/mV, y `test_hoja_a_2_5_mm_por_mv_con_tres_tiras_de_ritmo` reproduce el
formato del hospital (3 × 4 con tres tiras de ritmo a 2.5 mm/mV) y exige leer la ganancia y la
frecuencia con 5 lpm de error como máximo.

### 9.10 Qué hace el pulso después

El pulso también marca dónde empieza el trazo útil de la fila (sección 11): el trazo empieza 1 mm
después del final del pulso, y las filas sin pulso no pueden empezar antes de la mediana de los finales
de los pulsos de las demás. Y en la pantalla del estudio, la imagen «calibration» amplía el inicio de la
primera fila con el pulso marcado y las escalas usadas, para que el médico vea cómo se midió el voltaje.

## 10. El formato de la hoja

El formato se decide por el número de filas. Cada fila de un formato es una lista de derivaciones que se
reparten el ancho en partes iguales de tiempo:

```python
LAYOUTS = {
    "3x4": [["I", "aVR", "V1", "V4"], ["II", "aVL", "V2", "V5"], ["III", "aVF", "V3", "V6"]],
    "6x2": [["I", "V1"], ["II", "V2"], ["III", "V3"], ["aVR", "V4"], ["aVL", "V5"], ["aVF", "V6"]],
    "12x1": [[l] for l in ("I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6")],
}
```

| Filas | Formato | Tiras de ritmo |
|---|---|---|
| 3 | 3 × 4 | 0 |
| 4 | 3 × 4 | 1 |
| 5 | 3 × 4 | 2 |
| 6 | 3 × 4 o 6 × 2 (se decide) | 3 o 0 |
| 7 | 6 × 2 | 1 |
| 8 | 6 × 2 | 2 |

Con seis filas hay dos lecturas posibles. En 3 × 4 con tres tiras de ritmo, las tres filas de arriba
cambian de derivación en 1/4 y 3/4 del ancho y las de abajo son continuas; en 6 × 2 todas cambian sólo a
la mitad. El lector junta dos pistas:

- **Marcas impresas** (`lead_marks`): la raya o el nombre («aVR», «V1») que el equipo imprime donde
  empieza cada derivación, fuera del trazo. Se cuentan los milímetros de tinta fuera del trazo en las
  posiciones de cambio y se comparan con los de 1/8, 3/8, 5/8 y 7/8, donde ningún formato cambia.
- **Forma del latido** (`morphology_switch`): a cada lado de la posición se toma el latido mediano y se
  compara. La misma derivación da latidos casi idénticos; otra no (correlación menor a 0.7 o amplitud
  1.8 veces distinta).

La diferencia entre las filas de arriba y las de abajo decide: 0.45 o más es 3 × 4 + 3; −0.3 o menos es
6 × 2. En medio no se adivina y el lector responde `layout_unknown`. Los dos umbrales se midieron en 24
hojas sintéticas de seis filas. El formato 12 × 1 no se lee: las filas quedan tan juntas que los QRS se
enciman, y una fila perdida cambiaría el nombre de todas las demás.

## 11. Inicio, fin y escala del tiempo

`_row_spans` decide dónde empieza y termina el trazo de cada fila: después del pulso, saltando el hueco
y el nombre de la derivación, y alineado con las demás filas de su bloque. Una fila partida por un
pliegue o una sombra toma el inicio y el fin de la fila completa más cercana.

En los formatos que se leen cada fila abarca 10 s, así que su largo da los píxeles por segundo. Para la
perspectiva, que hace que un milímetro del lado lejano de la hoja ocupe menos píxeles, `row_time_axis`
mide el paso de la cuadrícula en seis ventanas a lo largo de la fila con `_comb_period`: la
autocorrelación del perfil se evalúa en todos los múltiplos de cada paso candidato (241 candidatos entre
0.85 y 1.15 veces el esperado), y el paso verdadero hace coincidir todos los múltiplos a la vez. El
tiempo de cada columna es la suma de lo que dura cada columna anterior:

$$
t(x) = \frac{10\ \text{s}}{T} \sum_{x' = x_a}^{x - 1} \frac{1}{25 \cdot p(x')}, \qquad
T = \sum_{x' = x_a}^{x_b} \frac{1}{25 \cdot p(x')}
$$

Si las filas de derivaciones se ven de menos de 8.8 s, algo tapa o corta la hoja y el lector responde
`rows_cut`.

## 12. Voltaje y corte en derivaciones

El eje vertical de la imagen crece hacia abajo y el voltaje positivo va hacia arriba. El voltaje de cada
columna es la distancia del trazo a la línea base, dividida entre los píxeles que mide 1 mV en esa fila
(sección 9.7):

$$
v(x) = \frac{b(x) - y(x)}{k_r}, \qquad k_r = \texttt{mv\_rows}[r]
$$

```python
to_mv = 1.0 / mv_rows[r]
y = _interp_nan(tr.y[a:b])
v = (base - y) * to_mv
off = float(np.median(v))
lt = LeadTrace(name=lab, t=tt, v=v - off,
               v_top=(base - top) * to_mv - off, v_bot=(base - bot) * to_mv - off, ...)
```

A cada derivación se le resta su mediana para que la línea isoeléctrica quede en cero. Se guardan tres
versiones: el centro del trazo (`v`) y sus extremos superior e inferior (`v_top`, `v_bot`), que
conservan los picos del QRS para medir amplitudes y ejes. Cada derivación ocupa el mismo tiempo (2.5 s
en 3 × 4, 5 s en 6 × 2), no los mismos píxeles.

Para el modelo, `to_model_signals` remuestrea cada derivación a 500 puntos y agrega la última tira de
ritmo como `Extra(II)`. Es la misma conversión al entrenar y al predecir, de modo que el modelo ve lo
mismo en los dos casos.

## 13. Cuándo se niega a leer

| Motivo | Dónde | Condición |
|---|---|---|
| `no_grid` | `read_photo` → `find_grid` | Menos de 12 bloques con cuadrícula o menos de 8 % de la imagen |
| `no_traces` | `read_photo` | Menos de 3 filas de trazo |
| `rows_irregular` | `read_photo` | Separación máxima entre filas mayor a 1.6 veces la mínima |
| `rows_cut` | `read_photo`, `_assemble` | Seis filas con menos de dos completas, o filas de derivaciones de menos de 8.8 s |
| `layout_unknown` | `read_photo` | Número de filas sin formato, seis filas ambiguas o marcas de 3 × 4 en una hoja de 7 u 8 filas |
| `leads_incomplete` | `_assemble` | Menos de 12 derivaciones leídas |

`predict.py` agrega después dos compuertas propias: `no_beats` (frecuencia no medible o fuera de 25 a
250 lpm) y las de amplitud de `signal_quality.py`. La regla de fondo está escrita en el código: nombrar
mal las derivaciones es peor que pedir otra foto.

## 14. Distribución manual

Si la lectura automática falla en una hoja 3 × 4 con una tira de ritmo, el médico puede marcar en la web
las cuatro esquinas de la cuadrícula y las divisiones de filas y columnas. `_read_manual` endereza la foto
con una homografía (`cv2.getPerspectiveTransform` y `cv2.warpPerspective`), sigue cada fila dentro de la
franja marcada y corta las derivaciones donde el médico puso las divisiones. Si la cuadrícula no se ve,
la escala sale del ancho del recuadro marcado, que mide unos 265 mm.

## 15. Imágenes del procesamiento

`render_visuals` produce cuatro imágenes que la pantalla del estudio muestra en pestañas: `overlay` (las
derivaciones sobre la foto, cada una con su color), `grid` (el papel y las filas encontrados),
`waveforms` (la señal en mV contra segundos) y `calibration` (el inicio de la primera fila con el pulso
marcado y las escalas). Con ellas el médico ve cómo se leyó la hoja antes de confiar en el
prediagnóstico.

## 16. Cómo se probó

**Pruebas automatizadas.** `ai/tests/test_photo.py` tiene 23 pruebas; la corrida del 5 de octubre las
pasó todas, dentro de las 150 del módulo de IA, con 95 % de cobertura de `ecg_photo.py`.

| Prueba | Qué exige |
|---|---|
| `test_lo_que_no_es_ecg_se_rechaza` | Un retrato, un paisaje, ruido, una hoja en blanco y un documento de texto se rechazan con motivo |
| `test_papel_milimetrico_sin_trazo_no_es_ecg` | Una hoja en blanco con cuadrícula no se lee |
| `test_prueba3_es_6x2_con_ritmo`, `test_prueba5_es_3x4_con_dos_ritmos` | Las dos fotos de muestra se leen en su formato |
| `test_imagen_del_dataset_con_sus_pulsos` | La imagen del dataset se lee con sus pulsos |
| `test_hoja_sintetica_se_lee_en_su_formato` | Hojas sintéticas de varios formatos, con y sin pliegue |
| `test_hoja_a_2_5_mm_por_mv_con_tres_tiras_de_ritmo` | El formato del hospital: 3 × 4 + 3 a 2.5 mm/mV |
| `test_pulso_de_calibracion_de_cada_ganancia` | 2.5, 5 y 10 mm/mV leídos por sus pulsos |
| `test_hoja_doblada_se_lee_con_sus_derivaciones_en_su_lugar` | Hojas dobladas: formato, frecuencia y correlación con la señal dibujada |
| `test_la_distribucion_detectada_sirve_como_manual` | La distribución automática, devuelta como manual, da la misma lectura |
| `test_senales_para_el_modelo` | `to_model_signals` entrega 13 señales de 500 puntos |

**Banco sintético.** `synth_ecg_paper.py` genera hojas con respuesta conocida: el latido se arma con
ondas gaussianas y las derivaciones de los miembros salen de proyectar un vector cardiaco, así que los
intervalos y los ejes se conocen por construcción. La hoja se dibuja con papel de cuatro colores, pulso
de calibración, varios formatos y ganancias, y se «fotografía» sobre una mesa con perspectiva, giro, luz
despareja, sombra, desenfoque, ruido, compresión JPEG y, a veces, un pliegue. En 120 fotos sintéticas
(`--seed 7`) el lector leyó 69, 65 en su formato correcto y 4 mal nombradas; la versión anterior a la
regla de filas cortadas leía 98 pero nombraba mal 10. En las 65 bien leídas, el error mediano de la
frecuencia fue de 1.1 lpm.

**Fotos reales.** De las 20 fotos que los usuarios subieron desde la aplicación entre el 13 y el 23 de
septiembre, las dos que no eran electrocardiogramas se rechazaron por `no_grid`, y de 18 hojas se leyeron
14 en su formato correcto; las otras cuatro se rechazaron en vez de leerse mal. Las fotos tienen datos de
pacientes y no se versionan.

**Tiempo.** La lectura toma unos 3 s por foto en la PC de desarrollo (AMD Athlon 220GE de dos núcleos).
La etapa más cara es la búsqueda de la cuadrícula, con unos 600 bloques de FFT 2D: 1.6 a 2.9 s medidos el
5 de octubre con otras tareas en la máquina.

## 17. El lector anterior y por qué se reemplazó

Hasta el modelo 1.1.0, la imagen se leía con el pipeline de nueve capas (`ai/ecg_layered_analyzer.py`),
escrito para las imágenes del dataset: mismo lienzo, mismo formato 3 × 4 + ritmo y cuadrícula rosa en el
mismo lugar. La calibración (`ai/ecg_physical.py`) buscaba el pulso en el primer 12 % del ancho como un
componente conexo alto y delgado, y suponía siempre 10 mm/mV. Con fotos reales fallaba de tres maneras:
sin cuadrícula partía la foto entera en 12 recuadros (un rostro salió con prediagnóstico), otros formatos
quedaban con las derivaciones cruzadas y un pliegue se leía como trazo. Además, no podía leer la ganancia
de 2.5 mm/mV del hospital.

| Aspecto | Pipeline de capas (junio) | Lector actual (24 de septiembre) |
|---|---|---|
| Cuadrícula | Color rosa en un lugar fijo | Autocorrelación por bloques, cualquier color y ángulo |
| Sin cuadrícula | Partía la foto en 12 recuadros | Rechaza con `no_grid` |
| Trazo | Promedio de lo oscuro por columna | Seguimiento continuo con Viterbi |
| Formatos | 3 × 4 + 1 | 3 × 4 + 0 a 3 y 6 × 2 + 0 a 2 |
| Pulso | Componente conexo en el primer 12 %; 10 mm/mV fijo | Forma del pulso en cuatro ganancias, con regla de dos testigos |
| Perspectiva | No | Escala del tiempo por ventanas a lo largo de cada fila |

El pipeline de capas sigue en el repositorio y lo usa un modelo entrenado con `signal_source = "capas"`.

## 18. Limitaciones y mejoras posibles

- **Formatos.** No se leen 12 × 1 ni hojas con dos o más electrocardiogramas por página.
- **Pulso ausente.** Si ninguna fila tiene pulso, se supone 10 mm/mV. Una hoja a 2.5 mm/mV sin pulsos se
  leería con voltajes cuatro veces menores. La nota «voltaje por la cuadricula» lo deja ver al médico.
- **Pulso a 20 mm/mV.** Se busca, pero no hay pruebas con esa ganancia: el banco sintético cubre 2.5, 5 y
  10 mm/mV.
- **Derivaciones cruzadas.** No se comprueban las leyes de Einthoven y Goldberger (DII = DI + DIII,
  aVR + aVL + aVF = 0), que detectarían una fila asignada a la derivación equivocada.
- **Tiempo.** La búsqueda de la cuadrícula recorre todos los bloques en Python; con bloques en paralelo o
  una FFT por lotes bajaría de los 3 s.
- **Fotos reales pocas.** Los umbrales se midieron con 20 fotos y un banco sintético. La validación con
  el aplicativo del 19 al 30 de octubre aportará más.

## 19. Referencias

Bradski, G. (2000). The OpenCV library. *Dr. Dobb's Journal of Software Tools, 25*(11), 120–125.

Harris, C. R., Millman, K. J., van der Walt, S. J., Gommers, R., Virtanen, P., Cournapeau, D., Wieser, E.,
Taylor, J., Berg, S., Smith, N. J., Kern, R., Picus, M., Hoyer, S., van Kerkwijk, M. H., Brett, M.,
Haldane, A., del Río, J. F., Wiebe, M., Peterson, P., … Oliphant, T. E. (2020). Array programming with
NumPy. *Nature, 585*(7825), 357–362. https://doi.org/10.1038/s41586-020-2649-2

Khan, A. H., & Hussain, M. (2021). *ECG images dataset of cardiac patients* (V2) [Conjunto de datos].
Mendeley Data. https://doi.org/10.17632/gwbz3fsgp8.2

Otsu, N. (1979). A threshold selection method from gray-level histograms. *IEEE Transactions on Systems,
Man, and Cybernetics, 9*(1), 62–66. https://doi.org/10.1109/TSMC.1979.4310076

Reyna, M. A., Deepanshi, Weigle, J., Koscova, Z., Campbell, K., Seyedi, S., Elola, A., Bahrami Rad, A.,
Shah, A. J., Bhatia, N. K., Clifford, G. D., & Sameni, R. (2024). Digitization and classification of ECG
images: The George B. Moody PhysioNet Challenge 2024. *Computing in Cardiology, 51*, 1–4.

Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., Burovski, E.,
Peterson, P., Weckesser, W., Bright, J., van der Walt, S. J., Brett, M., Wilson, J., Millman, K. J.,
Mayorov, N., Nelson, A. R. J., Jones, E., Kern, R., Larson, E., … van Mulbregt, P. (2020). SciPy 1.0:
Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272.
https://doi.org/10.1038/s41592-019-0686-2

Viterbi, A. (1967). Error bounds for convolutional codes and an asymptotically optimum decoding
algorithm. *IEEE Transactions on Information Theory, 13*(2), 260–269.
https://doi.org/10.1109/TIT.1967.1054010
