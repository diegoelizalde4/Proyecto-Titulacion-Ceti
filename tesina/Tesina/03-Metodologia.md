---
tipo: capitulo
capitulo: 3
titulo: Marco metodológico y fundamentos del desarrollo
estado: 🟢 revisado
actualizado: 2026-06-22
---

# Capítulo 3 — Marco metodológico y fundamentos del desarrollo

> Capítulo de **fundamentos y método**: define teóricamente la metodología de trabajo, el stack
> tecnológico, la arquitectura, y los pilares de seguridad y calidad. La **aplicación concreta**
> (ERD con tablas reales, contratos OpenAPI/IA y pantallas finales) se desarrolla en el
> [[05-Diseno|Capítulo 5]]. Los diagramas se presentan en Mermaid (fuente en
> `Recursos/diagramas/`); las visualizaciones del pipeline son salidas reales del módulo de IA.

---

## 3.1 Tipo y enfoque de la investigación

El presente trabajo corresponde a una investigación **aplicada**, porque resuelve un problema concreto
con tecnología existente, y su producto es un sistema de software funcional. En la parte técnica es
**experimental**: se varió la versión del sistema (lector de fotografías y modelo) y se midió su efecto
sobre la exactitud, la sensibilidad por clase, las hojas leídas, el rechazo de imágenes que no son ECG y
el error de las mediciones, con la partición de los datos, los hiperparámetros y el conjunto de
fotografías de prueba controlados. En la parte de campo es **descriptiva y transversal**: las encuestas
y entrevistas describieron la situación en un momento, sin intervenir (ver [[02-Marco-Teorico]]). El
enfoque es **mixto**. Es la misma declaración del reporte de titulación y del Project Charter 2.9
(sección 12.4).

## 3.2 Metodología de desarrollo de software

### 3.2.1 Elección del marco de trabajo

El proyecto adopta **Scrum**, un marco ágil para el desarrollo de productos complejos basado en
iteraciones cortas, inspección y adaptación continuas (Schwaber & Sutherland, 2020). La elección se
justifica por tres factores del contexto: (i) requisitos que se refinan conforme avanza la
comprensión clínica y técnica; (ii) un equipo pequeño que necesita coordinación ligera; y (iii) la
necesidad de entregar valor incremental verificable antes de cada revisión académica. Frente a
modelos predictivos (cascada), Scrum reduce el riesgo de integración tardía y favorece los *vertical
slices* —flujos completos de punta a punta— por encima del desarrollo aislado por capas.

### 3.2.2 Roles, eventos y artefactos

| Elemento Scrum | Instancia en el proyecto |
|---|---|
| **Product Owner** | Diego Elizalde (PM), responsable del backlog y la priorización. |
| **Scrum Master** | Rol rotativo; facilita ceremonias y remueve impedimentos. |
| **Development Team** | Los tres integrantes (IA, backend/seguridad, frontend). |
| **Sprint** | Iteración de **2 semanas**. |
| **Eventos** | Sprint Planning, Daily (asíncrona), Sprint Review y Retrospectiva. |
| **Artefactos** | Product Backlog, Sprint Backlog e Incremento (tablero en GitHub Projects). |

### 3.2.3 Fases del proyecto (F0–F8)

El roadmap mantiene la numeración del documento maestro y se ejecuta sobre el principio de
**"contratos primero"** ([[ADR-004-contratos-primero]]): antes de programar funcionalidades se
congelan el esquema de base de datos, el contrato de la API (OpenAPI) y el contrato del microservicio
de IA, lo que desbloquea el trabajo en paralelo contra *mocks*.

```mermaid
flowchart LR
    F0["F0.5 · Cimientos<br/>(contratos, scaffolds, CI)"]:::now
    F1["F1+F3 · IA<br/>pipeline → modelo"]:::ia
    F2["F2 · Backend + BD"]:::be
    F4["F4 · Web + HITL"]:::fe
    F5["F5 · Móvil"]:::fe
    F6["F6 · Integración E2E"]:::all
    F7["F7 · Despliegue + seguridad"]:::all
    F8["F8 · Pruebas, doc, titulación"]:::all
    F0 --> F1 --> F2 --> F4 --> F6 --> F7 --> F8
    F4 -.-> F5 --> F6
    classDef now fill:#fff3e0,stroke:#f57c00,color:#e65100;
    classDef ia fill:#e8f5e9,stroke:#388e3c,color:#1b5e20;
    classDef be fill:#e3f2fd,stroke:#1976d2,color:#0d47a1;
    classDef fe fill:#ede7f6,stroke:#5e35b1,color:#311b92;
    classDef all fill:#eceff1,stroke:#546e7a,color:#263238;
```

