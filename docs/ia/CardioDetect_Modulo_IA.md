# CardioDetect: módulo de inteligencia artificial

> **Nivel 2 de 3: ingeniería.** Este es el documento técnico del tema. El mismo tema está explicado para cualquier persona, con analogías, en `docs/niveles/basico/10-modulo-de-ia.md`, y analizado para maestría y doctorado en `docs/niveles/posgrado/10-modulo-de-ia.md`. **Estado al 6 de noviembre de 2026:** el modelo 1.2.0 sigue en servicio sin cambios y las cifras sin fuga de las secciones 11 y 12 siguen vigentes.

Documento técnico del módulo de IA al 27 de septiembre de 2026. Describe el modelo **1.2.0**, que el 24
de septiembre se desplegó en Azure como la imagen `cardio-ia:v4` y que sigue en servicio. Responsable
del módulo: Diego Elizalde. El 7 de octubre se amplió la sección 3 con las herramientas, las clases y
las funciones del código, y para qué se usa cada una.

El código está en la carpeta `ai/` del repositorio. Las rutas de archivo de este documento son
relativas a esa carpeta, salvo que digan otra cosa. Las cifras salen de los artefactos del propio
repositorio (`outputs/model/metrics.json`, los registros de `outputs/` y los documentos de
`docs/cambios/`), de corridas hechas el 24 de septiembre y de la evaluación extendida del 27
(`evaluate_model.py`, resultados en `outputs/model/evaluacion/`); cuando una cifra viene de una versión
anterior del modelo o de una partición con fuga, se dice.

**Lo que cambió el 27 de septiembre.** La evaluación extendida encontró que el dataset repite archivos
(927 imágenes, 490 distintas) y que la partición del entrenamiento metía copias de las imágenes de
prueba en el entrenamiento. Las cifras publicadas hasta el 24 (96.8 % de exactitud, sensibilidad de 1.0
para infarto) estaban infladas. El modelo no cambió; cambió lo que se sabe de él. Las secciones 4.1,
10.2, 11 y 12 tienen las cifras sin fuga, y la sección 19 responde las preguntas que un evaluador
experto puede hacer.

| Pregunta | Respuesta corta |
|---|---|
| ¿Qué hace? | Lee la foto de un ECG de 12 derivaciones impreso y lo clasifica en MI, HB, PMI o Normal, con mediciones (FC, PR, QRS, QT, QTc, ejes) y hallazgos por derivación |
| ¿Con qué datos? | *ECG Images of Cardiac Patients* (Khan et al., 2021): 927 imágenes, 490 ECG distintos (232 HB, 30 MI, 142 Normal, 86 PMI) |
| ¿Cómo lee la foto? | Visión clásica: cuadrícula por autocorrelación, seguimiento del trazo con programación dinámica, formato por número de filas, ganancia por el pulso de calibración |
| ¿Qué modelo? | XGBoost multiclase sobre 299 características (23 por cada una de 13 señales): 1 600 árboles de profundidad 4, η = 0.05, pesos de clase balanceados |
| ¿Qué tan bueno es, sin fuga? | Exactitud 0.903 ± 0.019 (validación cruzada 5 × 5 con ECG únicos); ROC-AUC macro 0.987 |
| ¿Por clase? | Sensibilidad HB 0.95, MI 0.60 (IC 95 % 0.41 a 0.77), Normal 0.95, PMI 0.81 |
| ¿Punto débil? | El infarto agudo: sólo 30 ECG distintos; con umbral de MI de 0.2 la sensibilidad sería 0.83 (sección 11.3) |
| ¿Cuánto tarda? | 3.1 s por foto de media; el clasificador, 13 ms |
| ¿Qué no se sabe? | Su exactitud en fotos reales con diagnóstico confirmado: ese conjunto no existe todavía |

## Contenido

1. Qué hace el módulo
2. Paradigmas y decisiones de fondo
3. Tecnologías, librerías, clases y funciones
4. Los datos
5. Procesamiento digital de la imagen, capa por capa
6. El pipeline anterior (capas 1 a 9) y por qué se reemplazó
7. Compuertas de validez: cuándo la IA se niega a responder
8. Mediciones clínicas
9. Características para el modelo
10. Construcción del modelo
11. Resultados del modelo 1.2.0
12. Validez: ¿aprende fisiología o atajos?
13. Hallazgos por derivación
14. El servicio de inferencia
15. Cómo se probó
16. Proceso de desarrollo y cronología
17. Limitaciones y trabajo pendiente
18. Cómo reproducir el modelo
19. Preguntas de un evaluador experto, con sus respuestas
20. Referencias

---

## 1. Qué hace el módulo

La IA recibe la foto de un electrocardiograma (ECG) de 12 derivaciones impreso en papel y devuelve un
prediagnóstico en cuatro clases: infarto agudo de miocardio (**MI**), latidos anormales o arritmia
(**HB**), historial o secuela de infarto (**PMI**) y **Normal**. Con la clase entrega también lo que
imprime un electrocardiógrafo en el encabezado del reporte (frecuencia, PR, QRS, QT, QTc y ejes), las
derivaciones donde algún valor se sale de lo normal y las imágenes del procesamiento, para que el
médico vea cómo se leyó la hoja.

La IA nunca da el diagnóstico final. CardioDetect sigue el paradigma humano en el ciclo
(*human-in-the-loop*, HITL): el médico autoriza, niega o corrige cada prediagnóstico, y sólo su
decisión queda como clase final del estudio.

El trabajo se divide en dos partes que no se mezclan:

1. **Visión.** Leer la foto: ubicar el papel milimétrico, seguir cada fila de trazo, reconocer el
   formato de la hoja, medir las escalas y convertir el trazo de píxeles a milivoltios contra
   segundos. Todo con procesamiento digital de imágenes clásico, sin redes neuronales.
2. **Clasificación.** Describir cada derivación con 23 números (estadísticos y clínicos) y pasar esas
   299 características a un clasificador XGBoost.

```mermaid
flowchart LR
  A[Foto del ECG] --> B[Cuadrícula<br/>ángulo y escala]
  B --> C[Filas de trazo<br/>Viterbi]
  C --> D[Formato y<br/>derivaciones]
  D --> E[Señal<br/>mV contra s]
  E --> F[Mediciones<br/>FC, QT, ejes]
  E --> G[299<br/>características]
  G --> H[XGBoost<br/>4 clases]
  G --> I[Hallazgos<br/>por z-score]
```

Cada etapa puede rechazar la foto. Si no hay papel milimétrico, si no aparecen las filas de trazo o si
el formato no se reconoce con seguridad, la IA responde 422 con el motivo y no da prediagnóstico
(sección 7).

### 1.1 Dónde corre y quién la llama

La IA es un servicio FastAPI (`serve.py`, ruta `POST /predict`) dentro de un contenedor de Azure
Container Apps (`ca-cardio-ia`, región Mexico Central). No tiene entrada desde internet: sólo la
alcanza el backend, por la red interna del entorno y con una clave de servicio en el encabezado
`X-Service-Key`. El backend recibe la foto que sube el médico en la web o el paciente en la app, la
guarda en Blob Storage, se la reenvía a la IA con un plazo de 20 segundos y guarda la respuesta con el
estudio.

### 1.2 Qué devuelve

| Campo | Contenido |
|---|---|
| `model_version` | Versión del modelo que respondió (`1.2.0`) |
| `predicted_class`, `confidence` | Clase más probable y la probabilidad de cada una de las cuatro |
| `measurements` | FC (lpm), RR, PR, QRS, QT, QTc de Bazett, Hodges y Fridericia (ms), ejes P, QRS y T (grados) |
| `anomalies` | Derivaciones con una medida a 3 o más desviaciones estándar de la clase Normal, con su recuadro en la foto |
| `signals` | La señal (t, mV) de las derivaciones con hallazgos y de DII, para graficarla |
| `calibration` | Escalas usadas: 25 mm/s, la ganancia de la hoja (mm/mV), segundos y milivoltios por píxel |
| `quality` | Si la señal pasa la compuerta de amplitud, el formato leído (`3x4+1`, `6x2+1`...) y las notas de la lectura |
| `layout` | Esquinas de la cuadrícula en la foto y divisiones de filas y columnas, para que el médico las corrija en la web |
| `visuals` | Hasta cuatro imágenes JPEG del procesamiento |
| `processing_ms` | Tiempo total de la lectura y la predicción |

### 1.3 Archivos

| Archivo | Qué hace |
|---|---|
| `ecg_photo.py` | Lector de fotos (1 563 líneas): cuadrícula, trazo, formato, escalas y derivaciones |
| `ecg_measure.py` | Mediciones: frecuencia, PR, QRS, QT, QTc y ejes |
| `signal_quality.py` | Compuerta de amplitud: ¿la señal leída tiene la amplitud de un ECG? |
| `build_features.py` | 299 características por imagen y `baseline.json` (media y desviación de la clase Normal) |
| `build_photo_dataset.py` | Lee el dataset con el mismo lector que las fotos, para entrenar |
| `train_model.py` | Entrena y evalúa XGBoost; escribe `model.pkl`, `metrics.json`, `importance.csv` y `confusion.png` |
| `predict.py` | `EcgPredictor`: de la foto al JSON de respuesta |
| `serve.py` | Servicio FastAPI (`POST /predict`, `GET /health`) |
| `ecg_grid.py` | Revisa la distribución que marca el médico; también es la capa 2 del pipeline anterior |
| `synth_ecg_paper.py`, `validate_photo_reader.py` | Banco de prueba: hojas sintéticas fotografiadas con respuesta conocida |
| `compare_features.py` | Mide el desfase entre las características de entrenamiento y las de servicio |
| `build_notebook.py` | Genera y ejecuta el notebook de defensa `notebooks/CardioDetect_Modelo_IA.ipynb` |

El pipeline anterior sigue en el repositorio y se usa si el modelo cargado dice `signal_source =
"capas"`: `ecg_layered_analyzer.py`, `ecg_physical.py`, `process_single_ecg.py`,
`build_ecg_dataset.py`, `ecg_inference.py` y `robust_preprocess.py`. Las herramientas de robustez son
`augment.py`, `validate_robustness.py`, `validate_dataset.py`, `validate_rows.py` y `quality.py`. Lo
superado desde junio vive en `legacy/`.

---

## 2. Paradigmas y decisiones de fondo

Ocho ideas guiaron el módulo. Explican por qué la foto se lee con geometría y no con una red neuronal,
por qué el sistema rechaza fotos en vez de adivinar y por qué la métrica que manda es la sensibilidad.

### 2.1 Visión clásica primero, aprendizaje automático después

El equipo separó el problema en dos etapas. La primera digitaliza la señal con procesamiento digital de
imágenes determinista (OpenCV y NumPy): cada paso es una operación conocida con parámetros explícitos.
La segunda clasifica con aprendizaje automático clásico (XGBoost) sobre características diseñadas a
mano. La alternativa era una red neuronal convolucional (CNN) que recibiera los píxeles y devolviera la
clase.

Se eligió la primera ruta por cinco razones. La primera son los datos: hay 928 imágenes rotuladas, y
las CNN sobre imágenes suelen necesitar decenas de miles de ejemplos para no memorizar el conjunto de
entrenamiento. La segunda es que el médico puede revisar el trabajo. Cada paso de la visión deja una
imagen (la cuadrícula ubicada, las derivaciones recortadas, el pulso de calibración) y cada
característica tiene sentido fisiológico, como `V2_st_level`, el desnivel del segmento ST en V2, en
milivoltios.

La tercera es el costo. Clasificar toma milisegundos en CPU y el modelo pesa 1.5 MB; no hace falta GPU,
y el servicio cumple el requisito RNF-05 (responder en menos de 5 s en CPU) en un contenedor común. La
cuarta es la trazabilidad: un error se rastrea hasta una etapa y un umbral concretos, mientras que en
una CNN queda repartido entre millones de pesos. La quinta es que una señal en milivoltios permite
medir la frecuencia, el QT o los ejes, cifras que una CNN que sólo clasifica no da.

El precio es que cada paso de la visión se diseñó a mano, con umbrales medidos en datos. Este documento
da cada umbral con su origen.

### 2.2 Reconstruir la señal en unidades físicas

Un ECG impreso sigue un estándar: el papel avanza a 25 mm/s y la ganancia es de 10 mm/mV. En la
cuadrícula, cada línea fina está a 1 mm y cada línea gruesa a 5 mm:

| Distancia en el papel | Tiempo (25 mm/s) | Voltaje (10 mm/mV) |
|---|---|---|
| 1 mm (línea fina) | 40 ms | 0.1 mV |
| 5 mm (línea gruesa) | 200 ms | 0.5 mV |
| 250 mm (una fila completa) | 10 s | |

Antes de clasificar, el módulo reconstruye el voltaje contra el tiempo. Así una amplitud o un desnivel
ST significan lo mismo en una foto tomada de cerca o de lejos, en un escaneo de 2 213 px o en una foto
de 4 000 px.

### 2.3 Guiarse por el papel milimétrico

Todo ECG impreso trae su propia regla: el papel milimétrico. Su periodicidad da tres cosas a la vez: el
ángulo de la hoja, la escala en píxeles por milímetro y una prueba de identidad. Una cara, un paisaje o
la captura de un chat no tienen una retícula cuadrada con el mismo paso en toda la zona. El lector
actual se construyó sobre esa idea el 23 de septiembre, después de que la foto de una cara saliera como
electrocardiograma: el lector anterior tomó una ceja por un trazo.

### 2.4 Rechazar antes que adivinar

En un sistema clínico, un prediagnóstico equivocado con confianza alta puede orientar mal al médico;
una foto rechazada sólo cuesta tomar otra. Por eso el lector falla cerrado: si duda del formato, de las
filas o de la escala, rechaza. La regla quedó escrita en el código: nombrar mal las derivaciones es
peor que pedir otra foto.

La decisión se midió. En el banco de 120 fotos sintéticas, la versión del 23 de septiembre leía 98 y
nombraba mal las derivaciones en 10. Con la regla de filas cortadas leyó 69, y las mal nombradas
bajaron a 4 (sección 15).

### 2.5 La misma ruta al entrenar y al predecir

El 17 de septiembre se descubrió que el modelo de junio recibía en producción características
calculadas con código más nuevo que el de su entrenamiento. Su exactitud real había caído de 0.978 a
0.806 y la sensibilidad para infarto de 1.0 a 0.812 (sección 12). Desde entonces, cualquier cambio en
la extracción obliga a reentrenar.

Desde el modelo 1.2.0 la regla se cumple por construcción. Las imágenes del dataset se leen con el
mismo lector que las fotos (`build_photo_dataset.py`) y la conversión a señales del modelo es una sola
función (`ecg_photo.to_model_signals`) para entrenar y para predecir. El archivo del modelo guarda con
qué lector se entrenó (`signal_source`), y `predict.py` usa ese mismo lector.

### 2.6 La sensibilidad manda

CardioDetect es una herramienta de tamizaje. Decir «Normal» a quien tiene un infarto puede costar una
vida; mandar a revisión a alguien sano cuesta una segunda mirada del médico, que en el flujo HITL
ocurre de todos modos. El equipo fijó como métrica de gobierno la sensibilidad (*recall*) por clase y
el F1 macro, no la exactitud, y entrenó con pesos de clase balanceados (ADR-005, con base en la
revisión de Araf, Idri y Chairi, 2024, sobre aprendizaje sensible al costo).

Medida sin la fuga de los archivos repetidos, la sensibilidad para infarto agudo es la cifra más
débil del modelo: 0.60 (IC 95 % de 0.41 a 0.77) con la regla de la clase más probable. La sección 11.3
explica por qué y qué se puede hacer con el umbral de decisión.

### 2.7 Desconfiar de los números altos

Una exactitud de 0.97 sobre escaneos limpios es un techo de laboratorio. El equipo la revisó con tres
herramientas: modelos de control que buscan atajos de adquisición (*shortcut learning*), un arnés que
degrada las imágenes y mide cuánto cae la lectura, y un banco de hojas sintéticas fotografiadas con
respuesta conocida. Al final se probó con las fotos reales que subieron los usuarios a la app
(secciones 12 y 15).

Esa desconfianza no bastó. El 27 de septiembre, dos imágenes de prueba con probabilidades idénticas
llevaron a descubrir que el dataset repite archivos y que la partición metía copias de las imágenes de
prueba en el entrenamiento. La exactitud sin esa fuga es de 0.90, no de 0.97 (sección 11). La
lección para el siguiente conjunto de datos es revisar duplicados por hash antes de partir, y partir
por paciente o por archivo, nunca por imagen.

### 2.8 Reproducibilidad

Todo artefacto se regenera con un comando. Las versiones de las librerías están fijadas en
`constraints.txt` desde el 21 de septiembre, porque el 18 una versión nueva de Starlette rompió las
pruebas del servicio sin que nadie tocara el código. Las particiones usan la semilla 42. El notebook de
defensa se genera con código (`build_notebook.py`), así que sus gráficas salen del cálculo y no de
celdas editadas a mano. El modelo viaja versionado dentro de la imagen del contenedor, y el
`Dockerfile` lo carga durante la construcción: un modelo roto falla al construir, no al arrancar en
Azure.

### 2.9 Resumen de decisiones

| Decisión | Se eligió | Alternativa | Por qué |
|---|---|---|---|
| Leer la señal | Procesamiento digital de imágenes clásico | Red que segmente el trazo (U-Net) | No hay un conjunto rotulado de trazos; cada paso se inspecciona |
| Clasificar | XGBoost sobre 299 características | CNN sobre la imagen o CNN 1D sobre la señal | 928 imágenes, interpretabilidad, CPU |
| Encontrar la cuadrícula | Autocorrelación 2D por bloques | Color rosa; transformada de Hough | El rosa se pierde en fotos de pantalla e impresiones en gris; Hough también encuentra renglones de texto |
| Seguir el trazo | Programación dinámica (Viterbi) | Centroide de los píxeles oscuros por columna | El centroide mezcla texto, cuadrícula y filas vecinas |
| Reconocer el formato | Número de filas, marcas impresas y forma del latido | Suponer siempre 3×4 + ritmo | Las hojas del hospital son 3×4 + 3 ritmos; otras son 6×2 |
| Escala de voltaje | Pulso de calibración buscado con 4 ganancias | Suponer 10 mm/mV | El equipo del hospital imprime a 2.5 mm/mV |
| Métrica | Sensibilidad por clase y F1 macro | Exactitud | Omitir un infarto cuesta mucho más que un falso positivo |
| Servir el modelo | FastAPI en Docker con `model.pkl` | ONNX Runtime | El cuello de botella es la visión (segundos); el árbol tarda milisegundos |

---

## 3. Tecnologías, librerías, clases y funciones

El módulo está escrito en Python y usa sólo librerías científicas estándar. No usa frameworks de
aprendizaje profundo (TensorFlow, PyTorch). El contenedor de producción corre Python 3.12
(`python:3.12-slim`); el entorno de desarrollo (`ai/.venv`) corre Python 3.14. Las versiones son las
fijadas en `constraints.txt`.

| Librería | Versión | Dónde se usa | Para qué |
|---|---|---|---|
| OpenCV (`opencv-python`; `-headless` en el contenedor) | 4.13.0.92 | Lector, pipeline anterior | Filtros, morfología, transformaciones geométricas, componentes conexos, umbral de Otsu, dibujo de las imágenes del procesamiento |
| NumPy | 2.4.4 | Todo el módulo | Arreglos de píxeles y de señal, FFT para la autocorrelación, interpolación |
| SciPy | 1.17.1 | Lector, mediciones, características | `find_peaks` (filas, latidos), asimetría y curtosis |
| Pillow | 12.2.0 | Entrada y salida | Abrir la foto respetando la orientación EXIF; codificar las imágenes en JPEG |
| matplotlib | 3.10.8 | Imágenes del procesamiento, notebook | Gráfica de las 12 derivaciones en mV contra segundos |
| NeuroKit2 | 0.2.13 | Características | Limpieza de la señal y detección de picos R |
| pandas | 2.3.3 | Dataset y características | La tabla de 299 características por imagen |
| scikit-learn | 1.8.0 | Entrenamiento | Particiones estratificadas, validación cruzada, métricas, pesos de clase, los modelos comparados |
| XGBoost | 3.3.0 | Clasificador | El modelo desplegado |
| joblib | 1.5.3 | Persistencia | Guardar y cargar `model.pkl` |
| SHAP | 0.52.0 | Notebook | Importancia de cada característica por clase |
| FastAPI, Starlette, Pydantic | 0.138.0, 1.3.1, 2.13.4 | Servicio | `POST /predict` y `GET /health` |
| Uvicorn | 0.49.0 | Servicio | Servidor ASGI |
| python-multipart | 0.0.32 | Servicio | Recibir la foto como formulario |
| pytest, pytest-cov, httpx | 9.1.0, 7.1.0, 0.28.1 | Pruebas | 150 pruebas automáticas y su cobertura |
| nbformat, nbconvert, ipykernel, seaborn | 5.10.4, 7.17.1, 7.2.0, 0.13.2 | Notebook | Generar y ejecutar el notebook de defensa |

En el teléfono, antes de la IA, trabaja el escáner de documentos de Google ML Kit
(`@infinitered/react-native-mlkit-document-scanner`), que se describe en la sección 5.1.

### 3.1 Funciones que hacen el trabajo

| Función | Dónde | Para qué |
|---|---|---|
| `cv2.resize` (`INTER_AREA`, `INTER_CUBIC`) | Imagen de trabajo | Llevar la foto a 2 000 px de lado mayor; área al reducir (no crea patrones falsos), cúbica al ampliar |
| `cv2.GaussianBlur` | Cuadrícula, tinta | Paso alto (imagen menos su versión borrosa) y fondo suave |
| `np.fft.fft2`, `ifft2`, `fftshift` | Cuadrícula | Autocorrelación 2D de cada bloque |
| `np.hanning` | Cuadrícula, escala | Ventana de Hann para que los bordes del bloque no creen frecuencias falsas |
| `cv2.dilate` | Cuadrícula | Encontrar máximos locales de la autocorrelación |
| `cv2.morphologyEx` (`MORPH_CLOSE`, `MORPH_OPEN`, `MORPH_BLACKHAT`) | Tinta, cuadrícula | Estimar el papel, quitar rectas largas, unir huecos cortos |
| `cv2.getStructuringElement` (`MORPH_RECT`, `MORPH_ELLIPSE`) | Tinta | Elementos de 35 mm de largo para rectas; elipses de 2.2 mm para el fondo |
| `cv2.connectedComponentsWithStats` | Cuadrícula, tinta | La zona de papel más grande; quitar motas de menos de 1 mm |
| `cv2.threshold` (`THRESH_OTSU`) | Tinta | Umbral automático entre papel y tinta |
| `cv2.getRotationMatrix2D`, `cv2.warpAffine` | Enderezado | Girar la hoja con fondo blanco |
| `cv2.getPerspectiveTransform`, `cv2.warpPerspective`, `cv2.perspectiveTransform` | Distribución manual, recuadros | Enderezar con cuatro esquinas; llevar recuadros a la foto original |
| `np.fft.rfft`, `irfft` | Escala | Espectro y autocorrelación de perfiles para medir el paso de la cuadrícula |
| `scipy.signal.find_peaks` | Filas, latidos, características | Máximos con altura y distancia mínimas |
| `np.interp` | Señal | Rellenar huecos del trazo y remuestrear a 500 muestras |
| `np.gradient` | Mediciones | Pendiente de la señal para detectar QRS y delinear ondas |
| `nk.ecg_clean`, `nk.ecg_peaks` | Características | Filtrar la señal y encontrar los picos R |
| `PIL.ImageOps.exif_transpose` | Entrada | Girar la foto como la tomó el teléfono |
| `cv2.polylines`, `cv2.putText` | Imágenes del procesamiento | Dibujar recuadros, trazos y nombres de derivación sobre la foto |

### 3.2 Por qué estas librerías

**OpenCV** tiene en C++ todas las operaciones que necesita el lector: morfología, transformaciones
geométricas, componentes conexos y umbrales. Es la librería de visión más usada y está disponible en
una versión sin interfaz gráfica para contenedores. **NumPy** da la FFT con la que se calcula la
autocorrelación de miles de bloques en segundos. **SciPy** aporta la detección de picos que usan tanto
el lector como las mediciones. **NeuroKit2** es una caja de herramientas publicada y validada para
señales fisiológicas (Makowski et al., 2021); se usó para no reescribir la limpieza y la detección de
picos R. **scikit-learn** es el estándar para particiones, validación cruzada y métricas. **XGBoost**
maneja valores faltantes sin imputar y entrena rápido en CPU con histogramas. **FastAPI** valida los
datos de entrada con tipos y publica su contrato OpenAPI.

Hubo un detalle de instalación que costó una imagen rota. `opencv-python` y `opencv-python-headless`
comparten el paquete `cv2`. El `Dockerfile` instalaba la versión sin interfaz y después desinstalaba la
normal, y esa desinstalación borraba los archivos compartidos: el servicio moría con
`ModuleNotFoundError`. Se corrigió el orden el 6 de septiembre y el `Dockerfile` ahora comprueba
`import cv2` durante la construcción.

### 3.3 Herramientas de trabajo

Las librerías de la tabla anterior corren dentro del código. Las herramientas de esta tabla sirvieron
para escribirlo, probarlo, empaquetarlo y ponerlo en servicio.

| Tecnología | Versión | Para qué se usó |
|---|---|---|
| Python | 3.12 en el contenedor, 3.14 en `ai/.venv` | Lenguaje de todo el módulo. Las anotaciones de tipo y `dataclasses` dan forma a los resultados que pasan de una etapa a otra |
| Entorno virtual (`ai/.venv`) | | Aislar las dependencias del módulo de las de la PC |
| pip con `constraints.txt` | | Instalar exactamente las versiones probadas. `requirements.txt` dice qué se necesita y `constraints.txt` con qué versión; se agregó el 21 de septiembre, después de que una versión nueva de Starlette rompiera las pruebas sin que nadie tocara el código |
| Docker | Imagen base `python:3.12-slim` | Empaquetar el servicio con el modelo. La construcción carga `EcgPredictor` como última prueba: si el modelo no carga, la imagen no se construye |
| Azure Container Apps | App `ca-cardio-ia`, ingreso interno | Ejecutar el contenedor en la nube; sólo el backend lo puede llamar |
| Jupyter (`nbformat`, `nbconvert`, `ipykernel`) | 5.10.4, 7.17.1, 7.2.0 | `build_notebook.py` arma el notebook de defensa celda por celda y lo ejecuta para que las tablas y gráficas salgan del código actual |
| GitHub Actions | | En cada push corre `pytest` con cobertura mínima de 58 %, construye la imagen y le hace una prueba de humo (`model_loaded: true`) |
| Git | | Versionar el código, `model.pkl` y `baseline.json`; el dataset y las salidas quedan fuera (`.gitignore`) |

### 3.4 Clases del módulo

El código del módulo es casi todo funciones. Las clases propias son pocas y casi todas son
`dataclass`: contenedores de resultados que viajan de una etapa a la siguiente sin lógica propia. Sólo
`EcgPredictor` guarda estado, el modelo cargado, para no leerlo del disco en cada petición.

