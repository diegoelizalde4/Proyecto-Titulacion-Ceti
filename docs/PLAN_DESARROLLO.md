# Plan de Desarrollo — CardioDetect

> Plan **ejecutable** del proyecto: cómo construirlo, en qué orden, quién hace qué, cómo se prueba y cuándo se considera terminado.
> Complementa (no reemplaza) el documento maestro [`CardioDetect_Proyecto.md`](CardioDetect_Proyecto.md), que define el *qué* (alcance, requerimientos RF/RNF, riesgos, cronograma de fases F0–F8).
>
> **Última actualización:** 16 jun 2026 · **Responsable del plan:** Diego Elizalde (PM)

---

## 1. Estado actual (snapshot)

| Componente | Estado | Detalle |
|---|---|---|
| 📄 Documentación maestra | ✅ Hecho | Alcance, RF/RNF, factibilidad, riesgos, metodología. |
| 🎨 Diseños UI (Figma/SVG) | ✅ Hecho | Web (22 pantallas: normal/error/carga/vacío) + móvil (25 pantallas). |
| 🧠 IA — pipeline por capas | 🟡 Parcial | Scripts base vigentes (`ecg_layered_analyzer`, `ecg_physical`, `ecg_inference`, `process_single_ecg`, `build_ecg_dataset`). Falta dataset supervisado consolidado, modelo entrenado, servicio FastAPI y ONNX. |
| ⚙️ Backend (Laravel) | 🔴 No iniciado | Sin proyecto, sin esquema de BD, sin API. |
| 💻 Web (React) | 🔴 No iniciado | Solo diseños. Sin scaffold de proyecto. |
| 📱 Móvil (Kotlin) | 🔴 No iniciado | Solo diseños. Sin scaffold de proyecto. |
| ☁️ Infraestructura (Azure) | 🔴 No iniciado | Sin recursos aprovisionados, sin CI/CD. |

**Conclusión:** los diseños y la base del pipeline están listos. El siguiente paso **no es programar features**, sino **fijar los contratos de integración y el andamiaje** (repos, entornos, esquema de datos, contrato de API y del servicio de IA). Eso es lo que desbloquea el trabajo en paralelo de los 3 integrantes.

---

## 2. Principios del plan

1. **Contratos primero.** Antes de codificar, congelar: (a) el **esquema de BD**, (b) el **contrato de la API REST** (OpenAPI), y (c) el **contrato del microservicio de IA** (`/predict` request/response). Con esos tres documentos, los 3 integrantes pueden trabajar en paralelo contra *mocks*.
2. **Vertical slices sobre capas.** Priorizar un flujo completo de punta a punta lo antes posible (subir ECG → inferir → validar → recetar) aunque sea con datos limitados, en lugar de "terminar" cada capa por separado.
3. **HITL es el corazón.** El flujo de validación médico (autorizar/denegar/corregir) y su trazabilidad (bitácora de auditoría) son requisito, no extra.
4. **Cumplimiento desde el día 1.** NOM-024 (receta estructurada + firma simple), RBAC, cifrado ≥128 bits y HTTPS se diseñan al inicio, no se "parchan" al final.
5. **Cada PR prueba lo suyo.** Nada se integra a `master` sin pruebas y sin pasar CI (ver §8 y §9).

---

## 3. Equipo y asignación principal

| Integrante | Workstream primario | Workstream de apoyo |
|---|---|---|
| **Diego Elizalde** (PM) | Módulo de IA (Python, pipeline, modelo, FastAPI/ONNX) | Coordinación, contrato de IA, documentación académica |
| **Diego Baca** | Backend (Laravel, API, BD) + Seguridad | Infra/Azure, CI/CD, RBAC, cifrado |
| **Roman Cruz** | Frontend Web (React) + Móvil (Kotlin) | Consumo de API, UX a partir de los diseños |

> Cuello de botella conocido: Roman carga 2 frontends. Mitigación: web primero (donde vive el flujo HITL crítico), móvil después; reutilizar design tokens y cliente de API entre ambos.

---

## 4. Workstreams (líneas de trabajo)

### WS-1 · Diseño (✅ base lista, queda mantenimiento)
- Diseños web y móvil completos en SVG/Figma.
- **Pendiente:** prototipo navegable en Figma a partir de los SVG; extraer **design tokens** (colores, tipografía, radios, espaciados) a un archivo compartible (`tokens.json`) para web y móvil; definir set de iconografía final (Lucide / Material Symbols).
- **Entrega:** guía de estilo + tokens versionados.