> *Figura 3.1.* Ruta crítica de fases. El móvil (F5) corre en paralelo a la web una vez estable el
> contrato de API. Fuente: elaboración propia a partir del [Plan de Desarrollo](../../docs/PLAN_DESARROLLO.md).

## 3.3 Gestión del proyecto

### 3.3.1 Equipo y matriz de responsabilidad

| Integrante | Responsabilidad primaria (R/A) | Apoyo (C/I) |
|---|---|---|
| **Diego Elizalde** (PM) | Módulo de IA; coordinación y documentación | Contrato de IA |
| **Diego Baca** | Backend, base de datos y seguridad | Infra/Azure, CI/CD |
| **Roman Cruz** | Frontend web y móvil | Consumo de API, UX |

> Se emplea una asignación tipo **RACI** (Responsable, *Accountable*, Consultado, Informado). El cuello
> de botella conocido —Roman con dos frontends— se mitiga secuenciando web→móvil y reutilizando
> *design tokens* y cliente de API.

### 3.3.2 Control de versiones (Git)

Se sigue un flujo de ramas: `master` (estable) ← `feature/*` mediante *Pull Request* con CI verde y al
menos una revisión. Nada se integra sin tarea asociada en el tablero ni sin pruebas.

```mermaid
gitGraph
    commit id: "master"
    branch feature/ia-pipeline
    commit id: "capas"
    commit id: "calibración"
    checkout master
    merge feature/ia-pipeline tag: "PR + CI"
    branch feature/backend-auth
    commit id: "JWT+RBAC"
    checkout master
    merge feature/backend-auth tag: "PR + CI"
```

> *Figura 3.2.* Flujo de integración basado en ramas de funcionalidad y *Pull Requests*.

### 3.3.3 Comunicación y control de cambios

La comunicación combina dailies asíncronas y una revisión semanal sincrónica. Todo cambio a un
**contrato congelado** (BD, API, IA) pasa por un control de cambios ligero: se documenta el motivo,
el impacto en los componentes dependientes y se versiona, evitando rupturas silenciosas entre equipos.

## 3.4 Fundamentos del stack tecnológico

Esta sección define *qué es* cada tecnología y *por qué* se eligió, en coherencia con el RNF-01 (stack
obligatorio) y las decisiones de arquitectura registradas como ADR.

### 3.4.1 Módulo de IA — Python, FastAPI y ONNX
- **Python** es el lenguaje de referencia en ciencia de datos por su ecosistema (`opencv`, `numpy`,
  `neurokit2`, `xgboost`). Es la base del pipeline por capas (ver [[componente-ia]]).
- **FastAPI** es un framework web asíncrono de alto rendimiento que expone el modelo como un endpoint
  `/predict` con validación de tipos y documentación OpenAPI automática.
- **ONNX** (*Open Neural Network Exchange*) serializa el modelo entrenado a un formato interoperable
  ejecutable con un *runtime* optimizado, habilitando inferencia rápida **en CPU** sin GPU dedicada
  (ver [[onnx]] y RNF-05).

### 3.4.2 Backend — Laravel y PostgreSQL
- **Laravel** (PHP) aporta de fábrica autenticación, ORM (Eloquent), migraciones, validación y pruebas
  (PHPUnit), acelerando la construcción de una API REST segura ([[ADR-003-backend-laravel]]).
- **PostgreSQL** es un RDBMS relacional robusto, idóneo para datos clínicos con integridad referencial
  (expedientes, recetas estructuradas, bitácora de auditoría).

### 3.4.3 Frontend — React y Kotlin
- **React** estructura la SPA del médico mediante componentes y estado declarativo; aloja el flujo HITL
  crítico ([[componente-web]]).
- **Kotlin** con **Jetpack Compose** es el stack nativo moderno de Android para la app del paciente,
  con UI declarativa y reutilización de *design tokens* ([[componente-movil]]).

