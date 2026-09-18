# 2026-09-18 — Mensajes entre el paciente y su médico

Canal de texto dentro de la plataforma, con la conversación anclada a lo que se está viendo: un
estudio o una receta.

## Modelo

**Un hilo por paciente**, no uno por pareja paciente-médico. Escriben el paciente y todos los médicos
con acceso a su expediente —el principal y los compartidos—, y cada mensaje queda con el nombre de
quien lo escribió. Encaja con el modelo de pacientes compartidos que ya existía: si el principal está
ausente, otro médico del equipo lee y responde en la misma conversación.

Tabla `messages` (`patient_id`, `sender_id`, `sender_role`, `body`, `study_id`, `prescription_id`,
`created_at`, `read_at`). El anclaje es opcional y se borra a NULL si el estudio desaparece, para que
el mensaje siga siendo parte de la conversación aunque pierda su referencia.

**Los mensajes no se editan ni se borran.** Lo que un médico indica por escrito forma parte de la
comunicación clínica y debe poder reconstruirse tal cual se dijo; el envío queda además en la bitácora.

## Lo que este canal no es, y lo dicen las dos pantallas

- **No es urgencias.** La app avisa: ante dolor en el pecho o falta de aire, llamar al 911.
- **No se receta por aquí.** La web se lo recuerda al médico: un mensaje no lleva firma electrónica ni
  pasa por el cuadro básico, que es lo que la NOM-024-SSA3 exige de una receta.

## API

`GET/POST /api/patients/{id}/messages` y `POST …/messages/read` del lado del médico —con el mismo
`canAccessPatient` que el resto del expediente—, `GET/POST /api/me/messages` y `POST /api/me/messages/read`
del lado del paciente. El contrato pasó a 0.4.0.

El anclaje se comprueba contra el expediente: un `study_id` de otro paciente responde 404. Sin esa
comprobación, el hilo sería una vía para leer datos ajenos.

El backend resuelve los ids antes de responder: cada mensaje llega con `sender_name` y con el
`anchor` ya redactado («ECG del 14 de septiembre»), para que la app no tenga que pedir el estudio
entero sólo para poner un título.

## Interfaz

**Web:** pestaña «Mensajes» del expediente, con selector para anclar el mensaje a un estudio o a una
receta del paciente, acuse de lectura y aviso de que el mensaje no sustituye a la receta. Desde un
estudio, el botón «Explicar al paciente» abre el hilo con ese ECG ya seleccionado. Los mensajes del
paciente llegan a la campana que ya existía.

**App móvil:** pestaña «Mensajes» con punto rojo cuando hay algo sin leer. Desde el detalle de un
estudio o de una receta, «Preguntar a mi médico sobre este estudio / esta receta» abre la conversación
con la referencia puesta.

**Sin WebSockets:** mientras la conversación está abierta se relee cada 20 s, y el contador de sin
leer cada minuto. El backend corre con una réplica en Container Apps; una conexión permanente por
usuario no compensa para un mensaje cada varias horas, y el teléfono gasta menos.

## Pruebas

| Dónde | Qué |
|---|---|
| `web/backend/tests/mensajes.test.ts` | 10: hilo compartido, anclaje cruzado rechazado, acuse por parte, médico sin acceso, paciente compartido |
| `tests/storeContract.test.ts` | orden del hilo y marcado selectivo, contra memoria y PostgreSQL 16 |
| `tests/rbacMedicos.test.ts` | leer y escribir en el hilo entran al recorrido de acceso ajeno |
| `tests/contratoOpenapi.test.ts` | las seis respuestas nuevas cumplen el contrato |
| `web/frontend/src/pages/record/mensajes.test.tsx` | 8 |
| `mobile/expo-app/src/screens/mensajes.test.tsx` | 9 |
| Postman, carpeta «08 Mensajes» | 6 peticiones; en CI se omite la referencia al ECG porque ahí no corre la IA |

Regresión completa: backend 191 (con PostgreSQL 16 y Azurite), BDD 3, web 33, Playwright 2, móvil 47,
Newman 40 peticiones y 57 aserciones contra la IA real (modelo 1.1.0).

Verificado en el navegador: el médico abre «Explicar al paciente» desde un estudio, el ECG llega
preseleccionado y el mensaje aparece en el hilo con su referencia.

## Desplegado el 2026-09-18

`infra/azure/redeploy-v4.ps1`: IA `v2` (modelo 1.1.0), backend `v4`, frontend `v5`. El backend
arrancó contra PostgreSQL —lo que prueba que la tabla `messages` se creó, porque el esquema corre
antes de aceptar tráfico— y las rutas nuevas responden 401 sin sesión. El APK 1.1.0 se instaló como
actualización (`firstInstallTime` del 12 de septiembre, `lastUpdateTime` del 18): los datos de la
app sobrevivieron, incluido el teléfono de confianza.

**Lo que no se probó tocando la app:** el hilo de mensajes en el teléfono. La app se abre y no falla,
pero nadie ha escrito un mensaje desde ella. Y como la versión anterior nunca guardaba sesión, este
primer arranque todavía pide la contraseña una vez; a partir del siguiente ya no.
