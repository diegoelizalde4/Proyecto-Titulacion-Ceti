# 2026-09-21 — Corrección de los dos defectos abiertos

Los dos defectos que el Documento de Pruebas dejó documentados sin corregir.

## 1. La llamada a la IA no tenía tiempo límite

**Síntoma.** Si el servicio de IA se quedaba sin responder, `POST /api/studies` esperaba
indefinidamente y el médico veía la pantalla cargando sin fin.

**Causa.** `web/backend/src/services/iaClient.ts` llamaba a `fetch` sin `signal`.

**Corrección.**
- `config.iaTimeoutMs` (variable `IA_TIMEOUT_MS`, 20 000 ms por omisión). El análisis tarda
  menos de 1 s; 20 s dan margen a fotos grandes y al primer arranque del contenedor.
- `predictEcg` usa un solo `AbortSignal.timeout` para la conexión y la lectura de la respuesta.
  Al vencer devuelve `{ status: 504, error: "ia_timeout" }`; la ruta ya marcaba el estudio como
  `no_procesado` y registra `ia_error:ia_timeout` en la bitácora. La foto queda guardada.
- `iaHealth` (el `/health` del backend) espera como máximo 3 s.

**Prueba.** `tests/iaIntegracion.test.ts` › «corta la espera y marca el estudio como no
procesado» dejó de ser `it.fails`: con un servidor que acepta la conexión y nunca responde y un
plazo de 1 s, la subida responde 201 con `no_procesado` en menos de 5 s.

## 2. Encabezado `X-Powered-By: Express`

**Síntoma.** Cada respuesta anunciaba la tecnología del servidor (HU-07 de la prueba de humo).

**Corrección.** `app.disable("x-powered-by")` en `web/backend/src/app.ts`.

**Prueba.** `tests/encabezados.test.ts` comprueba que `/health` no envía el encabezado.

## Resultado

Backend: 196 pruebas, 194 aprobadas y 2 omitidas (necesitan la IA real); `npm run build` correcto.

**Pendiente:** redesplegar el backend en Azure (`cardio-back:v6`) para que las correcciones
lleguen a producción y volver a correr `infra/azure/humo.ps1`.
