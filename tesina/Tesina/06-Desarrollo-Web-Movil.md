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

### Verificación visual
Se capturaron con el preview: login (panel navy + tarjeta), panel con métricas y badges de clase,
expediente, y la pantalla HITL con la predicción real y el estado "validado".

## 6c.2 Aplicación móvil para pacientes (Kotlin)
![[componente-movil]]

### Arquitectura
<!-- Jetpack Compose + tokens compartidos + reutilización del cliente de API de la web. -->

### Captura y subida de ECG
<!-- Cámara/galería, JPG/PNG. Lista de estudios y estados. Recetas y dietas. -->

## 6c.3 Reutilización entre web y móvil
<!-- Design tokens + cliente de API. Mitigación del cuello de botella (Roman, 2 frontends). -->

## Referencias cruzadas
- Código: [`web/frontend/`](../../web/frontend/) · Backend: [[06-Desarrollo-Backend]] · Entorno: [`web/README.md`](../../web/README.md)
- Plan: [WS-4 / WS-5](../../docs/PLAN_DESARROLLO.md) · Diseños: `web/diseno-figma/`
- Conceptos: [[hitl]] · [[tdd-bdd]] · [[cicd-despliegue]]
