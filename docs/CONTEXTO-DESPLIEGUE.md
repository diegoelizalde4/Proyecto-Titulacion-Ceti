# Contexto de despliegue — CardioDetect

> **Propósito:** inventario de pendientes y mejoras antes del despliegue de pruebas.
> **Fecha:** 2026-09-06 · **Estado verificado en código**, no de memoria (ver §8 sobre cómo se comprobó).
> Documento de trabajo: se va tachando/actualizando conforme avancemos.

---

## 1. Resumen ejecutivo

**¿Se puede desplegar en unos días?** Sí, pero **sólo como demo controlada con datos sintéticos**.
Quedaban **6 bloqueantes** (§3); **4 ya están resueltos** y 2 siguen abiertos.

**Avance (2026-09-06): 4 de 6 bloqueantes resueltos y verificados.** P0-1 (imagen del ECG), P0-2
(persistencia PostgreSQL), P0-3 (artefacto del modelo) y P0-5 (secretos y CORS). El flujo completo
—login → subir ECG → prediagnóstico → validar → recetar → firmar— funciona contra PostgreSQL real con
la IA real y **sobrevive al reinicio del proceso**.

Al construir la imagen de IA se descubrió que **nunca había funcionado** (le faltaba `cv2` por un
orden incorrecto de instalación de OpenCV): un fallo que sólo habría aparecido al desplegar. Ya está
corregido y el CI lo vigila.

**Quedan abiertos: P0-4** (pasos de despliegue e IaC) y **P0-6** (UI de recetas y firma).

**Recomendación:** usar **ECG reales sobre expedientes seudonimizados** (ver §7). El sistema no es un
dispositivo médico certificado y hoy no implementa MFA, cifrado de datos sensibles ni auditoría
persistente, así que la identidad de pacientes reales no debe entrar al sistema.

### Semáforo por componente

| Componente | Estado | Listo para probar |
|---|---|---|
| IA (`ai/`) | Pipeline completo, 84 pruebas verdes | 🟢 imagen Docker corregida y verificada; modelo versionado |
| Backend (`web/backend`) | Node/Express/TS (**decisión definitiva**), 27 pruebas + 3 BDD verdes | 🟢 imágenes, PostgreSQL y configuración segura verificados |
| Frontend (`web/frontend`) | Login, panel, pacientes, expediente, estudio/HITL | 🔴 falta UI de recetas y firma (en alcance de pruebas) |
| Móvil | Expo con 6 pantallas y 6 pruebas verdes; Kotlin vacío | 🟡 funciona, pero no es distribuible ni persiste la sesión (§4b) |
| Infraestructura | Dockerfiles listos; **sin IaC y sin pasos de deploy** | 🔴 |
| Seguridad | Modelo definido y documentado; **no implementado** | 🔴 |

---

## 2. Cómo leer las prioridades

- **P0 — Bloqueante:** hay que resolverlo *antes* de desplegar, o las pruebas no sirven.
- **P1 — Importante:** resolver *durante* la ventana de pruebas; condiciona la validez de lo que se observe.
- **P2 — Mejora:** después; no bloquea.

---

## 3. P0 — Bloqueantes antes de desplegar

### P0-1 · La imagen del ECG no se persiste — ✅ RESUELTO (2026-09-06)
**El problema era:** `routes/studies.ts` generaba `image_url: /uploads/<uuid>.jpg` pero **ese archivo
nunca se escribía** —el buffer sólo se reenviaba a la IA y se descartaba— y no existía ruta que
sirviera `/uploads`. Todo estudio nuevo quedaba sin trazado visible, así que el médico no podía
validar lo que no veía y el flujo HITL no era probable. No se detectó antes porque el estudio sembrado
apunta a `/samples/dataset_MI_ejemplo.jpg`, que sí se sirve.

