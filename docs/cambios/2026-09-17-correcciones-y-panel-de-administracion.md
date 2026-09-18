# 2026-09-17 — Correcciones pedidas, administración y modelo 1.1.0

Ronda pedida por Diego tras revisar la web, la app y una prueba con una foto de pantalla de un ECG.

## 1. Modelo de IA: derivaciones desplazadas y desfase entre entrenamiento e inferencia

**Síntoma reportado.** En una foto de pantalla de un ECG del conjunto de datos, los hallazgos de la
derivación I aparecían como II, los de aVR como aVL y los de V1 como V2.

**Causa.** `cap2_detect_grid_box` localiza la cuadrícula por su color rosa. En una foto de pantalla o
una impresión en gris el rosa no existe, el recuadro incluye el encabezado del reporte y su doble
línea horizontal cuenta como la primera «línea base». Todas las filas quedaban una posición abajo. Se
reproduce convirtiendo `samples/dataset_MI_ejemplo.jpg` a escala de grises: las anomalías salían en
II, aVL, V2, III y aVF, las mismas etiquetas de la captura.

**Corrección.** Capa 3b en `ecg_layered_analyzer.py` (`cap3b_detect_trace_rows`,
`refine_rows_with_traces`): busca las filas por los trazos (componentes conectados largos, tras
quitar las reglas horizontales), con umbral fijo y, si no basta, adaptativo para fotos. Sólo corrige
cuando las líneas base de cap3 no coinciden con los trazos. `ECG_ROWS_LEGACY=1` la desactiva para
comparar. Prueba de regresión: `ai/tests/test_rows.py`.

**Efecto en el dataset.** `validate_rows.py` sobre las 929 imágenes: la corrección se activó en 24,
todas con cap3 equivocado (p. ej. líneas base 462/915/1142/1369 cuando los trazos están cada 300 px).

**Hallazgo más grave: desfase entre entrenamiento e inferencia.** El `model.pkl` en uso se entrenó con
características calculadas en junio. `predict.py` las recalcula con el código actual, que cambió desde
entonces. `compare_features.py` evaluó ese modelo sobre las mismas 186 imágenes de holdout:

| Características | Exactitud | Recall MI | Recall HB |
|---|---|---|---|
| Las de su entrenamiento (junio) | 0.978 | 1.000 | 0.915 |
| Las que calcula el código actual al predecir | **0.806** | **0.812** | **0.489** |

**Modelo 1.1.0.** Reentrenado con señales y características del pipeline actual (con la capa 3b),
`--class-weight balanced`: CV 0.925 ± 0.038, holdout 0.968, recall MI 1.000, HB 0.872, Normal y PMI
1.000. Comparación aislada: el mismo pipeline sin la capa 3b da CV 0.923 ± 0.042, así que la capa 3b
no es la causa de la diferencia con junio. El modelo anterior quedó en
`ai/outputs/model_2026-06_respaldo/`. La validación cruzada repetida 5×5 y el notebook no se han
vuelto a correr con el modelo 1.1.0.

**Límite conocido.** En fotos reales de celular (`samples/Prueba5.jpg`) las filas ya quedan bien, pero
el pulso de calibración se confunde con el borde de la hoja y la compuerta de calidad rechaza la
imagen por amplitud baja (422). El arreglo de fondo es estimar la escala por el espaciado de la
cuadrícula.

## 2. Imágenes del procesamiento de cada estudio

`predict.py` acepta `visuals=True` y devuelve en JPEG base64 las imágenes de ESE estudio: derivaciones
detectadas (`overlay`), zoom de calibración (`calibration`) y señal (`waveforms`). `serve.py` las pide
por defecto (`visuals=false` las omite). El backend las guarda en el contenedor `ecg` (misma retención
de 90 días) y las sirve con enlace firmado en `GET /api/studies/:id/visuals/:name?t=`.

## 3. Backend

- **Administrador** (`role = admin`, rutas `/api/admin/*`, con segundo factor): alta y edición de
  médicos, activar o desactivar, cambiar contraseñas, reiniciar autenticador, transferir pacientes,
  compartir y quitar acceso, bitácora. Cuenta sembrada: `ADMIN_EMAIL` / `ADMIN_PASSWORD`
  (por defecto `admin@cardiodetect.local`; en producción la contraseña de demostración impide arrancar).
- **Pacientes compartidos**: tabla `patient_doctors`. `patients.doctor_id` sigue siendo el principal
  (recibe citas y notificaciones). El acceso se comprueba con `store.canAccessPatient`.
- **Categorías de diagnóstico** (`GET/POST /api/categories`): catálogo compartido. El diagnóstico
  final (`validations.final_class`, `patients.last_result`) pasó de enum a texto.
- **Medicamento «Otro»**: clave `OTRO` con `medication_name` libre. Las recetas devuelven nombre del
  fármaco, presentación y `doctor_name`.
- **Notificaciones** (`/api/notifications`): estudio subido por el paciente y cita pedida desde la app.
- **Estadísticas** (`GET /api/dashboard/stats`): diagnósticos por mes, concordancia IA-médico,
  correcciones frecuentes, tiempo hasta validar, confianza del modelo, derivaciones con hallazgos y
  cola de riesgo.
- Esquema idempotente: probado sobre una base con el esquema anterior y datos (enums convertidos,
  acceso del principal heredado, administrador y «Otro» sembrados).

## 4. Web

Buscador de pacientes en el calendario; campana de notificaciones; galería del estudio (hallazgos,
foto original, señal, derivaciones) y zoom animado al pulsar un recuadro; «¿Cómo se obtuvo la señal?»
con las imágenes del propio estudio; nueva categoría al corregir; «Otro» medicamento y médico que
recetó; panel analítico; página `/admin`.

## 5. App móvil

Ojo para mostrar la contraseña al iniciar sesión y al crear la cuenta; las recetas se abren en un
detalle con fármaco, presentación, vía, médico y dieta; botón «Configurar alarma para medicamento»
que abre el reloj de Android (`ACTION_SET_ALARM`). `app.json` agrega el permiso
`com.android.alarm.permission.SET_ALARM`: **hay que volver a generar el APK** (`prebuild`).

## 6. Pruebas

Nuevas: `web/backend/tests/novedades.test.ts` (15), contrato del almacén ampliado (19 × 2 contra
memoria y PostgreSQL 16), contrato OpenAPI ampliado (17), `web/frontend/src/pages/novedades.test.tsx`
(11), pruebas de detalle, alarma y ojo en el móvil, `ai/tests/test_rows.py` y pruebas de imágenes en
`test_predict.py` y `test_serve.py`. `docs/api/openapi.yaml` pasó a 0.3.0.

## 7. Desplegado el 2026-09-18

Junto con la ronda del 18 (ver `2026-09-18-mensajes-paciente-medico.md`), con
`infra/azure/redeploy-v4.ps1`: `cardio-ia:v2` (revisión `ca-cardio-ia--0000002`, modelo 1.1.0),
`cardio-back:v4` (`ca-cardio-back--0000004`) y `cardio-front:v5` (`ca-cardio-front--0000005`).
`ADMIN_PASSWORD` quedó como secreto `admin-password` de la Container App. El APK 1.1.0
(versionCode 2) se instaló en el teléfono de Diego como actualización.
