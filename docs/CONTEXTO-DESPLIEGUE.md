# Contexto de despliegue — CardioDetect

> **Propósito:** inventario de pendientes y mejoras antes del despliegue de pruebas.
> **Fecha:** 2026-09-06 · **Estado verificado en código**, no de memoria (ver §8 sobre cómo se comprobó).
> Documento de trabajo: se va tachando/actualizando conforme avancemos.

---

## 1. Resumen ejecutivo

**¿Se puede desplegar en unos días?** Sí, pero **sólo como demo controlada con datos sintéticos**.
Hay **5 bloqueantes** (§3) que impiden que las pruebas sean representativas; dos de ellos rompen el
flujo clínico principal.

El hallazgo más importante: **la imagen del ECG que se sube nunca se guarda**. El backend inventa una
URL y sólo reenvía el archivo a la IA. En cuanto un médico intente revisar un estudio recién subido,
verá un hueco en lugar del trazado. El flujo Human-in-the-Loop **no es probable de punta a punta hoy**
salvo con el estudio ya sembrado en la demo.

**Recomendación:** no desplegar con datos de pacientes reales. El sistema no es un dispositivo médico
certificado y hoy no implementa MFA, cifrado de datos sensibles ni auditoría persistente. Para las
pruebas, usar expedientes ficticios y ECG del dataset o propios.

### Semáforo por componente

| Componente | Estado | Listo para probar |
|---|---|---|
| IA (`ai/`) | Pipeline completo, 84 pruebas verdes | 🟡 sí, pero el artefacto del modelo no está en el repo |
| Backend (`web/backend`) | Node/Express, 14 pruebas verdes | 🔴 sin persistencia real ni almacenamiento de imágenes |
| Frontend (`web/frontend`) | Login, panel, pacientes, expediente, estudio/HITL | 🟡 falta UI de recetas y firma |
| Móvil | Prototipo Expo; scaffold Kotlin vacío | 🔴 decidir alcance |
| Infraestructura | Dockerfiles listos; **sin IaC y sin pasos de deploy** | 🔴 |
| Seguridad | Modelo definido y documentado; **no implementado** | 🔴 |

---

## 2. Cómo leer las prioridades

- **P0 — Bloqueante:** hay que resolverlo *antes* de desplegar, o las pruebas no sirven.
- **P1 — Importante:** resolver *durante* la ventana de pruebas; condiciona la validez de lo que se observe.
- **P2 — Mejora:** después; no bloquea.

---

## 3. P0 — Bloqueantes antes de desplegar

### P0-1 · La imagen del ECG no se persiste 🔴
`web/backend/src/routes/studies.ts:30` genera `image_url: /uploads/<uuid>.jpg`, pero **ese archivo
nunca se escribe**: el buffer sólo se reenvía a la IA (`iaClient`) y se descarta. Tampoco existe una
ruta que sirva `/uploads` (`app.ts` sólo sirve `/samples`).

- **Consecuencia:** todo estudio nuevo queda sin trazado visible. El médico no puede validar lo que no
  ve → el flujo HITL, que es el corazón del producto, no se puede probar.
- **Por qué no se detectó:** el estudio sembrado en la demo apunta a `/samples/dataset_MI_ejemplo.jpg`,
  que sí se sirve.
- **Arreglo mínimo (para pruebas):** escribir el archivo en un volumen y servirlo con control de
  acceso. **Arreglo objetivo:** subir a Blob Storage y servir por URL firmada (SAS) de corta duración,
  como ya describe la documentación.

### P0-2 · La persistencia es en memoria 🔴
`web/backend/src/store/memory.ts` es la única implementación. **Todo se pierde al reiniciar** el
proceso: pacientes, estudios, predicciones, validaciones, recetas y bitácora.

- **Consecuencia:** con reinicios de plataforma (o scale-to-zero) los evaluadores perderán su trabajo
  sin aviso. La auditoría —requisito de cumplimiento— tampoco sobrevive.