**Resuelto así:** se añadió una abstracción de almacenamiento (`services/storage.ts`) con
implementación en disco sobre un volumen (`IMAGE_DIR`), y la imagen se guarda **antes** de llamar a la
IA, de modo que el trazado sobrevive aunque la inferencia falle. Como una etiqueta `<img>` no puede
enviar la cabecera `Authorization`, la imagen se sirve por `GET /api/studies/:id/image?t=<token>` con
un **token corto ligado a ese estudio** (equivalente a una SAS). La clave interna del almacén no se
expone al cliente.

Verificado con 5 pruebas nuevas (`tests/studyImage.test.ts`): se guarda y se recupera byte a byte, se
rechaza sin token (401), un token de otro estudio no sirve (401), formato no soportado da 415, y la
imagen sigue disponible si la IA falla. También se subió el límite de nginx a 20 MB
(`client_max_body_size`), que por defecto era 1 MB y habría roto las subidas en contenedor.

**Pendiente para Azure:** implementar `BlobStorage` detrás de la misma interfaz (sólo cambia la
factoría).

### P0-2 · La persistencia es en memoria — ✅ RESUELTO (2026-09-06)
**El problema era:** `store/memory.ts` era la única implementación, así que todo se perdía al
reiniciar el proceso —pacientes, estudios, predicciones, validaciones, recetas y bitácora—. Con
reinicios de plataforma los evaluadores habrían perdido su trabajo sin aviso, y la auditoría tampoco
habría sobrevivido.

**Implementado:** se extrajo una interfaz `Store` (`store/store.ts`) y ahora hay dos
implementaciones: `MemoryStore` (desarrollo y pruebas) y `PostgresStore` (producción), que se elige
sola según exista `DATABASE_URL`. El esquema (`store/schema.sql`) se aplica al arrancar de forma
idempotente y siembra usuarios y catálogo si la base está vacía. `docker-compose.yml` ya levanta
PostgreSQL 16 con volumen y healthcheck.

**Verificado contra PostgreSQL 16 real** (contenedor de `docker-compose`, con la IA real sirviendo):

| Comprobación | Resultado |
|---|---|
| Esquema aplicado y siembra inicial | OK; en el segundo arranque no vuelve a sembrar |
| Subida de un ECG real + inferencia | `MI` con confianza 0.9227, persistido |
| Ida y vuelta de JSONB | anomalías (con `z`, `bbox`, `feature`), señales y `quality` intactos |
| Imagen por enlace firmado | HTTP 200, 703 026 bytes, **idéntica** al original; 401 sin token |
| Validación HITL | `authorize` → clase final `MI`, estado `validado` |
| Receta contra catálogo | creada con 2 ítems; clave inventada → 422; firma correcta → `signed`; firma incorrecta → 401 |
| **Reinicio del proceso** | estudio, predicción, validación, imagen y receta firmada **sobreviven** |
| Bitácora de auditoría | 10 entradas persistidas, incluido el intento fallido de firma |

**Desviaciones del esquema de referencia** (documentadas en `store/schema.sql`): `patients.id` es un
UUID propio con `user_id` opcional —un expediente puede existir antes de que el paciente tenga
cuenta—, y el nombre vive en `users` en lugar de tablas `doctors`/`patients` separadas.

### P0-3 · El modelo no está en el repositorio, pero el Dockerfile lo copia — ✅ RESUELTO (2026-09-06)
`ai/Dockerfile` hace `COPY outputs/model/model.pkl outputs/model/baseline.json`, y `ai/outputs/` está
en `.gitignore`. **El build de la imagen de IA falla en un clon limpio o en CI.**

**Resuelto así:** se **versionan** `model.pkl` (1.6 MB) y `baseline.json` (29 KB) mediante excepciones
en `.gitignore`. Frente a publicarlos como *release asset*, versionarlos hace el build reproducible en
cualquier clon sin red ni credenciales y —lo que más importa para la defensa— fija el modelo exacto que
produce las métricas documentadas. Ojo al orden de las reglas: la excepción debe ir **después** de
`*.pkl`, porque en `.gitignore` gana la última que coincide.

