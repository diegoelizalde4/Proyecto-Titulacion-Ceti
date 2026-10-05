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

**Médico (web).** Su panel es una cola de riesgo: los estudios sin validar, primero los de
infarto probable o con frecuencia o QTc fuera de rango, junto a las citas del día, los mensajes
sin leer y las recetas pendientes. Da de alta pacientes y les entrega un código de activación.
Sube o recibe ECG, revisa el prediagnóstico con su probabilidad por clase y las mediciones del
trazo (FC, PR, QRS, QT/QTc y ejes), y decide. Si la IA ubicó mal las derivaciones, puede
ajustarlas a mano y pedir un nuevo análisis; si la foto no debió subirse, puede eliminar el
estudio. Lleva expediente con notas y archivos, agenda y horario de citas, recetas con firma
electrónica y una bandeja de mensajes con sus pacientes. Puede compartir o transferir pacientes a
otro médico.

**Paciente (Android).** Activa su cuenta con el código, escanea el ECG con la cámara (ML Kit
recorta la hoja), consulta sus estudios ya validados, sus recetas y citas, y recibe avisos.

**Administrador.** Verifica la cédula profesional de los médicos, gestiona el catálogo de
categorías diagnósticas, publica anuncios, elimina estudios indebidos y consulta un tablero
analítico.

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
recuperar la señal de la foto. Desde el modelo 1.2.0 la foto se lee guiada por el papel
milimétrico ([`ai/ecg_photo.py`](ai/ecg_photo.py)):

1. **Cuadrícula.** Busca la retícula del papel por bloques. Sin papel milimétrico no hay lectura:
   una cara, una captura de pantalla o un documento se rechazan en lugar de producir un diagnóstico.
2. **Filas y formato.** Sigue cada fila de trazo con programación dinámica y reconoce el formato
   por el número de filas: 3×4 con 0 a 3 tiras de ritmo o 6×2 con 0 a 2. Con 6 filas decide entre
   3×4 + 3 ritmos y 6×2 por las marcas que imprime el equipo donde cambia la derivación.
3. **Calibración física.** El tiempo sale de la cuadrícula y del largo de las filas (10 s); el
   voltaje, del pulso de calibración de 1 mV, que puede medir 10, 5, 20 o 2.5 mm según el equipo.
4. **Mediciones.** Frecuencia ventricular, PR, QRS, QT/QTc (Bazett, Hodges y Fridericia) y ejes
   P/QRS/T, como el encabezado que imprime el electrocardiógrafo ([`ecg_measure.py`](ai/ecg_measure.py)).
5. **Características.** Extrae 299 características morfológicas y clínicas por derivación con
   NeuroKit2 y SciPy: frecuencia, intervalos, amplitudes, desnivel del ST
   ([`build_features.py`](ai/build_features.py)).
6. **Clasificación.** XGBoost con pesos balanceados para priorizar la sensibilidad
   ([`train_model.py`](ai/train_model.py)). Cuatro clases: infarto agudo (MI), latido anormal
   (HB), historial de infarto (PMI) y normal.
7. **Explicación.** Compara cada derivación contra la población normal y marca los tramos con
   |z| ≥ 3, que son los recuadros que ve el médico.

El modelo se entrenó con el dataset leído por ese mismo lector
([`build_photo_dataset.py`](ai/build_photo_dataset.py)), para que vea al entrenar lo mismo que ve
al predecir. Hasta la versión 1.1.0 la lectura era un pipeline por capas que partía la hoja en
recuadros fijos ([`ai/ecg_layered_analyzer.py`](ai/ecg_layered_analyzer.py)); sigue en el
repositorio como referencia.

### Resultados (modelo 1.2.0)

Dataset: *ECG Images Dataset of Cardiac Patients* (Khan y Hussain, 2021): 927 imágenes que son
490 electrocardiogramas distintos, porque el dataset repite archivos (los infartos agudos son 30
archivos copiados hasta ocho veces). Las cifras son con cada electrocardiograma una sola vez:

| Métrica | Valor |
|---|---|
| Exactitud, validación cruzada 5 × 5 | 0.903 ± 0.019 |
| F1 macro | 0.85 |
| ROC-AUC (uno contra el resto) | 0.987 |
| Sensibilidad para infarto agudo (MI) | 0.60 (IC 95 %: 0.41 a 0.77) |

Hasta el 24 de septiembre este README publicaba 0.968 de exactitud y 1.00 de sensibilidad para MI.
Esas cifras salían de una partición por imagen que ponía copias de la prueba en el entrenamiento;
lo encontré el 27 de septiembre con [`ai/evaluate_model.py`](ai/evaluate_model.py). La sensibilidad
para infarto es el punto débil del modelo, y por eso la validación del médico es obligatoria.

Con las 20 fotos reales que se subieron desde la app, las 2 que no eran electrocardiogramas se
rechazaron y 14 de las 18 hojas se leyeron en su formato correcto, incluida una hoja
doblada. Frente a las mediciones que imprimió el electrocardiógrafo, la frecuencia sale a unos
3 lpm, el QRS a unos 10 ms y el QT de 10 a 50 ms más corto. El detalle está en
[`docs/cambios/2026-09-23-lector-de-fotos-y-mediciones.md`](docs/cambios/2026-09-23-lector-de-fotos-y-mediciones.md).

Dos hallazgos que cuentan tanto como las cifras:

- **Validez de la señal.** Con experimentos de control comprobé que el modelo no aprende un atajo
  de la calibración (sólo con ella la exactitud queda cerca del azar, 0.33) y que la morfología
  sola rinde igual que el modelo completo (0.906 frente a 0.903, sin copias). Hay señal
  diagnóstica real.
- **Desfase entre entrenamiento e inferencia.** El modelo de junio recibía en producción
  características calculadas con código más nuevo que el de su entrenamiento y su exactitud real
  había bajado a 0.81. Lo detecté con [`compare_features.py`](ai/compare_features.py) y reentrené
  la versión 1.1.0. La 1.2.0 se entrenó ya con el lector que se usa en producción.

El análisis completo, con comparación contra otros cinco algoritmos, está en el notebook
[`ai/notebooks/CardioDetect_Modelo_IA.ipynb`](ai/notebooks/) y en
[`docs/ia/CardioDetect_Modelo_IA.pdf`](docs/ia/CardioDetect_Modelo_IA.pdf) (modelo 1.1.0). La
evaluación sin copias, la comparación de modelos sin fuga y las preguntas de un evaluador están en
[`docs/ia/CardioDetect_Modulo_IA.md`](docs/ia/CardioDetect_Modulo_IA.md).

**Limitaciones.** El dataset proviene de un solo hospital y un solo formato de impresión. En fotos
con poca luz el lector a veces pierde una fila y pide otra foto. Falta validación externa (por
ejemplo, PTB-XL).

## Calidad

- 512 pruebas automatizadas (5 de octubre de 2026): 150 de pytest en la IA, 222 de Vitest en el
  backend, 69 de Vitest y Testing Library en la web y 71 de Jest en la app. Además, escenarios
  Cucumber (BDD) contra PostgreSQL 16 y Azurite y Playwright de extremo a extremo.
- Banco de hojas sintéticas fotografiadas con respuesta conocida para medir el lector de fotos
  ([`ai/validate_photo_reader.py`](ai/validate_photo_reader.py)).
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
    └── reporte-titulacion/  Reporte de proyecto para la titulación (generador, .docx y PDF)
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
