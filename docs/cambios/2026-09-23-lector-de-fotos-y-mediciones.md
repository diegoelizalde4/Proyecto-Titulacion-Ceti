# 2026-09-23/24 — Lector de fotos, mediciones y panel del médico

Pedido de Diego, antes de desplegar: una foto de la cara de un amigo salió como electrocardiograma
(la IA tomó la ceja por un trazo); con la hoja un poco doblada la lectura metía ruido y corría las
derivaciones. Pidió además mostrar lo que imprime el electrocardiógrafo (frecuencia ventricular, PR,
QRS, QT/QTc y ejes P/QRS/T), un panel centrado en la cola de riesgo, una bandeja de mensajes como la
de WhatsApp y un listado de pacientes con el nombre a la vista y los botones a un lado.

Desplegado en Azure el 2026-09-24: IA `v4` (modelo 1.2.0), backend `v6`, frontend `v7`. APK 1.3.0.

## Por qué fallaba

La IA anterior partía la foto en 12 recuadros fijos: suponía que toda imagen era una hoja 3×4 del
formato del dataset. Cualquier foto con algo oscuro y alargado (una ceja, un renglón de texto) daba
«trazo», y en una hoja doblada o de otro formato los recuadros caían sobre la derivación equivocada.
Además, el modelo 1.1.0 se había entrenado con señales leídas por ese mismo camino, así que cambiar
el lector obligaba a reentrenar.

## El lector nuevo (`ai/ecg_photo.py`)

Lee la foto guiado por el papel milimétrico, en este orden:

1. **Cuadrícula.** Busca en bloques de 128 px una retícula cuadrada (misma periodicidad en x y en y,
   por autocorrelación). Si no hay al menos 12 bloques con retícula y el 8 % de la imagen, la foto se
   rechaza con `no_grid`. Así se descartan caras, capturas de chat, paisajes, documentos y hojas en
   blanco.
2. **Escala.** Mide cuántos píxeles hay por milímetro. Como un bloque puede medir 1, 2, 3, 4 o 5
   líneas finas, decide con el ancho del papel y lo confirma con el largo de las filas (10 s = 250 mm).
3. **Tinta.** Separa el trazo del papel por contraste relativo (una sombra oscurece papel y líneas por
   igual) y quita las rectas largas: cuadrícula gruesa, pliegues y bordes.
4. **Filas.** Sigue cada fila de izquierda a derecha con programación dinámica (Viterbi). Descarta
   renglones de texto (poca continuidad, letras gruesas), filas fuera del papel y filas sin QRS.
5. **Formato.** Decide por el número de filas: 3×4 con 0 a 3 tiras de ritmo o 6×2 con 0 a 2. Con 6
   filas hay dos lecturas posibles (3×4 + 3 ritmos o 6×2); lo deciden las marcas que imprime el equipo
   donde cambia la derivación (la raya o el nombre, en 1/4 y 3/4 del ancho en 3×4) y la forma del
   latido. Si no queda claro, la foto se rechaza: nombrar mal las derivaciones es peor que pedir otra
   foto. El formato 12×1 no se lee.
6. **Calibración.** El tiempo sale del largo de las filas y de la cuadrícula; el voltaje, del pulso de
   calibración. El pulso se busca con las cuatro ganancias que usan los equipos (10, 5, 20 y 2.5 mm/mV):
   el electrocardiógrafo del hospital imprime a 2.5 mm/mV, y con la ganancia normal los voltajes
   habrían salido cuatro veces más chicos.
7. **Derivaciones.** Cada fila se corta por tiempo (2.5 s en 3×4, 5 s en 6×2). Una fila partida por
   una sombra o un pliegue toma el inicio y el fin de la fila completa más cercana. Si ninguna fila se
   ve completa, la foto se rechaza con `rows_cut`.

Motivos de rechazo que ahora devuelve la IA (`reason` en el 422): `no_grid`, `no_traces`,
`rows_irregular`, `rows_cut`, `layout_unknown`, `leads_incomplete`, `no_beats` y los de amplitud de
siempre. El backend guarda el motivo con el estudio y la web y la app lo muestran en palabras.