**Al construir la imagen apareció un fallo mayor:** la imagen de IA **nunca había funcionado**. El
Dockerfile instalaba `opencv-python-headless` y **después** desinstalaba `opencv-python`; como ambos
comparten el paquete `cv2`, esa desinstalación borraba los archivos compartidos y el servicio moría al
arrancar con `ModuleNotFoundError: No module named 'cv2'`. Se corrigió el orden (desinstalar antes,
reinstalar headless) y se añadió una comprobación `import cv2` en el propio build.

**Verificado:** la imagen construye (`cv2 OK 5.0.0`), arranca con `model_loaded: true` y predice desde
el contenedor (`MI` 0.9227 en 438 ms, 13 derivaciones válidas). La compuerta de validez devuelve 422
tanto con una imagen en blanco como con bytes no decodificables, y el servicio sigue vivo.

**Para que no se repita:** el job `docker-build` del CI ahora construye también la imagen de IA y hace
una prueba de humo contra `/health` exigiendo `model_loaded: true`. Antes sólo construía backend y
frontend, y por eso el fallo pasó desapercibido.

### P0-4 · No hay pasos de despliegue ni infraestructura como código 🔴
El job `deploy` de `.github/workflows/ci.yml` termina en
`run: echo "TODO: az containerapp up para ia/backend/frontend"`. No existe Terraform ni Bicep.

- **Consecuencia:** hoy el despliegue es 100 % manual y no reproducible.
- **Arreglo mínimo:** desplegar a mano y **documentar los comandos exactos**. Ideal: completar el job
  o añadir IaC.

### P0-5 · Secretos por defecto y CORS abierto — ✅ RESUELTO (2026-09-06)
- `config.ts`: `JWT_SECRET` cae a `"dev-secret-cardiodetect-change-me"` si no se define.
- `IA_SERVICE_KEY` por defecto es **cadena vacía** → el cliente **no envía** `X-Service-Key`, así que
  la IA queda sin autenticación si se expone.
- `app.ts:14`: `app.use(cors())` → **cualquier origen** puede llamar a la API.
- Las credenciales de demo (`diego@cardiodetect.local` / `CardioDetect2026!`, firma `Firma2026!`)
  están en el código y en la documentación.
**Resuelto así:** CORS se restringe a `CORS_ORIGINS` cuando está definido, y se añadió
`src/configCheck.ts`, que en **producción impide arrancar** si el `JWT_SECRET` es el de desarrollo o
mide menos de 32 caracteres, si falta `CORS_ORIGINS`, `IA_SERVICE_KEY` o `DATABASE_URL`, o si las
credenciales siguen siendo las de demostración publicadas. Fuera de producción sólo avisa, para no
estorbar el desarrollo local. Es preferible un despliegue que falla ruidosamente a uno que sirve datos
clínicos con la puerta abierta.

**Verificado:** con los valores por defecto y `NODE_ENV=production` el proceso aborta con código 1 y
lista los 7 problemas; con la configuración completa arranca con normalidad. 8 pruebas nuevas
(`tests/configCheck.test.ts`). También se reescribió `.env.example`, que describía Laravel, ONNX y
puertos que ya no aplican (cierra además P1-7).

### P0-6 · La UI de recetas y firma no existe 🔴 *(era P1-4; sube por la decisión 3)*
`web/frontend/src/api.ts` ya expone `medications`, `createPrescription` y `signPrescription`, pero
**no hay ninguna pantalla** que los use: el flujo de receta y firma no se puede ejercitar desde la
interfaz. Los diseños sí existen (`06-receta.svg`, `07-firma-modal.svg`, y sus estados de error).

- **Consecuencia:** con "se prueba todo" como criterio, este es el hueco funcional más grande.
- **Arreglo:** implementar la pantalla de receta (selección contra catálogo, ítems, instrucciones) y
  el modal de firma. El backend ya está listo y probado, así que el trabajo es de frontend.

