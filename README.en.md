<p align="center">
  <img src="shared/brand/logo-horizontal.svg" alt="CardioDetect" width="320">
</p>

<p align="center">
  Electrocardiogram classification from a photo of the printed paper,<br>
  with the final decision always in the physician's hands (<i>Human-in-the-Loop</i>).
</p>

<p align="center">
  <a href="README.md">Español</a> · <b>English</b>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white">
  <img alt="XGBoost" src="https://img.shields.io/badge/XGBoost-FastAPI-009688?logo=fastapi&logoColor=white">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-Node%20%7C%20React-3178C6?logo=typescript&logoColor=white">
  <img alt="React Native" src="https://img.shields.io/badge/React%20Native-Expo%2057-000020?logo=expo&logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white">
  <img alt="Azure" src="https://img.shields.io/badge/Azure-Container%20Apps-0078D4?logo=microsoftazure&logoColor=white">
  <img alt="CI" src="https://github.com/diegoelizalde4/Proyecto-Titulacion-Ceti/actions/workflows/ci.yml/badge.svg">
</p>

---

## Overview

Many clinics still print ECGs on paper and never digitize them. CardioDetect takes a photo of
that sheet, rebuilds the 12 leads as a signal in millivolts and seconds, and an XGBoost model
proposes one of four diagnoses. The physician sees the proposal and the segments behind it, then
approves, rejects or corrects it. Only after that does the patient get the result.

The system has four parts running in production on Microsoft Azure:

| Part | Users | Technology |
|---|---|---|
| AI microservice | internal | Python, OpenCV, NeuroKit2, XGBoost, FastAPI |
| REST API | web and mobile clients | Node.js, Express, TypeScript, PostgreSQL, Blob Storage |
| Clinical web dashboard | physicians and admin | React, Vite, TypeScript |
| Mobile app | patients | React Native, Expo (Android) |

This is my capstone project for the Software Development Engineering degree (CETI, Guadalajara,
Mexico, 2026). I was the Project Manager and owned the AI module.

The UI is in Spanish, since it targets Mexican clinics.

## Screenshots

<table>
  <tr>
    <td width="68%"><img src="docs/proyecto-doc/assets/png/man-web-estudio.png" alt="ECG study in the web dashboard"></td>
    <td width="32%"><img src="docs/proyecto-doc/assets/png/man-mob-inicio.png" alt="Patient app home screen"></td>
  </tr>
  <tr>
    <td>Web dashboard: AI pre-diagnosis, findings marked on the photo, and the physician's decision.</td>
    <td>Patient app: scanning the ECG with the camera.</td>
  </tr>
</table>

<table>
  <tr>
    <td><img src="docs/proyecto-doc/assets/png/ia-capas.jpg" alt="Grid, row and lead detection"></td>
    <td><img src="docs/proyecto-doc/assets/png/ia-mi-overlay.jpg" alt="Abnormal segments highlighted"></td>
  </tr>
  <tr>
    <td>Detection of the grid, the rows and the 12 leads.</td>
    <td>Out-of-range segments highlighted for the physician.</td>
  </tr>
</table>

## Features

**Physician (web).** The dashboard is a risk queue: unvalidated studies, likely infarctions and
out-of-range rate or QTc first, next to today's appointments, unread messages and draft
prescriptions. Registers patients and hands them an activation code. Uploads or receives ECGs,
reviews the pre-diagnosis with per-class probabilities and the trace measurements (rate, PR, QRS,
QT/QTc and axes), and decides. If the AI misplaced the leads, the physician can adjust them by
hand and request a new analysis; if the photo should never have been uploaded, the study can be
deleted. Keeps a medical record with notes and files, an appointment calendar and schedule,
prescriptions with electronic signature, and a message inbox with patients. Patients can be shared
with or transferred to another physician.

**Patient (Android).** Activates the account with the code, scans the ECG with the camera (ML Kit
crops the sheet), checks validated studies, prescriptions and appointments, and gets notifications.

**Administrator.** Verifies physicians' professional licenses, manages the diagnosis category
catalog, publishes announcements, deletes improper studies and reviews an analytics dashboard.