### 3.4.4 Infraestructura — Docker y Azure
- **Docker** empaqueta cada componente en contenedores reproducibles (paridad local↔producción).
- **Microsoft Azure** provee los servicios gestionados de despliegue ([[ADR-002-nube-azure]]); su
  detalle se desarrolla en §3.5.2 y en el [[08-Despliegue|Capítulo 8]].

## 3.5 Arquitectura del sistema

### 3.5.1 Vista de componentes

El sistema sigue una arquitectura **cliente-servidor distribuida** de cuatro componentes, organizada
según los niveles del **modelo C4** (Brown, 2018) —aquí, el nivel de *contenedores*—. El backend actúa
como **orquestador** central: los clientes nunca llaman directamente al microservicio de IA.

```mermaid
flowchart TB
    paciente([" Paciente"]):::actor
    medico([" Médico especialista"]):::actor
    subgraph cliente["Capa cliente"]
        movil["App móvil<br/>(Kotlin / Compose)"]:::app
        web["Plataforma web SPA<br/>(React)"]:::app
    end
    subgraph servidor["Capa servidor (Microsoft Azure)"]
        api["Backend / API REST<br/>(Laravel · PHP)"]:::svc
        ia["Microservicio de IA<br/>(Python · FastAPI · ONNX)"]:::svc
        db[("PostgreSQL")]:::data
        blob[("Blob Storage")]:::data
        kv["Key Vault"]:::sec
    end
    paciente --> movil
    medico --> web
    movil -- "HTTPS/JSON (JWT)" --> api
    web -- "HTTPS/JSON (JWT)" --> api
    api -- "imagen" --> blob
    api -- "POST /predict" --> ia
    api -- "SQL (RBAC)" --> db
    ia -- "carga modelo" --> blob
    api -. secretos .-> kv
    ia -. secretos .-> kv
    classDef actor fill:#e8eaf6,stroke:#3949ab,color:#1a237e;
    classDef app fill:#e3f2fd,stroke:#1976d2,color:#0d47a1;
    classDef svc fill:#e8f5e9,stroke:#388e3c,color:#1b5e20;
    classDef data fill:#fff3e0,stroke:#f57c00,color:#e65100;
    classDef sec fill:#fce4ec,stroke:#c2185b,color:#880e4f;
```

> *Figura 3.3.* Arquitectura de contenedores. Fuente: `Recursos/diagramas/arquitectura-componentes.mmd`.

### 3.5.2 Vista de despliegue

```mermaid
flowchart TB
    subgraph dev["Cliente"]
        u1([Móvil Android]):::cli
        u2([Navegador médico]):::cli
    end
    subgraph azure["Microsoft Azure"]
        appsvc["App Service · Laravel"]:::az
        aca["Container Apps · IA (scale-to-zero)"]:::az
        pg[("PostgreSQL Flexible")]:::azd
        blob[("Blob Storage")]:::azd
        kv["Key Vault"]:::azs
        acr["Container Registry"]:::az
    end
    gh["GitHub Actions · CI/CD"]:::ext
    u1 -- HTTPS --> appsvc
    u2 -- HTTPS --> appsvc
    appsvc --> aca
    appsvc --> pg
    appsvc --> blob
    appsvc -. secretos .-> kv
    aca -. secretos .-> kv
    gh -- build/push --> acr --> aca
    gh -- deploy --> appsvc
    classDef cli fill:#e8eaf6,stroke:#3949ab,color:#1a237e;
    classDef az fill:#e3f2fd,stroke:#1976d2,color:#0d47a1;
    classDef azd fill:#fff3e0,stroke:#f57c00,color:#e65100;
    classDef azs fill:#fce4ec,stroke:#c2185b,color:#880e4f;
    classDef ext fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c;
```

> *Figura 3.4.* Despliegue en Azure con CI/CD. El microservicio de IA usa *scale-to-zero* para
> controlar el costo (R-03). Fuente: `Recursos/diagramas/despliegue-azure.mmd`.

### 3.5.3 Vista de comportamiento: flujo crítico HITL

El siguiente diagrama de secuencia define el flujo de punta a punta —subir, inferir, validar y
recetar— que articula a los cuatro componentes bajo el paradigma Human-in-the-Loop.

