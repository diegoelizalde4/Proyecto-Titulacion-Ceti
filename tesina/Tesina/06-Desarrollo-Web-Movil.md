---
tipo: capitulo
capitulo: 6
subcapitulo: c
titulo: Desarrollo — Web (médico) y Móvil (paciente)
estado: 🟡 borrador
actualizado: 2026-07-02
---

# Capítulo 6c — Desarrollo: Web y Móvil

> Las dos interfaces de usuario. La web aloja el flujo HITL crítico; la móvil es la puerta de
> entrada del paciente. Fuente: [WS-4 y WS-5 del Plan](../../docs/PLAN_DESARROLLO.md).

## 6c.1 Plataforma web para médicos (React)
![[componente-web]]

### Arquitectura del frontend
Construida con **Vite + React + TypeScript** (`web/frontend/`). Router (`react-router-dom`), contexto
de autenticación con JWT (`src/auth.tsx`), cliente de API tipado (`src/api.ts`) y **design tokens**
extraídos de los diseños Figma/SVG (`src/theme.css`: paleta navy `#14233A` / azul `#2F6BED` / verde,
rojo, ámbar para las acciones clínicas). Páginas: Login, Panel, Pacientes, Expediente y **Estudio (HITL)**.

### Flujo HITL (corazón del sistema)
La pantalla de **Estudio** muestra el trazado del ECG, el **prediagnóstico de la IA** (clase + barras de
confianza por clase + versión del modelo), las **anomalías localizadas** por derivación (con su
z-score), y las tres acciones clínicas: **Autorizar / Denegar / Corregir** (a otra clase). Al validar,
el estudio pasa a "validado" con la clase final. Se **verificó funcionando end-to-end con la IA real**
(subir un ECG desde la web → *MI* 0.92 → autorizar).

### Motor de recetas y firma (NOM-024)
El backend implementa receta estructurada (solo claves del Cuadro Básico, sin texto libre) y **firma
electrónica simple** (segunda contraseña); la UI de receta/firma queda como ampliación a partir de los
diseños `06-receta.svg` y `07-firma-modal.svg`.

### Explicabilidad y localización del hallazgo
Para que el médico **entienda** el prediagnóstico, la pantalla de estudio no solo dice la clase: sobre
la imagen dibuja **recuadros** que marcan **en qué derivación y región** la señal se aleja de lo normal
(usando el `bbox` de cada anomalía), y debajo abre un panel que explica **por qué**: el valor medido
frente al **rango normal** (media ± desviación), el **z-score** (cuántas desviaciones se aleja de la
población Normal, con umbral |z|=3), la **señal digitalizada** de las derivaciones anómalas (con II de
referencia) y los **pasos del reconocimiento de patrones** (digitalización → rasgos → z-score →
XGBoost → HITL). Es la materialización visual de la [[feature-engineering-clinico|ingeniería de rasgos]]
y del localizador por z-score.

### Verificación visual
Se capturaron con el preview: login (panel navy + tarjeta), panel con métricas y badges de clase,
expediente, y la pantalla HITL con la predicción real, el **overlay de anomalías** + panel explicativo,
y el estado "validado".

## 6c.2 Aplicación móvil para pacientes (React Native / Expo)
![[componente-movil]]

> **Nota de stack (ADR-007):** el plan definía **Kotlin/Android**, pero para poder **ejecutar y
> verificar** la conexión con el backend en este entorno (sin JDK/Gradle/SDK) el prototipo se construyó
> en **React Native + Expo (TypeScript)** — cross-platform y verificable. Ver [[ADR-007-movil-expo-referencia]].

### Arquitectura
App `mobile/expo-app/` (Expo SDK 57 + RN + TS). Navegación por estado con **tabs** inferiores
(Inicio, Estudios, Recetas, Perfil), cliente de API (`src/api.ts`) contra el **mismo backend** que la
web, y paleta de `mobile/diseno-figma` (consistente con la web). Consume el rol **paciente** del
backend (`/me/profile`, `/me/studies`, `/me/prescriptions`).

### Captura y subida de ECG
`expo-image-picker` selecciona la foto y la sube a `POST /studies` (sin `patient_id`: el backend usa
el expediente vinculado al paciente). El paciente ve el prediagnóstico de la IA (clase + confianza +
hallazgos) con la aclaración de que **debe confirmarlo su médico**, y sus recetas.

### Verificación de la conexión con el backend
Se ejecutó la app en web y se **verificó en vivo** la conexión: login del paciente
(`POST /api/auth/login → 200`), carga de sus estudios (`GET /api/me/studies → 200`) y detalle del
estudio con el prediagnóstico real. El flujo paciente tiene pruebas TDD en el backend
(`tests/patient.test.ts`) y la app tiene pruebas Jest (cliente de API). CI job **mobile** en el
pipeline. Ver [[tdd-bdd]] · [[cicd-despliegue]].

## 6c.3 Reutilización entre web y móvil
<!-- Design tokens + cliente de API. Mitigación del cuello de botella (Roman, 2 frontends). -->

## Referencias cruzadas
- Código: [`web/frontend/`](../../web/frontend/) · Backend: [[06-Desarrollo-Backend]] · Entorno: [`web/README.md`](../../web/README.md)
- Plan: [WS-4 / WS-5](../../docs/PLAN_DESARROLLO.md) · Diseños: `web/diseno-figma/`
- Conceptos: [[hitl]] · [[tdd-bdd]] · [[cicd-despliegue]]