### WS-2 · Inteligencia Artificial (Python)
1. **Dataset supervisado:** consolidar CSV físico con `build_ecg_dataset.py` sobre el dataset de Khan & Hussain; auditar extracciones fallidas; balance de clases.
2. **Feature engineering:** ~360 features con `neurokit2`; guardar `baseline.json` (media/desv. de clase Normal) para el localizador por z-score.
3. **Entrenamiento y evaluación:** XGBoost baseline → métricas (accuracy, F1 por clase, matriz de confusión, ROC); SHAP para interpretabilidad; CNN 1D opcional si accuracy < umbral.
4. **Servicio de inferencia:** envolver el pipeline en **FastAPI** con endpoint `/predict`; exportar modelo a **ONNX**; Dockerfile.
5. **Contrato de IA:** documentar request/response (ver §6.3).
- **Entrega:** modelo ONNX + `baseline.json` + servicio FastAPI dockerizado + notebooks de EDA/entrenamiento/evaluación.

### WS-3 · Backend / API (Laravel + PostgreSQL)
1. **Esquema de BD** (ver §6.1) + migraciones + seeders (Cuadro Básico de Medicamentos).
2. **Auth:** JWT + RBAC (paciente / médico) — RNF-03.
3. **Endpoints** por dominio: auth, pacientes/expedientes, estudios (upload a Blob), inferencia (orquesta llamada al microservicio de IA), validación HITL, recetas (NOM-024) + firma, bitácora de auditoría.
4. **Integración con IA:** Laravel recibe la imagen, la sube a Blob, llama al servicio FastAPI, persiste predicción + anomalías.
5. **Seguridad:** cifrado ≥128 bits de datos sensibles/recetas, HTTPS, rate limiting, validación OWASP Top 10.
- **Entrega:** API documentada (OpenAPI/Swagger), migraciones, suite de pruebas.

### WS-4 · Web (React SPA)
1. Scaffold (Vite + React + router + state) y **design tokens** del WS-1.
2. Cliente de API (capa tipada) + manejo de estados (los diseños ya cubren normal/carga/error/vacío).
3. Pantallas: login → dashboard/triaje → pacientes → expediente → **estudio + IA (HITL)** → receta → modal de firma.
4. Visor de ECG con resaltado de anomalías (coordenadas que devuelve la IA).
- **Entrega:** SPA conectada a la API real, build de producción.

### WS-5 · Móvil (Kotlin / Android)
1. Scaffold (Jetpack Compose) + tokens compartidos.
2. Auth + perfil; captura/subida de ECG (cámara/galería, JPG/PNG); lista de estudios y estados; recetas (lista + detalle); dietas/recomendaciones.
- **Entrega:** APK instalable conectado a la API.

### WS-6 · Infraestructura / DevOps (Azure)
- Aprovisionar: App Service (Laravel), Container Apps (IA, scale-to-zero), PostgreSQL Flexible Server, Blob Storage, Key Vault, Container Registry.
- IaC (Bicep/Terraform) si el tiempo lo permite; si no, scripts `az cli` documentados.
- **CI/CD** (GitHub Actions): build + test + deploy por componente; secretos en Key Vault.
- Entornos: **local → staging → prod** (ver §7).

### WS-7 · Seguridad y Cumplimiento (transversal)
- RBAC, JWT corto + refresh, cifrado en tránsito (HTTPS) y de campos sensibles (≥128 bits), firma electrónica simple (segunda contraseña), bitácora de auditoría inmutable, NOM-024 en el motor de recetas. Revisión OWASP previa al despliegue.

### WS-8 · Pruebas / QA (transversal) → ver §8.

### WS-9 · Documentación (transversal)
- Diagramas (arquitectura, ERD, casos de uso, secuencia de flujos críticos), manual de usuario (médico/paciente), API Reference, y la **memoria recepcional**.

---

## 5. Roadmap por fases y sprints (Scrum, sprints de 2 semanas)

Se mantiene la numeración de fases del documento maestro (F0–F8) y se le añade detalle de sprint. Las fechas son de referencia y se ajustan en cada *Sprint Planning*.

### 🔧 Fase 0.5 — Cimientos / Sprint 0 (≈ 2 semanas, **AHORA**)
Objetivo: dejar todo listo para programar en paralelo. **No se construyen features todavía.**
- [ ] Repos/carpetas por componente con READMEs y convenciones (ramas, commits, PRs).
- [ ] **Esquema de BD congelado** (§6.1) → migraciones iniciales.
- [ ] **Contrato de API congelado** (OpenAPI, §6.2) → genera *mocks* para web/móvil.
- [ ] **Contrato del servicio de IA congelado** (§6.3).
- [ ] Design tokens extraídos (WS-1).
- [ ] Scaffolds vacíos que compilan: Laravel, React, Android, FastAPI.
- [ ] CI mínimo (lint + test en cada repo) + tablero (GitHub Projects) con el backlog priorizado.
- **Exit criteria:** los 3 integrantes pueden trabajar sin bloquearse mutuamente (contra mocks).