```mermaid
sequenceDiagram
    autonumber
    actor P as Paciente
    participant M as App móvil
    participant A as Backend
    participant B as Blob
    participant IA as Microservicio IA
    actor D as Médico
    participant W as Web
    P->>M: Sube foto de ECG
    M->>A: POST /studies (JWT)
    A->>B: Almacena imagen
    A->>IA: POST /predict
    IA-->>A: clase + confianza + anomalías
    A-->>M: 201 (en proceso)
    D->>W: Abre estudio
    W->>A: GET /studies/{id} (RBAC)
    A-->>W: imagen + predicción
    D->>W: Autoriza/deniega/corrige (HITL)
    W->>A: POST /studies/{id}/validate
    A->>A: Bitácora inmutable
    D->>W: Emite receta + firma (NOM-024)
    A-->>M: Notifica receta
```

> *Figura 3.5.* Secuencia del flujo crítico. Fuente: `Recursos/diagramas/secuencia-hitl.mmd`.

## 3.6 Metodología del módulo de inteligencia artificial

### 3.6.1 Proceso de ciencia de datos (CRISP-DM)

El desarrollo del modelo sigue una adaptación de **CRISP-DM** (*Cross-Industry Standard Process for
Data Mining*), proceso de referencia que estructura un proyecto analítico en seis fases iterativas
(Wirth & Hipp, 2000): comprensión del negocio, comprensión de los datos, preparación de los datos,
modelado, evaluación y despliegue. En el proyecto, la comprensión del negocio proviene del marco
clínico (Cap. 2); la preparación de datos es donde reside la innovación central —la extracción de la
señal mediante el pipeline por capas—; y el despliegue se materializa como microservicio ONNX/FastAPI.

### 3.6.2 El pipeline por capas paso a paso

A diferencia de la clasificación visual de extremo a extremo, el pipeline **reconstruye la señal
fisiológica** antes de clasificar (ver [[pipeline-por-capas]]). Sus etapas:

```mermaid
flowchart LR
    img["📷 Foto ECG"]:::in
    c1["1· Detección<br/>estructural"]:::layer
    c2["2· Calibración<br/>física"]:::layer
    c3["3· Representación<br/>1D (13×500)"]:::layer
    c4["4· Features<br/>(~360, neurokit2)"]:::layer
    c5["5· Clasificador<br/>XGBoost"]:::layer
    c6["6· Anomalías<br/>z-score"]:::layer
    out["🩺 Prediagnóstico"]:::out
    img --> c1 --> c2 --> c3 --> c4 --> c5 --> c6 --> out
    classDef in fill:#e3f2fd,stroke:#1976d2,color:#0d47a1;
    classDef layer fill:#e8f5e9,stroke:#388e3c,color:#1b5e20;
    classDef out fill:#fff3e0,stroke:#f57c00,color:#e65100;
```

> *Figura 3.6.* Pipeline por capas. Fuente: `Recursos/diagramas/pipeline-capas.mmd`.

Las siguientes son **salidas reales** del módulo de IA sobre imágenes del dataset, que ilustran tres
etapas clave del proceso:

**a) Detección estructural y de derivaciones (capa 1).** El analizador localiza el cuadriculado y
segmenta las doce derivaciones más la tira de ritmo:

![Detección por capas](../Recursos/pipeline/ejemplo_layers.jpg)

> *Figura 3.7.* Detección estructural sobre un ECG (clase Normal). Salida de `ecg_layered_analyzer.py`.

**b) Calibración física (capa 2).** Se identifica el pulso de calibración estándar (10 mm × 5 mm =
1 mV × 200 ms) para convertir píxeles a milivoltios y segundos:

![Calibración física](../Recursos/pipeline/ecg_visualization_calibration.jpg)

> *Figura 3.8.* Identificación del pulso de calibración. Salida de `ecg_physical.py`.

**c) Representación 1D / reconstrucción de la señal (capa 3).** Cada derivación se transforma en una
serie temporal en unidades físicas:

![Señales reconstruidas](../Recursos/pipeline/ejemplo_signals.jpg)

> *Figura 3.9.* Señales reconstruidas a partir de la imagen, listas para el *feature engineering*.

El sobre-trazado (*overlay*) del trazo detectado sobre la imagen original permite **auditar
visualmente** la calidad de la extracción en cada clase clínica —un requisito coherente con la
interpretabilidad exigida por el paradigma HITL—:

