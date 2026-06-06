# CardioDetect — Contexto del Proyecto

> Resumen de referencia rápida. El documento formal y completo está en
> [`docs/CardioDetect_Proyecto.md`](docs/CardioDetect_Proyecto.md).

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
| Microservicio de IA | Python (FastAPI + ONNX) | [`ai/`](ai/) | — |
| Backend / API REST | Laravel (PHP) + PostgreSQL | *(pendiente)* | — |
| Plataforma web | React (SPA) | [`web/`](web/) | Médicos |
| App móvil | Kotlin (Android) | [`mobile/`](mobile/) | Pacientes |

Despliegue en **Microsoft Azure**: Container Apps (IA), App Service (Laravel),
PostgreSQL Flexible Server, Blob Storage (imágenes), Key Vault (secretos).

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