## Mediciones (`ai/ecg_measure.py`)

Sobre las derivaciones leídas se calcula lo mismo que el equipo imprime en el encabezado:

- **Frecuencia ventricular** por consenso: la mediana de los R-R de las 12 derivaciones, o la tira de
  ritmo si coincide con ella (±15 %).
- **PR, QRS y QT** sobre el latido promedio de cada derivación. El QRS empieza y termina donde la
  pendiente cae al 12 % de la máxima; la T termina donde la onda vuelve al 20 % de su altura. El valor
  global es el percentil 75 de las derivaciones que coinciden con la mediana. Un QT imposible para la
  frecuencia no se reporta.
- **QTc** de Bazett, Hodges y Fridericia (el equipo del hospital imprime el de Hodges).
- **Ejes P, QRS y T** con la amplitud neta en DI y aVF.

## Modelo 1.2.0

El dataset (929 imágenes) se volvió a leer con el lector nuevo (`ai/build_photo_dataset.py`; se
leyeron 927) y el modelo se reentrenó con esas señales, para que vea al entrenar lo mismo que verá al
predecir. En el conjunto de prueba (20 %, 186 imágenes):

| | 1.1.0 | 1.2.0 |
|---|---|---|
| Exactitud | 0.968 | 0.968 |
| F1 macro | 0.968 | 0.965 |
| Sensibilidad MI | 1.00 | 1.00 |
| Sensibilidad HB | 0.87 | 0.91 |
| Sensibilidad PMI | 1.00 | 0.94 |
| ROC-AUC | 0.999 | 0.999 |

El 1.1.0 quedó respaldado en `ai/outputs/model_1.1.0_respaldo/`. El pipeline anterior por capas
sigue en el repositorio y se usa si el modelo cargado dice `signal_source = "capas"`.

## Cómo se probó

**Fotos reales.** Se bajaron del contenedor `ecg` de Azure las fotos subidas desde la app entre el 13
y el 23 de septiembre (a `ai/data/fotos_reales/`, que no se sube a git: son datos de pacientes). De
20 fotos originales, 2 no eran electrocardiogramas (la cara y una captura de un video) y las dos se
rechazan con `no_grid`. De las 18 hojas, 14 se leyeron con las derivaciones en su lugar, incluida la
hoja doblada; en 2 de ellas se perdió una de las tres tiras de ritmo, lo que no mueve las 12
derivaciones. Las otras 4 se rechazaron: una sombra tapaba el primer cuarto de la hoja (`rows_cut`),
dos tenían filas que el seguimiento perdió y una no dejó ver las filas.

Nueve de esas fotos son de cinco hojas del hospital que traen impresas sus mediciones. Contra lo
impreso:

| Hoja | Fotos leídas | FC (lpm) | QRS (ms) | QT (ms) | Eje QRS |
|---|---|---|---|---|---|
| A (2.5 mm/mV) | 3 de 3 | 81 → 81-82 | 98 → 87-88 | 372 → 321-362 | 71° → 87° |
| B | 2 de 2 | 83 → 75 y 85 | 84 → 87-88 | 334 → 313-318 | 78° → 71° y −106° |
| C (doblada) | 1 de 1 | 72 → 75 | 84 → 88 | 412 → 343 | 44° → 37° |
| D | 1 de 1 | 93 → 90 | 128 → 122 | 366 → 354 | −36° → −39° |
| E | 0 de 2 | | | | |

La frecuencia sale a unos 3 lpm, el QRS a unos 10 ms y el QT de 10 a 50 ms más corto: el equipo mide
un QT global (del QRS más temprano a la T más tardía de las 12 derivaciones juntas) y la foto se mide
derivación por derivación. El PR y el eje P casi nunca salen en estas hojas: a 2.5 mm/mV la onda P
mide menos de un milímetro. La web avisa ese margen junto a las mediciones.

