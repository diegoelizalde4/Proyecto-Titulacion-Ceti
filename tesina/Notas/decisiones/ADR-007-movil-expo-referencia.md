---
tipo: ADR
id: ADR-007
titulo: Prototipo móvil en React Native / Expo (en vez de Kotlin nativo)
estado: aceptada
fecha: 2026-07-03
decididores: Diego Elizalde (con aprobación del equipo)
---

# ADR-007 — Prototipo móvil en React Native / Expo

## Contexto
El plan define la app móvil (paciente) en **Kotlin/Android** (workstream de Roman). Al construir el
prototipo inicial y **verificar en vivo la conexión con el backend**, el entorno de desarrollo **no
tenía JDK, Gradle ni Android SDK**, por lo que una app Kotlin no podía compilarse, ejecutarse ni
probar su conexión aquí. El scaffold Kotlin de `mobile/app/` es solo el template vacío de Android
Studio (sin pantallas ni cliente de API).

## Decisión
Construir el **prototipo móvil en React Native + Expo (TypeScript)** (`mobile/expo-app/`), que:
- corre en **web, Android e iOS** desde una sola base de código;
- se pudo **ejecutar y verificar** contra el backend en esta sesión (login del paciente → estudios);
- reutiliza el **mismo contrato/endpoints** del backend que la web;
- es testeable (Jest) e integra fácil en **CI/CD**.

Como con el backend ([[ADR-006-backend-node-referencia]]), la fuente de verdad es el **contrato del
API**; la decisión final Kotlin vs Expo para producción se toma más adelante.

## Opciones consideradas
1. **React Native + Expo** (elegida) — ejecutable/verificable ya; cross-platform; TS; CI-friendly.
2. **Kotlin/Android (Jetpack Compose)** — fiel al plan, pero no compilable/ejecutable en este entorno;
   la verificación de conexión ocurriría solo en CI o en la máquina del desarrollador.

## Consecuencias
- ✅ Prototipo del paciente funcionando y **conexión con el backend verificada** (capturas).
- ✅ Reutiliza backend + patrón de cliente de API; un solo código para Android/iOS.
- ✅ Requirió extender el backend con **rol paciente** (`/me/*`, `POST /studies` sin `patient_id`).
- ⚠️ Desvía del plan (Kotlin) y del scaffold existente; decidir el stack definitivo antes de producción.
- ⚠️ En dispositivo real hay que configurar `EXPO_PUBLIC_API_URL` (localhost apunta al teléfono).

## Enlaces
- [[componente-movil]] · [[ADR-006-backend-node-referencia]] · Código: [`mobile/expo-app/`](../../../mobile/expo-app/)