---

## 4. P1 — Importantes durante las pruebas

| # | Pendiente | Detalle |
|---|---|---|
| P1-1 | **Autenticación real** | Hoy es JWT propio con usuarios sembrados en código. El modelo aprobado (Entra External ID + MFA TOTP, firma TOTP, verificación de cédula) está **documentado pero no implementado**. Para pruebas internas puede bastar, pero **ante los sinodales hay que presentarlo como diseño, no como implementado**. |
| P1-2 | **Sin rate limiting ni cabeceras de seguridad** | No hay `helmet` ni limitador. La documentación los menciona como controles; no existen en el código. Login y firma quedan expuestos a fuerza bruta. |
| P1-3 | **Sin HTTPS forzado a nivel de app** | No hay redirección ni HSTS. Depende enteramente de la plataforma. |
| P1-5 | **Notas clínicas no implementadas** | Documentadas (§7.9.7 y §12.8 del documento técnico), sin código. Si no se implementan, revisar que el documento no dé a entender que existen. |
| P1-11 | **Distribución de la app móvil** | Hay prototipo Expo y scaffold Kotlin vacío. Para que los evaluadores la usen hay que decidir vía: Expo Go (más rápido), *development build*, o APK. Además debe apuntar al backend desplegado, no a `localhost`. |
| P1-12 | **Protocolo de pruebas** | Definir casos, resultado esperado y plantilla de registro, para que la evidencia sea presentable ante sinodales (ver §7). |
| P1-6 | **Cobertura de frontend muy baja** | 3 pruebas, sólo `Login`. Las pantallas críticas (Estudio/HITL) no tienen pruebas. |
| ~~P1-7~~ | ~~`.env.example` desactualizado~~ — ✅ reescrito junto con P0-5. |
| P1-8 | **R-05 sin cerrar** | El modelo **no se ha validado con fotos reales de celular**. Las métricas (CV 0.949 / holdout 0.978) provienen de un dataset "limpio". Si en las pruebas se suben fotos de móvil, el rendimiento puede caer y hay que interpretarlo con esa advertencia, no como un fallo del despliegue. |
| P1-9 | **Sin observabilidad** | No hay Application Insights ni logging estructurado. Si algo falla en pruebas, no habrá trazas para diagnosticar. |
| P1-10 | **Sin respaldos ni política de retención** | Nada definido para los datos de prueba. |

---

## 4b. Módulo móvil — auditoría (2026-09-08)

Revisión del estado real de `mobile/` frente a lo que exige el despliegue de pruebas, ahora que la
app entra en el alcance (decisión 4).

### Lo que ya funciona

La app en Expo está más avanzada de lo que sugería el semáforo. Tiene seis pantallas —acceso,
inicio, estudios, detalle de estudio, recetas y perfil— con navegación por pestañas, un cliente de
API completo y la subida de imágenes desde la galería. El `typecheck` pasa limpio, las 6 pruebas
(Jest) están en verde y el job `mobile` corre en cada Pull Request.

El scaffold de Kotlin (`mobile/app/`) sigue siendo la plantilla de Android Studio: 6 archivos, todos
generados, sin código del proyecto.

### Bloqueantes para que los evaluadores puedan usarla

| # | Pendiente | Por qué bloquea |
|---|---|---|
| **P0-M1** | **No hay build distribuible.** Falta `eas.json` y una cuenta de Expo. | Sin esto no se genera el APK. La identidad de la app (`mx.ceti.cardiodetect`) ya quedó declarada. |
| **P0-M2** | **La app apunta a `localhost` / `10.0.2.2`.** El valor por defecto sirve para el emulador de Android, no para un teléfono real. | En un dispositivo físico no encuentra el backend. Hay que fijar `EXPO_PUBLIC_API_URL` al backend desplegado; depende de P0-4. |
| **P0-M3** | **La sesión no persiste.** El token vive en una variable de módulo (`let token`). | Al cerrar o recargar la app el evaluador vuelve al login y pierde el hilo de la prueba. Falta guardarlo en SecureStore. |