**Hojas sintéticas.** `ai/synth_ecg_paper.py` dibuja hojas con señal conocida (3×4 y 6×2, con y sin
ritmo, cuatro estilos de cuadrícula, ganancias de 2.5 a 10 mm/mV) y simula la foto: perspectiva, luz,
desenfoque y hojas dobladas. `ai/validate_photo_reader.py` compara lo leído con la verdad. Con 120
fotos (`--seed 7`): 69 leídas, 65 con el formato correcto; frecuencia con error mediano de 1.1 lpm
(p90 3.9), QRS 10 ms, QT 38 ms, eje QRS 11°. La versión del 23 leía 98 pero nombraba mal las
derivaciones en 10; la regla de filas cortadas bajó eso a 4, a cambio de pedir otra foto más seguido.

**Pruebas automáticas.** IA 150 (pytest; `ai/tests/test_photo.py` tiene 23 casos del lector y las
mediciones), backend 209, web 65, app 65. Los builds de backend y web (`tsc`) sin errores.

## Web

- **Panel** (`pages/Dashboard.tsx`, `GET /api/dashboard/overview`): se quitaron las estadísticas. Al
  centro, la cola de riesgo: estudios sin validar, primero los de riesgo alto (infarto probable, FC o
  QTc fuera de rango) y, dentro de cada nivel, los que más tiempo llevan esperando. Filtros por riesgo
  y «Foto sin leer». Al lado, las citas de hoy, los mensajes sin leer y las recetas en borrador.
- **Mensajes** (`pages/Inbox.tsx`, `GET /api/messages/threads`): bandeja como la de WhatsApp. A la
  izquierda los pacientes con su último mensaje y los no leídos; a la derecha el chat. La conversación
  elegida va en la URL (`/mensajes?paciente=<id>`), así el aviso de la campana abre directo el chat.
  La barra lateral muestra los no leídos (se consulta cada 60 s).
- **Pacientes** (`pages/Patients.tsx`): tarjetas con el nombre, la edad, el último resultado y lo
  pendiente, y a un lado los botones Expediente, Subir ECG, Mensaje, Cita y Receta. Filtros: por
  validar, infarto o historial, con mensajes y sin app.
- **Estudio** (`pages/Study.tsx`, `pages/study/Measurements.tsx`): las mediciones, el formato leído y,
  si la IA no pudo leer la foto, el motivo en palabras.

## App (APK 1.3.0, versionCode 4)

Si la IA no pudo leer la foto, la app avisa al paciente con el motivo y le explica cómo tomarla de
nuevo: la hoja completa, de frente, con buena luz y sin reflejos, con la cuadrícula y todas las filas
a la vista. El detalle del estudio muestra lo mismo (`HomeScreen.tsx`, `StudyDetailScreen.tsx`).

## Archivos

IA: `ecg_photo.py`, `ecg_measure.py`, `synth_ecg_paper.py`, `validate_photo_reader.py`,
`build_photo_dataset.py` (nuevos); `predict.py`, `serve.py`, `train_model.py`, `outputs/model/`.
Backend: `routes/clinical.ts`, `routes/messages.ts`, `routes/patients.ts`, `routes/studies.ts`,
`services/iaClient.ts`, `store/*`, `types.ts`. Web: `pages/Dashboard.tsx`, `pages/Inbox.tsx`,
`pages/Patients.tsx`, `pages/Study.tsx`, `pages/study/Measurements.tsx`, `components/ChatThread.tsx`,
`components/Layout.tsx`, `App.tsx`, `api.ts`, `theme.css`. Contrato: `docs/api/ia-service.md`,
`docs/api/openapi.yaml`. Despliegue: `infra/azure/redeploy-v6.ps1`.

Migración: el backend agrega al arrancar `predictions.measurements` y `studies.ia_error`.

## Pendiente

- El seguimiento pierde a veces una fila completa en fotos con poca luz (las 2 hojas E). Es lo
  siguiente que conviene mejorar, junto con el QT global.
- El PR y el eje P a 2.5 mm/mV necesitarían fotos de más resolución.
- La cola de riesgo usa el QTc de la IA; si el médico ve el impreso, manda el impreso.