- **Arreglo:** implementar la capa PostgreSQL detrás de la misma interfaz (el esquema ya está
  congelado en `docs/db/schema.sql`). Si no da tiempo, **decidirlo explícitamente** y avisar a los
  evaluadores de que la sesión es efímera.

### P0-3 · El modelo no está en el repositorio, pero el Dockerfile lo copia 🔴
`ai/Dockerfile` hace `COPY outputs/model/model.pkl outputs/model/baseline.json`, y `ai/outputs/` está
en `.gitignore`. **El build de la imagen de IA falla en un clon limpio o en CI.**

- Artefactos locales: `model.pkl` (1.6 MB) y `baseline.json` (29 KB).
- **Opciones:** (a) versionarlos —son pequeños—; (b) publicarlos como *release asset* y descargarlos
  en el build; (c) montarlos como volumen. Hay que **elegir una y documentarla**.
- Nota: el job `docker-build` del CI sólo construye backend y frontend, por eso no lo detecta.

### P0-4 · No hay pasos de despliegue ni infraestructura como código 🔴
El job `deploy` de `.github/workflows/ci.yml` termina en
`run: echo "TODO: az containerapp up para ia/backend/frontend"`. No existe Terraform ni Bicep.

- **Consecuencia:** hoy el despliegue es 100 % manual y no reproducible.
- **Arreglo mínimo:** desplegar a mano y **documentar los comandos exactos**. Ideal: completar el job
  o añadir IaC.

### P0-5 · Secretos por defecto y CORS abierto 🔴
- `config.ts`: `JWT_SECRET` cae a `"dev-secret-cardiodetect-change-me"` si no se define.
- `IA_SERVICE_KEY` por defecto es **cadena vacía** → el cliente **no envía** `X-Service-Key`, así que
  la IA queda sin autenticación si se expone.
- `app.ts:14`: `app.use(cors())` → **cualquier origen** puede llamar a la API.
- Las credenciales de demo (`diego@cardiodetect.local` / `CardioDetect2026!`, firma `Firma2026!`)
  están en el código y en la documentación.
- **Arreglo:** definir todos los secretos por entorno, restringir CORS al dominio del frontend,
  exigir `IA_SERVICE_KEY` y **cambiar las credenciales de demo** antes de exponer nada.

---

## 4. P1 — Importantes durante las pruebas

| # | Pendiente | Detalle |
|---|---|---|
| P1-1 | **Autenticación real** | Hoy es JWT propio con usuarios sembrados en código. El modelo aprobado (Entra External ID + MFA TOTP, firma TOTP, verificación de cédula) está **documentado pero no implementado**. Para pruebas internas puede bastar, pero no se debe presentar como el modelo final funcionando. |
| P1-2 | **Sin rate limiting ni cabeceras de seguridad** | No hay `helmet` ni limitador. La documentación los menciona como controles; no existen en el código. Login y firma quedan expuestos a fuerza bruta. |
| P1-3 | **Sin HTTPS forzado a nivel de app** | No hay redirección ni HSTS. Depende enteramente de la plataforma. |
| P1-4 | **UI de recetas y firma ausente** | `api.ts` tiene `createPrescription`/`signPrescription`, pero **no hay pantalla**. Si las pruebas incluyen recetas, es un hueco funcional. |
| P1-5 | **Notas clínicas no implementadas** | Documentadas (§7.9.7), sin código. |
| P1-6 | **Cobertura de frontend muy baja** | 3 pruebas, sólo `Login`. Las pantallas críticas (Estudio/HITL) no tienen pruebas. |
| P1-7 | **`.env.example` de la raíz desactualizado** | Habla de Laravel (`APP_KEY`), `IA_SERVICE_URL`, puerto 8001 y `model.onnx`. El backend real usa `IA_URL`, puerto 8000 y `model.pkl`. Confunde a quien despliegue. |
| P1-8 | **R-05 sin cerrar** | El modelo **no se ha validado con fotos reales de celular**. Las métricas (CV 0.949 / holdout 0.978) provienen de un dataset "limpio". Si en las pruebas se suben fotos de móvil, el rendimiento puede caer y hay que interpretarlo con esa advertencia, no como un fallo del despliegue. |
| P1-9 | **Sin observabilidad** | No hay Application Insights ni logging estructurado. Si algo falla en pruebas, no habrá trazas para diagnosticar. |
| P1-10 | **Sin respaldos ni política de retención** | Nada definido para los datos de prueba. |

