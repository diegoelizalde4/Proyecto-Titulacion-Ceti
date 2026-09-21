<p align="center">
  <img src="shared/brand/logo-horizontal.svg" alt="CardioDetect" width="320">
</p>

<p align="center">
  Clasificación de electrocardiogramas a partir de una foto del papel impreso,<br>
  con la decisión final siempre en manos del médico (<i>Human-in-the-Loop</i>).
</p>

<p align="center">
  <b>Español</b> · <a href="README.en.md">English</a>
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

## Resumen

En muchas clínicas el ECG todavía sale impreso y nadie lo digitaliza. CardioDetect toma la
fotografía de esa hoja, reconstruye las 12 derivaciones como señal en milivoltios y segundos, y
un modelo XGBoost propone uno de cuatro diagnósticos. El médico ve la propuesta, los tramos que la
motivaron, y la autoriza, la rechaza o la corrige. Sólo entonces el paciente recibe el resultado.

El sistema tiene cuatro piezas en producción sobre Microsoft Azure:

| Pieza | Para quién | Tecnología |
|---|---|---|
| Microservicio de IA | uso interno | Python, OpenCV, NeuroKit2, XGBoost, FastAPI |
| API REST | web y app | Node.js, Express, TypeScript, PostgreSQL, Blob Storage |
| Panel clínico web | médicos y administrador | React, Vite, TypeScript |
| App móvil | pacientes | React Native, Expo (Android) |

Es mi proyecto de titulación de Ingeniería en Desarrollo de Software (CETI, Guadalajara, 2026).
Fui Project Manager y responsable del módulo de IA.

## Capturas

<table>
  <tr>
    <td width="68%"><img src="docs/proyecto-doc/assets/png/man-web-estudio.png" alt="Estudio de ECG en el panel web"></td>
    <td width="32%"><img src="docs/proyecto-doc/assets/png/man-mob-inicio.png" alt="Inicio de la app del paciente"></td>
  </tr>
  <tr>
    <td>Panel web: prediagnóstico de la IA, hallazgos marcados sobre la foto y decisión del médico.</td>
    <td>App del paciente: escaneo del ECG con la cámara.</td>
  </tr>
</table>

<table>
  <tr>
    <td><img src="docs/proyecto-doc/assets/png/ia-capas.jpg" alt="Detección de cuadrícula, filas y derivaciones"></td>
    <td><img src="docs/proyecto-doc/assets/png/ia-mi-overlay.jpg" alt="Tramos anómalos resaltados"></td>
  </tr>
  <tr>
    <td>Detección de la cuadrícula, las filas y las 12 derivaciones.</td>
    <td>Tramos fuera de lo normal resaltados para el médico.</td>
  </tr>
</table>

## Qué hace

**Médico (web).** Da de alta pacientes y les entrega un código de activación. Sube o recibe ECG,
revisa el prediagnóstico con su probabilidad por clase y decide. Si la IA ubicó mal las
derivaciones, puede ajustarlas a mano y pedir un nuevo análisis. Lleva expediente con notas y
archivos, agenda y horario de citas, recetas con firma electrónica y chat con sus pacientes.
Puede compartir o transferir pacientes a otro médico.

**Paciente (Android).** Activa su cuenta con el código, escanea el ECG con la cámara (ML Kit
recorta la hoja), consulta sus estudios ya validados, sus recetas y citas, y recibe avisos.

**Administrador.** Verifica la cédula profesional de los médicos, gestiona el catálogo de
categorías diagnósticas, publica anuncios y consulta un tablero analítico.

**Seguridad.** Autenticación en dos pasos con TOTP (RFC 6238, compatible con Google
Authenticator) implementada en el backend; secretos cifrados con AES-GCM; JWT de corta duración
con renovación; RBAC por rol; bitácora de auditoría; límites de intentos; la IA sólo es
alcanzable desde la red interna de Azure. El diseño se orientó a la NOM-024-SSA3-2012.

## Arquitectura

```mermaid
flowchart LR
    P["App móvil<br/>React Native · Expo"] -->|HTTPS| B
    M["Panel web<br/>React · nginx"] -->|HTTPS /api| B
    B["API REST<br/>Node · Express · TS"] -->|HTTP interno| IA["Servicio de IA<br/>FastAPI · XGBoost"]
    B --> DB[("PostgreSQL<br/>Flexible Server")]
    B --> BL[("Blob Storage<br/>fotos de ECG · expedientes")]
    subgraph Azure Container Apps
        M
        B
        IA
    end
```

El contrato entre clientes y API está congelado en [`docs/api/openapi.yaml`](docs/api/openapi.yaml)
y se valida con pruebas de contrato. Las imágenes se construyen con Docker y se publican en Azure
Container Registry; los scripts de despliegue están en [`infra/azure/`](infra/azure/).

## El módulo de IA

El reto principal fue que el dataset son imágenes, no señales. Antes de clasificar hay que
recuperar la señal de la foto. El pipeline trabaja por capas
([`ai/ecg_layered_analyzer.py`](ai/ecg_layered_analyzer.py)):

1. **Cuadrícula.** Localiza la rejilla rosa. Si la foto viene de una pantalla o está girada, busca
   el marco, corrige la inclinación y la lleva a un lienzo estándar ([`ecg_grid.py`](ai/ecg_grid.py)).
