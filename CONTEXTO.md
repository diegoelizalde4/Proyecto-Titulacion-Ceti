# CardioDetect — Contexto del Proyecto

> Resumen de referencia rápida. El documento formal y completo está en
> [`docs/CardioDetect_Proyecto.md`](docs/CardioDetect_Proyecto.md).
>
> **Para continuar el trabajo** (despliegue en Azure, funciones implementadas, pendientes):
> [`docs/CONTEXTO-SESION.md`](docs/CONTEXTO-SESION.md).

## ¿Qué es?

Plataforma integral de **soporte clínico cardiológico** que clasifica enfermedades
cardíacas a partir de **fotografías de electrocardiogramas (ECG) impresos en papel**,
bajo el paradigma ético **Human-in-the-Loop (HITL)**: la IA emite un prediagnóstico y el
**médico** autoriza, deniega o corrige la decisión final.

Proyecto de titulación — Ingeniería en Desarrollo de Software (Guadalajara, México).

## Equipo

| Integrante | Rol |
|---|---|
| Diego Alejandro Elizalde Ortiz | Project Manager + Módulo de IA (Python) |
| Diego Baca Bravo | Backend (Laravel) + Seguridad |
| Roman Armando Cruz Melendrez | Frontend (Web React + Móvil Kotlin) |

## Arquitectura (4 componentes)

| Componente | Tecnología | Carpeta | Usuario |
|---|---|---|---|
| Microservicio de IA | Python (FastAPI + XGBoost) | [`ai/`](ai/) | — |
| Backend / API REST | Node/Express/TypeScript + PostgreSQL | [`web/backend/`](web/backend/) | — |
| Plataforma web | React + Vite (SPA) | [`web/frontend/`](web/frontend/) | Médicos |
| App móvil | React Native / Expo (Android) | [`mobile/expo-app/`](mobile/expo-app/) | Pacientes |

Desplegado en **Microsoft Azure** (Mexico Central): Container Apps (IA interna, backend y web),
PostgreSQL Flexible Server, Blob Storage (fotos de ECG con retención de 90 días y expedientes) y
Container Registry. Detalle en [`docs/CONTEXTO-SESION.md`](docs/CONTEXTO-SESION.md).

## Núcleo de IA (pipeline por capas)

1. **Detección estructural** — cuadriculado, 12 derivaciones (I, II, III, aVR…V6 + ritmo).
2. **Calibración física** — pulso estándar (10 mm × 5 mm = 1 mV × 200 ms) → convierte
   píxeles a **milivoltios y segundos**.
3. **Representación 1D** — cada derivación → serie de 500 muestras → matriz 13 × 500.
4. **Feature engineering clínico** — ~360 features con `neurokit2` (FC, PR, QRS, QT, ST…).
5. **Clasificador** — **XGBoost** (+ CNN 1D opcional). 4 clases:
   - **MI** — Infarto de Miocardio
   - **HB** — Latidos Anormales (Abnormal Heartbeat)
   - **PMI** — Historial de Infarto (Post-MI)
   - **Normal**
6. **Localizador de anomalías** — z-score vs. población Normal; resalta `|z| ≥ 2`.

**Dataset:** *ECG Images Dataset of Cardiac Patients* (Khan & Hussain, 2021, Mendeley).
Layout fijo 3×4 + ritmo; estándar 25 mm/s y 10 mm/mV.

## Restricciones clave

- Solo **Android** (no iOS); panel médico solo **web**.
- Solo imágenes **JPG/PNG** (no DICOM/HL7/XML).
- **No** es dispositivo médico certificado (COFEPRIS/FDA) — uso académico bajo HITL.
- Recetas en cumplimiento **NOM-024-SSA3-2010** (firma electrónica simple, catálogos
  oficiales, cifrado ≥ 128 bits).

## Seguridad (definida 2026-09-01)

Grado objetivo: **Reforzado (orientado a NOM-024)**. Detalle y guía de configuración en
[`docs/SEGURIDAD.md`](docs/SEGURIDAD.md).

- **Login (médico y paciente):** modelo **híbrido** — identidad en **Azure Entra External ID**
  con **MFA obligatoria por TOTP** (Google/MS Authenticator). El backend **valida** el JWT (no lo emite).
- **Firma de recetas:** **TOTP de firma dedicado** e independiente del login; el médico
  **re-ingresa el código** (step-up). Firma ligada a médico + cédula + hash de receta + timestamp
  (no repudio) en bitácora inmutable.
- **Cédula profesional:** **verificación manual por administrador** (nuevo rol `admin`); sin cédula
  verificada no se puede firmar.
- **Transversal:** TLS 1.2+, cifrado de datos sensibles ≥128 bits en **Key Vault**, RBAC estricto,
  `audit_log` append-only, rate limiting, OWASP Top 10, IA en red interna.
- **Nota:** *Google Authenticator no tiene API* — es TOTP (RFC 6238); solo se configura Azure Entra
  (login) y una librería TOTP en el backend (firma). Cambios de contrato pendientes en `SEGURIDAD.md §6`.

## Documentos entregables recientes

- [`docs/prospectiva/`](docs/prospectiva/) — presentación (ODP) de análisis prospectivo de IA-ECG.
- [`docs/proyecto-doc/`](docs/proyecto-doc/) — documento técnico (DOCX): enmaquetado, ingeniería,
  arquitectura, tecnologías, base de datos, API y backend, con diagramas.
- [`docs/SEGURIDAD.md`](docs/SEGURIDAD.md) — modelo de seguridad y guía de configuración del autenticador.