| Clase | Archivo | Tipo | Para qué se usa |
|---|---|---|---|
| `GridField` | `ecg_photo.py` | `dataclass` | Guarda la cuadrícula encontrada: ángulo, centro y paso de cada bloque con cuadrícula, máscara de la zona con papel y fracción de la imagen que cubre |
| `TraceRow` | `ecg_photo.py` | `dataclass` | Una fila de trazo seguida de izquierda a derecha: línea base, centro y extremos del trazo en cada columna, primera y última columna, y continuidad |
| `LeadTrace` | `ecg_photo.py` | `dataclass` | Una derivación en unidades reales: tiempo en segundos, voltaje en mV (centro y extremos), recuadro en la imagen, fila y segundo de la hoja en que empieza |
| `PhotoRead` | `ecg_photo.py` | `dataclass` | El resultado del lector: si leyó (`ok`) o por qué no (`reason`, `detail`), formato, ganancia, derivaciones, filas y pulsos. Sus métodos `points_to_original` y `to_original` regresan puntos y recuadros a la foto original |
| `NotAnEcg` | `predict.py` | Excepción (hereda de `ValueError`) | Detener la predicción cuando la foto no se lee. Lleva el motivo y el mensaje en español que ven el médico y el paciente |
| `EcgPredictor` | `predict.py` | Clase con estado | Carga una vez el modelo y la línea base y predice cada foto (sección 14.1) |
| `GridLocation` | `ecg_grid.py` | `dataclass` | Dónde quedó la cuadrícula en el pipeline anterior (por color rosa o por el marco) y la homografía de la foto al lienzo |
| `LayoutError` | `ecg_grid.py` | Excepción (hereda de `ValueError`) | Rechazar una distribución manual imposible (esquinas fuera de la foto, divisiones cruzadas); el servicio responde 422 `invalid_layout` |
| `LayerResult` | `ecg_layered_analyzer.py` | `dataclass` | Resultado de las capas del pipeline anterior |
| `QualityScore` | `quality.py` | `dataclass` | Calificación de una extracción del pipeline anterior: cuadrícula, filas, pulsos y derivaciones con señal |

El módulo también crea objetos de clases de las librerías. Éstas son las que deciden algo:

| Clase | Librería | Dónde | Para qué se usa |
|---|---|---|---|
| `XGBClassifier` | XGBoost | `train_model.py`, `evaluate_model.py` | El clasificador: 400 rondas por clase (1 600 árboles), profundidad 4, η = 0.05, submuestreo de 0.8 en filas y columnas, `tree_method="hist"` |
| `LabelEncoder` | scikit-learn | `train_model.py` | Convertir las clases HB, MI, Normal y PMI en los enteros 0 a 3 que espera XGBoost |
| `StratifiedKFold`, `RepeatedStratifiedKFold` | scikit-learn | Entrenamiento y evaluación | Validación cruzada que conserva la proporción de clases en cada pliegue |
| `StratifiedGroupKFold` | scikit-learn | `evaluate_model.py` | Validación cruzada que deja todas las copias de un mismo archivo del mismo lado (agrupadas por MD5); con ella se midió el modelo sin fuga |
| `LogisticRegression`, `RandomForestClassifier`, `SVC`, `MLPClassifier`, `KNeighborsClassifier` | scikit-learn | `evaluate_model.py` | Los modelos con que se comparó XGBoost (sección 10.4) |
| `Pipeline`, `SimpleImputer`, `StandardScaler` | scikit-learn | `evaluate_model.py` | Imputar valores faltantes y escalar para los modelos que no aceptan NaN, dentro de cada pliegue para no filtrar información |
| `TreeExplainer` | SHAP | `train_model.py --shap`, `evaluate_model.py`, notebook | Contribución de cada característica a cada predicción |
| `FastAPI`, `UploadFile`, `JSONResponse` | FastAPI | `serve.py` | La aplicación web, el archivo recibido y las respuestas de error con el cuerpo del contrato |

### 3.5 Funciones propias, archivo por archivo

Las funciones del lector de fotos (`ecg_photo.py`, 41 funciones y métodos) se describen una por una
en el documento 07, sección 2, en el orden en que trabajan. Aquí están las de los demás archivos. Las
que empiezan con guion bajo son auxiliares internas de su archivo.

**`predict.py`, el núcleo de la inferencia**

| Función o método | Para qué se usa |
|---|---|
| `load_rgb(image_path)` | Abrir la foto con Pillow, girarla según su EXIF (`ImageOps.exif_transpose`) y devolverla como arreglo RGB |
| `EcgPredictor.__init__` | Cargar `model.pkl` con joblib (modelo, clases, orden de las columnas, versión y `signal_source`) y `baseline.json` |
| `EcgPredictor.predict(image_path, z_thresh=3.0, visuals, layout)` | Toda la cadena de la sección 14.1: lectura, mediciones, compuerta de amplitud, características, probabilidades, hallazgos y respuesta |
| `EcgPredictor._features_row` | Calcular las 299 características con la misma función del entrenamiento (`build_features.image_features`) |
| `EcgPredictor._anomalies` | Marcar un hallazgo cuando una característica de una derivación se aleja 3 desviaciones o más de la media de la clase Normal; guarda el z, el valor y el recuadro de la derivación |
| `_signals_to_long_df` | Pasar las señales del lector a la tabla larga de pandas que espera `image_features` |
| `_encode_visuals`, `_encode_arrays` | Reducir las imágenes del procesamiento y codificarlas en JPEG base64 para que viajen en el JSON |
| `main` | Predecir una foto desde la terminal (`python predict.py --image foto.jpg`) |

**`serve.py`, el servicio HTTP**

| Función | Para qué se usa |
|---|---|
| `get_predictor()` | Crear el `EcgPredictor` una sola vez por proceso y reutilizarlo |
| `_warmup()` | Cargar el modelo al arrancar, para fallar de inmediato si no está |
| `health()` | `GET /health`: estado, versión del modelo y si está cargado |
| `predict(image, study_id, visuals, layout, x_service_key)` | `POST /predict`: revisa la clave de servicio, el tipo y tamaño del archivo y la distribución manual; escribe la foto en un archivo temporal, predice y lo borra |
| `_error(status, code, message, detail, reason)` | Armar el cuerpo de error uniforme del contrato |

**`ecg_measure.py`, las mediciones clínicas (sección 8)**

| Función | Para qué se usa |
|---|---|
| `measure(leads, rhythm)` | Punto de entrada: frecuencia, RR, PR, QRS, QT, QTc (Bazett, Hodges y Fridericia) y ejes de P, QRS y T |
| `detect_qrs(v, fs, min_rr, rel)` | Encontrar los QRS como máximos de la energía de la pendiente (`np.gradient` y `find_peaks`) |
| `heart_rate(beats, fs)` | Frecuencia por la mediana de los intervalos R-R |
| `template(v, beats, rr, fs)` | Latido mediano alineado en el R, para medir sobre un latido limpio |
| `delineate(tpl, r, rr, fs)` | Inicio y fin del QRS, fin de T e inicio de P en el latido mediano |
| `extreme(v_top, v_bot)` | Señal con los picos completos: en cada columna, el extremo del trazo más alejado de la línea base |
| `_axis(i_val, avf_val)` | Eje eléctrico con DI y aVF mediante `atan2` (sección 8.6) |
| `_lead_beats`, `_shift_to` | Ubicar en cada derivación los latidos de la tira de ritmo y alinear su energía con la de referencia |
| `limb_consistency(leads)` | Qué tanto cumplen DI, DII y DIII la ley de Einthoven (DII = DI + DIII). Existe, pero ninguna otra parte del sistema la llama |

**`signal_quality.py`, la compuerta de amplitud (sección 7)**

| Función | Para qué se usa |
|---|---|
| `assess_quality(signals_physical, calibration_ok)` | Decidir si la señal leída tiene amplitud de ECG: pide 6 derivaciones o más con un pico a pico entre 0.15 y 8 mV y una mediana de 0.30 mV o más; devuelve el bloque `quality` de la respuesta |
| `_lead_ptps` | Pico a pico de cada derivación con datos |

**`build_features.py`, las características (sección 9)**

| Función | Para qué se usa |
|---|---|
| `statistical_features(v)` | Los 14 descriptores que siempre se pueden calcular: media, desviación, mínimo, máximo, pico a pico, RMS, mediana, rango intercuartil, asimetría, curtosis, energía, media del valor absoluto, cruces por cero y número de picos |
| `detect_rpeaks(v, fs)` | Picos R con NeuroKit2 (`ecg_clean`, `ecg_peaks`); si falla, con `scipy.signal.find_peaks` |
| `clinical_features(v, fs)` | Los 9 descriptores clínicos: frecuencia, número de latidos, media y desviación de los R-R, amplitudes de R, S, T y del QRS, y nivel del ST a 60 ms del punto J |
| `lead_features(v, t)` | Las 23 características de una derivación |
| `image_features(group)` | Las 299 de una imagen (13 señales × 23). La usan el entrenamiento y la predicción, así ambos calculan lo mismo |
| `estimate_fs(t_seg)` | Frecuencia de muestreo por el paso de tiempo mediano |
| `build(signals_csv, out_dir, limit)` | Recorrer el CSV largo del dataset y escribir `features.csv` |
| `write_baseline(feat_df, out_dir)` | Escribir `baseline.json` con la media y la desviación de cada característica en la clase Normal |

**`build_photo_dataset.py`, `train_model.py`, `compare_features.py` y `evaluate_model.py`, la construcción y la evaluación (secciones 10 a 12)**

| Función | Archivo | Para qué se usa |
|---|---|---|
| `read_one(path)` | `build_photo_dataset.py` | Leer una imagen del dataset con `read_photo` y `to_model_signals`; devuelve las señales o el motivo del rechazo. `main` la reparte en cuatro procesos |
| `label_from_filename(path)` | `build_photo_dataset.py` | Sacar la clase del nombre del archivo (`MI(12).jpg` → MI) |
| `load_features(path)` | `train_model.py` | Leer `features.csv`, quitar columnas vacías y separar características y clase |
| `main` | `train_model.py` | Partición 80/20, validación cruzada de 5 pliegues, pesos de clase balanceados, entrenamiento final, métricas, matriz de confusión e importancia; guarda `model.pkl` con la versión y `signal_source` |
| `holdout_images`, `evaluate` | `compare_features.py` | Medir cuánto cambia el modelo entre las características de entrenamiento y las calculadas como en el servicio (sección 12.2) |
| `md5_of`, `load(dedup)` | `evaluate_model.py` | Huella MD5 de cada archivo y carga del dataset con o sin copias repetidas |
| `repeated_cv(...)` | `evaluate_model.py` | Validación cruzada repetida 5 × 5, por imagen o agrupada por archivo |
| `wilson`, `clopper_pearson` | `evaluate_model.py` | Intervalos de confianza al 95 % de la exactitud (Wilson) y de cada sensibilidad (Clopper-Pearson, con `scipy.stats.beta`) |
| `sec_holdout`, `sec_cv`, `sec_dedup`, `sec_ablation`, `sec_models`, `sec_hparams`, `sec_learning_curve`, `sec_permutation`, `sec_shap`, `sec_duplicates`, `sec_parity`, `sec_rpeaks` | `evaluate_model.py` | Una función por análisis de las secciones 10 a 12; cada una escribe su JSON en `outputs/model/evaluacion/` |

**`ecg_grid.py`, la distribución manual y la capa 2 del pipeline anterior**

| Función | Para qué se usa |
|---|---|
| `validate_layout(layout, width, height)` | Revisar la distribución que manda la web (cuatro esquinas, divisiones de filas y columnas) y devolverla normalizada; lanza `LayoutError` si es imposible |
| `locate_grid(rgb, gray, black_thresh)` | Capa 2 del pipeline anterior: ubicar la cuadrícula por el color rosa o por el marco de la hoja |
| `pink_grid_box(rgb)` | Recuadro de filas y columnas con mucho rosa, el criterio original del dataset |
| `normalize_ink(gray)` | Llevar una foto al contraste de las imágenes del dataset |
| `manual_grid(rgb, gray, quad)` | Enderezar con las esquinas que marcó el médico, sin buscar nada |
| `layout_of`, `draw_grid_location` | Describir y dibujar la distribución que usó el pipeline anterior |
| `canonical_scale`, `scale_agrees` | Escala física del lienzo del dataset y si la que mide el pulso coincide con ella (±25 %) |

**Banco de prueba y herramientas de robustez (sección 15)**

| Función | Archivo | Para qué se usa |
|---|---|---|
| `simulate(hr, pr, qrs, qt, ...)` | `synth_ecg_paper.py` | 12 derivaciones sintéticas con frecuencia, intervalos y ejes conocidos |
| `render_sheet(signals, layout, ...)` | `synth_ecg_paper.py` | Dibujar la hoja: cuadrícula, trazo, pulsos y nombres, en 3 × 4 o 6 × 2 y con la ganancia pedida |
| `photograph(sheet, rng, ...)` | `synth_ecg_paper.py` | Simular la foto de celular: mesa y otras hojas detrás, giro, perspectiva, pliegue, luz despareja, sombra, desenfoque, ruido y compresión JPEG |
| `make_case(seed, ...)` | `synth_ecg_paper.py` | Un caso completo con su respuesta correcta |
| `run(n, seed, fold, severity)` | `validate_photo_reader.py` | Leer n casos sintéticos y comparar lo leído con la verdad |
| `rotate`, `brightness`, `blur`, `jpeg`, `perspective`, `downscale`, `illumination_gradient` | `augment.py` | Degradar una imagen de forma controlada para el arnés de robustez |
| `score_extraction(result, image_shape)` | `quality.py` | Calificar una extracción del pipeline anterior |

**El pipeline anterior (sección 6)**

Sigue en el repositorio para cargar modelos entrenados con él (`signal_source = "capas"`). Sus
funciones principales son `cap1_load_image` a `cap89_extract_signals` en `ecg_layered_analyzer.py`
(una por capa, del cargado de la imagen a la extracción de las señales), `detect_calibration_scale`,
`fallback_scale_from_grid` y `extract_signal_physical` en `ecg_physical.py` (escala física por el pulso
o por la cuadrícula), `process_one` en `process_single_ecg.py` (la cadena completa para una imagen,
con sus tres imágenes de depuración) y `preprocess` en `robust_preprocess.py` (limpieza de fotos de
baja calidad). `ecg_inference.py`, de junio, sólo lo usan `robust_preprocess.py` y el arnés de robustez, y
`build_ecg_dataset.py` construyó el dataset del pipeline anterior; ninguno de los dos interviene en el
servicio.

---

## 4. Los datos

### 4.1 El dataset de entrenamiento

El modelo se entrenó con el dataset *ECG Images of Cardiac Patients* (Khan, Hussain y Malik, 2021),
publicado en Mendeley Data. Es el único conjunto público encontrado con la misma modalidad que usa
CardioDetect: ECG de 12 derivaciones impresos en papel, fotografiados o escaneados, con su diagnóstico.

| Clase | Significado clínico | Imágenes en la carpeta | Usadas por el modelo 1.2.0 |
|---|---|---|---|
| Normal | ECG sin alteraciones | 284 | 284 |
| MI | Infarto agudo de miocardio | 239 | 239 |
| HB | Latido anormal o arritmia | 233 | 232 |
| PMI | Historial o secuela de infarto | 172 | 172 |
| Total | | 928 | 927 |

La carpeta trae además un archivo que no es un ECG (`ecg_visualization.png`), que se descarta por su
nombre. El lector de fotos no pudo leer una imagen, `HB(53).jpg`: encontró dos filas de trazo y un ECG
de 12 derivaciones tiene al menos tres. Quedaron 927.

Todas las hojas tienen el mismo formato: tres filas de cuatro derivaciones (I, aVR, V1, V4 / II, aVL,
V2, V5 / III, aVF, V3, V6) y una tira de ritmo de 10 s abajo. Se imprimieron a 25 mm/s y 10 mm/mV, con
un pulso de calibración al inicio de cada fila. Las imágenes miden 2 213 × 1 572 px y la cuadrícula
ocupa siempre el mismo lugar (x de 68 a 2 176, y de 283 a 1 517). El lector nuevo identificó 916 como
3×4 + 1 ritmo y 11 como 3×4 sin ritmo, porque en esas 11 no encontró la tira de abajo.

El desbalance aparente es moderado (284 imágenes Normal contra 172 PMI). Se controló con particiones
estratificadas, métricas macro (cada clase pesa igual) y pesos de clase balanceados.

**El dataset repite archivos.** El 27 de septiembre se calculó el MD5 de cada imagen y resultó que
muchas son copias idénticas de otras, con otro nombre:

| Clase | Imágenes usadas | Archivos distintos | Copias por archivo | Patrón de la numeración |
|---|---|---|---|---|
| HB | 232 | 232 | 1 | — |
| MI | 239 | 30 | 8 (uno tiene 7) | `MI(n)` = `MI(n+30)` = `MI(n+60)` … hasta ocho |
| Normal | 284 | 142 | 2 | `Normal(n)` = `Normal(n+142)` |
| PMI | 172 | 86 | 2 | `PMI(n)` = `PMI(n+86)` |
| Total | 927 | 490 | | |

Ningún archivo aparece en dos clases, así que las etiquetas no se contradicen, y no hay casi
duplicados fuera de las copias exactas (sección 11.1). El desbalance real es mucho mayor que el
aparente: 232 latidos anormales contra 30 infartos agudos distintos, casi 8 a 1. Como la partición del
entrenamiento se hizo por imagen, esta repetición metió copias de las imágenes de prueba en el
entrenamiento e infló las métricas publicadas hasta el 24 de septiembre. La sección 11 da las cifras
recalculadas sin esa fuga.

### 4.2 La limitación principal: escaneos limpios

Las imágenes del dataset son escaneos nítidos, sin sombras, perspectiva ni pliegues. La nitidez medida
como varianza del laplaciano fue de 11 464 en una imagen del dataset y de 1 103 en una foto real de
celular (`samples/Prueba3.jpg`): unas diez veces menos. Un modelo que sólo vio escaneos no conoce la
luz despareja ni el desenfoque de una foto. Por eso las métricas de la sección 11 son un techo de
laboratorio, y el lector de fotos se diseñó para entregar al modelo la misma señal venga de donde
venga.

### 4.3 Otras fuentes de datos

| Fuente | Qué es | Para qué se usó |
|---|---|---|
| Fotos reales de la app | 20 fotos que subieron usuarios entre el 13 y el 23 de septiembre; 18 son hojas de ECG, 2 no (una cara y la captura de un video) | Validar el lector y las mediciones contra lo que imprimió el equipo (sección 11.8). Viven en `ai/data/fotos_reales/`, fuera de git: traen el nombre del paciente en el encabezado |
| Hojas sintéticas | `synth_ecg_paper.py` dibuja hojas con señal conocida y simula la foto | Medir la lectura con respuesta conocida (sección 15.2) |
| ECG de la web | 8 imágenes de Wikimedia Commons con licencia abierta (`download_web_ecg.py`) | Probar el pipeline anterior en layouts y calidades distintas (junio) |
| PTB-XL (Wagner et al., 2020) | 21 799 registros de señal digital | Se descartó para entrenar: no son fotos. Quedó como validación externa futura de las características |

El equipo decidió no mezclar fuentes a ciegas. Apilar señal digital de PTB-XL con fotos habría
entrenado al modelo con dos modalidades distintas y ocultado el problema real, que es leer fotos.

---

## 5. Procesamiento digital de la imagen, capa por capa

El lector vigente es `ecg_photo.py`. Lee cualquier imagen (foto de celular, escaneo del dataset o
captura de pantalla) en diez pasos. Cada paso usa el resultado del anterior y casi todos pueden
rechazar la foto. Desde el modelo 1.2.0 es el único camino: las fotos y las imágenes de entrenamiento
pasan por el mismo código.

```mermaid
flowchart TD
  A[1. Captura y orientación EXIF] --> B[2. Imagen de trabajo<br/>2 000 px]
  B --> C[3. Cuadrícula por bloques]
  C -->|sin retícula| X1[no_grid]
  C --> D[4. Enderezado y escala]
  D --> E[5. Tinta del trazo]
  E --> F[6. Filas y seguimiento<br/>Viterbi]
  F -->|menos de 3 filas| X2[no_traces]
  F --> G[7. Formato de la hoja]
  G -->|dudoso| X3[layout_unknown]
  G --> H[8. Pulso y escalas<br/>de tiempo y voltaje]
  H --> I[9. Corte en derivaciones]
  I -->|menos de 12| X4[leads_incomplete]
  I --> J[10. Señales para el modelo]
```

| Paso | Función principal | Entra | Sale |
|---|---|---|---|
| 1 | `predict.load_rgb` | Archivo de imagen | Arreglo RGB con la orientación correcta |
| 2 | `working_image`, `grid_channel` | RGB original | Imagen de 2 000 px y el canal donde se ve la cuadrícula |
| 3 | `find_grid`, `_tile_lattice` | Canal de la cuadrícula | Ángulo, paso por bloque y máscara del papel |
| 4 | `derotate`, `estimate_px_per_mm` | Imagen y cuadrícula | Hoja enderezada y píxeles por milímetro |
| 5 | `trace_ink` | Hoja enderezada | Máscara binaria del trazo |
| 6 | `find_rows`, `track_row`, `trace_extent`, `_select_rows` | Máscara del trazo | Filas de trazo seguidas columna por columna |
| 7 | `choose_layout`, `lead_marks`, `morphology_switch` | Filas | Formato (`3x4`, `6x2`) y número de tiras de ritmo |
| 8 | `find_pulse`, `_row_spans`, `row_time_axis` | Filas y tinta | Ganancia, inicio y fin de cada fila, eje de tiempo por columna |
| 9 | `_assemble` | Todo lo anterior | 12 derivaciones y las tiras de ritmo en segundos y milivoltios |
| 10 | `to_model_signals` | Derivaciones | 500 muestras por derivación, en el formato del modelo |

### 5.1 Captura en el teléfono y orientación

La primera limpieza ocurre antes de que la foto salga del teléfono. La app del paciente abre el escáner
de documentos de Google ML Kit en modo completo, con una sola página y salida JPEG. El escáner detecta
los bordes de la hoja, corrige la perspectiva y recorta sólo el papel. Si el teléfono no tiene los
servicios de Google Play, la app cae a la cámara con recorte manual fijo en proporción 4:3, que es la
de un ECG impreso de 12 derivaciones; sin esa proporción el recorte salía cuadrado y cortaba
derivaciones. También se puede elegir una foto de la galería, y en la web se sube un archivo.

La IA abre la imagen con Pillow y aplica `ImageOps.exif_transpose`. Los teléfonos guardan la
orientación de la foto en los metadatos EXIF y no en los píxeles: sin ese paso, una foto tomada con el
teléfono vertical llegaría girada 90 grados.

### 5.2 Imagen de trabajo y canal de la cuadrícula

La foto se escala a 2 000 px en su lado mayor (`working_image`). Al reducir se usa interpolación por
área (`INTER_AREA`), que promedia los píxeles que se juntan; una interpolación más simple crearía
patrones de moiré al submuestrear una retícula periódica. Al ampliar se usa interpolación cúbica.

El tamaño fijo tiene una razón concreta. Una hoja de ECG mide unos 280 mm de ancho, así que en 2 000 px
queda cerca de 7 px por milímetro: las líneas finas se repiten cada ~7 px y las gruesas cada ~35 px.
Los dos pasos caen dentro del rango que busca el paso 3 (de 4 a 60 px). Con la foto original, que puede
medir de 1 200 a 4 000 px, el paso de las líneas cambiaría tanto que no habría un rango fijo. El factor
de escala se guarda para regresar después a las coordenadas de la foto.

La cuadrícula se busca en un solo canal (`grid_channel`):

$$
c(x, y) = \min\big(G(x, y),\ B(x, y)\big)
$$

Una cuadrícula rosa o roja sobre papel blanco baja el verde y el azul y deja alto el rojo. Una
cuadrícula gris baja los tres canales. El mínimo de verde y azul muestra las dos, y el trazo negro
aparece en todos los canales como lo más oscuro.

### 5.3 La cuadrícula por autocorrelación de bloques

Este paso decide si la imagen es un ECG. Busca el papel milimétrico como lo que es: una retícula
cuadrada, con el mismo paso en dos direcciones perpendiculares (`find_grid`).

1. **Paso alto.** Se resta al canal su versión suavizada con un filtro gaussiano de σ = 6 px. Lo que
   queda son las líneas y el trazo, sin los cambios lentos de iluminación.
2. **Bloques.** La imagen se recorre en bloques de 128 × 128 px con un paso de 64 px, así que cada
   punto cae en hasta cuatro bloques. Los bloques lisos (desviación estándar menor a 1) se saltan: son
   pared, mesa o fondo.
3. **Autocorrelación.** A cada bloque se le resta su media y se multiplica por una ventana de Hann 2D
   (el producto exterior de dos ventanas de Hann), que lleva los bordes a cero para que el corte del
   bloque no invente frecuencias. La autocorrelación se calcula con el teorema de Wiener-Khinchin, en
   el dominio de la frecuencia, y se normaliza por su valor en el origen:

$$
R = \mathcal{F}^{-1}\left\{\ \left|\mathcal{F}\{t \cdot w\}\right|^2\ \right\}, \qquad
\hat{R}(\Delta) = \frac{R(\Delta)}{R(0)}
$$

   Una retícula periódica produce en `R` otra retícula de picos, en los múltiplos de su paso. Un
   rostro, un paisaje o un renglón de texto no la producen.
4. **Vectores de la retícula.** Se buscan los máximos locales de `R` (puntos iguales a su dilatación
   de 3 × 3) dentro de un anillo de 4 a 60 px de radio. De los 8 más fuertes se busca un par que forme
   una retícula: longitudes parecidas (hasta 35 % de diferencia, porque la perspectiva o la mitad
   doblada de una hoja achatan los cuadros) y ángulo de 90° ± 8°. La calidad del bloque es el menor de
   los dos picos; el bloque cuenta si llega a 0.22. De cada bloque bueno se guardan su centro, su
   calidad, el ángulo del vector más horizontal y los dos pasos.
5. **Consenso.** El ángulo de la hoja es la mediana de los ángulos. Los bloques que se apartan más de
   6° se descartan, porque el papel comparte una orientación y los bloques sueltos (texto, tramas de la
   ropa, azulejos) no.
6. **Una sola hoja.** Con los bloques buenos se pinta una máscara, se cierra con un elemento de
   128 × 128 px y se conserva la mayor zona conexa: la hoja.
7. **Un solo paso.** El papel de ECG tiene un paso en toda la hoja, salvo lo que cambia por
   perspectiva. Se calcula la moda de los pasos en escala logarítmica (histograma con clases de 0.08)
   y se conservan los bloques cuyo paso se relaciona con ella por 0.2, 0.5, 1, 2 o 5, con 20 % de
   tolerancia. Esos factores existen porque un bloque puede engancharse con las líneas finas, con las
   gruesas (cinco veces más separadas) o con una de cada dos líneas finas.
8. **Decisión.** Si quedan menos de 12 bloques con retícula, o si la hoja cubre menos del 8 % de la
   imagen, no hay papel de ECG. La IA responde `no_grid`.