### 🧠 F1+F3 — IA: pipeline → modelo (Diego E., en curso)
- **S1:** dataset supervisado + auditoría de extracción; baseline.json.
- **S2:** features `neurokit2` + entrenamiento XGBoost + métricas/SHAP.
- **S3:** servicio FastAPI `/predict` + export ONNX + Dockerfile; iteración de accuracy.
- **Exit criteria:** `/predict` devuelve clase + confianza por clase + anomalías sobre una imagen real, en < 5 s CPU (RNF-05).

### ⚙️ F2 — Backend y BD (Diego B.)
- **S1:** migraciones + auth JWT + RBAC.
- **S2:** endpoints de pacientes/expedientes/estudios + subida a Blob.
- **S3:** orquestación con IA + persistencia de predicciones + bitácora.
- **Exit criteria:** flujo "subir estudio → guardar → obtener predicción" operativo vía API (con IA real o mock).

### 💻 F4 — Web y flujo HITL (Roman) — *depende de contrato API*
- **S1:** scaffold + auth + dashboard/triaje (datos mock→reales).
- **S2:** pacientes + expediente.
- **S3:** **estudio + IA (HITL)**: visor con anomalías, confianza por clase, autorizar/denegar/corregir.
- **S4:** motor de recetas + modal de firma (NOM-024).
- **Exit criteria:** un médico puede validar un estudio y emitir una receta firmada end-to-end.

### 📱 F5 — Móvil (Roman) — *reutiliza cliente API de web*
- **S1:** auth + perfil + captura/subida de ECG.
- **S2:** lista de estudios/estados + recetas (lista/detalle) + dietas.
- **Exit criteria:** un paciente sube un ECG y recibe/lee su receta desde el APK.

### 🔗 F6 — Integración E2E + recetas (todos)
- Integrar los 4 componentes contra la API real; pruebas de integración del flujo completo paciente↔IA↔médico↔receta.

### ☁️ F7 — Despliegue y seguridad (Diego B. + Diego E.)
- Provisión Azure, CI/CD completo, secretos en Key Vault, endurecimiento OWASP, pruebas de carga ligeras.

### ✅ F8 — Pruebas integrales, documentación y titulación (todos)
- Suite E2E + UAT, manuales, diagramas finales, memoria recepcional y presentación.

> **Ruta crítica:** Sprint 0 (contratos) → IA `/predict` + Backend API → Web HITL → Integración E2E → Despliegue. El móvil corre en paralelo a la web una vez que el contrato de API está estable.

---

## 6. Contratos de integración (definir en Sprint 0)

### 6.1 Esquema de base de datos (borrador a refinar)
Entidades núcleo (PostgreSQL):
- `users` (id, rol, email, password_hash, **signature_password_hash** para firma, …)
- `doctors` / `patients` (perfil 1-1 con users; `patients.doctor_id` para RBAC).
- `studies` (id, patient_id, image_blob_url, estado, created_at).
- `predictions` (id, study_id, clase, confianzas_json, anomalies_json, model_version).
- `validations` (id, study_id, doctor_id, accion[autorizar/denegar/corregir], clase_final, timestamp) → alimenta bitácora.
- `prescriptions` (id, study_id?/patient_id, doctor_id, fecha, firmada_at) + `prescription_items` (medicamento_clave, dosis, frecuencia, via, duracion).
- `medications_catalog` (Cuadro Básico oficial, solo lectura).
- `audit_log` (actor, accion, entidad, timestamp, ip) — inmutable.
- **Acción:** producir el **ERD** y las migraciones iniciales.

### 6.2 Contrato de API REST (OpenAPI)
Definir en `docs/api/openapi.yaml`. Endpoints mínimos:
- `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`
- `GET /patients`, `GET /patients/{id}` (RBAC)
- `POST /studies` (multipart imagen), `GET /studies/{id}` (incluye predicción + anomalías)
- `POST /studies/{id}/validate` (HITL)
- `GET /medications` (catálogo), `POST /prescriptions` (estructurada) , `POST /prescriptions/{id}/sign`
- `GET /patients/{id}/prescriptions`
- **Acción:** congelar OpenAPI → generar mocks (Prism/MSW) para frontends.

### 6.3 Contrato del microservicio de IA
`POST /predict` (multipart: imagen) → 
```json
{
  "model_version": "1.0.0",
  "predicted_class": "MI",
  "confidence": { "MI": 0.88, "HB": 0.07, "PMI": 0.04, "Normal": 0.01 },
  "anomalies": [
    { "lead": "V1", "label": "Elevación ST", "bbox": [x, y, w, h] }
  ],
  "calibration": { "mm_per_s": 25, "mm_per_mV": 10, "ok": true },
  "processing_ms": 1840
}
```
+ respuesta de error cuando no se detecta señal (mapea al diseño `12-estudio-ia-error`).