2. **Derivaciones.** Separa filas y columnas del formato 3×4 + ritmo y asigna cada tramo a su
   derivación.
3. **Calibración física.** Mide el pulso de calibración (10 mm × 5 mm = 1 mV × 200 ms) y convierte
   píxeles a milivoltios y segundos ([`ecg_physical.py`](ai/ecg_physical.py)).
4. **Características.** Extrae 299 características morfológicas y clínicas por derivación con
   NeuroKit2 y SciPy: frecuencia, intervalos, amplitudes, desnivel del ST
   ([`build_features.py`](ai/build_features.py)).
5. **Clasificación.** XGBoost con pesos balanceados para priorizar la sensibilidad
   ([`train_model.py`](ai/train_model.py)). Cuatro clases: infarto agudo (MI), latido anormal
   (HB), historial de infarto (PMI) y normal.
6. **Explicación.** Compara cada derivación contra la población normal y marca los tramos con
   |z| ≥ 2, que son los recuadros que ve el médico.
7. **Control de calidad.** Rechaza fotos sin calibración legible o con amplitud insuficiente en
   lugar de inventar un resultado ([`quality.py`](ai/quality.py)).

### Resultados (modelo 1.1.0)

Dataset: *ECG Images Dataset of Cardiac Patients* (Khan y Hussain, 2021), 928 imágenes utilizables.

| Métrica | Valor |
|---|---|
| Exactitud, validación cruzada 5 pliegues | 0.924 ± 0.038 |
| Exactitud, conjunto de prueba (20 %) | 0.968 |
| F1 macro, conjunto de prueba | 0.968 |
| ROC-AUC (uno contra el resto) | 0.999 |
| Sensibilidad para infarto agudo (MI) | 1.00 |

Dos hallazgos que cuentan tanto como las cifras:

- **Validez de la señal.** Con experimentos de control comprobé que el modelo no aprende un atajo
  de la calibración (sólo con ella la exactitud cae al azar, 0.31) y que la morfología sola rinde
  igual que el modelo completo. Hay señal diagnóstica real.
- **Desfase entre entrenamiento e inferencia.** El modelo de junio recibía en producción
  características calculadas con código más nuevo que el de su entrenamiento y su exactitud real
  había bajado a 0.81. Lo detecté con [`compare_features.py`](ai/compare_features.py) y reentrené
  la versión 1.1.0.

El análisis completo, con comparación contra otros cinco algoritmos, está en el notebook
[`ai/notebooks/CardioDetect_Modelo_IA.ipynb`](ai/notebooks/) y en
[`docs/ia/CardioDetect_Modelo_IA.pdf`](docs/ia/CardioDetect_Modelo_IA.pdf).

**Limitaciones.** El dataset proviene de un solo hospital y un solo formato de impresión. Con fotos
de pantalla simuladas el resultado coincide con el de la imagen limpia en 34 de 40 casos; con fotos
de celular de hojas reales la calibración todavía falla con frecuencia. Falta validación externa
(por ejemplo, PTB-XL).

## Calidad

- 283 pruebas automatizadas: pytest en la IA, Vitest y Cucumber (BDD) en el backend contra
  PostgreSQL 16 y Azurite, Vitest y Testing Library en la web, Jest en la app y Playwright de
  extremo a extremo.
- Colección de Postman ejecutada con Newman en el CI contra la API levantada.
- Pisos de cobertura por componente y pruebas de contrato contra el OpenAPI.
- GitHub Actions con 8 trabajos, incluida la construcción de las imágenes Docker
  ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)).

## Estructura del repositorio

```
├── ai/                  Servicio de IA: pipeline, entrenamiento, FastAPI, pruebas y notebook
├── web/
│   ├── backend/         API REST (Express + TypeScript)
│   └── frontend/        Panel clínico (React + Vite)
├── mobile/expo-app/     App del paciente (React Native + Expo)
├── infra/azure/         Scripts de despliegue y pruebas de humo
├── shared/              Marca y tokens de diseño compartidos
└── docs/                OpenAPI, esquema de BD, seguridad, bitácora de cambios y documentos
```

## Ejecución local

Requiere Docker. El modelo entrenado ya está versionado en `ai/outputs/model/`.

```bash
cd web
docker compose up --build
```

- Panel web: http://localhost:5173
- API: http://localhost:4000/health
- IA: http://localhost:8000/health

Sin Docker, cada componente se levanta por separado; los pasos están en
[`web/README.md`](web/README.md) y [`mobile/CONTEXTO-MOVIL.md`](mobile/CONTEXTO-MOVIL.md).

Para las pruebas:

```bash
cd ai && pytest
cd web/backend && npm test && npm run test:bdd
cd web/frontend && npm test
cd mobile/expo-app && npm test
```

## Equipo

| Integrante | Rol |
|---|---|
| Diego Alejandro Elizalde Ortiz | Project Manager y módulo de IA |
| Diego Baca Bravo | Backend y seguridad |
| Roman Armando Cruz Melendrez | Web y app móvil |

## Aviso

Proyecto académico. CardioDetect no es un dispositivo médico certificado ante COFEPRIS ni FDA, y
sus resultados no deben usarse para diagnóstico sin la revisión de un médico.