El equipo eligió la autocorrelación frente a dos alternativas. El color rosa, que usaba el pipeline
anterior, desaparece en una foto de pantalla o en una impresión en gris. La transformada de Hough
encuentra líneas rectas, pero también las encuentra en renglones de texto, en el borde de un monitor o
en una mesa. La autocorrelación no depende del color, tolera líneas punteadas o interrumpidas y exige
lo que sólo tiene el papel milimétrico: dos periodicidades iguales y perpendiculares. En un solo paso
da el ángulo, la escala y la prueba de que la imagen es un ECG. En las pruebas del 23 de septiembre, la
foto de una cara y la captura de un video salieron como `no_grid`.

### 5.4 Enderezado y escala en milímetros

**Enderezado** (`derotate`). La imagen se gira con el ángulo de la cuadrícula para que sus líneas
queden horizontales. El lienzo se agranda para no cortar las esquinas y el fondo nuevo se pinta blanco,
porque un fondo negro crearía tinta falsa. La máscara de la hoja se gira con la misma matriz usando
vecino más cercano. La matriz se guarda: con ella y el factor de escala del paso 2 se arma la
transformación que lleva cualquier punto de la imagen de trabajo a la foto original,

$$
H = \begin{bmatrix} M \\ 0\ \ 0\ \ 1 \end{bmatrix} \cdot \operatorname{diag}(f, f, 1)
$$

y su inversa permite dibujar los recuadros de las derivaciones sobre la foto que subió el usuario.

El enderezado es sólo un giro. La perspectiva no se corrige de golpe con una homografía, porque en una
hoja doblada cada mitad tiene su propia perspectiva. En su lugar, el lector mide la escala de forma
local más adelante: la línea base de cada fila se sigue por tramos (paso 6) y el paso de la cuadrícula
se mide en seis puntos de cada fila (paso 8).

**Escala** (`estimate_px_per_mm`). El paso dominante de los bloques no dice por sí solo cuántos
milímetros mide, porque un bloque pudo medir 1, 2, 3 o 4 líneas finas, o una gruesa (5 mm). Se arman
los cinco candidatos (el paso dividido entre 1, 2, 3, 4 y 5) y gana el más cercano, en escala
logarítmica, a una estimación previa:

- el ancho del papel entre 275 mm, porque la cuadrícula de un ECG de 12 derivaciones mide de 250 a
  290 mm; o
- si ya se leyeron las filas, su largo entre 255 mm, porque cada fila abarca 10 s (250 mm) más un
  pequeño margen. Si esta estimación y la de los bloques difieren más de 15 %, manda el largo de las
  filas.

Después se afina con el espectro (`_profile_period`). Se promedia el canal de la cuadrícula a lo largo
de cada eje dentro de la hoja y se le quita la tendencia con un promedio móvil de 31 px. Después se
aplica una ventana de Hann y se calcula la FFT con relleno de ceros a 16 veces el largo, que da
resolución de fracciones de píxel. Se buscan dos picos: el de las líneas finas, entre 0.88 y 1.12 veces
el candidato, y el de las gruesas, cerca de 5 veces. Si el pico fino es al menos la mitad de fuerte que
el grueso se usa ese; si no, el grueso entre 5. El resultado son dos escalas, horizontal y vertical, en
píxeles por milímetro.

Dos ejemplos reales, corridos el 24 de septiembre:

| Imagen | Paso de los bloques | Escala elegida | Ancho de la hoja a esa escala |
|---|---|---|---|
| `samples/dataset_MI_ejemplo.jpg` (escaneo del dataset) | 7.0 px | 7.00 px/mm (una línea fina por paso) | 286 mm |
| `samples/Prueba3.jpg` (foto de celular) | 28.0 px | 5.60 px/mm (una línea gruesa por paso) | 290 mm |

Hay una comprobación posterior. Cuando las filas ya se leyeron enteras (al menos tres, con largos a
menos de 5 % de su mediana), su largo da otra escala. Si difiere de la de la cuadrícula en más de 30 %,
la foto se vuelve a leer completa con la escala de las filas; eso pasa cuando se tomó una línea gruesa
por fina o cuando sólo se vio parte de la hoja. La relectura se hace una sola vez y sólo si con esa
escala el papel mide lo que mide una hoja de ECG (no más de 340 mm).

### 5.5 La tinta del trazo

El trazo se separa del papel y de la cuadrícula en `trace_ink`. Es el paso que más ajuste necesitó,
porque en una foto la cuadrícula gruesa puede salir casi tan oscura como el trazo.

1. **El papel.** Un cierre morfológico con una elipse de 2.2 mm (al menos 7 px) borra todo lo oscuro y
   delgado (líneas y trazo) y deja el brillo del papel en cada punto. Se suaviza con σ = 2 px.
2. **Contraste relativo.** En cada píxel se mide cuánto más oscuro es que el papel, en proporción:

$$
d(x, y) = 255 \cdot \frac{\text{papel}(x, y) - \text{gris}(x, y)}{\max\big(\text{papel}(x, y),\ 40\big)}
$$

   Una sombra multiplica el brillo del papel y de la tinta por el mismo factor, así que la proporción
   no cambia: la cuadrícula en la zona sombreada no pasa por trazo. El piso de 40 evita dividir entre
   casi cero en zonas muy oscuras.
3. **Umbral de Otsu.** Sobre los valores de `d` dentro de la hoja se calcula el umbral de Otsu (1979),
   que separa dos grupos maximizando la varianza entre ellos.
4. **Qué tan oscura está la cuadrícula.** Las líneas de la cuadrícula son las rectas que cruzan la
   hoja: se buscan con aperturas morfológicas de 30 mm, horizontales y verticales, sobre el mapa de
   contraste bajo (`d > 12`). Un QRS alto (15 a 20 mm) o un tramo plano del trazo no llegan a 30 mm. El
   nivel de la cuadrícula es el percentil 85 de `d` sobre esas rectas, sin los píxeles casi tan
   oscuros como el trazo. El nivel del trazo es el percentil 99.5 de `d`.
5. **Umbral final.** El trazo debe ser más oscuro que la cuadrícula:

$$
u = \max\big(u_{\text{Otsu}},\ 1.15\,g,\ g + 0.35\,(t - g),\ 18\big)
$$

   donde `g` es el nivel de la cuadrícula y `t` el del trazo. En algunos papeles la línea gruesa sale
   casi negra en la foto, y sin este término pasaría por trazo.
6. **Quitar rectas largas.** Una apertura con elementos de 35 mm, horizontal y vertical, encuentra las
   rectas que quedan en la máscara: la cuadrícula gruesa, los pliegues, los bordes de la hoja y las
   rayas separadoras. Se dilatan 3 × 3 px y se restan. Los 35 mm (1.4 s) son más largos que cualquier
   tramo plano de un trazo y más cortos que las líneas de la cuadrícula, que cruzan la hoja.
7. **Cruces con la cuadrícula.** Donde el trazo cruza una línea vertical gruesa, el pedazo de línea
   pegado al trazo pasa el umbral y deja un pico falso. Esas líneas se ven continuas de un lado a otro
   en el mapa de contraste bajo y se quitan de ahí. Sólo las verticales, porque una horizontal
   continua puede ser el propio trazo en su línea base. Y sólo si cubren a lo sumo el 30 % de las
   columnas: si la cuadrícula fina también se ve continua, quitarla cortaría el trazo cada milímetro.
8. **Motas.** Se quitan los componentes conexos de menos de 1 mm: puntos de la cuadrícula punteada y
   ruido.

El resultado es una máscara binaria del trazo. Durante el desarrollo se probó un umbral con histéresis
(conservar los píxeles débiles pegados a los fuertes), que es la técnica habitual para bordes; empeoró
la lectura en todas las pruebas y se quitó.

### 5.6 Filas de trazo y su línea base

**Dónde están las filas** (`find_rows`). Se suma la tinta de cada renglón de píxeles dentro de la hoja,
se suaviza con una ventana de 1.5 mm y se buscan picos de al menos 18 % del máximo, separados al menos
7 mm. Cada pico es una fila candidata. La separación normal entre filas es la mediana de las distancias
entre picos.

**La línea base de cada fila.** La hoja se divide en 8 franjas verticales. En cada franja, dentro de
±0.45 separaciones alrededor del pico, la línea base es el renglón con más tinta: el trazo pasa la
mayor parte del tiempo sobre la línea isoeléctrica, entre latido y latido. Las franjas con poca tinta
se saltan y las que se alejan más de 0.3 separaciones de la mediana se descartan (un QRS grande puede
mover el máximo). Con las franjas que quedan se interpola una línea base para cada columna. Esa línea
no es recta: sigue la inclinación que deja la perspectiva y el quiebre de un pliegue.

### 5.7 Seguimiento del trazo con programación dinámica

Leer la señal es encontrar, para cada columna, la altura del trazo. El pipeline anterior promediaba
todos los píxeles oscuros de la columna, y en una foto eso mezcla letras, restos de cuadrícula y el QRS
de la fila vecina. El lector actual trata el problema como la búsqueda del camino más barato a través
de la imagen, que se resuelve con programación dinámica al estilo del algoritmo de Viterbi (Viterbi,
1967). Está en `track_row`.

**Banda de búsqueda.** Para la fila con línea base `b`, se busca entre el 80 % del camino hacia la fila
de arriba y el 80 % hacia la de abajo, sin pasar de 25 mm hacia cada lado.

**Estados.** En cada columna `x`, los estados posibles son los tramos de tinta de esa columna dentro de
la banda (cada tramo es un par `(t, u)`: su renglón superior e inferior; los huecos de hasta 2 px se
unen) más un estado «sin tinta».

**Costos.** Pasar del tramo `j` de la columna anterior al tramo `i` de la actual cuesta el hueco
vertical entre ellos, que es cero si se tocan. Se suma una penalización leve por alejarse de la línea
base, que sólo desempata. El estado «sin tinta» cuesta 1.2 por columna y conserva la última posición:

$$
C_x(i) = \min_j \Big[\, C_{x-1}(j) + \max\big(0,\ t_i - u_j - 1,\ t_j - u_i - 1\big) \Big]
        + 0.01 \left| \tfrac{t_i + u_i}{2} - b_x \right|
$$

$$
C_x(\varnothing) = \min_j C_{x-1}(j) + 1.2
$$

**Retroceso.** Al llegar a la última columna se toma el estado más barato y se sigue hacia atrás el
camino que lo produjo. Para cada columna quedan el centro del trazo `y`, su extremo superior y su
extremo inferior. Las columnas recorridas en el estado «sin tinta» quedan vacías y se interpolan
después.

El estado «sin tinta» es lo que permite cruzar huecos, como la tinta que se borró al quitar una recta
de la cuadrícula o un reflejo, sin saltar a otra fila. Su costo (1.2 por columna) es mayor que un salto
de un píxel, así que el camino prefiere seguir tinta conectada; pero un hueco de varias columnas sale
más barato que saltar 20 px a un renglón de texto.

**Continuidad.** Se mide qué fracción de las columnas tiene un tramo que toca al de la columna anterior
(con ±2 px de holgura). Un trazo es una línea continua y un renglón de texto son letras sueltas. Medido
en fotos: los trazos dan de 0.94 a 1.00 y los renglones de texto de 0.84 a 0.89. El umbral quedó en
0.93.

**Extensión real** (`trace_extent`). El seguimiento también entra a los márgenes, donde sólo encuentra
pedazos de cuadrícula. La extensión real de la fila es el tramo más largo donde casi todas las columnas
tienen un trazo delgado (menos de 12 mm de alto) y cerca de la línea base (a menos de 3 mm). El trazo
vuelve a su línea base en cada latido; una línea de la cuadrícula no. Los huecos de hasta 40 mm con el
trazo a la misma altura en los dos extremos se cuentan como trazo: son tramos planos que se borraron
junto con las rectas largas. Los cortes de hasta 15 mm (la marca de cambio de derivación, el nombre
impreso, un reflejo) se unen.

### 5.8 Qué filas son trazo

Cada fila seguida se mide (`row_quality`) y se filtra (`_select_rows`):

| Medida | Umbral | Qué descarta |
|---|---|---|
| Largo seguido | 20 mm o más | Fragmentos |
| Cobertura (columnas con trazo) | 0.5 o más | Filas casi vacías |
| Dentro del papel | 0.3 o más | Renglones fuera de la cuadrícula, como el encabezado |
| Continuidad | 0.93 o más | Renglones de texto (0.84 a 0.89 medido) |
| Delgadez (columnas con trazo de 1 mm o menos) | 0.4 o más | Letras, que miden 2 a 3 mm de alto en casi todas las columnas |
| Alcance (percentil 99.5 de la distancia a la línea base) | 1.2 mm o más | Filas planas, sin QRS |

Después se resuelven los choques. Si dos filas quedan a menos de 0.8 veces la separación normal, sobra
una; las filas reales medidas están a 0.9 o 1.0. Gana la que más parece trazo según el producto de su
cobertura, su continuidad, su largo (hasta 250 mm) y su alcance (hasta 5 mm). Un renglón de texto o el
borde de la cuadrícula no tienen QRS y pierden. En el borde de arriba o de abajo, una fila mucho más
corta que las demás se descarta: suele ser el renglón del encabezado o del pie («25 mm/s 10 mm/mV...»).

Dos rechazos salen de aquí:

- **`no_traces`**: quedaron menos de 3 filas. Un ECG de 12 derivaciones tiene al menos 3.
- **`rows_irregular`**: la mayor separación entre filas pasa de 1.6 veces la menor. Falta leer alguna
  fila, y si se siguiera, los nombres de las derivaciones de abajo saldrían corridos.

### 5.9 El formato de la hoja

Las derivaciones sólo se pueden nombrar si se conoce el formato. El lector lo decide por el número de
filas (`choose_layout`):

| Filas | Formato | Filas de derivaciones | Tiras de ritmo |
|---|---|---|---|
| 3 | 3×4 | 3 | 0 |
| 4 | 3×4 | 3 | 1 (el formato del dataset) |
| 5 | 3×4 | 3 | 2 |
| 6 | 3×4 o 6×2 | 3 o 6 | 3 o 0 (se decide abajo) |
| 7 | 6×2 | 6 | 1 |
| 8 | 6×2 | 6 | 2 |

En 3×4 las filas son I, aVR, V1, V4 / II, aVL, V2, V5 / III, aVF, V3, V6, cada derivación durante
2.5 s. En 6×2 son I, V1 / II, V2 / III, V3 / aVR, V4 / aVL, V5 / aVF, V6, cada una durante 5 s.

El formato 12×1 (una derivación por fila) no se lee. Las filas quedan tan juntas que los QRS se
enciman, y cualquier fila perdida cambiaría el nombre de todas las de abajo.

**Seis filas.** Con 6 filas hay dos lecturas posibles: 3×4 con tres tiras de ritmo (el formato del
electrocardiógrafo del hospital) o 6×2 sin ritmo. En 3×4 + 3, las tres filas de arriba cambian de
derivación a 1/4 y 3/4 del ancho y las de abajo son tiras continuas; en 6×2, todas cambian sólo a la
mitad. Dos pistas independientes deciden:

1. **Marcas impresas** (`lead_marks`). Donde empieza cada derivación, los equipos imprimen una raya
   vertical o el nombre («aVR», «V1») fuera del trazo. Se mide la tinta que hay fuera del trazo en una
   ventana de 7 mm alrededor de cada posición y se compara con la de posiciones de control (1/8, 3/8,
   5/8 y 7/8 del largo), donde ningún formato cambia de derivación. Hay marca si esa tinta llega a 6 mm
   y a cuatro veces la de control. Esta pista no depende de la amplitud del trazo, y por eso sirve a
   2.5 mm/mV, donde los latidos miden 2 o 3 mm y casi no se distinguen.
2. **Forma del latido** (`morphology_switch`). A cada lado de la posición se calcula el latido mediano
   (alineado en el máximo de la energía de la pendiente) y se comparan. Hay cambio de derivación si su
   correlación es menor que 0.7 o si una amplitud es más de 1.8 veces la otra. La correlación atrapa
   el caso de aVR, que sale invertida respecto a DI aunque tenga la misma amplitud.

Con las dos se arma un puntaje:

$$
s = \big(m_{\text{arriba}}(\tfrac14, \tfrac34) - m_{\text{abajo}}(\tfrac12)\big)
  + \big(f_{\text{arriba}}(\tfrac14, \tfrac34) - f_{\text{abajo}}(\tfrac12)\big)
$$

donde `m` es la fracción de posiciones con marca y `f` la fracción con cambio de forma. Si `s` es 0.45
o más, la hoja es 3×4 + 3 ritmos; si es −0.3 o menos, es 6×2. En medio no se adivina y la IA responde
`layout_unknown`. Los dos umbrales se midieron en 24 hojas sintéticas de 6 filas.

Dos reglas más evitan errores de nombre:

- Con 6 filas, si menos de 2 se ven completas (85 % de los 250 mm), las posiciones de 1/4, 1/2 y 3/4 no
  caen donde deben y las pistas no sirven. La IA responde `rows_cut`.
- Con 7 u 8 filas el formato sería 6×2 con ritmo. Pero si las filas de arriba traen marcas de 3×4, sobra
  una fila (un renglón del pie que pasó como trazo) y los nombres saldrían cruzados. Se rechaza con
  `layout_unknown`.

### 5.10 El pulso de calibración y la ganancia

Al inicio de cada fila el electrocardiógrafo imprime un pulso: un rectángulo de 1 mV de alto y 200 ms
(5 mm) de ancho, trazado como contorno. Con la ganancia normal mide 10 mm de alto, pero hay equipos que
imprimen a 5, 20 o 2.5 mm/mV. El electrocardiógrafo Mindray del hospital del que vienen las fotos
reales imprime a 2.5 mm/mV; si el lector supusiera 10 mm/mV, todos los voltajes saldrían cuatro veces
más chicos y el modelo vería un ECG casi plano.

`find_pulse` busca el pulso por su forma en la máscara de tinta, en una ventana de 15 mm antes y 15 mm
después del inicio del trazo, probando las ganancias en orden de frecuencia: 10, 5, 20 y 2.5 mm/mV.
Para cada ganancia `g`:

1. Toma la línea base en ese punto de la fila (con perspectiva la fila no está a la misma altura en
   toda la hoja, y un pulso de 2.5 mm no tolera ni 2 mm de error).
2. Busca bordes: columnas con tinta en al menos el 80 % de la franja entre el 15 % y el 65 % del alto
   esperado. Agrupa columnas vecinas; un borde mide a lo sumo 1.2 mm de ancho.
3. Busca un par de bordes que formen el pulso (`_pulse_between`). Deben estar separados de 1.5 a 7.5 mm y
   tener la parte de arriba a la misma altura. Entre ellos debe haber una meseta horizontal que cubra al
   menos la mitad del ancho; el alto debe ser de 0.7 a 1.2 veces `g` milímetros y el interior debe estar
   casi vacío (a lo sumo 25 % de tinta).
   La meseta sólo necesita la mitad porque quitar las rectas verticales de la cuadrícula le abre huecos
   cuando cae sobre una.

La ganancia de la hoja sale de los pulsos de todas las filas (`_assemble`). Primero se descartan los
pulsos cuyo alto, dividido entre su ganancia, no coincide a 25 % con la escala vertical de la
cuadrícula. Gana la ganancia más repetida. Una ganancia distinta de 10 mm/mV exige al menos dos pulsos
que coincidan, porque un solo «pulso» chico puede ser una onda T. Si no hay pulsos, se usa 10 mm/mV con
la escala de la cuadrícula.

### 5.11 Inicio y fin de cada fila

`_row_spans` decide dónde empieza y dónde termina el trazo útil de cada fila:

1. El trazo empieza 1 mm después del pulso. Las filas sin pulso no pueden empezar antes de la mediana
   del final de los pulsos de las demás.
2. Entre el pulso y el trazo suele haber un hueco, a veces con el nombre de la derivación encima. Si
   después del pulso hay un pie corto y luego un hueco de 0.8 mm, el trazo empieza después del hueco;
   después se avanza hasta la primera ventana de 3 mm con tinta en al menos el 60 % de sus columnas.
3. Los equipos imprimen las filas alineadas. Dentro de cada bloque (filas de derivaciones y tiras de
   ritmo), la fila cuyo inicio o final se aparta más de 4 mm de la mediana se lleva a la mediana. Si el
   bloque no se pone de acuerdo consigo mismo, manda la mediana de toda la hoja.
4. Una fila partida por una sombra, un dedo o un pliegue no llega a los 10 s. Cortarla por tiempo
   desde donde empieza lo visible correría las derivaciones. Por eso toma el inicio y el fin de la fila
   completa más cercana: su trazo sigue ahí aunque tenga huecos, y si falta de verdad, la derivación
   sale vacía.

### 5.12 Escala del tiempo, columna por columna

En los formatos que se leen, cada fila abarca 10 s. El largo de las filas, ya igualado, da los píxeles
por segundo e incluye el efecto medio de la perspectiva a lo largo de la fila. Se usa si las filas
coinciden entre sí (desviación menor a 6 % de la mediana) y con la cuadrícula (a menos de 20 %); si no,
manda la cuadrícula. Si las filas de derivaciones se ven de menos de 8.8 s (88 % de los 10 s), algo
tapa o corta la hoja: la IA responde `rows_cut`, salvo que el médico haya marcado las divisiones.

Con perspectiva, un milímetro del lado lejano de la hoja ocupa menos píxeles que uno del lado cercano.
Si la escala fuera una sola para toda la fila, los latidos del lado lejano saldrían más rápidos. Por
eso `row_time_axis` mide el paso de la cuadrícula en seis ventanas a lo largo de cada fila:

1. En cada ventana toma el canal de la cuadrícula en una franja alrededor de la línea base y reemplaza
   el trazo por el color del papel (percentil 90), para que no aporte al perfil.
2. Promedia por columnas y mide el paso con `_comb_period`: quita las variaciones más lentas que 8 mm,
   calcula la autocorrelación del perfil con la FFT y prueba 241 pasos candidatos entre 0.85 y 1.15
   veces la escala esperada. Cada candidato `P` se califica con el promedio de la autocorrelación en
   sus múltiplos (líneas cada 1 mm) o en los múltiplos de `5P` (líneas cada 5 mm). El paso verdadero
   hace coincidir todos los múltiplos a la vez, así que la estimación es fina aunque las líneas de 1 mm
   casi no se vean.
3. Con las ventanas confiables (calidad mayor a 0.15; al menos tres), el paso de cada columna se
   interpola entre los puntos medidos. Se interpola por tramos y no con una recta, porque en una hoja
   doblada la escala cambia de golpe en el pliegue. Los puntos que se apartan más de 4 % de sus
   vecinos se descartan.

Con el paso `p(x)` en píxeles por milímetro, el tiempo de cada columna es la suma de lo que dura cada
columna anterior, reescalada para que la fila sume exactamente 10 s:

$$
t(x) = \frac{10\ \text{s}}{T} \sum_{x' = x_a}^{x - 1} \frac{1}{25 \cdot p(x')}, \qquad
T = \sum_{x' = x_a}^{x_b} \frac{1}{25 \cdot p(x')}
$$

### 5.13 Voltaje y corte en derivaciones

**Voltaje.** El eje vertical de la imagen crece hacia abajo y el voltaje positivo va hacia arriba, así
que el voltaje de cada columna es la distancia del trazo a la línea base, invertida y dividida entre
los píxeles que mide 1 mV en esa fila:

$$
v(x) = \frac{b(x) - y(x)}{k_r}
$$

`k_r` sale del pulso de calibración de la fila, o de la mediana de los pulsos, o de la cuadrícula por
la ganancia si no hubo pulsos. A cada derivación se le resta después su mediana, para que la línea
isoeléctrica quede en cero.

Se guardan tres versiones de la señal. `v` usa el centro del trazo. `v_top` y `v_bot` usan sus extremos
superior e inferior. El centro de un trazo grueso recorta los picos del QRS; los extremos los
conservan, y las mediciones los usan para medir amplitudes y ejes.

**Corte.** Cada derivación ocupa el mismo tiempo (2.5 s en 3×4, 5 s en 6×2), no los mismos píxeles: con
perspectiva, el lado lejano de la hoja es más corto. Los cortes se hacen donde el eje de tiempo de la
fila cruza `k · T / n`. Si el médico marcó dónde cambia la derivación, mandan sus marcas. Cada
derivación guarda su recuadro en la imagen de trabajo (para dibujarlo en la foto) y el segundo de la
hoja en que empieza, un reloj común a todas las filas que usan las mediciones.

Las filas que sobran bajo las de derivaciones son tiras de ritmo. La última se nombra `Extra(II)`,
porque en los formatos que se leen la tira de abajo suele ser DII; el lector nuevo no verifica cuál
derivación es.

Una derivación con poco trazo visible (menos de 40 % de sus columnas) no se rechaza: se anota en las
notas de calidad. En las imágenes limpias del dataset eso pasa cuando el seguimiento se pierde tras una
raya separadora, y el modelo se entrenó así; las fotos tapadas de verdad ya salieron como `rows_cut`.
Si al final hay menos de 12 derivaciones, la IA responde `leads_incomplete`.

### 5.14 Señales para el modelo

`to_model_signals` lleva cada derivación a 500 muestras repartidas de forma uniforme en su tiempo, por
interpolación lineal, y agrega la tira de ritmo de abajo como `Extra(II)`. El formato es el mismo que
usaba el pipeline anterior (`derivacion, sample_idx, t_seg, voltage_mV`), así que `build_features.py`
no cambió. Como 500 muestras cubren tiempos distintos, la frecuencia de muestreo efectiva también
cambia:

| Señal | Duración | Frecuencia efectiva |
|---|---|---|
| Derivación de un 3×4 | 2.5 s | 200 Hz |
| Derivación de un 6×2 | 5 s | 100 Hz |
| Tira de ritmo | 10 s | 50 Hz |

La misma función convierte las imágenes del dataset al entrenar y las fotos al predecir.

### 5.15 Cuando el médico corrige la distribución

Si la lectura automática se equivocó, el médico puede corregirla en la web: arrastra las cuatro
esquinas de la cuadrícula y las líneas que separan filas y columnas, y pide un nuevo análisis (`POST
/studies/:id/reanalyze`). La web recibe esa distribución en el campo `layout` de la respuesta
(`layout_for_web`), sólo para hojas 3×4 + 1 ritmo, que es el formato que sabe acomodar a mano.

`ecg_grid.validate_layout` revisa lo que manda la web antes de usarlo. Las cuatro esquinas deben caer
dentro de la foto (con 5 % de holgura) y formar un cuadrilátero convexo de al menos 5 % del área. Las
tres divisiones de filas y las tres de columnas deben ir en orden, y cada franja debe medir al menos 5
% del total. Si algo falla, la IA responde `invalid_layout`.

Con una distribución válida, `_read_manual` no detecta la cuadrícula. Endereza la foto con las cuatro
esquinas mediante una homografía (`warpPerspective`) a 2 000 px de ancho. Mide la escala con la
cuadrícula si se ve; si no, supone que el recuadro mide 265 mm de ancho. Después sigue cada fila dentro
de la franja marcada y corta las derivaciones donde el médico puso las divisiones. La calidad de la
respuesta dice `grid: "manual"`. El análisis manual es opcional, corre sólo si el médico lo pide y no
aplica a un estudio ya validado.