### Importantes durante las pruebas

| # | Pendiente | Detalle |
|---|---|---|
| P1-M4 | **El paciente nunca ve su ECG** | `StudyDetailScreen` muestra clase, confianza y hallazgos, pero no la imagen del trazado. Además `image_url` ahora es una ruta relativa con token firmado, así que al añadir la imagen habrá que anteponer el host de la API. |
| ~~P1-M5~~ | ~~Sin cámara ni recorte~~ | ✅ Resuelto: cámara y galería, ambas con recorte 4:3. Queda pendiente el escáner de documento. |
| P1-M6 | **Pantallas diseñadas sin implementar** | Faltan registro (`02-registro`), detalle de receta (`07-receta-detalle`) y bienvenida (`25-inicio-bienvenida`). |
| P1-M7 | **Estados de error, carga y vacío** | Hay 16 diseños de estados; la app resuelve pocos. |
| P1-M8 | **Botón atrás de Android** | La navegación es un `useState` sin `BackHandler`: el botón físico cierra la app en lugar de volver. |
| P1-M9 | **Kotlin sin decidir** | El scaffold está vacío. Hay que decidir si se presenta Expo o se migra, porque la documentación menciona ambos. |
| P1-M10 | **Cobertura mínima** | 6 pruebas, ninguna sobre pantallas ni sobre el flujo de subida. |

### Captura de la imagen — corregido (2026-09-08)

La subida abría **sólo la galería y sin recorte**: `launchImageLibraryAsync` se llamaba sin
`allowsEditing`, así que el paciente elegía una foto y se enviaba tal cual. Ni recorte, ni
enderezado, ni encuadre. Para un pipeline que espera un ECG de 12 derivaciones completo, eso es
justo lo contrario de lo que conviene.

Ahora la pantalla ofrece **tomar foto** o **elegir de galería**, ambas con el recorte del sistema
operativo activado y proporción 4:3, que es la de un ECG impreso. Sin fijar la proporción, el recorte
de Android sale cuadrado y corta derivaciones. Se añadieron también los textos de permiso de cámara y
fotos, y una indicación de encuadre en la propia pantalla.

Sigue siendo una ayuda manual. El objetivo del plan es el **escáner de documento** (ML Kit), que
detecta los bordes del papel y lo endereza solo; eso es lo que de verdad cierra el riesgo R-05, y
sólo existe en nativo.

### Distribución: APK o aplicación web instalable

Las dos vías son viables desde el mismo código, porque la app usa React Native con soporte web.

| | **APK (EAS Build)** | **PWA (export web)** |
|---|---|---|
| Cómo se entrega | Enlace al archivo `.apk` | Una URL; Chrome ofrece "Instalar" |
| Recorte de la imagen | Sí, el del sistema | **No**: `allowsEditing` se ignora en web |
| Cámara | Nativa, con control | Vía `<input capture>`; peor en iOS |
| Escáner de documento (ML Kit) | Posible más adelante | **Imposible**, es nativo |
| Sesión | SecureStore (cifrado) | Almacenamiento del navegador |
| Publicar una corrección | Build nuevo, 10–20 min, reinstalar | Subir estáticos; el usuario recarga |
| Fricción para el evaluador | Debe permitir "orígenes desconocidos" | Ninguna |
| Requisitos | Cuenta de Expo y `eas.json` | Ninguno nuevo; va con el frontend |

**Recomendación: APK como vía principal**, y el export web como respaldo. El trabajo central de la
app es fotografiar bien un electrocardiograma, y ahí es donde gana lo nativo: el recorte ya funciona
y deja abierta la puerta al escáner automático. El export web cuesta casi nada porque se publica
junto al frontend, así que conviene tenerlo igualmente para que alguien pueda probar sin instalar.

