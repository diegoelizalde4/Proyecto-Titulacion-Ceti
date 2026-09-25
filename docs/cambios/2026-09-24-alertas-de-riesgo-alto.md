# 2026-09-24 — Alertas de riesgo alto y el paciente sin el prediagnóstico de la IA

Pedido de Diego: la app del paciente mostraba el prediagnóstico de la IA (la clase, las barras de
probabilidad y los hallazgos) antes de que el médico lo revisara. Eran cifras sin fundamento para el
paciente. Pidió quitarlas y, a cambio, que si la IA detecta algo grave el paciente reciba una alerta
de que podría ser grave, con las precauciones, y el médico una alerta en tiempo real que ocupe toda la
pantalla.

Desplegada el 2026-09-24 (backend `v7`, web `v8`) y APK 1.4.0 publicado (ver «Despliegue»).

## Qué cuenta como grave

Se usó la regla que ya ordenaba la cola del panel del médico, ahora en `web/backend/src/services/risk.ts`
para que el panel y las alertas no puedan diferir. Un estudio es de riesgo alto si:

- la IA lo prediagnostica como infarto agudo (MI) con 60 % o más de probabilidad, o
- la frecuencia medida es de 130 lpm o más, o de 40 lpm o menos, o
- el QTc medido es de 500 ms o más.

La alerta sólo existe mientras nadie ha validado el estudio.

## Paciente

El servidor ya no le manda el prediagnóstico. `/me/studies`, `/studies/{id}` y la respuesta de
`POST /studies` le devuelven al paciente `PatientStudy` (`services/studies.ts`): en qué va su estudio
(`review`: en revisión, validado o foto sin leer), el diagnóstico del médico cuando valida, el motivo si
la foto no se pudo leer y `alert` si el estudio es de riesgo alto. Se quitó en el servidor, y no sólo en
la pantalla, para que nadie pueda leerlo con la API.

En la app (`mobile/expo-app`):

- **Al subir una foto de riesgo alto**, una pantalla completa (`components/AlertaGrave.tsx`) le dice
  que su electrocardiograma podría mostrar algo grave, que su médico ya recibió un aviso urgente y que
  todavía no es un diagnóstico. Le da los síntomas por los que debe llamar al 911 o ir a urgencias
  (dolor o presión en el pecho, falta de aire, sudor frío, náusea o mareo, desmayo o palpitaciones muy
  fuertes), las precauciones (no manejar, reposar, tener el teléfono a la mano) y dos botones: «Llamar
  al 911», que abre el marcador, y «Escribir a mi médico».
- **En el detalle del estudio** la misma información queda en una tarjeta roja hasta que el médico
  valida. Sin alerta, el estudio dice «Tu médico está revisando tu estudio». Validado, muestra
  «Revisado por tu médico» y el diagnóstico que él eligió.
- **En las listas** (Inicio y Mis estudios) cada estudio muestra «En revisión», «Requiere atención»,
  «Foto sin leer» o el diagnóstico del médico. Nunca la clase de la IA.
- **Aviso del teléfono.** El paciente recibe la notificación `study_alert` («La revisión automática
  encontró algo que podría ser grave. Abre la app para ver qué precauciones tomar; tu médico ya recibió
  un aviso urgente»), sin el diagnóstico porque se ve en la pantalla bloqueada. Sale por un canal nuevo
  de Android, «Avisos urgentes de tu estudio», con importancia máxima, sonido, vibración y visible en la
  pantalla bloqueada, y nunca se resume junto con otros avisos. Si el paciente ya vio la pantalla
  completa y tocó «Entendido», el aviso se marca como leído para no repetirse.

## Médico

- **Alerta a pantalla completa** (`web/frontend/src/components/UrgentAlerts.tsx`): fondo rojo sobre
  toda la web, con el paciente, su edad y expediente, los motivos («IA: infarto (93 %)», «QTc 512 ms») y
  la hora de la foto. No se cierra con Escape ni con un clic afuera: el médico elige «Abrir estudio» o
  «Enterado, lo reviso en un momento», y cualquiera de los dos queda en la bitácora como
  `alerta_urgente_vista`. Si hay varias, salen una por una, la más antigua primero. Además suena una
  alarma breve, el título de la pestaña parpadea y, si la pestaña no está a la vista y el navegador lo
  permite, sale un aviso del sistema operativo (el permiso se pide la primera vez que el médico atiende
  una alerta).
- **En tiempo real.** La web abre `GET /api/events` y deja la conexión abierta (Server-Sent Events). En
  cuanto el servidor registra una notificación para ese médico, le escribe un evento: la alerta
  aparece sola y la campana se actualiza sin esperar su consulta de 30 s. Si la conexión se cae, la web
  se vuelve a conectar sola (de 2 a 30 s entre intentos) y, como respaldo, consulta las alertas cada
  30 s.
- **Quién la recibe.** Todos los médicos con acceso al paciente (titular y compartidos), salvo el que
  subió la foto, que ya tiene el estudio abierto. Reemplaza al aviso normal «Nuevo estudio de ECG».
- **Cuándo deja de estar pendiente.** Cuando el médico la ve, o sola si otro médico ya validó el estudio
  o si el estudio se eliminó.

## Por qué Server-Sent Events