### 5.16 Imágenes del procesamiento

Con cada respuesta van hasta cuatro imágenes (`render_visuals`), reducidas a 1 600 px de ancho y
codificadas en JPEG con calidad 82:

| Imagen | Qué muestra |
|---|---|
| `overlay` | La foto con el recuadro y el nombre de cada derivación y el trazo seguido en verde |
| `grid` | El borde del papel milimétrico encontrado, la línea base de cada fila y el formato leído |
| `waveforms` | Las 12 derivaciones y la tira de ritmo como señal en mV contra segundos |
| `calibration` | Ampliación del inicio de la primera fila con el pulso marcado y las escalas usadas |

El backend las guarda con el estudio y la web las muestra en la galería del estudio. Son la forma en
que el médico comprueba que la IA leyó la hoja que él ve.

### 5.17 Parámetros del lector

Los valores de esta tabla se compararon el 27 de septiembre con las constantes y el código de
`ecg_photo.py` (`TILE_MIN_SCORE`, `MIN_GRID_TILES`, `MIN_GRID_FRACTION`, `GAINS_MM_PER_MV`, `MIN_ROW_MM`,
`MIN_CONTINUITY` y las demás) y coinciden. Un detalle que no está en la tabla: al buscar los picos de
la autocorrelación de un bloque, sólo cuentan los que superan 0.8 veces la calidad mínima (0.176).

| Parámetro | Valor | Origen |
|---|---|---|
| Lado mayor de la imagen de trabajo | 2 000 px | Deja la línea fina en ~7 px y la gruesa en ~35 px |
| Bloque y paso de búsqueda de la cuadrícula | 128 px, 64 px | Varios cuadros de 5 mm por bloque; cada punto en cuatro bloques |
| Paso buscado en un bloque | 4 a 60 px | Cubre línea fina y gruesa a la escala de trabajo |
| Calidad mínima de un bloque | 0.22 | Constante del código (`TILE_MIN_SCORE`); con ella la cara y la captura de video de las pruebas salieron como `no_grid` |
| Bloques y superficie mínimos | 12 bloques y 8 % de la imagen | Condición de rechazo `no_grid` (`MIN_GRID_TILES`, `MIN_GRID_FRACTION`) |
| Tolerancias de la retícula | ángulo 90° ± 8°, longitudes ± 35 %, orientación común ± 6° | Perspectiva y hojas dobladas |
| Elipse del fondo | 2.2 mm | Más ancha que un trazo y que una línea gruesa |
| Umbral mínimo de tinta | 18 (sobre 255) | Piso fijo del umbral, por si Otsu y la cuadrícula dan valores muy bajos |
| Rectas que se quitan | 35 mm | Más que un tramo plano (1.4 s), menos que una línea de la cuadrícula |
| Motas que se quitan | menos de 1 mm | Puntos de la cuadrícula y ruido |
| Separación mínima entre filas | 7 mm | Menor que la separación real de cualquier formato leído |
| Costo del estado «sin tinta» | 1.2 por columna | Prefiere tinta conectada, pero cruza huecos antes que saltar de fila |
| Continuidad mínima | 0.93 | Trazos 0.94 a 1.00; texto 0.84 a 0.89 |
| Ganancias probadas | 10, 5, 20, 2.5 mm/mV | Las que imprimen los equipos |
| Ancho y alto del pulso | 1.5 a 7.5 mm; 0.7 a 1.2 veces la ganancia | El pulso mide 5 mm de ancho y 1 mV de alto |
| Umbrales de seis filas | 0.45 y −0.3 | 24 hojas sintéticas de 6 filas |
| Fila completa | 85 % de 250 mm | |
| Filas cortadas | menos de 88 % de 10 s | |
| Muestras por derivación | 500 | El formato con que se entrenó desde junio |

---

## 6. El pipeline anterior (capas 1 a 9) y por qué se reemplazó

De mayo al 23 de septiembre la IA leyó las imágenes con un pipeline de nueve capas escrito para el
formato del dataset. Sigue en el repositorio por dos razones: el notebook de defensa y los modelos
1.0 y 1.1.0 se construyeron con él, y `predict.py` lo usa si el modelo cargado dice
`signal_source = "capas"`. Conocerlo explica también por qué el lector actual es como es.

### 6.1 Las capas

| Capa | Función | Qué hace |
|---|---|---|
| 1. Carga | `cap1_load_image` | Lee la imagen con OpenCV en color y en gris |
| 2. Cuadrícula | `ecg_grid.locate_grid` (antes `cap2_detect_grid_box`) | Ubica el recuadro de la cuadrícula; en fotos, endereza al lienzo del dataset (6.2) |
| 3. Líneas base | `cap3_detect_baselines` | Fracción de píxeles oscuros (gris menor a 80) por renglón, suavizada; los grupos por encima de 0.20 son líneas base; se elige una por cada cuarto del alto |
| 3b. Filas por trazos | `cap3b_detect_trace_rows`, `refine_rows_with_traces` | Desde el 17 de septiembre: busca las filas por componentes anchos (al menos 1/40 del ancho), sin las reglas horizontales del encabezado |
| 4 y 5. Límites de fila | `cap4_compute_row_dividers`, `cap5_compute_row_bounds` | El límite entre dos filas es el punto medio de sus líneas base |
| 6. Derivaciones | `cap6_identify_leads` | Formato fijo: 3×4 más una tira de ritmo |
| 7. Columnas | `cap7_detect_column_dividers` | Columnas con mucha tinta (densidad de 0.60, o de 0.40 si faltan) a menos del 12 % del ancho de 1/4, 2/4 y 3/4; si falta una, la posición teórica; ninguna columna puede medir menos del 15 % del ancho |
| 8. Tira de ritmo | `cap8_detect_extra_lead` | Compara el recorte de la etiqueta de la tira con las de I, II y III por intersección sobre unión; si ninguna pasa de 0.10, supone DII |
| 9. Señal | `cap89_extract_signals`, `ecg_physical.extract_signal_physical` | En cada celda, el centroide vertical de los píxeles con gris menor a 80 en cada columna; los huecos se interpolan y la mediana es la línea base |

La calibración (`ecg_physical.py`) buscaba el pulso en el primer 12 % del ancho de la cuadrícula como
un componente conexo alto y delgado (alto de al menos 1.5 veces el ancho) con forma de contorno
(solidez de al menos 0.15). Con la mediana de los pulsos de las filas salían las escalas:

$$
\text{px/mm}_y = \frac{h_{\text{pulso}}}{10\ \text{mm}}, \qquad
\text{px/mm}_x = \frac{w_{\text{pulso}}}{5\ \text{mm}}, \qquad
\text{s/px} = \frac{1}{25 \cdot \text{px/mm}_x}, \qquad
\text{mV/px} = \frac{1}{10 \cdot \text{px/mm}_y}
$$

En las imágenes del dataset el pulso mide 108 × 37 px: 10.8 px/mm en vertical y 7.4 px/mm en
horizontal, es decir 9.26 µV y 5.41 ms por píxel. Sin pulso, la escala salía del tamaño de la
cuadrícula (250 mm de ancho, 32 mm por fila) y se marcaba como no confiable.

### 6.2 La capa 2 de septiembre: ubicar el marco y enderezar

El 18 de septiembre una foto de un ECG mostrado en un monitor se leyó corrida: el marco negro de la
pantalla contó como tinta, el recuadro abarcó la foto entera y el encabezado se leyó como la fila de I,
aVR, V1 y V4. Se escribió `ecg_grid.py`, que ubica la cuadrícula en cascada:

1. **Rosa.** Si hay renglones y columnas con mucho rosa (R mayor a 180 y al menos 20 niveles por encima
   de G y de B, en más del 30 % del ancho o del alto), el recuadro sale de ahí y la imagen no se toca.
   Así las imágenes del dataset seguían dando exactamente las características con que se entrenó.
2. **Marco.** Si no hay rosa, se busca el marco que encierra la cuadrícula. La tinta se separa con un
   filtro *black-hat* (lo más oscuro que su entorno). La inclinación se estima por perfil de proyección:
   se prueban giros de −6° a 6° cada 0.25° y gana el que hace más «picuda» la suma por renglón (máxima
   suma de cuadrados). Con la hoja derecha se buscan segmentos largos horizontales y verticales, y con
   los más externos se arman rectángulos. Gana el que mejor parece marco: sus cuatro líneas llegan a las
   esquinas y su proporción se acerca a la de la cuadrícula del dataset, 1.71. Se aceptan de 1.45 a
   2.05, lo que descarta una hoja completa (1.41) y el marco de un monitor.
3. **Enderezado y validación.** Con las cuatro esquinas se calcula una homografía que lleva la foto al
   lienzo del dataset: 2 213 × 1 572 px, con la cuadrícula en x de 68 a 2 176 e y de 283 a 1 517.
   Después se normaliza el contraste: se divide entre el fondo y el trazo se lleva a casi negro. El
   candidato sólo se acepta si ahí las cuatro filas de trazo caen donde las pone el formato: a 0.146,
   0.390, 0.636 y 0.880 del alto
   de la cuadrícula, con ±0.06 de tolerancia. Esas posiciones se midieron en 40 imágenes del dataset,
   con desviación de 0.002.
4. **Estimada.** Si ningún candidato pasa, se usa el método anterior y el estudio avisa al médico.

En 40 fotos de pantalla simuladas, la cuadrícula se ubicó en las 40 a menos de 20 px de la esquina
real, y la clase coincidió con la de la imagen limpia en 34 de 40 (antes, 16 de 40).

### 6.3 Preprocesamiento de junio

`ecg_inference.py` y `robust_preprocess.py` agregaron en junio tres capas previas para imágenes de baja
calidad:

| Capa | Técnica | Parámetros |
|---|---|---|
| N1. Recortar el documento | Otsu sobre la imagen suavizada, cierre de 15 × 15 px, contorno más grande | Se recorta si ocupa entre el 20 % y el 95 % de la imagen |
| N2. Corregir la inclinación | Bordes de Canny (50, 150) y transformada de Hough | Mediana de las líneas casi horizontales (±15°); se gira si pasa de 0.5° |
| N3. Limpiar | CLAHE sobre la luminancia en Lab (límite 2.0, mosaico 8 × 8) y filtro bilateral (d = 5, σ = 50) | Contraste local sin borrar los bordes del trazo |

`robust_preprocess.py` sumó una medición de calidad (nitidez por varianza del laplaciano, ruido
residual tras una mediana, inclinación y fracción de tinta) y un extractor genérico que obtiene una
señal 1D en cualquier formato por el centroide de los píxeles oscuros de cada columna. En 8 ECG de
Wikimedia Commons recuperó señal en el 95 % al 100 % de las columnas, pero sin nombres de derivación ni
calibración: el pipeline físico seguía atado al formato del dataset. El equipo lo documentó así y no lo
presentó como una mejora de fidelidad.

### 6.4 Por qué se reemplazó

El 23 de septiembre Diego reportó dos fallas antes de desplegar: la foto de la cara de un amigo salió
como electrocardiograma (la IA tomó la ceja por un trazo), y una hoja un poco doblada metía ruido y
corría las derivaciones. Las dos venían del diseño. El pipeline suponía que toda imagen era una hoja
3×4 del formato del dataset: si no encontraba la cuadrícula, partía la imagen completa en 12 recuadros
fijos y promediaba lo oscuro de cada uno. Cualquier cosa oscura y alargada daba «trazo», y en una hoja
de otro formato o doblada los recuadros caían sobre la derivación equivocada.

| Aspecto | Capas 1 a 9 | `ecg_photo.py` |
|---|---|---|
| ¿Es un ECG? | Una compuerta de amplitud al final | La retícula del papel al principio, y una compuerta en cada paso |
| Cuadrícula | Color rosa; si no, marco de líneas largas | Autocorrelación 2D, de cualquier color |
| Formatos | Sólo 3×4 + 1 ritmo | 3×4 con 0 a 3 ritmos y 6×2 con 0 a 2 |
| Trazo | Píxeles con gris menor a 80 y centroide por columna | Contraste relativo al papel, rectas quitadas y seguimiento con Viterbi |
| Geometría | Todo se lleva al lienzo fijo del dataset | Escala medida a lo largo de cada fila |
| Ganancia | 10 mm/mV | 10, 5, 20 o 2.5 mm/mV, por el pulso |
| Hoja doblada | El pliegue se leía como trazo | El pliegue es una recta y se quita; la escala se interpola por tramos |

Cambiar el lector obligaba a reentrenar, porque el modelo 1.1.0 se había entrenado con señales leídas
por las capas. Así nació el modelo 1.2.0 (sección 10).

---

## 7. Compuertas de validez: cuándo la IA se niega a responder

Un pipeline tolerante casi nunca lanza una excepción. Hasta julio, ante una imagen que no era un ECG,
el servicio igual producía 13 «derivaciones» y una clase con confianza arbitraria. En un sistema
clínico eso es peligroso: se mostraría un prediagnóstico sin sentido. Hoy la IA revisa la entrada en
cada paso y responde 422 con un motivo en cuanto algo no cuadra.

| Motivo (`reason`) | Paso | Condición | Mensaje que ven el médico y el paciente |
|---|---|---|---|
| `no_grid` | Cuadrícula | Menos de 12 bloques con retícula o menos de 8 % de la imagen | La foto no muestra el papel milimétrico de un electrocardiograma |
| `no_traces` | Filas | Menos de 3 filas de trazo | No se encontraron las filas de trazo del electrocardiograma |
| `rows_irregular` | Filas | Separación máxima mayor a 1.6 veces la mínima | No se pudieron leer todas las filas del electrocardiograma |
| `rows_cut` | Formato y escalas | Filas de menos de 8.8 s, o menos de 2 de 6 filas completas | Las filas de trazo no se ven completas (sombra, dedo, hoja doblada o cortada) |
| `layout_unknown` | Formato | Número de filas sin formato o seis filas ambiguas | No se reconoce el formato de la hoja |
| `leads_incomplete` | Derivaciones | Menos de 12 derivaciones leídas | No se pudieron leer las 12 derivaciones |
| `no_beats` | Mediciones | Frecuencia no medible o fuera de 25 a 250 lpm | No se distinguen latidos en el trazo |
| `few_valid_leads` | Amplitud | Menos de 6 derivaciones con rango de 0.15 a 8 mV | Muy pocas derivaciones con señal fisiológica |
| `low_signal_amplitude` | Amplitud | Mediana del rango menor a 0.30 mV | Amplitud de señal demasiado baja |
| `invalid_layout` | Distribución manual | Esquinas fuera de la foto, recuadro no convexo o divisiones encimadas | La distribución manual no es válida |

Las compuertas están ordenadas de la más barata a la más cara. La de la cuadrícula corre en fracciones
de segundo y descarta lo que no es papel milimétrico antes de seguir filas. La de amplitud
(`signal_quality.py`) es la más antigua (3 de julio) y quedó como última red. Sus umbrales se
calibraron con datos. En los ECG reales se midieron de 12 a 13 derivaciones válidas y medianas de 0.68
a 1.84 mV; una hoja en blanco da 0 derivaciones válidas y el ruido, una mediana de 0.19 mV. Los dos
casos se rechazan con más del doble de margen.

La compuerta de latidos (`no_beats`) usa las mediciones de la sección 8: si no se puede medir una
frecuencia entre 25 y 250 lpm, lo que se leyó no son latidos.

Además de estos motivos, el servicio responde con otros códigos por errores de la petición: 401 si
falta la clave de servicio, 415 si el tipo de archivo no es JPEG, PNG, BMP o TIFF, 400 si no llegó
imagen, 413 si pasa de 15 MB y 503 si el modelo no está cargado.

El backend guarda el motivo con el estudio (`studies.ia_error`) y el estudio queda como «no procesado».
La web muestra el motivo en palabras. La app, además, explica cómo tomar la foto de nuevo: la hoja
completa, de frente, con buena luz y sin reflejos, con la cuadrícula y todas las filas a la vista.

---

## 8. Mediciones clínicas

Desde el 23 de septiembre la IA calcula lo que el electrocardiógrafo imprime en el encabezado del
reporte (`ecg_measure.py`). El médico las ve junto al prediagnóstico, y el panel las usa para ordenar
la cola de estudios por riesgo (un QTc fuera de rango sube la prioridad).

### 8.1 Latidos

Todas las señales se remuestrean a 500 Hz. Los QRS se detectan por la energía de la pendiente, la misma
idea del detector clásico de Pan y Tompkins (1985):

1. Derivada de la señal suavizada con una ventana de 10 ms.
2. Energía: la derivada al cuadrado, suavizada con una ventana de 80 ms.
3. Picos de energía por encima del 30 % de su percentil 99.5, separados al menos 250 ms (un límite de
   240 lpm).
4. El pico R es la deflexión dominante a ±60 ms del máximo de energía, positiva o negativa.

El umbral de 30 % es el valor por omisión de `detect_qrs`. Cuando una derivación busca sus propios
latidos porque los de la tira de ritmo no le sirven (sin tira, o sin latidos completos en su ventana),
se llama con 25 % (`_lead_beats`), un poco más permisivo porque la derivación dura sólo 2.5 s. Las
constantes de esta sección se compararon con `ecg_measure.py` el 27 de septiembre.

Para contar latidos se usa la señal de los extremos del trazo (`v_top` y `v_bot`, sección 5.13): en
cada columna, el extremo que más se aleja de la línea base, porque el centro de un trazo grueso recorta
los QRS. Para ubicar los puntos del latido (8.3) se usa el centro del trazo, que es más estable; para
las amplitudes de los ejes (8.6), otra vez los extremos.

### 8.2 Frecuencia por consenso

La frecuencia es la mediana de los intervalos R-R. Se calculan en las 12 derivaciones (de 2 a 4 latidos
cada una) y se toma su mediana, que es difícil de engañar: un pliegue o un salto del trazo en una fila
puede contar un latido falso, pero no mueve la mediana de todas. La tira de ritmo, con 10 s y más
latidos, se usa si coincide con esa mediana a 15 %. Sólo cuentan los R-R de 250 ms a 2.5 s.

### 8.3 Latido promedio y sus puntos

Cada derivación dura 2.5 s y su inicio en la hoja se conoce con un error de décimas de segundo. Antes
de promediar, cada derivación se alinea con la tira de ritmo por la correlación de sus energías (±0.5
s), y se toman los latidos de la tira que caen en su ventana. El latido promedio es la mediana de los
latidos alineados en el R, desde 400 ms antes hasta 650 ms después (o 0.85 veces el R-R si es menor).
La mediana borra el grosor del trazo y el ruido de la foto.

Sobre el latido promedio se ubican los puntos (`delineate`):

- **QRS.** Desde el R hacia afuera, hasta que la pendiente se queda 12 ms por debajo del 12 % de su
  máximo. La línea isoeléctrica es la mediana de los 40 ms anteriores al inicio del QRS (el segmento
  PR).
- **Onda T.** El pico de mayor amplitud (al menos 0.05 mV) entre 60 ms después del final del QRS y
  0.62 veces el R-R después del R (sin pasar de 600 ms). Termina donde la onda vuelve al 20 % de su
  altura. Se probó también el método de la
  tangente de mayor pendiente, el otro clásico, y dio QT de 5 a 25 ms más cortos que los impresos por el
  equipo en las fotos reales; en una T baja se iba lejos.
- **Onda P.** La onda más grande entre 300 y 60 ms antes del QRS, después del final de la T anterior.
  Una P de verdad sube y vuelve a la línea base antes del QRS. Empieza donde deja la línea base (15 %
  de su altura).

### 8.4 Valores globales

Un electrocardiógrafo reporta un solo valor por intervalo. El módulo toma, entre las derivaciones que
coinciden con la mediana (±40 ms para el QRS, ±60 ms para el QT), su percentil 75: el valor tiende a
los más largos, como el equipo, pero una derivación mal delineada no lo arrastra. Sólo cuentan QRS de
40 a 200 ms y QT de 200 a 650 ms. El PR se reporta si la P aparece en al menos dos de DI, DII, DIII y
aVF, con valores de 80 a 320 ms.

Un QT imposible no se reporta: la T no puede terminar después del siguiente latido (QT menor a 0.9
veces el R-R) y el QTc tiene que caer en el rango humano (280 a 620 ms).

### 8.5 QT corregido

El QT se acorta cuando el corazón late más rápido. Se corrige con tres fórmulas, con R-R en segundos y
frecuencia en lpm; el equipo del hospital imprime la de Hodges:

$$
\text{QTc}_{\text{Bazett}} = \frac{\text{QT}}{\sqrt{RR}}, \qquad
\text{QTc}_{\text{Fridericia}} = \frac{\text{QT}}{\sqrt[3]{RR}}, \qquad
\text{QTc}_{\text{Hodges}} = \text{QT} + 1.75\,(\text{FC} - 60)
$$

### 8.6 Ejes: la dirección de la actividad eléctrica

El módulo calcula tres ejes en el plano frontal (P, QRS y T) con dos derivaciones, DI y aVF
(`ecg_measure.py`, función `_axis`). El eje eléctrico es la dirección promedio en que viaja la
despolarización (P y QRS) o la repolarización (T) vista de frente. No es la posición física del
corazón, aunque se relaciona con ella, con las hipertrofias y con los bloqueos de rama.

**Por qué DI y aVF.** En el sistema hexaxial de las derivaciones de los miembros, DI apunta a 0° y aVF a
+90°: son perpendiculares. Funcionan como los ejes x e y de un plano, y la amplitud neta de una onda en
cada una es la proyección del vector promedio sobre ese eje.

**Cómo se calcula.**

1. Se arma el latido promedio de DI y de aVF (sección 8.3), con los extremos del trazo para no recortar
   los picos del QRS.
2. En cada derivación se mide la amplitud neta de la onda respecto a la línea base. En el QRS es el pico
   positivo más el pico negativo del complejo: una R de +1.2 mV con una S de −0.4 mV da +0.8 mV. En la T
   y en la P es la amplitud con signo de su pico.
3. El ángulo sale de las dos componentes, en grados de −180° a 180°:

$$
\theta = \operatorname{atan2}\big(A_{\text{aVF}},\ A_{\text{DI}}\big)
$$

Hay tres salvaguardas. Si las dos amplitudes son prácticamente cero (menos de 0.001 mV), no se reporta
eje. El eje P sólo se reporta si se pudo medir el PR, porque sin P clara no hay nada que medir. Y si el
QRS de DI o de aVF salió muy distinto del QRS global (más de 40 ms), sus límites están mal y el área se
come la P o la T; entonces se usa la duración global centrada en el latido.

**Cómo se lee.** El médico ve los tres ejes en la tarjeta «Mediciones del trazo» del estudio; el
paciente no los ve. La web marca el eje del QRS cuando sale del rango habitual de −30° a +90°. Los
rangos que se usan en clínica son:

| Eje del QRS | Lectura habitual |
|---|---|
| −30° a +90° | Normal |
| −30° a −90° | Desviado a la izquierda |
| +90° a +180° | Desviado a la derecha |
| −90° a −180° | Desviación extrema |

**Por qué a veces falla.** En las fotos reales del hospital (tabla de la sección 8.7), el eje del QRS
salió cerca del impreso en cuatro de cinco lecturas: hoja A 71° → 87°, hoja B 78° → 71°, hoja C
44° → 37° y hoja D −36° → −39°. Pero otra foto de la hoja B dio −106°. Con sólo dos derivaciones, cuando la amplitud neta de alguna queda cerca de cero,
un error pequeño al leer la foto le cambia el signo y el ángulo gira decenas de grados. El error angular
crece a medida que el vector se acorta:

$$
\Delta\theta \approx \frac{\Delta A}{\sqrt{A_{\text{DI}}^2 + A_{\text{aVF}}^2}}
$$

Un electrocardiógrafo no depende de dos derivaciones: combina las seis de los miembros.

**Mejora propuesta (no implementada).** Usar las seis derivaciones de los miembros, cada una con su
ángulo φ (DI 0°, DII 60°, DIII 120°, aVR −150°, aVL −30°, aVF 90°), y buscar el vector (Mx, My) que
mejor explica todas a la vez por mínimos cuadrados:

$$
\min_{M_x,\,M_y} \sum_{L} \big(A_L - M_x \cos\varphi_L - M_y \sin\varphi_L\big)^2, \qquad
\theta = \operatorname{atan2}(M_y,\ M_x)
$$

Con seis mediciones, una derivación mal leída pesa un sexto y no la mitad. Además, la función
`limb_consistency` (sección 8.7), que comprueba las leyes de Einthoven y Goldberger, serviría para
descartar la derivación que no cuadre antes del ajuste.

### 8.7 Qué tan exactas son

Nueve de las fotos reales son de cinco hojas del hospital que traen impresas sus mediciones. Contra lo
impreso por el equipo:

| Hoja | Fotos leídas | FC (lpm) | QRS (ms) | QT (ms) | Eje QRS |
|---|---|---|---|---|---|
| A (2.5 mm/mV) | 3 de 3 | 81 → 81 a 82 | 98 → 87 a 88 | 372 → 321 a 362 | 71° → 87° |
| B | 2 de 2 | 83 → 75 y 85 | 84 → 87 a 88 | 334 → 313 a 318 | 78° → 71° y −106° |
| C (doblada) | 1 de 1 | 72 → 75 | 84 → 88 | 412 → 343 | 44° → 37° |
| D | 1 de 1 | 93 → 90 | 128 → 122 | 366 → 354 | −36° → −39° |
| E | 0 de 2 | | | | |

La frecuencia sale a unos 3 lpm, el QRS a unos 10 ms y el QT de 10 a 50 ms más corto. La diferencia del
QT tiene causa conocida: el equipo mide un QT global, del QRS más temprano a la T más tardía de las 12
derivaciones juntas, y la foto se mide derivación por derivación. El PR y el eje P casi nunca salen en
estas hojas, porque a 2.5 mm/mV la onda P mide menos de un milímetro. La web muestra ese margen junto a
las mediciones y, si el médico tiene el reporte impreso, manda el impreso.

En 120 hojas sintéticas con respuesta conocida (`--seed 7`) el error mediano fue de 1.1 lpm en la
frecuencia (percentil 90: 3.9), 10 ms en el QRS, 38 ms en el QT y 11° en el eje del QRS.

`ecg_measure.py` trae también `limb_consistency`, que comprueba las leyes de Einthoven (DII = DI +
DIII) y de Goldberger (aVR + aVL + aVF = 0) sobre los latidos promedio. El electrocardiógrafo calcula
DIII, aVR, aVL y aVF a partir de DI y DII, así que en una hoja bien leída las dos se cumplen; si la
lectura cruzó derivaciones, fallan. La función está escrita pero ningún paso del servicio la usa
todavía.

---

## 9. Características para el modelo

Cada imagen se resume en 299 números: 23 descriptores por cada una de las 13 señales (las 12
derivaciones y la tira de ritmo, que se renombra `rhythm`). Se calculan en `build_features.py` sobre
las 500 muestras en milivoltios. El servicio llama a la misma función (`image_features`), así que una
foto nueva se describe exactamente igual que las imágenes de entrenamiento.

