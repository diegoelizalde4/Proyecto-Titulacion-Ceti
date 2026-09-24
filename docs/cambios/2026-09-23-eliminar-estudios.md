# 2026-09-23 — Eliminar estudios que no debieron subirse

Pedido de Diego: poder borrar un electrocardiograma cuando alguien usó la cámara para algo indebido.
Decidió que lo pueden hacer el médico con acceso al paciente y el administrador, y que un estudio ya
validado no se borra.

## Qué hace

`DELETE /api/studies/:id` con `{ "reason": ... }`. Los motivos son cuatro: `foto_indebida`,
`no_es_ecg`, `foto_equivocada` y `duplicado`. Sin motivo responde 422.

- El paciente no puede borrar (403), tampoco un médico sin acceso a ese paciente.
- Si el estudio está validado responde 409: la decisión clínica ya es parte del expediente y puede
  tener una receta ligada.
- Se borran el estudio, la predicción, la foto y las imágenes del procesamiento.
- Las recetas y los mensajes que citaban el estudio se conservan, sólo pierden la referencia.
- Se quitan de la campana los avisos que llevaban al estudio («Nuevo estudio de ECG»).
- Si era el último resultado del paciente, el listado vuelve a mostrar el del estudio anterior.
- El paciente recibe el aviso «Se quitó un electrocardiograma», sin enlace, que dice si lo quitó su
  médico o el administrador. La app actual lo muestra con el ícono de campana: no hace falta APK nuevo.
- En la bitácora queda `study_deleted:<motivo>` con el estudio y el paciente.

## Dónde está el botón

- **Médico:** en la pantalla del estudio, al pie de «Decisión clínica», «Eliminar estudio». Aparece
  también cuando la IA no pudo leer la foto, que es lo más probable con una imagen que no es un ECG.
  Pide el motivo y, al terminar, regresa al expediente.
- **Administrador:** pestaña nueva «Estudios» con los estudios sin validar de todos los pacientes
  (`GET /api/admin/studies`, hasta 100). La foto no se muestra en la lista; se abre con «Ver foto».

## Archivos

Backend: `routes/studies.ts`, `routes/admin.ts`, `store/store.ts`, `store/memory.ts`,
`store/postgres.ts`, `types.ts`. Web: `pages/study/DeleteStudyDialog.tsx`, `pages/admin/Studies.tsx`,
`pages/Study.tsx`, `pages/Admin.tsx`, `api.ts`, `components/Icon.tsx`. Contrato: `docs/api/openapi.yaml`.

No hace falta migración: las llaves foráneas ya tenían `ON DELETE CASCADE` (predicción y validación)
y `ON DELETE SET NULL` (recetas y mensajes).

## Pruebas

- `web/backend/tests/eliminarEstudio.test.ts`: 7 casos (borrado completo, aviso al paciente, último
  resultado, mensaje conservado, panel del administrador, validado → 409, permisos y motivo).
- `web/frontend/src/pages/eliminarEstudio.test.tsx`: 5 casos (diálogo con motivo, cancelar, error
  del servidor, validado sin botón, pestaña del administrador).
- Suites completas: backend 201 pasan (2 omitidas), web 59 pasan. `tsc` sin errores en ambos.
- Contra el backend local: un estudio subido quedó `no_procesado`; sin motivo 422, con motivo 204,
  después 404 y ya no aparece en el expediente.

No se probó en el navegador con sesión (falta el paso con autenticador) ni en Azure: no está desplegado.