![Overlay MI](../Recursos/pipeline/clase_MI_overlay.jpg)

> *Figura 3.10.* Sobre-trazado de la señal extraída (clase Infarto de Miocardio). Existen ejemplos
> equivalentes para HB, Normal y PMI en `Recursos/pipeline/`.

### 3.6.3 Estrategia de dataset, features y entrenamiento
- **Dataset:** *ECG Images Dataset of Cardiac Patients* (Khan et al., 2021), construido con
  `build_ecg_dataset.py` en un CSV físico; se audita la tasa de extracciones fallidas y el balance de
  clases (ver [[dataset-khan-hussain]]).
- **Features:** ~360 descriptores clínicos con `neurokit2` (Makowski et al., 2021); se persiste un
  `baseline.json` (media/desv. de la clase Normal) para el localizador por z-score.
- **Entrenamiento y evaluación:** XGBoost como modelo base (Chen & Guestrin, 2016), evaluado con las
  métricas de §3.8.2; interpretabilidad mediante SHAP (Lundberg & Lee, 2017). La estrategia se detalla
  en el [[06-Desarrollo-IA|Capítulo 6a]] y los resultados en el [[07-Pruebas-Resultados|Capítulo 7]].

## 3.7 Fundamentos de seguridad

### 3.7.1 Principios rectores

La seguridad se diseña desde el inicio (*Security by Design*), siguiendo principios clásicos de
protección como el **mínimo privilegio** y los *defaults* seguros (Saltzer & Schroeder, 1975), y se
orienta a preservar la tríada **CIA**: **C**onfidencialidad, **I**ntegridad y **D**isponibilidad de la
información clínica. Estos fundamentos se traducen en controles concretos en el backend y la
infraestructura (ver [[componente-seguridad]]).

### 3.7.2 Autenticación y autorización
- **Autenticación (AuthN):** identidad mediante credenciales y emisión de **JSON Web Tokens (JWT)**,
  un estándar abierto para transmitir afirmaciones firmadas entre partes (Jones et al., 2015). Se usan
  tokens de vida corta con *refresh*.
- **Autorización (AuthZ):** **control de acceso basado en roles (RBAC)** —RNF-03—: un paciente solo
  accede a su información; un médico, solo a los expedientes vinculados a su perfil.

### 3.7.3 Criptografía
- **Cifrado en tránsito:** todo el tráfico cliente-servidor viaja sobre **TLS/HTTPS**.
- **Cifrado de datos sensibles y recetas:** cifrado **simétrico de al menos 128 bits** (familia AES;
  NIST, 2001), conforme a la NOM-024 (RNF-02).
- **Contraseñas y firma:** las contraseñas se almacenan con funciones de *hash* con sal (no en claro);
  la **firma electrónica simple** se implementa como una segunda contraseña exclusiva para autorizar
  recetas.
- **Gestión de secretos:** llaves y cadenas de conexión residen en **Azure Key Vault**, nunca en el
  código.

### 3.7.4 Superficie de ataque y OWASP

El diseño contempla las categorías de riesgo del **OWASP Top 10** (OWASP Foundation, 2021) —control de
acceso roto, fallas criptográficas, inyección, etc.— mediante validación de entradas, consultas
parametrizadas (ORM), *rate limiting* y una revisión OWASP como *gate* previo al despliegue (F7). La
**bitácora de auditoría inmutable** (`audit_log`) soporta la trazabilidad y el no repudio de las
acciones clínicas (validaciones HITL y emisión de recetas).

## 3.8 Fundamentos de aseguramiento de la calidad (QA)

### 3.8.1 Estrategia y pirámide de pruebas

La estrategia de QA se organiza según la **pirámide de pruebas** (Cohn, 2009; Fowler, 2012): muchas
pruebas unitarias rápidas en la base, una capa intermedia de integración y contrato, y pocas pruebas
de extremo a extremo en la cima.