Cada descriptor lleva el nombre de su derivación (`V2_st_level`, `II_hr`, `rhythm_n_peaks`). Eso
permite decir en qué derivación está lo raro (sección 13).

### 9.1 Descriptores estadísticos (14)

Se calculan siempre, con NumPy y SciPy, sobre la señal `v` de la derivación y su versión centrada en la
mediana `v_c = v − mediana(v)`:

| Descriptor | Definición | Qué capta |
|---|---|---|
| `mean`, `median` | Media y mediana | Nivel de la línea base |
| `std`, `iqr` | Desviación estándar y rango intercuartílico | Cuánto se mueve la señal |
| `min`, `max`, `ptp` | Mínimo, máximo y su diferencia (pico a pico) | Amplitud del QRS |
| `rms` | $\sqrt{\tfrac{1}{N}\sum v_i^2}$ | Amplitud eficaz |
| `energy` | $\sum v_i^2$ | Energía total |
| `mean_abs` | $\tfrac{1}{N}\sum \lvert v_{c,i} \rvert$ | Desviación media respecto a la línea base |
| `skew` | Asimetría (tercer momento estandarizado) | Si predominan las deflexiones positivas o negativas |
| `kurt` | Curtosis (cuarto momento, exceso) | Qué tan picuda es la señal: QRS angostos y altos contra ondas anchas |
| `zero_cross` | Cruces de `v_c` por cero | Actividad y ruido |
| `n_peaks` | Picos con prominencia de 0.1 mV o más | Densidad de ondas |

Las definiciones exactas, como están en `statistical_features`, son estas (N = 500 muestras):

| Descriptor | Cálculo en el código |
|---|---|
| `mean`, `std`, `min`, `max` | `np.mean(v)`, `np.std(v)` (divide entre N, no entre N − 1), `np.min(v)`, `np.max(v)` |
| `ptp` | `np.ptp(v)` = `max − min` |
| `rms`, `energy` | `sqrt(mean(v²))` y `sum(v²)`; como N es fijo, `energy = 500 · rms²` |
| `median`, `iqr` | `np.median(v)`; `P75(v) − P25(v)` con interpolación lineal |
| `skew`, `kurt` | `scipy.stats.skew(v)` y `scipy.stats.kurtosis(v)`: estimadores sesgados, curtosis de Fisher (exceso, 0 para una normal) |
| `mean_abs` | `mean(|v − mediana(v)|)` |
| `zero_cross` | Número de cambios de signo de `v − mediana(v)` entre muestras consecutivas |
| `n_peaks` | `len(find_peaks(v, prominence=0.1)[0])`, sobre `v` sin centrar |

Tres de estos descriptores son redundantes o casi constantes, y conviene decirlo antes de que lo
pregunten. `median` vale prácticamente cero en todas las derivaciones (media de 0.0001 mV y desviación
de 0.0009 mV en las 13 columnas), porque el lector ya centra cada derivación en su mediana (sección
5.13) y el remuestreo a 500 puntos apenas la mueve: son 13 columnas de ruido numérico. `energy` es una
función exacta de `rms`, y `ptp` es la resta de `max` y `min`. A un árbol de decisión esto no le
estorba para predecir (una transformación monótona da los mismos cortes), pero reparte la importancia
entre columnas equivalentes, así que la importancia de `rms` y de `energy` debe leerse junta. Por la
misma razón, `mean` no mide un nivel de la línea base sino la asimetría de la onda alrededor de su
mediana: con el trazo centrado, una derivación con QRS positivos grandes tiene media positiva.

### 9.2 Descriptores clínicos (9)

Parten de los picos R. Se buscan con NeuroKit2 (`ecg_clean` y `ecg_peaks`) sobre la señal limpia; si no
encuentra al menos dos, se usan picos de SciPy separados 250 ms o más, con una prominencia mínima igual
al mayor de 0.05 mV y 0.3 desviaciones estándar de la señal. La frecuencia de muestreo se estima del
paso entre muestras (200 Hz en una derivación de 3×4, 50 Hz en la tira de ritmo).

| Descriptor | Cómo se mide | Relevancia clínica |
|---|---|---|
| `hr` | 60 entre el R-R medio | Frecuencia cardiaca |
| `rr_mean`, `rr_std` | Media y desviación de los R-R | Ritmo y su regularidad (arritmias) |
| `r_amp` | Mediana del voltaje en los R, sobre la línea base | Altura de la onda R (pérdida de R en infarto) |
| `s_amp` | Mínimo en los 50 ms siguientes al R | Profundidad de la S |
| `qrs_amp` | De R a S | Amplitud del complejo QRS |
| `t_amp` | Máximo entre 100 y 300 ms después del R | Onda T (inversión en isquemia y secuela de infarto) |
| `st_level` | Voltaje 100 ms después del R (punto J a 40 ms más 60 ms) | Desnivel del segmento ST, el marcador clásico de infarto agudo |
| `n_beats` | Número de R encontrados | Frecuencia y calidad de la lectura |

Cada valor es la mediana sobre todos los latidos de la derivación y se mide contra su línea base.

**Detalles exactos del cálculo** (`clinical_features` y `detect_rpeaks`):

- La frecuencia de muestreo sale del paso mediano entre muestras: `fs = 1 / mediana(diff(t))`. En
  una derivación de 3×4 son 500 muestras en 2.5 s, así que `fs` = 200 Hz; en la tira de ritmo, 50 Hz.
  Si no se puede estimar, se usa 160 Hz.
- NeuroKit2 se llama con sus métodos por omisión, verificados en el código instalado (versión 0.2.13).
  `ecg_clean(method="neurokit")` aplica un pasa altas Butterworth de orden 5 con corte en 0.5 Hz, en
  fase cero (`sosfiltfilt`), y después un promedio móvil de `fs/50` muestras, también en fase cero
  (4 muestras a 200 Hz; 2 a 50 Hz), que es su filtro de 50 Hz de la red eléctrica.
  `ecg_peaks(method="neurokit")` calcula el valor absoluto del gradiente, lo suaviza con una ventana
  rectangular de 100 ms, marca como QRS las zonas donde supera 1.5 veces su propio promedio en 750 ms,
  descarta las zonas más cortas que 0.4 veces la duración media y exige 300 ms entre picos; el pico R es
  el máximo de cada zona.
- Si NeuroKit2 falla o encuentra menos de dos picos, se usa `scipy.signal.find_peaks` sobre la señal
  centrada, con distancia de 250 ms y prominencia de `max(0.05 mV, 0.3 · std)`.
- Las ventanas se convierten a muestras truncando: a 200 Hz, el ST se mide 20 muestras después del R
  (8 del punto J más 12), la S se busca en las 10 siguientes y la T entre la 20 y la 60; a 50 Hz, el
  ST cae 5 muestras después del R.
- `rr_std` usa la desviación poblacional de los R-R; con 2 latidos vale 0.

Las derivaciones son cortas, y eso limita a los descriptores de ritmo. Una derivación de 3×4 dura
2.5 s: DII tuvo una mediana de 3 latidos detectados (de 2 a 7), así que `hr`, `rr_mean` y `rr_std`
salen de uno a tres intervalos. La tira de ritmo tuvo una mediana de 12 (de 2 a 36), pero se muestrea a
50 Hz y su `rhythm_hr` fue de 6.6 a 217 lpm en el dataset: los extremos son detecciones fallidas, no
frecuencias reales. En las 927 imágenes, NeuroKit2 encontró los picos R en el 93.2 % de las
derivaciones (10 368 de 11 124) y en el 93.1 % de las tiras de ritmo (853 de 916); en el resto trabajó
el respaldo de SciPy, y en 6 derivaciones ninguno encontró picos (sus descriptores clínicos quedan
vacíos). La frecuencia de muestreo estimada fue de 200 Hz en las derivaciones y de 49.9 Hz en las
tiras de ritmo. Las mediciones clínicas del servicio (sección 8) no usan estos descriptores; usan
su propio detector sobre la señal remuestreada a 500 Hz.

### 9.3 Morfología y nivel absoluto

De las 299, 247 describen forma y amplitud (morfología) y 52 son niveles absolutos de voltaje (`mean`,
`median`, `min` y `max` de las 13 señales, el *offset*). La distinción importó en el análisis de
validez: el nivel absoluto mezcla el desnivel ST real con la deriva de la línea base que deja la
adquisición (sección 12).

### 9.4 Valores faltantes

Si una derivación no se pudo leer, o si NeuroKit2 no encuentra latidos, sus descriptores quedan vacíos
(NaN). XGBoost los maneja sin imputar: en cada nodo del árbol aprende hacia qué rama mandar los valores
faltantes. En la tabla del modelo 1.2.0 falta el 0.13 % de los valores, repartidos en 55 columnas. Las
11 imágenes del dataset en las que el lector no encontró la tira de ritmo tienen vacíos sus 23
descriptores `rhythm_*`.

### 9.5 La línea base de la clase Normal

`build_features.py` guarda también `baseline.json`: la media y la desviación estándar de cada
característica en las imágenes de la clase Normal. El servicio la usa para medir cuántas desviaciones
se aleja un paciente de lo normal en cada derivación (sección 13).

---

## 10. Construcción del modelo

### 10.1 La cadena de construcción

El modelo se construye con tres comandos, y cada uno deja un archivo que consume el siguiente:

```mermaid
flowchart LR
  A[Dataset<br/>928 imágenes] --> B[build_photo_dataset.py<br/>lector de fotos]
  B --> C[ecg_dataset_physical.csv<br/>13 señales × 500 muestras]
  C --> D[build_features.py]
  D --> E[features.csv<br/>y baseline.json]
  E --> F[train_model.py]
  F --> G[model.pkl<br/>y metrics.json]
  G --> H[Imagen Docker<br/>cardio-ia:v4]
```

1. **Leer el dataset** (`build_photo_dataset.py`). Cada imagen pasa por `ecg_photo.read_photo` y
   `to_model_signals`, con cuatro procesos en paralelo. Las 929 imágenes tardaron 1 055 s (unos 18
   minutos) el 23 de septiembre; se leyeron 927. Sale un CSV en formato largo (una fila por muestra:
   derivación, índice, segundo, milivoltios, clase e imagen) y otro con las imágenes no leídas y su
   motivo.
2. **Calcular características** (`build_features.py`). Agrupa el CSV por imagen, calcula las 299
   características y escribe `features.csv` (927 filas) y `baseline.json`.
3. **Entrenar y evaluar** (`train_model.py --signal-source ecg_photo --class-weight balanced`). Escribe
   el modelo y sus métricas.

El modelo y su línea base se versionan en el repositorio (`outputs/model/model.pkl` y `baseline.json`,
con excepciones en `.gitignore`). El `Dockerfile` los copia a la imagen y los carga durante la
construcción. Así la imagen desplegada contiene exactamente el modelo que produjo las métricas
documentadas.

### 10.2 Particiones y evaluación

| Paso | Qué se hace | Por qué |
|---|---|---|
| Partición | 80 % entrenamiento (741 imágenes) y 20 % prueba (186), estratificada por clase, semilla 42 | Evaluar sobre imágenes que el modelo no vio, con la misma proporción de clases |
| Validación cruzada | 5 pliegues estratificados sobre el 80 % de entrenamiento, con mezcla y semilla 42 | Una estimación menos dependiente de una sola partición |
| Modelo final | Se entrena con todo el 80 %, con pesos de clase balanceados | Aprovechar todos los datos de entrenamiento |
| Prueba | Exactitud, F1 macro, sensibilidad por clase y macro, ROC-AUC uno contra el resto, matriz de confusión | La sensibilidad por clase es la métrica de gobierno (ADR-005) |
| Compuerta | `--min-accuracy`: el entrenamiento termina con error si la exactitud de prueba queda bajo el umbral | Riesgo R-02 del proyecto: un modelo peor no se publica sin que nadie lo note |

La validación cruzada de `train_model.py` entrena sus cinco modelos sin pesos de clase; el modelo final
sí los usa. Las dos cifras miden cosas ligeramente distintas y así se reportan.

**El error de esta partición.** `train_test_split` y `StratifiedKFold` reparten imágenes, no ECG. Con
el dataset lleno de copias (sección 4.1), las copias de un mismo archivo caen a ambos lados: 119 de las
186 imágenes de prueba tenían su gemela en entrenamiento, y lo mismo pasa entre los pliegues de la
validación cruzada. Ninguna de las dos cifras de esta tabla mide generalización. La corrección, que usa
`evaluate_model.py` desde el 27 de septiembre, es cualquiera de estos tres protocolos:

| Protocolo | Herramienta | Qué garantiza |
|---|---|---|
| A. Una imagen por archivo | `drop_duplicates("md5")` y `RepeatedStratifiedKFold(5, 5, random_state=42)` | Cada ECG existe una sola vez |
| B. Pliegues por archivo | `StratifiedGroupKFold(5, shuffle=True)` con el MD5 como grupo, repetido con semillas 42 a 46 | Las copias de un archivo nunca se separan; se entrena con ellas, como el modelo desplegado |
| C. Partición 80/20 de las únicas | `train_test_split` estratificado sobre las 490 únicas, semilla 42 | Un conjunto de prueba de 98 ECG inéditos |

En todos, los pesos de clase se calculan dentro de cada pliegue con las imágenes de entrenamiento de ese
pliegue, y la imputación y el escalado de los modelos que los necesitan se ajustan también dentro del
pliegue. `train_model.py` no se cambió todavía: el modelo desplegado sigue siendo el del 23 de
septiembre.

### 10.3 Cómo funciona XGBoost

XGBoost (Chen y Guestrin, 2016) es una implementación de *gradient boosting* sobre árboles de decisión.
El modelo es una suma de árboles pequeños. Cada árbol nuevo se entrena para corregir el error que dejan
los anteriores, siguiendo el gradiente de la función de pérdida.

Para cuatro clases, en cada ronda se agrega un árbol por clase. El puntaje de la clase `c` es la suma
de sus árboles, y la probabilidad sale de una función *softmax*:

$$
F_c(x) = \sum_{k=1}^{K} f_{c,k}(x), \qquad
p_c(x) = \frac{e^{F_c(x)}}{\sum_{j=1}^{4} e^{F_j(x)}}
$$

Cada árbol se elige minimizando una aproximación de segundo orden de la pérdida (la entropía cruzada
multiclase, `mlogloss`) más una regularización que castiga los árboles grandes y los pesos altos en sus
hojas:

$$
\mathcal{L} = \sum_i \ell\big(y_i, \hat{y}_i\big) + \sum_k \Omega(f_k), \qquad
\Omega(f) = \gamma\,T + \tfrac{1}{2}\,\lambda \lVert w \rVert^2
$$

donde `T` es el número de hojas del árbol y `w` sus pesos. El modelo 1.2.0 tiene 400 rondas y 4 clases:
1 600 árboles de profundidad máxima 4.

**Cómo se construye cada árbol.** En la ronda `t`, para cada imagen `i` y clase `k`, XGBoost calcula
el gradiente y la hessiana de la entropía cruzada respecto al puntaje de esa clase, multiplicados por el
peso de la imagen `s_i` (el peso de su clase, más abajo):

$$
g_{ik} = s_i\,(p_{ik} - y_{ik}), \qquad h_{ik} = \max\big(2\,s_i\,p_{ik}(1 - p_{ik}),\ \varepsilon\big)
$$

La hessiana exacta de la softmax es `p(1 − p)`; XGBoost usa el doble como cota superior, que hace los
pasos más conservadores. Con la aproximación de Taylor de segundo orden, el mejor peso de una hoja `j`
y la ganancia de partir un nodo en izquierda y derecha tienen forma cerrada, con `G` y `H` como sumas de
`g` y `h` de las imágenes que caen ahí:

$$
w_j^{*} = -\frac{G_j}{H_j + \lambda}, \qquad
\text{Ganancia} = \frac12\left[\frac{G_L^2}{H_L+\lambda} + \frac{G_R^2}{H_R+\lambda}
 - \frac{(G_L+G_R)^2}{H_L+H_R+\lambda}\right] - \gamma
$$

El árbol crece nivel por nivel (`grow_policy = depthwise`) hasta profundidad 4 y sólo parte un nodo si
la ganancia es positiva y cada hijo conserva una suma de hessianas de al menos 1 (`min_child_weight`).
Después, el puntaje de cada clase se actualiza con la contracción η:

$$
F_k^{(t)}(x) = F_k^{(t-1)}(x) + \eta\, f_{t,k}(x), \qquad \eta = 0.05
$$

Tres mecanismos más importan para este modelo:

- **Histogramas.** Con `tree_method = hist`, cada característica se divide en a lo sumo 256 intervalos
  por cuantiles (`max_bin = 256`) y los cortes sólo se buscan en sus bordes.
- **Valores faltantes.** En cada corte, XGBoost prueba mandar los faltantes a la izquierda y a la
  derecha y se queda con la dirección que da más ganancia (*sparsity-aware split finding*). Esa
  dirección por omisión queda guardada en el nodo; por eso no hace falta imputar.
- **Submuestreo.** Cada árbol ve el 80 % de las imágenes, elegidas al azar sin reemplazo, y el 80 % de
  las columnas (`colsample_bytree`); los niveles y los nodos ven todas las columnas de su árbol.

**Configuración efectiva.** Lo que el modelo guardado dice de sí mismo (`booster.save_config()`),
incluidos los valores por omisión que el código no fija:

| Parámetro | Valor | Origen |
|---|---|---|
| `eta` | 0.05 | Fijado |
| `max_depth` | 4 | Fijado |
| `n_estimators` | 400 rondas × 4 clases = 1 600 árboles | Fijado |
| `subsample`, `colsample_bytree` | 0.8, 0.8 | Fijado |
| `colsample_bylevel`, `colsample_bynode` | 1, 1 | Por omisión |
| `lambda` (L2), `alpha` (L1), `gamma` | 1, 0, 0 | Por omisión |
| `min_child_weight` | 1 | Por omisión |
| `max_bin`, `grow_policy`, `max_delta_step` | 256, `depthwise`, 0 | Por omisión |
| `base_score` | Cerca de 0 en las cuatro clases (del orden de 10⁻⁶) | Estimado por XGBoost (`boost_from_average`); el modelo arranca con probabilidad 0.25 para cada clase |
| `objective`, `num_class` | `multi:softprob`, 4 | Fijado |

**Estructura del modelo entrenado** (contada el 27 de septiembre con `trees_to_dataframe`):

| Medida | Valor |
|---|---|
| Árboles | 1 600 |
| Nodos | 13 446, de ellos 7 523 hojas |
| Hojas por árbol | 4.7 en promedio, 14 como máximo (el límite teórico a profundidad 4 es 16) |
| Árboles de una sola hoja | 116 (rondas tardías en que ningún corte superó la regularización) |
| Profundidad alcanzada | 4 |
| Características usadas en algún corte | 291 de 299 |
| Tamaño de `model.pkl` | 1 533 972 bytes |

Que los árboles tengan 4.7 hojas en promedio, lejos de 16, se explica con la hessiana: cuando el modelo
ya clasifica bien una imagen, `p(1 − p)` se acerca a cero y sus hessianas dejan de sumar el mínimo de 1
por hijo. En las rondas tardías sólo quedan por partir las imágenes difíciles.

**Hiperparámetros.** No se buscaron con una exploración de rejilla. Se fijaron en junio en valores
conservadores para un conjunto chico y no se han tocado desde entonces, para que las comparaciones
entre versiones del modelo midan sólo el cambio en los datos.

El 27 de septiembre se midió cuánto importa esa elección. Se movió un hiperparámetro a la vez alrededor
de la configuración desplegada y se evaluó cada variante sin fuga, con validación cruzada de 5 pliegues
sobre las 490 imágenes únicas y los mismos pesos de clase:

| Hiperparámetro | Valores probados (exactitud) | Desplegado | Rango de exactitud |
|---|---|---|---|
| Profundidad máxima | 2: 0.908, 3: 0.914, 4: 0.904, 6: 0.908, 8: 0.908 | 4 | 0.904 a 0.914 |
| Tasa de aprendizaje η | 0.01: 0.900, 0.03: 0.912, 0.05: 0.904, 0.1: 0.904, 0.3: 0.902 | 0.05 | 0.900 a 0.912 |
| Rondas | 50: 0.902, 100: 0.908, 200: 0.910, 400: 0.904, 800: 0.908 | 400 | 0.902 a 0.910 |
| Submuestreo de filas | 0.5: 0.906, 0.8: 0.904, 1.0: 0.902 | 0.8 | 0.902 a 0.906 |
| Columnas por árbol | 0.3: 0.906, 0.5: 0.912, 0.8: 0.904, 1.0: 0.908 | 0.8 | 0.904 a 0.912 |
| `min_child_weight` | 1: 0.904, 3: 0.912, 5: 0.910 | 1 | 0.904 a 0.912 |
| λ (L2) | 0: 0.904, 1: 0.904, 10: 0.910 | 1 | 0.904 a 0.910 |

Ningún cambio mueve la exactitud más de 1 punto (de 0.900 a 0.914), menos que la desviación entre
pliegues del propio modelo (0.019). La sensibilidad de MI varía entre 0.50 y 0.67, pero con 30 infartos
cada infarto vale 0.033, así que esa banda son cinco infartos y está dentro del ruido. El modelo es
insensible a sus hiperparámetros en este rango; buscarlos con una rejilla sobre 490 ECG sólo ajustaría el
ruido de los pliegues.

**Cuántas rondas.** En 5 pliegues de las imágenes únicas se entrenó hasta 1 600 rondas registrando la
pérdida y el error de validación en cada una:

| Rondas | Pérdida logarítmica de validación | Exactitud de validación |
|---|---|---|
| 50 | 0.391 | 0.902 |
| 100 | 0.272 | 0.908 |
| 200 | 0.241 | 0.910 |
| 300 | 0.240 | 0.906 |
| 400 | 0.242 | 0.904 |
| 600 | 0.247 | 0.904 |
| 800 | 0.249 | 0.908 |
| 1200 | 0.249 | 0.906 |
| 1600 | 0.249 | 0.906 |

La pérdida de validación toca su mínimo en la ronda 262 (0.240) y el error en la 176 (exactitud 0.912).
A 400 rondas la pérdida es 0.242: el modelo está pasado del óptimo, pero la diferencia es de milésimas y
no crece después, porque con η = 0.05 y la regularización las rondas tardías casi no cambian nada (116
árboles de una sola hoja). Una parada temprana en la ronda 260 daría el mismo modelo en la práctica, con
un tercio menos de árboles.

| Parámetro | Valor | Motivo |
|---|---|---|
| `n_estimators` | 400 | Rondas suficientes con una tasa de aprendizaje baja |
| `max_depth` | 4 | Árboles poco profundos: cada uno capta interacciones de hasta cuatro características y sobreajusta menos con 741 imágenes |
| `learning_rate` | 0.05 | Cada árbol corrige poco; el modelo aprende de forma gradual |
| `subsample` | 0.8 | Cada árbol ve el 80 % de las imágenes: regulariza |
| `colsample_bytree` | 0.8 | Cada árbol ve el 80 % de las características: regulariza y reparte el peso entre derivaciones |
| `objective` | `multi:softprob` | Devuelve la probabilidad de cada una de las 4 clases |
| `eval_metric` | `mlogloss` | Entropía cruzada multiclase |
| `tree_method` | `hist` | Divide las características en histogramas: entrena rápido en CPU |
| `random_state` | 42 | Resultados reproducibles |
| Pesos de clase | `balanced` | Compensa el desbalance y cuida la sensibilidad de las clases chicas |

**Pesos de clase.** Con `balanced`, cada imagen pesa de forma inversa a la frecuencia de su clase:

$$
w_c = \frac{N}{K \cdot N_c}
$$

con `N` imágenes de entrenamiento, `K = 4` clases y `N_c` imágenes de la clase `c`. En el entrenamiento
del modelo 1.2.0:

| Clase | Imágenes de entrenamiento | Peso |
|---|---|---|
| Normal | 227 | 0.816 |
| MI | 191 | 0.970 |
| HB | 185 | 1.001 |
| PMI | 138 | 1.342 |

Una imagen de historial de infarto pesa 1.6 veces lo que una Normal. Sin los pesos, el modelo ganaría
exactitud acertando más a la clase mayoritaria a costa de las chicas.

**El archivo del modelo.** `model.pkl` es un diccionario guardado con joblib: el modelo, el orden de
las clases, la lista de las 299 columnas en el orden en que se entrenó, la versión (`1.2.0`), los pesos
usados y el lector (`signal_source = "ecg_photo"`). El servicio arma la fila de características en ese
mismo orden; si falta una columna, va como vacía.

### 10.4 Por qué XGBoost

La elección se hizo en junio (ADR-001). El 27 de septiembre se repitió la comparación de seis familias
sin la fuga de los archivos repetidos: 490 imágenes únicas, la misma validación cruzada 5 × 5 (las 25
particiones idénticas para los seis modelos), pesos de clase en todos y, para los que lo necesitan,
imputación por mediana y escalado ajustados dentro de cada pliegue. La columna p es la prueba t de
remuestreo corregida de Nadeau y Bengio (2003), que corrige la varianza por el traslape entre los
conjuntos de entrenamiento de los pliegues (con 25 pliegues y una relación prueba/entrenamiento de 1/4):

$$
t = \frac{\bar d}{\sqrt{\left(\frac{1}{J} + \frac{n_{\text{prueba}}}{n_{\text{entrenamiento}}}\right)\hat\sigma_d^2}}, \qquad J = 25
$$

| Modelo | Exactitud | F1 macro | Sens. MI | Sens. HB | Sens. PMI | Diferencia con XGBoost | p (t corregida) | Tiempo de las 25 corridas |
|---|---|---|---|---|---|---|---|---|
| **XGBoost** | 0.903 ± 0.019 | 0.842 | 0.547 | 0.939 | 0.832 | — | — | 159 s |
| Regresión logística | 0.890 ± 0.035 | 0.842 | 0.687 | 0.934 | 0.776 | -0.013 | 0.481 | 1 s |
| MLP | 0.890 ± 0.029 | 0.829 | 0.627 | 0.953 | 0.734 | -0.013 | 0.402 | 11 s |
| SVM RBF | 0.890 ± 0.030 | 0.819 | 0.500 | 0.952 | 0.799 | -0.013 | 0.330 | 1 s |
| Random Forest | 0.879 ± 0.023 | 0.762 | 0.280 | 0.968 | 0.720 | -0.024 | 0.033 | 30 s |
| k-NN (k=5) | 0.787 ± 0.020 | 0.615 | 0.247 | 0.931 | 0.267 | -0.116 | < 0.001 | 2 s |

XGBoost queda primero en exactitud, pero la diferencia con la regresión logística, la MLP y la SVM (1.3
puntos) no es significativa (p de 0.33 a 0.48). Sí lo es contra Random Forest (2.4 puntos, p = 0.033)
y contra k-NN. Sin la fuga, Random Forest dejó de ganar: con la partición por imagen memorizaba mejor
las copias. Hay un dato que conviene decir antes de que lo pregunten: la regresión logística detecta
más infartos (0.687 contra 0.547) con el mismo F1 macro. Con 30 infartos la diferencia no alcanza para
concluir, pero es una razón más para revisar el umbral de MI (sección 11.3) antes de cambiar de modelo.