**Matiz sobre el almacenamiento local:** en ninguna de las dos vías se guardan datos clínicos en el
dispositivo. Los expedientes, los estudios y las predicciones viven en PostgreSQL, en el servidor. Lo
único que se guarda en el aparato es el token de sesión. La diferencia real entre APK y PWA no es la
seguridad de los datos, sino la calidad de la captura.

**Qué falta para el APK:** una cuenta de Expo, un `eas.json` con perfil de *preview* (que produce APK
en vez de AAB) y definir `EXPO_PUBLIC_API_URL` en el build apuntando al backend desplegado. La
identidad de la aplicación ya está puesta (`mx.ceti.cardiodetect`, versión 1.0.0), que era lo que
impedía cualquier build.

### Orden sugerido

P0-M3 (persistir la sesión) es barato y mejora mucho la experiencia de prueba. P0-M2 se resuelve solo
en cuanto exista la URL del backend desplegado. P0-M1 es el que tiene más incertidumbre: conviene
decidir pronto la vía de distribución, porque un build de EAS puede tardar y depende de una cuenta
de Expo.

---

## 5. P2 — Mejoras posteriores

- **Móvil en Kotlin:** el scaffold está vacío; para las pruebas se usa el prototipo Expo. Migrar a
  Kotlin nativo queda como trabajo posterior.
- **IA:** export ONNX, escáner de documento on-device, detección automática de layout (generalizar más
  allá del 3×4), validación externa con PTB-XL.
- **Infra:** autoescalado programado (19:00–07:00 mínimo), Azure Functions para la IA por eventos,
  endurecimiento de aislamiento, SLA formal.
- **Repo:** dejar de versionar `cardiodetect_documento.docx` (8.6 MB por commit, y es regenerable con
  `build_docx.py`); publicar sólo la versión de entrega.

---

## 6. Checklist de despliegue (orden sugerido)

**Antes de tocar Azure**
- [ ] P0-1 Persistir la imagen del ECG y servirla con control de acceso.
- [ ] P0-2 Persistencia PostgreSQL (confirmada como obligatoria por la decisión 5).
- [ ] P0-3 Elegir y documentar la estrategia del artefacto del modelo.
- [ ] P0-5 Secretos por entorno, CORS restringido, `IA_SERVICE_KEY` obligatoria, credenciales de demo cambiadas.
- [ ] P0-6 Implementar la UI de receta y el modal de firma.
- [ ] Verde local: `docker compose up --build` y flujo completo (login → subir ECG → predicción → validar → recetar → firmar).

**Despliegue**
- [ ] Crear recursos en Azure (grupo, Container Apps para IA, App Service o Container App para backend, estáticos para frontend, PostgreSQL, Blob, Key Vault).
- [ ] Cargar secretos en Key Vault y enlazarlos por variables de entorno.
- [ ] Desplegar IA → comprobar `GET /health` con `model_loaded: true`.
- [ ] Desplegar backend → comprobar `GET /health` con `ia_connected: true`.
- [ ] Desplegar frontend apuntando al backend (revisar CORS/proxy: en producción no hay proxy de Vite).
- [ ] P0-4 Documentar los comandos exactos usados.

**Tras desplegar**
- [ ] Prueba de humo del flujo completo con un ECG nuevo (no el sembrado), hasta firmar la receta.
- [ ] Verificar latencia de inferencia < 5 s (RNF-05) en el tamaño de instancia elegido.
- [ ] Dar de alta usuarios de prueba con credenciales propias (3–5 evaluadores).
- [ ] Compilar/distribuir la app móvil apuntando al backend desplegado (P1-11).
- [ ] Publicar el protocolo de pruebas y la plantilla de registro (P1-12).
- [ ] Avisar por escrito a los evaluadores: prototipo académico, expedientes ficticios, no diagnóstico real.

---

## 7. Decisiones tomadas (2026-09-06)

