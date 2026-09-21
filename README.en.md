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

**Physician (web).** Registers patients and hands them an activation code. Uploads or receives
ECGs, reviews the pre-diagnosis with per-class probabilities, and decides. If the AI misplaced
the leads, the physician can adjust them by hand and request a new analysis. Keeps a medical
record with notes and files, an appointment calendar and schedule, prescriptions with electronic
signature, and chat with patients. Patients can be shared with or transferred to another physician.

**Patient (Android).** Activates the account with the code, scans the ECG with the camera (ML Kit
crops the sheet), checks validated studies, prescriptions and appointments, and gets notifications.

**Administrator.** Verifies physicians' professional licenses, manages the diagnosis category
catalog, publishes announcements and reviews an analytics dashboard.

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
recovered from the photo before anything can be classified. The pipeline works in layers
([`ai/ecg_layered_analyzer.py`](ai/ecg_layered_analyzer.py)):

1. **Grid.** Finds the pink grid. If the photo was taken from a screen or is rotated, it finds
   the frame, fixes the skew and maps it onto a standard canvas ([`ecg_grid.py`](ai/ecg_grid.py)).
2. **Leads.** Splits the rows and columns of the 3×4 + rhythm layout and assigns each segment to
   its lead.
3. **Physical calibration.** Measures the calibration pulse (10 mm × 5 mm = 1 mV × 200 ms) and
   converts pixels to millivolts and seconds ([`ecg_physical.py`](ai/ecg_physical.py)).
4. **Features.** Extracts 299 morphological and clinical features per lead with NeuroKit2 and
   SciPy: heart rate, intervals, amplitudes, ST deviation ([`build_features.py`](ai/build_features.py)).
5. **Classification.** XGBoost with balanced class weights to favor sensitivity
   ([`train_model.py`](ai/train_model.py)). Four classes: acute myocardial infarction (MI),
   abnormal heartbeat (HB), history of infarction (PMI) and normal.
6. **Explanation.** Compares each lead against the normal population and flags segments with
   |z| ≥ 2; those are the boxes the physician sees.
7. **Quality gate.** Rejects photos with an unreadable calibration or too little amplitude
   instead of making up a result ([`quality.py`](ai/quality.py)).

### Results (model 1.1.0)

Dataset: *ECG Images Dataset of Cardiac Patients* (Khan and Hussain, 2021), 928 usable images.

| Metric | Value |
|---|---|
| Accuracy, 5-fold cross-validation | 0.924 ± 0.038 |
| Accuracy, held-out test set (20 %) | 0.968 |
| Macro F1, test set | 0.968 |
| ROC-AUC (one-vs-rest) | 0.999 |
| Sensitivity for acute infarction (MI) | 1.00 |

Two findings that matter as much as the numbers:

- **Signal validity.** Control experiments showed the model is not learning a shortcut from the
  calibration (calibration features alone drop accuracy to chance, 0.31) and that morphology alone
  performs as well as the full model. There is real diagnostic signal.
- **Train/serve skew.** The June model was receiving, in production, features computed by newer
  code than the one it was trained with, and its real accuracy had fallen to 0.81. I caught it
  with [`compare_features.py`](ai/compare_features.py) and retrained version 1.1.0.

The full analysis, including a comparison against five other algorithms, is in the notebook
[`ai/notebooks/CardioDetect_Modelo_IA.ipynb`](ai/notebooks/) and in
[`docs/ia/CardioDetect_Modelo_IA.pdf`](docs/ia/CardioDetect_Modelo_IA.pdf) (Spanish).

**Limitations.** The dataset comes from a single hospital and a single print layout. On simulated
screen photos the prediction matches the clean image in 34 of 40 cases; on phone photos of real
paper sheets the calibration still fails often. External validation (for example, PTB-XL) is
still pending.

## Quality

- 283 automated tests: pytest for the AI; Vitest and Cucumber (BDD) for the backend against
  PostgreSQL 16 and Azurite; Vitest and Testing Library for the web; Jest for the mobile app;
  Playwright end-to-end.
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