La comparación original, del 21 de septiembre en el notebook, se hizo con partición por imagen: Las seis se entrenaron sobre las mismas 247 características de
morfología y con la misma validación cruzada de 5 pliegues, y se midió también su costo de cómputo,
porque el requisito RNF-05 exige responder en menos de 5 s en CPU. Las cifras son del pipeline de
capas y tienen la fuga de la sección 11.1; se conservan por sus tiempos y tamaños.

| Modelo | Exactitud (CV) | F1 macro | Entrenamiento (ms) | Inferencia (µs por muestra) | Tamaño (KB) |
|---|---|---|---|---|---|
| Random Forest | 0.971 ± 0.013 | 0.970 | 1 195 | 456.5 | 4 866 |
| **XGBoost** | 0.964 ± 0.019 | 0.964 | 8 651 | 124.7 | 1 411 |
| MLP (red pequeña) | 0.958 ± 0.019 | 0.957 | 979 | 26.6 | 586 |
| SVM (RBF) | 0.943 ± 0.029 | 0.940 | 91 | 176.6 | 1 130 |
| Regresión logística | 0.941 ± 0.022 | 0.939 | 109 | 17.6 | 20 |
| k-NN | 0.773 ± 0.038 | 0.747 | 28 | 42.4 | 1 810 |

En junio Random Forest sacó 0.007 más de exactitud, una diferencia menor que la desviación de los dos,
y sin fuga queda por debajo. Se eligió XGBoost por cuatro razones:

1. Acepta valores faltantes sin imputar. Una derivación ilegible no obliga a inventar números.
2. Infiere 3.7 veces más rápido que Random Forest y su modelo ocupa menos de un tercio.
3. Funciona bien con pocos datos cuando se regulariza (profundidad 4, submuestreo).
4. Se explica con importancia de variables y con SHAP (Lundberg y Lee, 2017), que reparte la predicción
   entre las características y las clases.

La MLP y la SVM compiten en exactitud, pero necesitan escalar las características y son menos
transparentes. k-NN sufre con 299 dimensiones: las distancias pierden sentido.

### 10.5 Por qué no una red neuronal profunda

Las CNN publicadas sobre este mismo dataset reportan más de 90 % de exactitud. El equipo no las usó por
las razones de la sección 2.1: 928 imágenes son pocas para una CNN de imagen, sus millones de
parámetros suelen requerir GPU para responder rápido y sus decisiones son difíciles de explicar a un
médico. El modelo 1.2.0 pesa 1.5 MB. En esta PC clasifica en lote unas 5 000 imágenes por segundo (0.2
ms cada una); una llamada individual, como la del servicio, tarda unos 36 ms, casi todo en armar la
tabla y repartir hilos. Frente a los 3 a 4 s de la lectura de la foto, el clasificador no pesa.

El aprendizaje profundo no quedó descartado para siempre. La ruta trazada en el notebook es: primero
validar las características con PTB-XL, después juntar fotos reales tomadas con el escáner de la app y,
sólo con un conjunto grande de ellas, evaluar una CNN de una dimensión sobre la señal ya digitalizada
(no sobre los píxeles), que conserva el bajo costo.

Tampoco se exportó el modelo a ONNX, aunque el plan original lo mencionaba. Sólo el clasificador se
puede exportar; la lectura de la foto es OpenCV y NumPy. El cuello de botella está en la visión, así
que ONNX aportaría poco. La unidad desplegable es el contenedor.

### 10.6 En qué se puso el énfasis

El tiempo del módulo no se repartió por igual, y la distribución fue deliberada. La mayor parte se fue
en leer la foto: el lector mide 1 563 líneas y el entrenamiento, 246. Cinco de los seis clasificadores
probados pasan de 0.94 en el dataset limpio (sección 10.4), así que el clasificador no era el problema.
Lo que decide si CardioDetect sirve en un consultorio es leer bien una foto de celular (riesgo R-05 del
proyecto), y ahí se concentró el trabajo de septiembre.

Dentro del modelo, la prioridad fue no perder infartos: la sensibilidad por clase manda sobre la
exactitud, y la de MI debe ser 1.0 (ADR-005). Ese objetivo parecía cumplido con la partición por
imagen; sin la fuga de los archivos repetidos no lo está (0.60, sección 11.3), y es lo primero que hay
que corregir. Después del desfase de septiembre se agregó otra: que el
modelo vea lo mismo al entrenar y al predecir. Cada cambio del lector se acompañó de un
reentrenamiento, y desde 1.2.0 los dos caminos son el mismo código.

En el lector, el criterio fue rechazar antes que equivocarse: cada paso tiene una compuerta, aunque eso
baje el número de fotos leídas. Y en la evaluación, el equipo buscó pruebas que pudieran contradecir la
exactitud alta (controles de atajos, arnés de degradaciones, banco sintético y fotos reales), porque
una exactitud de 0.97 en escaneos limpios dice poco sobre fotos.

### 10.7 Versiones del modelo

| Versión | Fecha | Lector | CV (5 pliegues) | Prueba (exactitud) | Qué cambió |
|---|---|---|---|---|---|
| 1.0.0 | 24 de junio | Capas 1 a 9 | 0.949 ± 0.023 | 0.978 | Primera versión; pesos balanceados desde la segunda sesión de ese día |
| 1.1.0 | 17 de septiembre | Capas con filas por trazos (3b) | 0.924 ± 0.038 | 0.968 | Reentrenado tras descubrir el desfase entre entrenamiento y servicio; desplegado el 18 como `cardio-ia:v3` |
| 1.2.0 | 23 de septiembre | `ecg_photo` | 0.970 ± 0.010 | 0.968 | Dataset leído con el lector de fotos; desplegado el 24 como `cardio-ia:v4` |

Las cifras de CV y prueba de las tres versiones se calcularon con partición por imagen y tienen la
fuga de los archivos repetidos. Sirven para comparar versiones entre sí; la del modelo 1.2.0 sin fuga
es 0.903 ± 0.019 (sección 11.2).

Los respaldos de los modelos anteriores están en `outputs/model_2026-06_respaldo/` y
`outputs/model_1.1.0_respaldo/`.

### 10.8 El umbral de decisión para infarto

El servicio elige la clase de mayor probabilidad. El notebook midió qué pasaría si se bajara el umbral
de MI para no perder ningún infarto, aceptando más falsos positivos (cifras del 21 de septiembre,
pipeline de capas, con la fuga de los archivos repetidos):

| Umbral de MI | Sensibilidad MI | Precisión MI | Falsos positivos |
|---|---|---|---|
| 0.5 | 1.000 | 0.992 | 2 |
| 0.4 | 1.000 | 0.988 | 3 |
| 0.3 | 1.000 | 0.972 | 7 |
| 0.2 | 1.000 | 0.972 | 7 |
| 0.1 | 1.000 | 0.948 | 13 |

Con esas cifras, bajar el umbral sólo habría sumado falsos positivos, y el servicio conservó la clase
más probable. Sin la fuga la conclusión se invierte: la sensibilidad de MI es 0.60 con la clase más
probable y 0.83 con umbral 0.2, con 6 falsos positivos en 460 ECG (sección 11.3). El umbral está
pendiente de fijarse con una validación anidada.

---

## 11. Resultados del modelo 1.2.0

El modelo 1.2.0 se entrenó el 23 de septiembre de 2026 a las 20:12. Hasta el 24 de septiembre se
reportó que acertaba el 96.8 % de 186 imágenes de prueba y que detectaba los 48 infartos agudos. El 27
de septiembre se descubrió que esas cifras están infladas: el dataset repite archivos (sección 4.1) y
119 de las 186 imágenes de prueba eran copias exactas de imágenes de entrenamiento. Medido sin esa
fuga, el mismo método de entrenamiento acierta alrededor del **90 %** de los ECG que no vio, y su
sensibilidad para infarto agudo es de alrededor de **0.60**, con un intervalo muy ancho porque sólo hay
30 infartos distintos. Esta sección da primero las cifras sin fuga, que son las que hay que defender, y
después las publicadas, para saber de dónde salían.

Todas las cifras nuevas salen de `ai/evaluate_model.py` (corrido el 27 de septiembre) y quedan en
`ai/outputs/model/evaluacion/`. Los intervalos de confianza al 95 % son de Wilson para la exactitud y de
Clopper-Pearson (exactos) para la sensibilidad y la especificidad.

### 11.1 Cómo se descubrió la fuga

Al revisar los errores del conjunto de prueba, dos imágenes distintas (`PMI(63).jpg` y
`PMI(149).jpg`) tenían exactamente las mismas probabilidades hasta el cuarto decimal. Eso sólo pasa si
las características son idénticas. El MD5 de cada archivo confirmó que son el mismo archivo con otro
nombre, y que el patrón se repite en todo el dataset: 927 imágenes, 490 archivos distintos (sección
4.1). La partición 80/20 de `train_model.py` se hizo por imagen, sin saber de las copias, así que una
copia podía caer en entrenamiento y otra en prueba.

| Imágenes de prueba | n | Aciertos | Exactitud (IC 95 %) |
|---|---|---|---|
| Con su copia exacta en entrenamiento | 119 (48 MI, 45 Normal, 26 PMI) | 119 | 1.000 (0.969 a 1.000) |
| Sin copia en entrenamiento | 67 (47 HB, 12 Normal, 8 PMI) | 61 | 0.910 (0.818 a 0.958) |
| Todas | 186 | 180 | 0.968 (0.931 a 0.985) |

Los seis errores publicados están todos en las 67 imágenes que el modelo no había visto. Ninguno de los
48 infartos de prueba era inédito: la sensibilidad de 1.0 para MI medía memoria, no generalización. El
modelo desplegado, evaluado sólo en los 57 archivos distintos que nunca vio al entrenarse, acierta el
91.2 % (0.811 a 0.962), pero entre ellos no hay ningún infarto.

No hay otras fugas por casi duplicados: dos archivos distintos nunca se parecen como una copia (la
correlación máxima de sus imágenes, sin la plantilla común de la hoja, fue 0.78, contra 1.0 de las
copias), y las 119 imágenes de prueba con correlación de 0.95 o más con alguna de entrenamiento son
exactamente las 119 copias.

### 11.2 Métricas sin fuga

Se usaron tres protocolos que no dejan que un mismo ECG esté a la vez en entrenamiento y en prueba. Los
tres entrenan XGBoost con la misma configuración y los mismos pesos de clase que el modelo desplegado.

| Protocolo | Qué se hace | Exactitud | F1 macro | Sens. HB | Sens. MI | Sens. Normal | Sens. PMI |
|---|---|---|---|---|---|---|---|
| A. Imágenes únicas, validación cruzada 5 × 5 | Una imagen por archivo (490); 5 pliegues estratificados repetidos 5 veces | 0.903 ± 0.019 | 0.842 ± 0.041 | 0.939 | 0.547 ± 0.170 | 0.962 | 0.832 |
| B. Las 927 con pliegues por archivo, 5 × 5 | Todas las copias de un archivo caen en el mismo pliegue; la métrica cuenta un ECG por archivo | 0.911 ± 0.021 | 0.852 ± 0.036 | 0.959 | 0.553 ± 0.150 | 0.962 | 0.823 |
| C. Partición 80/20 de las únicas | 392 para entrenar, 98 inéditas para probar (47 HB, 6 MI, 28 Normal, 17 PMI) | 0.888 (0.810 a 0.936) | 0.833 | 0.936 | 0.500 (3 de 6) | 0.929 | 0.824 |

El protocolo B entrena como el modelo desplegado, con las copias dentro del entrenamiento (así un infarto
repetido ocho veces pesa ocho veces), y da casi lo mismo que el A. Las copias no cambian lo que el modelo
aprende; lo que cambiaban era la evaluación.

Para las métricas que necesitan probabilidades se usó una corrida de 5 pliegues del protocolo A, en la
que cada uno de los 490 ECG recibe una predicción de un modelo que no lo vio:

| Métrica (490 ECG, fuera de pliegue) | Valor |
|---|---|
| Exactitud | 0.904 (0.875 a 0.927) |
| Exactitud balanceada | 0.828 |
| F1 macro | 0.854 |
| Coeficiente de correlación de Matthews | 0.853 |
| ROC-AUC macro, uno contra el resto | 0.987 |
| Pérdida logarítmica | 0.242 |
| Puntaje de Brier multiclase | 0.136 |
| Error de calibración esperado (10 intervalos) | 0.031 |

| Clase | ECG distintos | Sensibilidad (IC 95 %) | Especificidad (IC 95 %) | VPP | ROC-AUC | PR-AUC |
|---|---|---|---|---|---|---|
| HB | 232 | 0.948 (0.911 a 0.973) | 0.911 (0.869 a 0.943) | 0.905 | 0.983 | 0.982 |
| MI | 30 | 0.600 (0.406 a 0.773) | 0.996 (0.984 a 1.000) | 0.900 | 0.990 | 0.899 |
| Normal | 142 | 0.951 (0.901 a 0.980) | 0.977 (0.955 a 0.990) | 0.944 | 0.997 | 0.993 |
| PMI | 86 | 0.814 (0.716 a 0.890) | 0.965 (0.943 a 0.981) | 0.833 | 0.978 | 0.924 |

El F1 por clase, que combina sensibilidad y VPP, queda en 0.93 para HB, 0.72 para MI, 0.95 para Normal
y 0.82 para PMI; su promedio es el F1 macro de 0.854.

Matriz de confusión fuera de pliegue (filas: clase real; columnas: predicha):

| Real \ Predicha | HB | MI | Normal | PMI |
|---|---|---|---|---|
| HB | 220 | 1 | 3 | 8 |
| MI | 8 | 18 | 2 | 2 |
| Normal | 2 | 1 | 135 | 4 |
| PMI | 13 | 0 | 3 | 70 |

La línea base de adivinar la clase más frecuente es 0.47 (HB) sobre las 490 únicas; la del azar
estratificado, 0.34. El modelo está muy por encima de las dos, y la prueba de permutación de la sección
12.3 lo confirma.

### 11.3 Infarto agudo: la cifra que más cambió

La sensibilidad para MI pasó de 1.00 a 0.60. De los 30 infartos distintos, el modelo sin fuga clasificó
18 como MI, 8 como HB, 2 como Normal y 2 como PMI. Pero su ROC-AUC para MI es 0.990: el modelo casi
siempre le da a un infarto más probabilidad de MI que a lo que no es infarto. El problema es el punto de
decisión. Con sólo 30 ECG de MI (6 % de los únicos), la probabilidad de MI de un infarto nuevo queda
muchas veces entre 0.2 y 0.5, y la regla de la clase más probable elige otra.

Si se bajara el umbral (MI si su probabilidad llega a `t`; si no, la más probable de las otras), estas
serían las cifras fuera de pliegue:

| Umbral de MI | Sensibilidad MI (IC 95 %) | VPP de MI | Falsos positivos | Exactitud global |
|---|---|---|---|---|
| 0.50 | 0.567 (0.374 a 0.745) | 0.944 | 1 | 0.904 |
| 0.40 | 0.667 (0.472 a 0.827) | 0.870 | 3 | 0.906 |
| 0.30 | 0.767 (0.577 a 0.901) | 0.852 | 4 | 0.910 |
| 0.20 | 0.833 (0.653 a 0.944) | 0.806 | 6 | 0.910 |
| 0.10 | 0.867 (0.693 a 0.962) | 0.684 | 12 | 0.900 |
| 0.05 | 0.933 (0.779 a 0.992) | 0.596 | 19 | 0.892 |

Con umbral 0.5 la sensibilidad es un poco menor que con la clase más probable (0.567 contra 0.600),
porque con cuatro clases una clase puede ganar con menos de 0.5. Un umbral de 0.2 subiría la
sensibilidad a 0.83 con 6 falsos positivos entre 460 ECG que no son infarto, sin bajar la exactitud
global. Esta tabla se calculó sobre las mismas predicciones con que se elegiría el umbral, así que es
optimista; para fijarlo haría falta una validación anidada. El servicio desplegado sigue usando la clase
más probable, y la regla de alerta urgente del backend exige MI con 60 % o más (documento 02).

Con 30 infartos distintos, cualquier sensibilidad de MI tiene un intervalo de ±0.18 alrededor. Que el
infarto no se pierda es la prioridad del proyecto (ADR-005), y este es el punto débil real del modelo.

### 11.4 Calibración y ajuste al entrenamiento

La calibración es aceptable en promedio: el error de calibración esperado fuera de pliegue es 0.031 y
el puntaje de Brier 0.136. En el conjunto de prueba publicado, la confianza media fue 0.987 en los
aciertos y 0.842 en los errores, y el diagrama de fiabilidad fue este:

| Confianza de la clase elegida | Imágenes | Confianza media | Exactitud real |
|---|---|---|---|
| 0.5 a 0.6 | 1 | 0.577 | 1.000 |
| 0.7 a 0.8 | 2 | 0.727 | 0.000 |
| 0.8 a 0.9 | 5 | 0.847 | 0.600 |
| 0.9 a 1.0 | 178 | 0.991 | 0.989 |

Una confianza de 0.99 en una foto de celular no significa 99 aciertos de cada 100: esta calibración es
del dataset, sin la brecha de dominio de las fotos. En el entrenamiento, el modelo acierta el 100 % de
las 741 imágenes con pérdida logarítmica de 0.0039: interpola sus datos de entrenamiento, algo esperable
con 1 600 árboles y pocas imágenes. La distancia entre esa cifra y el 0.90 sin fuga es la medida de su
sobreajuste.

### 11.5 Las cifras publicadas hasta el 24 de septiembre

Estas son las métricas que produjo `train_model.py` y que están en `outputs/model/metrics.json`. Son
correctas como cálculo, pero la partición tiene la fuga de la sección 11.1.

| Métrica (con fuga) | Valor |
|---|---|
| Exactitud en validación cruzada (5 pliegues, sin pesos) | 0.970 ± 0.010 |
| F1 macro en validación cruzada | 0.967 ± 0.012 |
| Exactitud en prueba (186 imágenes) | 0.968 (0.931 a 0.985; bootstrap de 2 000 remuestreos: 0.941 a 0.989) |
| F1 macro, exactitud balanceada, MCC, kappa de Cohen | 0.965, 0.964, 0.957, 0.957 |
| ROC-AUC macro uno contra el resto | 0.999 |
| Pérdida logarítmica, Brier, ECE | 0.098, 0.052, 0.019 |

| Clase | Imágenes de prueba | Precisión | Sensibilidad | F1 |
|---|---|---|---|---|
| MI | 48 | 1.000 | 1.000 | 1.000 |
| Normal | 57 | 0.966 | 1.000 | 0.983 |
| PMI | 34 | 0.941 | 0.941 | 0.941 |
| HB | 47 | 0.956 | 0.915 | 0.935 |

| Real \ Predicha | HB | MI | Normal | PMI |
|---|---|---|---|---|
| HB | 43 | 0 | 2 | 2 |
| MI | 0 | 48 | 0 | 0 |
| Normal | 0 | 0 | 57 | 0 |
| PMI | 2 | 0 | 0 | 32 |

Los seis errores fueron `HB(189)` y `HB(10)` (predichas PMI con 0.92 y 0.84), `HB(60)` y `HB(99)`
(predichas Normal con 0.84 y 0.99) y `PMI(63)` y `PMI(149)` (predichas HB con 0.73; son el mismo
archivo). Las diez imágenes que el modelo falla en las cinco repeticiones de la validación cruzada son
todas HB.

Los pesos de clase no cambiaron nada en esta partición: el mismo modelo entrenado sin pesos dio la misma
matriz de confusión. Con la fuga, el modelo no necesitaba compensar el desbalance para acertar las
copias.

La validación cruzada 5 × 5 sobre las 927 imágenes con partición por imagen da 0.981 ± 0.010. La misma
validación con imágenes únicas da 0.903 ± 0.019: la fuga sumaba unos 8 puntos de exactitud y convertía
una sensibilidad de MI de 0.55 en 1.00.

### 11.6 Qué características usa el modelo

La importancia se midió con SHAP (Lundberg y Lee, 2017) sobre el modelo desplegado, en las 490
imágenes únicas. `shap.TreeExplainer` calcula, para cada imagen y cada clase, cuánto mueve cada
característica el puntaje (en log-odds) respecto al valor esperado. La tabla da el promedio del valor
absoluto por clase y el signo de la relación: una correlación positiva entre el valor de la
característica y su SHAP significa que valores altos empujan hacia esa clase.

| Clase | Características que más la mueven | Lectura |
|---|---|---|
| HB | `V6_hr` (1.00; correlación +0.85), `I_hr` (0.62; +0.82), `V6_rr_mean` (0.30; −0.84), `V2_st_level` (0.27; −0.61) | Frecuencia alta y R-R corto: taquicardia, coherente con «latido anormal» |
| MI | `aVL_kurt` (0.90; −0.52), `aVF_zero_cross` (0.34; −0.71), `rhythm_st_level` (0.29; +0.23), `aVF_st_level` (0.26; +0.51) | QRS menos picudo en aVL y ST elevado en aVF y en la tira de ritmo: patrón de infarto inferior con cambio recíproco en aVL |
| Normal | `V2_t_amp` (1.14; +0.79), `III_iqr` (0.48; −0.64), `aVL_hr` (0.41; −0.71), `III_mean_abs` (0.38; −0.68) | Onda T positiva en V2 y poca actividad en DIII |
| PMI | `V3_mean` (0.60; −0.72), `V2_mean` (0.56; −0.78), `V4_t_amp` (0.46; −0.79), `V3_t_amp` (0.37; −0.71) | Deflexiones negativas y T baja o invertida en V2 a V4: secuela de infarto anterior |

| Derivación | Parte del total de SHAP | Descriptor | Parte del total |
|---|---|---|---|
| V2 | 19.7 % | `hr` | 15.9 % |
| V3 | 11.2 % | `t_amp` | 13.2 % |
| V6 | 10.4 % | `mean` | 9.7 % |
| aVL | 9.6 % | `kurt` | 8.1 % |
| aVF | 8.5 % | `st_level` | 7.9 % |
| DI | 7.6 % | `iqr` | 7.6 % |
| DIII | 6.7 % | `mean_abs` | 6.2 % |
| V4 | 5.7 % | `qrs_amp` | 3.6 % |
| Ritmo | 5.4 % | `zero_cross` | 3.4 % |
| V5, aVR, DII, V1 | 4.3 %, 3.8 %, 3.7 %, 3.5 % | Los 14 restantes | 24.6 % |

El valor esperado (el puntaje de partida de cada clase) fue 0.35 para HB, −0.15 para MI, −0.30 para
Normal y 0.12 para PMI. Por ganancia total de XGBoost, las diez primeras son `V2_t_amp`, `V6_hr`,
`aVL_kurt`, `V2_skew`, `I_hr`, `V3_mean`, `III_iqr`, `V6_rr_mean`, `rhythm_st_level` y `V2_hr`, casi las
mismas que por SHAP.

Dos advertencias. La primera: SHAP explica al modelo, no a la fisiología; que `V6_hr` mueva HB dice que
el modelo usa la frecuencia, no que toda arritmia sea taquicardia. La segunda: la columna `median`, que
es ruido numérico (sección 9.1), recibe el 0.7 % del SHAP total: el modelo encontró algo que usar en
ella, que es otra forma de sobreajuste pequeño.

### 11.7 Comparación con el modelo anterior (con fuga)

| | 1.1.0 | 1.2.0 |
|---|---|---|
| Exactitud en prueba | 0.968 | 0.968 |
| F1 macro | 0.968 | 0.965 |
| Sensibilidad MI | 1.00 | 1.00 |
| Sensibilidad HB | 0.87 | 0.91 |
| Sensibilidad PMI | 1.00 | 0.94 |
| ROC-AUC | 0.999 | 0.999 |

Las dos columnas tienen la fuga de la sección 11.1, así que sólo sirven para comparar versiones entre sí. Cambiar de lector no costó exactitud en el dataset. Mejoró HB y bajó PMI. La validación cruzada subió
de 0.924 ± 0.038 a 0.970 ± 0.010, con cuatro veces menos dispersión entre pliegues. La ganancia real
del lector nuevo no se ve en estas cifras, porque el dataset son escaneos limpios: se ve en las fotos
(sección 11.8).

### 11.8 Fotos reales

Se bajaron del contenedor `ecg` de Azure las fotos subidas desde la app entre el 13 y el 23 de
septiembre. De 20 fotos:

| Grupo | Fotos | Resultado |
|---|---|---|
| No eran un ECG (una cara, la captura de un video) | 2 | Las dos rechazadas con `no_grid` |
| Hojas leídas en su formato correcto | 14 | Incluida la hoja doblada; en 2 se perdió una de las tres tiras de ritmo, lo que no mueve las 12 derivaciones |
| Hojas rechazadas | 4 | Una sombra tapaba el primer cuarto (`rows_cut`), en dos el seguimiento perdió filas y en una no se veían las filas |

Estas fotos no tienen un diagnóstico confirmado, así que no miden la exactitud del clasificador en
fotos reales: miden si la hoja se lee bien. La exactitud en fotos reales sigue sin medirse (sección 17).

### 11.9 Tres predicciones de ejemplo

Corridas el 24 de septiembre en la PC de desarrollo, con el modelo 1.2.0 y sin generar las imágenes del
procesamiento:

| Imagen | Formato leído | Clase y confianza | FC | QRS | QT / QTc (Bazett) | Tiempo |
|---|---|---|---|---|---|---|
| `samples/dataset_MI_ejemplo.jpg` | 3×4 + 1 | MI, 0.998 | 81 lpm | 114 ms | 344 / 400 ms | 4.3 s |
| `samples/dataset_Normal_ejemplo.jpg` | 3×4 + 1 | Normal, 0.999 | 77 lpm | 82 ms | 364 / 413 ms | 3.2 s |
| `samples/Prueba3.jpg` (foto de celular) | 6×2 + 1 | Normal, 0.999 | 44 lpm | 94 ms | 394 / 337 ms | 3.9 s |

La foto de celular se leyó como 6×2 con una tira de ritmo; su escala de voltaje salió de la cuadrícula
porque no se encontró el pulso. El tiempo de la primera imagen puede incluir la carga inicial de
algunas librerías. Los tres quedan dentro de los 5 s del requisito RNF-05, pero con menos margen que el
pipeline anterior (unos 2.6 s por imagen del dataset).

Las tres son imágenes que el modelo vio al entrenarse o copias de ellas: sirven para mostrar el tiempo y la forma de la respuesta, no la exactitud.

### 11.10 Cifras del notebook (con fuga)

El notebook de defensa se ejecutó por última vez el 21 de septiembre, con el pipeline de capas y la
configuración de morfología (247 características). Su validación cruzada repetida 5 × 5 (25 corridas
sobre las 928 imágenes) dio una exactitud de 0.961 ± 0.007 y estas sensibilidades con intervalo de
confianza al 95 %: MI 1.000 ± 0.000, Normal 0.982 ± 0.010, PMI 0.951 ± 0.020 y HB 0.901 ± 0.022. El
infarto no se perdió en ninguna de las 25 particiones. El notebook no se ha vuelto a ejecutar con el
lector de fotos.