**Security.** Two-factor authentication with TOTP (RFC 6238, works with Google Authenticator)
implemented in the backend; secrets encrypted with AES-GCM; short-lived JWTs with refresh;
role-based access control; audit log; rate limiting on login attempts; the AI service is only
reachable from Azure's internal network. The design follows the Mexican health-records standard
NOM-024-SSA3-2012.

## Architecture

```mermaid
flowchart LR
    P["Mobile app<br/>React Native · Expo"] -->|HTTPS| B
    M["Web dashboard<br/>React · nginx"] -->|HTTPS /api| B
    B["REST API<br/>Node · Express · TS"] -->|internal HTTP| IA["AI service<br/>FastAPI · XGBoost"]
    B --> DB[("PostgreSQL<br/>Flexible Server")]
    B --> BL[("Blob Storage<br/>ECG photos · records")]
    subgraph Azure Container Apps
        M
        B
        IA
    end
```

The client–API contract is frozen in [`docs/api/openapi.yaml`](docs/api/openapi.yaml) and checked
by contract tests. Images are built with Docker and pushed to Azure Container Registry; the
deployment scripts live in [`infra/azure/`](infra/azure/).

## The AI module

The main challenge was that the dataset is made of images, not signals. The signal has to be
recovered from the photo before anything can be classified. Since model 1.2.0 the photo is read
guided by the millimeter paper ([`ai/ecg_photo.py`](ai/ecg_photo.py)):

1. **Grid.** Looks for the paper grid block by block. No grid means no reading: a face, a
   screenshot or a text document is rejected instead of producing a diagnosis.
2. **Rows and layout.** Tracks each trace row with dynamic programming and recognizes the layout
   from the number of rows: 3×4 with 0 to 3 rhythm strips or 6×2 with 0 to 2. With 6 rows it tells
   3×4 + 3 rhythm strips from 6×2 by the marks the device prints where the lead changes.
3. **Physical calibration.** Time comes from the grid and the row length (10 s); voltage comes from
   the 1 mV calibration pulse, which may be 10, 5, 20 or 2.5 mm tall depending on the device.
4. **Measurements.** Ventricular rate, PR, QRS, QT/QTc (Bazett, Hodges and Fridericia) and P/QRS/T
   axes, like the header the electrocardiograph prints ([`ecg_measure.py`](ai/ecg_measure.py)).
5. **Features.** Extracts 299 morphological and clinical features per lead with NeuroKit2 and
   SciPy: heart rate, intervals, amplitudes, ST deviation ([`build_features.py`](ai/build_features.py)).
6. **Classification.** XGBoost with balanced class weights to favor sensitivity
   ([`train_model.py`](ai/train_model.py)). Four classes: acute myocardial infarction (MI),
   abnormal heartbeat (HB), history of infarction (PMI) and normal.
7. **Explanation.** Compares each lead against the normal population and flags segments with
   |z| ≥ 3; those are the boxes the physician sees.

The model was trained on the dataset as read by that same reader
([`build_photo_dataset.py`](ai/build_photo_dataset.py)), so it sees at training time what it sees
in production. Up to version 1.1.0 the reading was a layered pipeline that split the sheet into
fixed boxes ([`ai/ecg_layered_analyzer.py`](ai/ecg_layered_analyzer.py)); it stays in the
repository for reference.

### Results (model 1.2.0)

Dataset: *ECG Images Dataset of Cardiac Patients* (Khan and Hussain, 2021): 927 images that are
490 distinct electrocardiograms, because the dataset repeats files (acute infarctions are 30 files
copied up to eight times). The numbers count each electrocardiogram only once:

| Metric | Value |
|---|---|
| Accuracy, 5 × 5 cross-validation | 0.903 ± 0.019 |
| Macro F1 | 0.85 |
| ROC-AUC (one-vs-rest) | 0.987 |
| Sensitivity for acute infarction (MI) | 0.60 (95 % CI: 0.41 to 0.77) |