| # | Decisión | Consecuencia |
|---|---|---|
| 1 | **Datos: ECG reales + expedientes ficticios** (ver matiz abajo) | Cierra parcialmente R-05; obliga a cuidar la identidad |
| 2 | **Backend: Node/Express/TypeScript** (definitivo, no "provisional") | Ya reflejado y justificado en el documento técnico §4.3 y ADR-006 |
| 3 | **Se prueba TODO**, incluidas recetas y firma | La UI de recetas sube a **bloqueante (P0-6)** |
| 4 | **La app móvil entra en pruebas** | Hay que decidir y preparar la distribución (P1-11) |
| 5 | **Evaluación: 3–5 evaluadores, ventana de 1–2 semanas** (decidido por mí) | La persistencia **no es negociable**: P0-2 se confirma bloqueante |

### Matiz importante sobre "datos reales"

Conviene separar dos cosas que suelen ir juntas:

- **Imágenes de ECG reales → sí, y es deseable.** Es exactamente lo que falta para cerrar el riesgo
  R-05 (el modelo sólo se ha validado con un dataset "limpio"). Usar ECG reales —propios, de fuentes
  abiertas, o cedidos con permiso— hace la prueba mucho más fiel y da material sólido para la defensa.
- **Identidad de pacientes reales → mejor no.** El nombre, el número de expediente y los antecedentes
  son los datos que disparan las obligaciones de protección (cifrado, MFA, auditoría, consentimiento),
  y hoy **ninguna está implementada**. Nada se pierde en fidelidad usando expedientes con nombres
  ficticios: el sistema se comporta igual.

**Recomendación práctica:** ECG reales asociados a expedientes **seudonimizados** (nombre inventado,
expediente inventado). Así la prueba es fiel donde importa —la señal que ve el modelo— sin exponer a
nadie. Si en algún caso se usa el ECG de una persona identificable, que sea con su permiso explícito y
sin registrar su identidad en el sistema.

> En cualquier caso, y por tratarse de un prototipo académico no certificado, la salida no debe usarse
> para decidir sobre la salud de nadie. Conviene decirlo por escrito a los evaluadores y dejarlo en la
> propia interfaz.

### Añadido por el objetivo de titulación

Como los resultados se presentarán ante sinodales, hay un requisito que antes no estaba: **la prueba
tiene que dejar evidencia**. Esto refuerza P0-2 (sin persistencia no hay evidencia que enseñar) y
añade P1-12: un **protocolo de pruebas** con casos, resultados esperados y plantilla de registro.

---

## 8. Cómo se verificó este estado

Comprobado directamente sobre el repositorio el 2026-09-06:

- **Suites de pruebas ejecutadas y en verde:** IA `84 passed` (pytest), backend `14 passed` (Vitest),
  frontend `3 passed` (Vitest).
- **Revisado en código:** `web/backend/src/` (rutas, store, iaClient, config, middleware),
  `web/frontend/src/`, `ai/Dockerfile`, `.github/workflows/ci.yml`, `.gitignore`, `.env.example`.
- **Confirmado por ausencia:** no hay ficheros de IaC, ni middleware de rate limiting/helmet, ni
  implementación de persistencia distinta de `store/memory.ts`, ni escritura de la imagen subida.

---

## 9. Registro de cambios antes del despliegue

Todo lo que se modificó desde la auditoría inicial, en orden. Sirve para saber qué esperar del
sistema al desplegarlo y qué habría que revisar si algo se comporta distinto.

### Backend