El aviso sólo va del servidor a la web, así que no hacía falta un canal de ida y vuelta como WebSocket.
SSE es una respuesta HTTP que no termina: pasa por el proxy de nginx y por el ingreso de Azure Container
Apps sin configuración especial (el backend manda `X-Accel-Buffering: no` para que nginx no la guarde
en búfer y un comentario cada 25 s para que ningún proxy la cierre por inactividad), y no requiere
ninguna librería nueva. La web la lee con `fetch` y no con `EventSource`, porque `EventSource` no puede
mandar el encabezado `Authorization`.

La conexión se cierra cuando vence el token con que se abrió (15 minutos) y la web la reabre con uno
renovado; así una cuenta desactivada deja de recibir avisos. Las conexiones abiertas viven en memoria
del backend: valen mientras corra en una réplica, igual que el contador de intentos del segundo factor.

## Cómo se probó

- **Backend:** 13 pruebas nuevas en `tests/alertas.test.ts` (regla de riesgo; el paciente no recibe el
  prediagnóstico al subir, en su lista ni en el detalle; el médico sí; alertas a médicos titular y
  compartido; el que sube no recibe la suya; aviso al paciente sin diagnóstico; acuse con bitácora;
  nadie marca la alerta de otro; alerta resuelta al validar; el evento llega por el flujo SSE). Tres
  pruebas anteriores se ajustaron al nuevo comportamiento. Total: 222 pruebas y 3 escenarios BDD en
  verde; `tsc` sin errores; la prueba de contrato OpenAPI pasa con la versión 0.7.0.
- **Web:** 4 pruebas nuevas en `UrgentAlerts.test.tsx`. Total: 69 en verde; `npm run build` sin errores.
- **App:** 5 pruebas nuevas en `screens/alertas.test.tsx`, una en `notifications.test.ts` y una
  ajustada en `screens.test.tsx`. Total: 71 en verde; `tsc` sin errores.
- **De punta a punta, en local**, con la IA real (modelo 1.2.0), el backend y la web: el médico inició
  sesión en la web; el paciente subió por la API `ai/samples/dataset_MI_ejemplo.jpg` (MI 0.998). La
  respuesta al paciente no traía predicción y sí `alert`. La alerta cubrió la pantalla del médico
  0.3 s antes de que el paciente recibiera su propia respuesta. «Enterado» la cerró y restauró el
  título de la pestaña.

## Despliegue

Desplegada el mismo 24 de septiembre con `infra/azure/redeploy-v7.ps1`: backend `cardio-back:v7`
(revisión `ca-cardio-back--0000007`) y web `cardio-front:v8` (`ca-cardio-front--0000008`); la IA sigue
en `cardio-ia:v4`. No hubo cambios de esquema: las notificaciones nuevas usan la misma tabla. Sin
sesión, las rutas nuevas (`/api/alerts`, `/api/events`, `/api/me/studies`) responden 401 y la prueba de
humo (`infra/azure/humo.ps1`) pasó 8 de 8. El flujo en tiempo real con sesión en Azure no se probó: exige
el segundo factor de una cuenta real. Si no llegara por algún proxy, la web trae las alertas cada 30 s.

APK 1.4.0 (`versionCode` 5, universal, misma firma que la 1.3.0) publicado en GitHub como release
`v1.4.0-movil`; se instala encima de la anterior sin perder la sesión. Ese día se instaló en el teléfono
de Diego con `adb install -r` (de 1.3.0 a 1.4.0) y la app arrancó sin errores; el teléfono pidió volver a
autorizar la depuración USB y hubo que reiniciar adb para que saliera el aviso. Mientras un teléfono siga con la
1.3.0, la app ya no muestra el prediagnóstico (el servidor no lo manda) y dice «Tu estudio está en
proceso», pero no tiene la pantalla de precauciones: ese paciente sólo recibe el aviso normal.

## Límites

- Con la app cerrada, el aviso del teléfono depende de la tarea en segundo plano de Android (cada 15
  minutos como mínimo, a veces horas si el teléfono ahorra batería), porque la app no usa push de
  Firebase. El caso principal, el paciente que acaba de subir su foto, recibe la pantalla completa en
  el momento. Para avisos inmediatos con la app cerrada haría falta Firebase Cloud Messaging.
- La alarma sonora de la web sólo suena si el médico ya interactuó con la página; los navegadores
  bloquean el audio antes.
- Si el backend corre en más de una réplica, los avisos en tiempo real necesitarían un canal compartido
  (Redis o `LISTEN/NOTIFY` de PostgreSQL); la consulta cada 30 s seguiría funcionando.

## Archivos

Backend: `services/risk.ts`, `services/alerts.ts`, `services/events.ts`, `routes/events.ts` (nuevos);
`services/studies.ts`, `services/notify.ts`, `routes/studies.ts`, `routes/me.ts`, `routes/clinical.ts`,
`app.ts`, `types.ts`; pruebas `tests/alertas.test.ts`, `novedades.test.ts`, `patient.test.ts`,
`ronda0923.test.ts`. Web: `components/UrgentAlerts.tsx` y su prueba (nuevos); `api.ts`,
`components/Layout.tsx`, `components/Icon.tsx`, `theme.css`. App: `components/AlertaGrave.tsx`,
`components/EstadoEstudio.tsx`, `screens/alertas.test.tsx` (nuevos); `screens/StudyDetailScreen.tsx`,
`screens/HomeScreen.tsx`, `screens/StudiesScreen.tsx`, `screens/NotificationsScreen.tsx`,
`notifications.ts`, `components/Icon.tsx` y sus pruebas. Contrato: `docs/api/openapi.yaml` 0.7.0.