Until September 24 this README reported 0.968 accuracy and 1.00 MI sensitivity. Those numbers came
from a per-image split that put copies of the test images in the training set; I found it on
September 27 with [`ai/evaluate_model.py`](ai/evaluate_model.py). MI sensitivity is the model's weak
point, which is why the physician's validation is mandatory.

Of the 20 real photos uploaded from the app, the 2 that were not electrocardiograms were rejected
and 14 of the 18 sheets were read in their correct layout, a folded sheet included. Against the
measurements printed by the electrocardiograph, heart rate is within about 3 bpm, QRS within about
10 ms, and QT comes out 10 to 50 ms short. Details (Spanish) in
[`docs/cambios/2026-09-23-lector-de-fotos-y-mediciones.md`](docs/cambios/2026-09-23-lector-de-fotos-y-mediciones.md).

Two findings that matter as much as the numbers:

- **Signal validity.** Control experiments showed the model is not learning a shortcut from the
  calibration (calibration features alone stay near chance, 0.33) and that morphology alone
  performs as well as the full model (0.906 vs 0.903, without copies). There is real diagnostic
  signal.
- **Train/serve skew.** The June model was receiving, in production, features computed by newer
  code than the one it was trained with, and its real accuracy had fallen to 0.81. I caught it
  with [`compare_features.py`](ai/compare_features.py) and retrained version 1.1.0. Version 1.2.0
  was trained with the same reader used in production.

The full analysis, including a comparison against five other algorithms, is in the notebook
[`ai/notebooks/CardioDetect_Modelo_IA.ipynb`](ai/notebooks/) and in
[`docs/ia/CardioDetect_Modelo_IA.pdf`](docs/ia/CardioDetect_Modelo_IA.pdf) (Spanish, model 1.1.0).

**Limitations.** The dataset comes from a single hospital and a single print layout. In dim photos
the reader sometimes loses a row and asks for a new photo. External validation (for example,
PTB-XL) is still pending.

## Quality

- 512 automated tests (October 5, 2026): 150 pytest for the AI, 222 Vitest for the backend, 69
  Vitest and Testing Library for the web and 71 Jest for the mobile app. On top of that, Cucumber
  (BDD) scenarios against PostgreSQL 16 and Azurite and Playwright end-to-end.
- A bench of synthetic photographed sheets with known answers to measure the photo reader
  ([`ai/validate_photo_reader.py`](ai/validate_photo_reader.py)).
- A Postman collection run with Newman in CI against the live API.
- Per-component coverage floors and contract tests against the OpenAPI spec.
- GitHub Actions with 8 jobs, including the Docker image builds
  ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)).

## Repository layout

```
├── ai/                  AI service: pipeline, training, FastAPI, tests and notebook
├── web/
│   ├── backend/         REST API (Express + TypeScript)
│   └── frontend/        Clinical dashboard (React + Vite)
├── mobile/expo-app/     Patient app (React Native + Expo)
├── infra/azure/         Deployment scripts and smoke tests
├── shared/              Shared brand assets and design tokens
└── docs/                OpenAPI, DB schema, security, changelog and project documents
    └── reporte-titulacion/  Graduation project report (generator, .docx and PDF, in Spanish)
```

## Running locally

Requires Docker. The trained model is already versioned in `ai/outputs/model/`.

```bash
cd web
docker compose up --build
```

- Web dashboard: http://localhost:5173
- API: http://localhost:4000/health
- AI: http://localhost:8000/health

To run each component without Docker, see [`web/README.md`](web/README.md) and
[`mobile/CONTEXTO-MOVIL.md`](mobile/CONTEXTO-MOVIL.md).

Tests:

```bash
cd ai && pytest
cd web/backend && npm test && npm run test:bdd
cd web/frontend && npm test
cd mobile/expo-app && npm test
```

## Team

| Member | Role |
|---|---|
| Diego Alejandro Elizalde Ortiz | Project Manager and AI module |
| Diego Baca Bravo | Backend and security |
| Roman Armando Cruz Melendrez | Web and mobile app |

## Disclaimer

Academic project. CardioDetect is not a medical device certified by COFEPRIS or the FDA, and its
output must not be used for diagnosis without review by a physician.
