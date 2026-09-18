# 2026-09-18 — Sesión de la web, campana y derivaciones corregidas por el médico

Pedidos de Diego de la noche del 18 de septiembre.

## La web dejaba de mostrar datos a los pocos minutos

La causa: el acceso (`access_token`) dura 15 minutos y la web nunca lo renovaba. Al vencer, cada
petición respondía 401 y las páginas quedaban en blanco, sin mensaje. La app móvil sí renovaba desde
la ronda anterior; la web no.

Se corrigió en `web/frontend/src/api.ts`. Ante un 401, la web canjea el `refresh_token` por una sesión
nueva y repite la petición una vez. Si varias peticiones vencen a la vez (la campana, la página), se
hace una sola renovación. Si ya no se puede renovar, la web regresa al inicio de sesión con el aviso
«Tu sesión terminó» y, al volver a entrar, lleva al médico a la página donde estaba.

El `refresh_token` se guarda en `sessionStorage`: la sesión termina al cerrar el navegador, que es lo
prudente en una computadora de consultorio que usa más de una persona.

Los enlaces firmados de las imágenes duran 10 minutos. La página del estudio los renueva cada 8
minutos para que el zoom y la ventana de derivaciones no pidan una imagen con el enlace vencido.

Se verificó con el backend local y el acceso reducido a 60 segundos (`web-backend-sesion-corta` en
`.claude/launch.json`): pasado el minuto, la web siguió trabajando y el token cambió sin volver a
iniciar sesión. Sin sesión renovable, regresó al inicio de sesión con el aviso.

## Campana del médico

Al abrir una notificación, ésta se quita de la campana. «Limpiar todas» la vacía, y cada una tiene
una × para quitarla sin abrirla. Rutas nuevas: `DELETE /api/notifications/{id}` y
`DELETE /api/notifications`; sólo afectan las del usuario.

## Derivaciones marcadas y distribución corregida

**La IA devuelve dónde cortó.** La respuesta trae `layout`: las cuatro esquinas de la cuadrícula en la
foto y dónde terminan las filas y columnas, como fracción. El backend lo guarda con la predicción.

**Marcar el hallazgo.** Cuando el médico corrige a una categoría que agregaron los médicos, se abre una
ventana con la foto y los 13 recuadros encima (12 derivaciones y la tira de ritmo). El médico marca
dónde vio el hallazgo, en la foto o en la lista. El servidor exige al menos una derivación en ese caso
(422 si no), porque el modelo no conoce esa categoría y el caso debe quedar documentado para
reentrenarlo. Las clases del modelo se siguen corrigiendo sin la ventana. En el estudio validado
aparece «Hallazgo marcado en: …» y los recuadros del médico en verde sobre «Hallazgos marcados».

**Acomodar las derivaciones.** Es opcional. Si los recuadros no coinciden con la foto, el médico entra a
«Ajustar derivaciones a mano y volver a analizar», desde la ventana de marcar o desde el estudio.
Arrastra las cuatro esquinas y las seis líneas de división (también con las flechas del teclado) y pide
«Volver a analizar con esta distribución». El backend manda la misma foto a la IA con esa distribución
(`POST /api/studies/{id}/reanalyze`). La IA no detecta nada: endereza con esas esquinas y corta en esas
líneas. La predicción anterior se reemplaza y queda en la bitácora.

- El estudio ya validado no se reanaliza (409): la decisión se tomó sobre el análisis que había.
- Si la IA rechaza la distribución, se conserva la predicción anterior.
- Las líneas no pueden quedar a menos de 6 % una de otra.

Las líneas se dibujan con la perspectiva de la foto: la web calcula la homografía de las cuatro
esquinas (`src/lib/homography.ts`), así que una división recta en la hoja se ve recta en la foto
inclinada.

**Un detalle de la IA que salió al probar.** En una imagen limpia del dataset, la ruta manual también
enderezaba la foto y le normalizaba el contraste, y eso cambiaba la predicción (MI 0.998 → HB 0.52).
Ahora, si la imagen tiene la rejilla rosa, no se le toca el contraste, y si las esquinas ya coinciden
con el lienzo, no se endereza. Con la distribución detectada devuelta como manual, las tres muestras
dan la misma clase y confianza que la detección automática.

## API

Contrato del backend 0.6.0 y de la IA 1.1.0: `layout` en la predicción y como campo opcional de
`/predict`, `leads` al validar, `POST /studies/{id}/reanalyze`, `DELETE /notifications[/{id}]`.
Columnas nuevas: `predictions.layout` y `validations.leads` (se crean solas al arrancar).

## Pruebas

| Dónde | Qué |
|---|---|
| `ai/tests/test_grid.py` | +7: distribución detectada como manual, dataset intacto, mover una división, distribuciones imposibles |
| `ai/tests/test_serve.py` | +3: `/predict` devuelve y acepta la distribución; 422 si es inválida |
| `web/backend/tests/reanalisis.test.ts` | 7: reanálisis (layout enviado, predicción reemplazada, 422 sin llamar a la IA, se conserva si la IA falla, 409 validado, 403 ajeno) y campana |
| `tests/novedades.test.ts` | categoría agregada exige derivaciones; se guardan sin duplicados |
| `tests/storeContract.test.ts` | layout, leads y limpieza de notificaciones, en memoria y PostgreSQL 16 |
| `web/frontend/src/api.test.ts` | 4: renovación, una sola para varias peticiones, aviso al vencer, el login no renueva |
| `web/frontend/src/pages/study/leads.test.tsx` | 7: homografía, ajuste con teclado, líneas que no se enciman, marcar y acomodar |
| `src/pages/novedades.test.tsx` | campana: abrir quita, «Limpiar todas», ×; categoría nueva abre la ventana |

Regresión completa: IA 127, backend 193 (+2 omitidas que piden la IA), web 54. Las pruebas del almacén
y de las rutas nuevas pasaron también con PostgreSQL 16.

Verificado en el navegador, con la IA local y la foto de pantalla: la ventana dibuja los 13 recuadros
siguiendo la perspectiva; arrastrar mueve líneas y esquinas; «Volver a analizar» respondió con
`quality.grid = manual`; al corregir a una categoría nueva, marcar V1 y V2 dejó el estudio validado con
esas derivaciones y sus recuadros en verde.

## Para desplegar

IA `cardio-ia:v3`, backend `cardio-back:v5`, frontend `cardio-front:v6` (junto con lo pendiente de la
ronda anterior). La app móvil no cambió en esta ronda.