| Cambio | Efecto en el despliegue |
|---|---|
| **La imagen del ECG se persiste** (`services/storage.ts`) | Requiere un volumen montado en `IMAGE_DIR`. En Container Apps el disco es efímero: sin volumen, las imágenes se pierden al reiniciar. Pendiente sustituirlo por Blob Storage. |
| **La imagen se sirve con enlace firmado** (`GET /api/studies/:id/image?t=…`) | `image_url` deja de ser una ruta a un archivo estático. Cualquier cliente que la consuma debe usarla tal cual; los clientes nativos tienen que anteponer el host. |
| **Persistencia en PostgreSQL** (`store/postgres.ts` + `store/schema.sql`) | Con `DATABASE_URL` definida usa PostgreSQL; sin ella cae al almacén en memoria y **avisa por consola**. El esquema se aplica solo al arrancar. |
| **El servidor prepara el almacén antes de escuchar** | Si la base no responde, el proceso no arranca. Es deliberado: mejor fallar visiblemente que servir a medias. |
| **`configCheck.ts`** | Con `NODE_ENV=production` **aborta el arranque** si faltan `JWT_SECRET`, `CORS_ORIGINS`, `IA_SERVICE_KEY` o `DATABASE_URL`, o si siguen las credenciales de demostración. Hay que tener los secretos listos **antes** de desplegar. |
| **CORS restringido** | `CORS_ORIGINS` debe incluir el dominio del frontend, o el navegador bloqueará las peticiones. |
| Dependencia nueva: `pg` | — |

### Microservicio de IA

| Cambio | Efecto en el despliegue |
|---|---|
| **Corregido el orden de instalación de OpenCV** en `ai/Dockerfile` | La imagen **nunca había funcionado**: le faltaba `cv2`. Sin esta corrección el servicio no arranca en la nube. |
| **`model.pkl` y `baseline.json` versionados** | El build funciona en un clon limpio, sin descargar nada. |
| El CI construye la imagen de IA y hace prueba de humo | Un fallo como el anterior ahora se detecta en el Pull Request. |

### Frontend web

| Cambio | Efecto en el despliegue |
|---|---|
| **`client_max_body_size 20m` en nginx** | Sin esto, cualquier ECG de más de 1 MB fallaba con 413 **sólo dentro del contenedor**. |

### App móvil

| Cambio | Efecto en el despliegue |
|---|---|
| **Cámara y galería con recorte 4:3** | Antes subía la foto sin recortar. |
| **Identidad de la aplicación** (`mx.ceti.cardiodetect`) y `eas.json` | Ya se puede generar el APK. Falta cuenta de Expo y poner la URL real del backend en el perfil `preview`. |
| Guía en `mobile/DESPLIEGUE-MOVIL.md` | Pasos de APK y de aplicación web instalable. |

### Entorno local

`web/docker-compose.yml` levanta ahora **PostgreSQL 16** con volumen y comprobación de salud, monta un
volumen para las imágenes y ordena el arranque con `depends_on`. El entorno completo se levanta con
`docker compose up --build`.

### Variables que hay que definir sí o sí

```
JWT_SECRET             # aleatorio, mínimo 32 caracteres
CORS_ORIGINS           # dominio del frontend
DATABASE_URL           # PostgreSQL
IA_SERVICE_KEY         # debe coincidir con ECG_SERVICE_KEY del microservicio
IMAGE_DIR              # ruta del volumen de imágenes
SPECIAL_USER_PASSWORD  # cambiar la credencial de demostración
SPECIAL_USER_SIGNATURE #   idem
PATIENT_USER_PASSWORD  #   idem
NODE_ENV=production
```

### Estado de las pruebas

IA 84 · backend 27 + 3 escenarios BDD · frontend 3 · móvil 6. Todas en verde.

---

## 10. Referencias

- `docs/SEGURIDAD.md` — modelo de seguridad aprobado (pendiente de implementar).
- `docs/db/schema.sql` — esquema congelado para la persistencia.
- `docs/api/openapi.yaml` · `docs/api/ia-service.md` — contratos.
- `web/CONTEXTO-WEB.md` · `ai/CONTEXTO-IA.md` · `mobile/CONTEXTO-MOVIL.md` — handoffs por componente.
- `docs/proyecto-doc/README.md` — cómo regenerar el documento técnico.
- `mobile/DESPLIEGUE-MOVIL.md` — cómo generar el APK o la aplicación web instalable.
- `Agregar.txt` — notas sueltas del equipo aún no incorporadas.
