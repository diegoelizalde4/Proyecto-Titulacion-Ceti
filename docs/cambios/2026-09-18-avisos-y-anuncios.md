# 2026-09-18 — Avisos al paciente, transferencias, anuncios y arreglos de la app

Pedidos de Diego de la tarde del 18 de septiembre, después de probar la app en su teléfono.

## App móvil

**Teclado en Mensajes.** Al escribir, el teclado tapaba el campo. Desde Android 15/16 las apps se
dibujan de borde a borde y el sistema ya no encoge la ventana cuando sale el teclado;
`KeyboardAvoidingView` en Android no lo compensaba. Se agregó `src/useKeyboardOverlap.ts`, que mide
dónde termina la pantalla y dónde empieza el teclado y la sube exactamente esa diferencia. Si en otro
teléfono la ventana sí se encoge, la medida da cero y no se sube dos veces. Se usa en Mensajes y en
el perfil.

**Datos editables.** El paciente ya puede cambiar su teléfono, su contacto de emergencia (nombre,
parentesco y teléfono) y sus alergias desde «Perfil → Editar mis datos» (`PUT /api/me/profile`).
Nombre, fecha de nacimiento y antecedentes los sigue manteniendo el médico: el servidor rechaza
cualquier otro campo. Un cambio de alergias le llega al médico como aviso, porque cambia lo que se
le puede recetar.

**Alarma sin permiso.** Cuando el reloj no se abría, la app mostraba un error. Ahora abre el panel
de CardioDetect en los ajustes del teléfono y deja en la pantalla la indicación de qué activar.
Si ni los ajustes se pueden abrir, explica ahí mismo cómo crear la alarma a mano.

**Avisos en el teléfono.** El paciente recibe una notificación del sistema cuando su médico valida
su ECG, firma una receta, le agenda o cancela una cita, le escribe, lo transfiere a otro médico o el
administrador publica un anuncio. En Inicio hay una campana con contador y una lista de avisos;
tocar uno lleva a lo que avisa (el estudio, la receta, las citas, el anuncio).

El texto del aviso no incluye diagnósticos: se ve en la pantalla bloqueada.

Cómo llegan: con la app abierta se revisa cada minuto; con la app cerrada, Android corre una tarea en
segundo plano (`expo-background-task`, mínimo cada 15 minutos; el sistema decide el momento). No se
usó push por Firebase porque exige crear un proyecto en Google y subir sus credenciales; el costo de
no usarlo es que, con la app cerrada, un aviso puede tardar de 15 minutos a un par de horas si el
teléfono está ahorrando batería. La tarea en segundo plano pide su acceso sin renovar la sesión
guardada: siete días sin abrir la app siguen pidiendo la contraseña, y desde ahí dejan de llegar
avisos.

## Web

**Cancelar una cita** ya no usa el cuadro del navegador. Se agregó `components/Feedback.tsx`: un
diálogo de la plataforma (foco inicial en «No, mantenerla», botón rojo para la acción) y avisos en la
esquina que se cierran solos. Antes, si el servidor fallaba al cancelar, el error se perdía; ahora se
muestra. Los dos `window.confirm` del panel de administración pasaron al mismo diálogo.

**Contraseñas en el panel de administración.** Los campos de contraseña de acceso y de firma tienen
el botón para ver lo que se escribe y se piden dos veces, al dar de alta un médico y al cambiarlas.
Si la confirmación no coincide no se envía nada al servidor, y las confirmaciones no viajan.

**Transferir al paciente.** En el expediente, el médico titular ve «Transferir paciente». Elige a un
médico registrado y activo (`GET /api/doctors/directory`), puede escribir el motivo y decide si
conserva acceso compartido (marcado por defecto). Un médico con acceso compartido no ve el botón y
el servidor le responde 403. El nuevo titular recibe el aviso en su campana y el paciente en su app.
La transferencia masiva del administrador usa la misma función y avisa igual.

**Anuncios.** Nueva pestaña «Anuncios» en el panel de administración. Tres tipos: mantenimiento,
aviso y promoción; audiencia: todos, sólo médicos o sólo pacientes. El resumen (200 caracteres) es lo
que se ve en la notificación. Con «mensaje extendido» se agregan texto largo, hasta 4 fotos y hasta
5 enlaces, con vista previa en vivo. Publicar pide confirmación porque no se puede retirar.

Los mantenimientos con fecha de fin se muestran como franja en la web del médico y en Inicio de la
app hasta que terminan.

El texto se guarda y se muestra como texto plano; los enlaces sólo pueden ser `http(s)` (un
`javascript:` responde 422) y las imágenes se validan por contenido y se sirven con enlace firmado.

## IA

La foto de pantalla que se veía desplazada llevó a rehacer la capa 2. Detalle en
[`2026-09-18-cuadricula-del-ecg.md`](2026-09-18-cuadricula-del-ecg.md).

## API

Contrato 0.5.0: `PUT /me/profile`, `GET /doctors/directory`, `POST /patients/{id}/transfer`,
`GET/POST /admin/announcements`, `POST /admin/announcements/images`, `GET /announcements/current`,
`GET /announcements/{id}` y la imagen firmada. Tabla nueva `announcements` (se crea sola al arrancar).
Tipos de notificación nuevos: `study_validated`, `prescription_signed`, `appointment_created`,
`appointment_cancelled`, `doctor_changed`, `patient_transferred`, `patient_updated`, `announcement`.

## Pruebas

| Dónde | Qué |
|---|---|
| `web/backend/tests/avisos.test.ts` | 17: perfil del paciente, avisos al teléfono, transferencia, anuncios |
| `tests/storeContract.test.ts` | anuncios y destinatarios, contra memoria y PostgreSQL 16 |
| `web/frontend/src/pages/ronda0918.test.tsx` | 8: diálogo de cancelar, transferencia, anuncios, cuadrícula |
| `web/frontend/src/pages/novedades.test.tsx` | confirmación y ojito de contraseñas |
| `mobile/expo-app/src/notifications.test.ts` | 12: avisos una sola vez, resumen, destinos, sesión no renovada |
| `mobile/expo-app/src/screens/ronda0918.test.tsx` | 5: perfil, avisos, anuncio, teclado |
| `mobile/expo-app/src/screens/screens.test.tsx` | alarma: abre ajustes en vez del error |

Regresión completa: IA 117, backend 183 (+2 omitidas que piden la IA), web 41, app 65, contrato
OpenAPI 18. Las rutas de avisos, mensajes y administración pasaron también con PostgreSQL 16 como
almacén.

Verificado en el navegador con el backend local: el estudio de la foto de pantalla muestra
«Cuadrícula ubicada» con el marco en su sitio; cancelar una cita abre el diálogo propio, tacha la
cita y muestra el aviso; el alta de médico muestra los cuatro campos de contraseña con su botón.

## Sin probar

- Nada de la app se probó en el teléfono. Las notificaciones del sistema y la tarea en segundo plano
  sólo corren en un APK: las pruebas usan módulos simulados.
- `expo-notifications` y `expo-background-task` son módulos nativos: el APK 1.2.0 (versionCode 3)
  exige `prebuild --clean`.

## Para desplegar

1. IA `cardio-ia:v3` (capa 2 nueva), backend `cardio-back:v5`, frontend `cardio-front:v6`.
2. APK 1.2.0 con `prebuild --clean` e instalarlo como actualización (misma firma).
3. En el teléfono: aceptar el permiso de notificaciones la primera vez que se abra la app.