Esas particiones también fueron por imagen, así que tienen la fuga de la sección 11.1: la sensibilidad de MI de 1.000 en las 25 particiones es la misma memoria. Las cifras sin fuga son las de la sección 11.2.

---

## 12. Validez: ¿aprende fisiología o atajos?

Un modelo sobre imágenes médicas puede acertar por razones que no tienen que ver con la enfermedad. Si
cada clase del dataset se hubiera escaneado con un equipo distinto, el modelo podría aprender a
reconocer el escáner (*shortcut learning*; Geirhos et al., 2020) y fallar con datos nuevos, incluso
en subgrupos que las métricas globales no muestran (Oakden-Rayner et al., 2020). La exactitud cercana a
0.97 se revisó con esa desconfianza.

### 12.1 Modelos de control

El notebook entrenó modelos con un solo grupo de características cada uno. Si un grupo que no describe
la señal cardiaca clasificara bien, habría un atajo. Cifras del 21 de septiembre (pipeline de capas):

| Control | Características | Exactitud (CV) | Lectura |
|---|---|---|---|
| Sólo calibración | 7 (píxeles por mm, segundos y milivoltios por píxel, medidas del pulso) | 0.333 ± 0.009 | Cerca del azar (0.25): la forma de escanear no delata la clase |
| Sólo nivel absoluto | 52 | 0.925 ± 0.026 | Alto pero ambiguo: mezcla desnivel ST real con deriva de la línea base |
| Sólo morfología | 247 | 0.964 ± 0.019 | Igual que el modelo completo: hay señal diagnóstica real |
| Todas | 299 | 0.962 ± 0.018 | Referencia |

Los metadatos de calibración resultaron casi idénticos entre clases (la misma mediana de pulso en las
cuatro). La forma de las ondas basta para clasificar, y el modelo no depende de cómo se adquirió la
imagen. El notebook recomendó entrenar sólo con morfología, por ser igual de exacta y más robusta. El
modelo 1.2.0 sigue usando las 299, porque `train_model.py` no tiene todavía la opción de excluir el
nivel absoluto.

Esas cifras tienen la fuga de la sección 11.1. El 27 de septiembre se repitió la ablación sin ella, con
el lector de fotos: 490 imágenes únicas, validación cruzada 5 × 5 y pesos de clase. Cada fila entrena
XGBoost sólo con ese grupo de características (el control de calibración no se pudo repetir porque el
lector nuevo no guarda esos parámetros como características):

| Grupo | Características | Exactitud | F1 macro | Sens. HB | Sens. MI | Sens. Normal | Sens. PMI |
|---|---|---|---|---|---|---|---|
| Todas | 299 | 0.903 ± 0.019 | 0.842 | 0.939 | 0.547 | 0.962 | 0.832 |
| Morfología (sin nivel absoluto) | 247 | 0.906 ± 0.020 | 0.844 | 0.941 | 0.553 | 0.966 | 0.837 |
| Sólo nivel absoluto (`mean`, `median`, `min`, `max`) | 52 | 0.771 ± 0.043 | 0.696 | 0.801 | 0.407 | 0.858 | 0.671 |
| Sólo los 14 descriptores estadísticos | 182 | 0.865 ± 0.045 | 0.783 | 0.922 | 0.487 | 0.930 | 0.732 |
| Sólo los 9 descriptores clínicos | 117 | 0.900 ± 0.024 | 0.831 | 0.933 | 0.507 | 0.972 | 0.832 |
| Sin la tira de ritmo | 276 | 0.907 ± 0.023 | 0.848 | 0.946 | 0.560 | 0.956 | 0.841 |
| Sólo la tira de ritmo | 23 | 0.715 ± 0.042 | 0.590 | 0.884 | 0.407 | 0.776 | 0.266 |
| Sólo derivaciones de los miembros (DI a aVF) | 138 | 0.834 ± 0.036 | 0.744 | 0.922 | 0.487 | 0.911 | 0.590 |
| Sólo precordiales (V1 a V6) | 138 | 0.886 ± 0.023 | 0.793 | 0.932 | 0.407 | 0.940 | 0.844 |
| Sólo frecuencia y R-R (`hr`, `rr_mean`, `rr_std`, `n_beats`) | 52 | 0.724 ± 0.033 | 0.515 | 0.894 | 0.027 | 0.815 | 0.356 |
| Sólo el desnivel ST (`st_level`) | 13 | 0.631 ± 0.040 | 0.592 | 0.700 | 0.613 | 0.707 | 0.326 |

Cinco lecturas:

1. **299 contra 247.** Quitar el nivel absoluto no cambia nada (0.906 contra 0.903, dentro de una
   desviación). La pregunta que el notebook dejó abierta tiene respuesta: da igual para la exactitud, y
   las 247 son preferibles por robustez, porque el nivel absoluto mezcla desnivel ST real con deriva de
   la línea base.
2. **El nivel absoluto solo ya no clasifica bien.** Con la fuga daba 0.925; sin ella, 0.771. Parte de
   lo que parecía un atajo fuerte era memoria de copias.
3. **Los 9 descriptores clínicos sostienen casi todo** (0.900 con 117 columnas). Los estadísticos solos
   quedan en 0.865.
4. **La tira de ritmo no aporta** (0.907 sin ella). Sola da 0.715, con PMI en 0.27: a 50 Hz la forma de
   onda casi no sirve (secciones 5.14 y 9.2).
5. **El desnivel ST, solo, detecta más infartos que el modelo completo** (0.613 contra 0.547), aunque
   su exactitud global es la más baja (0.631). Las 13 columnas de ST llevan la señal del infarto, y en el
   modelo completo se diluye entre 299. La frecuencia y los R-R solos distinguen HB (0.894) y casi nada
   más (MI 0.027): el latido anormal del dataset es, sobre todo, un problema de frecuencia.

Es una decisión pendiente usar las 247 al reentrenar (sección 17).

### 12.2 El desfase entre entrenamiento y servicio

El 17 de septiembre se encontró que el modelo de junio recibía en producción características calculadas
por código más nuevo que el que generó sus datos de entrenamiento. `compare_features.py` lo midió sobre
las mismas 186 imágenes de prueba:

| Modelo y características | Exactitud | Sens. HB | Sens. MI | Sens. Normal | Sens. PMI |
|---|---|---|---|---|---|
| Junio con características de junio | 0.978 | 0.915 | 1.000 | 1.000 | 1.000 |
| Junio con características actuales (lo que pasaba en producción) | 0.806 | 0.489 | 0.812 | 0.947 | 1.000 |
| 1.1.0 con características actuales | 0.968 | 0.872 | 1.000 | 1.000 | 1.000 |

Las tres filas se midieron en la misma partición por imagen, con la fuga de los archivos repetidos
(sección 11.1). Los valores absolutos están inflados, pero la comparación entre filas sigue valiendo
porque la fuga es la misma para las tres. El daño no fue parejo: la mitad de los latidos anormales y
uno de cada cinco infartos cambiaban de clase. Nada lo había detectado, porque las pruebas revisaban el contrato del servicio y no la
coherencia del modelo con el código. La lección quedó como regla (sección 2.5) y, desde 1.2.0, como
diseño: un solo lector para las dos rutas.

**Un desfase menor que quedó en 1.2.0.** Un solo lector para las dos rutas evita el desfase sólo si el
dataset se vuelve a leer después de cada cambio del lector. El dataset se leyó el 23 de septiembre entre
las 19:51 y las 20:09, el modelo se entrenó a las 20:13 y `ecg_photo.py` se modificó otra vez el 24 a
las 05:43, antes de desplegar. El servicio corre, entonces, una versión del lector un poco más nueva que
la que produjo las señales de entrenamiento.

El 27 de septiembre se midió el efecto (`evaluate_model.py parity`): 20 imágenes de prueba, 5 por
clase, se leyeron con la ruta completa del servicio (`read_photo`, `to_model_signals`,
`image_features`) y se compararon con su fila de `features.csv`.

| Medida | Resultado |
|---|---|
| Imágenes con la misma clase predicha | 20 de 20 |
| Mayor cambio de probabilidad de cualquier clase | 0.009 |
| Características idénticas por imagen | De 36 a 48 de 299; el resto cambia poco (diferencia relativa mediana de 0 a 0.7 %), sobre todo las frecuencias por el eje de tiempo |
| Caso extremo | `MI(206).jpg`: la lectura cambió de verdad (`aVF_energy` de 1.1 a 72.0, `aVF_hr` de 107 a 54 lpm); aun así la clase no cambió |
| Tiempo de la ruta del servicio | 3.1 s por imagen en promedio |

El efecto sobre las predicciones es despreciable en esta muestra, pero la regla se rompió y hay que
restaurarla: releer el dataset con el lector actual y reentrenar, lo que conviene hacer junto con la
corrección de los duplicados (sección 17).

### 12.3 ¿Mejor que el azar? Prueba de permutación

Si las características no tuvieran relación con el diagnóstico, un modelo entrenado con las etiquetas
barajadas debería acertar tanto como uno con las etiquetas reales. Se barajaron las 490 etiquetas 50
veces y se entrenó el mismo XGBoost con validación cruzada de 3 pliegues cada vez:

| Medida | Valor |
|---|---|
| Exactitud con las etiquetas reales (3 pliegues) | 0.896 |
| Exactitud con etiquetas barajadas | 0.404 ± 0.025 (máximo 0.451) |
| p | 0.020, es decir 1/51: ninguna permutación se acercó |

El p no puede bajar de 1/51 con 50 permutaciones; lo que importa es la distancia: la exactitud real está
a unas 20 desviaciones de la distribución nula. Que la media nula quede en 0.40 y no en 0.25 se debe a
que HB es el 47 % de los ECG y el modelo barajado tiende a predecirla.

### 12.4 Curva de aprendizaje

Para saber si más datos ayudarían, se entrenó con fracciones de los 392 ECG únicos de entrenamiento
(cinco submuestras estratificadas por tamaño) y se evaluó siempre en los mismos 98 inéditos:

| ECG de entrenamiento | Exactitud en los 98 inéditos | F1 macro | Sens. MI | Sens. HB | Sens. PMI |
|---|---|---|---|---|---|
| 39 | 0.761 ± 0.020 | 0.582 | 0.100 | 0.877 | 0.482 |
| 78 | 0.808 ± 0.033 | 0.662 | 0.133 | 0.847 | 0.741 |
| 118 | 0.851 ± 0.009 | 0.696 | 0.133 | 0.915 | 0.765 |
| 196 | 0.857 ± 0.014 | 0.746 | 0.267 | 0.906 | 0.788 |
| 274 | 0.878 ± 0.007 | 0.796 | 0.367 | 0.932 | 0.800 |
| 333 | 0.865 ± 0.011 | 0.758 | 0.267 | 0.923 | 0.788 |
| 392 | 0.888 | 0.833 | 0.500 | 0.936 | 0.824 |

La exactitud sigue subiendo al final (de 0.76 con 39 ECG a 0.89 con 392) y no se ve una meseta, así que
el límite está en los datos más que en el modelo. La sensibilidad de MI es la que más depende del
tamaño: con 30 infartos distintos en total, el conjunto de prueba tiene sólo 6, y cada uno vale 0.17.
Conseguir más infartos distintos es la mejora con más retorno.

### 12.5 La brecha de dominio

El dataset son escaneos nítidos y el uso real son fotos de celular. Se atacó por cuatro vías, en este
orden:

1. **Arnés de degradaciones** (junio, `augment.py` y `validate_robustness.py`). Degrada imágenes limpias
   con 8 transformaciones en 4 niveles y mide cuánto cae la lectura (sección 15.3). Con él se corrigió,
   por ejemplo, la rotación de 12°, cuya tasa de falla bajó de 16.7 % a 0 %.
2. **Escáner de documentos en la app** (septiembre). Recorta y endereza la hoja antes de subirla.
3. **Ubicar y enderezar la cuadrícula** (18 de septiembre, sección 6.2).
4. **Lector guiado por el papel** (23 de septiembre, sección 5), validado con hojas sintéticas
   fotografiadas y con fotos reales.

### 12.6 Lo que todavía no se sabe

Nadie ha medido cuántas veces acierta el clasificador en fotos reales con diagnóstico confirmado: no
existe todavía ese conjunto. Todo el entrenamiento viene de un solo origen de datos, así que no se
pueden descartar sesgos sutiles de su equipo o de su protocolo. Y las probabilidades del modelo no
están calibradas: una confianza de 0.99 no significa que el diagnóstico acierte 99 veces de cada 100.

---

## 13. Hallazgos por derivación

El prediagnóstico dice qué clase ve el modelo; los hallazgos dicen dónde mirar. Para cada una de las 12
derivaciones estándar se comparan cuatro medidas con la clase Normal del entrenamiento:

| Medida | Etiqueta que ve el médico |
|---|---|
| `st_level` | Desnivel ST |
| `r_amp` | Amplitud R anómala |
| `t_amp` | Onda T anómala |
| `qrs_amp` | QRS anómalo |

Con la media μ y la desviación σ de esa medida en las imágenes Normal (`baseline.json`), se calcula
cuántas desviaciones se aleja el paciente:

$$
z = \frac{x - \mu_{\text{Normal}}}{\sigma_{\text{Normal}}}
$$

Si |z| es 3 o más, se reporta el hallazgo con su derivación, su valor, la media normal, la dirección
(alta o baja) y el recuadro de la derivación en la foto original. Los hallazgos se ordenan del más
anómalo al menos. La respuesta incluye también la señal de esas derivaciones y la de DII, para que la
web las grafique.

En la imagen de ejemplo con infarto (`samples/dataset_MI_ejemplo.jpg`), los cinco hallazgos más fuertes
fueron: desnivel ST en aVL (z = −9.9), en aVF (z = 6.3), en V4 (z = −4.9), onda T en aVF (z = 4.6) y
desnivel ST en DII (z = 4.5). El ST alto en DII y aVF con el ST bajo en aVL es el patrón que la
literatura describe para un infarto de cara inferior con cambios recíprocos; la decisión es del médico.
La imagen de ejemplo Normal no dio ningún hallazgo.

Los hallazgos no son el diagnóstico. Un z de 3 dice que el valor es raro entre los ECG normales del
dataset, no que sea patológico. Su función en la web es llevar la mirada del médico a la derivación
correcta.

Tres precisiones que un evaluador puede pedir. La media y la desviación se calcularon sobre las 284
imágenes Normal, que son 142 ECG distintos repetidos dos veces: la media no cambia con la repetición y
la desviación queda multiplicada por raíz de 282/283, un 0.2 % menor. Los hallazgos son independientes
del clasificador: no explican por qué XGBoost eligió una clase (eso lo hace SHAP, sección 11.6), sólo
señalan qué se sale de lo normal. Y con 48 comparaciones por imagen (12 derivaciones por 4 medidas) y
un umbral de |z| ≥ 3, una imagen normal con distribución gaussiana tendría en promedio 0.13 hallazgos
falsos; las colas reales son más pesadas que las gaussianas, así que en la práctica son más.

---

## 14. El servicio de inferencia

### 14.1 `EcgPredictor`: de la foto a la respuesta

`predict.py` define la clase que usa el servicio. Al crearse carga `model.pkl` y `baseline.json` una
sola vez. Cada llamada a `predict` hace esto:

1. Abre la foto como RGB, girada según su EXIF.
2. Si llegó una distribución manual, la revisa con `validate_layout`.
3. Lee la foto con `ecg_photo.read_photo`. Si la lectura no es válida, lanza `NotAnEcg` con el motivo.
4. Calcula las mediciones. Si la frecuencia no se puede medir o sale de 25 a 250 lpm, lanza `NotAnEcg`
   con `no_beats`.
5. Convierte las derivaciones a las señales del modelo. Si el modelo cargado dice que se entrenó con el
   pipeline de capas, las pide a ese pipeline (la foto ya pasó las compuertas del lector nuevo).
6. Si se pidieron, genera las imágenes del procesamiento.
7. Aplica la compuerta de amplitud.
8. Calcula las 299 características, las acomoda en el orden de columnas del modelo y pide las
   probabilidades de las cuatro clases.
9. Calcula los hallazgos por z-score y junta la señal de las derivaciones con hallazgos y de DII.
10. Arma la respuesta con la calibración, la calidad, las mediciones, la distribución para la web y el
    tiempo total.

### 14.2 `serve.py`: el contrato HTTP

El servicio es una aplicación FastAPI con dos rutas:

- `GET /health` responde `{"status", "model_version", "model_loaded"}`. Al arrancar, el servicio carga el
  predictor; si el modelo no está, falla de inmediato en vez de responder errores después.
- `POST /predict` recibe un formulario *multipart* con `image` (el archivo), `study_id` (opcional),
  `visuals` (si se quieren las imágenes, por omisión sí) y `layout` (la distribución manual como texto
  JSON, opcional), más el encabezado `X-Service-Key`.

Las revisiones van en este orden: clave de servicio, tipo de archivo (JPEG, PNG, BMP o TIFF), que haya
imagen, que no pase de 15 MB, que `layout` sea JSON válido y que el modelo esté cargado. La imagen se
escribe en un archivo temporal, se predice y el archivo se borra en cualquier caso: el servicio no
guarda nada.

Todos los errores tienen el mismo cuerpo, `{"error", "message", "detail"?, "reason"?}`:

| Código | `error` | Cuándo |
|---|---|---|
| 401 | `unauthorized` | Falta la clave de servicio o no coincide |
| 415 | `unsupported_media_type` | El archivo no es JPEG, PNG, BMP ni TIFF |
| 400 | `missing_image` | No llegó imagen |
| 413 | `payload_too_large` | La imagen pasa de 15 MB |
| 422 | `invalid_layout` | La distribución manual no es JSON o no es válida |
| 422 | `signal_not_detected` | La foto no se pudo leer como ECG; `reason` trae el motivo de la sección 7 |
| 503 | `model_not_loaded` | El modelo no está disponible |

El contrato está escrito en `docs/api/ia-service.md` y, en formato OpenAPI 3.0.3, en
`docs/api/ia-openapi.yaml`. Se congeló el 24 de junio para que el backend y la web pudieran trabajar
contra él antes de que la IA estuviera terminada, y desde entonces sólo ha crecido con campos nuevos.

### 14.3 Cómo lo usa el backend

```mermaid
sequenceDiagram
  participant W as Web o app
  participant B as Backend
  participant S as Blob Storage
  participant I as IA
  W->>B: POST /studies (foto)
  B->>S: Guarda la foto (90 días)
  B->>I: POST /predict (foto, X-Service-Key)
  I->>I: Lector, mediciones, XGBoost
  I-->>B: Clase, mediciones, hallazgos, imágenes
  B->>S: Guarda las imágenes del procesamiento
  B-->>W: Estudio prediagnosticado
```

El backend (`web/backend/src/services/iaClient.ts`) guarda la foto antes de llamar a la IA, para que
sobreviva a un fallo de inferencia. Espera la respuesta hasta 20 s; si la IA no responde, el estudio
queda «no procesado» con `ia_timeout`, y si no la alcanza, con `ia_unreachable`. Con un 422 guarda el
motivo para mostrarlo. Las imágenes del procesamiento se guardan en Blob Storage y se sirven con
enlaces firmados de 10 minutos. Si el médico corrige la distribución, el backend vuelve a leer la foto
guardada y la manda con el campo `layout` (`POST /studies/:id/reanalyze`).

La respuesta de la IA sólo la ve el médico. Desde el 24 de septiembre el backend no le manda al
paciente la clase, las probabilidades, los hallazgos ni las mediciones. Si el estudio es de riesgo alto
(la misma regla de la cola del panel), avisa en tiempo real a los médicos con acceso, que ven una
alerta a pantalla completa, y al paciente, que ve las precauciones sin diagnóstico.

### 14.4 El contenedor

| Elemento | Valor |
|---|---|
| Imagen base | `python:3.12-slim` con `libglib2.0-0` y `libgl1` para OpenCV |
| Dependencias | `pip install -r requirements.txt -c constraints.txt`; después se quita `opencv-python`, se instala `opencv-python-headless` y se comprueba `import cv2` |
| Contexto de construcción | Lista blanca en `.dockerignore`: sólo `*.py`, `requirements.txt`, `constraints.txt`, `model.pkl` y `baseline.json`. Sin ella se subían `.venv` (~1.6 GB) y `data/` (~3.1 GB) |
| Comprobación | La última línea de construcción carga el predictor completo: un modelo roto falla al construir |
| Arranque | `uvicorn serve:app --host 0.0.0.0 --port 8000` |
| Salud | `HEALTHCHECK` cada 30 s contra `/health` |
| Despliegue | Container App `ca-cardio-ia`, ingreso interno, puerto 8000, 1 CPU y 2 GiB, una réplica |

La imagen de la IA pesa unos 2.5 GB. Se construye en la PC de desarrollo con `docker compose build` en
`web/`, porque la suscripción Azure for Students no permite ACR Tasks, y se sube al registro
`crcardiodetect2026.azurecr.io`. El CI no puede construirla, porque el dataset no está en git.

### 14.5 Seguridad del servicio

La IA sólo es alcanzable desde la red interna del entorno de Container Apps: desde internet responde
404 (comprobado el 24 de septiembre). Además exige la clave de servicio, que el backend lee de un
secreto de su Container App. El análisis de seguridad del 24 de septiembre anotó dos detalles de bajo
riesgo. La clave se compara con `!=` y no en tiempo constante. Y no hay un tope de píxeles antes de
decodificar la imagen, así que un PNG de 15 MB muy comprimido podría ocupar gigabytes de memoria. Los
dos están en la tabla de brechas del documento de Seguridad.

### 14.6 Tiempos

| Paso | Tiempo |
|---|---|
| Leer una imagen del dataset con el lector nuevo (dentro de `build_photo_dataset.py`, 4 procesos) | ~4.5 s por imagen y proceso |
| Predicción completa de una imagen, PC de desarrollo (sección 11.9) | 3.2 a 4.3 s |
| Ruta completa del servicio sobre 20 imágenes del dataset (27 de septiembre, sección 12.2) | 3.1 s de media |
| Clasificador, llamada individual con la tabla de una fila | 13 ms |
| Clasificar (XGBoost), en lote | 0.035 ms por imagen (927 de una vez, 27 de septiembre; el 24 se midió ~0.2 ms con otra carga de la PC) |
| Plazo del backend | 20 s |
| Requisito RNF-05 | Menos de 5 s en CPU |

Casi todo el tiempo se va en la lectura de la foto. El margen frente a los 5 s es menor que con el
pipeline anterior.

---

## 15. Cómo se probó

### 15.1 Pruebas automáticas

La carpeta `tests/` tiene 150 pruebas de pytest (contadas el 24 de septiembre). Cubren cada etapa por
separado y el servicio completo:

| Archivo | Qué cubre |
|---|---|
| `test_photo.py` | 23 casos del lector de fotos y de las mediciones: formatos, rechazos, escalas, ganancias, hojas dobladas |
| `test_grid.py` | Capa 2 del pipeline anterior y la validación de la distribución manual |
| `test_rows.py` | Filas por trazos (capa 3b) |
| `test_physical.py` | Pulso de calibración y conversión a unidades físicas |
| `test_pipeline.py` | El pipeline de capas de punta a punta |
| `test_features.py` | Características sobre señales sintéticas |
| `test_signal_quality.py` | Umbrales de la compuerta de amplitud |
| `test_quality.py` | Puntaje de calidad de una extracción |
| `test_anomalies.py` | Hallazgos por z-score |
| `test_augment.py`, `test_robust.py` | Degradaciones y preprocesamiento robusto |
| `test_predict.py` | `EcgPredictor` y el contrato de su respuesta (se salta si no hay modelo) |
| `test_serve.py` | El servicio HTTP con el cliente de pruebas de FastAPI: salud, 200, 415, 422 con hoja en blanco y con ruido |

El CI corre las pruebas en cada cambio y exige una cobertura mínima de 58 % del código desplegado
(medida en 60 % el 17 de septiembre).

### 15.2 Banco de hojas sintéticas

Casi no hay fotos reales rotuladas (riesgo R-05), y ajustar un lector con dos fotos es ajustarlo a esas
dos fotos. Por eso el 23 de septiembre se escribió un generador de casos con respuesta conocida
(`synth_ecg_paper.py`):

1. **Señal.** Un modelo de latido hecho con ondas gaussianas (P, Q, R, S y T). Las seis derivaciones de
   los miembros salen de proyectar un vector cardiaco sobre sus ejes (DI 0°, DII 60°, DIII 120°,
   aVR −150°, aVL −30° y aVF 90°), así que los ejes y los intervalos PR, QRS y QT se conocen por
   construcción. Las precordiales siguen la progresión habitual de la R, de V1 (rS) a V6 (qR).
2. **Hoja.** Papel milimétrico rosa, rojo, naranja o gris, con líneas finas continuas o punteadas;
   encabezado con texto; pulso de calibración; formatos 3×4 (con 0 a 3 tiras de ritmo), 6×2 y 12×1;
   ganancias de 2.5 a 10 mm/mV.
3. **Foto.** La hoja sobre una mesa con otras hojas, en perspectiva y girada, con luz despareja, sombra,
   desenfoque, ruido y compresión JPEG. En parte de los casos, la hoja doblada: cada mitad con su
   perspectiva y la marca del pliegue.

`validate_photo_reader.py` genera los casos, los lee y compara con la verdad: fotos leídas, formato
correcto, correlación de cada derivación con la dibujada y error de cada medición. Corre además las
mediciones sobre la señal limpia, sin foto, para separar el error del método de medición del error de
leer la foto.

| Versión del lector (120 fotos) | Leídas | Formato correcto | Mal nombradas |
|---|---|---|---|
| 23 de septiembre, primera versión | 98 | 88 | 10 |
| Con la regla de filas cortadas (`--seed 7`) | 69 | 65 | 4 |

La regla de filas cortadas cambió leer más por equivocarse menos (sección 2.4). En las 65 leídas en su
formato, el error mediano fue de 1.1 lpm en la frecuencia (percentil 90: 3.9), 10 ms en el QRS, 38 ms
en el QT y 11° en el eje del QRS.

### 15.3 Arnés de degradaciones

`augment.py` aplica a una imagen limpia degradaciones controladas, en cuatro niveles, con fondo blanco
en las rotaciones para no crear tinta falsa. `validate_robustness.py` corre el pipeline completo sobre
cada una y reporta la tasa de lectura por degradación y nivel.

| Degradación | Niveles |
|---|---|
| Rotación | 2°, 5°, 8°, 12° |
| Oscurecer | brillo × 0.8, 0.65, 0.5, 0.4 |
| Aclarar | brillo × 1.25, 1.5, 1.8, 2.2 |
| Desenfoque | núcleo de 3, 5, 7, 9 px |
| JPEG | calidad 50, 30, 20, 10 |
| Perspectiva | 3 %, 6 %, 9 %, 12 % |
| Baja resolución | escala 0.75, 0.5, 0.4, 0.3 |
| Iluminación despareja | gradiente de 0.2, 0.35, 0.5, 0.65 |

El arnés se escribió en junio para el pipeline de capas. Con él se corrigió, entre otras, la falla con
rotación de 12°, que bajó de 16.7 % a 0 %.

### 15.4 Otras herramientas de validación