---

## 7. Entornos

| Entorno | Uso | Notas |
|---|---|---|
| **Local** | Desarrollo diario | Docker Compose: Postgres + Laravel + FastAPI; web/móvil contra API local o mock. |
| **Staging** | Integración / pruebas | Azure, datos de prueba; espejo de prod; donde corre la suite E2E. |
| **Producción** | Demo / titulación | Azure endurecido; secretos en Key Vault; datos de ejemplo (no pacientes reales). |

---

## 8. Estrategia de pruebas (QA)

| Nivel | Qué | Componente | Herramienta sugerida | Responsable |
|---|---|---|---|---|
| **Unitarias** | Lógica aislada (servicios, utilidades, validadores) | Todos | PHPUnit (Laravel), Vitest/Jest (React), JUnit (Kotlin), pytest (IA) | Cada autor |
| **Modelo (ML)** | Accuracy, F1 por clase, matriz de confusión, no-regresión del modelo | IA | pytest + métricas guardadas por versión | Diego E. |
| **Integración** | API ↔ BD ↔ IA ↔ Blob | Backend | PHPUnit feature tests + servicio IA en contenedor | Diego B. |
| **Contrato** | Que front y back respeten OpenAPI/contrato IA | Web/Móvil/IA | Validación contra OpenAPI / Pact | Roman + Diego B. |
| **E2E** | Flujos completos (subir→inferir→validar→recetar) | Sistema | Playwright (web), Espresso (móvil) | Roman |
| **Seguridad** | RBAC, authz, OWASP Top 10, cifrado, fugas | Transversal | Revisión manual + OWASP ZAP | Diego B. |
| **Rendimiento** | Inferencia < 5 s CPU (RNF-05); carga ligera de API | IA/Backend | k6 / locust | Diego E./B. |
| **UAT / Aceptación** | Validación de RF con asesor clínico | Sistema | Checklist de RF | Equipo |

**Metas mínimas:** cobertura unitaria razonable en lógica crítica (no perseguir 100%), 0 fallos en CI para mergear, accuracy del modelo documentada por versión, y un *happy path* E2E verde antes de cada demo.

---

## 9. Flujo de trabajo y Definition of Done

**Git:** rama por feature → PR → CI verde → 1 revisión → merge a `master`. Commits descriptivos (convención ya usada en el repo). Nada se programa sin issue/tarea en el tablero.

**Definition of Ready (para tomar una tarea):** contrato/diseño disponible, criterios de aceptación claros, dependencias desbloqueadas.

**Definition of Done (para cerrarla):**
- [ ] Cumple los criterios de aceptación / RF asociado.
- [ ] Pruebas correspondientes escritas y en verde (CI).
- [ ] Respeta los contratos (API/IA/BD) y los diseños (incluyendo estados error/carga/vacío).
- [ ] Sin secretos en el código; cumple seguridad aplicable (RBAC/cifrado).
- [ ] Documentación tocada actualizada (README/OpenAPI/manual).
- [ ] Revisado y mergeado; tarea cerrada en el tablero.

---

## 10. Gestión de riesgos (operativa)

Los riesgos formales (R-01…R-10) están en el documento maestro. Acciones operativas vivas en este plan:
- **R-02 (accuracy):** definir umbral mínimo y *gate* en Sprint de modelo; SHAP para refinar features.
- **R-05 (imágenes reales):** probar el pipeline con fotos del equipo lo antes posible, no solo con el dataset.
- **R-03 (costo Azure):** Container Apps con scale-to-zero; alerta de presupuesto.
- **R-06 (seguridad APIs):** revisión OWASP como gate previo a F7.
- **Cuello de botella Roman (2 frontends):** secuenciar web→móvil y reutilizar tokens + cliente API.

---

## 11. Checklist "antes de programar" (Sprint 0)

- [ ] ERD + migraciones iniciales aprobadas por el equipo.
- [ ] `openapi.yaml` congelado y mocks generados.
- [ ] Contrato `/predict` de IA acordado.
- [ ] Design tokens (`tokens.json`) extraídos de los diseños.
- [ ] Scaffolds que compilan en los 4 repos + CI mínimo.
- [ ] Tablero con backlog priorizado y Sprint 1 planificado.
- [ ] Convenciones de Git, entornos (.env de ejemplo) y secretos definidos.

---

### Anexo — Trazabilidad rápida RF ↔ workstream
- RF-M01..M05 → WS-5 (móvil) + WS-3 (auth/recetas).
- RF-W01..W05 → WS-4 (web) + WS-3 (auth/HITL/recetas).
- RF-B01..B03 → WS-2 (IA) + WS-3 (API/orquestación).
- RNF-01..05 → WS-3/WS-6/WS-7 (stack, seguridad, infra, rendimiento).