```mermaid
flowchart TB
    e2e["▲ E2E — Playwright / Espresso<br/>pocas · lentas · valor de negocio"]:::e2e
    integ["■ Integración / Contrato<br/>API↔BD↔IA↔Blob · OpenAPI"]:::int
    unit["█ Unitarias — pytest · PHPUnit · Vitest · JUnit<br/>muchas · rápidas · baratas"]:::unit
    e2e --- integ --- unit
    classDef e2e fill:#fce4ec,stroke:#c2185b,color:#880e4f;
    classDef int fill:#fff3e0,stroke:#f57c00,color:#e65100;
    classDef unit fill:#e8f5e9,stroke:#388e3c,color:#1b5e20;
```

> *Figura 3.11.* Pirámide de pruebas del proyecto. Fuente: `Recursos/diagramas/piramide-pruebas.mmd`.

| Nivel | Qué valida | Herramienta | Responsable |
|---|---|---|---|
| Unitarias | Lógica aislada | pytest, PHPUnit, Vitest, JUnit | Cada autor |
| Modelo (ML) | Exactitud, F1, no-regresión | pytest + métricas por versión | Diego E. |
| Integración | API↔BD↔IA↔Blob | PHPUnit feature | Diego B. |
| Contrato | Conformidad con OpenAPI/contrato IA | validación OpenAPI / Pact | Roman + Diego B. |
| E2E | Flujos completos | Playwright, Espresso | Roman |
| Seguridad | RBAC, OWASP, cifrado | revisión + OWASP ZAP | Diego B. |
| Rendimiento | Inferencia < 5 s CPU (RNF-05) | k6 / locust | Diego E./B. |

### 3.8.2 Métricas de evaluación del modelo

Dado el desbalance de clases del dataset clínico, la evaluación no se limita a la exactitud global,
sino que incorpora **F1 por clase**, **matriz de confusión** y **curvas ROC/AUC**, junto con una
prueba de **no-regresión** que compara el desempeño entre versiones del modelo. La interpretabilidad
(SHAP) se trata como parte del criterio de aceptación, no como un extra.

### 3.8.3 Pruebas de robustez ante degradaciones (evidencia real)

El módulo de IA incorpora un **arnés de robustez** que somete el pipeline a degradaciones controladas
de la imagen —rotación, brillo, desenfoque, compresión JPEG, perspectiva, reducción de escala e
iluminación no uniforme— en severidades crecientes, midiendo el porcentaje de imágenes **utilizables**
(`usable_pct`) y con **calibración exitosa** (`calib_pct`). La tabla siguiente resume el impacto del
trabajo de endurecimiento de la calibración comparando una línea base con la versión posterior
(`Recursos/qa/robustness_baseline.csv` vs. `robustness_after.csv`, n = 12 por celda):

| Degradación (severidad) | `calib_pct` base | `calib_pct` después | Efecto |
|---|---|---|---|
| Iluminación no uniforme (todas) | 0.0 % | **100.0 %** | ✅ Falla catastrófica corregida |
| Perspectiva (0.09) | 25.0 % | **100.0 %** | ✅ Mejora |
| Rotación (8°) | 16.7 % | **91.7 %** | ✅ Mejora |
| Rotación (12°) | 16.7 % | **0.0 %** | ⚠️ Regresión en rotación extrema |
| Brillo, desenfoque, JPEG, downscale | 100.0 % | 100.0 % | ➖ Estable |

> *Tabla 3.1.* Resultados del arnés de robustez. El proceso de QA cumplió su función: **detectó** y
> corrigió una falla total ante iluminación no uniforme, y **expuso** una regresión en rotación
> extrema (≥12°) que queda documentada como deuda técnica para iteración futura. Esta evidencia
> empírica se amplía en el [[07-Pruebas-Resultados|Capítulo 7]].

### 3.8.4 Integración continua y Definition of Done

Cada *Pull Request* dispara **CI** (lint + pruebas) y no se integra sin estar verde. La **Definition of
Done** exige: criterios de aceptación cumplidos, pruebas en verde, respeto a los contratos y diseños,
ausencia de secretos en el código, seguridad aplicable y documentación actualizada. Donde aplica, se
favorece el **desarrollo guiado por pruebas (TDD)** en la lógica crítica (Beck, 2003).

## 3.9 Herramientas de desarrollo y colaboración

| Categoría | Herramientas |
|---|---|
| Control de versiones | Git + GitHub (PRs, Projects) |
| CI/CD | GitHub Actions |
| Contenedores | Docker / Docker Compose (entorno local) |
| Mocks de API | Prism / MSW (frontends contra contrato) |
| IDEs | VS Code, PyCharm, Android Studio |
| Diseño | Figma (SVG versionados en `web/` y `mobile/`) |
| Calidad de código | black, ruff (Python); Pint (PHP); ESLint/Prettier (React); ktlint (Kotlin) |