| Herramienta | Qué mide |
|---|---|
| `validate_dataset.py` | Cuántas imágenes del dataset lee bien el pipeline de capas y por qué fallan las demás |
| `validate_rows.py` | Que la corrección de filas por trazos (capa 3b) sólo se active donde la capa 3 se equivocaba: se activó en 24 de 929 imágenes, todas con la capa 3 ya fallando |
| `compare_features.py` | Un modelo evaluado con las características de su entrenamiento y con las del código actual |
| `quality.py` | Puntaje objetivo de una extracción del pipeline de capas |
| `build_photo_dataset.py` | Además de leer, deja `no_leidas.csv` con cada imagen que el lector no pudo leer y el motivo |

### 15.5 El notebook de defensa

`notebooks/CardioDetect_Modelo_IA.ipynb` documenta el modelo con narrativa, código ejecutable, gráficas
y citas APA. No se edita a mano: lo escribe y lo ejecuta `build_notebook.py`, con nbconvert y el kernel
`cardiodetect-venv`, así que cada gráfica sale del cálculo que la produce. Sus secciones: contexto
clínico; trabajos relacionados y datasets; el dataset; digitalización por capas; brecha de dominio;
extracción en imágenes de baja calidad; ingeniería de características; análisis exploratorio; validez
(atajos); desfase entre entrenamiento y servicio; modelado; evaluación; validación cruzada repetida;
prioridad de la sensibilidad; SHAP; comparación con la literatura; comparación de modelos; aprendizaje
clásico contra profundo; servicio; limitaciones y referencias. La última ejecución es del 21 de
septiembre, con el pipeline de capas.

---

## 16. Proceso de desarrollo y cronología

### 16.1 Método

La parte de datos siguió CRISP-DM (Chapman et al., 2000); la parte de software, pruebas automáticas
escritas junto con el código. Cada etapa deja un artefacto que la siguiente consume y que se regenera
con un comando.

| Etapa de CRISP-DM | Qué se hizo | Artefacto |
|---|---|---|
| Entender el problema | Clases a distinguir y métrica prioritaria: no omitir infartos | `ai/CONTEXTO-IA.md`, ADR-005 |
| Entender los datos | Recuento por clase, resolución, nitidez, metadatos que pudieran delatar la clase | Notebook, secciones 3, 4b y 6 |
| Preparar los datos | Leer 13 señales × 500 muestras en unidades físicas por imagen | `build_photo_dataset.py` (antes `build_ecg_dataset.py`) |
| Modelar | Comparar seis familias con la misma validación; entrenar la elegida con pesos balanceados | `train_model.py` → `model.pkl`, `metrics.json` |
| Evaluar | Validación repetida, controles de atajos, degradaciones, hojas sintéticas, fotos reales | Notebook, `validate_photo_reader.py` |
| Desplegar | Servicio FastAPI en contenedor, en Azure Container Apps | `serve.py`, `Dockerfile` |

El ciclo no fue lineal. El desfase de septiembre obligó a volver de «Desplegar» a «Preparar los datos»,
y el lector de fotos obligó a volver a empezar desde la preparación.

### 16.2 Cronología

| Fecha (2026) | Qué pasó |
|---|---|
| Mayo | Primera extracción: pipeline de capas 1 a 9 y constructor del dataset en unidades físicas (el historial de git anterior al 6 de junio se reescribió al sacar el dataset) |
| 6 de junio | Reorganización del repositorio; el dataset sale del historial de git |
| 16 de junio | Arnés de pruebas y de degradaciones; calibración más robusta |
| 22 de junio | ADR-001: XGBoost como clasificador |
| 24 de junio | Características, entrenamiento, servicio y `Dockerfile`; modelo 1.0.0; notebook con controles de atajos; prioridad de la sensibilidad (ADR-005); extracción en baja calidad; comparación de modelos; contrato de `/predict` congelado |
| 2 y 3 de julio | Compuerta de amplitud (422 para lo que no es ECG); la web consume la IA de punta a punta |
| 6 de septiembre | La imagen de Docker de la IA, que nunca había arrancado, se corrige; el modelo se versiona en el repositorio |
| 12 de septiembre | Imágenes listas para Azure; primer despliegue |
| 17 de septiembre | Se descubre el desfase entre entrenamiento y servicio; filas por trazos (capa 3b); modelo 1.1.0 |
| 18 de septiembre | Capa 2 (ubicar y enderezar la cuadrícula) y distribución manual; despliegue `cardio-ia:v3` |
| 21 de septiembre | Versiones fijadas en `constraints.txt`; notebook ejecutado con el código de septiembre |
| 23 de septiembre | Lector de fotos, mediciones, banco sintético; dataset releído; modelo 1.2.0 |
| 24 de septiembre | Despliegue `cardio-ia:v4` con el modelo 1.2.0 |
| 27 de septiembre | Evaluación extendida (`evaluate_model.py`): se descubre que el dataset repite archivos, se recalculan las métricas sin fuga, se miden calibración, ablaciones, comparación de modelos, hiperparámetros, permutación, SHAP y paridad |

---

## 17. Limitaciones y trabajo pendiente

CardioDetect es un prototipo académico de apoyo bajo supervisión médica. No es un dispositivo médico
certificado y sus resultados no fueron revisados por especialistas.

| Limitación | Consecuencia | Qué falta |
|---|---|---|
| El dataset repite archivos (927 imágenes, 490 distintas; 30 infartos distintos) y el entrenamiento partió por imagen | Las métricas publicadas hasta el 24 de septiembre están infladas; sin fuga, exactitud de 0.90 y sensibilidad de MI de 0.60 | Partir por archivo en `train_model.py` (`StratifiedGroupKFold` con el MD5), reentrenar y corregir las cifras en la tesina, el reporte de titulación, el documento técnico, el Charter y el README |
| Sensibilidad de MI de 0.60 con la clase más probable | Cuatro de cada diez infartos nuevos podrían no marcarse como MI; la alerta urgente no se dispararía | Fijar un umbral de MI con validación anidada (0.2 daría 0.83 con 6 falsos positivos) y conseguir más infartos distintos |
| `ecg_photo.py` cambió después de leer el dataset | Desfase menor entre entrenamiento y servicio (20 de 20 imágenes con la misma clase) | Releer el dataset con el lector actual y reentrenar |
| 13 columnas `median` casi constantes y columnas redundantes (`energy`, `ptp`) | Ruido que el modelo usa un poco (0.7 % del SHAP) | Quitarlas al reentrenar |
| No hay fotos reales con diagnóstico confirmado | No se conoce la exactitud del clasificador en fotos, sólo la de la lectura | Un conjunto propio de fotos rotuladas por un médico |
| Un solo origen de datos | No se pueden descartar sesgos del equipo o del protocolo del dataset | Validar las características con PTB-XL |
| Entrenado con escaneos limpios | Las métricas son un techo de laboratorio | Reentrenar con fotos reales cuando existan |
| El notebook no se ha ejecutado con el lector de fotos | Sus gráficas son del pipeline de capas y tienen la fuga por duplicados | Adaptar `build_notebook.py` al lector y a la partición por archivo; `evaluate_model.py` ya calcula lo equivalente sin fuga |
| Producción usa las 299 características | El notebook recomendó las 247 de morfología | Opción en `train_model.py`, reentrenar y redesplegar |
| Probabilidades sin calibración explícita | En el dataset el error de calibración es bajo (ECE 0.031 sin fuga), pero en fotos no se ha medido | Calibración de Platt o isotónica con fotos reales rotuladas |
| Formatos no leídos | 12×1 y las hojas de seis filas ambiguas se rechazan | Más pistas de formato |
| Filas perdidas con poca luz | Dos hojas reales rechazadas | Mejorar el seguimiento en fotos oscuras |
| QT por derivación | Sale de 10 a 50 ms más corto que el del equipo | Medir un QT global de las 12 derivaciones juntas |
| PR y eje P a 2.5 mm/mV | Casi nunca se reportan | Fotos de más resolución |
| Tira de ritmo a 50 Hz y derivaciones de 2.5 s | Probable causa de los errores en HB | Muestrear el ritmo más fino y calcular características de ritmo sobre los 10 s |
| La tira de ritmo se supone DII | Si el equipo imprime otra derivación, el nombre es incorrecto | Identificarla por su etiqueta o por su parecido con las derivaciones de arriba |
| `limb_consistency` no se usa | Una lectura cruzada que pase las compuertas no se detecta | Usar Einthoven y Goldberger como compuerta |
| Ejes con sólo DI y aVF | Con una amplitud neta cercana a cero el ángulo gira decenas de grados (una foto dio −106° contra 78° impreso) | Ajuste por mínimos cuadrados con las seis derivaciones de los miembros (sección 8.6) |
| 3.2 a 4.3 s por foto | Poco margen frente a los 5 s de RNF-05 | Perfilar el lector para saber dónde se va el tiempo |
| WebP | La web y el backend aceptan fotos WebP del ECG, pero la IA sólo JPEG, PNG, BMP y TIFF: un WebP quedaría «no procesado» con 415 | Aceptar WebP en la IA o convertir en el backend |
| Categorías agregadas por los médicos | El modelo sólo predice 4 clases | Usar las derivaciones que marca el médico al validar como ejemplos de un modelo futuro |

El 24 de septiembre se cerró una limitación que estaba en esta tabla: el paciente veía el
prediagnóstico de la IA antes de que su médico lo revisara. Desde entonces el servidor no se lo manda;
si el estudio es de riesgo alto, el paciente recibe una alerta con precauciones y sin diagnóstico, y
los médicos una alerta en tiempo real a pantalla completa
(`docs/cambios/2026-09-24-alertas-de-riesgo-alto.md`). La regla de riesgo alto es la de la cola del
panel: infarto con 60 % o más, frecuencia de 130 lpm o más o de 40 o menos, o QTc de 500 ms o más.

---

## 18. Cómo reproducir el modelo

Desde la carpeta `ai/`, con el dataset descomprimido en `data/ecg_data_new_version/` (no está en git):

```bash
.venv/Scripts/python.exe -m pip install -r requirements.txt -c constraints.txt
```

```bash
.venv/Scripts/python.exe build_photo_dataset.py --dataset "data/ecg_data_new_version/ecg data new version" --output-dir outputs/dataset_v5 --workers 4
```

```bash
.venv/Scripts/python.exe build_features.py --signals outputs/dataset_v5/ecg_dataset_physical.csv --output-dir outputs/model
```

```bash
.venv/Scripts/python.exe train_model.py --features outputs/model/features.csv --output-dir outputs/model --signal-source ecg_photo --class-weight balanced
```

Para probar una imagen, correr las pruebas, medir el lector y levantar el servicio:

```bash
.venv/Scripts/python.exe predict.py samples/dataset_MI_ejemplo.jpg
```

```bash
.venv/Scripts/python.exe -m pytest
```

```bash
.venv/Scripts/python.exe validate_photo_reader.py --n 120 --seed 7
```

```bash
.venv/Scripts/python.exe -m uvicorn serve:app --port 8000
```

Leer el dataset tarda unos 18 minutos con cuatro procesos; las características y el entrenamiento, unos
minutos más. Cualquier cambio en `ecg_photo.py` o en `build_features.py` obliga a repetir los tres
primeros comandos antes de desplegar (sección 2.5).

La evaluación extendida del modelo (duplicados, métricas sin fuga, calibración, ablaciones,
comparación de modelos, hiperparámetros, curva de aprendizaje, permutación, SHAP, paridad y detectores
de picos R) se corre con un comando y escribe un JSON por sección en `outputs/model/evaluacion/`:

```bash
.venv/Scripts/python.exe evaluate_model.py
```

Tarda entre una hora y una hora y media con cuatro núcleos; `evaluate_model.py holdout dedup` da en diez
minutos las cifras principales.

---

## 19. Preguntas de un evaluador experto, con sus respuestas

Estas son las preguntas que un especialista en aprendizaje automático puede hacer sobre el módulo, con la
respuesta exacta y la sección donde está el detalle. Las cifras son del modelo 1.2.0 y de la evaluación
sin fuga del 27 de septiembre.

### 19.1 Datos

**¿Cuántos datos tienen de verdad?** 927 imágenes rotuladas, pero sólo 490 archivos distintos: 232 HB,
30 MI, 142 Normal y 86 PMI. Cada infarto está repetido ocho veces; cada Normal y cada PMI, dos (sección
4.1).

**¿Cómo evitaron la fuga entre entrenamiento y prueba?** Al principio no se evitó: la partición fue por
imagen y 119 de las 186 imágenes de prueba tenían su copia en entrenamiento. Se descubrió el 27 de
septiembre por dos imágenes de prueba con probabilidades idénticas, se confirmó con el MD5 de los
archivos y se recalculó todo con tres protocolos sin fuga (secciones 10.2 y 11.1).

**¿Puede haber varias imágenes del mismo paciente?** El dataset no trae identificador de paciente, así
que no se puede descartar que dos registros distintos sean de la misma persona. Sí se descartaron los
casi duplicados: entre archivos distintos, la correlación máxima de las imágenes (sin la plantilla común
de la hoja) fue 0.78, y la de una copia es 1.0 (sección 11.1).

**¿Cómo manejaron el desbalance?** Con pesos por clase inversos a su frecuencia, `w_c = N / (K · N_c)`,
con particiones estratificadas y con métricas macro. En las 490 únicas el desbalance real es de 232 HB
contra 30 MI; el peso de un infarto queda en 4.08 y el de un HB en 0.53. El peso no bastó para la
sensibilidad de MI (sección 11.3).

**¿Usaron aumento de datos?** No para entrenar. `augment.py` degrada imágenes para medir la robustez del
lector (sección 15.3), no para generar ejemplos; aumentar exigiría releer cada imagen aumentada con el
lector.

### 19.2 Lectura de la foto

**¿Por qué no una red para segmentar el trazo?** No existe un conjunto rotulado de trazos para
entrenarla, hay 490 ECG y el médico necesita ver cómo se leyó la hoja. Cada paso del lector es una
operación conocida con parámetros explícitos y deja una imagen (secciones 2.1 y 5).

**¿Cómo saben que la lectura es correcta?** Con un banco de 120 hojas sintéticas fotografiadas con
respuesta conocida (69 leídas, 65 en su formato correcto; error mediano de 1.1 lpm en la frecuencia y 10
ms en el QRS) y con 18 fotos reales (14 leídas en su formato correcto) (secciones 11.8 y 15.2).

**¿Cuál es la complejidad del seguimiento del trazo?** Programación dinámica tipo Viterbi: para cada una
de las W columnas (unas 2 000), los estados son los tramos de tinta de esa columna más un estado vacío;
la transición cuesta O(S²) si hay S tramos, así que el total es O(W · S²), con S casi siempre menor que
10 (sección 5.7).

**¿La tira de ritmo a 50 Hz no tiene aliasing?** Sí. Con 500 muestras en 10 s, la frecuencia de Nyquist
es 25 Hz y el QRS tiene energía por encima de eso, así que la forma del QRS en la tira queda degradada y
sus descriptores de frecuencia tienen errores (`rhythm_hr` de 6.6 a 217 lpm en el dataset). Las
mediciones clínicas no usan esa versión: remuestrean a 500 Hz (secciones 5.14, 8.1 y 9.2).

### 19.3 Características

**¿Por qué 299?** 23 descriptores (14 estadísticos y 9 clínicos) por cada una de 13 señales: las 12
derivaciones y la tira de ritmo (sección 9).

**¿Hay redundancia?** Sí. `median` es casi constante porque el lector ya centra cada derivación,
`energy` es 500 veces `rms` al cuadrado y `ptp` es `max − min`. A los árboles no les afecta para
predecir, pero reparte la importancia entre columnas equivalentes (sección 9.1).

**¿Normalizaron las características?** No hace falta para árboles: un corte en una variable da la misma
partición que en cualquier transformación monótona de ella. En la comparación de modelos, los que sí lo
necesitan (regresión logística, SVM, MLP, k-NN) escalan y rellenan faltantes dentro de cada pliegue.

**¿Cómo tratan los faltantes?** Falta el 0.13 % de los valores (55 columnas, 35 imágenes; sobre todo las
11 imágenes sin tira de ritmo). XGBoost aprende en cada corte hacia qué rama mandarlos (sección 10.3).

**¿Hicieron selección de características?** No hay selección aprendida. La ablación de la sección 12.1
mide qué aporta cada grupo: sin fuga, las 247 de morfología dan 0.906 y las 299, 0.903; los 9 descriptores clínicos solos dan 0.900 y quitar la tira de ritmo da 0.907. La selección que sí conviene al reentrenar es quitar el nivel absoluto y las columnas `median`.

### 19.4 El modelo

**¿Por qué XGBoost y no Random Forest?** Sin fuga, XGBoost da 0.903 y Random Forest 0.879, y la diferencia es significativa con la prueba t de remuestreo corregida de Nadeau y Bengio (p = 0.033). Contra regresión logística, MLP y SVM (0.890) la diferencia no es significativa (p de 0.33 a 0.48). Se prefiere XGBoost porque acepta faltantes sin imputar, pesa 1.5 MB, clasifica en milisegundos y se explica con SHAP. Un dato en contra: la regresión logística detecta más infartos (0.687 contra 0.547), con 30 infartos no alcanza para concluir (sección 10.4).

**¿Cómo eligieron los hiperparámetros?** No se buscaron: se fijaron en junio en valores conservadores y
no se tocaron, para que las versiones del modelo se compararan sólo por los datos. El 27 de septiembre se
midió la sensibilidad a cada uno sin fuga: moviendo uno a la vez (profundidad, η, rondas, submuestreo, columnas, `min_child_weight`, λ), la exactitud queda entre 0.900 y 0.914, dentro de la desviación entre pliegues del propio modelo (0.019) (sección 10.3).

**¿Cuál es la función de pérdida y cómo se optimiza?** Entropía cruzada multiclase con softmax, con cada
imagen ponderada por el peso de su clase. Cada árbol se ajusta con la aproximación de segundo orden:
gradiente `s(p − y)`, hessiana `2 s p (1 − p)`, peso de hoja `−G/(H + λ)` con λ = 1 (sección 10.3).

**¿Cuántos parámetros tiene?** 1 600 árboles con 7 523 hojas (un número real cada una) y 5 923 nodos de
corte (característica, umbral y dirección de los faltantes). El archivo pesa 1.5 MB (sección 10.3).

**¿Sobreajusta?** Interpola el entrenamiento: 100 % de aciertos y pérdida logarítmica de 0.0039, contra
0.90 y 0.242 fuera de pliegue. La pérdida de validación toca su mínimo en la ronda 262 (0.240) y a 400 vale 0.242: pasado del óptimo por milésimas, sin que empeore después. La curva de aprendizaje sigue subiendo con más datos
(de 0.76 con 39 ECG a 0.89 con 392), así que el límite es el tamaño del dataset más que la capacidad del
modelo (sección 12.4).

### 19.5 Evaluación

**¿Qué métrica gobierna y por qué?** La sensibilidad por clase y el F1 macro, porque perder un infarto
cuesta más que un falso positivo que el médico revisa de todos modos (sección 2.6). También se reportan
exactitud balanceada, MCC, ROC-AUC, PR-AUC, pérdida logarítmica, Brier y ECE.

**¿Cuál es la exactitud real?** 0.903 ± 0.019 en validación cruzada 5 × 5 con ECG únicos; 0.904 (IC 95 %
0.875 a 0.927) fuera de pliegue; 0.888 (0.810 a 0.936) en 98 ECG inéditos (sección 11.2).

**Con 48 infartos de prueba, ¿pueden afirmar sensibilidad 1.0?** No, por dos razones. Aunque fueran
independientes, 48 de 48 da un intervalo de Clopper-Pearson de 0.926 a 1.000. Y no lo eran: los 48 eran
copias de infartos del entrenamiento. Sin fuga, la sensibilidad es 0.60 (0.41 a 0.77) con 30 infartos
distintos (sección 11.3).

**¿Por qué el ROC-AUC de MI es 0.99 si la sensibilidad es 0.60?** Porque el AUC mide el orden y la
sensibilidad mide el punto de corte. El modelo casi siempre da más probabilidad de MI a un infarto que a
lo que no lo es, pero con pocos infartos esa probabilidad queda entre 0.2 y 0.5 y otra clase gana por
mayoría. Con umbral 0.2 la sensibilidad sería 0.83 (sección 11.3).

**¿Usaron validación anidada?** No hizo falta para los hiperparámetros, porque no se ajustaron. Sí haría
falta para elegir el umbral de MI sin sesgo: la tabla de umbrales de la sección 11.3 es optimista porque
se calcula con las mismas predicciones.

**¿Las probabilidades están calibradas?** No se calibraron explícitamente. En el dataset, sin fuga, el
error de calibración esperado es 0.031 y el Brier 0.136 (sección 11.4). En fotos no se ha medido.

**¿El resultado es mejor que el azar?** Sí. Con las etiquetas barajadas 50 veces, la exactitud fue 0.404 ± 0.025 (máximo 0.451) contra 0.896 con las reales en los mismos 3 pliegues: p = 1/51, el mínimo que permiten 50 permutaciones, a unas 20 desviaciones de distancia. Adivinar siempre la clase más frecuente da 0.47 (sección 12.3).

### 19.6 Validez

**¿Cómo saben que no aprende atajos de la adquisición?** Tres evidencias: un modelo sólo con los
parámetros de calibración de la hoja quedó cerca del azar (0.333 en el pipeline de capas); la ablación
sin fuga muestra que la forma de las ondas sostiene la clasificación; y SHAP apunta a rasgos con sentido
clínico (ST en aVF para infarto, T invertida en V2 a V4 para secuela, frecuencia para latido anormal).
Lo que no se puede descartar con un solo origen de datos son sesgos del equipo o del protocolo con que se
tomaron (secciones 11.6 y 12).

**¿Generaliza a fotos de celular de otros hospitales?** No está medido. El lector leyó 14 de 18 fotos
reales en su formato correcto, pero esas fotos no tienen diagnóstico confirmado, así que no se sabe cuántas
clasifica bien (secciones 11.8 y 17).

**¿Qué pasó con el desfase entre entrenamiento y servicio?** En junio, el modelo recibía en producción
características de código más nuevo y su exactitud real cayó de 0.978 a 0.806. Desde 1.2.0 las dos rutas
usan el mismo lector, pero el lector cambió después de leer el dataset; con 20 imágenes, las 20 dieron la
misma clase y la probabilidad cambió a lo sumo 0.009 (sección 12.2).

### 19.7 Servicio y uso clínico

**¿Cuánto tarda?** 3.1 s de media por imagen en la ruta completa del servicio (casi todo es la lectura
de la foto). El clasificador tarda 13 ms en una llamada individual y 0.035 ms por imagen en lote. El
requisito es menos de 5 s en CPU (sección 14.6).

**¿Qué pasa cuando el modelo se equivoca?** El médico revisa cada prediagnóstico y decide la clase final
(humano en el ciclo); el paciente no ve el prediagnóstico; y un estudio de riesgo alto dispara una alerta
urgente al médico. La alerta exige MI con 60 % o más, así que un infarto que el modelo clasifique mal
tampoco la dispara: la revisión médica es la que protege (sección 14.3).

**¿Por qué sólo cuatro clases?** Son las etiquetas del dataset público. Los médicos pueden corregir con
categorías nuevas y marcar la derivación del hallazgo; esas correcciones son los rótulos de un modelo
futuro (sección 17).

---

## 20. Referencias

Araf, I., Idri, A., & Chairi, I. (2024). Cost-sensitive learning for imbalanced medical data: A review.
*Artificial Intelligence Review, 57*, 80. https://doi.org/10.1007/s10462-023-10652-8

Bazett, H. C. (1920). An analysis of the time-relations of electrocardiograms. *Heart, 7*, 353–370.

Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000).
*CRISP-DM 1.0: Step-by-step data mining guide*. SPSS.

Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. En *Proceedings of the 22nd
ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* (pp. 785–794).
https://doi.org/10.1145/2939672.2939785

Clopper, C. J., & Pearson, E. S. (1934). The use of confidence or fiducial limits illustrated in the
case of the binomial. *Biometrika, 26*(4), 404–413. https://doi.org/10.1093/biomet/26.4.404

Fridericia, L. S. (1920). Die Systolendauer im Elektrokardiogramm bei normalen Menschen und bei
Herzkranken. *Acta Medica Scandinavica, 53*, 469–486.

Geirhos, R., Jacobsen, J.-H., Michaelis, C., Zemel, R., Brendel, W., Bethge, M., & Wichmann, F. A.
(2020). Shortcut learning in deep neural networks. *Nature Machine Intelligence, 2*(11), 665–673.

Hodges, M., Salerno, D., & Erlien, D. (1983). Bazett's QT correction reviewed: Evidence that a linear
QT correction for heart rate is better. *Journal of the American College of Cardiology, 1*(2), 694.

Khan, A. H., Hussain, M., & Malik, M. K. (2021). ECG images dataset of cardiac and COVID-19 patients.
*Data in Brief, 34*, 106762. https://doi.org/10.1016/j.dib.2021.106762

Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. En
*Advances in Neural Information Processing Systems 30*.

Makowski, D., Pham, T., Lau, Z. J., Brammer, J. C., Lespinasse, F., Pham, H., Schölzel, C., & Chen, S.
H. A. (2021). NeuroKit2: A Python toolbox for neurophysiological signal processing. *Behavior Research
Methods, 53*(4), 1689–1696.

Nadeau, C., & Bengio, Y. (2003). Inference for the generalization error. *Machine Learning, 52*(3),
239–281. https://doi.org/10.1023/A:1024068626366

Oakden-Rayner, L., Dunnmon, J., Carneiro, G., & Ré, C. (2020). Hidden stratification causes clinically
meaningful failures in machine learning for medical imaging. En *Proceedings of the ACM Conference on
Health, Inference, and Learning* (pp. 151–159).

Otsu, N. (1979). A threshold selection method from gray-level histograms. *IEEE Transactions on
Systems, Man, and Cybernetics, 9*(1), 62–66.

Pan, J., & Tompkins, W. J. (1985). A real-time QRS detection algorithm. *IEEE Transactions on
Biomedical Engineering, BME-32*(3), 230–236.

Viterbi, A. (1967). Error bounds for convolutional codes and an asymptotically optimum decoding
algorithm. *IEEE Transactions on Information Theory, 13*(2), 260–269.

Wagner, P., Strodthoff, N., Bousseljot, R.-D., Kreiseler, D., Lunze, F. I., Samek, W., & Schaeffter, T.
(2020). PTB-XL, a large publicly available electrocardiography dataset. *Scientific Data, 7*, 154.

Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal
of the American Statistical Association, 22*(158), 209–212. https://doi.org/10.1080/01621459.1927.10502953

Documentos del proyecto que amplían este: `ai/CONTEXTO-IA.md` (bitácora del módulo),
`docs/cambios/2026-09-23-lector-de-fotos-y-mediciones.md`,
`docs/cambios/2026-09-18-cuadricula-del-ecg.md`, `docs/api/ia-service.md`,
`tesina/Notas/decisiones/ADR-001-clasificador-xgboost.md`,
`tesina/Notas/decisiones/ADR-005-prioridad-recall.md` y el notebook
`notebooks/CardioDetect_Modelo_IA.ipynb`.