---

## 5. P2 — Mejoras posteriores

- **Decidir backend definitivo:** Laravel es el objetivo del plan; lo que existe y funciona es Node.
  Si se despliega Node, actualizar la documentación para que no prometa Laravel en producción.
- **Móvil:** el scaffold Kotlin está vacío y sólo hay un prototipo Expo. Decidir si entra en pruebas.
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
- [ ] P0-2 Persistencia PostgreSQL (o decisión explícita de sesión efímera).
- [ ] P0-3 Elegir y documentar la estrategia del artefacto del modelo.
- [ ] P0-5 Secretos por entorno, CORS restringido, `IA_SERVICE_KEY` obligatoria, credenciales de demo cambiadas.
- [ ] Verde local: `docker compose up --build` y flujo completo (login → subir ECG → predicción → validar).

**Despliegue**
- [ ] Crear recursos en Azure (grupo, Container Apps para IA, App Service o Container App para backend, estáticos para frontend, PostgreSQL, Blob, Key Vault).
- [ ] Cargar secretos en Key Vault y enlazarlos por variables de entorno.
- [ ] Desplegar IA → comprobar `GET /health` con `model_loaded: true`.
- [ ] Desplegar backend → comprobar `GET /health` con `ia_connected: true`.
- [ ] Desplegar frontend apuntando al backend (revisar CORS/proxy: en producción no hay proxy de Vite).
- [ ] P0-4 Documentar los comandos exactos usados.

**Tras desplegar**
- [ ] Prueba de humo del flujo HITL completo con un ECG nuevo (no el sembrado).
- [ ] Verificar latencia de inferencia < 5 s (RNF-05) en el tamaño de instancia elegido.
- [ ] Dar de alta usuarios de prueba con credenciales propias.
- [ ] Avisar por escrito a los evaluadores: prototipo académico, datos ficticios, no diagnóstico real.

---

## 7. Decisiones abiertas (a resolver con el equipo)

1. **¿Qué datos se usarán en las pruebas?** Si hubiera cualquier dato real de paciente, cambian por
   completo las exigencias (cifrado, MFA, auditoría, consentimiento). Recomendación: **sólo ficticios**.
2. **¿Backend a desplegar: Node o Laravel?** Afecta al calendario y a la coherencia con la documentación.
3. **¿El alcance de pruebas incluye recetas y firma?** Si sí, P1-4 sube a bloqueante.
4. **¿Entra en pruebas la app móvil?** Si sí, hay que definir qué build se distribuye.
5. **¿Cuántos evaluadores y durante cuánto tiempo?** Determina si P0-2 (persistencia) es negociable.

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

## 9. Referencias

- `docs/SEGURIDAD.md` — modelo de seguridad aprobado (pendiente de implementar).
- `docs/db/schema.sql` — esquema congelado para la persistencia.
- `docs/api/openapi.yaml` · `docs/api/ia-service.md` — contratos.
- `web/CONTEXTO-WEB.md` · `ai/CONTEXTO-IA.md` · `mobile/CONTEXTO-MOVIL.md` — handoffs por componente.
- `docs/proyecto-doc/README.md` — cómo regenerar el documento técnico.
- `Agregar.txt` — notas sueltas del equipo aún no incorporadas.