Los entornos se escalonan en **local → staging → producción** (ver [[08-Despliegue]]).

## 3.10 Consideraciones éticas y de cumplimiento

El proyecto se rige por tres compromisos: (i) **uso académico y no diagnóstico autónomo** —el sistema
no es un dispositivo médico certificado y la decisión final es siempre del médico bajo HITL
([[hitl]])—; (ii) **protección de datos** —anonimización del dataset, cifrado y RBAC—; y (iii)
**cumplimiento normativo** —NOM-024-SSA3-2010 en el motor de recetas ([[nom-024]])—. Estos principios
no son periféricos: condicionan decisiones de arquitectura, seguridad y calidad a lo largo de toda la
memoria.

---

## Referencias (APA 7)

> ⚠️ **Nota de verificación:** referencias de fuentes canónicas ampliamente citadas. Confirma el año
> de la edición que consultes (p. ej., el *Scrum Guide* tiene revisiones) y el formato exacto que exija
> tu normativa de titulación antes de la entrega.

Beck, K. (2003). *Test-driven development: By example*. Addison-Wesley.

Brown, S. (2018). *The C4 model for visualising software architecture*. https://c4model.com

Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. En *Proceedings of the 22nd
ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* (pp. 785–794). ACM.
https://doi.org/10.1145/2939672.2939785

Cohn, M. (2009). *Succeeding with agile: Software development using Scrum*. Addison-Wesley.

Fowler, M. (2012, 1 de mayo). *TestPyramid*. martinfowler.com. https://martinfowler.com/bliki/TestPyramid.html

Jones, M., Bradley, J., & Sakimura, N. (2015). *JSON Web Token (JWT)* (RFC 7519). Internet Engineering
Task Force. https://doi.org/10.17487/RFC7519

Khan, A. H., Hussain, M., & Malik, M. K. (2021). ECG images dataset of cardiac and COVID-19 patients.
*Data in Brief, 34*, 106762. https://doi.org/10.1016/j.dib.2020.106762

Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. En
*Advances in Neural Information Processing Systems 30* (pp. 4765–4774). Curran Associates.

Makowski, D., Pham, T., Lau, Z. J., Brammer, J. C., Lespinasse, F., Pham, H., Schölzel, C., & Chen, S.
H. A. (2021). NeuroKit2: A Python toolbox for neurophysiological signal processing. *Behavior Research
Methods, 53*(4), 1689–1696. https://doi.org/10.3758/s13428-020-01516-y

National Institute of Standards and Technology. (2001). *Advanced encryption standard (AES)* (FIPS PUB
197). U.S. Department of Commerce. https://doi.org/10.6028/NIST.FIPS.197

OWASP Foundation. (2021). *OWASP Top 10:2021*. https://owasp.org/Top10/

Saltzer, J. H., & Schroeder, M. D. (1975). The protection of information in computer systems.
*Proceedings of the IEEE, 63*(9), 1278–1308. https://doi.org/10.1109/PROC.1975.9939

Schwaber, K., & Sutherland, J. (2020). *The Scrum Guide: The definitive guide to Scrum: The rules of
the game*. https://scrumguides.org

Wirth, R., & Hipp, J. (2000). CRISP-DM: Towards a standard process model for data mining. En
*Proceedings of the 4th International Conference on the Practical Applications of Knowledge Discovery
and Data Mining* (pp. 29–39).

## Referencias cruzadas (vault)
- Conceptos: [[pipeline-por-capas]] · [[hitl]] · [[onnx]] · [[xgboost]] · [[nom-024]]
- Decisiones: [[ADR-002-nube-azure]] · [[ADR-003-backend-laravel]] · [[ADR-004-contratos-primero]]
- Componentes: [[componente-ia]] · [[componente-seguridad]] · [[componente-infraestructura]]
- Diagramas fuente: `Recursos/diagramas/` · Imágenes pipeline: `Recursos/pipeline/`
- Anterior: [[02-Marco-Teorico]] · Siguiente: [[04-Analisis-Requerimientos]]
